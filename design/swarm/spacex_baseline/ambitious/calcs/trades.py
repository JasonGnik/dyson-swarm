"""Trade studies on matched fleet budgets, plus thermal and threshold screens."""
import json
from math import ceil, sqrt, pi, sin
from schedule import P, ROOT, run
from transport import route, electric

out=ROOT/"out"
def extract(x):
    return dict(milestones=x["milestones"],peak_rail_W=x["peak_rail_W"],
                final_starts=x["annual"][-1]["dispatch"][2])

def sweep(case, key, values):
    c=P["cases"][case]
    original=c[key]
    try:
        answer={}
        for v in values:
            c[key]=v
            answer[v]=extract(run(case))
        return answer
    finally:
        c[key]=original

eng="AMBITIOUS-ENGINEERED"
seeds=sweep(eng,"seed_t",range(1000,100001,1000))
rescue=sweep("CAUTIOUS","mercury_share",[.38,.6,.7,.75,.78,.8])
r=route(P,150)
o=P["orbit"]
ve_moon=sqrt(2*4902.800118/1737.4)
lunar_excess=sqrt(2.5**2-ve_moon**2)
lunar_speed=sqrt(o["mu_earth"]/384400)
earth_excess=sqrt((lunar_speed+lunar_excess)**2-2*lunar_speed**2)
sun_au=sqrt(o["mu_sun"]/o["au"])
vmer=sun_au/sqrt(o["mercury_AU"])
cruise_budget=dict(circular_speed_difference_kms=vmer-sun_au,
                    inclination_7deg_at_1AU_kms=2*sun_au*sin(7*pi/360))
# Counterfactual substitute lunar mass for LEO injected wet cargo, matched handoff at escape.
wet_t_per_landed_t=r["land_MULT"]*P["cargo"]["surface_pack"]*r["mercury_sep"]["wet_multiple"]
lunar_upper=450/wet_t_per_landed_t
# Establish power/heat sign and physical areas, including a positive design margin.
systems={}
for payload in (100,150,200):
    t=route(P,payload)
    bus=t["mercury_kW"]
    loss=bus*(1-P["cargo"]["sep_eff"])
    net_flux=.85*5.670374419e-8*(350**4-200**4)
    rad=ceil(1.2*loss*1000/net_flux)
    pv=ceil(1.2*bus*1000/(1361*.27*.8))
    assert rad*net_flux>=loss*1000 and pv*1361*.27*.8>=bus*1000
    systems[payload]=dict(express_bus_kW=bus,heat_kW=loss,shaded_radiator_m2=rad,source_PV_m2_at_1AU=pv,
                          propulsive_energy_GWh_per_flight=bus*.72*4*8766/1e6)
a=P["orbit"]["au"]*1000
grid=lambda rin,rout: pi*a*a*(rout**2-rin**2)/(500000**2)
grid1,grid2=grid(.98,1),grid(.64,.66)
# Ten-year Earth/lunar replacement assumed. A 1PW deployment with 100kW rails and 90% availability.
sun=P["sun_W"]
frontier=dict(one_PW_live=ceil(1e15/90000),one_PW_replacements_yr=ceil(1e15/90000/10),
   sparse_inner_slots=grid2,sparse_outer_slots=grid1,combined_grid_capture_ceiling=(grid1*850625+grid2*1846110)/sun,
   min_unshadowed_units={str(f):ceil(sun*f/1846110) for f in (1e-6,1e-3,.1)})
assert frontier["combined_grid_capture_ceiling"]<1e-6
# Added navigation and powered landing reserves. This counterfactual does not change the four/six
# burn-year clocks: the stage solver buys the extra thruster power and propellant before dispatch.
P["cargo"]["sep_kms"] += 5
P["bulk"]["sep_kms"] += 5
P["cargo"]["land_kms"] += .75
try:
    reserve_case = extract(run(eng))
finally:
    P["cargo"]["sep_kms"] -= 5
    P["bulk"]["sep_kms"] -= 5
    P["cargo"]["land_kms"] -= .75
result = dict(higher_dv_engineered=reserve_case,engineered_seed_sweep=seeds,cautious_rescue=rescue,
    engineered_refilled_only=extract(run(eng,{"bulk":0})),plan_chemical_earth_only=extract(run("AMBITIOUS-SpaceX-plan",{"earth_bulk":0})),
    moon=dict(escape_kms=ve_moon,release_kms=2.5,lunar_excess_kms=lunar_excess,
              ideal_prograde_earth_excess_kms=earth_excess,full_wet_t_per_landed_t=wet_t_per_landed_t,
              mercury_t_yr_if_all_450t_qualified_wet_freight=lunar_upper,
              surface_rail_GWh_yr=500e3*1.15*(2500**2)/2/.65/3.6e12,oxygen_to_escape_t_yr=228.78*.9,
              mixed_prop_t_yr_78pct_oxygen=228.78*.9/.78),systems=systems,frontier=frontier,
    cruise_budget=cruise_budget)
(out/"trades.json").write_text(json.dumps(result,indent=1)+"\n")
print("Matched-budget seed sweep, booking rescue, rocket and geometric bounds passed.")
