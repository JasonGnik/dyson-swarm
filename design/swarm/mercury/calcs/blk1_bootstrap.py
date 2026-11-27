"""Annual material, utility and inbound freight balances; only whole accepted blocks produce."""
import math
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "blockers"))
from terminal_inventory import first_port
from review_io import Q_, check, fingerprints, put, read, table

INPUTS = ["mercury/out/mercury.json","mercury/out/mercury_r2.json","mercury/out/parts.json",
          "bom/out/blk1_supply.json","logistics/out/logistics.json"]
DIST = read(INPUTS[0])["reference"]["base_district"]
R2 = read(INPUTS[1])
PARTS = read(INPUTS[2])
SUPPLY = read(INPUTS[3])
BLOCK = 100000.  # kg per production cell or support group
PORT, PORT_EARTH = first_port(DIST["support_parts"], 10000000.)
HOURS = DIST["productive_equivalent_h_yr"]
WEAR = sum(w["installed_count"]*w["unit_kg"]*HOURS/w["life_run_h"] for w in PARTS["wear_by_SKU"].values())
FRACTION = {k:v["earth_kg"]/BLOCK for k,v in SUPPLY["factory"].items()}
FRACTION["port allowance"] = PORT_EARTH/PORT
# Use the larger published mature mining/refining intensities for all jobs.
ORE = DIST["ore_kg_per_copy"]/DIST["district_kg"]
CIVIL = DIST["civil_movement_kg_per_copy"]/DIST["district_kg"]
INTENSITY = dict(shop=1., mining=ORE+CIVIL, refinery=ORE, surface_MJ=250., web_m2=.040)
CAPACITY = {k:DIST[f]/900 for k,f in dict(shop="available_dry_shop_kg_yr",
    mining="available_excavation_kg_yr",refinery="available_refinery_kg_yr",
    surface_MJ="available_MJ_yr",web_m2="available_web_m2_yr").items()}
# Work orders. A group provides utilities and QA but adds zero production cells.
def order(n):
    if n <= 10:
        return "early cell"
    if n <= 100:
        return "support group" if (n-10)%9==0 else "early cell"
    if n <= 1000:
        return "support group" if (n-100)%10==0 else "mature cell"
    return "port allowance"

def seed():
    pilot = read(INPUTS[4])["vehicle_bom"]["useful_workshop"]
    check(sum(p["count"]*p["each_kg"] for p in pilot),10000)
    check(sum(p["mass_kg"] for p in PARTS["boot_rack"]["parts"]),10000)
    s=R2["conditional_bootstrap"]
    years=[2061,2069,2075]+list(range(2077,2090,2))
    lots=[dict(year=2057,assembly="standalone machining and coupon pilot",earth_kg=10000,
               basis="LOG pilot slot, conditional")]
    for lot,y in zip(s["manifest"],years,strict=True):
        lots.append(dict(year=y,assembly=lot["delivery_group"],earth_kg=10000,
                    basis="reassigned LOG pilot slot" if y<=2075 else "new unbooked two-year delivery interval"))
    t=years[-1]+1+3
    return dict(lots=lots,founder_year=t,local_finish_kg=s["local_finish_kg"],earth_productive_kg=90000,
        auxiliary_pilot_and_boot_kg=20000,startup_surface_MJ=s["startup_process_MJ"],startup_feed_kg=s["startup_feed_kg"],
        startup_civil_moved_kg=s["local_civil_moved_kg"],minimum_h=s["minimum_productive_h"],
        available_h_assumed=3*HOURS,delivery_confirmation=False)

