"""Integrate signed receiver, freight, owner-meter and thermomechanical ledgers."""
import hashlib
import json
import math
import numpy as np
from pathlib import Path
from interface import HERE,C,Q_,load_params
from physics import AU, SIGMA, trade
from contacts_r2 import pass_screen,geo_site
from footprints_r2 import regional,optical_trade,thermal_tiles,ranked_optical,plane,distant_joint,regional_area_trade,fixed_geometry_challenge
from hardware_r2 import hardware
from rank_r2 import rankings
from detail_r2 import structure,small_services

ROOT=HERE.parent

# Hash data that enter this calculation. Several owners incorporate BEAM's output
# digest in their own provenance; hashing whole files creates an endless feedback loop.
CONSUMED={
 'col':('revision','mass_kg','wet_mass_kg','P_electric_W','P_wired_bus_W','P_named_load_W','transmitter_count','orbit_radius_AU','specific_power_W_kg','first_fill_precision_import_kg','parts','baseline_PV'),
 'colhost':('revision','qualified_W'), 'arch':('revision','candidate_rankings','selected_host','selected_direct_route'),
 'host':('revision','mass_kg','import_kg','load_design_W','parts','converter_eta','network_aux_W','root_voltage_V','root_resistance_ohm'),
 'engine':('revision','topology_id','ports','legacy_relay','redesigned_hardware','requested_band_Hz','S','latest_atmosphere_research'),
 'local':('revision','cases'),'archpass':('revision','sites'),'moonbalance':('revision','nominal'),
 'moon':('revision','operating_demand_W','installed_local_generation_W','external_service','service_rankings'),
 'mer':('revision','surface_demand_trade','orbital_freight_and_energy','physical_inputs','conditional_dated_growth','site'),
 'log':('revision','near_Earth','near_Earth_100m','firm_receipts_kg','management_metrics')}

def digest_inputs(key,data):
    data={k:data[k] for k in CONSUMED[key] if k in data}
    if key=='mer':
        data['physical_inputs']=data['physical_inputs']['collector']
        data['conditional_dated_growth']={k:data['conditional_dated_growth'].get(k) for k in ('first_seed_commission','first_granddaughter_acceptance','net_factory_growth_pct_yr_to_granddaughter')}
        data['site']=data['site']['normal']['productive_hours_by_cycle_day']
        data['orbital_freight_and_energy']=data['orbital_freight_and_energy']['comparison']
    if key=='moonbalance':data['nominal']=data['nominal']['months']
    if key=='log':
        for k in ('near_Earth','near_Earth_100m'):
            if k in data:data[k]=data[k]['records']
    payload=json.dumps(data,sort_keys=True,separators=(',',':')).encode()
    return hashlib.sha256(payload).hexdigest()

def snapshot():
    keys={'col':'collector/out/element.json','arch':'architecture/out/architecture.json',
          'colhost':'collector/out/hosts.json','host':'architecture/out/service_host.json','engine':'architecture/out/engine_interface.json',
          'local':'architecture/out/local_orbits.json','archpass':'architecture/out/surface_contacts.json',
          'moon':'moon/out/moon.json','moonbalance':'moon/out/balances.json','mer':'mercury/out/mercury.json','log':'logistics/out/logistics.json'}
    vals={}; meta={}
    for key,path in keys.items():
        raw=(ROOT/path).read_bytes()
        vals[key]=json.loads(raw)
        assert vals[key].get('revision')=='r2',path
        meta[path]=dict(consumed_fields_sha256=digest_inputs(key,vals[key]),peer_key=key,revision='r2')
    return vals,meta

def feeder_limits(spec,feeder,col):
    rows=[]
    for w in [100000,col['P_wired_bus_W'],322000,350000]:
        f=feeder(w)
        # Open-space cylinders, shielded from direct Sun; external absorption explicit.
        exposed=2*math.pi*.017*100
        f['jacket_case_K']=(120**4+(f['conductor_heat_W']/exposed+45)/(.8*SIGMA))**.25
        f['endpoint_panel_count_4m2']=math.ceil(f['converter_heat_W']/(4*.75*SIGMA*(320**4-120**4)))
        f['additional_endpoint_cooling_kg']=f['endpoint_panel_count_4m2']*12
        f['jacket_limit_assumed_K']=400
        f['max_heat_residual_W']=f['source_W']-f['conditioned_user_W']-sum(f[k] for k in ('conductor_heat_W','joint_heat_W','converter_heat_W'))
        rows.append(f)
    return rows

