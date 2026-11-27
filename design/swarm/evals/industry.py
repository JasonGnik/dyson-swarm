import math
from ledger import C, SIG, YEAR, L

# -ΔfG° (kJ/mol oxide), atoms of metal per formula, metal g/mol (rounded project atomic weights).
OXIDES={"Si":(570.178,1,28.085,"O-039"),"Al":(1066.426,2,26.982,"Al-101"),
        "Ti":(603.489,1,47.867,"O-045"),"Fe":(153.831,1,55.845,"Fe-020")}
JANAF=[f"https://janaf.nist.gov/tables/{v[3]}.html" for v in OXIDES.values()]
def gibbs(metals):
    # kJ/mol divided by g/mol gives MJ/kg.
    return sum(metals.get(k,0)*g/(n*m) for k,(g,n,m,_) in OXIDES.items())
def moon(a):
    base="moon/out/moon.json"
    bal="moon/out/balances.json"
    par="moon/params.yaml"
    parts="moon/out/parts.json"
    d,b,p,bom=map(a.read,[base,bal,par,parts])
    a.context("moon",base,bal,par,*JANAF)
    f=b["per_active_hour"]
    floor=gibbs(f["reduced_elements_in_alloy_kg_h"])/3.6
    cell=f["active_load_kW"]["mre_rectifier"]
    a.check("Oxide reduction electricity",cell>=floor,
            "1900 K standard-state pure-oxide decomposition benchmark on reduced metal only. Actual melt activities, fugacities and product alloy require assay.",
            dict(kg_feed_per_h=f["mre_feed_kg_h"],grid_kWh_per_kg_feed=cell/f["mre_feed_kg_h"],
                 reference_kWh_per_kg_feed=floor/f["mre_feed_kg_h"]))
    a.context("moon",base,bal,par,parts)
    w=p["power"]
    pw=b["power_per_block"]
    tests=[]
    for loop in ("warm","cold"):
        q=SIG*w["eps"]*w["sky_factor"]*(w[loop+"_loop_K"]**4-w["sink_K"]**4)
        area=w[loop+"_area_m2"]
        required=pw[loop+"_demand_kW"]*1000/q
        tests.append((loop+" capacity kW",pw[loop+"_capacity_kW"],area*q/1000))
        a.check(loop+" rejection area",required<=area,"One emitting face with blocked sky included.",dict(required_m2=required,installed_m2=area))
    tests.append(("seed mass kg",d["seed_mass_kg"],sum(r["kg_each"]*r["count"] for r in bom["parts"])))
    driver=d["mass_driver"]
    lg=p["logistics"]
    grid=lg["illustrative_velocity_km_s"]**2/2*lg["gross_mass_per_kg_cargo"]/lg["grid_to_kinetic_fraction"]
    tests.extend([("freight MJ/kg payload",driver["service_case_grid_MJ_kg_cargo"],grid),
                  ("mean grid kW",driver["service_case_mean_kW_at_capacity"],grid*1000*driver["conditional_capacity_kg_yr"]/YEAR)])
    a.pairs("Seed, heat and bulk freight energy",tests,"Fresh sums on matching seed and cargo boundaries.")
    mined=[]
    for ph,row in zip(d["phases"],p["phases"],strict=True):
        mined.append((str(row[:2]),ph["mined_kg_yr"],f["raw_kg_h"]*pw["active_h_yr"]*row[2]*row[3]))
        cargo=sum(ph["conditional_dispatch_kg_yr"].values())
        a.check("Phase "+str(row[0])+" export rate",cargo<=driver["conditional_capacity_kg_yr"]+1e-8 and
                cargo<=sum(ph["surface_available_for_export_kg_yr"].values())+1e-8,
                "Compare dispatched mass with available stock and off-base service.",dict(dispatch_kg_yr=cargo,
                capacity_kg_yr=driver["conditional_capacity_kg_yr"],plant_kg=ph["plant_mass_kg"],mined_kg_yr=ph["mined_kg_yr"]))
    a.pairs("Plant production per installed block",mined,"Compare annual mined mass with per-hour feed, active hours and signed phase utilization.")
    a.row("KNOWN_LIMIT","Lunar replication","Expansion installs imported equipment by phase. A closed replication doubling time is unavailable.",
          {"blocks":[x["installed_blocks"] for x in d["phases"]],"local_new_factory_mass_fraction":d["local_new_factory_mass_fraction"]})
    a.row("KNOWN_LIMIT","Lunar driver length, coil duty and launch cadence","Off-base freight allowance omits payload acceleration, barrel length, shot timing and coil power trace. Annual energy constrains average grid power only.",
          {"qualified_kg_yr":driver["qualified_throughput_kg_yr"],"mean_grid_kW":driver["service_case_mean_kW_at_capacity"]})

