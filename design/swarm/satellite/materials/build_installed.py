"""Assemble the candidate installed register from the released article and its routed changes."""
import argparse
import json
import math
from collections import defaultdict
from pathlib import Path

from build import HERE, close, make_register, read
from cad_balance import attach_cad
from finish_and_station import add_finishes, add_station
from saddle_budget import add_saddles
from support_budget import add_supports, add_generator_fittings

CAD = HERE.parent / "cad"
REGISTER = HERE / "installed_register.json"
HV = "Endpoint high-voltage branches"
LV = "Endpoint low-voltage downleads"
AL = 2700.0
PI = 1420.0
STEEL = 7800.0  # All three are project design densities in kg/m3.
CONSTRUCTION = {
    HV: (
        "Two independently sleeved electrical-grade aluminium poles, aluminium lug palms, steel studs and retaining heads, polyimide boots.",
        "Cut wire to the developed path and crimp each lug. Add the boot and sleeve, then measure hot drop and test branch isolation under voltage.",
        "Hub protected feeder fanout to one isolated endpoint converter. The two poles terminate separately at the rail and converter.",
        "A conductor-to-frame fault can energize the harness. Open the upstream protected feed, verify discharge, and inhibit restart until branch isolation is established.",
        "Feeder input minus input at the converter is the two-pole hot I²R loss including both contacts on each pole. Heat enters wire supports and lug landings.",
    ),
    LV: (
        "Two separately insulated electrical-grade aluminium poles with bolted aluminium palms, steel retention hardware and polyimide boots.",
        "Form and sleeve the pair to the converter and trunk landings. Fit the studs, torque the terminals, then test hot voltage drop and current sharing.",
        "One endpoint converter to the positive and return trunks of its own upper or lower half-leaf circuit.",
        "An open downlead transfers current to its parallel converter. Limit rail demand to the measured surviving path rating and isolate a shorted circuit.",
        "Endpoint output minus delivered half-leaf input is the pair's hot I²R loss including both contacts at each pole. The downlead and lug mounts conduct the heat to the rack.",
    ),
}


def terminal_masses(route):
    """Volumes of lug palm less clearance hole, stud, head and insulator boot, all mm3."""
    small = route["family"] == HV
    length, width, thickness, bolt = (16, 8, 1.2, 3) if small else (32, 22, 3, 6)
    disk = lambda diameter: math.pi * diameter**2 / 4
    conductor_diameter = math.sqrt(4 * route["section_mm2"] / math.pi)
    aluminium = (length * width - disk(bolt + .4)) * thickness * AL
    steel = (disk(bolt) * (thickness + 5) + disk(bolt * 1.8) * bolt * .55) * STEEL
    polyimide = (disk(conductor_diameter + 5) - disk(conductor_diameter + 2)) * 12 * PI
    masses = {name: quantity * 1e-9 for name, quantity in
              [("Al", aluminium), ("steel", steel), ("polyimide", polyimide)]}
    close(sum(masses.values()), route["termination_each_kg"], f"{route['family']} terminal mass")
    return masses


