"""Traffic admission screens. Rates conditional on the named population and mixing model."""
import json
import math
from pathlib import Path

import numpy as np
from pint import UnitRegistry
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
SWARM = HERE.parent
u = UnitRegistry()
AU = (1*u.au).to("m").magnitude
GM = 1.3271244e20
L = 3.828e26
C = 299792458.
S = math.sin(math.radians(12))
DAY = 86400.
YEAR = DAY*365.25
AREA = 625.
GEN = json.loads((SWARM/"collector/out/industrial_generator.json").read_text())
CTRL = json.loads((SWARM/"collector/out/industrial_control.json").read_text())
OLD = json.loads((SWARM/"architecture/out/dense_reference_current_cap.json").read_text())


def srp(r, mass):
    return 1.14*L*AREA/(4*math.pi*(r*AU)**2*C*mass)


def shell(lo,hi,count,radial,along):
    mid = (lo+hi)/2
    period = 2*math.pi*math.sqrt((mid*AU)**3/GM)
    vol = 4*math.pi*S*AU**3*(hi**3-lo**3)/3
    density = count/vol
    v = .2*math.sqrt(GM/(mid*AU))
    def rate(area):
        return (density/u.m**3 * area*u.m**2 * v*u.m/u.s).to("1/day").magnitude
    hit = rate(625.)
    cap = math.pi*(hi**2-lo**2)*AU**2/(radial*along)
    tau = AREA*math.log(hi/lo)/(2*radial*along)
    # Count-weighted geometric mean inverse square for one plane per radius, dN/dr ∝ r.
    actual_tau = count/cap*tau
    debris = []
    for fragments in (10,100,1000):
        crit = -math.log1p(-1/fragments)/hit
        debris.append(dict(damaging_daughters=fragments,max_overlap_days_for_R_lt_1=crit,
                           R_at_1day=fragments*(-math.expm1(-hit)),
                           R_at_30days=fragments*(-math.expm1(-30*hit)),
                           R_at_20years=fragments*(-math.expm1(-20*365.25*hit))))
    intact = rate(math.pi*70**2)
    return dict(band_AU=[lo,hi],radial_pitch_m=radial,along_pitch_m=along,count=count,
                max_one_plane_per_radius_slots=cap,radial_planes=math.floor((hi-lo)*AU/radial),
                slots_per_mid_ring=math.floor(2*math.pi*mid*AU/along),
                period_days=period/DAY,volume_m3=vol,number_density_m3=density,
                unshadowed_sum_fraction=actual_tau,bare_first_capture_mixed=S*(-math.expm1(-actual_tau/S)),
                in_belt_direct_occultation=-math.expm1(-actual_tau/S),
                mean_relative_speed_assumed_m_s=v,fragment_625m2_per_day=hit,
                mixed_intact_2500m2_per_body_day=rate(2500),
                mixed_intact_70m_envelope_per_body_day=intact,
                mixed_envelope_pair_events_per_day=count*intact/2,
                mixed_1km_conjunctions_per_body_day=rate(math.pi*1000**2),
                debris=debris)


def node_ensemble(radius, pitch, along, seed, num=250000):
    """Closest approach near mutual nodes of adjacent inclined circular rings.
    Timing phase measured along the neighbor; closest signed projection = s*cos(I/2).
    Valid locally for nonparallel planes (vanishing coincident-plane probability).
    """
    rng = np.random.default_rng(seed)
    inc = np.arcsin(S*np.sqrt(1-rng.uniform(size=(2,num))**2))
    cos_i = np.cos(inc[0])*np.cos(inc[1])+np.sin(inc[0])*np.sin(inc[1])*np.cos(rng.uniform(0,2*np.pi,num))
    proj = np.sqrt((1+cos_i)/2)
    phase = rng.uniform(-.5,.5,num)*along
    dk = rng.normal(0.,math.sqrt(2)*.5,num)  # ASSUMED independent 0.5 m radial 1-sigma per vehicle
    separation = pitch+dk
    period_days = 2*math.pi*math.sqrt((radius*AU)**3/GM)/DAY
    cases = []
    for gate in (12,70,1000):
        q = np.sqrt(np.maximum(0.,gate*gate-separation**2))/proj
        encounters = np.where(np.abs(separation)<gate,np.floor((q-phase)/along)-np.ceil((-q-phase)/along)+1,0.)
        cases.append(dict(center_gate_m=gate,mean_encounters_per_node=float(np.mean(encounters)),
                          sampling_se_per_node=float(np.std(encounters)/math.sqrt(num)),
                          per_vehicle_per_day_one_neighbor_ring=2*float(encounters.mean())/period_days,
                          any_fraction=float(np.mean(encounters>0))))
    closest = np.hypot(separation,phase*proj)
    return dict(radius_AU=radius,radial_m=pitch,along_m=along,seed=seed,trials=num,
                relative_speed_m_s_mean=float((np.sqrt(2*(1-cos_i))*math.sqrt(GM/(radius*AU))).mean()),
                median_nearest_center_m=float(np.median(closest)),cases=cases,
                radial_error_exceeds_nominal_clearance_probability=norm.sf((pitch-12)/math.sqrt(2)/.5))