def heritage(v,old):
    engine=v['engine']; a=.94
    c=math.hypot(200,120)
    near=[]
    # Incident-energy upper for a broad circular Gaussian, integrating a finite oblique 5 m square IF fitted.
    for width in (1,2,3):
        mu=120/c
        angle=math.atan2(120,200)
        Lray=math.pi*width**2/1.064e-6
        spot=width*math.sqrt(1+(c/Lray)**2)
        captured=math.erf(math.sqrt(2)*2.5*mu/spot)*math.erf(math.sqrt(2)*2.5/spot)
        near.append(dict(incident_width_m=width,receiver_trial_side_m=5,capture=captured,per_incident_W_peak_on_oblique_face_W_m2=2*mu/(math.pi*spot**2),
                         aperture_clipping_at_2p5_m=math.exp(-2*2.5**2/width**2)))
    rr={x['destination']:x for x in old['links']}
    grid=[]
    launch={'R1_compute_per_head':(rr['compute']['source_launched_W']/rr['compute']['simultaneous_independent_optical_links'],5,1.064e-6,.0001*AU),
            'R1_station_RF':(rr['station_demo']['gateway']['launched_rf_W'],8,299792458/2.45e9,1000),
            'R1_1kW_optical':(old['local_compute_block']['launched_W'],5,1.064e-6,.0001*AU)}
    for name,(w,d,lam,L) in launch.items():
        _,k=plane(d,lam,L,1,1,0,1.30,.95)
        peak=w*k
        # Unknown halo/damaged wavefront limited only by ideal filled-aperture upper (scalar, specified L).
        bound=w*math.pi*d*d/(4*(lam*L)**2)
        grid.append(dict(name=name,launch_W=w,nominal_peak_W_m2=peak,scalar_single_ceiling_W_m2=bound,
                         two_incoherent_same_tile_W_m2=2*bound,two_coherent_same_tile_W_m2=4*bound,
                         stalled_fixed_footprint_peak_W_m2=peak,open_circuit_absorbed_upper_W_m2=bound,
                         nominal_tile_cap_W_m2=300,guaranteed_within_cap=bound<=300,qualified_W=0))
    cold=[]
    for name in ['earth','moon']:
        x=rr[name]; r=x['optical_receiver']; area=r['face_area_m2'];gross=r['housekeeping_W']+r['required_output_W']
        for f in [1,.99,0]:
            cold.append(dict(name=name,gross_fraction=f,signed_export_W=f*gross-r['housekeeping_W'],
                 break_even_relative_derating=r['required_output_W']/gross,original_T_K=r['equilibrium_mean_skin_K'],
                 additional_hold300_W=max(0,.112*SIGMA*(300**4-120**4)*area-r['environment_heat_W']-r['conversion_heat_including_housekeeping_W']),
                 qualified_W=0))
    return dict(R1_standard=dict(collector_radius_AU=.94,earth_visible_fraction=math.acos(a)/math.pi,
                earth_max_admitted_chord_AU=math.sqrt(1-a*a),mercury_or_axial_station_visible_fraction=0,
                version='R1 outward deck dot(ray,radial)>0; receiving face dot(incoming,normal)>0 required independently'),
                R1_relay=dict(offset_m=[200,120],distance_m=c,source_angle_off_radial_deg=math.degrees(angle),
                receive_cosine=mu,fresnel_number=2.5**2/(1.064e-6*c),gaussian_sensitivity=near,
                installed_first_hop_rating_W=0,downstream_ceiling=engine['legacy_relay'],
                missing='measured complex pupil and obscurations, individual head/receiver locations, alignment and joint thermal map; forwarding face must see its user'),
                R1_independent=engine['redesigned_hardware'],R2_ports=engine['ports'],
                engine_requested_band_Hz=engine['requested_band_Hz'],historical_200MHz=old['rf_driver'],
                new_RF_firm_W=0,irradiance_faults=grid,cold_gateways=cold)

