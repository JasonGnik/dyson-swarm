"""Procurement estimate for the saddle blanks and applied bond layers on the compute leaves."""
import math
from collections import defaultdict

from build import close, read

SOURCE = "https://www.nusil.com/us/en/product/27944465/cv-2946thermally-conductive-controlled-volatility-silicone"
KAPTON = "https://www.dupont.com/content/dam/dupont/amer/us/en/ei-transformation/public/documents/en/EI-10206-Kapton-HN-Data-Sheet.pdf"
NAME = "Leaf harness thermal saddles"


def add_saddles(document, rows, changes, cad):
    plan = read(cad / "saddles.json")
    n_leaf = plan["leaf_count"]
    kits = plan["half_leaf_kits"]
    if n_leaf != 2 or kits != 4 or plan["row"] != NAME:
        raise ValueError("Unexpected installation basis for harness saddles")
    mass_al = 0.
    mass_glue = 0.
    model_formed_al = 0.
    by_kind = defaultdict(lambda: {"active_contact_m": 0., "number_of_cuts": 0})
    for cut in plan["cuts_per_leaf"]:
        radius = math.sqrt(cut["section_mm2"] / math.pi) + cut["jacket_mm"]
        bond = .2
        gauge = .3
        foot = 5.
        web = cut["core_center_offset_mm"] - .6 - bond
        if web <= 0 or cut["length_m"] <= 0:
            raise ValueError("Negative saddle interval")
        # Flat stock ceiling. The real fillets and common metal at the junctions
        # remove a small volume where the semicircle, legs and foot meet.
        stock_section = (math.pi * (radius + bond + gauge / 2) + 2*(web + foot)) * gauge
        formed = cut["formed_Al_section_mm2"]
        if not 0 < formed <= stock_section + 1e-5:
            raise ValueError("Saddle formed section exceeds procured strip stock")
        glue_section = math.pi/2 * ((radius + bond)**2 - radius**2) + 2 * foot * bond
        if not math.isclose(glue_section, cut["adhesive_section_mm2"], abs_tol=1e-6):
            raise ValueError("Mismatch between estimated and measured saddle bond section")
        length = n_leaf * cut["length_m"]
        model_formed_al += length * formed * 1e-6 * 2700
        mass_al += length * stock_section * 1e-6 * 2700
        mass_glue += length * glue_section * 1e-6 * 1530
        by_kind[cut["kind"]]["active_contact_m"] += length
        by_kind[cut["kind"]]["number_of_cuts"] += n_leaf
    close(model_formed_al, plan["aluminium_kg"], "extruded saddle aluminium from fit schedule")
    close(mass_glue, plan["adhesive_kg"], "fitted saddle bonds")
    close(model_formed_al + mass_glue, plan["mass_kg"], "fitted saddle schedule total")
    procurement = mass_al + mass_glue
    key = "host/" + NAME
    rows[NAME] = {
        "id": key, "name": NAME, "assembly": "host", "subsystem": "local compute host",
        "source": "satellite/cad/saddles.json", "cad_reference": "satellite/cad/pair.step / " + NAME,
        "count": kits, "unit_mass_kg": procurement / kits, "mass_kg": procurement,
        "geometry": "Four half-leaf kits. Each 0.3 mm aluminium strip wraps halfway around the jacket and returns to the radiator through two sheet webs and two 5 mm feet. A 0.2 mm bond beds the wire and a second 0.2 mm bond joins the feet to the radiator.",
        "construction": "Formed aluminium conducts heat sideways from the insulated live conductor. A thermally conductive, electrically insulating silicone couples both contact surfaces.",
        "candidate_stock": "Aluminium sheet and NuSil CV-2946 controlled-volatility thermally conductive silicone",
        "recipe_key": "flat aluminium strip and cured thermal silicone",
        "composition_mass_fraction": {"Al": mass_al / procurement, "CV2946": mass_glue / procurement},
        "make": "Cut sheet strips to fitted lengths and form the semicircular cradle, webs and landing feet. Prime as required, control the bond line while curing, then weigh and thermally cycle a representative assembly including its electrically insulated wire.",
        "interface": "Only fitted intervals make thermal contact. Service seams, flex loops and unbonded end runs retain thermal discontinuities. Lands connect to a radiator with a measured heat path to space.",
        "failure_response": "Bond peeling raises cable and lug temperatures. Monitor voltage drop and temperature, reduce affected rail current or isolate the leaf before reaching the conductor limit.",
        "energy_path": "leaf_wire", "fitted_profile_by_family": dict(by_kind),
        "flat_aluminium_budget_kg": mass_al, "formed_aluminium_from_schedule_kg": model_formed_al,
        "cured_silicone_kg": mass_glue,
    }
    changes.append({"id": key, "old_count": 0, "new_count": kits, "old_mass_kg": 0.,
                    "new_mass_kg": procurement, "reason": "Conduct resistive heating from fitted lengths of wire through the insulated saddle into the radiating leaf."})
    document["harness_contact_materials"] = {
        "adhesive": SOURCE, "average_bulk_conductivity_W_mK": 1.49, "density_used_kg_m3": 1530,
        "insulation": KAPTON, "typical_PI_conductivity_W_mK_at_296K": .20,
        "basis": "Vendor typical material properties. Cradle geometry, gauge, coverage and bond-line thickness are design assumptions. Assembly thermal conductance depends on cured bond quality, jacket construction, interface gaps, web geometry and the fitted support. Verify on the fitted harness at load.",
    }
