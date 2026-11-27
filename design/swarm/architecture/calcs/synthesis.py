"""Regenerate integrated ledgers using sibling calculation kernels without writing to them."""
import hashlib
import math
import numpy as np
from inputs import *
from engine import run_engine
from service import build as service_host
from power import dispatch, relayed, route_geometry, cap_count
from traffic import layout

sys.path.insert(0,str(SWARM/'collector/calcs'))
import element
sys.path.insert(0,str(SWARM/'mercury/calcs'))
import model as mercury

def thermal(belt,photo):
    lo,hi=A['coexisting_band_AU']
    deck=element.make_layout(*COL['service_bay_m'],COL['PV_width_per_bay_m'])
    ns=photo['shells']; edges=np.geomspace(lo,hi,ns+1)
    weights=np.diff(edges**2)/(hi**2-lo**2)
    output=[]
    for i,(lower,upper) in enumerate(zip(edges[:-1],edges[1:])):
        n=belt['slots_upper_approx']*weights[i]; r=math.sqrt(lower*upper)
        sun=photo['layer_optical_L'][i]*L/n
        # Other packets include diffusely reprocessed photons and missed/reflected optical light.
        # Apply that irradiance to the radiator face, fully absorbed there, with zero DC credit.
        other=photo['layer_other_L'][i]*L/n
        irradiance=sun/COL['area_m2']
        eff_alpha=element.rad['alpha']+other/sun
        x=element.operate(deck,r,solar=irradiance/element.S1*r*r,rad_alpha=eff_alpha)
        assert x['feasible'] and abs(x['energy_residual_W'])<sun*1e-6
        qualified=element.geometry_ok(deck,x)
        output.append(dict(r_AU=r,element_equivalents=n,sun_per_element_W=sun,other_radiation_W_per_m2=other/COL['area_m2'],
             front_K=x['loaded_front_K'],open_K=x['open_K'],radiator_K=x['radiator_mean_K'],thermal_pass=qualified,
             gross_DC_W=x['P_electric_W'] if qualified else 0.,tx_DC_W=x['P_tx_input_W'] if qualified else 0.,
             reflected_photospheric_W=x['reflected_W']+other*deck['ra']/COL['area_m2'],
             added_radiator_heat_W=other*deck['ra']/COL['area_m2'],total_emitted_IR_W=x['rad_IR_W']+x['blanket_IR_W']+x['trim_IR_W'],
             exhaust_W=x['exhaust_kinetic_W'],EOL_residual_W=x['energy_residual_W']))
    peak=[]
    for r in [lo,(lo+hi)/2,hi]:
        x=element.operate(deck,r,solar=1.65,sky_loss=.1)
        peak.append(dict(r_AU=r,photosphere_gain=1.65,radiating_view_loss=.10,
            acceptable=element.geometry_ok(deck,x),loaded_front_K=x['loaded_front_K'],open_K=x['open_K'],tx_DC_W=x['P_tx_input_W']))
    return dict(radial_layers=output,hot_case=peak,total_bus_W=sum(v['element_equivalents']*v['gross_DC_W'] for v in output),
         total_tx_W=sum(v['element_equivalents']*v['tx_DC_W'] for v in output))

def recost(inclined=True):
    # Re-run Mercury monthly cohort model with complete COL BOM, transfer to selected band
    # and adverse node orientation. Published site/ore, import, commissioning and retirement caps retained.
    c=mercury.collector({'collector/out/element.json':COL})
    if inclined:
        c['ring']=sum(A['coexisting_band_AU'])/2
    c['gross']=L*COL['area_m2']/(4*math.pi*(AU*c['ring'])**2)
    log=read(SWARM/'logistics/out/logistics.json')
    if inclined:
        log['mercury_to_ring']=dict(log['mercury_to_ring'],plane_change_deg=A['latitude_limit_deg']+7.005)
    t=mercury.transfer(c,{'logistics/out/logistics.json':log})
    c['transfer_time_yr']=t['transit_yr']+mercury.P['operations']['ring_checkout_yr']
    t['plane_change_deg']=log['mercury_to_ring']['plane_change_deg']
    t['status']='LOG low-thrust transfer at specified radius and plane change; tug power and transit included'
    shop,kit=mercury.recipes(c,t)
    return t,kit,{name:mercury.simulate(c,shop,kit,case) for name,case in mercury.P['cases'].items()}

