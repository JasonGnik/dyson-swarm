"""Independent checks on the standard 0.65 AU generator with the attached 48 V host."""
import json
import math
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

from reproduce import diff, digest

ANALYSIS = "satellite/analysis/results.json"
MATERIALS = "satellite/materials/register.json"
STEP = "satellite/cad/pair.step"
CAD_MASS = "satellite/cad/mass_properties.json"
GENERATOR = "collector/out/industrial_generator.json"
HOST = "collector/out/hosts.json"


def component_rows(a):
    return {
        (article, row["name"]): row
        for article, file in (("generator", GENERATOR), ("host", HOST))
        for row in a.read(file)["parts"]
    }


def step_definitions(path, *, require_unique_names=True, retain_shapes=None):
    """Count every physical instance; obtain unit volume once for each named STEP master."""
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDataStd import TDataStd_Name
    from OCP.TDF import TDF_Label, TDF_Tool
    from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
    from OCP.TCollection import TCollection_AsciiString
    from OCP.TDocStd import TDocStd_Document
    from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool
    from OCP.TopAbs import TopAbs_SOLID, TopAbs_FACE
    from OCP.TopExp import TopExp
    from OCP.collections import IndexedMap_TopoDS_Shape_TopTools_ShapeMapHasher as TopTools_IndexedMapOfShape
    from OCP.TopLoc import TopLoc_Location

    reader = STEPCAFControl_Reader()
    reader.SetNameMode(True)
    document = TDocStd_Document(TCollection_ExtendedString("MDTV-XCAF"))
    if reader.ReadFile(str(path)) != IFSelect_RetDone or not reader.Transfer(document):
        raise ValueError(f"Could not reopen {path.name} as a STEP assembly")
    shapes = XCAFDoc_DocumentTool.ShapeTool_s(document.Main())
    masters = {}
    ids = {}
    counts = Counter()
    bodies = {}
    signatures = set()
    subtree = {}
    labels = {}

    def visit(label):
        target = TDF_Label()
        if XCAFDoc_ShapeTool.GetReferredShape_s(label, target):
            label = target
        entry = TCollection_AsciiString()
        TDF_Tool.Entry_s(label, entry)
        key = entry.ToCString()
        if key in subtree:
            return subtree[key]
        if XCAFDoc_ShapeTool.IsAssembly_s(label):
            children = TDF_LabelSequence()
            XCAFDoc_ShapeTool.GetComponents_s(label, children, False)
            placements = Counter()
            children_by_id = []
            for i in range(1, children.Length() + 1):
                child = children.Value(i)
                placements.update(visit(child))
                referred = TDF_Label()
                if not XCAFDoc_ShapeTool.GetReferredShape_s(child, referred):
                    referred = child
                cid = TCollection_AsciiString()
                TDF_Tool.Entry_s(referred,cid)
                children_by_id.append((cid.ToCString(), XCAFDoc_ShapeTool.GetLocation_s(child)))
            subtree[key] = placements
            labels[key] = children_by_id
            return placements
        attr = TDataStd_Name()
        if not label.FindAttribute(TDataStd_Name.GetID_s(), attr):
            raise ValueError("STEP master lacks a name for density assignment")
        name = attr.Get().ToExtString()
        if not require_unique_names:
            name = key + " " + name
        if key not in ids:
            shape = XCAFDoc_ShapeTool.GetShape_s(label)
            props = GProp_GProps()
            BRepGProp.VolumeProperties_s(shape, props)
            unit_mm3 = props.Mass()
            if not math.isfinite(unit_mm3) or unit_mm3 <= 0:
                raise ValueError(f"Nonpositive volume for STEP master {name}")
            if name in masters and not math.isclose(masters[name], unit_mm3, rel_tol=1e-7):
                raise ValueError(f"Distinct STEP masters share name {name} with different volumes")
            solids, faces = TopTools_IndexedMapOfShape(), TopTools_IndexedMapOfShape()
            TopExp.MapShapes_s(shape, TopAbs_SOLID, solids)
            TopExp.MapShapes_s(shape, TopAbs_FACE, faces)
            bodies[name] = solids.Extent()
            signatures.add((solids.Extent(), faces.Extent(), format(unit_mm3, ".7g")))
            masters[name] = unit_mm3
            ids[key] = name
            if retain_shapes is not None and name in retain_shapes:
                labels[key] = shape
        subtree[key] = {name: 1}
        return subtree[key]

    roots = TDF_LabelSequence()
    shapes.GetFreeShapes(roots)
    for i in range(1, roots.Length() + 1):
        counts.update(visit(roots.Value(i)))
    if not counts:
        raise ValueError("No measurable parts in the assembly")
    occurrences = {}
    if retain_shapes is not None:
        def walk(identifier, where):
            if not subtree[identifier].keys() & retain_shapes:
                return
            if identifier in ids:
                occurrences.setdefault(ids[identifier], []).append(labels[identifier].Moved(where))
                return
            for child_id, relative in labels[identifier]:
                walk(child_id, where.Multiplied(relative))
        for index in range(1, roots.Length()+1):
            identifier = TCollection_AsciiString()
            TDF_Tool.Entry_s(roots.Value(index), identifier)
            walk(identifier.ToCString(), TopLoc_Location())
    return ({name: (quantity, masters[name]) for name, quantity in counts.items()},
            {"named_leaf_definitions": len(ids), "physical_placements": sum(counts.values()),
             "placed_solid_bodies": sum(n * bodies[name] for name, n in counts.items()),
             "distinct_solid_face_volume_signatures": len(signatures)}, occurrences)


def replay_json(a, script, published, *options):
    """Rebuild in a private output file. Stale output cannot satisfy the replay."""
    with tempfile.TemporaryDirectory(prefix="satellite-eval-") as work:
        target = Path(work) / "actual.json"
        run = subprocess.run(
            [sys.executable, "-B", str(a.root / script), *options, "--output", str(target)],
            cwd=a.root, capture_output=True, text=True, timeout=210,
        )
        if run.returncode or not target.is_file():
            raise ValueError(f"{script} failed to regenerate {published}: {run.stderr[-500:]}")
        changes = list(diff(a.read(published), json.loads(target.read_bytes())))
    a.check(
        "Recompute " + published, not changes,
        "Reran the producer in the project interpreter and compared every numeric and categorical field.",
        {"changed_fields": len(changes), "first_differences": changes[:8]},
    )


def released_interface(a):
    generator, host = a.read(GENERATOR), a.read(HOST)
    a.context("satellite", GENERATOR, HOST, "collector/params.yaml")
    rows = component_rows(a)
    wet = math.fsum(row["unit_mass_kg"] * row["count"] for row in generator["parts"])
    pay = math.fsum(row["unit_mass_kg"] * row["count"] for row in host["parts"])
    a.pairs("Reference configuration before installation allowances", [
        ("wet generator kg", generator["mass_kg"], wet),
        ("dry generator plus propellant kg", generator["dry_mass_kg"] + generator["propellant_kg"], wet),
        ("compute host kg", host["host_increment_kg"], pay),
        ("wet integrated kg", generator["installed_system_mass_kg"], wet + pay),
        ("unique generator and host part identities", len(rows), len(generator["parts"]) + len(host["parts"])),
    ], "Independently sum physical article counts and unit masses. The 48 V host is charged once.")


def input_files(root):
    """Inputs outside the original suite manifest. Skip scratch, bytecode and caches."""
    result = {Path(__file__).resolve(), root.parent / "calcs/satellite_pair.py"}
    relevant = {".json", ".yaml", ".csv", ".tsv", ".md", ".py", ".step", ".png", ".svg", ".pdf"}
    for path in (root / "satellite").glob("*/**/*"):
        if (path.relative_to(root).parts[1] in {"analysis", "materials", "cad"}
                and path.is_file() and path.suffix.lower() in relevant) and not any(
            part.startswith(".") or part == "__pycache__" for part in path.relative_to(root).parts
        ):
            result.add(path)
    for name in ("collector.json", "collector.py", "common.py", "steering.json"):
        result.add(root.parent / "review1127" / "swx" / name)
    for name in ("station4_v4.step", "station4_v4.bom.json"):
        result.add(root.parent / "cad/v4/exports" / name)
    return {str(p.relative_to(root.parent)): digest(p) for p in result if p.is_file()}


