"""Mass changes for the protected split converter wiring and the solar-selective finish."""
import math
from collections import Counter

from build import close, read

AZ_SPEC = "https://www.aztechnology.com/product/38/az-410"
AZ_SDS = "https://www.aztechnology.com/uploadimage/176063322799353.pdf"
THICKNESS_M = .000254
DRY_DENSITY_CAP = 2500.0  # Project acceptance limit, pending cured coupon measurement.
FILMS = [
    ("MPPT fin selective finish", "MPPT radiating fins", "generator", "mppt_sink"),
    ("Endpoint fin selective finish", "Converter dry radiator fins", "host", "endpoint_sink"),
    ("Emitter finish and dielectric", "Radiating tile faceplate", "host", "leaf_sink"),
]


def add_finishes(document, rows, changes):
    gross_area = 0.
    for name, parent, assembly, heat in FILMS:
        old = rows.get(name)
        count = rows[parent]["count"]
        area_per_side_m2 = 1.0  # All three fitted supports carry a 1 m² planform.
        area = 2 * count * area_per_side_m2
        gross_area += area
        mass = area * THICKNESS_M * DRY_DENSITY_CAP
        material = "AZ-410 cured yttrium oxide pigment in silicone resin, proprietary mixture."
        finish = {
            "id": assembly + "/" + name, "name": name, "assembly": assembly, "subsystem": rows[parent]["subsystem"],
            "source": AZ_SPEC, "cad_reference": "satellite/cad/pair.step / " + name, "count": count,
            "unit_mass_kg": mass / count, "mass_kg": mass,
            "geometry": "One finish set for both faces of the 1 m² support at a nominal 0.254 mm dry gauge. Mask electrical lands, heat-transfer contacts, bonding grounds and fastener seats.",
            "construction": material + " The exposed topcoat limits solar uptake and emits thermal infrared.",
            "candidate_stock": material, "recipe_key": "AZ-410 cured system",
            "composition_mass_fraction": {"AZ410": 1.0},
            "make": "Mask the mating lands and spray successive coats onto the prepared exposed surfaces. Cure and weigh a matching witness coupon, then measure solar absorptance and thermal emittance at the accepted dry thickness.",
            "interface": parent + " and the exposed optical face. Thermal joints contact unpainted substrate. The silicone binder adheres the finish directly.",
            "failure_response": "Contamination, darkening or peeling raises absorbed solar power. Compare measured temperatures with the hot-case model, derate the affected electronics and service the finish.",
            "energy_path": heat, "parent": rows[parent]["id"],
            "finish_gross_area_m2": area, "finish_thickness_m": THICKNESS_M,
            "dry_density_acceptance_kg_m3": DRY_DENSITY_CAP,
        }
        if parent == "Radiating tile faceplate":
            finish["interface"] = (
                "Two projected faces. On the populated side, mask under opaque cards and packages. "
                "Coat exposed plate through the open grid and outward card or component surfaces, subject "
                "to board-level compatibility. Leave conductive contacts, TIM pads and service connectors bare. "
                "On the other face, cover exposed plate and mask structural fittings."
            )
        else:
            finish["interface"] = (
                "Coat the exposed fin and outer graphite skin. Mask the metal-to-graphite contact, "
                "converter or spreader contact pads, bundle clamps and fastener seating surfaces."
            )
        rows[name] = finish
        changes.append({"id": finish["id"], "old_count": old["count"] if old else 0, "new_count": count,
                        "old_mass_kg": old["mass_kg"] if old else 0., "new_mass_kg": mass,
                        "reason": "Carry the qualified-gauge target on both gross faces and mask non-exposed contact areas in the drawing."})
    document["coating"] = {
        "lot_basis": "ASSUMPTION: cured apparent density at or below 2500 kg/m³ with 0.254 mm mean dry gauge. Weigh each batch on coupons and weigh the finished panel. Reject or re-budget an overweight batch.",
        "vendor_product": AZ_SPEC, "vendor_ingredients": AZ_SDS,
        "optical_measurement_basis": "Manufacturer specifies 8–12 mil dry for low solar absorptance, ASTM E903, and quotes thermal emittance by ASTM E408. Verify hemispherical response and angular dependence for the deployed radiator.",
        "vendor_thick_coat_mil_range": [8., 12.], "vendor_solar_absorptance_range": [.06, .10],
        "vendor_thermal_emittance_range": [.88, .94],
        "gross_area_m2": gross_area, "density_cap_kg_m3": DRY_DENSITY_CAP,
        "gauge_m": THICKNESS_M, "allocated_areal_mass_kg_m2": THICKNESS_M * DRY_DENSITY_CAP,
        "gross_finish_mass_kg": gross_area * THICKNESS_M * DRY_DENSITY_CAP,
        "mass_change_per_100kg_m3_density_increase_kg": gross_area * THICKNESS_M * 100.,
        "optical_area_basis": "Gross two-sided coated stock mass is a provisioning ceiling. Face-to-space view includes opaque hardware, ground and contact masks, incidence and shadows. Covered area cannot be credited with emission to space.",
        "end_of_life": "0.65 AU ageing under ultraviolet, particles, Mg plume deposition, and cyclic strain remains a qualification test.",
    }
    document["heritage_sources"] = {**document["heritage_sources"], "selective radiator coating": AZ_SPEC}