def snapshot():
    paths=[SWARM/'collector/out/element.json',SWARM/'mercury/out/mercury.json',SWARM/'moon/out/moon.json',
           *(SWARM/'beaming/out').glob('*.json'),DESIGN/'sim/out/statite_cap_v3.json',DESIGN/'v3/out/lift_compare.json',
           DESIGN/'v3_STATUS.md',DESIGN/'calcs/out/02_engine.json',SWARM/'logistics/out/logistics.json',
           DESIGN/'engine/station/out/station_mass_budget.json',SWARM/'collector/params.yaml',
           SWARM/'mercury/params.yaml',SWARM/'beaming/params.yaml',SWARM/'logistics/params.yaml',
           DESIGN/'params.yaml',DESIGN/'engine/lift_em/out/engine_interface.json']
    return {str(p.relative_to(DESIGN)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.is_file()}

def main():
    photos=read(HERE/'out/photon_transport.json')
    photo=photos['reference']
    host=service_host()
    publish('service_host',host)
    s=math.sin(math.radians(A['latitude_limit_deg']))
    belt=layout([A['coexisting_band_AU']],s)
    assert abs(photo['optical_albedo']-COL['end_of_life_balance']['reflected_W']/COL['P_sun_intercepted_W'])<1e-8
    routes=route_geometry()
    h=thermal(belt,photo)
    full=dispatch(photo['all_photospheric_power_fraction']*L,belt['slots_upper_approx'],True,routes,source=(h['total_bus_W'],h['total_tx_W']))
    slots=belt['slots_upper_approx']
    # Reserve every hundredth radial lane for paired receiver hosts. The homogenized
    # photon transport rerun accounts for the substituted service-body cross section.
    service_blocks=math.floor(slots/100)
    fraction=(slots-service_blocks)/slots
    svc_photo=photos['service_slots']
    svc_belt=dict(belt,slots_upper_approx=slots-service_blocks)
    svc_heat=thermal(svc_belt,svc_photo)
    scheduled=relayed(sum(svc_photo['layer_optical_L'])*L,slots-service_blocks,True,routes,1e6,
            (svc_heat['total_bus_W'],svc_heat['total_tx_W']),service_blocks)
    scheduled['service_photometry']=svc_photo
    scheduled['thermal_layers']=svc_heat
    # The largest difference of final axial momentum between two photon endpoints is 2E/c.
    scheduled['beam_redistribution_bound_N']=2*sum(v['emitted_first_hop_W'] for v in scheduled['routes'].values())/C0
    scheduled['reserved_receiver_slots']=service_blocks
    scheduled['collector_population_approx']=slots-service_blocks
    scheduled['receiver_modules_wet_mass_excluding_users_kg']=service_blocks*scheduled['routes']['compute']['optical_receiver_mass_per_block_kg']
    scheduled['receiver_face_m2']=service_blocks*scheduled['routes']['compute']['optical_receiver_area_per_block_m2']
    scheduled['service_host_total_wet_kg']=host['wet_mass_kg']*service_blocks
    scheduled['service_slot_fraction']=1-fraction
    v_ex=element.mis['exhaust_m_s']
    max_ep=(slots-service_blocks)*2*COL['end_of_life_balance']['exhaust_kinetic_W']/v_ex
    scheduled['max_coherent_exhaust_reaction_N']=max_ep
    scheduled['max_fraction_unbalanced_exhaust_to_preserve_photon_delta_sign']=svc_photo['delta_north_N']/max_ep
    eng=run_engine(belt,photo,routes,h['total_tx_W'])
    # Quantify installed topology separately from the one-hop swiveling-export comparator.
    # A local receiver dedicated to forwarding can never exceed its own net DC rating.
    local_bus=scheduled['local_relay_DC_W']
    dc_per_tx=eng['capacity_if_dedicated']['station_DC_W']/h['total_tx_W']
    optical_per_tx=eng['capacity_if_dedicated']['direct_optical_target_W']/h['total_tx_W']
    installed=dict(optical_incident_W=local_bus*optical_per_tx,station_DC_W=local_bus*dc_per_tx,
              coronal_RF_W=local_bus*dc_per_tx*.5*.8,
              service_host_count=service_blocks,collector_count=scheduled['collector_population_approx'],
              scope='All service nodes forward their available net DC. Conditional ultimate receiver, solar paths, flux, authorization and open-column supply.')
    installed['sun_to_incident_RF']=installed['coronal_RF_W']/scheduled['intercepted_photospheric_W']
    installed['sun_to_station_bus']=installed['station_DC_W']/scheduled['intercepted_photospheric_W']
    eng['installed_relay_field_capacity']=installed
    eng['one_hop_comparator_status']='requires an independently steerable export terminal; sunward direct links are occulted by the standard COL deck'
    for row in eng['targets']:
        for name,v in row['mechanisms'].items():
            if not v['finite_solution']: continue
            port=installed['coronal_RF_W'] if name.startswith('RF') else installed['station_DC_W']
            ratio=v['required_target_W']/port+A['station_hotel_W']/installed['station_DC_W']
            v['relayed_field_collector_equivalents']=math.ceil(ratio*installed['collector_count'])
            v['relayed_field_service_node_equivalents']=math.ceil(ratio*service_blocks)
            v['relayed_required_intercept_over_L']=ratio*scheduled['intercepted_photospheric_W']/L
    eng['revision']='3 rear-field relay architecture'
    eng['direct_steerable_comparison']={k:eng[k] for k in ('capacity_if_dedicated','routes','full_belt_collected_W','engine_v0_demands','representative_collected_W_per_element')}
    eng['full_belt_collected_W']=scheduled['intercepted_photospheric_W']
    eng['representative_collected_W_per_element']=scheduled['intercepted_photospheric_W']/installed['collector_count']
    eng['routes']=dict(station_receiver_DC_per_collected_W=installed['sun_to_station_bus'],
        optical_gateway_RF_at_column_per_collected_W=installed['sun_to_incident_RF'],
        requested_optical_target_per_collected_W=installed['optical_incident_W']/eng['full_belt_collected_W'],
        dedicated_native_RF_per_collected_W=P['rf_lift']['eta_chain'],dedicated_native_RF_status='UNVERIFIED alternative payload')
    eng['capacity_if_dedicated']=dict(station_DC_W=installed['station_DC_W'],RF_W=installed['coronal_RF_W'],
        direct_optical_target_W=installed['optical_incident_W'],native_RF_sensitivity_W=eng['full_belt_collected_W']*P['rf_lift']['eta_chain'])
    eng['engine_v0_demands']=[dict(target_W=w,**{name:math.ceil(w*installed['collector_count']/installed[key])
        for name,key in [('optical_dedicated_elements','optical_incident_W'),('optical_gateway_RF_elements','coronal_RF_W'),('EM_receiver_elements','station_DC_W')]})
        for w in [1e24,1e25,4e25]]
    for row in eng['targets']:
        for name,v in row['mechanisms'].items():
            if not v['finite_solution']: continue
            keys=['equivalent_full_belt_elements','equivalent_elements_with_external_reserve','required_intercepted_W',
                  'required_intercepted_over_L','full_belt_power_ratio_required_over_available']
            v['direct_steerable_comparison']={k:v[k] for k in keys}
            v['equivalent_full_belt_elements']=v['relayed_field_collector_equivalents']
            v['required_intercepted_over_L']=v['relayed_required_intercept_over_L']
            v['required_intercepted_W']=v['required_intercepted_over_L']*L
            ratio=v['required_intercepted_W']/eng['full_belt_collected_W']
            v['full_belt_power_ratio_required_over_available']=ratio
            v['equivalent_elements_with_external_reserve']=math.ceil((ratio+v['external_reserve_DC_W']/installed['station_DC_W'])*installed['collector_count'])
    e2file=DESIGN/'engine/lift_em/out/engine_interface.json'
    if e2file.exists():
        latest=read(e2file)
        eng['later_RF_research_comparison']={k:latest[k] for k in ('status','credited_station_feed_kg_s','recommended_test_band_Hz','incident_power_for_1e10_kg_s_W')}
        eng['later_RF_research_comparison']['required_over_installed_gateway']=latest['incident_power_for_1e10_kg_s_W']/installed['coronal_RF_W']
    massfile=DESIGN/'engine/station/out/station_mass_budget.json'
    if massfile.exists():
        station=read(massfile)
        eng['station_worker_comparison']=station['ds10']
        ref=station['reference']['balanced_electric']
        eng['station_worker_comparison'].update(acceleration_north_m_s2=ref.get('acceleration_north_m_s2'),nominal_receiver_heat_W=ref.get('nominal',{}).get('receiver_heat_W'),station_sized_mass_kg=ref.get('sized_mass_kg'))
    eng['reference_v3_zero_RF_efficiency']='no finite RF input reaches a positive acceleration in the low case'
    eng['target_acceleration_basis']='Absolute magnitude, no cap thrust credit. Northbound escaping mass gives southward system acceleration.'
    eng['input_sha256']=snapshot()
    publish('engine_interface',eng)
    t,kit,revised=recost()
    base_transfer,_,native_runs=recost(False)
    # Baseline preserves the published transfer to the first ring. Higher inclination rows use the same industrial model with recosted trajectories.
    curves={}
    for name,run in {**native_runs,**{'inclined_'+k:v for k,v in revised.items()}}.items():
        rseed=sum(A['coexisting_band_AU'])/2 if name.startswith('inclined_') else COL['orbit_radius_AU']
        deck=element.make_layout(*COL['service_bay_m'],COL['PV_width_per_bay_m'])
        operating=element.operate(deck,rseed)
        annual=run['annual']; history=[]
        for i,y in enumerate(annual['years_after_seed_arrival']):
            n=annual['active_elements'][i]
            # Initial spacecraft deploy on the selected demonstration ring. Fleet sizes in this
            # trajectory are tiny; along-ring solar apertures are disjoint at every sampled epoch.
            f=n*COL['area_m2']/(4*math.pi*(rseed*AU)**2)
            loads=annual['bus_MJ_during_year'][i]*1e6/YEAR
            flow=relayed(f*L,n,False,routes,loads,(n*operating['P_electric_W'],n*operating['P_tx_input_W']),n)
            history.append(dict(year=y,active=n,capture_fraction=f,intercepted_W=f*L,
                collector_DC_W=flow['collector_bus_W'],engine_W=flow['routes']['engine']['service_DC_W'],
                Mercury_W=flow['routes']['Mercury']['service_DC_W'],Moon_W=flow['routes']['Moon']['service_DC_W'],
                compute_W=flow['routes']['compute']['service_DC_W'],Earth_W=flow['routes']['Earth']['service_DC_W'],
                factory_process_and_freight_demand_W=loads,factory_mass_kg=annual['factory_mass_kg'][i]))
        curves[name]=dict(seed_ring_AU=rseed,annual=history,peak_active=max(x['active'] for x in history),summary=run['summary'])
    stand=layout(A['standalone_expansion_bands_AU'],math.sin(math.radians(84.)))
    # Prevent inclinations grazing the 5 degree protected polar corridor; 1 degree allowance.
    targets=[]
    for f in [0.,1e-6,.01,.10,.12,.15,.25]:
        u=-math.log1p(-f/stand['sky_fraction'])*stand['sky_fraction']/stand['tau']
        n=math.ceil(u*stand['slots_upper_approx'])
        targets.append(dict(capture=f,occupancy_required=u,geometric_fit=u<=1,element_count=n if u<=1 else None,
                      wet_mass_kg=n*COL['mass_kg'] if u<=1 else None,
                      import_floor_kg=n*COL['mass_kg']*sum(kit['import_kg'].values()) if u<=1 else None))
    projected=read(DESIGN/'sim/out/traffic_lanes.json')['organised']
    # Counterfactual engine-window beam orientation bounds, including changed reinteractions.
    launched=sum(row['emitted_first_hop_W'] for row in full['routes'].values())
    global_bound=2*launched/C0
    full['compute_receiver_face_lower_bound_over_collector_area']=full['routes']['compute']['effective_receiver_face_m2']/(belt['slots_upper_approx']*COL['area_m2'])
    full['compute_terminal_mass_lower_bound_kg']=full['routes']['compute']['operating_block_equivalents']*full['routes']['compute']['optical_receiver_mass_per_block_kg']
    full['user_heat_rejection_area_m2_at_310K']=full['total_user_DC_W']/(2*.9*C.sigma_SB.to('W/m^2/K^4').m*(310**4-120**4))
    stage_ref=next((x for x in curves['central']['annual'] if x['active']>0),None)
    native=MERC['scenarios']['central']['annual']
    first_native=next((y for y,n in zip(native['years_after_seed_arrival'],native['active_elements']) if n),None)
    full['status']='All-collector hypothetical with unbounded receiver slots and independently steerable direct export. Use scheduled_service for the selected topology.'
    doc=dict(revision='3 integrated rear-field relays',input_sha256=snapshot(),element=dict((k,COL[k]) for k in
            ('aperture_m','area_m2','mass_kg','P_electric_W','P_tx_input_W','P_beamed_W','orbit_radius_AU','transmitter_count','lifetime_yr')),
            service_architecture_assumptions=dict(pitch_m=A['pitch_over_side']*COL['aperture_m'],max_inclination_deg=A['latitude_limit_deg'],
            source_to_relay_radial_m=200,source_to_relay_along_track_m=120,source_to_relay_range_m=math.hypot(200,120),
            source_to_relay_off_outward_radial_deg=math.degrees(math.atan2(120,200)),pilot_receiver_per_source=1,
            mature_service_lane_every=100,local_optical_contact='unverified near-field contact; 0.5 additional useful fraction versus BEAM nominal',
            aperture_phase_model='independent ring rotations and homogenized service-body projected area; local pair correlations unresolved',
            capture_fraction_basis='bare-Sun unique optical union; MC logs cap-reprocessed photosphere and heat separately',
            allocation_basis='Conditional mean service requiring an independently supplied receiver, freight and local customer. Qualified remote service 0 W.'),
            cap_compatible_layout=belt,standalone_expansion=stand,standalone_milestones=targets,
            two_band_current_geometry=layout(A['standalone_expansion_bands_AU'][:2],1.),
            v3_mirror_reference={k:projected[k] for k in ['rings','elements','unique_intercept_fraction']},
            thermal=h,coexistence=dict(reference=photo,
            escaping_beam_delta_N_if_all_first_hop_power_changes_direction_by_2=global_bound,
            delta_interval_including_beams_N=[photo['delta_north_N']-global_bound,photo['delta_north_N']+global_bound],
            earth_photospheric_shade_for_bare=max(0.,1-1/photo['combined_earth_direct']),
            isolated_cap_shade_for_bare=1-1/CAP['local']['earth_photospheric_irradiance_over_bare']),
            routes=routes,full_belt_conditional_power=full,scheduled_service=scheduled,conditional_annual_curves=curves,
            revised_transfer=t,baseline_transfer=base_transfer,first_active_central=stage_ref,
            mercury_published_coplanar=dict(peak_active=max(native['active_elements']),first_active_integer_year=first_native,ring_AU=MERC['collector']['ring'],
            collector_mass_used_kg=MERC['collector']['mass'],peak_fraction=max(native['captured_fraction_L_sun'])),
            external_firm_service_W={k:0 for k in routes},closure=dict(cap_structure=False,industrial_freight=False,
            RF_target_feasible=False,dense_traffic_qualified=False))
    publish('architecture',doc)
if __name__=='__main__':
    main()