def run_gate(a, root):
    """Evaluate the live candidate after the historical replay workers have stopped.

    Candidate STEP and render files stay out of the old per-owner scratch copies.
    Fingerprinting the candidates on both sides of the read detects concurrent publication.
    """
    from ledger import Audit

    current = Audit(root)
    before = input_files(root)
    for name, check in (
        ("reference", released_interface), ("analysis", analysis), ("loads", electrical_cases), ("interfaces", interfaces), ("cable loss", cable_losses),
        ("component register", materials), ("installed register", installed_register), ("cable routing", routing), ("station wiring", station_wiring), ("radiator and station ledger", secondary_materials), ("saddle stock", thermal_saddles), ("spacecraft admission", feed_and_admission), ("design envelope", design_envelope), ("CAD", cad), ("drawing files", production_plates),
    ):
        current.context("satellite")
        try:
            check(current)
        except (OSError, ValueError, IndexError, KeyError, TypeError, subprocess.SubprocessError) as exc:
            current.row("FAIL", "Candidate " + name + " could not be verified", str(exc))
    after = input_files(root)
    differences = sorted(p for p in before.keys() | after.keys() if before.get(p) != after.get(p))
    current.context("satellite")
    current.check("Candidate input stability", not differences,
                  "Compared candidate source, outputs and drawings before and after the audit.",
                  {"files": len(before), "changed": differences})
    a.rows.extend(current.rows)
    return before


def materials(a):
    script = "satellite/materials/build.py"
    a.context("satellite", MATERIALS, script, GENERATOR, HOST)
    register = a.read(MATERIALS)
    rows = register["parts"]
    source = component_rows(a)
    by_key = {(r["assembly"], r["name"]): r for r in rows}
    expected, observed = set(source), set(by_key)
    a.check("Material register covers every released part exactly once",
            expected == observed and len(by_key) == len(rows)
            and all(row["id"] == assembly + "/" + name for (assembly, name), row in by_key.items()),
            "Pair article and part name must identify a unique physical procurement row.",
            {"published": len(rows), "source": len(source), "missing": sorted(expected - observed),
             "extra": sorted(observed - expected)})
    measurements = []
    incomplete = []
    fields = ("geometry", "construction", "make", "interface", "failure_response", "energy_path", "cad_reference")
    for key in sorted(observed & expected):
        pub, ref = by_key[key], source[key]
        id_ = pub["id"]
        for field in ("count", "unit_mass_kg"):
            measurements.append((id_ + " " + field, pub[field], ref[field]))
        measurements.append((id_ + " material kg", pub["mass_kg"], ref["count"] * ref["unit_mass_kg"]))
        fractions = pub["composition_mass_fraction"]
        if not all(isinstance(f, (int, float)) and math.isfinite(f) and 0 <= f <= 1
                   for f in fractions.values()):
            incomplete.append((id_, "invalid composition"))
        measurements.append((id_ + " sum of constituents", math.fsum(fractions.values()), 1))
        incomplete.extend((id_, field) for field in fields if not pub.get(field))
        if pub["energy_path"] not in register["energy_paths"]:
            incomplete.append((id_, "undefined energy path"))
        if not (a.root / pub["cad_reference"]).is_file():
            incomplete.append((id_, "missing CAD reference"))
    inventory = Counter()
    for row in source.values():
        recipe = a.read(GENERATOR)["material_recipes"][row["material"]]
        for material, fraction in recipe.items():
            inventory[material] += row["count"] * row["unit_mass_kg"] * fraction
    measured = register["procurement_material_totals_kg"]
    measurements.extend((mat + " material inventory kg", measured.get(mat, 0), inventory[mat])
                        for mat in inventory.keys() | measured.keys())
    a.pairs("Material register quantities, component masses and composition fractions", measurements,
            "Trace quantity and unit mass to the released industrial generator and compute host. "
            "Verify conservation for each material recipe.")
    a.check("Component construction, geometry, energy path and failure information", not incomplete,
            "Every installed part has manufacturing, interface, geometry and fault information for review.",
            {"incomplete": incomplete})
    replay_json(a, script, MATERIALS)


def analysis(a):
    script = "../calcs/satellite_pair.py"
    a.context("satellite", ANALYSIS, script, GENERATOR, HOST, "collector/out/industrial_control.json")
    replay_json(a, script, ANALYSIS)
    generator, host = a.read(GENERATOR), a.read(HOST)
    ref = generator["operating_point"]
    control = a.read("collector/out/industrial_control.json")
    parameters = a.read("collector/params.yaml")["round3_industrial"]
    constants = a.read("../params.yaml")["constants"]
    grown = (generator["mass_kg"] + host["host_increment_kg"]) * (1 + generator["mass_reserve_fraction"])
    usable = parameters["usable_propellant_fraction"] * generator["propellant_kg"]
    delta_v = (parameters["effective_impulse_vector_fraction"] * parameters["Mg_Isp_s"]
               * constants["g0_m_s2"] * -math.log1p(-usable / grown))
    flight = [
        ("promoted installed mass with growth kg", control["grow_mass_with_compute_kg"], grown),
        ("usable propulsion delta-v m/s", control["available_delivered_delta_v_m_s"], delta_v),
    ]
    flux = constants["L_sun_W"] / (4 * math.pi * (generator["orbit_radius_AU"] * constants["AU_m"]) ** 2)
    optical = generator["area_m2"] * flux * math.cos(math.radians(ref["cant_deg"]))
    flight.extend([
        ("projected PV sunlight W", ref["PV_direct_incident_W"], optical),
        ("reference cell power W", ref["dispatched_gross_W"], ref["bus_W"] + ref["gen_trunk_loss_W"]
         + ref["tap_loss_W"] + ref["MPPT_loss_W"]),
        ("reference compute radiator W", ref["rack_emitted_W"], ref["rack_external_absorbed_W"]
         + ref["rail_W"] + ref["leaf_loss_W"] + ref["POL_loss_W"]),
    ])
    a.pairs("Reference propulsion and thermal boundary", flight,
            "Use the full grown wet pair for the rocket equation. Integrate the projected "
            "PV aperture and independently sum regulated and radiated heat paths.")