def branch_part(family, routes):
    circuits = defaultdict(list)
    materials = defaultdict(float)
    resistances = {}
    for route in routes:
        circuit = (route["leaf"], route["half"], route["station"])
        circuits[circuit].append(route)
        length = math.fsum(math.dist(a, b) for a, b in zip(route["path"], route["path"][1:])) / 1000
        area = route["section_mm2"] * 1e-6
        close(length, route["length_m"], f"{family} developed length")
        diameter = math.sqrt(4 * area / math.pi)
        thickness = route["wall_mm"] / 1000
        core = length * area * AL
        sleeve = math.pi * (diameter + thickness) * thickness * length * PI
        close(core, route["conductor_kg"], f"{family} aluminium")
        close(sleeve, route["insulation_kg"], f"{family} insulation")
        materials["Al"] += core
        materials["polyimide"] += sleeve
        for stock, each in terminal_masses(route).items():
            materials[stock] += 2 * each
        bulk = length * route["hot_bulk_resistivity_ohm_m"] / area
        r = bulk + 2 * route["contact_each_ohm"]
        close(r, route["resistance_ohm"], f"{family} conductor resistance")
        resistances[(*circuit, route["pole"])] = r
    if len(routes) != 16 or len(circuits) != 8:
        raise ValueError(f"{family} needs two poles for each of eight independent endpoints")
    variants = []
    for key, pair in sorted(circuits.items()):
        if sorted(r["pole"] for r in pair) != [-1, 1]:
            raise ValueError(f"{family} unpaired circuit {key}")
        variants.append({
            "leaf": key[0], "half": key[1], "station": key[2],
            "signed_pole_lengths_m": {str(r["pole"]): r["length_m"] for r in pair},
            "pair_mass_kg": sum(r["conductor_kg"] + r["insulation_kg"] + 2*r["termination_each_kg"] for r in pair),
            "round_trip_resistance_ohm": sum(resistances[(*key, r["pole"])] for r in pair),
        })
    total = math.fsum(materials.values())
    close(total, math.fsum(v["pair_mass_kg"] for v in variants), family)
    material, make, interface, failure, energy = CONSTRUCTION[family]
    key = "endpoint_hv_branch" if family == HV else "endpoint_lv_downlead"
    reference = "satellite/cad/routing.json"
    return {
        "id": "host/" + family, "name": family, "assembly": "host", "subsystem": "endpoint distribution",
        "source": reference + " / routes / family=" + family, "cad_reference": reference,
        "geometry": f"Each signed pole has {routes[0]['section_mm2']:g} mm² aluminium and a {routes[0]['wall_mm']:g} mm polyimide jacket. Each end has a lug, stud, head and boot. Lengths are listed by fitted circuit.",
        "construction": material, "candidate_stock": material, "count": len(variants),
        "unit_mass_kg": total / len(variants), "unit_mass_basis": "Mean of the individually routed pairs. Each fitted unit mass is in circuit_variants.",
        "mass_kg": total, "recipe_key": "as-drawn route", "composition_mass_fraction": {n: m/total for n, m in materials.items()},
        "make": make, "interface": interface, "failure_response": failure, "energy_path": key,
        "circuit_variants": variants,
    }, energy


