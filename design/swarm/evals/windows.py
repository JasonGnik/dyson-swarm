"""Independent check of dated cargo transfers using Kepler's elliptic Lagrange coefficients."""
import math
import numpy as np
from scipy.interpolate import CubicHermiteSpline
from scipy.optimize import brentq
from ledger import GM
from transport import transfer,NASA
def propagate(pos,vel,seconds,mu):
    r=np.linalg.norm(pos)
    a=1/(2/r-np.dot(vel,vel)/mu)
    if a<=0:raise ValueError("non-elliptic recorded transfer requires a hyperbolic comparison")
    n=math.sqrt(mu/a**3)
    A=1-r/a
    B=np.dot(pos,vel)/math.sqrt(mu*a)
    target=n*seconds
    def time_eq(E):
        return E-A*math.sin(E)+B*(1-math.cos(E))-target
    E=brentq(time_eq,0,target+4)
    f=1-a/r*(1-math.cos(E))
    g=seconds-(E-math.sin(E))/n
    endpoint=f*pos+g*vel
    norm=np.linalg.norm(endpoint)
    fd=-math.sqrt(mu*a)/(r*norm)*math.sin(E)
    gd=1-a/norm*(1-math.cos(E))
    return endpoint,fd*pos+gd*vel

def evaluate(a):
    w="logistics/calcs/windows.json"
    eph="logistics/calcs/de440s_knots.npz"
    if not all((a.root/p).exists() for p in (w,eph)):return
    rows=a.read(w)
    a.context("logistics",w,eph,"logistics/calcs/trajectories.py",NASA)
    mu=GM/1e9
    residuals=[]
    comparisons=[]
    with np.load(a.root/eph) as bank:
        planets={k:CubicHermiteSpline(bank["jd"],bank[k][:,:3],bank[k][:,3:]*86400) for k in ("earth","venus","mercury")}
    for row in rows:
        for i,leg in enumerate(row["legs"]):
            dt=(leg["end_JD_TDB"]-leg["start_JD_TDB"])*86400
            origin=planets[leg["origin"]]
            dest=planets[leg["destination"]]
            pos=np.array(leg["initial_position_km"])
            vel=np.array(leg["initial_velocity_kms"])
            endpoint,final=propagate(pos,vel,dt,mu)
            residuals.extend([np.linalg.norm(pos-origin(leg["start_JD_TDB"])),np.linalg.norm(endpoint-dest(leg["end_JD_TDB"]))])
            if i==0:
                excess=np.linalg.norm(vel-origin(leg["start_JD_TDB"],1)/86400)
                comparisons.append(("departure km/s",row["departure_vinf_kms"],excess))
            if i==len(row["legs"])-1:
                excess=np.linalg.norm(final-dest(leg["end_JD_TDB"],1)/86400)
                comparisons.append(("arrival km/s",row["arrival_vinf_kms"],excess))
        comparisons.append(("elapsed days",row["time_days"],row["arrival_JD"]-row["depart_JD"]))
    if residuals:
        a.check("Dated conic endpoints",max(residuals)<1,
                "Repropagate stored launch states with elliptic Kepler coefficients to the same DE440s Hermite ephemeris. One-kilometre numerical agreement screen, excluding planetary approach/navigation errors.",
                dict(routes=len(rows),legs=len(residuals)//2,max_endpoint_error_km=max(residuals),
                     elapsed_range_days=[min(r["time_days"] for r in rows),max(r["time_days"] for r in rows)],
                     circular_Hohmann_days=transfer(1,.387098)[2]))
        a.pairs("Transfer dates and excess velocities",comparisons,"Independent terminal velocity and ephemeris derivative.",atol=1e-5)

