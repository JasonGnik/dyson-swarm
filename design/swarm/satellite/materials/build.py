"""Reconcile the selected generator and 48 V customer with released procurement data."""
import argparse
import csv
import json
import math
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SWARM = HERE.parents[1]
COLLECTOR = SWARM / "collector"
REGISTER = HERE / "register.json"
SOURCES = {
    "ROSA": "https://www.nasa.gov/directorates/stmd/impact-story-roll-out-solar-arrays/",
    "mechanisms": "https://www.nasa.gov/smallsat-institute/sst-soa/structures-materials-and-mechanisms/",
    "thermal": "https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/",
    "IKAROS": "https://www.jaxa.jp/press/2010/07/20100723_ikaros_e.html",
    "Mg discharge": "https://digitalcommons.mtu.edu/michigantech-p/13906/",
    "optical communications": "https://www.nasa.gov/smallspacecraft/pathfinder-technology-demonstrator/",
}
# Each key identifies the actual sink/load at the system level. Multiple parts can be
# in series along a single path. Adding these entries as individual loads would duplicate power.
ENERGY = {
    "pv": "Power-producing laminate and its cell protection. Incident sunlight divides among reflection, cell DC and heat. The PV front/back surfaces radiate and exchange infrared with the rack.",
    "frame": "No independent steady electrical load. Conducts absorbed sunlight and heat from mating structures. Deployment drives, their friction and transient electrical draw belong to the deployment operation.",
    "hotel": "Housekeeping, avionics or mechanism drive. The low-voltage bus supplies these loads. Dissipation leaves through the equipment mounts, hub emitter or local actuator housing. Drive input depends on mode.",
    "hotel_sink": "Passive hub thermal sink and insulation. Receives structure and avionics heat through mounting paths and emits to space.",
    "tap": "Pre-converter cassette branch. Electrical input and output differ by resistive heating in the taps and contacts. Dissipation goes to the harness, supports and surroundings.",
    "mppt": "PV-side maximum-power-point converter input and high-voltage output. Conversion loss enters the cold spreader and graphite-backed fins.",
    "mppt_sink": "Passive rejection of MPPT conversion loss. The cold plate and graphite spreader conduct the same heat to the fins and then to space.",
    "trunk": "Post-converter generator trunk. Resistive heating goes to lead, dielectric and support. Insulation draws no independent operating power.",
    "vane": "Incident sunlight divides into reflected flux and direct absorption. Absorbed power reradiates from both faces. The film draws no drive current.",
    "vane_frame": "Passive vane support. Absorbed sunlight and bearing conduction leave through the structure and by radiation.",
    "trim": "Vane actuation and feedback. The dedicated trim allocation covers drive current, sensors and loom loss. Local electronics and structure reject heat.",
    "pod": "Shared pod drive, processor, head and feeder. During thrust, bus input divides between exhaust kinetic power and waste heat. Waste reaches the pod structure, straps and petals.",
    "pod_stock": "Feedstock or container has no separately commanded electrical load. Heater power comes from the pod supply. Heated feedstock and exhaust cross the thruster thermal boundary.",
    "pod_sink": "Passive pod heat-rejection path. Straps, pipes and working fluid transfer source heat to the common radiator petals. Each petal radiates from both faces.",
    "feeder": "Customer root conductor and contacts. Feeder loss is hot wire plus terminal resistance. Heat leaves through the wire and disconnect structures.",
    "endpoint": "Regulated HV-to-leaf power converter. Its input minus low-voltage output enters the independent endpoint fin.",
    "endpoint_sink": "Passive endpoint heat path through clamped graphite to separate fins. The converter loss is counted once at the converter.",
    "leaf_wire": "Low-voltage trunk and tile taps. Resistive loss enters the leaves. Insulating sleeves convey heat and draw no independent electrical load.",
    "pol": "Low-voltage distribution supplies local conversion and memory. Package rail output and local conversion losses ultimately heat the leaf.",
    "rail": "Package rail input is the compute load. It dissipates at the die and transfers through the lid, TIM and faceplate to space.",
    "leaf_sink": "Passive compute-leaf heat rejection. Faceplates radiate electronics heat plus absorbed sunlight and net infrared exchange with the wings.",
    "switch": "Host data-service load on powered leaf taps. Service electronics reject heat into their mounting leaves and their allocation belongs to the total housekeeping budget.",
}
CAD_DETAILS = {
    "PV cassette": "si_coupon", "photon control": "photon_vane",
    "metal propulsion": "mg_propulsion_pod", "local compute host": "compute_host",
}
TILE_PARTS = {
    "Radiating tile faceplate", "Emitter finish and dielectric", "Tile ribs and keyed clips",
    "Solid TIM and copper spreader", "Compute package", "Card SRAM local POL and board",
}
CANDIDATE_STOCK = {
    "Al": "6061-T6 for machined or extruded structure",
    "Cu": "Annealed oxygen-free high-conductivity copper",
    "PI": "Aromatic polyimide film or wire insulation",
    "steel": "Austenitic stainless wire or sheet per fitted hardware",
    "Ti": "Ti-6Al-4V for loaded fittings",
    "CFRP": "Continuous carbon-fibre/epoxy laminate",
    "graphite": "In-plane oriented pyrolytic graphite",
    "Mg": "Unalloyed magnesium propellant",
}
STOCK_EXCEPTIONS = {
    "Vane reflective foil": "Annealed 1000-series aluminium foil",
    "Local cassette tap pair": "Electrical-conductor aluminium",
    "Wing HV trunk pair": "Electrical-conductor aluminium",
    "Propulsion HV feeder pair": "Electrical-conductor aluminium",
    "Root to endpoint conductor": "Electrical-conductor aluminium",
    "Leaf distribution trunk conductors": "Electrical-conductor aluminium",
    "Sealed Ti water heat pipe and wick": "Commercially pure titanium tube and screen",
    "Radiating tile faceplate": "Flat aluminium alloy sheet",
    "Hub yoke and panel frames": "Aluminium alloy frame with CFRP struts",
    "Wing root gimbal and bearing": "Aluminium bearing carrier and Ti clevises with steel pins and fasteners",
}


