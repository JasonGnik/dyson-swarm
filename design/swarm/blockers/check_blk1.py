"""Re-read the issued records and cross-check ledgers without invoking their solvers."""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

from review_io import Q_, ROOT, check, fingerprints, put, read

def rows(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))

def main():
    boot=read("mercury/out/blk1_bootstrap.json")
    supply=read("bom/out/blk1_supply.json")
    terminal=read("massdriver/out/blk1_service.json")
    calendar=read("architecture/out/blk1_calendar.json")
    for product in (boot,supply,terminal):
        for name,digest in product["input_sha256"].items():
            assert fingerprints([name])[name]==digest, name
    parts=rows("bom/out/blk1_purchases.csv")
    p=defaultdict(float)
    for line in parts:
        check(float(line["mercury_kg"])+float(line["earth_surface_delivery_kg"]),float(line["mass_kg"]))
        p[line["assembly"]]+=float(line["earth_surface_delivery_kg"])
    for e in supply["shipments"]:
        check(p[f"shipment age {e['age_yr']}"],e["earth_kg_per_accepted"]*e["success_fraction"])
    grow=rows("mercury/out/blk1_growth.csv")
    prev_stock=100000.;prev_wip=0.
    sums=defaultdict(float)
    for line in grow:
        def n(k):return float(line[k])
        check(n("opening_plant_kg")+n("opening_port_kg"),prev_stock)
        check(n("opening_WIP_kg"),prev_wip)
        check(n("new_kg"),n("build_earth_kg")+n("build_mercury_kg"))
        check(n("earth_landed_kg"),n("build_earth_kg")+n("maintenance_earth_kg"))
        assert 10000*n("inbound_10t_lots")<=n("inbound_limit_kg") and n("earth_landed_kg")<=10000*n("inbound_10t_lots")+1e-6
        prev_stock+=n("completed_kg")
        prev_wip+=n("new_kg")-n("completed_kg")
        check(prev_stock,n("closing_plant_kg")+n("closing_port_kg"))
        check(prev_wip,n("closing_WIP_kg"))
        check(n("surface_GWh"),(Q_(n("overhaul_kg")+n("new_kg"),"kg")*Q_(250,"MJ/kg")).m_as("GWh"))
        for k in ("earth_landed_kg","surface_GWh","ore_kg"):
            sums[k]+=n(k)
    check(sums["earth_landed_kg"],boot["scenarios"][0]["total_earth_after_founder_kg"])
    check(prev_stock,1e8+calendar["pilot_capital_kg"])
    svc=read("mercury/out/mercury.json")["reference"]["customer_energy"]["regional"]
    physical=svc["manifest_by_service_age"]
    attempts=calendar["attempts_per_nonempty_service_age_yr"]
    check(calendar["steady_annual_surface_t"],sum(e["surface_departure_cargo_kg"]*attempts for e in physical)/1000)
    check(calendar["steady_annual_earth_product_t"],attempts*sum(p[f"shipment age {e['age_yr']}"] for e in physical)/1000)
    issued=sum(calendar[key] for key in ("annual_port_renewal_earth_t","overhaul_earth_t","tool_kits_earth_t","steady_annual_earth_product_t"))
    assert issued<=calendar["inbound_cap_t"] and issued+sum(p[f"shipment age {e['age_yr']}"] for e in physical)/1000>calendar["inbound_cap_t"]
    r=terminal["thermal_cases"][1]
    check(r["signed_rejection_MW"],.88*5.670374419e-8*(380**4-330**4)*32000/1e6)
    check(r["annual_t"],min(25,r["signed_rejection_MW"]/.55)*3600*r["productive_h"]/45000)
    peak=r["annual_t"]*5
    assert peak>=terminal["port"]["R3_peak_t_per_district_year"]>r["annual_t"]*4
    schedule=rows("massdriver/out/blk1_scaling.csv")
    assert all(float(x["coverage_with_one_down_per_site_t"])>=float(x["total_gross_demand_t"]) for x in schedule)
    # Do not count regional receipts as Earth-delivered hardware.
    peer="spacex_baseline/out/schedules.json"
    peer_data=read(peer)
    cross={}
    for case,x in peer_data["cases"].items():
        totals=x["totals"]
        earth=sum(y["mercury_earth_landed_t"] for y in x["annual"])
        check(earth,totals["mercury_earth_landed_t"])
        cross[case]=dict(workshop=x["milestones"]["mercury_workshop"],district=x["milestones"]["mercury_district"],
            first_pair=x["milestones"]["mercury_first_pair"],earth_t=earth,
            regional_t=totals["mercury_regional_received_t"],unmanifested_BLK1_earth_t=110+sums["earth_landed_kg"]/1000-earth)
    put("blockers/blk1_checks.json",dict(result="PASS for accounting and scenario bounds; zero actual receipts",
        procurement_rows=len(parts),growth_years=len(grow),port_schedule_years=len(schedule),
        total_earth_including_founder_t=110+sums["earth_landed_kg"]/1000,post_founder_surface_GWh=sums["surface_GWh"],
        steady_inbound_t_per_year=issued,spx_snapshot_sha256=fingerprints([peer]),spx_cases=cross))
    print(f"Passed {len(parts)} procurement rows, {len(grow)} annual builds, {len(schedule)} fleet years, energy, thermal, freight and SPX cross-checks.")

if __name__=="__main__":
    main()