def mercury(a):
    base="mercury/out/mercury.json"
    par="mercury/params.yaml"
    parts="mercury/out/parts.json"
    d,p,b=map(a.read,[base,par,parts])
    a.context("mercury",base,par,*JANAF)
    f=p["factory"]
    for k,(g,n,m,_) in OXIDES.items():
        ref=g/(n*m)
        actual=f["extract_and_purify_MJ_kg"][k]
        a.check(k+" recovery energy",actual>=ref,"Allocated extraction and purification energy versus 1900 K standard-state oxide to pure metal benchmark.",
                dict(allocated_MJ_kg=actual,reference_MJ_kg=ref))
    a.context("mercury",base,par,parts)
    tests=[]
    ore=[]
    for key in ("plant_recipe_per_kg","collector_and_transfer_recipe_per_kg_installed_before_losses"):
        rec=d[key]
        tests.append((key+" ore kg",rec["ore_kg"],sum(rec["mixed_residue_kg"].values())+sum(rec["recovered_kg"].values())))
        demand={k:v/(p["feed_mass_fractions"][k]*p["recovery"][k]) for k,v in rec["local_kg"].items()}
        peak=max(demand.values())
        ore.append((key,rec["ore_kg"],peak))
        a.check(key+" scarce materials",all(v<=rec["ore_kg"]*p["feed_mass_fractions"][k]*p["recovery"][k]+1e-8
                for k,v in rec["recovered_kg"].items()),"Same common ore stream supplies all species. Whole imported units and bought marginal metals stay in the import ledger.",
                {"limiting":max(demand,key=demand.get),"ore_kg_per_product_kg":peak,"import_kg_per_product_kg":sum(rec["import_kg"].values()),
                 "gallium_import_kg_per_product_kg":rec["import_kg"].get("Ga",0)})
    rows=b["seed_hardware"]
    seed=sum(r["count"]*r["unit_mass_kg"] for r in rows)
    tests.append(("seed kg",d["seed_mass_kg"],seed))
    def area(name):
        r=next(r for r in rows if r["name"]==name)
        return r["count"]*math.prod(r["envelope_m"][:2])
    for label,sc in d["scenarios"].items():
        s=sc["summary"]
        an=sc["annual"]
        plant=s["plant"]
        for key,item,loop in [("hot","Process radiator panels","process"),("cold","Clean-room radiator panels","cold")]:
            q=SIG*f["radiator_emissivity"]*(f[loop+"_loop_K"]**4-(1-f["sky_factor"])*f["shield_effective_K"]**4)
            tests.append((label+" "+key+" rejection W",plant[key+"_rejection_on_W"],q*area(item)))
        tests.append((label+" shop kg/yr",plant["shop_kg_yr"],plant["effective_hours_yr"]*f["accepted_shop_kg_h"]))
        first=s["first_copy_service_year"]
        if first is not None:
            annual=next(y for y,m in zip(an["years_after_seed_arrival"],an["factory_mass_kg"]) if m>=2*seed)
            tests.extend([(label+" service year bin",annual,math.ceil(first-1e-9)),
                          (label+" doubling yr",d["early_doubling_time_yr"][label],first-f["commissioned_yr"])])
        for j,active in enumerate(an["active_elements"]):
            tests.extend([(f"{label} {j} gross W",an["captured_power_W"][j],active*d["collector"]["gross"]),
                          (f"{label} {j} capture",an["captured_fraction_L_sun"][j],active*d["collector"]["gross"]/L)])
    a.pairs("Common feed requirement",ore,"Maximum species-limited ore requirement.")
    a.pairs("Plant capacity, doubling and capture history",tests,"Parts, radiating area, monthly commissioning versus annual factory stock and active orbital elements.",atol=1e-28)
    t=[]
    mm=C.mercury_mass.to("kg").m
    for target in d["targets"]:
        count=math.ceil(target["capture_fraction"]*L/d["collector"]["gross"])
        installed=count*d["collector"]["mass"]
        t.extend([("installed kg",target["installed_mass_kg"],installed),("installed fraction",target["installed_fraction_mercury"],installed/mm),
                  ("ore fraction",target["first_fill_surface_ore_fraction_mercury"],installed*d["collector_and_transfer_recipe_per_kg_installed_before_losses"]["ore_kg"]/p["delivery"]["landed_fraction"]/mm)])
    a.pairs("Mercury mass fractions",t,"Ideal nonoverlap first fill. Ore includes acceptance losses.",atol=1e-25)
    a.context("mercury",base,"logistics/out/logistics.json","logistics/params.yaml")
    r=a.read("logistics/out/logistics.json")["mercury_to_ring"]
    km=r["driver_release_kms"]
    E=r["driver_gross_t"]*km**2/2/a.read("logistics/params.yaml")["ring"]["driver_eff"]/3.6
    cap=r["conditional_port_t_yr"]
    a.pairs("Freight energy and cadence",[("MWh",r["driver_electric_MWh"],E),
            ("port years per kit",r["port_loading_years_per_kit"],r["driver_gross_t"]/cap)],
            "Gross moving mass uses ½mv²/η. Port occupancy uses gross freight per kit.")
    a.row("KNOWN_LIMIT","Mercury driver length and coil power","The customer port specifies aggregate energy and annual tonnage. Acceleration profile, accelerator length, peak coil power and shot cadence lack a port design.",
          dict(qualified_kg_yr=d["qualified_mercury_to_ring_service_kg_yr"],average_kW_at_port_capacity=E*1000*cap/r["driver_gross_t"]/(YEAR/3600)))