def read(path):
    return json.loads(path.read_text())


def close(value, target, context):
    if not math.isclose(value, target, abs_tol=1e-8, rel_tol=1e-12):
        raise ValueError(f"{context}: {value} differs from {target}")


def drawing(part):
    group = part["subsystem"]
    asset = CAD_DETAILS.get(group, "industrial_generator")
    if group == "PV cassette" and part["name"] not in {
        "Diced active cells", "Segmented cover slips", "Blanket carrier",
        "Cell bond pads", "Rear dielectric emitter", "Serpentine traces", "Bypass dies with bonds",
    }:
        asset = "industrial_generator"
    if part["name"] in TILE_PARTS:
        asset = "compute_tile"
    path = COLLECTOR / "cad/exports" / (asset + ".step")
    if not path.is_file():
        raise FileNotFoundError(path)
    return str(path.relative_to(SWARM))


def make_register():
    generator = read(COLLECTOR / "out/industrial_generator.json")
    host = read(COLLECTOR / "out/hosts.json")
    cad = read(COLLECTOR / "cad/exports/collector_bom.json")
    with (HERE / "component_notes.tsv").open(newline="") as file:
        notes = list(csv.DictReader(file, delimiter="\t"))
    by_name = {note["name"]: note for note in notes}
    if len(notes) != len(by_name):
        raise ValueError("Duplicate component design note")

    release = [
        ("generator", generator, "industrial_generator", "out/industrial_generator.json"),
        ("host", host, "compute_host", "out/hosts.json"),
    ]
    mass = {}
    parts = []
    totals = Counter()
    for assembly, source, cad_list, filename in release:
        drawing_parts = {row["name"]: row for row in cad[cad_list]}
        if len(drawing_parts) != len(cad[cad_list]):
            raise ValueError(f"Duplicate CAD entry in {cad_list}")
        material_mass = Counter()
        for part in source["parts"]:
            name, count = part["name"], part["count"]
            note = by_name.pop(name)
            cad_part = drawing_parts.pop(name)
            if not all(note.values()) or len(note) != 6 or note["energy_path"] not in ENERGY:
                raise ValueError(f"Incomplete engineering note for {name}")
            if not isinstance(count, int) or count < 1 or part["unit_mass_kg"] <= 0:
                raise ValueError(f"Invalid count/unit mass for {name}")
            close(count * part["unit_mass_kg"], part["mass_kg"], name)
            for key in ["count", "unit_mass_kg", "mass_kg", "dims", "material", "subsystem"]:
                if part[key] != cad_part[key]:
                    raise ValueError(f"CAD procurement disagreement for {name} / {key}")
            material = part["material"]
            composition = generator["material_recipes"][material]
            if "composition" in part and part["composition"] != composition:
                raise ValueError(f"Material recipe mismatch for {name}")
            close(sum(composition.values()), 1, name)
            if min(composition.values()) < 0:
                raise ValueError(f"Negative recipe fraction for {name}")
            for chemical, fraction in composition.items():
                material_mass[chemical] += part["mass_kg"] * fraction
            geometry = part["dims"]
            if name == "Diced active cells":
                geometry = "60 × 60 mm per cell, 60 µm nominal silicon"
            if name == "Root to endpoint conductor":
                geometry = "One 120 mm² × 4 m conductor per unit, one positive and one return installed"
            if name == "Leaf distribution trunk conductors":
                geometry = "One 420 mm² × 14 m conductor per unit, two poles on each leaf"
            if name == "Vane folding latches and cleats":
                geometry += ". One counted unit is a set for one vane."
            parts.append({
                "id": f"{assembly}/{name}", "assembly": assembly, "subsystem": part["subsystem"],
                **{key: part[key] for key in ["name", "count", "unit_mass_kg", "mass_kg"]},
                "source": f"collector/{filename} / parts / {name}", "cad_reference": drawing(part),
                "geometry": geometry, "construction": note["construction"],
                "candidate_stock": STOCK_EXCEPTIONS.get(name, CANDIDATE_STOCK.get(material, note["construction"])),
                "recipe_key": material, "composition_mass_fraction": composition,
                **{key: note[key] for key in ["make", "interface", "failure_response", "energy_path"]},
            })
        if drawing_parts:
            raise ValueError(f"CAD-only entries for {assembly}: {sorted(drawing_parts)}")
        for chemical in set(material_mass) | set(source["materials_by_mass_kg"]):
            close(material_mass[chemical], source["materials_by_mass_kg"].get(chemical, 0),
                  f"{assembly} material {chemical}")
        totals.update(material_mass)
        mass[assembly] = math.fsum(p["mass_kg"] for p in parts if p["assembly"] == assembly)
        close(mass[assembly], cad["reconciled_mass_kg"]["industrial" if assembly == "generator" else "host"],
              f"{assembly} CAD procurement")
    if by_name:
        raise ValueError(f"Engineering notes without installed components: {sorted(by_name)}")
    mass["pair_wet"] = mass["generator"] + mass["host"]
    fills = [p["mass_kg"] for p in parts if p["name"] == "Magnesium feedstock"]
    if len(fills) != 1:
        raise ValueError("Expected one magnesium propellant SKU")
    mass["mg_propellant"] = fills[0]
    mass["generator_dry"] = mass["generator"] - mass["mg_propellant"]
    mass["pair_dry"] = mass["pair_wet"] - mass["mg_propellant"]
    close(mass["pair_wet"], generator["installed_system_mass_kg"], "selected wet pair")
    close(mass["generator_dry"], generator["dry_mass_kg"], "propellant deduction")
    close(mass["host"], host["host_increment_kg"], "host increment")
    close(math.fsum(totals.values()), mass["pair_wet"], "material mass")
    return {
        "configuration": "Standard industrial Si at 0.65 AU, four-wing generator and attached 48 V compute host.",
        "basis": "ASSUMPTION. Procurement masses, recipe fractions, candidate materials, processes and drawing dimensions are project design estimates. Both the per-row materials and estimated chemical fractions describe the same mass. Component stock proposals are subject to supplier and environmental qualification.",
        "mass_balance_kg": mass, "procurement_material_totals_kg": dict(sorted(totals.items())),
        "energy_paths": ENERGY.copy(), "heritage_sources": SOURCES.copy(), "parts": parts,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=REGISTER)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    doc = make_register()
    rendered = json.dumps(doc, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if args.check:
        if args.output.read_text() != rendered:
            raise SystemExit(f"Stale register: {args.output}")
    else:
        args.output.write_text(rendered)
    print(f"{len(doc['parts'])} procurement rows reconcile, {doc['mass_balance_kg']['pair_wet']:.6f} kg wet")


if __name__ == "__main__":
    main()
