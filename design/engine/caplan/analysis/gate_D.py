"""Audit the published Run D artifacts. Separate model closure from flight admission."""
import json
from math import isclose,pi,sqrt
import struct
from pathlib import Path
import numpy as np
from active_control import A,AXIS,T,TIMES,LEVEL,RAMP,FINAL,UAX,NAMES,M0,NAT,l,EX,save
from active_cloud import defense


def glb(path):
    b=path.read_bytes()
    magic,version,length,n,tag=struct.unpack_from('<5I',b)
    if (magic,version,length,tag)!=(0x46546c67,2,len(b),0x4e4f534a):raise ValueError(path)
    return json.loads(b[20:20+n])


def audit():
    read=lambda name:l.read(EX/name)
    d=read('caplan_design.json')['active']
    p=read('sim_params.json')['profiles']['active']
    m=d['mission']
    e=d['escape']
    s=d['swarm']
    c=d['climate']
    h=d['thermal']
    b=d['comet_defense']
    cad=read('active_hardware.json')
    checks={}
    def check(key,ok,observed):
        checks[key]=dict(status='PASS' if ok else 'FAIL',observed=observed)
    v=x=0.
    jerk=[]
    for (t,a),(t1,a1) in zip(m['acceleration_events_SI'],m['acceleration_events_SI'][1:]):
        dt=t1-t
        x+=v*dt+(2*a+a1)*dt*dt/6
        v+=(a+a1)*dt/2
        jerk.append(abs(a1-a)/dt)
    check('rest_to_rest_trajectory',isclose(x,l.D,rel_tol=1e-12) and abs(v)<1e-8 and max(jerk)<=A/RAMP*(1+1e-10),
          dict(distance_ly=x/(l.C*l.YR),arrival_m_s=v,peak_jerk_m_s3=max(jerk)))
    check('solar_work_and_material_momentum',isclose(e['flow_kg_s']*(e['solar_binding_J_kg']+e['ionization_J_kg']+e['terminal_m_s']**2/2),e['escape_work_W']) and
          abs(e['flow_kg_s']*e['axial_m_s']/m['solar_material_peak_force_N']-1)<1e-6,
          dict(useful_W=e['escape_work_W'],mass_kg_s=e['flow_kg_s'],material_force_N=m['solar_material_peak_force_N']))
    mass_res=m['inertial_mass_kg']-m['end_system_kg']-m['natural_solar_loss_kg']-m['mission_loss_kg']
    check('all_body_mass_ledger',abs(mass_res)<1e-13*m['inertial_mass_kg'] and isclose(
        m['mission_loss_kg'],m['solar_engine_loss_kg']+sum(r['consumable_kg'] for r in d['planets'].values())),
        dict(residual_kg=mass_res,relative_to_start=mass_res/m['inertial_mass_kg'],native_rock_loss_kg=sum(d['planets'][n]['consumable_kg'] for n in NAMES[:4])))
    check('sunlight_with_one_sector_out_at_end',s['required_at_end_fraction']<s['maximum_outside_equatorial_8deg'] and isclose(
        s['total_collector_W'],s['planet_collector_W']+s['cloud_collector_W']+e['polar_collector_W']),
        dict(required_fraction=s['required_at_end_fraction'],geometrically_available_fraction=s['maximum_outside_equatorial_8deg'],capture_W=s['total_collector_W']))
    check('thermodynamic_and_exit_radiance_bounds',e['chain']['concentrated_sun_to_DC']<h['exergy_bound'] and
          h['rejected_upper_W']<h['angular_radiance_capacity_W'] and h['exit_temperature_K']<h['converter_sink_K'],
          {k:h[k] for k in ('exergy_bound','rejected_upper_W','angular_radiance_capacity_W')})
    check('plasma_pressure_and_free_free_column',e['ram_equivalent_T']<.6 and e['single_zone_free_free_W']<e['loss_allowance_W']
          and e['thomson_depth']<1 and 4.648+e['meridional_plume_half_deg']<e['cone_half_deg'],
          dict(ram_T=e['ram_equivalent_T'],free_free_W=e['single_zone_free_free_W'],loss_allowance_W=e['loss_allowance_W']))
    rows=list(d['planets'].values())
    check('planet_forces_photon_stock_and_gravity',all(isclose(r['main_force_N'],r['departure_kg']*A) and
          r['trim_optics_mass_kg']<r['installed_gravitating_stock_kg'] and r['nearest_ray_impact_parameter_R']>1 and
          r['trim_illuminated_m2']<=r['active_receiver_tiles']*r['trim_tile_aperture_m2'] for r in rows),
          dict(minimum_ray_clearance_planet_radii=min(r['nearest_ray_impact_parameter_R'] for r in rows),
          maximum_ring_stock_fraction=max(r['installed_gravitating_stock_kg']/r['departure_kg'] for r in rows)))
    moons=d['major_moons']
    check('satellite_force_allocation',len(moons)>=17 and all(r['ring_clearance_m']>0 and r['additional_received_W']>=r['mass_kg']*
          r['bounding_ring_field_m_s2']*l.C for r in moons.values()),dict(satellites=len(moons),additional_received_W=sum(r['additional_received_W'] for r in moons.values())))
    orbits={n:read('active_orbits_'+n+'.json') for n in ('departure','refinement','brake','arrival','outage')}
    for n,row in orbits.items():
        check('ten_body_'+n,row['comparison'].startswith('original-mass') and max(row['peak_delta_e'])<.007 and
              max(row['peak_plane_deg'])<.7 and max(row['trim_rating_fraction'])<1 and row['peak_fractional_a_change'][2]<.002,
              dict(years=row['duration_yr'],epoch_yr=row['epoch_yr'],Neptune_delta_e=row['peak_delta_e'][7],
                   Moon_delta_e=row['peak_delta_e'][8],max_delta_plane_deg=max(row['peak_plane_deg']),
                   Earth_delta_a_fraction=row['peak_fractional_a_change'][2],max_actuator_fraction=max(row['trim_rating_fraction'])))
    sec=read('active_secular.json')
    check('secular_error_and_unforced_envelope',all(v['fits_orbit_envelope'] for v in sec['modes'].values()) and
          all(v['bound_delta_e']<.007 and v['bound_plane_deg']<.7 for v in sec['planets'].values()),
          dict(window_Myr=sec['duration_Myr'],Neptune=sec['planets']['Neptune'],Earth=sec['planets']['EMB']))
    check('annual_broadband_irradiance',-c['limit']<c['lower_after_trim']<=c['upper_after_trim']<c['limit'] and
          c['lower_before_trim']+c['supplement_capacity']>1 and c['upper_before_trim']-c['shade_capacity']<1,
          dict(untrimmed=[c['lower_before_trim'],c['upper_before_trim']],regulated=[c['lower_after_trim'],c['upper_after_trim']],limit=c['limit']))
    co=read('active_cloud_coarse.json')
    fine=read('active_cloud_fine.json')
    verify=defense()
    check('paired_cloud_replay',co['sample_count']<fine['sample_count'] and co['step_yr']>fine['step_yr'] and
          all(fine['arms']['unprotected'][k]['raw_hits']>0 and fine['arms']['shepherded'][k]['raw_hits']==0 for k in fine['arms']['unprotected']),
          dict(samples=fine['sample_count'],step_years=fine['step_yr'],unprotected_extra_per_yr={k:v['excess_per_yr'] for k,v in verify['rate_rows'].items()}))
    check('finite_fault_comet_passage_goal',verify['conditional_proxy_pass'] and isclose(verify['all_missing_first_entries_per_year_upper'],
          b['all_missing_first_entries_per_year_upper']) and b['margin_to_5AU_after_fault_AU']>0 and b['unit_electric_W']*(1+b['recovery_extra_m_s2']/A)<b['unit_capacity_W'],
          dict(unavailable=b['unavailable_inventory_ceiling'],upper_per_year=b['all_missing_first_entries_per_year_upper'],limit=b['passage_limit_per_year']))
    check('cloud_power_and_survey_geometry',b['heat_to_reject_W']<b['qualified_radiator_capacity_W'] and
          all(r['nearest_center_bound_AU']<r['qualified_range_AU'] and r['minimum_shell_dwell_yr']*l.YR>r['cadence_s'] for r in b['optical_guard_shells']),
          dict(power_W=b['fleet_peak_electric_W'],solar_allocation_W=b['optical_power']['collector_W'],observatories=b['guard_observatories']))
    belt=read('active_cloud_belt.json')
    local=read('active_belt_nbody.json')
    check('Kuiper_and_inner_Oort_examples',all(v['min_observed_q_AU']>=v['start_q_AU']-.01 for v in belt['arms']['shepherded'].values())
          and max(local['peak_thrust_in_A'])<local['thrust_capacity_in_A'],dict(restricted_years=belt['window_Myr']*1e6,nbody_years=local['duration_yr'],
          maximum_achieved_fraction=max(local['peak_thrust_in_A'])/local['thrust_capacity_in_A']))
    for name,r in cad.items():
        graph={}
        for item in r['interfaces']:
            if item['gap_mm']<=.5:
                graph.setdefault(item['a'],set()).add(item['b'])
                graph.setdefault(item['b'],set()).add(item['a'])
        seen=set()
        todo=[next(iter(graph))]
        while todo:
            i=todo.pop()
            if i not in seen:
                seen.add(i)
                todo.extend(graph[i]-seen)
        check('reopened_STEP_'+name,len(seen)==r['occurrences'] and r['cad_dry_kg']>0 and
              len({part['material'] for part in r['parts'].values()})>=6 and r['masters']>=16 and
              len({part['faces'] for part in r['parts'].values()})>=5 and
              {'load','heat','optical seat','coolant','fastener','power'}<={pair['role'] for pair in r['interfaces']} and
              abs(r['cad_dry_kg']/r['drawing_stock_kg']-1)<.001 and l.sha(EX/r['source_step'])==r['sha256']
              and (EX/r['source_step']).stat().st_size<45000000 and max(x['gap_mm'] for x in r['interfaces'])<=.5,
              dict(parts=r['occurrences'],masters=r['masters'],mass_kg=r['cad_dry_kg'],bytes=r['bytes'],largest_gap_mm=max(x['gap_mm'] for x in r['interfaces'])))
    for key in ('active_control','caplan_modules','caplan_overall'):
        path=EX/(key+'.glb')
        result=read(key+'_validation.json')
        doc=glb(path)
        check('decoded_meshopt_'+key,path.stat().st_size<10000000 and not result['logicalAccessorIssues']['numErrors'] and
              not result['logicalAccessorIssues']['numWarnings'] and len(doc['bufferViews'])==result['decodedMeshoptViews']
              and {'planet_trim','comet_shepherd','polar_relay'}<={v['name'] for v in doc['scenes']}
              and all(n['extras']['readiness']=='FUTURE-TECH' for n in doc['nodes']),
              dict(bytes=path.stat().st_size,decoded_views=result['decodedMeshoptViews'],errors=result['logicalAccessorIssues']['numErrors']))
    check('profile_matches_physics',p['mission']==m and len(p['events'])==len(TIMES) and p['parameter_source']=='active'
          and np.allclose(p['first_leg_sun_direction'],AXIS) and p['planetary_control']['body_order']==['Sun',*NAMES],
          dict(events=len(p['events']),engine=p['engine_type'],source=p['parameter_source']))
    # A missing physical transfer function is an evidence gap, not a proof of impossibility.
    unresolved={
      'solar_plasma_and_biosphere_dose':'No spectral or particle transport from these driven columns to the terrestrial atmosphere. Line losses, transients, scatter, precipitation, magnetospheric response and biological dose have no demonstrated upper bound.',
      'planet_force_transfer':'No closed spatial replay of the illuminated rings, relay recoil/torque, moved ballast, exhaust gaps, actual moon trajectories and source mass multipoles. Point-force tracking and satellite allocations are conditional.',
      'actual_comet_risk':'The 200-body union bound and replenishment are unmeasured. A depleted natural comparison has zero sampled 1 AU arrivals. Stellar flybys, scattering, fragmentation and later returns can change the relation between passages and impacts.',
      'stellar_and_climate_response':'The equilibrium mass-luminosity and frozen-luminosity sensitivities and irradiance servo bracket specified bolometric inputs. Complete spectral, seasonal and biosphere forcing histories are unresolved.'}
    failed=[k for k,v in checks.items() if v['status']=='FAIL']
    for k,msg in unresolved.items():checks[k]=dict(status='OPEN',observed=msg)
    files=['caplan_design.json','sim_params.json','active_hardware.json']
    files+=sorted(q.name for q in EX.glob('active_*.json') if q.name!='active_hardware.json')
    files+=['active_control.glb','caplan_overall.glb','caplan_modules.glb','caplan_overall_validation.json','caplan_modules_validation.json',*[r['source_step'] for r in cad.values()]]
    return dict(run='D',passed=not (failed or unresolved),conditional_engineering_passed=not failed,
        passed_checks=sum(v['status']=='PASS' for v in checks.values()),failed_checks=failed,open_checks=list(unresolved),
        flight_admitted=False,fastest_in_dispatch_model_Myr=m['clock_Myr'] if not failed else None,
        fastest_all_hard_limits_established_Myr=None,global_binding_limit=None,
        model_binding_limit=d['trajectory_result']['binding_model_constraint'],checks=checks,
        evidence_sha256={name:l.sha(EX/name) for name in files},
        source_sha256={str(path.relative_to(l.BASE)):l.sha(path) for path in
                         [*sorted((l.BASE/'analysis').glob('active*.*')),l.BASE/'analysis/gate_D.py',*sorted((l.BASE/'cad').glob('active*.*'))] if path.is_file()})


if __name__=='__main__':
    result=audit()
    save('gate_D.json',result)
    print(result['passed_checks'],'passed;',result['failed_checks'],'failed;',len(result['open_checks']),'open')
    raise SystemExit(bool(result['failed_checks']))