def procurement_basis():
    """Build the pre-readback engineering estimate from procurement and cut schedules."""
    document = make_register()
    release = document["mass_balance_kg"].copy()
    rows = {part["name"]: part for part in document["parts"]}
    changes = []
    routes = read(CAD / "routing.json")["routes"]
    if set(r["family"] for r in routes) != set(CONSTRUCTION):
        raise ValueError("Unexpected route family")
    for family in CONSTRUCTION:
        members = [r for r in routes if r["family"] == family]
        part, path = branch_part(family, members)
        rows[family] = part
        document["energy_paths"][part["energy_path"]] = path
        changes.append({"id": part["id"], "old_count": 0, "new_count": part["count"], "old_mass_kg": 0,
                        "new_mass_kg": part["mass_kg"], "reason": part["interface"]})
    trunk = rows["Leaf distribution trunk conductors"]
    sleeve = rows["Hub to leaf harness insulation"]
    for part in [trunk, sleeve]:
        previous = {"old_mass_kg": part["mass_kg"], "old_count": part["count"]}
        part["count"] = 8
        part["cad_reference"] = "satellite/cad/components.py / leaf"
        if part is trunk:
            part["geometry"] = "One 210 mm² × 14 m aluminium pole. Each of the four half-leaves carries positive and return poles."
            part["unit_mass_kg"] = 210e-6 * 14 * AL
            part["interface"] = "Two endpoint downlead pairs feed each half-leaf's positive and return trunks, each serving thirty-nine tile branches."
            reason = "Divide the original stock into separate circuits above and below the leaf centreline."
        else:
            d = math.sqrt(4 * 210e-6 / math.pi)
            t = .001
            part["geometry"] = "One 14 m polyimide sleeve around a 210 mm² round aluminium pole, with 1 mm radial wall."
            part["unit_mass_kg"] = 14 * math.pi * (d + t) * t * PI
            reason = "Cover the complete circumference of eight smaller poles with the specified wall."
        part["mass_kg"] = part["count"] * part["unit_mass_kg"]
        changes.append({"id": part["id"], **previous, "new_mass_kg": part["mass_kg"],
                        "new_count": part["count"], "reason": reason})

    # Check the redesigned wing circuits using the independent pin-to-pin route
    # length, conductor stock and true annular sleeve section for every pole.
    tap = rows["Local cassette tap pair"]
    wing_hv = rows["Wing HV trunk pair"]
    insulation = rows["Trunk and tap insulation"]
    tap_length = 7.25
    hv_length = 27.48968084
    wall = .0008
    sleeve_volume = math.fsum(
        poles * length * math.pi * (math.sqrt(4 * section / math.pi) + wall) * wall
        for poles, length, section in [(200, tap_length, 8e-6), (8, hv_length, 30e-6)]
    )
    revised_wire = [
        (tap, 200 * tap_length * 8e-6 * AL, "Two 7.25 m × 8 mm² aluminium conductors per cassette tap."),
        (wing_hv, 8 * hv_length * 30e-6 * AL, "Two 27.48968 m × 30 mm² aluminium conductors per wing."),
        (insulation, sleeve_volume * PI, "0.8 mm radial polyimide wall around 200 tap conductors and eight wing-to-hub trunk conductors."),
    ]
    for part, kg, geom in revised_wire:
        before = part["mass_kg"]
        changes.append({"id": part["id"], "old_count": part["count"], "new_count": part["count"],
                        "old_mass_kg": before, "new_mass_kg": kg,
                        "reason": "Reroute the power conductors to conversion stages at the outer collector edge."})
        part.update({"geometry": geom, "mass_kg": kg, "unit_mass_kg": kg / part["count"],
                     "cad_reference": "satellite/cad/components.py / wing and spacecraft"})
    rows["MPPT radiating fins"]["geometry"] = "2 m × 0.5 m × 0.7 mm per fin. The forty fins lie coplanar with the canted PV at the outboard wing edge."
    rows["MPPT radiating fins"]["construction"] = "Aluminium sheet. The outboard placement controls radiation exchange with the PV wing. The thermal model accounts for direct solar exposure."
    rows["MPPT radiating fins"]["make"] = "Cut the sheet and apply the radiating finish. Clamp its heat-spreading pad at the outboard wing station and verify view and temperature in that pose."
    rows["MPPT radiating fins"]["cad_reference"] = "satellite/cad/components.py / wing"
    rows["Regulated 1 kV to 48 V converter"]["geometry"] = "Eight converter cassettes, each distributed across four 180 × 120 mm contact zones on its graphite-backed fin."
    rows["Regulated 1 kV to 48 V converter"]["interface"] = "One protected high-voltage feed and low-voltage downlead pair per cassette. Four thermal contact zones couple its distributed stages to one spreader."
    rows["Regulated 1 kV to 48 V converter"]["cad_reference"] = "satellite/cad/components.py / leaf"
    rows["Pod radiator coating and root clamps"]["construction"] = "The coated aluminium petal faces radiate to space. A metallic saddle and bolted root header distribute heat by direct contact to the independent titanium pipes."
    rows["Pod radiator coating and root clamps"]["interface"] = "Pod base and graphite strap to the machined saddle, each sealed pipe and the petal root. The header conducts heat through solid metal."
    rows["Pod radiator coating and root clamps"]["make"] = "Machine pipe grooves and flat contact lands in the root fitting, then fit captive clamps and mask them before coating the petal. Proof-load the clamp and measure its interface conductance under thermal cycling."
    rows["Water charge in heat pipes"]["interface"] = "One isolated charge in the wick and vapour space of each titanium pod pipe. A puncture releases the contents of that pipe. The compute rack and the pod header each conduct heat through dry solid interfaces."
    rows["Tether points guide saddles fasteners"]["construction"] = "Stainless captive fasteners and insulating polyimide saddles clamp the cassette harness. The bolts react clamp preload and the saddles protect the wire insulation."
    rows["Hub yoke and panel frames"]["construction"] = "Aluminium alloy panels accept the wing-root load through CFRP yoke struts and metallic threaded fittings."
    rows["Wing root gimbal and bearing"]["construction"] = "Aluminium carrier, titanium clevis cheeks, steel pin, captive nut and thrust retainers at the root. The fitted pin and bearing seats establish the rotation axis."
    socket = rows["Grapple sockets and mating guides"]
    old_sockets = socket["mass_kg"]
    socket["unit_mass_kg"] = math.pi * (.080**2 - .072**2) / 4 * .14 * 4430.
    socket["mass_kg"] = socket["count"] * socket["unit_mass_kg"]
    socket["unit_mass_basis"] = "Annular titanium stock using the source drawing outer diameter 80 mm, wall 4 mm and length 140 mm. Density 4430 kg/m³ is a project design ASSUMPTION."
    changes.append({"id": socket["id"], "old_count": socket["count"], "new_count": socket["count"],
                    "old_mass_kg": old_sockets, "new_mass_kg": socket["mass_kg"],
                    "reason": "Correct the released unit estimate from the specified hollow titanium dimensions."})
    billet = rows["Magnesium feedstock"]
    old_fill = billet["mass_kg"]
    billet["unit_mass_kg"] = 32.
    billet["mass_kg"] = billet["unit_mass_kg"] * billet["count"]
    billet_length_m = billet["unit_mass_kg"] / (1740 * math.pi * .1**2)
    billet["geometry"] = f"One 200 mm diameter × {billet_length_m * 1000:.3f} mm long billet per cartridge. Project magnesium density 1740 kg/m³, 10% unavailable heel."
    billet["candidate_stock"] = "Unalloyed magnesium propellant, weighed before cartridge assembly."
    changes.append({"id": billet["id"], "old_count": billet["count"], "new_count": billet["count"],
                    "old_mass_kg": old_fill, "new_mass_kg": billet["mass_kg"],
                    "reason": "Restore delivered impulse margin after charging the installed radiator finish and routed wiring."})
    add_station(rows, changes, CAD)
    add_finishes(document, rows, changes)
    add_saddles(document, rows, changes, CAD)
    add_supports(rows, changes)
    add_generator_fittings(rows, changes)
    return document, rows, changes, release


