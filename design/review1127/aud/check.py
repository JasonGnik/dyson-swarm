"""Cross-reference only after independent outputs exist. Includes quantitative regression gates."""
import csv
import json
from pathlib import Path
from math import isclose, pi, sin, cos, radians, sqrt
D=Path(__file__).resolve().parent
design=D.parents[1]
read=lambda p:json.loads(p.read_text())
mirror=read(design/"calcs/out/01_mirrors.json")
phys=read(D/"mission.json")
o=read(D/"optics.json")
p=read(D/"planets.json")
screen=read(design/"sim/out/v3_checks.json")
t=read(D/"trim.json")
checks={}
def compare(label,actual,reference,rel):
    checks[label]=dict(actual=actual,reference=reference,max_relative_difference=rel,
                       pass_check=isclose(actual,reference,rel_tol=rel))
S=mirror["statite"]
b=S["thrust"]["value"]
shade=mirror["earth_sunshade"]
for key,actual,ref,tol in [
    ("thrust",o[1]["force_N"],b,.001),("total mass",o[1]["mass_kg"],S["mass"]["value"],.001),
    ("area",o[1]["area_m2"],S["area"]["value"],1e-12),
    ("bright disk",o[1]["direct_gain"],shade["earth_gain_local_design"],.0003),
    ("shade",o[1]["block"],shade["blocking_fraction"],.001),
    ("peak temperature",o[1]["max_K"],S["peak_temperature"]["value"],.001),
    ("narrow rim",o[3]["force_N"],S["alpha_thrust"]["value"],.001),
    ("time",phys["runs"][3]["ideal_trip_Myr"],screen["S_alpha_cen"]["burn_Myr"],.001)]:
    compare(key,actual,ref,tol)
for key in ("1","10","100","Alpha"):
    reference=screen["S_alpha_cen"] if key=="Alpha" else screen["S_polar"][key]
    compare("Neptune "+key,p["25_nodes_0.001_Myr"][key]["fraction_of_e_limit"],reference["peak_ratio"],.002)
# Independent zero-return, point-source optical momentum, with equal opposed cants.
lo=cos(radians(75))
exact=(1+.9*cos(2*radians(1)))*(1-lo**2)/4*(1/1.1)**2*3.828e26/299792458
compare("paired cant optical force vs exact point-source limit",o[5]["force_N"]-o[5]["film_IR_force_N"],exact,.0001)
for row in o:
    assert abs(sum(row["escapes_L"])-1)<1e-9
for row in t:
    if row["iteration"]=="independent_mesh_seed":
        assert row["peak_normalized_lateral_force"]<.0002
assert all(x["pass_check"] for x in checks.values())
# Project ledgers used only to demonstrate the difference between absorbed and incident power.
ds=read(design/"swarm/architecture/out/dense_reference_current_cap.json")
direct=ds["earth_mixed_photospheric"]
sw=ds["earth_mixed_shortwave"]
lw=ds["earth_mixed_longwave"]
sparse_abs=1+(o[1]["direct_gain"]-1)+sum(o[1]["ir_inner_outer"])/.7
aux=dict(dense_incident=sw+lw,dense_absorbed=sw+lw/.7,dense_direct_only_block_absorbed=(sw+lw/.7-1)/direct,
         sparse_direct_only_block_absorbed=(sparse_abs-1)/o[1]["direct_gain"],
         sparse_absorbed_after_bolometric_shade=1+(1/.7-1)*sum(o[1]["ir_inner_outer"]),
         CAD_fixed_foil_kg=880*o[1]["area_m2"]/1e6,
         CAD_fixed_film_fraction=.8877039239531078,
         older_passive_30deg_ShK_N=3.828e26/299792458*sin(radians(30))**2/4,
         ShK_75deg_accel=3.828e26/299792458*sin(radians(75))**2/4/phys["sun_mass_kg"],
         ideal_polar_no_return_check_N=exact)
# Derive reported comparisons from the fine checks, independent of iteration count.
final=[row for row in t if row["iteration"]=="independent_mesh_seed"]
aux["paired_final_improvement"]=final[1]["force_N"]/b-1
aux["paired_final_vs_control_trimmed"]=final[1]["force_N"]/final[0]["force_N"]-1
aux["paired_final_alpha_Myr"]=phys["runs"][3]["ideal_trip_Myr"]*sqrt(o[3]["force_N"]/final[2]["force_N"])
with (design/"swarm/bom/out/bom.csv").open() as f:
    aux["bom_csv_data_lines"]=sum(1 for _ in csv.DictReader(f))
(D/"checks.json").write_text(json.dumps(dict(checks=checks,diagnostics=aux),indent=2)+"\n")
print(len(checks),"comparison gates passed",aux)
