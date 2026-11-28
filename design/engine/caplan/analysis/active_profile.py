"""Publish the Run D case and playback contract without replacing other profiles."""
from math import ceil,cos,pi,radians,sqrt
import numpy as np
from active_control import (l,EX,A,AXIS,TIMES,LEVEL,T,RAMP,SUN0,MASSES,NAMES,FINAL,ORBIT,
    NAT,UAX,CHAIN,TRIM_FLUX,engineering,integrals,state,save)
from active_cloud import defense


def command_SI(t,reference,actual,reference_gravity,actual_gravity):
    """Net external commands (including common translation) in inertial axes.
    Input state array N x 6 in the translating frame, SI, Sun then eight systems.
    Optionally split Earth and Moon at 3 and 9. Gravity includes mutual/reflex and 1PN.
    """
    from active_planets import target,OMEGA
    ref=np.asarray(reference,float)
    obs=np.asarray(actual,float)
    g0=np.asarray(reference_gravity,float)
    g=np.asarray(actual_gravity,float)
    if ref.shape!=obs.shape or ref.shape not in ((9,6),(10,6)) or g.shape!=g0.shape or g.shape!=(len(ref),3):
        raise ValueError('Expected 9 or 10 SI states and matching gravity vectors')
    acc,x,k,kd,kdd=state(t)
    if len(ref)==9:
        ref=np.vstack([ref,ref[3]])
        g0=np.vstack([g0,g0[3]])
    # Native target() uses AU/yr, including time-dependent natural solar mass.
    scale=np.array([l.AU]*3+[l.AU/l.YR]*3)
    ga=l.AU/l.YR**2
    rp,vp,ap=target(ref/scale,g0/ga,k,kd*l.YR,kdd*l.YR**2,SUN0-NAT*t)
    n=len(obs)
    w=OMEGA[:n,None]/l.YR
    if n==9:
        w=w.copy()
        w[3]=2*pi/l.YR
    trim=ap[:n]*ga-g-2*w*(obs[:,3:]-vp[:n]*l.AU/l.YR)-w**2*(obs[:,:3]-rp[:n]*l.AU)
    from active_planets import CAP
    limits=CAP[:n]*ga
    mag=np.linalg.norm(trim,axis=1)
    trim*=np.minimum(1.,limits/np.maximum(mag,np.finfo(float).tiny))[:,None]
    return trim+acc*AXIS