def cad(a):
    a.context("satellite", STEP, CAD_MASS, "satellite/cad/params.yaml", GENERATOR, HOST)
    report = a.read(CAD_MASS)
    wrong_hashes = [name for name, expected in report["source_sha256"].items()
                    if digest(a.root.parent/name) != expected]
    a.check("STEP and generator source provenance", digest(a.root/STEP) == report["step_sha256"] and not wrong_hashes,
            "Verify the released STEP fingerprint and check the geometry inputs that generated it.",
            {"changed_inputs": wrong_hashes, "step_sha256": report["step_sha256"]})
    mounting_roles = tile_hardware(report["definitions"])
    keep = set().union(*mounting_roles.values())
    reopened, topology, placements = step_definitions(a.root / STEP, retain_shapes=keep)
    station_path = "../cad/v4/exports/station4_v4.step"
    station_bom = "../cad/v4/exports/station4_v4.bom.json"
    _, station, _ = step_definitions(a.root / station_path, require_unique_names=False)
    witness = a.read("satellite/cad/native_checks.json")
    if witness["step_sha256"] != report["step_sha256"]:
        raise ValueError("Native fit checks were produced on a different STEP")
    a.context("satellite", STEP, CAD_MASS, station_path, station_bom)
    a.check("Comparable STEP counts against the station reference",
            topology["placed_solid_bodies"] == report["solid_instances"]
            and topology["named_leaf_definitions"] == report["unique_definitions"]
            and station["placed_solid_bodies"] == a.read(station_bom)["step_solids"],
            "Count leaf placements and the solid bodies inside them. The geometric signature groups "
            "equal solid count, face count and volume to seven significant digits; it screens repetitions. "
            "The critic separately reviews mechanical detail and rendered appearance.",
            {"satellite": topology, "station": station})
    joint = a.read("satellite/cad/params.yaml")["joint"]
    sweep = witness["root_rotor"]["sweep_deg_volume_mm3_gap_mm"]
    a.pairs("Reopened joint clearances and hardware inventory", [
        ("bore minus pin mm", witness["fit"]["clevis_diametral_clearance_mm"], joint["bore_d_mm"] - joint["pin_d_mm"]),
        ("minimum sampled gap mm", witness["root_rotor"]["minimum_clearance_mm"], min(v[2] for v in sweep)),
        ("maximum swept overlap mm³", witness["root_rotor"]["worst_overlap_mm3"], max(v[1] for v in sweep)),
        ("native fitted solids", witness["part_count"]["solid_placements"], topology["placed_solid_bodies"]),
        ("native named parts", witness["part_count"]["part_masters"], topology["named_leaf_definitions"]),
    ], "Compare drawing parameters to the final fit measurements and identify extrema across sampled deployments.")
    a.context("satellite", STEP, CAD_MASS, "satellite/cad/params.yaml", GENERATOR, HOST)
    tile_load_paths(a, report["definitions"], placements)
    definitions = {r["name"]: r for r in report["definitions"]}
    missing = sorted(set(definitions) - set(reopened))
    extra = sorted(set(reopened) - set(definitions))
    a.check("Released STEP masters match material declarations",
            not missing and not extra and len(definitions) == len(report["definitions"]),
            "Walk the full XCAF assembly tree and match every distinct master to a mass assignment.",
            {"missing": missing[:8], "extra": extra[:8], "distinct_masters": len(reopened)})
    comparisons = []
    densities = dict(a.read("satellite/cad/params.yaml")["densities_kg_m3"])
    densities["Al"] = a.read("../params.yaml")["constants"]["aluminum_density_kg_m3"]
    mass = Counter()
    by_row = Counter()
    by_group = Counter()
    for name in sorted(set(definitions) & set(reopened)):
        n, volume = reopened[name]
        row = definitions[name]
        comparisons.extend([(name + " occurrences", row["qty"], n),
                            (name + " net B-rep volume mm³", row["volume_mm3"], volume)])
        if row["source"] == "b_rep":
            density = densities[row["material"]]
            comparisons.append((name + " material density kg/m³", row["density_kg_m3"], density))
            kg = n * volume * 1e-9 * density
            comparisons.append((name + " geometry mass kg", row["mass_kg"], kg))
        elif row["source"] == "vendor_allowance" and row["density_kg_m3"] is None:
            kg = row["mass_kg"]
            # A package outline or internal carrier can be covered by sibling
            # placements charged to the same procurement line.
            if not math.isfinite(kg) or kg < 0 or (kg == 0 and not any(
                d["budget_row"] == row["budget_row"] and d["source"] == "vendor_allowance" and d["mass_kg"] > 0
                for d in definitions.values()
            )):
                raise ValueError(f"Uncovered equipment mass on {name}")
        else:
            raise ValueError(f"Unrecognized mass method on {name}")
        mass[row["source"]] += kg
        by_row[row["budget_row"]] += kg
        by_group[row["subsystem"]] += kg
    a.pairs("STEP quantities and physical volumes", comparisons,
            "Measure OpenCascade volume directly on each reopened STEP master in mm³ and count physical placements.",
            rtol=1e-5, atol=1e-3)
    comparisons = [(k, r["cad_kg"], by_row[k]) for k, r in report["rows"].items()]
    comparisons.extend((sub, r["estimate_kg"], by_group[sub]) for sub, r in report["subsystems"].items())
    comparisons.extend([
        ("total material kg", report["material_geometry_kg"], mass["b_rep"]),
        ("equipment allowance kg", report["equipment_allowance_kg"], mass["vendor_allowance"]),
        ("combined kg", report["mass_kg"], sum(mass.values())),
    ])
    a.pairs("CAD material volumes and separate equipment allowances", comparisons,
            "Density times actual repeated B-rep volume for stock, separate allocated masses for packaged equipment.",
            rtol=1e-6, atol=1e-5)
    installed = a.read("satellite/materials/installed_register.json")
    procurement_file = "satellite/materials/procurement_basis.json"
    purchase = {p["id"].split("/", 1)[1]:p for p in a.read(procurement_file)["parts"]}
    basis_checks = [(name+" independent kg", row["budget_kg"], purchase[name]["mass_kg"])
                    for name, row in report["rows"].items()]
    purchase_groups = Counter()
    for p in purchase.values():
        purchase_groups[p["subsystem"]] += p["mass_kg"]
    purchase_residuals = {g: 100*(by_group[g]/kg - 1) for g, kg in purchase_groups.items()}
    raw = sum(mass.values())
    purchase_residual = 100*(raw/sum(purchase_groups.values()) - 1)
    purchase_ok = abs(purchase_residual) <= 2 and all(abs(v) <= 5 for v in purchase_residuals.values())
    basis_checks.extend((g+" group deviation percent", report["subsystems"][g]["difference_percent"], pct)
                        for g, pct in purchase_residuals.items())
    a.pairs("CAD mass target against independent procurement basis", basis_checks,
            "The target includes fitted harnesses and coatings. Mass overages from the reopened STEP "
            "are separately carried on the flight ledger.")
    replay_json(a, "satellite/materials/build_installed.py", procurement_file, "--procurement-basis")
    a.check("CAD procurement gate reproduces the measured tolerance result",
            report["gate"]["passes"] == purchase_ok,
            "Independently calculate the 2% whole-pair and 5% subsystem criteria on the pre-CAD purchase estimate.",
            {"independent_gate_passed": purchase_ok, "pair_difference_pct": purchase_residual,
             "subsystem_differences_pct": purchase_residuals})
    if not purchase_ok:
        a.row("KNOWN_LIMIT", "CAD mass misses an independent purchase estimate",
              "The source calculations agree, but the article exceeds an agreed mass-comparison tolerance.",
              {"pair_difference_pct": purchase_residual,
               "outside_5pct": {p: d for p, d in purchase_residuals.items() if abs(d) > 5}})
    budget = installed["mass_balance_kg"]["pair_wet"]
    unit_mass = {row["name"]: row["mass_kg"] for row in installed["parts"]}
    group_budget = Counter()
    for name, row in report["rows"].items():
        groups = {d["subsystem"] for d in definitions.values() if d["budget_row"] == name}
        if len(groups) != 1:
            raise ValueError(f"CAD budget row {name} maps to {len(groups)} subsystem groups")
        group_budget[groups.pop()] += unit_mass[name]
    differences = {g:100 * (by_group[g] / b - 1) for g, b in group_budget.items()}
    ratio = 100 * (sum(mass.values()) / budget - 1)
    full_tol = report["gate"]["full_pair_tolerance_pct"]
    sub_tol = report["gate"]["subsystem_tolerance_pct"]
    outside = sorted(g for g, v in differences.items() if abs(v) > min(sub_tol, 5))
    ok = abs(ratio) <= min(full_tol, 2) and not outside and set(unit_mass) == set(report["rows"])
    a.row("PASS" if ok else "KNOWN_LIMIT", "Installed CAD mass against the per-subsystem design targets",
          "Compare against the independent installed bill and report every subsystem exceeding its target.",
          {"published_kg": budget, "material_volume_kg": mass["b_rep"], "equipment_allowance_kg": mass["vendor_allowance"],
           "difference_pct": ratio, "outside_5pct": outside, "subsystem_differences_pct": differences})


