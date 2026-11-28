"""Recalculate conditional physics, operational screens and exchange evidence for Run C."""
from collections import Counter
from math import cos, isclose, pi, radians, sqrt
import json
import subprocess
import sys
import ladder as l
from future import A, EX, ACC, design, orbital_trim, save
from outflow import regulated_outflow, replay
from gate import gltf
import schedule


def evaluate():
    package=l.read(EX/'caplan_design.json')
    d=package['future']
    f,s,m=d['fusion'],d['station'],d['mission']
    t=s['hot_loop']
    fleet=d['fleet']
    n=fleet['active_equivalent_trains']
    pred=d['feed']
    env=d['climate']
    swarm=d['swarm']
    checks={}

    def check(name,condition,**data):
        checks[name]=dict(passed=bool(condition),observed=data)

    def near(x,y):
        return isclose(x,y,rel_tol=2e-10,abs_tol=1e-7)

    loss=sum(f[k] for k in ('neutron_W','bremsstrahlung_W','net_synchrotron_W','end_loss_W'))
    charged=f['nuclear_W']-loss
    check('fusion and electrical energy',charged>0 and near(charged,f['charged_converter_input_W'])
          and near((charged*f['direct_conversion']-f['auxiliary_W'])*f['accelerator_efficiency'],f['fusion_to_jets_W'])
          and near(f['nuclear_W']+f['capture_gamma_upper_W'],f['thermal_upper_W']+f['fusion_to_jets_W']),
          gross_W=f['nuclear_W'],charged_input_W=charged,net_nuclear_jet_fraction=f['net_jet_fraction'],
          prompt_neutron_W=f['neutron_W'])
    gross=s['gross_solar_kg_s']
    check('fuel, loaded plasma and process inventory',near(gross+f['D_kg_s'],s['return_H_kg_s']+s['primary_kg_s']+s['mass_defect_kg_s'])
          and near(sum(s['mass'].values()),s['loaded_kg']) and s['loaded_kg']<s['max_loaded_for_escape_kg']
          and d['fuel_supply']['He3_deliverable_kg_s_per_train']>f['He3_kg_s']
          and d['fuel_supply']['modeled_Jovian_D_inventory_kg']>d['fuel_supply']['Jovian_D_mission_kg'],
          mass_kg=s['loaded_kg'],escape_limit_kg=s['max_loaded_for_escape_kg'],hot_plasma_kg=s['mass']['hot_plasma_kg'],
          required_D_kg=d['fuel_supply']['Jovian_D_mission_kg'])
    jets=.5*(s['primary_kg_s']*s['primary_local_m_s']**2+s['return_H_kg_s']*s['return_local_m_s']**2)
    check('two jet energies and escape',near(jets,s['available_jet_W']) and
          near(s['primary_local_m_s']**2-s['primary_infinity_m_s']**2,2*l.GM/s['standoff_m']),
          jets_W=jets,inlet_recovery_W=s['intake_recovered_dc_W'])
    signed=sum(s[k] for k in ('inlet_N','incident_light_N','return_recoil_N','primary_recoil_N'))-s['weight_N']
    residual=signed-s['loaded_kg']*s['common_acceleration_m_s2']
    sb=s['standby']
    q=sb['captured_kg_s']
    standby_res=q*(s['captured_inlet_m_s']+sb['return_m_s']*s['return_cosine'])+s['incident_light_N']-s['weight_N']
    check('local support and external thrust',abs(residual)<1e-5 and abs(standby_res)<1e-5 and
          near(fleet['cap_mean_axial_cosine']*n*s['primary_kg_s']*s['primary_infinity_m_s']*s['primary_cosine'],m['thrust_N']),
          active_force_residual_N=residual,standby_hover_residual_N=standby_res,whole_system_N=m['thrust_N'])
    heat=t['hot_load_W']
    power=t['emitting_surface_m2']*(t['emissivity']*t['sky_factor']*l.SIG*t['min_emitting_wall_K']**4
                                  -.30*l.L/(4*pi*l.STAND**2)/pi)
    check('Stefan–Boltzmann and directly wetted surface',power>=heat and near(power,t['rated_heat_capacity_W'])
          and near(t['bank_surface_m2'],12*t['emitting_surface_m2'])
          and heat<=t['circulation_kg_s']*t['coolant_cp_J_kg_K']*(t['hot_inlet_K']-t['cold_outlet_K'])*(1+1e-12)
          and t['tube_wall_drop_K']+t['liquid_film_drop_K']<=t['cold_outlet_K']-t['min_emitting_wall_K'],
          required_W=heat,available_W=power,bank_area_m2=t['bank_surface_m2'],pump_W=t['pump_electric_W'])
    end=s['end_of_braking_balance']
    end_force=(s['return_H_kg_s']*end['active_H_local_m_s']*s['return_cosine']+s['inlet_N']
              +s['incident_light_N']-s['primary_kg_s']*end['primary_local_m_s']*s['primary_cosine']
              -s['loaded_kg']*end['gravity_m_s2'])
    check('end-of-braking balance in the shallower solar potential',abs(end_force+s['loaded_kg']*ACC)<1e-5
          and 0<end['jet_power_surplus_to_hot_W']<power-heat and end['standby_captured_upper_kg_s']>0,
          residual_N=end_force+s['loaded_kg']*ACC,additional_heat_W=end['jet_power_surplus_to_hot_W'])
    check('temperature staging and auxiliaries',t['cold_total_conservative_W']<t['cold_capacity_W']
          and t['magnet_pump_work_W']<=t['magnet_refrigeration_electric_budget_W'] and
          t['pump_electric_W']<f['auxiliary_W'] and
          t['cold_end_pressure_Pa']>t['hot_lithium_vapor_pressure_bound_Pa'],
          cold_W=t['cold_total_conservative_W'],capacity_W=t['cold_capacity_W'],
          heat_pump_work_W=t['magnet_pump_work_W'],cold_parasitic_W=t['cold_parasitic_W'])
    check('material and load screens',t['hot_inlet_K']<t['Mo_melting_K']
          and t['absorber_face_upper_K']<t['tungsten_melt_K'] and
          max(t['tube_hoop_stress_Pa'],t['header_hoop_stress_Pa'],t['core_barrel_hoop_Pa'])<t['assumed_Mo_membrane_allowable_Pa']
          and f['magnet_hoop_stress_Pa']<1.5e9 and s['chord_stress_Pa']<min(s['local_truss_limit_Pa'],s['chord_pinned_buckle_Pa'])
          and s['outer_guide_spar_euler_N']>s['outer_guide_spar_load_N'],
          W_face_K=t['absorber_face_upper_K'],Mo_hoop_Pa=t['tube_hoop_stress_Pa'],
          magnet_hoop_Pa=f['magnet_hoop_stress_Pa'],chord_stress_Pa=s['chord_stress_Pa'],
          guide_Euler_N=s['outer_guide_spar_euler_N'],guide_load_N=s['outer_guide_spar_load_N'])
    check('plasma pressure and charged particle access',f['confining_field_T']**2/(2*l.MU)>f['pressure_Pa']
          and f['ash_proton_gyroradius_m']<3.75 and pred['assumed_pitch_half_deg']<pred['guiding_loss_cone_half_deg']
          and all(all(b>=a*(1-1e-10) for b,a in zip(row['vacuum_axis_field_T'],row['required_pressure_field_T']))
                  for row in s['field_arrays'].values()),vacuum_B_T=f['confining_field_T'],guide_B_T=pred['guide_mouth_B_T'],
          acceptance_deg=pred['guiding_loss_cone_half_deg'])
    check('captured feed and fallback',0<pred['capture_fraction']<=1 and
          near(pred['uniform_geometric_fill']*pred['necessary_aperture_flux_enrichment']*pred['transmission'],pred['capture_fraction'])
          and near(pred['gross_launch_kg_s']*pred['capture_fraction'],pred['captured_both_poles_kg_s'])
          and pred['fallback_aphelion_AU']>.4 and s['captured_inlet_m_s']<sqrt(2*l.GM/l.STAND)
          and min(pred['H_core_clearance_at_forecoil_m'],pred['H_solar_disk_margin_deg'])>0,
          capture_fraction=pred['capture_fraction'],isotropic_wind_multiple=pred['local_wind_flux_multiple'],
          required_enrichment=pred['necessary_aperture_flux_enrichment'],bound_turnaround_AU=pred['fallback_aphelion_AU'])
    links=swarm['customers']
    check('distinct swarm customers and photon trim',all(near(sum(row[k] for k in
          ('sender_heat_or_reflection_W','spill_W','receiver_loss_W','useful_W')),row['captured_W'])
          for row in links.values()) and near(links['lift']['useful_W'],pred['gross_launch_kg_s']*s['surface_to_mouth_J_kg'])
          and swarm['intercepted_W']<.10*l.L and swarm['dipole_error_budget_N']<swarm['reserve_positive_force_N']
          and swarm['service_90pct_pointing_budget_rad']>0,
          sunlight_fraction=swarm['intercepted_W']/l.L,beam_W=swarm['beam_emitted_W'],
          customers=list(links),dipole_allowance_N=swarm['dipole_error_budget_N'])
    events=m['acceleration_events_SI']
    x=v=0.
    for (start,acc),(stop,_) in zip(events,events[1:]):
        dt=stop-start
        x+=v*dt+acc*dt*dt/2
        v+=acc*dt
    check('4.37 ly rest-to-rest and acceleration ceilings',near(x,m['distance_m']) and abs(v)<1e-10
          and all(abs(acc)<=ACC for _,acc in events) and events[0][1]==schedule.START
          and events[1][0]==5*l.MYR and 0<m['initial_throttle_fraction']<m['terminal_throttle_fraction']<=1,
          clock_Myr=m['clock_Myr'],speed_at_swap_m_s=m['peak_m_s'],acceleration_events=events)
    planet_screens=l.read(EX/'planetary_screen.json')
    planet=planet_screens['future']
    rows=[v['with_orbital_trim'] for v in planet['models'].values()]
    check('planet vectors and trim authority over both legs and coast',all(max(r['peak_delta_e'])<=.007
          and max(r['peak_plane_change_deg'])<=.7 for r in rows)
          and all(max(v['trim_capacity_fraction'])<=1 for v in planet['models'].values()),
          Neptune_delta_e=[r['peak_delta_e'][-1] for r in rows],all_planets_peak_e=max(max(r['peak_delta_e']) for r in rows),
          all_planets_peak_plane_deg=max(max(r['peak_plane_change_deg']) for r in rows))
    cloud_files=['working_cloud_flux_2e-14_12_4000.json','working_cloud_flux_2e-14_14_2000.json']
    trials=[l.read(EX/name) for name in cloud_files]
    check('Oort first-passage restricted-model exposure',all(near(c['trip_Myr'],m['clock_Myr'])
          and c['acceleration_events_SI']==events and c['acceleration_m_s2']==ACC and c['coast_Myr']>=1.99999 and
          all(row['upper95_excess_over_twice_control_per_million']<0 for row in c['results'].values())
          and all(v['events']>100 and v['max_fraction_of_sampled_energy']<.5 for v in c['coverage'].values())
          for c in trials),finest_ratios=[v['ratio'] for v in trials[-1]['results'].values()],
          evidence=cloud_files,limit='Twice the integrated direct incidence of the tide-only twin, at 1 and 5 AU, two initial perihelion cuts.')
    commissioning=['startup_cloud_flux_1.8e-14_14_2000.json','startup_cloud_flux_1.8e-14_15_1000.json']
    start_trials=[l.read(EX/name) for name in commissioning]
    check('first five Myr cloud exposure',all(c['acceleration_m_s2']==schedule.START
          and c['observation_Myr']==5 and c['passed'] for c in start_trials),
          commissioning_acceleration=schedule.START,finest_ratios=[v['ratio'] for v in start_trials[-1]['results'].values()])
    forward=l.read(EX/'working_cloud_forward.json')
    check('sampled Oort stripping',forward['sample_count']>=2**17 and forward['acceleration_events_SI']==events and
          all(r['stripped']['drive_fraction']==r['stripped']['tide_fraction']==0 for r in forward['results'].values()),
          sampled_states=forward['sample_count'],retention='No additional sampled positive-energy outgoing escape beyond 200,000 AU; unobserved rare losses remain possible.')
    check('Earth broadband and solar mass budgets',env['upper_increment_fraction']<=env['assumed_broadband_envelope_fraction']
          and env['lower_increment_fraction']>=-env['assumed_broadband_envelope_fraction']
          and near(env['relaxed_earth_flux_ratio'],env['relaxed_solar_luminosity_ratio']/env['trimmed_orbit_ratio']**2),
          extrema_fraction=[env['lower_increment_fraction'],env['upper_increment_fraction']],
          assumed_limit=env['assumed_broadband_envelope_fraction'],solar_loss_fraction=m['solar_loss_fraction'])
    check('inventory at Mercury manufacturing scale',d['manufacturing']['net_stock_including_replacement_kg']<swarm['Mercury_mass_kg'],
          stock_sensitivity_kg=d['manufacturing']['net_stock_including_replacement_kg'],
          mercury_kg=swarm['Mercury_mass_kg'])
    out=package['outflow_working']
    om=out['mission']
    oe=out['escape']
    os=out['swarm']
    q=oe['gross_escaping_kg_s']
    u=oe['terminal_m_s']
    lift=os['customers']['polar_outflow']
    out_env=out['climate']
    check('rooted outflow escape energy and axial momentum',
          near(u*u/2,l.B+oe['ionization_J_kg']) and near(lift['useful_W'],q*(l.B+oe['ionization_J_kg']+u*u/2))
          and near(om['thrust_N'],q*u*cos(radians(oe['maximum_axial_angle_deg'])))
          and oe['footprint_half_deg']+oe['assumed_local_divergence_half_deg']<=oe['maximum_axial_angle_deg']
          and near(oe['launch_ram_field_T']**2/(2*l.MU)*oe['footprint_m2'],
                   q*oe['ballistic_surface_equivalent_m_s']*os['installed_lift']['captured_W']/lift['captured_W'])
          and out['station_count']==out['reactor_count']==out['fuel_supply']['Jovian_D_mission_kg']==0,
          escaping_kg_s=q,terminal_m_s=u,thrust_N=om['thrust_N'],useful_W=lift['useful_W'])
    check('rooted outflow light, climate and mass',
          all(near(r['captured_W'],sum(r[k] for k in ('useful_W','spill_W','sender_heat_or_reflection_W','receiver_loss_W')))
              for r in os['customers'].values())
          and near(os['intercepted_W'],sum(r['captured_W'] for r in os['customers'].values()))
          and near(os['installed_total_sunlight_W'],os['installed_lift']['captured_W']+os['customers']['planetary_trim']['captured_W'])
          and os['reserved_axial_force_N']>os['radiation_dipole_allowance_N']
          and near(q*om['effective_full_rate_seconds'],out_env['engine_solar_mass_loss_kg'])
          and -out_env['assumed_broadband_envelope_fraction']<=out_env['lower_increment_fraction']<0
          and 0<out_env['upper_increment_fraction']<=out_env['assumed_broadband_envelope_fraction'],
          sunlight_W=os['intercepted_W'],solar_loss_fraction=om['solar_loss_fraction'],
          climate_fraction=[out_env['lower_increment_fraction'],out_env['upper_increment_fraction']])
    for key in ('future','outflow_working'):
        trim=package[key]['planetary_trim']
        opts=trim['optics']
        coefficient=opts['rated_normal_momentum_per_P_over_c']
        normal=(1+opts['specular_reflectivity'])*cos(radians(opts['incidence_deg']))
        rooms=[max(v['trim_capacity_fraction']) for v in planet_screens[key]['models'].values()]
        inputs=planet_screens[key]['inputs']
        config=package[key]
        check(key+' paired trim beams and actuator reserve',0<coefficient<normal and all(
            near(v['delivered_optical_W']*coefficient,v['planet_force_N']*l.C)
            and normal*v['minimum_axial_projection']>coefficient
            and v['ray_bundle_inner_edge_planet_radii']>1 and 0<v['finite_disk_gravity_factor']<=1
            and opts['assumed_reflector_areal_kg_m2']<v['available_mass_per_surface_kg_m2']
            for v in trim['planets'].values()) and max(rooms)<=1/1.5
            and inputs['trim_ratings_m_s2']==[trim['planets'][k]['rated_acceleration_m_s2'] for k in planet_screens[key]['planets']]
            and inputs['acceleration_events_SI']==config['mission']['acceleration_events_SI']
            and inputs['engine_solar_loss_fraction']==config['climate']['engine_solar_mass_loss_fraction']
            and inputs['mass_decay_k_s']==config['mission']['mass_decay_k_s']
            and inputs['Jovian_D_mission_kg']==config['fuel_supply']['Jovian_D_mission_kg']
            and opts['equilibrium_temperature_upper_K']<opts['silica_strain_point_K'],
            rated_received_W=trim['sum_optical_rating_W'],available_force_per_P_over_c=normal,
            maximum_fraction_of_rated_acceleration=max(rooms),rear_emitter_temperature_K=opts['equilibrium_temperature_upper_K'])
    v2=l.read(l.ROOT/'design/swarm/satellite/v2/out/budget.json')
    wet=v2['mass']['wet_kg']
    equipment=v2['mass']['by_subsystem']['Compute and heat rejection']['wet_kg']
    area=v2['nominal']['PV_projected_m2']
    check('collector stock comparison uses installed projected area',all(
          near(s['collector_comparison']['v2_projected_area_equivalents'],installed/area)
          and near(s['collector_comparison']['retained_v2_stock_before_replacement_optics_kg'],installed/area*(wet-equipment))
          for s,installed in ((swarm,swarm['unique_area_m2']),(os,os['installed_unique_area_m2']))),
          wet_kg=wet,compute_and_cooling_kg=equipment,projected_m2=area)
    out_rows=[v['with_orbital_trim'] for v in planet_screens['outflow_working']['models'].values()]
    check('rooted outflow planetary response and common cloud history',
          om['acceleration_events_SI']==events and near(m['clock_Myr'],om['clock_Myr'])
          and all(max(r['peak_delta_e'])<=.007 and max(r['peak_plane_change_deg'])<=.7 for r in out_rows)
          and all(c['acceleration_events_SI']==events for c in trials+[forward]),
          max_Neptune_delta_e=max(r['peak_delta_e'][-1] for r in out_rows),
          clock_Myr=om['clock_Myr'],cloud_basis='Identical forcing of the fixed-GM restricted cloud model.')
    exchange(check,d)
    sim=l.read(EX/'sim_params.json')
    p=sim['profiles']['future']
    expected_profiles=set(l.read(A/'sim_params.json')['profiles'])|{'future','outflow_working'}
    if 'active' in package:
        expected_profiles.add('active')
    check('exports replay with independent Run A baseline',design()==d and l.read(EX/'swarm_requirements.json')['future']==swarm
          and p['station']==s and p['mission']==m and p['planetary_trim']==d['planetary_trim'] and
          l.sha(EX/'gate_A.json')==l.sha(A/'gate_A.json') and not sim['active_flight_admitted']
          and out==regulated_outflow(orbital_trim('outflow_working'))
          and sim['profiles']['outflow_working']==replay(out,package['control']['outward_axis_ecliptic'])
          and l.read(EX/'swarm_requirements.json')['outflow_working']==os
          and set(sim['profiles'])==expected_profiles,
          profiles=list(sim['profiles']))
    failed=[k for k,v in checks.items() if not v['passed']]
    evidence=['caplan_design.json','mass_budget.json','sim_params.json','swarm_requirements.json','planetary_screen.json',
              'working_cloud_forward.json',*commissioning,*cloud_files,'assembly.json','contacts.json','bore_clearance.json',
              'caplan_station.step','module_exchange.json','caplan_overall.glb','caplan_modules.glb','gate_A.json']
    return dict(run='C',passed=not failed,passed_checks=len(checks)-len(failed),failed_checks=failed,
        gate_scope='Conditional on specified technology, controller performance, comet model and adopted broadband envelope. Physics sizing and exchange gate.',
        flight_qualified=False,biosphere_safety_established=False,fastest_under_chosen_cap_Myr=m['clock_Myr'],unconditional_fastest_safe_Myr=None,
        checks=checks,evidence_sha256={k:l.sha(EX/k) for k in evidence},
        source_sha256={str(k.relative_to(l.BASE)):l.sha(k) for k in
                       [*sorted((l.BASE/'analysis').glob('*.py')),*sorted((l.BASE/'cad').glob('*.py')),l.BASE/'analysis/future_assumptions.json']},
        unresolved=['Steady D–He3 net plant gain, neutron/magnet lifetime, stressed hot-loop creep, isolation and repair.',
                    'Guided charge-neutral delivery and safe off-axis tails, long-term deep Jovian isotope recovery.',
                    'Rooted polar escape efficiency, plume divergence, tug relay recoil and angular momentum, low-loss high-flux films and off-axis beam tails.',
                    'Orbital control fidelity, climatic spectra and particle dose, actual Oort population, Galactic encounters and real-time swarm illumination.'])