def case_and_profile():
    d=engineering()
    cloud=defense()
    d['comet_defense']=cloud
    # Manufacturing dimensions are effective projected areas of distributed
    # equipment. Charge the finite solar disk for a representative Earth shade.
    d['climate']['shade_distance_m']=1.5e9
    d['climate']['finite_sun_shade_planform_m2']=.15*pi*(6.371e6+1.5e9*l.R/(.98*l.AU))**2
    d['technology']=l.read(l.BASE/'analysis/active_assumptions.json')
    s=d['swarm']
    cd=cloud['optical_power']['collector_W']
    # All protected-cloud power is reserved simultaneously at the worst distance.
    s['inner_customers_only_W']=s['total_collector_W']
    s['cloud_collector_W']=cd
    s['total_collector_W']+=cd
    area=4*pi*(s['collection_radius_AU']*l.AU)**2
    s['rated_W']=1.05*s['total_collector_W']
    s['required_at_end_fraction']=s['rated_W']/(l.L*FINAL**3.5)
    s['single_cover_aperture_m2']=area*s['total_collector_W']/l.L
    s['installed_aperture_m2']=area*s['required_at_end_fraction']
    s['collector_stock_kg']=.1*s['installed_aperture_m2']
    d['thermal']['rejected_upper_W']+=1.05*cd
    c=d['climate']
    # Charge the extra cloud supplier to the same near-Earth directional limit.
    c['route_min_earth_distance_AU']=.75
    local_sender=s['rated_W']*.001/l.L/.75**2
    c['upper_before_trim']=c['unrelaxed_uncompensated_flux']+c['max_isotropic_added_fraction']+local_sender+c['local_heat_and_glint_fraction']
    c['tracking_bound']=.002+(c['upper_before_trim']-1)*86400/RAMP
    c['upper_after_trim']=max(0.,c['upper_before_trim']-1-c['shade_capacity'])+c['tracking_bound']
    c['lower_after_trim']=min(0.,c['lower_before_trim']-1+c['supplement_capacity'])-c['tracking_bound']
    cad=l.read(EX/'active_hardware.json')
    relay_area=pi*(2**2-.42**2)*(29.6/30)
    relay_count=ceil(1.05*d['escape']['escape_work_W']/(.90*.97*relay_area*1e8))
    p=d['planets']
    ring_mass=sum(row['installed_gravitating_stock_kg'] for row in p.values())
    d['hardware_stock']=dict(solar_relay_clear_m2=relay_area,relay_flux_W_m2=1e8,
        installed_polar_relay_heads=2*relay_count,relay_heads_kg=2*relay_count*cad['polar_relay']['cad_dry_kg'],
        active_planet_trim_tiles=sum(row['active_receiver_tiles'] for row in p.values()),
        installed_planet_trim_tiles=sum(row['installed_receiver_tiles'] for row in p.values()),
        ring_gravitating_kg=ring_mass,planet_tile_mass_included_in_ring_stock=True,
        collector_kg=s['collector_stock_kg'],radiator_exit_stock_at_1kg_m2=d['thermal']['thermal_exit_area_m2'],
        operational_cloud_head_dry_stock_upper_kg=cloud['mass_scaled_upper_installed_heads']*cad['comet_shepherd']['cad_dry_kg'],
        cloud_energy_storage_kg=cloud['mass_scaled_upper_installed_heads']*cloud['optical_power']['storage_kg_at_1MJ_kg'],
        accounting='Ring masses include optical stock. Solar system body masses include their local gravitational ballast. Cloud consumption and hardware are a separate reservoir; their own external forces are not credited to the Sun.',
        limitation='Drawing masses cover the inspected articles. Feed networks, optical routes, complete material sourcing, maintenance and actual distributed gravity are unqualified.')
    d['hardware_stock']['dry_receiver_stock_kg']=sum(r['installed_receiver_tiles'] for r in p.values())*cad['planet_trim']['cad_dry_kg']
    d['hardware_stock']['irreversible_loss_note']='Mass sent to infinity is counted once. Keep orbiting stock in the measured system masses. Moving source metal into an inner, approximately spherical swarm preserves the leading solar monopole outside its shell; verify measured higher multipoles.'
    d['trajectory_result']=dict(fastest_tested_model_Myr=T/l.MYR,fastest_established_biosphere_safe_Myr=None,
        binding_model_constraint='The dispatch acceleration ceiling and 20 yr rise-time limit. One of 21 installed solar sectors can be out at the design rating.',
        ideal_no_ramp_same_cap_Myr=2*sqrt(l.D/A)/l.MYR,
        ideal_all_sunlight_no_losses_outflow_floor_Myr=2*sqrt(l.D/(l.L/(SUN0*sqrt(2*(l.B+d['escape']['ionization_J_kg'])))))/l.MYR,
        scope='Fastest fixed-axis rest-to-rest schedule for the stated acceleration and jerk caps; cruise speed and clock exclude construction. Exhaust, aperture and safety choices can move those caps. No universal all-engine optimum has been measured.')
    d['evidence']=dict(orbits=['active_orbits_'+n+'.json' for n in ('departure','refinement','brake','arrival','outage','passive')],
        secular='active_secular.json',cloud=['active_cloud_'+n+'.json' for n in ('fine','coarse','belt','background')],
        belt_nbody='active_belt_nbody.json',hardware='active_hardware.json',gate='gate_D.json')
    m=d['mission']
    events=[]
    for t,level,label in zip(TIMES,LEVEL,['start','departure plateau','begin handover','zero crossing','braking plateau','begin cutoff','coast']):
        acc,x,k,kd,kdd=state(t)
        sun=(SUN0-NAT*t)*x
        solar_force=(sun+sum(MASSES[:4]))*acc
        system=sun+sum(MASSES[:4])+x*sum(MASSES[4:])
        events.append(dict(t_s=t,act=label,signed_acceleration_m_s2=acc,signed_force_N=solar_force,
           solar_common_net_force_N=sun*acc,system_force_N=system*acc,primary_export_kg_s=sun*abs(acc)/UAX,
           planet_main_common_force_N={n:acc*MASSES[i]*(x if i>=4 else 1) for i,n in enumerate(NAMES)},
           primary_infinity_m_s=UAX/cos(radians(8))*(1+sum(MASSES[:4])/sun),mass_ratio=x,
           beam_power_upper_W=CHAIN['DC_to_light']*CHAIN['concentrated_sun_to_DC']*(s['planet_collector_W']+abs(level)*d['escape']['polar_collector_W'])+cloud['optical_power']['rated_emitted_W']))
    law=dict(frame='Ecliptic inertial axes, origin translated by signed mission displacement. Reference is the untouched twin at the same age.',
        body_order=['Sun',*NAMES],planet_system_GM_m3_s2=(MASSES*l.GM/l.M).tolist(),hold_rock_mass=True,
        giant_and_solar_engine_mass_factor='x=exp(-integral(abs(acceleration),dt)/projected_flow_speed)',
        projected_flow_speed_m_s=UAX,natural_solar_loss_kg_s=NAT,scale='k=x^(1/3)',
        reference_positions='Planets k*r0. Sun k*r0_s+(k-k^-2)*sum(m_rock*r0_rock)/M_s_free. With Moon resolved, preserve the unscaled Earth-Moon separation about k*r0_EMB.',
        feedback='u_i = a*axis + clip_norm(target_acc_i - actual_gravity_i - 2*w_i*(v_i-target_v_i) - w_i^2*(r_i-target_r_i), trim_rating_i). Differentiate target at the same physical time. Apply u_i to each body once.',
        trim_rating_m_s2=[.05*A]+[p[n]['photon_trim_rating_m_s2'] for n in NAMES],
        omega_rad_s_for_eight_systems=[2*pi/l.YR]+[sqrt(l.GM/r**3) for r in ORBIT],
        optional_resolved_moon=dict(index=9,GM_m3_s2=4902.800118e9,earth_and_moon_feedback_rad_s=2*pi/(27.32*l.YR/365.25)),
        reference_implementation='../analysis/active_profile.py#command_SI',coast='Translation and incremental solar lift off; continue orbital trim, Earth photometry and cloud service.')
    replay=dict(parameter_source='active',readiness='FUTURE-TECH',working_design_profile=True,
        flight_admitted=False,mission=m,actuator='solar-rooted laser-driven outflow',engine_type=d['engine_type'],
        first_leg_sun_direction=AXIS.tolist(),second_leg_sun_direction=(-AXIS).tolist(),time_unit='s',
        hardware_model='caplan_overall.glb',module_model='caplan_modules.glb',active_hardware_model='active_control.glb',
        hardware_scene='polar_relay',station_count=0,reactor_count=0,return_H_kg_s=0.,standoff_m=None,
        escaping_material_kg_s=d['escape']['flow_kg_s'],primary_infinity_m_s=d['escape']['terminal_m_s'],
        acceleration_cap_m_s2=A,events=events,planetary_control=law,
        swarm_emitted_beam_W=max(e['beam_power_upper_W'] for e in events),
        thrust_interpolation='Piecewise linear signed acceleration, piecewise quadratic integrated velocity. Scale material mass flow with instantaneous solar mass. signed_force_N is material recoil including counterimpulse of planetary photon tugs; use solar_common_net_force_N for the common acceleration of the Sun.',
        visuals=dict(local_article_scenes=['polar_relay','planet_trim','comet_shepherd'],plume_source='solar polar patch',
                     plume_direction='opposite instantaneous signed common acceleration',footprint_m2=1e16,source_half_angle_deg=4.648,
                     local_plume_half_angle_deg=3.,plume_envelope_half_angle_deg=8.,plume_terminal_m_s=d['escape']['terminal_m_s'],
                     emission_strength='abs(signed_acceleration_m_s2)/acceleration_cap_m_s2',beam_wavelength_m=1e-6,
                     collector_shell_AU=.2,occupied_equatorial_exclusion_deg=8.,ring_radii_m={n:p[n]['ring_radii_m'] for n in NAMES},
                     inner_beams=['collector to solar pole','paired relay to planet ring','giant mass-driver power'],cloud_beams='outbound power to local receiver films'),
        comet_defense={key:cloud[key] for key in ('goal','reference_inventory','additional_Kuiper_inventory','available_fleet','mass_scaled_upper_installed_heads','guard_observatories','fleet_peak_electric_W','rate_rows','conditional_proxy_pass','measured_coverage')},
        safety_evidence=d['evidence'])
    return d,replay


def publish():
    d,p=case_and_profile()
    for file,entry in [('caplan_design.json',d),('sim_params.json',p)]:
        content=l.read(EX/file)
        branch=content if file=='caplan_design.json' else content['profiles']
        branch['active']=entry
        save(file,content)


if __name__=='__main__':
    publish()
