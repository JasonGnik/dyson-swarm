"""Regenerate the Moon pilot and mature industrial reference release with the project interpreter. External data are frozen locally."""
import hashlib
import json
import math
import os
from tempfile import NamedTemporaryFile
import sys
from itertools import groupby
from pathlib import Path

sys.dont_write_bytecode=True
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE.parent/'calcs'))
import numpy as np
from swarm_common import Q_,C,load_params,save_json
from polar_field import run
from hardware import size
from operation import simulate,combined_profile
from review_checks import legacy_faults, bounds, electrode_supply
from industry import parts,small,products,replacement,daughter,rank,LIFE


def publish(filename,data):
    dst=BASE/'out'/filename
    with NamedTemporaryFile(dir=dst.parent,prefix=filename+'.',suffix='.partial',delete=False) as handle:
        tmp=Path(handle.name)
    try:
        save_json(tmp,{'revision':'r2',**data})
        os.chmod(tmp,0o644)
        os.replace(tmp,dst)
    finally:
        tmp.unlink(missing_ok=True)


def peers():
    # Digest the normalized physical fields actually consumed. Embedded hashes in reciprocal
    # interfaces change even when both physical designs stay fixed.
    sources={}
    for name,key,fields in [('collector','element',['mass_kg','specific_power_W_kg','P_named_load_W','P_electric_W','orbit_radius_AU','P_wired_bus_W','generator_wet_kg','installed_system_mass_kg','firm_commissioned_load_W']),
                            ('logistics','logistics',['lunar_seed_t','mercury_seed_t','firm_receipts_kg','qualified_mercury_surface_to_ring_t','earth_to_moon','moon_to_mercury','launch_energy_accounting','route_trade_same_10t']),
                            ('mercury','mercury',['seed_mass_kg','qualified_mercury_to_ring_service_kg_yr','local_replica_mass_closure']),
                            ('beaming','beaming',['selected_service','firm_external_W','firm_engine_W']),
                            ('architecture','architecture',['selected_topology','external_firm_service_W','firm_engine_demand_W'])]:
        path=BASE.parent/name/'out'/(key+'.json')
        if not path.exists(): sources[name]={'revision':None,'fields':{}};continue
        doc=json.loads(path.read_text());rules={k:doc[k] for k in fields if k in doc}
        if name=='mercury' and 'reference' in doc and 'article' in doc['reference']:
            article=doc['reference']['article']
            rules['industrial_generator_wet_kg']=article.get('industrial_generator_wet_kg')
            rules['actual_factory_and_orbit_throughput_kg_yr']=doc['qualified_today'].get('actual_factory_and_orbit_throughput_kg_yr')
            rules['industrial_Mercury_district_kg']=doc['reference']['district'].get('district_kg')
        sources[name]={'revision':doc.get('revision'),'status':str(doc.get('release_status',doc.get('release',doc.get('status',''))))[:200],
                       'fields':rules,'consumed_fields_sha256':hashlib.sha256(json.dumps(rules,sort_keys=True).encode()).hexdigest()}
    return sources


def field_case(name,subset=None,uncertainty=0):
    frac,wing,pos=run(name,uncertainty,subset)
    longest=max((sum(1 for _ in g) for k,g in groupby(frac<1e-7) if k),default=0)
    return np.asarray(frac),{'mast_EN_and_height_above_datum_m':pos.tolist(),'mean_field_fraction':float(frac.mean()),
                             'lowest_mast_mean_fraction':float(np.min(wing.mean(axis=0))),
                             'longest_zero_power_h':longest,'terrain_horizon_uplift_deg':uncertainty}