def exchange(check, d):
    load=lambda k:l.read(EX/k)
    assembly=load('assembly.json')
    parts=assembly['parts']
    digest=l.sha(EX/'caplan_station.step')
    contact=load('contacts.json')
    bore=load('bore_clearance.json')
    budget=load('mass_budget.json')
    modules=load('module_exchange.json')
    isolated=[]
    for group,items in assembly['assemblies'].items():
        ids={i['id'] for i in items}
        edges={i:set() for i in ids}
        for g,a,b,role,gap,count in contact['pairs']:
            if group==g and gap<=.5:
                i,j=a.split('/')[0],b.split('/')[0]
                edges[i].add(j)
                edges[j].add(i)
        step=[next(iter(ids))]
        seen=set()
        while step:
            k=step.pop()
            if k not in seen:
                seen.add(k)
                step.extend(edges[k]-seen)
        if seen!=ids:
            isolated.append(group)
    roles=Counter(x[3] for x in contact['pairs'])
    shapes={(p['faces'],round(p['volume_mm3'],3)) for p in parts.values()}
    check('reopened STEP connectivity and stock diversity',not isolated and not contact['failed_pairs'] and
          not contact['disconnected_components'] and len(shapes)>=181 and len({p['material'] for p in parts.values()})>=10
          and sum(p['nonbox'] for p in parts.values())/len(parts)>=.65
          and all(k in roles for k in ('liquid return','thermal saddle','charge collection','field frame','gas path','vacuum seal','power')),
          masters=len(parts),occurrences=sum(p['count'] for p in parts.values()),installed_mates=contact['installed_mates'],
          largest_gap_mm=max(x[4] for x in contact['pairs']),disconnected=isolated)
    check('native mass, six bores and provenance',all(v==digest for v in (assembly['step_sha256'],contact['step_sha256'],
          bore['source_step_sha256'],budget['source_step_sha256'],modules['source_step_sha256'],d['source_step_sha256']))
          and len(bore['bores'])==6 and all(r['candidate_solid_checks']>0 and not r['obstructions'] for r in bore['bores'])
          and all(abs(r['cad_kg']/r['stock_kg']-1)<.03 for r in budget['by_subsystem'].values()),
          bank_dry_kg=budget['cad_kg'],minimum_clearance_mm=min(r['minimum_tested_gap_mm'] for r in bore['bores']))
    check('standalone STEP exchange',len(modules['modules'])==7 and (EX/'caplan_station.step').stat().st_size<45000000 and
          all(l.sha(EX/k)==r['sha256'] and (EX/k).stat().st_size==r['bytes']<45000000 for k,r in modules['modules'].items()),
          station_bytes=(EX/'caplan_station.step').stat().st_size,modules=modules['modules'])
    for name,limit in [('caplan_overall',10000000),('caplan_modules',15000000)]:
        path=EX/(name+'.glb')
        g=gltf(path)
        audit=load(name+'_validation.json')
        issues=audit['logicalAccessorIssues']
        check('compressed glTF '+name,path.stat().st_size<limit and not issues['numErrors'] and not issues['numWarnings']
              and all(n['extras']['readiness']=='FUTURE-TECH' and all(k in n['extras'] for k in
                     ('function','subsystem','material','mass_kg','id')) for n in g['nodes'])
              and g['asset']['extras']['step_sha256']==digest
              and all('EXT_meshopt_compression' in v.get('extensions',{}) for v in g['bufferViews'])
              and len(g['bufferViews'])==audit['decodedMeshoptViews']
              and 'KHR_mesh_quantization' in g['extensionsRequired'],
              bytes=path.stat().st_size,decoded_views=audit['decodedMeshoptViews'],errors=issues['numErrors'])
    gpu=json.loads(subprocess.check_output(['node',str(l.BASE/'analysis/instances.cjs')]))
    check('GPU counts, orientation, dimensions and field weight',gpu['counts']=={k:p['count'] for k,p in parts.items()}
          and abs(gpu['span_m']-6000)<.001 and gpu['normError']<1e-5 and
          abs(gpu['fieldBanks']-d['fleet']['active_bank_capacity'])<1,
          span_m=gpu['span_m'],represented_banks=gpu['fieldBanks'])
    ids={n['extras']['id'] for n in gltf(EX/'caplan_modules.glb')['nodes']}
    pose_coverage={}
    for key in ('reactor','primary','return'):
        exploded=load('exploded_'+key+'.json')
        subset={i for i in ids if i.startswith(key+'/')}
        moved=[i['id'] for i in exploded['parts']]
        pose_coverage[key]=(set(moved)==subset and len(moved)==len(subset) and exploded['source_step_sha256']==digest)
    check('inspection poses cover each published subtree',all(pose_coverage.values()),by_scene=pose_coverage)


if __name__=='__main__':
    report=evaluate()
    save('gate_C.json',report)
    print(report['passed_checks'],'passed;',report['failed_checks'])
    sys.exit(not report['passed'])