def installed():
    document, rows, changes, release = procurement_basis()
    document["cad_reconciliation"] = attach_cad(rows, changes, CAD)
    coating = document["coating"]
    coating_rows = [r for r in document["cad_reconciliation"]["rows"] if r["id"] in {
        "generator/MPPT fin selective finish", "host/Endpoint fin selective finish", "host/Emitter finish and dielectric",
    }]
    face_areas = {}
    for r in coating_rows:
        name = r["id"].split("/", 1)[1]
        part = rows[name]
        if set(r["as_drawn_material_kg"]) != {"AZ410"} or r["assigned_equipment_kg"] != 0:
            raise ValueError(f"Coating geometry/material mismatch: {name}")
        area = r["as_drawn_stock_kg"] / coating["allocated_areal_mass_kg_m2"]
        if not 0 < area <= part["finish_gross_area_m2"] + 1e-6:
            raise ValueError(f"Invalid as-drawn coating area: {name}")
        face_areas[name] = {
            "CAD_coated_m2": area, "gross_m2": part["finish_gross_area_m2"],
            "masked_m2": part["finish_gross_area_m2"] - area,
            "geometry_mass_kg": r["as_drawn_stock_kg"],
        }
    coating["as_drawn_finish_by_component"] = face_areas
    if len(face_areas) != 3:
        raise ValueError("All three coated substrate groups require a STEP readback")
    coating["as_drawn_coverage_m2"] = math.fsum(p["CAD_coated_m2"] for p in face_areas.values())
    document["configuration"] = "Current-grade 48 V four-wing collector and customer with wing-edge MPPTs and separately fed upper and lower half-leaves."
    document["parts"] = list(rows.values())
    document["operating_case_reference"] = "satellite/analysis/results.json"
    document["operating_case_fields"] = {
        "pv": ["cases/nominal/gross_W", "cases/nominal/peak_PV_K"],
        "frame": ["deployment_and_structure/required_power_per_drum_W", "deployment_and_structure"],
        "hotel": ["cases/nominal/house_and_prop_bus_W", "cases/nominal/hub/heat_to_shield_W"],
        "hotel_sink": ["cases/nominal/hub"],
        "tap": ["cases/nominal/generator_wires_W"], "trunk": ["cases/nominal/generator_wires_W"],
        "mppt": ["cases/nominal/MPPT_loss_W", "cases/nominal/peak_MPPT_K"],
        "mppt_sink": ["cases/nominal/MPPT_loss_W", "cases/nominal/peak_MPPT_K"],
        "vane": ["steering/mean_vane_radial_N"], "vane_frame": ["steering/mean_vane_radial_N"],
        "trim": ["cases/nominal/control_heat_W", "steering"],
        "pod": ["cases/full_burn/propulsion"], "pod_stock": ["cases/full_burn/propulsion"],
        "pod_sink": ["cases/full_burn/propulsion/waste_W", "cases/full_burn/pod_skin_max_K"],
        "feeder": ["cases/nominal/feeder_loss_W"],
        "endpoint": ["cases/nominal/max_converter_input_W", "cases/nominal/endpoint_and_fanout_heat_W"],
        "endpoint_sink": ["cases/nominal/endpoint_and_fanout_heat_W", "cases/nominal/peak_endpoint_K"],
        "leaf_wire": ["cases/nominal/leaf_trunk_loss_W", "cases/nominal/tile_tap_loss_W"],
        "pol": ["cases/nominal/tile_and_distribution_heat_W", "cases/nominal/rail_W"],
        "rail": ["cases/nominal/tile_rail_W", "cases/nominal/peak_junction_K"],
        "switch": ["cases/nominal/house_and_prop_bus_W", "cases/nominal/tile_and_distribution_heat_W"],
        "leaf_sink": ["cases/nominal/tile_and_distribution_heat_W", "cases/nominal/peak_plate_K"],
        "endpoint_hv_branch": ["cases/nominal/fanout_loss_W"], "endpoint_lv_downlead": ["cases/nominal/downlead_loss_W"],
    }
    document["source_release_mass_balance_kg"] = release
    document["changes"] = changes
    # Carried mass preserves every source allowance and adds reproducible stock overruns.
    wet = {}
    for assembly in ["generator", "host"]:
        wet[assembly] = math.fsum(p["mass_kg"] for p in rows.values() if p["assembly"] == assembly)
    propellant = rows["Magnesium feedstock"]["mass_kg"]
    wet["pair_wet"] = wet["generator"] + wet["host"]
    wet["mg_propellant"] = propellant
    wet["generator_dry"] = wet["generator"] - propellant
    wet["pair_dry"] = wet["pair_wet"] - propellant
    close(wet["pair_wet"] - release["pair_wet"], sum(c["new_mass_kg"] - c["old_mass_kg"] for c in changes), "change account")
    totals = defaultdict(float)
    for part in rows.values():
        for stock, fraction in part["composition_mass_fraction"].items():
            totals[stock] += part["mass_kg"] * fraction
        close(sum(part["composition_mass_fraction"].values()), 1, part["id"])
    close(sum(totals.values()), wet["pair_wet"], "installed materials")
    document["procurement_material_totals_kg"] = dict(sorted(totals.items()))
    document["mass_balance_kg"] = wet
    return document


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=REGISTER)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--procurement-basis", action="store_true",
                        help="Export the independent design-to figures before evaluating the STEP stock")
    args = parser.parse_args()
    if args.procurement_basis:
        if args.output == REGISTER:
            args.output = HERE / "procurement_basis.json"
        document, rows, _, _ = procurement_basis()
        result = {
            "basis": "Current purchase and routing design targets before STEP stock readback. All unsourced amounts are design ASSUMPTIONS.",
            "parts": [{k: row[k] for k in ["id", "assembly", "subsystem", "count", "unit_mass_kg", "mass_kg"]} for row in rows.values()],
            "mass_balance_kg": {"pair_wet": math.fsum(r["mass_kg"] for r in rows.values())},
            "coating": document["coating"],
        }
    else:
        result = installed()
    content = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if args.check:
        if args.output.read_text() != content:
            raise SystemExit(f"Stale installed register: {args.output}")
    else:
        args.output.write_text(content)
    print(f"{len(result['parts'])} installed rows, {result['mass_balance_kg']['pair_wet']:.6f} kg")


if __name__ == "__main__":
    main()