def routing(a):
    file = "satellite/cad/routing.json"
    a.context("satellite", file, "satellite/cad/params.yaml", "../params.yaml")
    routes = a.read(file)["routes"]
    insulation = a.read("satellite/cad/params.yaml")["densities_kg_m3"]["PI"]
    aluminum = a.read("../params.yaml")["constants"]["aluminum_density_kg_m3"]
    parts = Counter()
    checks = []
    ids = set()
    loops = Counter()
    for r in routes:
        key = (r["family"], r["leaf"], r["half"], r["station"], r["pole"])
        ids.add(key)
        length = sum(math.dist(x, y) for x, y in zip(r["path"], r["path"][1:])) / 1000
        area = r["section_mm2"] * 1e-6
        radius = math.sqrt(area / math.pi)
        wall = r["wall_mm"] * 1e-3
        core = aluminum * area * length
        sleeve = insulation * math.pi * ((radius + wall)**2 - radius**2) * length
        resistance = length * r["hot_bulk_resistivity_ohm_m"] / area + 2 * r["contact_each_ohm"]
        loops[key[:-1]] += resistance
        checks.extend((str(key) + unit, r[field], value) for unit, field, value in [
            (" m", "length_m", length), (" core kg", "conductor_kg", core),
            (" sleeve kg", "insulation_kg", sleeve), (" Ω", "resistance_ohm", resistance),
        ])
        parts[r["family"]] += core + sleeve + 2 * r["termination_each_kg"]
    families = {"Endpoint high-voltage branches", "Endpoint low-voltage downleads"}
    expected = {(family, leaf, half, station, pole) for family in families for leaf in (-1, 1)
                for half in (-1, 1) for station in (0, 1) for pole in (-1, 1)}
    a.check("Individual power circuits and return conductors", ids == expected and len(routes) == len(ids),
            "Each voltage family has one positive and one negative pole for each of eight endpoints.",
            {"poles": len(routes), "missing": sorted(expected - ids), "extra": sorted(ids - expected)})
    a.pairs("Routed conductor lengths, sleeve masses and hot resistances", checks,
            "Reintegrate every centreline in SI units. Use the annular jacket and both connector interfaces.")
    return parts, loops


def operating_cases(data, path=""):
    if isinstance(data, dict):
        if "tile_rail_W" in data:
            yield path.strip("/"), data
        else:
            for k, child in data.items():
                yield from operating_cases(child, path + "/" + k)


def electrical_cases(a):
    a.context("satellite", ANALYSIS, "satellite/analysis/service.py", "satellite/cad/routing.json")
    equations = []
    unphysical = []
    operating = list(operating_cases(a.read(ANALYSIS)))
    for name, c in operating:
        rail = math.fsum(c["tile_rail_W"])
        endpoint_heat = math.fsum(c["endpoint_and_fanout_heat_W"])
        total = (c["house_and_prop_bus_W"] + c["tile_and_distribution_heat_W"] + endpoint_heat
                 + c["feeder_loss_W"] + c["MPPT_loss_W"] + c["generator_wires_W"] + c["split_station_leads_W"])
        eq = {
            "tile rail sum W": (c["rail_W"], rail),
            "peak die dispatch W": (c["peak_die_W"], max(c["tile_rail_W"]) / 64),
            "least-loaded die W": (c["lowest_die_W"], min(c["tile_rail_W"]) / 64),
            "MPPT and cable heat W": (c["gross_W"] - c["bus_W"],
                                      c["MPPT_loss_W"] + c["generator_wires_W"] + c["split_station_leads_W"]),
            "net power sinks W": (c["gross_W"], total),
            "energy difference W": (c["electrical_residual_W"], c["gross_W"] - total),
        }
        equations.extend((name + " " + k, measured, expected) for k, (measured, expected) in eq.items())
        if not (len(c["tile_rail_W"]) == a.read(HOST)["thermal_area_m2"]
                and len(c["endpoint_and_fanout_heat_W"]) == 8
                and all(math.isfinite(x) and x >= 0 for x in c["tile_rail_W"])
                and min(c["endpoint_and_fanout_heat_W"]) >= 0
                and 0 < c["min_tile_input_V"] <= 48 and c["gross_W"] <= c["max_gross_at_owner_MPP_W"] + 0.01
                and abs(c["radiative_residual_W"]) <= 1e-4
                and abs(c["electrical_residual_W"]) <= 1e-4):
            unphysical.append(name)
    if not operating:
        raise ValueError("No integrated tile-by-tile operating cases in the satellite output")
    a.pairs("Candidate power balance at the compute rails", equations,
            "Sum every tile and endpoint loss for each operating mode. Check customer and spacecraft meters.",
            atol=1e-5)
    a.check("Candidate component operating budgets", not unphysical,
            "Check finite rail power, input-voltage and solar ceilings and electrical and radiative conservation.",
            {"cases": [name for name, _ in operating], "violations": unphysical})


def installed_register(a):
    file = "satellite/materials/installed_register.json"
    script = "satellite/materials/build_installed.py"
    a.context("satellite", file, script, MATERIALS, "satellite/cad/routing.json")
    installed = a.read(file)
    original = {p["id"]: p for p in a.read(MATERIALS)["parts"]}
    parts = {p["id"]: p for p in installed["parts"]}
    changes = {}
    for c in installed["changes"]:
        changes.setdefault(c["id"], []).append(c)
    equations = []
    discovered_changes = set()
    wet = Counter()
    circuits = Counter()
    for row in a.read("satellite/cad/routing.json")["routes"]:
        circuits[row["family"], row["leaf"], row["half"], row["station"]] += row["resistance_ohm"]
    for key, row in parts.items():
        count, mass = row["count"], row["mass_kg"]
        equations.append((key + " installed kg", mass, count * row["unit_mass_kg"]))
        wet[row["assembly"]] += mass
        base = original.get(key, {"count": 0, "mass_kg": 0})
        if count != base["count"] or not math.isclose(mass, base["mass_kg"], abs_tol=1e-9, rel_tol=1e-10):
            discovered_changes.add(key)
        if key in changes:
            previous_count, previous_kg = base["count"], base["mass_kg"]
            for step, change in enumerate(changes[key]):
                equations.append((key + f" change {step} old count", change["old_count"], previous_count))
                equations.append((key + f" change {step} old kg", change["old_mass_kg"], previous_kg))
                previous_count, previous_kg = change["new_count"], change["new_mass_kg"]
            equations.extend([(key + " final count", previous_count, count),
                              (key + " final kg", previous_kg, mass)])
        if "circuit_variants" in row:
            for variant in row["circuit_variants"]:
                ident = (row["name"], variant["leaf"], variant["half"], variant["station"])
                equations.append((str(ident) + " hot Ω", variant["round_trip_resistance_ohm"], circuits[ident]))
            equations.append((key + " circuit mass sum kg", mass,
                              math.fsum(v["pair_mass_kg"] for v in row["circuit_variants"])))
    a.check("Installed configuration change ledger", discovered_changes == set(changes)
            and original.keys() <= parts.keys() and len(parts) == len(installed["parts"]),
            "Detect every added or changed procurement row and retain the source article identity.",
            {"changed_parts": len(changes), "missed_changes": sorted(discovered_changes - changes.keys()),
             "extra_changes": sorted(changes.keys() - discovered_changes)})
    balance = installed["mass_balance_kg"]
    fuel = parts["generator/Magnesium feedstock"]["mass_kg"]
    for key, val in (("generator", wet["generator"]), ("host", wet["host"]),
                     ("pair_wet", sum(wet.values())), ("mg_propellant", fuel),
                     ("generator_dry", wet["generator"] - fuel), ("pair_dry", sum(wet.values()) - fuel)):
        equations.append((key + " kg", balance[key], val))
    a.pairs("Installed wet, dry, harness and component mass", equations,
            "Rebuild mass balances and actual route resistance by physical variant; the eight endpoints have 16 round-trip circuits.")
    replay_json(a, script, file)