def staging(a):
    import json
    import os
    import sys
    import subprocess
    from pathlib import Path
    from datetime import date
    path="logistics/out/logistics.json"
    d=a.read(path)
    if not d.get("mercury_windows") or not (a.root/"logistics/calcs/campaign.py").exists():return
    a.context("logistics",path,"logistics/calcs/arrival.py","logistics/calcs/campaign.py")
    env={**os.environ,"NUMBA_CACHE_DIR":str(a.root.parent/".numba"),"PYTHONDONTWRITEBYTECODE":"1","OPENBLAS_NUM_THREADS":"1"}
    run=subprocess.run([sys.executable,"-B",str(Path(__file__).with_name("replay_freight.py")),str(a.root)],env=env,
                       text=True,capture_output=True,timeout=150,check=True)
    r=json.loads(run.stdout)
    pubs={x["departure"]:x for x in d["mercury_windows"]}
    pairs=[];tank=[];chron=[]
    for route in r["routes"]:
        day=route["departure"]; comp=pubs[day]; asm=route["assembly"]; stages=route["stage_list"]
        for i,s in enumerate(stages):
            wet=s["wet_stack_t"]
            burnout=s["downstream_t"]+sum(s["component_t"].values())+s["trapped_t"]
            dv=.00980665*(445 if s["kind"]=="hydrolox" else 320)*math.log(wet/burnout)
            pairs.extend([(day+" stage "+str(i),s["command_kms"],dv),(day+" wet t",wet,burnout+s["prop_t"]-s["trapped_t"])])
        pairs.append((day+" initial LEO t",comp["initial_LEO_t"],stages[-1]["wet_stack_t"]))
        tank.append((day+" fluid launches",asm["propellant_launches"],math.ceil(sum(s["prop_t"] for s in stages)/(.985*70))))
        events=[date.fromisoformat(e["date"]) for e in asm["events"]]
        chron.append(sorted(events)==events and events[-1]<date.fromisoformat(day)<date.fromisoformat(comp["site"]["date"]))
    for case in r["refills"]:
        if not case["feasible"]:continue
        dry=case["net_t"]+120
        tank.extend([("refill log",case["tankers"],sum("tanker launch" in event[1] for event in case["events"])),
            ("refill delta-v",case["dv_kms"],.00980665*365*math.log((dry+case["loaded_t"]-case["vented_t"])/(dry+case["trapped_t"])))])
    a.pairs("Freight stage and lander rocket equations",pairs,"Recreate the selected dated producer stages in a private snapshot. Independently extend dry hardware and apply Tsiolkovsky with trapped propellant. Compare initial stack with the published route.")
    a.pairs("Tanker counts and refill maneuvers",tank,"Sum all propellant including lander, account for transfer loss and round up to whole deliveries. Check tankers against discrete refilling events.")
    a.check("Cargo assembly to surface chronology",len(chron)==len(pubs) and all(chron),"Check every booked assembly event precedes departure, with touchdown after departure.",dict(published=len(pubs),reconstructed=len(chron)))

def campaign(a):
    from collections import defaultdict
    from current_physics import dictionaries
    from datetime import date
    doc="logistics/out/logistics.json";windows="logistics/out/mission_windows.json"
    d=a.read(doc)
    if not d.get("mercury_sorties") or not (a.root/windows).exists():return
    a.context("logistics",doc,windows,"logistics/calcs/campaign.py","logistics/calcs/arrival.py")
    windows_data=a.read(windows)
    stage=[]; refill=[]; manifests=[]; balances=[]
    for path,row in [*dictionaries(d),*dictionaries(windows_data)]:
        if {"wet_stack_t","trapped_t","stage_dry_t","command_kms","component_t","downstream_t","kind"}<=row.keys() and row["kind"] in ("hydrolox","storable"):
            wet=row["wet_stack_t"];dry=sum(row["component_t"].values())+row["downstream_t"]
            stage.extend([(path+" wet tonnes",wet,dry+row["prop_t"]),
                          (path+" command km/s",row["command_kms"],.00980665*(445 if row["kind"]=="hydrolox" else 320)*math.log(wet/(dry+row["trapped_t"])))])
        if {"tankers","loaded_t","events","vented_t","net_t","trapped_t","dv_kms"}<=row.keys():
            dry=row["net_t"]+120
            refill.extend([(path+" tanker events",row["tankers"],sum("tanker launch" in e[1] for e in row["events"])),
                           (path+" delta v",row["dv_kms"],.00980665*365*math.log((dry+row["loaded_t"]-row["vented_t"])/(dry+row["trapped_t"])))])
        if {"expected_total_input_GWh","lifetime_useful_GWh","net_useful_less_input_GWh"}<=row.keys():
            balances.append((path+" net GWh",row["net_useful_less_input_GWh"],row["lifetime_useful_GWh"]-row["expected_total_input_GWh"]))
    for ship in d["mercury_sorties"]:
        obj=ship["assembly"]
        manifests.append((ship["departure"]+" tanker deliveries",obj["propellant_launches"],math.ceil(obj["wet_storage_t"]/(70*.985))))
    manifests.append(("campaign launches",d["campaign_launches"],sum(x["incremental_project_launches"] for x in d["phases"])))
    a.pairs("All published chemical stage records",stage,"Use wet mass, independently extended dry hardware, trapped propellant and the stage-specific Isp.")
    a.pairs("Starship event counts and rocket equations",refill,"Count real tanker docking events, exclude scrubs and compare the delivered propellant with the required velocity increment.")
    a.pairs("Orbital tanker deliveries and campaign totals",manifests,"Apply 70 t per berthing tanker and 1.5% loss. Sum all booked phase launches.")
    a.pairs("Service useful lifetime energy",balances,"Each named meter nets the expected program input from the gross useful electricity.")
    times=defaultdict(list)
    for e in d["vehicle_handoffs"]:times[e["flight"]].append(date.fromisoformat(e["date"]))
    a.check("Chronology of vehicle handoffs",all(q==sorted(q) for q in times.values()),"Check the event sequence independently for each flight.",dict(flights=len(times),handoffs=sum(map(len,times.values()))))
    ph=d["phases"]
    dates=[[v["start_years"][i] for v in ph if v["start_years"][i] is not None] for i in range(3)]
    a.row("PASS" if all(t==sorted(t) for t in dates) else "WARN","Phase start order","Phases include independent branches. An inversion requires an explicitly documented parallel schedule if phase numbers imply precedence.",dict(ordered_start_years=dates))
