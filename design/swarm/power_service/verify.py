"""Reconcile published service ledgers without rerunning the dispatch producer."""
from pathlib import Path
import hashlib
import json
import math
from pint import UnitRegistry

here = Path(__file__).resolve().parent
p = json.loads((here/"out/service.json").read_text())
u = UnitRegistry()
checks = {}
def check(name, actual, expected, tolerance=1e-7):
    checks[name] = dict(actual=actual,expected=expected,absolute_tolerance=tolerance,
                        passed=abs(actual-expected)<=tolerance)

w = p["trade"][0]
i = w["current_A"]*u.A
check("10 kW at receiving meter",(.96*i*w["receiver_voltage_V"]*u.V).to("kW").magnitude,10.)
check("cable Ohmic heating",(i**2*w["loop_ohm"]*u.ohm).to("kW").magnitude,w["heat"]["distributed_I2R_kW"])
for row in p["trade"]:
    name = row["path"]
    inventory = sum(row["BOM_kg"].values())+row["source_towers_clear"]*p["project_tower_kg"]+1556
    check(name+" installed mass kg",inventory,row["source_plus_link_kg"])
    heat = row["radiator_flux_W_m2"]*row["radiator_m2"]/1000
    check(name+" emitting area meets endpoint heat kW",heat,row["source_heat_kW"]+row["receiver_heat_kW"])
    check(name+" full power allocation kW",10+heat+row["spill_kW"]+(w["heat"]["distributed_I2R_kW"] if row is w else 0),row["dc_input_kW"])
for d in p["dispatch"]:
    k = d["config"]
    check(k+" annual critical load",d["essential_served_kWh"]+d["essential_unserved_kWh"],d["base_kW"]*8760)
    check(k+" delivered shifts",d["assay_kWh"],8*d["assay_hours"])
    check(k+" cyclic store",d["charge_input_kWh"]*.95,d["internal_withdrawal_kWh"])
    check(k+" source, use, losses",d["annual_balance_error_kWh"],0.)
check("six tower combined fault contract",p["dispatch"][2]["assay_hours"],3000)
check("four tower compound stress rejected",p["dispatch"][1]["assay_hours"],0)
check("specific pack storage screen",p["storage"][1]["installed_battery_kg_per_continuous_kW"]*140/1050*.85*.8*.95,168)
check("complete six-tower mass",6*157+1016+w["link_only_kg"]+4*35/(140/1050),p["selected_installed_kg"])
check("combined thermal fault older pack fails",int(p["dispatch"][4]["essential_unserved_kWh"]>0),1)
check("combined thermal fault final service delivered",p["dispatch"][5]["essential_unserved_kWh"],0)
check("combined thermal fault final shifts delivered",p["dispatch"][5]["assay_hours"],3000)
check("Mercury freight energy from R3 gross tonnes",17761.005954668508*1000*45/3.6e6,p["driver_charger"]["annual_GWh"][1],.001)
assert all(x["passed"] for x in checks.values())
inputs = ["out/service.json","model.py","../moon/calcs/polar_field.py","../moon/calcs/parts.tsv","../moon/calcs/site/ridge.npz"]
out=dict(checks=checks,passed=len(checks),input_sha256={n:hashlib.sha256((here/n).read_bytes()).hexdigest() for n in inputs},
         qualification="No installed service. One synthetic fault year on inherited 2035 terrain; heaters, deployment, mass and twenty-year life unverified.")
(here/"out/verification.json").write_text(json.dumps(out,indent=2)+"\n")
