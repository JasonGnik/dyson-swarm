"""Replace chemical fractions by purchases of complete critical assemblies."""
from collections import defaultdict
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "blockers"))
from review_io import check, fingerprints, put, read, table

INPUTS = ["mercury/out/parts.json", "mercury/out/mercury.json",
          "collector/out/industrial_localization.json", "collector/out/hosts.json",
          "collector/out/assembly_details.json", "mercury/out/mercury_r2.json"]

def family(name):
    label = name.lower()
    groups = [
        ("PV junctions and process kits", ("absorber", "dopant", "diced active", "deposition heads", "solar rack")),
        ("Optics, sensors and gauges", ("metrology", "tracker", "optical", "spectrometer", "survey head",
                                       "sun head", "imu", "gauge", "aligner", "assay", "load cell")),
        ("Bearings and motion assemblies", ("spindle", "bearing", "drive", "servo", "traction", "actuator",
                                            "motion", "gimbal", "roller", "positioner", "hoist", "grinder")),
        ("Compute packages, memory and boards", ("compute package", "card sram", "computer", "clock reference")),
        ("Other electronics and electrical", ("switch", "rectifier", "power", "inverter", "controller",
                                               "battery", "protection", "bus", "disconnect")),
    ]
    return next((group for group, terms in groups if any(t in label for t in terms)), "Other industrial supply")

def component(assembly, sku, part, gross, imported):
    assert 0 <= imported <= gross
    return dict(assembly=assembly, sku=sku, part=part, family=family(part), mass_kg=gross,
                mercury_kg=gross-imported, earth_surface_delivery_kg=imported)

def factory(parts, district):
    rows = []
    localized = {r["sku"]: r["new_local_kg_per_cell"] for r in district["new_local_SKUs"]}
    for variant in ["early cell", "mature cell"]:
        for unit in parts["seed_hardware"]:
            for p in unit["children"]:
                mass = unit["count"] * p["kg_per_machine"]
                buy = mass if p["material"] == "P" or p["sku"] == "M22-01" else 0.
                if variant == "mature cell":
                    buy -= localized.get(p["sku"], 0.)
                rows.append(component(variant, p["sku"], p["name"], mass, buy))
    for i,p in enumerate(district["support_parts"]):
        mass = p["count_per_group"] * p["each_kg"]
        buy = mass*(1-p["local_fraction"])
        if p["part"] == "solar rack":
            # Reserve a complete active-strip mass in addition to existing bought drives.
            buy += p["count_per_group"] * 100 * (20/50)
        rows.append(component("support group", f"S{i+1:02d}", p["part"], mass, buy))
    return rows

# Procure complete calibrated and life-limited assemblies. Keep the two mixed
# subsystems (tug and packaging) at their parent import allocations.
WHOLE = {"Diced active cells", "Wing root gimbal and bearing", "Star tracker and baffle", "Sun head",
         "IMU and holdover clock", "Flight and power supervision computer","Cant motor encoder and fail-feather spring",
         "Spring takeup and load cell","Crosslink transceiver with shutter"}
def flight(ref, loc, host, recipes):
    rows = []
    events = []
    for e in ref["customer_energy"]["regional"]["manifest_by_service_age"]:
        age, eta = e["age_yr"], e["acceptance"]
        section = f"shipment age {age}"
        baseline = 0.
        subset = []
        for part in loc["parts"] + host["parts"]:
            if age % part["exchange_interval_yr"]:
                continue
            mass = part["mass_kg"]
            if "earth_kg" in part:
                old = part["earth_kg"]
            else:
                mat = part["material"]
                share = {"Al":.95, "glass":.95, "silicon":.95, "steel":.70}.get(mat, 0)
                local = sum(f for el,f in recipes[mat].items() if el in ("Al","Si","Fe","O"))
                old = mass*(1-share*local)
            buy = mass if part["name"] in WHOLE else old
            subset.append(component(section, part["package"], part["name"], mass, buy))
            baseline += old
        for key,fraction in [("stage_dry_kg",.5),("packaging_kg",.1),("cruise_propellant_kg",0)]:
            mass=e[key]
            subset.append(component(section,"transport",key,mass,mass*fraction))
            baseline += mass*fraction
        check(baseline / eta, e["expected_nonlocal_kg"])
        check(sum(x["mass_kg"] for x in subset),e["surface_departure_cargo_kg"])
        sums=defaultdict(float)
        for x in subset:
            sums[x["family"]] += x["earth_surface_delivery_kg"]
        events.append(dict(age_yr=age,attempt_mass_kg=e["surface_departure_cargo_kg"],
                           success_fraction=eta,old_earth_equivalent_kg_per_accepted=e["expected_nonlocal_kg"],
                           earth_kg_per_accepted=sum(sums.values())/eta,earth_kg_by_family_per_attempt=dict(sums),
                           packages_per_accepted=e["compute_packages"],surface_MJ_per_accepted=e["local_factory_and_terminal_MJ"]/eta))
        rows.extend(subset)
    return rows,events

def main():
    parts,ref,loc,host,pack,r2 = [read(i) for i in INPUTS]
    ref=ref["reference"]
    rows=factory(parts,ref["base_district"])
    groups={}
    for variant in ("early cell","mature cell","support group"):
        by=defaultdict(float)
        for x in rows:
            if x["assembly"]==variant:
                by[x["family"]]+=x["earth_surface_delivery_kg"]
        check(sum(x["mass_kg"] for x in rows if x["assembly"]==variant),100000)
        groups[variant]=dict(earth_kg=sum(by.values()),local_fraction=1-sum(by.values())/100000,earth_by_family_kg=dict(by))
    shipments,events=flight(ref,loc["reference"],host,pack["material_recipes"])
    table("bom/out/blk1_purchases.csv",rows+shipments)
    life=sum(e["earth_kg_per_accepted"] for e in events)
    price=r2["dated_energy_and_manifests"]["minimum_LOG_delivery_GWh_per_t"]
    old=ref["customer_energy"]["regional"]
    # Replace old regional freight price once. Keep fabrication at the parent estimate.
    net=old["lifetime_net_GWh"]+old["specialty_and_consumables_through_life_kg"]*1000/3.6e6
    put("bom/out/blk1_supply.json",dict(input_sha256=fingerprints(INPUTS),factory=groups,shipments=events,
        lifetime_earth_kg_per_accepted=life,low_handling_price_GWh_t=price,net_before_Earth_freight_GWh=net,
        sensitivity_net_GWh_per_life=net-life*price/1000,break_even_GWh_per_landed_t=net*1000/life,
        qualified_landed_kg=0,manufacturing_energy_repricing="Open. Purchased changes held at parent production proxy."))

if __name__=="__main__":
    main()