def build(spec,feeder):
    v,meta=snapshot()
    h=hardware();reg=regional();opt=optical_trade();thermal=thermal_tiles(); col=v['col']
    e=v['engine']
    assert col['transmitter_count']==0 and all(p['firm_W']==0 for p in e['ports'].values())
    assert 'wired' in e['topology_id']
    old=json.loads((HERE/'notes/round1/beaming.json').read_bytes())
    hist=heritage(v,old)
    mer=v['mer'];moon=v['moon']; lunar=moon['operating_demand_W']
    mooncfg=load_params(ROOT/'moon/params.yaml')['power'];mercfg=load_params(ROOT/'mercury/params.yaml')
    mp=mer['surface_demand_trade'][0]
    survival=mercfg['factory']['survival_W']
    dest={'Moon':dict(customer_W=lunar['assay_customer'],production_increment_W=lunar['steady_process_increment'],
                     lit_hotel_W=mooncfg['lit_hotel_kW']*1000,recharge_limit_W=mooncfg['recharge_kW']*1000,
                     peak_including_parallel_ramp_W=lunar['maximum_lit_with_parallel_ramp_and_charge'],
                     survival_W=lunar['survival'],installed_local_PV_W=moon['installed_local_generation_W'],
                     external=moon['external_service'],local_rank=moon['service_rankings']),
          'Mercury':dict(customer_W=1000*mercfg['round2']['surface_customer_kW'],local_supply_option_W=mp['W'],customer=mp['meter'],survival_W=survival,recharge_W=None,
                         recharge_basis='no separate R2 battery charge contract at the named preheater',
                         local_rank=mer['surface_demand_trade'],external_firm_W=0),
          'Shkadov':dict(ports=e['ports'],passive_cap=e['S'],external_firm_W=0),
          'Earth':geo_site()}
    passes=[pass_screen(n,dest[n]['customer_W'],dest[n]['survival_W']) for n in ('Moon','Mercury')]
    months=v['moonbalance']['nominal']['months']
    moonhours=[months[i].get('customer_h',0)/nd for i,nd in enumerate([31,28,31,30,31,30,31,31,30,31,30,31]) for _ in range(nd)]
    schedules={'Moon':moonhours,'Mercury':mer['site']['normal']['productive_hours_by_cycle_day']}
    additional_pass=[pass_screen(n,dest[n]['customer_W'],dest[n]['survival_W'],step=30,owner_hours=schedules[n],clearance_deg=clearance) for n in schedules for clearance in (0,10)]
    leo=next(x for x in v['local']['cases'] if x['site']=='LEO')
    econ=rankings(col,v['host'],reg,h,spec,feeder,leo['mean_load_W']/leo['peak_load_W'])
    local=ranked_optical(h)
    area=regional_area_trade()
    fixed=fixed_geometry_challenge()
    field=feeder_limits(spec,feeder,col)
    arch=v['arch']
    archrows=[{k:r[k] for k in ('site','radius_AU','operating_yr','installed_kg','packed_kg','lifetime_useful_GWh','lifetime_input_GWh','net_GWh','build_to_positive_yr','years_to_positive_after_checkout','imports_kg_per_commissioned_nameplate_kW','realized_orbital_growth_per_yr','energy_scope')} for r in arch['candidate_rankings']]
    best=max((r for r in archrows if r['operating_yr']==20),key=lambda r:r['net_GWh'])
    assert arch['selected_host']['separate_100m_feeder_count']==0 and v['colhost']['qualified_W']==0
    freight={k:v['log'][k]['records'] for k in ('near_Earth','near_Earth_100m') if k in v['log']}
    freight_stress=[]
    for site in ['LEO','dawn-dusk']:
        for rr in freight.get('near_Earth',[]):
            ar=next(z for z in archrows if z['site']==site and z['operating_yr']==rr['service_life_yr'])
            cost=rr['expected_total_input_GWh']
            freight_stress.append(dict(site=site,life_yr=rr['service_life_yr'],load_GWh=ar['lifetime_useful_GWh'],
                LOG_near_Earth_class_cost_GWh=cost,net_GWh=ar['lifetime_useful_GWh']-cost,
                assumption='Counterfactual combination at same transport class. No premium for dawn-dusk insertion or special manifest. Do not add two freight ledgers.'))
    system=dict(LOG_near_Earth_freight=freight,LOG_dated_growth=v['log'].get('management_metrics',{}),LOG_cost_stress=freight_stress,primary_candidate=best,primary_site_rank=archrows,selected_host=arch['selected_host'],
                selected_direct_route=arch['selected_direct_route'],selected_PV=col.get('baseline_PV'),
                latest_atmosphere_research=e.get('latest_atmosphere_research'),generator_kg=col['mass_kg'],generator_specific_W_kg=col['specific_power_W_kg'],
                gross_available_W=col['P_electric_W'],wired_available_W=col['P_wired_bus_W'],
                named_load_W=col['P_named_load_W'],orbit_AU=col['orbit_radius_AU'],
                selected_topology=e['topology_id'],service_host_kg=v['host']['mass_kg'],
                measured_receipts_kg=v['log'].get('firm_receipts_kg',0),
                owner_campaign=mer['orbital_freight_and_energy']['comparison'],
                owner_growth={k:mer['conditional_dated_growth'].get(k) for k in ('first_seed_commission','first_granddaughter_acceptance','net_factory_growth_pct_yr_to_granddaughter')},
                mercury_source_snapshot=mer['physical_inputs']['collector'],arch_LEO=leo,
                transport_basis='Owner campaign can have a different generator snapshot; campaign data retained verbatim, independent BEAM worksheet uses current source.')
    verify=dict(current_topology=True,zero_booked_purchase=dest['Moon']['external']['purchased_W']==dest['Mercury']['external_firm_W']==0,
                cable_energy=max(abs(x['max_heat_residual_W']) for x in field)<1e-7,
                cable_skin=max(x['jacket_case_K'] for x in field)<400,thermal_local_residual=max(r['maximum_thermal_residual_W_m2'] for r in thermal['rows'])<1e-7,
                regional_absolute_bounds=all(x['center_core_W_m2']<=x['worst_single_W_m2'] and 0<x['absolute_capture']<1 for x in reg),
                fixed_mask_grid_converged=max(r['net_grid_delta_W'] for r in fixed)<.1,
                pass_energy=max(abs(x['ledger_residual_Wh']) for x in passes)<.01,
                manufactured_mass=all(x['factory_feed_through_20yr_kg']>=x['retirement_mass_kg']>=x['mass_kg'] for x in h['bays'].values()),
                source_heat_capacity=h['regional_radiator_one_face_capacity_W']>=h['regional_source_waste_W'] and h['dedicated_optical_cooling_W']>=h['dedicated_optical_heat_W'],
                historical_two_rejections=sum(x['nominal_peak_W_m2']>300 for x in hist['irradiance_faults'])==2,
                mass_dimensions=(Q_(120,'mm^2')*Q_(100,'m')*Q_(2700,'kg/m^3')).to('kg').magnitude==spec['feeder_parts'][0]['unit_kg'] or math.isclose((Q_(120,'mm^2')*Q_(100,'m')*Q_(2700,'kg/m^3')).to('kg').magnitude,spec['feeder_parts'][0]['unit_kg']))
    assert all(verify.values()),verify
    return dict(revision='r2',stage='integrated conditional design',selected_service='customer_local_wired_DC',
      topology_id=e['topology_id'],firm_external_W=0,firm_engine_W=0,commissioned_growth_kW_yr=0,
      feeder=spec['reference_feeder'],feeder_installed_kg=spec['installed_feeder_kg'],feeder_import_kg=spec['first_fill_feeder_import_kg'],
      feeder_operating_points=field,system=system,peer_snapshot=meta,checks=verify,
      regional=reg,fixed_regional_layout=fixed,regional_area_trade=area,small_customer_rank=small_services(h,local,area),structure_and_bay_bus=structure(),distant_joint_IV_temperature=distant_joint(old['links']),optical_area_and_hop_trade=opt,dedicated_optical=local,receiver_thermal=thermal,
      destinations=dest,surface_passes=passes,owner_schedule_and_clearance_passes=additional_pass,owner_long_run_contact_sensitivity=v['archpass']['sites'],
      service_rank=econ,receiver_and_optional_source_BOM=h,versioned_routes=hist,
      spectrum=trade(),active_links_by_destination={name:0 for name in ['Earth','Moon','Mercury','compute_remote','cap','corona']})
