"""Read emitted rows independently, verify ledgers and derive one-at-a-time tornado."""
import json
import math
from pathlib import Path
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pint import UnitRegistry
from schedule import ROOT, P, run

U = UnitRegistry()
out = ROOT/"out"
result = json.loads((out/"schedules_ambitious.json").read_text())
inputs = dict(cadence=[0.5,2],payload=[0.75,1.25],refills=[0.75,1.5],cost=[0.5,2],
              chips=[0.25,2],doubling=[0.5,2],closure=[0.9,1.1],power=[0.25,1.5],
              driver=[0.25,2],precision=[0.5,2],transit=[-2,3])
def summary(case):
    return dict(milestones=case["milestones"],peak_rail_W=case["peak_rail_W"],
                peak_capture=case["peak_capture"],last_mercury_pairs=case["annual"][-1]["live"][2],
                final_mercury_annual_starts=case["annual"][-1]["dispatch"][2])
sensitivity = {n:{k:[summary(run(n,{k:v})) for v in ends] for k,ends in inputs.items()}
               for n in P["cases"]}
(out/"tornado.json").write_text(json.dumps(dict(ranges=inputs,results=sensitivity),indent=1)+"\n")

# Use units and mass ratios independently of the transport implementation.
def close(a,b,tol=1e-7):
    assert math.isclose(a,b,abs_tol=tol,rel_tol=1e-9),(a,b)
verification = {}
i,prod = P["industry"],P["products"]
for name,case in result["cases"].items():
    c = P["cases"][name]
    mark = case["milestones"]
    launches, ships, annual = 0,0,case["annual"]
    queues = defaultdict(lambda:[0,0,0])
    expected_receipts = defaultdict(float)
    old = dict(mercury_stock_t=0,core_t=0,port_t=0,seed_t=0,aux_t=0,moon_stock_t=0,
               moon_campuses=0,moon_yards=0,total_received_t=0)
    active = [0,0,0]
    for row in annual:
        y = row["year"]
        r = case["routes"][str(row["payload_t"])]
        cycles = row["mercury_express"]
        close(row["used"],sum(row[k] for k in ("moon_flights","mercury_express_flights","mercury_bulk_flights","kit_flights","earth_flights","station_flights")))
        assert row["used"]<=row["slots"]<=row["fleet"]
        assert row["usd"]<=1e9*c["budget_Busd_yr"]+1
        assert row["moon_sorties"]<=c["ship_builds_yr"]
        assert row["wafer_used"]<=row["wafer_budget"]+1e-6 and row["chip_W_used"]<=row["chip_W_budget"]+1e-5
        assert row["terminal_t"]<=row["port_capacity_t"]+1e-8
        assert row["surface_TJ"]<=row["surface_available_TJ"]+1e-6
        expected_receipts[y+c["inward_years"]]+=cycles*r["mercury_net_t"]
        expected_receipts[y+c["inward_years"]+P["bulk"]["extra_years"]]+=row["mercury_bulk_flights"]*r["bulk_net_t"]
        close(row["receipts_t"],expected_receipts[y])
        close(row["total_received_t"],old["total_received_t"]+row["receipts_t"])
        expected_used = (row["seed_t"]-old["seed_t"] + row["aux_t"]-old["aux_t"] + row["mercury_maint_t"]
                         +row["mercury_product_import_t"]+row["core_add_t"]*(1-row["local_core_fraction"])
                         +row["port_add_t"]*(1-row["local_port_fraction"]))
        close(row["mercury_product_import_t"],sum(row[k] for k in ("founding_kit_t","spares_kit_t","whole_stage_increment_t")))
        assert row["terminal_t"]*40.142/3.6/2615.948559 <= row["active_ports"]*320*.040438 + 1e-6
        close(row["mercury_stock_t"],old["mercury_stock_t"]+row["receipts_t"]-expected_used)
        close(row["core_t"],old["core_t"]+row["core_add_t"]+row["prefab_commissioned_t"])
        lagged = y-P["seed_accept_years"][name]-P["start"]
        if lagged>=0:
            delivered_trains = math.floor((annual[lagged]["seed_t"]+1e-7)/1000)
            previous_trains = math.floor((annual[lagged-1]["seed_t"]+1e-7)/1000) if lagged else 0
            close(row["prefab_commissioned_t"],1000*(delivered_trains-previous_trains))
        close(row["port_t"],old["port_t"]+row["port_add_t"])
        close(row["moon_stock_t"],old["moon_stock_t"]+row["moon_received_t"]-row["moon_upkeep_t"]
              -row["moon_add"]*i["campus_t"]-i["moon_initial_t"]*(mark["moon_pilot"]==y)
              -i["moon_rail_yard_t"]*(row["moon_yards"]-old["moon_yards"]))
        for idx,count,delay,life in [(0,row["earth_fast"],1,10),(0,row["earth_slow"],3,10),
                                     (1,row["dispatch"][1],3,10),(2,row["dispatch"][2],4,20)]:
            queues[y+delay][idx] += count
            queues[y+delay+life][idx] -= count
        active=[a+b for a,b in zip(active,queues[y])]
        assert active==row["live"]
        close(sum(n*prod[k+"_rail_W"] for n,k in zip(active,("earth","lunar","mercury")))*prod["duty"],row["rail_W"])
        close(sum(n*prod[k+"_capture_W"] for n,k in zip(active,("earth","lunar","mercury")))/P["sun_W"],row["solar_fraction"],1e-26)
        launches += row["used"]
        ships += row["moon_sorties"]
        old = row

    r = case["routes"][str(c["mature_payload_t"])]
    detailed = {}
    for key,rate,years in [("mercury_sep",P["cargo"]["sep_kms"],4),("bulk_sep",P["bulk"]["sep_kms"],6),("earth_bulk_sep",9,2),("lunar_sep",9,2)]:
        b=r[key]
        ve=P["cargo"]["sep_isp_s"]*U.s*P["orbit"]["g0"]*U.m/U.s**2
        dv=ve*math.log(b["wet_multiple"]/(1+b["bus_t_per_t"]))
        close(dv.to("km/s").magnitude,rate)
        inj=(b["prop_t_per_t"]*U.tonne*ve**2/(2*P["cargo"]["sep_eff"])).to("GWh")
        metered=(b["kW_per_t"]*U.kW*years*P["cargo"]["seconds_yr"]*U.s*P["cargo"]["sep_duty"]).to("GWh")
        close(inj.magnitude,metered.magnitude)
        detailed[key]=inj.magnitude
    # Ideal thermal screen for the express power train at a shaded site.
    annual_sec=P["cargo"]["seconds_yr"]
    eff=P["cargo"]["sep_eff"]
    heat_kW=r["mercury_kW"]*(1-eff)
    flux=0.85*5.670374419e-8*(350**4-200**4)
    surface_mult=r["land_MULT"]*P["cargo"]["surface_pack"]
    economics={}
    for mode,net,flights in [("express",r["mercury_net_t"],r["mercury_flights"]),("bulk",r["bulk_net_t"],1)]:
        economics[mode]={str(k):dict(packets=math.ceil(k/net),launches=math.ceil(k/net)*flights,
                                    launch_USD=math.ceil(k/net)*flights*c["mature_payload_t"]*1000*c["usd_kg"])
                         for k in (1000,10000,100000)}
    port_year=mark["mercury_port"]
    through=[z for z in annual if port_year and z["year"]<=port_year]
    verification[name]=dict(rows=len(annual),total_flights=launches,stranded_moon_ships=ships,
        peak_year=max(annual,key=lambda z:z["rail_W"])["year"],at_port=through[-1] if through else None,
        mercury_launches_through_port=sum(z["mercury_express_flights"]+z["mercury_bulk_flights"] for z in through) if through else None,
        mercury_launch_USD_through_port=sum((z["mercury_express_flights"]+z["mercury_bulk_flights"])*z["payload_t"]*1000*c["usd_kg"] for z in through) if through else None,
        tug_input_GWh_t_landed={k:detailed[k]*surface_mult for k in ("mercury_sep","bulk_sep")},
        express_heat_kW=heat_kW,express_radiator_one_face_m2=heat_kW*1000/flux,
        express_array_m2=r["mercury_kW"]*1000/(1361*.27*.80),pure_route_trade=economics)
