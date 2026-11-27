"""Independent acceptance checks for geometry, energy conservation and fault cases."""
from pathlib import Path
import json
import hashlib
import math
from pint import UnitRegistry

here=Path(__file__).resolve().parent
u=UnitRegistry()
def read(p):
    return json.loads((here/p).read_text())
t=read("out/traffic.json")
p=read("out/optics.json")
old=read("../architecture/out/dense_reference_current_cap.json")
checks={}
def check(name,v,ref,tol=1e-7):
    checks[name]=dict(actual=v,reference=ref,abs_tolerance=tol,passed=abs(v-ref)<=tol)

for name,b in t["population_cases"].items():
    lo,hi=b["band_AU"]
    r=(lo+hi)/2
    cap=((hi-lo)*u.au/(b["radial_pitch_m"]*u.m)*(2*math.pi*r*u.au)/(b["along_pitch_m"]*u.m)).to("").magnitude
    check(name+" annular capacity ratio",cap/b["max_one_plane_per_radius_slots"],1.)
    rate=(b["number_density_m3"]/u.m**3*625*u.m**2*b["mean_relative_speed_assumed_m_s"]*u.m/u.s).to("1/day").magnitude
    check(name+" fragment encounters/day",rate,b["fragment_625m2_per_day"])
    T=b["debris"][1]["max_overlap_days_for_R_lt_1"]
    check(name+" branching threshold",100*(-math.expm1(-rate*T)),1)
for c in p["cases"]:
    check(c["case"]+" packets escaping",c["escape_fraction"],1.)
    check(c["case"]+" net crossing all spheres",c["net_radial_all_observers"],1.)
    for r,d in c["observer_by_radius_and_sine_latitude"].items():
        e=d["0.0"]
        check(c["case"]+" channel sum "+r,e["disk"]["mean"]+e["other_SW"]["mean"]+e["IR"]["mean"],e["incident"]["mean"])
        check(c["case"]+" absorbed proxy "+r,e["incident"]["mean"]+e["IR"]["mean"]*(1/.7-1),e["absorbed_proxy"]["mean"])
c=p["cases"][2]
e=c["observer_by_radius_and_sine_latitude"]["1.0"]["0.0"]
check("capture reproduction four combined standard errors",c["photospheric_first_PV"]["mean"],old["first_photospheric_fraction"],
      4*math.hypot(c["photospheric_first_PV"]["batch_se"],old["first_photospheric_se"]))
check("Earth heat proxy reproduction",e["absorbed_proxy"]["mean"],old["earth_mixed_absorbed_relative_to_bare_SW_albedo_0p3"],.08)
check("unit Sun control",p["cases"][0]["observer_by_radius_and_sine_latitude"]["1.0"]["0.0"]["incident"]["mean"],1.,.05)
for f in t["faults"]:
    check("CW exact radial solution "+str(f["outage_h"]),f["analytic_error_m"],0.,.01)
check("sparse 72-hour grid violations in sample",t["faults"][1]["fraction_leaving_half_500km_lane"],0.)
check("older grid fails 72-hour test",int(t["faults"][1]["fraction_leaving_half_200km_lane"]>0),1)
check("sparse grid fails seven-day test",int(t["faults"][2]["fraction_leaving_half_500km_lane"]>0),1)
assert all(x["passed"] for x in checks.values())
inputs=["optics.py","model.py","out/traffic.json","out/optics.json","../collector/out/industrial_control.json",
        "../collector/out/industrial_generator.json","../architecture/out/dense_reference_current_cap.json",
        "../architecture/out/reference_orbits.json","../../sim/out/statite_cap_v3.json"]
out=dict(passed=len(checks),checks=checks,input_sha256={n:hashlib.sha256((here/n).read_bytes()).hexdigest() for n in inputs},
         qualification="No admitted dense population. Finite sample, gray local Sun, averaged shells, mixed debris and bounded fault tests.")
(here/"out/verification.json").write_text(json.dumps(out,indent=2)+"\n")