def main():
    p=load_params(BASE/'params.yaml');w=p['power'];a=p['production']
    flux=(C.L_sun/(4*math.pi*C.AU**2)).to('W/m^2').magnitude
    hw=size(p,flux); materials=parts('parts.tsv'); ref=parts('r1_parts.tsv'); prospect=small(materials)
    hardware_mass=sum(r['kg_total'] for r in materials);smass=sum(r['kg_total'] for r in prospect)
    assert hardware_mass <= p['seed_kg'] and 10000<=smass<=30000
    assert math.isclose(sum(r['kg_total'] for r in ref),100000)
    meta=peers()
    logistics=meta['logistics']['fields']
    leg=logistics['earth_to_moon']['pilot']
    flight_GWh=logistics['launch_energy_accounting']['Starship_input_GWh']
    freight=leg['launches']*flight_GWh*3.6e6/(leg['net_t']*1000)
    p['procurement']['freight_MJ_kg_screen']=freight
    fields={};profiles={}
    with np.load(BASE/'calcs/site/ridge.npz') as d:
        solar_range=[float(d['sun'][:,1].min()),float(d['sun'][:,1].max())]
    for case,layout,sub,u in [('split','split',None,0),('compact','compact',None,0),
            ('split_high_horizon','split',None,.25),('prospect','split',[0,2,5,7,10,12,15,17],0),
            ('prospect_high_horizon','split',[0,2,5,7,10,12,15,17],.25),('reference','reference',None,0)]:
        f,fields[case]=field_case(layout,sub,u)
        profiles[case]=f*len(fields[case]['mast_EN_and_height_above_datum_m'])*w['wing_area_m2']*flux*w['pv_efficiency']*w['delivered_fraction_in_sun']/1000
    nominal=simulate(profiles['split'],hw,p,hot_hold=False)
    stress=combined_profile(profiles['split_high_horizon'])
    tests={'retired_eight_rack_design':simulate(stress,hw,p,racks=7,critical=1.8,scale=.6),
           'compound_Nminus1':simulate(stress,hw,p,racks=8,critical=1.8,scale=.6),
           'retired_seven_rack_design':simulate(stress,hw,p,racks=6,critical=1.8,scale=.6),
           'hot_standby_option':simulate(profiles['split'],hw,p,hot_hold=True),'compact':simulate(profiles['compact'],hw,p),
           'high_horizon':simulate(profiles['split_high_horizon'],hw,p),
           'blackstart_required':simulate(stress,hw,p,racks=4,critical=1.8,scale=.6),
           'supervised_restart':simulate(stress,hw,p,racks=4,critical=1.8,scale=.6,allow_repair=True)}
    assert tests['compound_Nminus1']['essential_unserved_kWh']<1e-7
    no=tests['blackstart_required']; yes=tests['supervised_restart']
    assert no['first_loss_h'] is not None and no['lockout_h']>0 and no['productive_h']<a['process_h_goal']
    assert yes['supervised_recoveries']>0 and yes['productive_h']>=no['productive_h']
    prod=products(p,hw,nominal,materials)
    surge_p={**p,'production':dict(a,process_h_goal=2400)}
    surge=simulate(profiles['split'],hw,surge_p,hot_hold=False)
    surge_prod=products(p,hw,surge,materials)
    districts=[daughter(ref,surge_prod,f,glass_ballast=g) for g in (False,True) for f in (.30,.60,.85)]
    # Common 8 kW customer; prospecting option has eight cold tiles and fewer heaters/loads.
    sm_hw={**hw,'thermal':{k:dict(v) for k,v in hw['thermal'].items()}}
    sm_hw['thermal']['cold']['failed_tile_capacity_kW']=7*10*hw['thermal']['cold']['net_W_m2']/1000
    light=simulate(profiles['prospect'],sm_hw,p,racks=4,critical=.85,process=False)
    for n in (4,5,6,7):
        critical=1.2*(.43+.105*n)
        tests[f'prospector_{n}_installed_Nminus1']=simulate(combined_profile(profiles['prospect_high_horizon']),sm_hw,p,
                                               racks=n-1,critical=critical,scale=.6,process=False)
    sm=simulate(profiles['prospect'],sm_hw,p,racks=7,critical=.43+.105*7,process=False)
    robust=[dict(r,count=7,kg_total=7*r['kg_each']) if r['assembly']=='Storage' else r.copy() for r in prospect]
    robust_mass=sum(r['kg_total'] for r in robust)
    assert tests['prospector_7_installed_Nminus1']['minimum_pack_kWh']*.95 > 24*1.398
    ref_hw={**hw,'thermal':{k:dict(v) for k,v in hw['thermal'].items()}}
    for loop,area in [('cold',260),('warm',180)]:
        ref_hw['thermal'][loop]['failed_tile_capacity_kW']=hw['thermal'][loop]['net_W_m2']*(area-10)/4000
    review=bounds(hw,p,flux)
    ref_hw['restart']=review['legacy_ramp']
    for loop in ('cold','warm'):
        ref_hw['thermal'][loop]['failed_tile_capacity_kW']*=4
    ref_p={**p,'power':dict(w,recharge_kW=90,lit_hotel_kW=15),
           'production':dict(a,steady_warm_kW=102.02,steady_cold_kW=20.53)}
    big=simulate(profiles['reference'],ref_hw,ref_p,racks=12,critical=5)
    derated_p={**ref_p,'production':dict(ref_p['production'],steady_warm_kW=.85*102.02,steady_cold_kW=.85*20.53)}
    tests['reference_100t_85pct_scheduled_rate']=simulate(profiles['reference'],ref_hw,derated_p,racks=12,critical=5)
    bigfault=simulate(combined_profile(profiles['reference']),ref_hw,ref_p,racks=11,critical=6,scale=.6)
    tests['100t_combined_original_battery']=bigfault
    consum=prod['imported_film_kg']+a['test_consumables_kg_per_active_h']*nominal['productive_h']
    candidate_conv=[('four-rack prospector (fault failed)',prospect,smass,light,15,1),('prospector',robust,robust_mass,sm,15,1),('process pilot',materials,p['seed_kg'],nominal,consum,1),
                    ('100t reference',ref,100000,big,4*consum,1),('eight-block district',ref,100000+7*86080,big,4*consum,8)]
    wear=electrode_supply(nominal,25)
    ranks=[rank(*c[:5],p,y,c[5],wear if c[0]=="process pilot" else None) for c in candidate_conv for y in (5,10,20)]
    # Initial total is only an optimistic lower bound for the district; no co-located array
    # acres or local bulk stock are credited without the daughter procurement checks.
    life=replacement(materials,25,wear)
    comparison={r['case']:r for r in ranks if r['years']==20}
    delta=comparison['process pilot']['landed_imports_kg']-comparison['prospector']['landed_imports_kg']
    displaced=prod['conditional_displaced_landed_kg_yr']*19.5
    surface_income=np.cumsum([prod['conditional_displaced_landed_kg_yr']*(.5 if y==0 else 1) for y in range(20)])
    delta_by_year=np.cumsum(comparison['process pilot']['annual_imports_kg'])-np.cumsum(comparison['prospector']['annual_imports_kg'])
    margins=surface_income-delta_by_year
    decision={'years':20,'cumulative_avoided_landed_kg_minus_pilot_premium':margins.tolist(),
              'first_positive_year':next((i+1 for i,v in enumerate(margins) if v>0),None),
              'sustained_positive_from_year_through_20':next((i+1 for i in range(20) if min(margins[i:])>0),None),'extra_pilot_landed_kg':delta,'received_parts_kg_if_all_gates_pass':displaced,
              'net_imported_kg_after_displacement':delta-displaced,'required_receipts_kg_per_full_operating_year':delta/19.5,
              'qualification_or_buyers_booked':False,'LOG_pilot_launches':leg['launches'],'LOG_inputs_GWh_per_launch':flight_GWh,'LOG_pilot_landed_t':leg['net_t'],'LOG_allocated_MJ_per_landed_kg':freight}
    legacy=legacy_faults()
    assert abs(legacy['5']['survival_unmet_kWh']-64.05)<.01 and abs(legacy['6']['survival_unmet_kWh']-410.76)<.01
    review['legacy_battery_reproduction']=legacy
    review['cartridge_purchases_by_lifetime_h']={str(hours):electrode_supply(nominal,25,hours) for hours in (500,1000,2000)}
    review['pilot_vs_prospector']=decision
    def stage(y):
        underway=(y<20);frac=(.5 if y==0 else 1) if underway else 0
        return {'start_year':y,'end_year_exclusive':y+1,'installed_blocks':int(underway),'plant_mass_kg':hardware_mass if underway else 0,
                'incremental_hardware_from_Earth_kg':p['seed_kg'] if y==0 else 0,
                'recurring_imports_kg_yr':({'research_feed_and_wear':consum*frac,**life[y]} if underway else {}),
                'phased_external_power_purchased_W':0,'conditional_local_receipt_by_product_kg_yr':
                  {k:math.floor(v['accepted_units_if_tests_pass']*frac)*v['unit_kg'] for k,v in prod['local_buyer'].items()},
                'conditional_dispatch_kg_yr':{'glass':0,'mixed_alloy':0},'confirmed_delivered_kg_yr':{'glass':0,'mixed_alloy':0},
                'named_wired_load_kWh_yr':nominal['loads_kWh']['accepted_assay_bus']*frac,'commissioning_kWh':3800 if y==0 else 0}
    phases=[stage(y) for y in range(21)]
    peer=meta['collector']['fields'];spec=peer.get('specific_power_W_kg')
    assert spec and spec>0
    ke=(Q_(.5,'')*Q_(2500,'m/s')**2).to('MJ/kg').magnitude
    grid=ke*1.15/.65
    driver={'qualified_throughput_kg_yr':0,'conditional_capacity_kg_yr':0,'comparison_capacity_kg_yr':120000,
            'status':'No funded lunar orbital receipt or onboard freight service. Gross assumed 1.15 kg per net kg; electrical efficiency 0.65.',
            'ideal_departure_MJ_kg':ke,'service_case_grid_MJ_kg_cargo':grid,
            'element_specific_electric_W_kg':spec,'kg_per_yr_for_PW_added_electric_per_year':1e15/spec,
            'qualified_lifetime_service':False,
            'complete_generator_and_host_kg_per_yr_for_PW_at_named_load':
              1e15*peer['installed_system_mass_kg']/peer['P_named_load_W'] if peer.get('installed_system_mass_kg') and peer.get('P_named_load_W') else None,
            'grid_GW_mean_for_PW_rate':(Q_(1e15/spec,'kg')*Q_(grid,'MJ/kg')/Q_(365.25,'days')).to('GW').magnitude,
            'capacity_multiples_for_PW':1e15/spec/120000,'service_case_mean_kW_at_capacity':0,'service_case_mean_kW_at_comparison_capacity':120000*grid/3.6/8766,
            'qualified_delivered_kg_yr':0,'confirmed_destination':'none'}
    cap=w['pv_wings']*w['wing_area_m2']*flux*w['pv_efficiency']
    generator=sum(r['kg_total'] for r in materials if r['assembly'] in ('PV field','Distribution'))
    summary={'release_status':'calculated conditional service; single uncrewed process pilot, zero contracted freight',
        'site':p['site'],'seed_mass_kg':p['seed_kg'],'weighed_allocation_kg':hardware_mass,'unassigned_mass_margin_kg':p['seed_kg']-hardware_mass,
        'crew':0,'robots_per_seed':{'digger':1,'hauler':1,'service_crawler':1},
        'power_peak_dc_W':0,'power_peak_dc_W_definition':'compatibility field for BEAM/ARCH purchased external supply',
        'installed_local_generation_W':cap,'generator_including_distribution_specific_W_kg':cap/generator,
        'operating_demand_W':{'survival':1500,'assay_customer':8000,'steady_process_increment':9500,
                              'maximum_lit_with_parallel_ramp_and_charge':(2.4+8+12+32)*1000},
        'external_service':{'purchased_W':0,'contact_time_h':0,'receiver_kg':0,'receiver_owner':None,'recharge_from_local_PV_only':True},
        'mass_driver':driver,'peer_inputs':meta,'phases':phases,'local_new_factory_mass_fraction':0,
        'planned_mature_surface_products':prod,'confirmed_export_kg_yr':0,'qualified_6N_Si_kg_yr':0,
        'pilot_incremental_freight':decision,'service_rankings':ranks,'service_years':20,'qualification':'No surface qualification or funded receiving contract; all positive output and payback entries are scenarios.'}
    publish('parts.json',{'parts':materials,'seed_total_kg':hardware_mass,'landed_budget_kg':p['seed_kg'],'mass_margin_kg':p['seed_kg']-hardware_mass,
                          'prospector_parts':robust,'retired_light_prospector_parts':prospect,'reference_source':'calcs/r1_parts.tsv','replacement_service_lives_yr':LIFE,
                          'replacement_manifest_by_operating_year':life})
    publish('field.json',{'tower_centers_m':[r[:2] for r in fields['split']['mast_EN_and_height_above_datum_m']],
                         'solar_elevation_range_deg':solar_range,'layouts':fields,'site_sources':json.loads((BASE/'calcs/site/sources.json').read_text())})
    publish('balances.json',{'hardware':hw,'nominal':nominal,'faults':tests,'review_checks':review,'annual_products':prod})
    publish('trades.json',{'optional_surge':surge,'surge_products':surge_prod,'ranks':ranks,'daughter_closure':districts,'prospector':sm,'reference_100t_thermal_screen':big,
                          'energy_sensitivities_MJ_kg':[50,150,400,12000,freight],
                          'growth_physical_limit':'No additional dated lunar cargo or local buyer for a new factory. All actual commissioned growth is zero.'})
    from mature import build
    industrial=build(p,summary,hw)
    summary['revision']='r3'
    summary['release_status']='Phase 1 retained. Phases 2 and 3 are conditional industrial reference designs.'
    summary['industrial_reference']={'phase_1_retained_revision':'r2','phases':industrial['phases'],
                                    'detail_file':'industrial.json','power_for_PW_claim_received_GW':industrial['power_for_PW_claim_received_GW'],
                                    'power_for_PW_claim_received_GW_definition':'retained Phase 1 COL comparator',
                                    'industrial_localized_power_for_PW_received_GW':industrial['phases']['phase_3']['reference_design']['freight']['PW_by_collector_boundary']['Industrial Si localized reference']['average_departure_electric_GW_for_generator_increment']}
    summary['mass_driver']['qualified_today']={'surface_departure_kg_yr':0,'depot_receipt_kg_yr':0}
    summary['mass_driver']['mature_service_scenarios']={k:v['reference_design']['freight'] for k,v in industrial['phases'].items()}
    publish('industrial.json',{'revision':'r3',**industrial})
    publish('moon.json',summary)
    print('Pilot budget/hardware kg',p['seed_kg'],hardware_mass,'seven-rack prospector',robust_mass,'annual kWh/parts kg',nominal['loads_kWh']['accepted_assay_bus'],prod['conditional_displaced_landed_kg_yr'])
    print('Combined deficit/min SOC',tests['compound_Nminus1']['essential_unserved_kWh'],tests['compound_Nminus1']['minimum_pack_kWh'])


if __name__=='__main__':
    main()
    from verify import main as verify_release
    verify_release()