def interfaces(a):
    from scipy.constants import c, h
    data = a.read(ANALYSIS)
    mass_file = "satellite/materials/installed_register.json"
    joint_file = "satellite/cad/params.yaml"
    a.context("satellite", ANALYSIS, "../calcs/satellite_pair.py", mass_file, joint_file, "satellite/cad/routing.json")
    installed = a.read(mass_file)["mass_balance_kg"]
    flight = data["steering"]
    grow = 1 + a.read(GENERATOR)["mass_reserve_fraction"]
    grown = installed["pair_wet"] * grow
    prop = a.read("collector/params.yaml")["round3_industrial"]
    constants = a.read("../params.yaml")["constants"]
    capacity = (prop["effective_impulse_vector_fraction"] * prop["Mg_Isp_s"] * constants["g0_m_s2"]
                * -math.log1p(-prop["usable_propellant_fraction"] * installed["mg_propellant"] / grown))
    rows = [(k+" installed kg", val, installed[k]) for k, val in data["mass_kg"].items()]
    rows.extend([("integrated grown kg", data["budgeted_grown_kg"], grown),
                 ("steering grown kg", flight["reference_mass_kg"], grown),
                 ("steering wet kg", flight["physical_wet_mass_kg"], installed["pair_wet"]),
                 ("available delivered delta-v m/s", flight["capacity_m_s"], capacity)])
    for name, case in flight["cases"].items():
        predicted = prop["commissioning_m_s"] + prop["retirement_m_s"] + prop["station_impulse_margin"] * case["stationkeeping_m_s"]
        rows.append((name + " steering budget", case["budget_m_s"], predicted))
    rows.append(("qualified clear margin m/s", flight["clear_reserve_m_s"], capacity - max(
        v["budget_m_s"] for k, v in flight["cases"].items() if k != "uncalibrated")))
    a.pairs("Installed spacecraft mass and controlled-orbit impulse budget", rows,
            "Recompute the rocket equation, reserves and each worst-window requirement on the installed pair.")

    joint = a.read(joint_file)["joint"]
    d = data["deployment_and_structure"]
    pin_area = math.pi * (joint["pin_d_mm"] / 2)**2
    reaction = d["root_bending_Nm"] / d["bearing_couple_arm_m"] + d["direct_proof_tension_N"]
    pairs = [
        ("reaction N", d["one_joint_reaction_bound_N"], reaction),
        ("double shear MPa", d["pin_double_shear_MPa"], reaction / (2*pin_area)),
        ("bearing MPa", d["tongue_bearing_MPa"], reaction / (joint["pin_d_mm"]*joint["tongue_t_mm"])),
        ("wheel impulse N m s", d["paired_slew_residual_Nms"], d["wing_one_side_inertia_bound_kg_m2"]
         * d["pair_slew_rate_rad_s"] * d["assumed_pair_rate_inertia_mismatch_fraction"]),
        ("dark-safe hours", d["blackout_h"], d["battery_at_safe_bus_Wh"] / d["dark_safe_W"]),
        ("first deployment reserve Wh", d["three_pack_reserve_after_first_pair_Wh"],
         d["three_pack_blackout_h"] * d["dark_safe_W"] - d["first_pair_precheck_Wh"] - d["first_pair_payout_Wh"]),
    ]
    link = data["links"]
    for station in link["cases"]:
        distance = station["range_m"]
        beam = distance * link["gaussian_half_angle_rad"]
        radius = link["clear_aperture_m"] / 2
        received = 2 * link["optical_out_W"] * (radius / beam)**2 * math.exp(
            -2 * ((link["pointing_bound_rad"] * distance + radius) / beam)**2)
        detected = received * link["detect_efficiency"] * link["wavelength_m"] / (h*c*link["rate_bit_s"])
        pairs.extend([(f"{distance} m received W", station["optical_rx_W"], received),
                      (f"{distance} m detected per bit", station["detected_per_bit"], detected),
                      (f"{distance} m link margin dB", station["margin_dB"],
                       10 * math.log10(detected/link["assumed_required_detected_per_bit"]))])
    a.pairs("Installed hinge loads, wheel momentum, deployment reserve and optical link", pairs,
            "Use actual pin and tongue sizes, battery draw and the Gaussian irradiance at the far edge of each receiver.")


def cable_losses(a):
    """Solve from the per-tile constant-power loads on each of four half-leaves."""
    import numpy as np
    from scipy.optimize import brentq

    data = a.read(ANALYSIS)
    routes = a.read("satellite/cad/routing.json")["routes"]
    a.context("satellite", ANALYSIS, "satellite/cad/routing.json", "satellite/analysis/service.py")
    resistances = {}
    for label, field in (("Endpoint high-voltage branches", "branch_m"),
                         ("Endpoint low-voltage downleads", "downlead_m")):
        wires = [r for r in routes if r["family"] == label]
        length = max(r["length_m"] for r in wires)
        if not math.isclose(length, data["route_bounds"][field], rel_tol=1e-9):
            raise ValueError(f"{label} analysis and installed route length differ")
        # Conservative common bound used for current sharing: two poles,
        # two end terminations per pole and the longest hot path.
        resistances[label] = 2 * max(r["resistance_ohm"] for r in wires)
    hv = resistances["Endpoint high-voltage branches"]
    lv = resistances["Endpoint low-voltage downleads"]
    hot_al = max(r["hot_bulk_resistivity_ohm_m"] for r in routes)
    root = 8 * hot_al / 120e-6 + 0.0006
    # The 14 m path length, 210 mm² trunk, 4 mm² tap and hot copper
    # resistivity below are project electrical design assumptions.
    seg_ohm = 2 * (14 / 13) * hot_al / 210e-6
    tap_ohm = 2 * 1.3 * 2.2e-8 / 4e-6
    measures = []
    for name, case in operating_cases(data):
        power = np.array(case["tile_rail_W"]).reshape(2, 13, 6)
        power[:, 0, [0, 2, 3, 5]] += 2.0
        # A tile is a constant-power load at 95.5% POL efficiency.
        loads = (power / .955).reshape(2, 13, 2, 3).transpose(0, 2, 1, 3)
        trunk_voltage = np.full((2, 2, 13), 48.0)
        for _ in range(60):
            node = trunk_voltage[:, :, :, None]
            tap = 2 * loads / (node + np.sqrt(node**2 - 4*tap_ohm*loads))
            branch = np.cumsum(tap.sum(axis=3)[:, :, ::-1], axis=2)[:, :, ::-1]
            endpoints = branch[:, :, 0]
            updated = 48 - (lv/2 * endpoints)[:, :, None] - np.cumsum(branch * seg_ohm, axis=2)
            if float(np.max(np.abs(updated - trunk_voltage))) < 1e-11:
                break
            trunk_voltage = updated
        module_input = endpoints * 48 / .98 / 2

        def amps(volts):
            return 2 * module_input / (volts + np.sqrt(volts**2 - 4*hv*module_input))

        fan_volts = brentq(lambda v: v + 2*np.sum(amps(v))*root - 1000, 900, 1000)
        amps_hv = amps(fan_volts)
        predictions = {
            "feeder_loss_W": (2 * amps_hv.sum())**2 * root,
            "fanout_loss_W": 2 * (amps_hv**2).sum() * hv,
            "downlead_loss_W": (endpoints**2).sum() * lv / 2,
            "leaf_trunk_loss_W": (branch**2).sum() * seg_ohm,
            "tile_tap_loss_W": (tap**2).sum() * tap_ohm,
            "max_downlead_A": endpoints.max() / 2,
            "min_tile_input_V": np.min(trunk_voltage[:, :, :, None] - tap * tap_ohm),
        }
        measures.extend((name + " " + k, case[k], float(v)) for k, v in predictions.items())
    a.pairs("Fitted cable paths under load", measures,
            "Independently solve the 48 V tile network and 1 kV feeder using the hottest fitted path "
            "in each voltage family. Include both poles and bolted contacts.", rtol=1e-6, atol=1e-6)