def fault_ensemble(seed, full_hours=72, trials=512, dt=120, controller_hours=6, recovery_days=10):
    """Linear Hill dynamics in R,T,N. Loss of power followed by local saturated feedback.
    Accelerations in a constant local frame during fault; one deterministic full radial case.
    """
    rng = np.random.default_rng(seed)
    n = math.sqrt(GM/(.64*AU)**3)
    a = srp(.64,GEN["installed_system_mass_kg"])
    authority = CTRL["propulsion_peak_delivered_N"]/CTRL["grow_mass_with_compute_kg"]
    directions = rng.normal(size=(trials,3))
    directions /= np.linalg.norm(directions,axis=1)[:,None]
    force = directions*rng.uniform(.25,1,(trials,1))*a
    force[0] = (a,0,0)
    pos = rng.normal(0,5.,(trials,3))
    vel = rng.normal(0,.0002,(trials,3))
    pos[0]=vel[0]=0
    maximum = np.abs(pos)
    dv = np.zeros(trials)
    period = controller_hours*3600
    def natural(p,v):
        return np.column_stack((3*n*n*p[:,0]+2*n*v[:,1],-2*n*v[:,0],-n*n*p[:,2]))
    for step in range(int((full_hours*3600+recovery_days*DAY)/dt)):
        t = step*dt
        if t<full_hours*3600:
            thrust = np.zeros_like(force)
            pert = force
        else:
            if t==full_hours*3600:
                dark_end = pos.copy()
            if (t-full_hours*3600)%600==0:
                # Sunlight restored. Conservative time-sharing of components of useful thrust.
                est = pos+rng.normal(0,2.,pos.shape)
                speed = vel+rng.normal(0,.0002,vel.shape)
                cmd = -est/period**2-2*speed/period-natural(est,speed)
                thrust = cmd/np.maximum(1.,np.abs(cmd).sum(axis=1,keepdims=True)/authority)
            pert = .01*force
        dv += np.abs(thrust).sum(axis=1)*dt
        acc = natural(pos,vel)+pert+thrust
        amid = natural(pos+.5*dt*vel,vel+.5*dt*acc)+pert+thrust
        pos += dt*(vel+.5*dt*acc)
        vel += dt*amid
        maximum = np.maximum(maximum,np.abs(pos))
    # Exact constant-radial-force CW solution from rest before power returns.
    t = full_hours*3600
    exact = a/n**2*np.array([1-math.cos(n*t),2*(math.sin(n*t)-n*t),0.])
    assert np.linalg.norm(exact-dark_end[0])<1
    return dict(seed=seed,trials=trials,outage_h=full_hours,dt_s=dt,recovery_days=recovery_days,controller_hours=controller_hours,
                untrimmed_accel_m_s2=a,sunlit_authority_m_s2=authority,
                analytic_radial_case_end_m=exact.tolist(),analytic_error_m=float(np.linalg.norm(exact-dark_end[0])),
                max_excursion_by_RTN_m=maximum.max(axis=0).tolist(),
                max_end_error_m=float(np.linalg.norm(pos,axis=1).max()),
                q95_recovery_dv_m_s=float(np.quantile(dv,.95)),max_recovery_dv_m_s=float(dv.max()),
                fraction_leaving_half_200km_lane=float(np.mean(np.any(maximum[:,:2]>100000,axis=1))),
                fraction_leaving_half_500km_lane=float(np.mean(np.any(maximum[:,:2]>250000,axis=1))))