def simulate(name, caps, factor=1., wear_multiple=1., end=2600, outage_year=None):
    plant=BLOCK
    port=progress=0.
    n=1
    installed=Counter({"early cell":1})
    rows=[]
    gates={100: seed()["founder_year"]}
    for year in range(gates[100]+1,end+1):
        cells=installed["early cell"]+installed["mature cell"]
        stage=0 if n<10 else 1 if n<100 else 2
        productivity=(.60,.80,1.)[stage]*factor
        cap=caps[stage]*1000
        if year==outage_year:
            cap=0.
        limits={k:v*cells*productivity for k,v in CAPACITY.items()}
        # Keep life-extension replacements separate from scheduled tool kits.
        # Founder maintenance uses the new-copy split, irrespective of its initial source.
        installed_earth=sum(BLOCK*v*FRACTION[k] for k,v in installed.items())
        overhaul=.015*(plant+port)
        maintenance_earth=.015*(installed_earth + port*FRACTION["port allowance"])+WEAR*cells*wear_multiple
        row=dict(year=year,opening_cells=cells,opening_plant_kg=plant,opening_port_kg=port,opening_WIP_kg=progress,
                 inbound_limit_kg=cap,maintenance_required_earth_kg=maintenance_earth)
        completed=0
        new=earth=0.
        built=Counter()
        constraint="finished"
        # If critical kits are late, isolate the plant for the year. Restart next year
        # assumes safe hibernation. No hours accrued, overhaul work or freight issued.
        if maintenance_earth<=cap:
            allowed=min(limits[k]/v for k,v in INTENSITY.items())-overhaul
            if allowed<0:
                raise ValueError("Overhaul exceeds plant process capacity")
            while n<1001 and allowed-new>1e-7:
                kind=order(n+1)
                frac=FRACTION[kind]
                block=PORT if kind=="port allowance" else BLOCK
                room=max(0,(cap-maintenance_earth-earth)/frac)
                patch=min(block-progress,allowed-new,room)
                if patch<=1e-7:
                    constraint="inbound"
                    break
                progress+=patch
                earth+=patch*frac
                new+=patch
                built[kind]+=patch
                if abs(progress-block)<1e-6:
                    progress=0.
                    n+=1
                    if kind=="port allowance":
                        port=PORT
                    else:
                        installed[kind]+=1
                        plant+=BLOCK
                        if n in (10,100,1000):
                            gates[int(plant/1000)]=year
                    completed+=block
                    # Interval rates change only at the next annual allocation.
                    if n in (10,100,1000):
                        constraint="stage checkout"
                        break
                if allowed-new<1e-7:
                    constraint=min(limits,key=lambda k:limits[k]/INTENSITY[k])
            work=overhaul+new
        else:
            constraint="maintenance shortfall"
            maintenance_earth=overhaul=work=0.
        check(row["opening_WIP_kg"]+new,progress+completed)
        check(plant+port,row["opening_plant_kg"]+row["opening_port_kg"]+completed)
        issued=maintenance_earth+earth
        assert issued<=cap+1e-6 and all(work*v<=limits[k]+1e-5 for k,v in INTENSITY.items())
        row.update(closing_plant_kg=plant,closing_port_kg=port,closing_WIP_kg=progress,completed_kg=completed,
            new_kg=new,build_mercury_kg=new-earth,build_earth_kg=earth,overhaul_kg=overhaul,
            maintenance_earth_kg=maintenance_earth,earth_landed_kg=issued,
            inbound_10t_lots=math.ceil(max(0,issued-1e-7)/10000),surface_GWh=Q_(work*250,"MJ").m_as("GWh"),
            ore_kg=work*ORE,civil_moved_kg=work*CIVIL,limiting_resource=constraint,
            early_cell_work_kg=built["early cell"],mature_cell_work_kg=built["mature cell"],
            support_work_kg=built["support group"],port_work_kg=built["port allowance"])
        rows.append(row)
        if port or (constraint=="maintenance shortfall" and year!=outage_year):
            break
    return dict(case=name,annual_inbound_cap_t=caps,productivity_multiplier=factor,wear_multiplier=wear_multiple,
        gates_t=gates,port_acceptance_conditional_year=rows[-1]["year"] if port else None,
        end_plant_kg=plant,closing_WIP_kg=progress,accepted_blocks=dict(installed),years=rows)

def main():
    s=seed()
    assert s["available_h_assumed"]>=s["minimum_h"]
    result=[simulate("staged",[10,100,1000]),simulate("fixed 10 t/yr",[10,10,10]),
            simulate("fixed 100 t/yr",[100,100,100]),simulate("ample inbound",[10000]*3),
            simulate("half shop hours",[10,100,1000],.50),
            simulate("fourfold wear",[10,100,1000],wear_multiple=4),
            simulate("missed first kits",[10,100,1000],outage_year=s["founder_year"]+1)]
    base=result[0]
    assert base["accepted_blocks"]=={"early cell":90,"mature cell":810,"support group":100}
    table("mercury/out/blk1_growth.csv",base["years"])
    table("logistics/out/blk1_seed_lots.csv",s["lots"])
    base_years=base["years"]
    summary=[]
    for r in result:
        years=r.pop("years")
        summary.append(dict(**r,last_year=years[-1]["year"],last_constraint=years[-1]["limiting_resource"],
                      total_earth_after_founder_kg=sum(y["earth_landed_kg"] for y in years)))
    stages=[]
    for start,stop in [(100,1000),(1000,10000),(10000,100000),(100000,None)]:
        primary=summary[0]
        a=primary["gates_t"][start]
        b=primary["gates_t"][stop] if stop else primary["port_acceptance_conditional_year"]
        period=[v for v in base_years if a<v["year"]<=b]
        def total(k):return sum(float(y[k]) for y in period)
        stages.append(dict(start_t=start,target=stop or "port",begin=a,accepted=b,
            doubling_yr=(b-a)/math.log2(stop/start) if stop else None,local_build_fraction=total("build_mercury_kg")/total("new_kg"),
            build_earth_t=total("build_earth_kg")/1000,maintenance_earth_t=total("maintenance_earth_kg")/1000,
            surface_GWh=total("surface_GWh"),ore_t=total("ore_kg")/1000,
            peak_landed_t=max(float(y["earth_landed_kg"]) for y in period)/1000,
            lots=sum(int(y["inbound_10t_lots"]) for y in period)))
    put("mercury/out/blk1_bootstrap.json",dict(input_sha256=fingerprints(INPUTS),seed=s,maintenance_kit_kg_per_cell_yr=WEAR,
        capacities_per_cell_yr=CAPACITY,resource_intensities_per_kg=INTENSITY,stages=stages,scenarios=summary,
        qualified_factory_kg=0,qualified_factory_date=None))

if __name__=="__main__":
    main()