def design_envelope(a):
    """Record candid operating limits separately from arithmetic defects."""
    a.context("satellite", ANALYSIS, "satellite/analysis/operations.py", "satellite/analysis/service.py")
    data = a.read(ANALYSIS)
    reference = a.read(GENERATOR)
    goal = reference["P_named_load_W"]
    thermal = {k: data["cases"][k] for k in ("nominal", "full_burn")}
    failures = []
    voltage_model = data["string_IV"]
    string_count = data["route_bounds"]["cell_string"]["string_count"]
    source_rows = [("dispatch source W", data["computed_source_floor_W"],
                    string_count * voltage_model["limited_current_A"] * voltage_model["qualified_dispatch_voltage_V"])]
    for name, case in thermal.items():
        if case["rail_W"] < goal - 0.01:
            failures.append(name + ": package rail below nominal duty")
        if max(case["peak_endpoint_K"], case["peak_MPPT_K"]) > 350.00001 or case["peak_junction_K"] > 360.00001:
            failures.append(name + ": converter or package temperature")
        if case["peak_PV_K"] > data["load_rejection"]["nominal_loaded_limit_K"] + 1e-5:
            failures.append(name + ": PV operating temperature")
        if abs(case["whole_electrical_to_heat_and_exports_residual_W"]) > 1e-4:
            failures.append(name + ": whole-spacecraft power conservation")
        hot = case["local_string_heat"]
        site = hot["site_W"]*hot["cell_spreading_K_W"] + case["peak_PV_K"]
        string = data["route_bounds"]["cell_string"]
        ribbon = ((case["string_current_A"]/2)**2 * string["hot_copper_resistivity_ohm_m"]
                  * string["flat_link_length_m"]**2 / (8*hot["assumed_copper_k_W_mK"]*(.0016*.000060)**2))
        source_rows.extend([(name+" local silicon contact K", hot["worst_silicon_contact_K"], site),
                            (name+" detached ribbon peak K", hot["end_cooled_ribbon_peak_K"], site + ribbon),
                            (name+" available source headroom W", case["cell_source_headroom_W"],
                             data["computed_source_floor_W"] - case["gross_W"]),
                            (name+" MPPT input margin V", case["hot_string_voltage_margin_V"],
                             case["MPPT_input_V_lower_bound"]-string["mppt_minimum_input_V"])])
        if (site > data["load_rejection"]["nominal_loaded_limit_K"]
                or site + ribbon > hot["copper_screen_K"] or case["hot_string_voltage_margin_V"] <= 0):
            failures.append(name + ": local string temperature or controller input")
    a.pairs("PV string source capability and local thermal limits", source_rows,
            "Rebuild qualified dispatch from the string I–V point, dissipated heat from the local thermal "
            "resistance, and the input-voltage and source-headroom balances.")
    boot = data["deployment_and_structure"]
    for key in ("knocked_down_boom_factor", "knocked_down_strut_factor", "pin_shear_margin_ratio", "tongue_bearing_margin_ratio"):
        if boot[key] <= 1:
            failures.append("deployment: " + key)
    if min(boot["takeup_clearance_mm"], boot["three_pack_reserve_after_first_pair_Wh"],
           boot["abort_threshold_Nms"] - boot["paired_slew_residual_Nms"]) <= 0:
        failures.append("deployment: clearance, battery reserve or wheel impulse")
    if min(c["margin_dB"] for c in data["links"]["cases"]) <= 0:
        failures.append("crosslink: detected photons/bit")
    if data["steering"]["clear_reserve_m_s"] <= 0:
        failures.append("orbit: sustained clear-case propulsion reserve")
    a.row("KNOWN_LIMIT" if failures else "PASS", "Conditional electrical and mechanical design margins",
          "Calculate design margins assuming rated propulsion and thermal transport. Actual credited service is in the operating admission row. "
          "Environmental fault, endurance and hardware qualification remain separate.",
          {"unmet_design_targets": failures, "nominal_rail_W": thermal["nominal"]["rail_W"],
           "burn_rail_W": thermal["full_burn"]["rail_W"], "clear_reserve_m_s": data["steering"]["clear_reserve_m_s"]})


def station_wiring(a):
    path = "satellite/cad/mppt_wiring.json"
    mass_file = "satellite/materials/installed_register.json"
    a.context("satellite", path, mass_file, "satellite/cad/station.py")
    cut = a.read(path)
    densities = a.read("satellite/cad/params.yaml")["densities_kg_m3"]
    al = a.read("../params.yaml")["constants"]["aluminum_density_kg_m3"]
    # Material geometry in station.py: annular crimp hole, short stud and 0.8 mm jacket.
    lug = (20*10 - math.pi*2.2**2) * 1.5 * 1e-9 * al
    stud = math.pi * 2**2 * 7 * 1e-9 * densities["steel"]
    measures = [("lug and stud kg", cut["termination_each_kg"], lug + stud)]
    total = 0
    identifiers = set()
    for r in cut["station_paths"]:
        ids = (r["kind"], r["stage_half"], r["pole"])
        identifiers.add(ids)
        length = math.fsum(math.dist(p, q) for p, q in zip(r["path"], r["path"][1:])) / 1000
        d = 2 * math.sqrt(r["section_mm2"]/math.pi)
        core = length*r["section_mm2"]*1e-6*al
        jacket = length*math.pi*((d/2 + .8)**2 - (d/2)**2)*1e-6*densities["PI"]
        ohm = length*4.2e-8/(r["section_mm2"]*1e-6) + 2*r["contact_each_ohm"]
        measures.extend([(str(ids)+" cut m", r["length_m"], length), (str(ids)+" upper hot Ω", r["resistance_ohm"], ohm),
                         (str(ids)+" metal kg", r["core_kg"], core), (str(ids)+" jacket kg", r["jacket_kg"], jacket)])
        total += core + jacket + 2 * (lug + stud)
    parts = {r["name"]: r for r in a.read(mass_file)["parts"]}
    name = "Wing station split power leads"
    measures.extend([("single station kg", cut["per_station_kg"], total),
                     ("fitted station count", parts[name]["count"], cut["count"]),
                     ("installed mass kg", parts[name]["mass_kg"], total*cut["count"])])
    expected = {(bus, half, pole) for bus in ("input", "output") for half in (-1, 1) for pole in (-1, 1)}
    a.check("Split power station circuit completeness", identifiers == expected and len(expected) == len(cut["station_paths"]),
            "Verify both poles of each input and output path for each half of the converter.", {"distinct_paths": len(identifiers)})
    a.pairs("Split power station material and resistance", measures,
            "Recalculate installed branch lengths, aluminium, insulating stock, terminations and actual round-trip contact paths.")


def production_plates(a):
    from PIL import Image

    base = a.root / "satellite/cad/plates"
    views = ("deployed", "exploded", "section", "mechanisms", "optics", "pv_detail",
             "interfaces", "drawing", "joint_drawing")
    expected = [v + ".png" for v in views]
    manifest_file = "satellite/cad/plates/manifest.json"
    a.context("satellite", STEP, manifest_file, *["satellite/cad/plates/"+name for name in expected])
    absent = [name for name in expected if not (base/name).is_file()]
    if not (a.root/manifest_file).is_file():
        absent.append("manifest.json")
    if absent:
        a.row("KNOWN_LIMIT", "Satellite render and drawing delivery",
              "The professional visual review requires the complete drawing and render set and its source manifest.",
              {"missing": absent})
        return
    manifest = a.read(manifest_file)
    step_hash = digest(a.root/STEP)
    bad = [] if step_hash == manifest["step_sha256"] else ["manifest source STEP"]
    if digest(a.root/CAD_MASS) != manifest["cad_mass_report_sha256"]:
        bad.append("manifest CAD mass report")
    for filename, fingerprint in manifest["source_sha256"].items():
        if digest(base.parent/filename) != fingerprint:
            bad.append("render geometry source " + filename)
    rasters = {}
    for name in expected:
        path = base/name
        with Image.open(path) as im:
            im.load()
            rasters[name] = list(im.size)
            unique_colors = len(set(im.convert("RGB").resize((64, 64)).getdata()))
            if min(im.size) < 600 or unique_colors < 16 or digest(path) != manifest["plates"].get(name):
                bad.append(name)
    a.check("Satellite render and drawing delivery", not bad,
            "Reopen seven hardware plates and two dimensioned engineering sheets. Check the STEP and image "
            "fingerprints against the publication manifest. The critic reviews material appearance and view detail.",
            {"rasters": rasters, "invalid_or_stale": bad})