(out/"verification.json").write_text(json.dumps(dict(result="PASS",cases=verification),indent=1)+"\n")
fig,axs=plt.subplots(1,3,figsize=(12,5.3),sharey=False,layout="constrained")
eng="AMBITIOUS-ENGINEERED"
case=result["cases"][eng]
for ax,(title,base,fn) in zip(axs,[("First GW (year)",case["milestones"]["GW"],lambda q:q["milestones"]["GW"]),
                                   ("Peak power (GW)",case["peak_rail_W"]/1e9,lambda q:q["peak_rail_W"]/1e9),
                                   ("First Mercury pair (year)",case["milestones"]["mercury_pair"],lambda q:q["milestones"]["mercury_pair"])]):
    values={k:[fn(s) for s in pair] for k,pair in sensitivity[eng].items()}
    ordered=sorted(values,key=lambda k:max(abs(t-base) if t is not None else 1e6 for t in values[k]))
    for idx,k in enumerate(ordered):
        for sign,value in enumerate(values[k]):
            if value is not None:
                ax.plot([base,value],[idx+.10*sign,idx+.10*sign],color=["#257493","#ae5837"][sign],lw=3)
                ax.scatter(value,idx+.10*sign,color=["#257493","#ae5837"][sign],s=10)
            else:
                ax.text(.98,idx,"open",transform=ax.get_yaxis_transform(),ha="right",fontsize=8)
    ax.axvline(base,color="#353535",lw=.8)
    ax.set_yticks(range(len(ordered)),ordered,fontsize=8)
    ax.set_title(title,fontsize=11)
    ax.grid(axis="x",alpha=.2)
fig.suptitle("Engineered schedule under one change at a time\nBlue = lower input     Rust = higher input     Open = no crossing by 2500",fontsize=12)
fig.savefig(out/"tornado.png",dpi=150)
print("Reconciled calendar, physical units, budgets and stocks for",sum(v["rows"] for v in verification.values()),"years;",2*len(inputs)*len(verification),"perturbed schedules.")