def add_station(rows, changes, cad):
    cuts = read(cad / "mppt_wiring.json")
    wires = cuts["station_paths"]
    expected = {(a, b, c) for a in ["input", "output"] for b in [-1, 1] for c in [-1, 1]}
    if {(r["kind"], r["pole"], r["stage_half"]) for r in wires} != expected or len(wires) != len(expected):
        raise ValueError("Each converter half requires an input and output pair")
    clip_al = (20*10 - math.pi*(4.4/2)**2) * 1.5e-9 * 2700
    stud = math.pi * (4/2)**2 * 7e-9 * 7800
    close(clip_al + stud, cuts["termination_each_kg"], "station terminal")
    material = Counter()
    for r in wires:
        length = math.fsum(math.dist(a, b) for a, b in zip(r["path"], r["path"][1:])) / 1000
        area = r["section_mm2"] * 1e-6
        core = length * area * 2700
        jacket = length * math.pi * (math.sqrt(4*area/math.pi) + .0008) * .0008 * 1420
        close(length, r["length_m"], "station cut length")
        close(core, r["core_kg"], "station aluminium conductor")
        close(jacket, r["jacket_kg"], "station PI sleeve")
        close(4.2e-8*length/area + 2*r["contact_each_ohm"], r["resistance_ohm"], "station pole resistance")
        material.update({"Al": core + 2*clip_al, "polyimide": jacket, "steel": 2*stud})
    unit = sum(material.values())
    count = cuts["count"]
    close(unit, cuts["per_station_kg"], "all stock for one station")
    close(count * unit, cuts["total_kg"], "generator split harness mass")
    name = "Wing station split power leads"
    row = {
        "id": "generator/" + name, "name": name, "assembly": "generator", "subsystem": "generator PMAD",
        "source": "satellite/cad/mppt_wiring.json", "cad_reference": "satellite/cad/pair.step / " + name,
        "count": count, "unit_mass_kg": unit, "mass_kg": count * unit,
        "geometry": "One paired input and output per converter half. The 16 mm² input poles and 2.5 mm² output poles have 0.8 mm radial polyimide sleeves. Both ends have aluminium palms and captive steel studs.",
        "construction": "Electrical-grade aluminium carries the load, polyimide separates the circuits and steel studs maintain contact pressure.",
        "candidate_stock": "Electrical-conductor aluminium, polyimide insulation and stainless-steel studs",
        "recipe_key": "as-drawn station wiring", "composition_mass_fraction": {k: v/unit for k, v in material.items()},
        "make": "Cut and sleeve each pole, form terminal palms and fit the studs. Test continuity, contact drop and dielectric isolation after strain relief is fitted to both converter halves.",
        "interface": "Cassette tap manifold to the two half-stages, then from each stage to the common wing HV trunk. Each contact and return pole is in the cut schedule.",
        "failure_response": "A stalled or shorted stage can backfeed its branch. Isolate that station and reduce wing dispatch to the available channels.",
        "energy_path": "mppt", "station_cuts": wires,
    }
    rows[name] = row
    changes.append({"id": row["id"], "old_count": 0, "new_count": count, "old_mass_kg": 0.,
                    "new_mass_kg": row["mass_kg"], "reason": row["interface"]})