def secondary_materials(a):
    req = "satellite/cad/params.yaml"
    installed = "satellite/materials/installed_register.json"
    a.context("satellite", installed, req, "satellite/cad/mppt_wiring.json", ANALYSIS)
    assembly = a.read(installed)
    parts = {r["name"]: r for r in assembly["parts"]}
    gauge = a.read(req)["selective_finish"]
    thick = gauge["dry_gauge_mm"] * .001
    density = gauge["budget_density_kg_m3"]
    coating_rows = ("MPPT fin selective finish", "Endpoint fin selective finish", "Emitter finish and dielectric")
    # Two radiating faces on the installed 40 square metres of regulator fins,
    # 8 square metres of endpoint fins and 156 square metres of compute leaves.
    areas = (2 * 40., 2 * 8., 2 * a.read(HOST)["thermal_area_m2"])
    measured = [(label + " full-face kg", parts[label]["mass_kg"], area * thick * density)
                for label, area in zip(coating_rows, areas)]
    a.pairs("Selective coating coverage and carried dry mass", measured,
            "Multiply the two-face gross areas by the project dry gauge and density allowance.", atol=1e-5)
    route = a.read("satellite/cad/mppt_wiring.json")
    data = a.read(ANALYSIS)
    cut = route["station_paths"]
    resist = {kind: max(sum(s["resistance_ohm"] for s in cut if s["stage_half"] == side and s["kind"] == kind)
                        for side in (-1, 1)) for kind in ("input", "output")}
    measured = [(kind + " upper loop Ω", data["route_bounds"]["split_" + kind + "_loop_ohm"], r)
                for kind, r in resist.items()]
    for name, case in operating_cases(data):
        dc = case["gross_W"]
        # Twenty dual-channel stations receive power at the worst hot string voltage.
        channels = 2 * route["count"]
        voltage = data["minimum_hot_string_V"]
        pre = channels * (dc/channels/voltage)**2 * resist["input"]
        tap = dc**2*2*data["route_bounds"]["cassette_tap_m"]*4.2e-8/(100*voltage**2*8e-6)
        string = data["route_bounds"]["cell_string"]
        count = string["string_count"]
        current = dc/(count * voltage)
        cell_loss = (count * current**2 * string["internal_string_ohm"]
                     + count/5 * (5*current)**2 * string["cassette_collector_loop_ohm"])
        protection = count * (current*string["fuse_and_blocking_drop_V"] + current**2*string["fuse_resistance_ohm"])
        measured.extend([(name+" hot string A", case["string_current_A"], current),
                         (name+" cell ribbons, turns and rails W", case["cell_interconnect_loss_W"], cell_loss),
                         (name+" blocking and fuse W", case["cell_terminal_protection_loss_W"], protection)])
        before_output_lead = dc - pre - tap - cell_loss - protection - case["MPPT_loss_W"]
        post = channels * (before_output_lead/channels/1000.)**2 * resist["output"]
        measured.append((name + " split station leads W", case["split_station_leads_W"], pre + post))
    a.pairs("Split converter cable power and dissipation", measured,
            "Recalculate worst hot-loop drops for every installed channel at each solar-dispatch point.")


def thermal_saddles(a):
    schedule = "satellite/cad/saddles.json"
    installed = "satellite/materials/installed_register.json"
    a.context("satellite", schedule, installed, "satellite/cad/params.yaml")
    row = a.read(schedule)
    material = a.read("satellite/cad/params.yaml")["densities_kg_m3"]
    al = a.read("../params.yaml")["constants"]["aluminum_density_kg_m3"]
    aluminum = row["leaf_count"] * math.fsum(
        c["length_m"] * c["formed_Al_section_mm2"] * 1e-6 * al for c in row["cuts_per_leaf"])
    adhesive = row["leaf_count"] * math.fsum(
        c["length_m"] * c["adhesive_section_mm2"] * 1e-6 * material["CV2946"] for c in row["cuts_per_leaf"])
    installed_row = next(r for r in a.read(installed)["parts"] if r["name"] == row["row"])
    blank = 0.0
    for cut in row["cuts_per_leaf"]:
        outer = math.sqrt(cut["section_mm2"]/math.pi) + cut["jacket_mm"]
        neutral_arc = math.pi * (outer + .2 + .3/2)
        webs_and_feet = 2 * (cut["core_center_offset_mm"] - .6 - .2 + 5)
        blank += (neutral_arc + webs_and_feet) * .3 * 1e-6 * cut["length_m"] * al * row["leaf_count"]
    a.pairs("Leaf conductor saddle and bond stock", [
        ("folded aluminium kg", row["aluminium_kg"], aluminum), ("conductive adhesive kg", row["adhesive_kg"], adhesive),
        ("total saddle hardware kg", row["mass_kg"], aluminum + adhesive),
        ("flat aluminium stock allowance kg", installed_row["flat_aluminium_budget_kg"], blank),
        ("carried kg including the blank allowance", installed_row["mass_kg"], blank + adhesive),
        ("fitted kits", installed_row["count"], row["half_leaf_kits"]),
    ], "Weight fitted stock by actual developed length and repeated leaf count.")


def contacting_placements(left, right, tolerance_mm=0.02):
    """Exact minimum solid-to-solid gap after rejecting disjoint native STEP bounds."""
    import numpy as np
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    from OCP.TopLoc import TopLoc_Location

    def bounds(s):
        box = Bnd_Box()
        BRepBndLib.AddOptimal_s(s, box, False, False)
        return (*box.CornerMin().Coord(), *box.CornerMax().Coord())

    rhs = np.array([bounds(s) for s in right])
    edges = [[] for _ in left]
    measured = {}
    if not len(rhs):
        return edges
    for idx, shape in enumerate(left):
        limits = bounds(shape)
        possible = np.flatnonzero(np.all(
            (rhs[:, :3] <= np.array(limits[3:]) + tolerance_mm)
            & (rhs[:, 3:] >= np.array(limits[:3]) - tolerance_mm), axis=1))
        for match in possible:
            other = right[match]
            relative = shape.Location().Inverted().Multiplied(other.Location()).Transformation()
            pose = tuple(round(relative.Value(i,j), 7) for i in range(1,4) for j in range(1,5))
            key = (hash(shape.Located(TopLoc_Location())), hash(other.Located(TopLoc_Location())), pose)
            if key not in measured:
                tool = BRepExtrema_DistShapeShape(shape, other)
                if not tool.IsDone():
                    raise ValueError("OpenCascade could not measure a candidate load-path interface")
                measured[key] = tool.Value()
            if measured[key] <= tolerance_mm:
                edges[idx].append(int(match))
    return edges


def tile_load_paths(a, definitions, placements):
    """Reopen each link of the rack support; adjacency between tile edges is never a structural link."""
    from collections import defaultdict, deque
    roles = tile_hardware(definitions)
    hardware = {role: [s for name in masters for s in placements.get(name, [])] for role, masters in roles.items()}
    graph = defaultdict(set)
    def connect(first, second):
        edges = contacting_placements(hardware[first], hardware[second])
        for i, neighbors in enumerate(edges):
            for j in neighbors:
                graph[first, i].add((second, j))
                graph[second, j].add((first, i))
        return edges

    seals = connect("tile", "seal")
    washers = connect("tile", "washer")
    connect("washer", "bolt")
    connect("seal", "spacer")
    connect("spacer", "clip")
    connect("clip", "clip_bond")
    connect("clip_bond", "rail")
    connect("rail", "cross_bond")
    connect("cross_bond", "junction")
    connect("junction", "backbone_bond")
    connect("backbone_bond", "backbone")
    connect("rail", "cleat_bond")
    connect("cleat_bond", "cleat")
    connect("cleat", "arm")
    connect("arm", "adaptor")
    connect("adaptor", "hinge_out")
    fin_feet = connect("fin", "fin_foot")
    connect("fin_foot", "fin_stay")
    connect("fin_stay", "fin_clamp")
    connect("fin_clamp", "fin_bond")
    connect("fin_bond", "backbone")
    connect("hinge_in", "shoe")
    connect("shoe", "diagonal")
    connect("diagonal", "strap")
    connect("strap", "hub")

    # Follow the rigid structure backwards from an actual output flange. Stop
    # before crossing a faceplate, so neighbouring tiles cannot bridge a gap.
    def reachable(starts, blocked=()):
        seen, queue = set(starts), deque(starts)
        while queue:
            current = queue.popleft()
            for node in graph[current]:
                if node[0] not in blocked and node not in seen:
                    seen.add(node)
                    queue.append(node)
        return seen
    anchored = reachable([("hinge_out", i) for i in range(len(hardware["hinge_out"]))], {"tile", "washer", "bolt", "fin"})
    on_hub = reachable([("hub", i) for i in range(len(hardware["hub"]))])
    failures = []
    total = len(hardware["tile"])
    for i in range(total):
        if len(seals[i]) != 4 or len(washers[i]) != 4:
            failures.append((i, "four distinct bearing locations"))
        elif any(("seal", s) not in anchored for s in seals[i]):
            failures.append((i, "attachment does not reach a supported crossmember"))
        elif any(not any(n[0] == "bolt" for n in graph["washer", w]) for w in washers[i]):
            failures.append((i, "missing bolt bearing on a mounted washer"))
    free_rails = [i for i in range(len(hardware["rail"])) if ("rail", i) not in anchored]
    free_hinges = [i for i in range(len(hardware["hinge_in"])) if ("hinge_in", i) not in on_hub]
    free_fins = [i for i, feet in enumerate(fin_feet)
                 if len(feet) != 2 or any(("fin_foot", j) not in anchored for j in feet)]
    wanted = a.read(HOST)["thermal_area_m2"]
    ok = (total == wanted and len(hardware["hinge_in"]) == len(hardware["hinge_out"]) == 4
          and len(hardware["rail"]) == 28 and len(hardware["fin"]) == 8 and not free_fins
          and not failures and not free_rails and not free_hinges)
    a.check("Every fitted compute tile has a four-point path into supported leaf framing", ok,
            "Measure transformed STEP solid contacts to 0.02 mm, including both faces of structural bond sleeves. "
            "Trace the tile, seal, standoff and rail network to each moving hinge and its fixed mount into the hub.",
            {"tiles": total, "failed_tiles": len(failures), "examples": failures[:8],
             "unattached_crossmembers": free_rails, "unanchored_fixed_hinges": free_hinges, "unsupported_fins": free_fins,
             "hardware_counts": {k: len(v) for k, v in hardware.items()}})