def main():
    geom = math.pi*(.66**2-.64**2)*AU**2
    cases = {"counterfactual_0p65AU_5e19":shell(.64,.66,5e19,16,49.09)}
    for i,b in enumerate(OLD["bands"]):
        cases["R3_band_"+str(i+1)] = shell(*b["band_AU"],b["occupied_slots"],16,b["along_pitch_m"])
    for pitch in (2e5,5e5):
        cases["sparse_full_grid_"+str(int(pitch))] = shell(.64,.66,geom/pitch**2,pitch,pitch)
    exterior = json.loads((HERE/"out/optics.json").read_text())["cases"][3]
    cases["exterior_optical_trade"] = shell(1.08,1.32,exterior["geometry_pairs"],16,36/exterior["occupancy_scale"])
    refs = json.loads((SWARM/"architecture/out/reference_orbits.json").read_text())["trajectories"]
    dv = []
    for r in (.65,.905,1.20):
        accel = srp(r,GEN["reference_mass_kg"]+GEN["host_incremental_kg"])
        means = [np.mean(row["ideal_planet_dv_m_s_yr"]) for row in refs if abs(row["r_AU"]-r)<.001]
        dv.append(dict(r_AU=r,a_srp_m_s2=accel,seconds_to_2m_from_rest=math.sqrt(4/accel),
                       trim_1pct_m_s_yr=.01*accel*YEAR,trim_10pct_m_s_yr=.1*accel*YEAR,
                       three_year_planet_ideal_means_m_s_yr=means))
    body_mass=GEN["reference_mass_kg"]+GEN["host_incremental_kg"]
    r = .65*AU
    solar_gravity = GM/r**2
    solar_pressure = L/(4*math.pi*r**2*C)
    fault = [fault_ensemble(1127,24),fault_ensemble(1127,72),fault_ensemble(1127,168)]
    # Rare-tail figure for one radial neighbor per body, one independent sample per day.
    count=OLD["pairs"]
    rare_sigma=4/(math.sqrt(2)*norm.isf(1/(365.25*count)))
    slow = fault_ensemble(1127,72,controller_hours=18,recovery_days=14)
    result=dict(qualified_dense_pairs=0,ten_percent_deployment_admitted=False,slower_recovery_trade=slow,conditions="analyses are conditional, no admitted operational population",
                population_cases=cases,node_trials=[node_ensemble(.905,16,OLD["physical_along_track_pitch_m"],1927),
                node_ensemble(.65,5e5,5e5,1928)],faults=fault,
                equivalent_one_hour_full_shadow_impulse_m_s=3600*srp(.65,body_mass),
                target_counterfactual_min_unshadowed_pairs=.10*4*math.pi*r*r/AREA,
                target_bare_in_band_pairs=-S*math.log1p(-.10/S)*4*math.pi*r*r/AREA,
                counterfactual_max_radial_pitch_at_28m_along=geom/(5e19*28),
                rare_independent_sigma_m=rare_sigma,stationkeeping=dv,
                total_available_local_m_s=CTRL["reference_available_delivered_delta_v_m_s"],
                reserve_above_owner_plan_m_s=CTRL["reference_available_delivered_delta_v_m_s"]-CTRL["reference_impulse_reserve_case_m_s"],
                max_areal_mass_statite_kg_m2=2*solar_pressure/solar_gravity,
                local_pair_actual_kg_per_projected_m2=body_mass/AREA,
                sparse_33p4M_unshadowed_primary_fraction=33.4e6*AREA/(4*math.pi*r*r),
                full_grid_500km_min_capacity=math.floor((.66-.64)*AU/5e5)*math.floor(2*math.pi*.64*AU/5e5),
                control_limits="dark EP disabled; 10 day recovery assumes continuous clear power and hot working pods")
    assert cases["counterfactual_0p65AU_5e19"]["max_one_plane_per_radius_slots"]<5e19
    assert fault[1]["fraction_leaving_half_500km_lane"]==0 and fault[2]["fraction_leaving_half_500km_lane"]>0
    (HERE/"out/traffic.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    main()