def tile_hardware(definitions):
    """Name the fitted interface roles using the part definitions in the STEP declaration."""
    prefixes = {
        "tile":"Radiating tile faceplate", "seal":"Tile isolation seal", "washer":"Tile bearing washer",
        "bolt":"Tile captive through-bolt", "spacer":"Tile through spacer", "clip":"Keyed tile rail collar",
        "clip_bond":"Panel collar bond", "rail":"Leaf transverse rail", "cross_bond":"Crossrail saddle bond",
        "junction":"Orthogonal tube saddle", "backbone_bond":"Backbone saddle bond", "backbone":("Leaf composite backbone","Trimmed inboard backbone"),
        "cleat_bond":"Hinge cleat bond", "cleat":"Hinge root rail cleat", "arm":"Leaf root arm",
        "fin":"Converter dry radiator fins", "fin_foot":"Endpoint fin mounting foot", "fin_stay":"Endpoint fin stay",
        "fin_clamp":"Endpoint stay clamp", "fin_bond":"Endpoint stay bond",
        "adaptor":"Moving leaf hinge adaptor", "hinge_out":"Leaf root hinge and service actuator / upper output flange",
        "hinge_in":"Leaf root hinge and service actuator / base bearing cup", "shoe":"Fixed leaf bearing shoe",
        "diagonal":"Fixed leaf root diagonal", "strap":"Hub joint backing strap", "hub":"Flanged frame side",
    }
    return {role: {d["name"] for d in definitions if d["name"].startswith(prefix)}
            for role, prefix in prefixes.items()}


def feed_and_admission(a):
    from scipy.constants import Stefan_Boltzmann as sigma
    a.context("satellite", ANALYSIS, "satellite/analysis/operations.py", "satellite/cad/params.yaml")
    data = a.read(ANALYSIS)
    full = data["cases"]["full_burn"]
    feed = full["feed_and_header_screen"]
    cfg = a.read("satellite/cad/params.yaml")["mg_feed"]
    temp = cfg["evaporator_temperature_K"]
    M, R = .024305, 8.314462618
    lengths = [cfg[k]*.001 for k in ("vapor_line_length_limit_mm", "throat_length_mm")]
    diams = [cfg[k]*.001 for k in ("vapor_bore_mm", "throat_id_mm")]
    pressure, out = feed["source_debited_Pa"], feed["maximum_head_pressure_Pa"]
    molecular_resistance = sum(
        (1+3*l/(4*d)) / (math.pi*(d/2)**2 * math.sqrt(M/(2*math.pi*R*temp)))
        for l,d in zip(lengths,diams))
    molecular = 1e6*.60*(pressure-out)/molecular_resistance
    viscous = 1e6*.5*math.pi*M*(pressure**2-out**2)/(256*4e-5*R*temp*sum(l/d**4 for l,d in zip(lengths,diams)))
    prop = a.read("collector/params.yaml")["round3_industrial"]
    g0 = a.read("../params.yaml")["constants"]["g0_m_s2"]
    needed = 2*feed["jet_W"]/(prop["Mg_Isp_s"]*g0)**2
    hot, cold = feed["wall_minimum_K"], 320.
    wall_area = math.pi/4*(cfg["ceramic_break_od_mm"]**2-cfg["ceramic_break_id_mm"]**2)*1e-6
    conductive = 2.5*wall_area*(hot-cold)/(cfg["ceramic_break_length_mm"]*.001)
    bare = feed["bellows_unshielded_m2"]+feed["evaporator_unshielded_m2"]
    heat = (sigma*(hot**4-cold**4)*(bare*feed["assumed_unshielded_emittance"]
            + (cfg["hot_surface_area_limit_m2"]-bare)*feed["assumed_fixed_emittance"])
            + conductive + needed*feed["outlet_specific_energy_J_kg"] + 5)
    section = (.455-.438)/2*.006
    radius = (.455+.438)/4
    angle = math.atan2(115,192)
    lengths = [max(.001,radius*f-.050) for f in (angle, math.pi/2-angle)]
    hoop = 1/sum(160*section/l for l in lengths)
    measures = [("molecular Mg flow mg/s", feed["factored_molecular_capacity_mg_s"], molecular),
                ("continuum Mg flow mg/s", feed["factored_continuum_capacity_mg_s"], viscous),
                ("required Mg flow mg/s", feed["required_magnesium_mg_s"], needed*1e6),
                ("heater and feed W", feed["heater_and_feed_W"], heat),
                ("standby residual W", feed["hot_standby_left_W"], feed["standby_input_limit_W"] - heat),
                ("heat collector hoop K/W", feed["hoop_optimistic_parallel_K_W"], hoop)]
    for case in feed["cases"]:
        available = max(0,(feed["PPU_limit_K"] - case["ideal_pipe_root_K"]) / (feed["PPU_path_K_W"]+hoop))
        measures.append((str(case["live_petals"])+"-petal admissible electronics W",
                         case["PPU_limit_through_counted_path_W"], available))
    a.pairs("Magnesium feed throughput, standby and processor cooling", measures,
            "Calculate mass flow in two limiting regimes, radiation from exposed and shielded areas, "
            "thermal-break conduction and the parallel hoop path to the cold saddles.")
    if heat > feed["standby_input_limit_W"] or feed["cases"][0]["PPU_limit_through_counted_path_W"] < feed["PPU_W"]:
        status = data["operating_admission"]
        rejected = (status["qualified_continuous_spacecraft_service_W"] == 0 and status["qualified_hot_pod_thrust_N"] == 0
                    and status["reserve_if_propulsion_inhibited_m_s"] < 0)
        a.row("KNOWN_LIMIT" if rejected else "FAIL", "Integrated operating admission",
              "The hot feed exceeds standby input and the cold hoop cannot carry full rated processor dissipation. "
              "Continuous spacecraft service also depends on the measured deck-to-shield conductance.",
              {"heat_demand_W": heat, "standby_available_W": feed["standby_input_limit_W"],
               "PPU_required_W": feed["PPU_W"], "four_petal_PPU_capacity_W": feed["cases"][0]["PPU_limit_through_counted_path_W"],
               "admitted_service_W": status["qualified_continuous_spacecraft_service_W"], "admitted_thrust_N": status["qualified_hot_pod_thrust_N"],
               "impulse_margin_without_propulsion_m_s": status["reserve_if_propulsion_inhibited_m_s"]})
