"""Round 2 master. Reuses R1 material, units, geometry and published input roots."""
import hashlib
import json
import math
from pathlib import Path
from collections import Counter

import model as r1
from r2_parts import inventory
from r2_physics import cell_recipe, site, bootstrap, YEAR_H
from r2_growth import generate,setup
from r2_start import landing
from r2_terminal import terminal,queue
from r2_peer_trade import at_transport_prices
from r2_energy import flight_recipe,routes,surface_energy

BASE=r1.BASE
def write(name,data):
    path=BASE/'out'/name; temp=path.with_suffix('.next')
    r1.save_json(temp,data);temp.replace(path)
def peer(path):
    return json.loads((BASE.parent/path).read_bytes())
def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def summary(v):
    return {k:v[k] for k in ['seed_t','assumed_minimum_copy_interval_yr','first_seed_commission','first_granddaughter_acceptance',
              'net_factory_growth_pct_yr_to_granddaughter','accepted_surface_wings','total_preheat_meter_MWh','whole_plant_outage_h','genealogy']}
def run():
    if (BASE/'out/mercury_r2.json').is_file():
        # R2 is a frozen experiment: return the released bytes' contents after R3 is opened.
        return json.loads((BASE/'out/mercury_r2.json').read_bytes())
    names=['collector/out/element.json','moon/out/moon.json','logistics/out/logistics.json','beaming/out/beaming.json',
           'architecture/out/architecture.json','architecture/out/service_host.json','architecture/out/local_orbits.json','collector/out/industrial_generator.json']
    raw={n:(BASE.parent/n).read_bytes() for n in names}
    docs={n:json.loads(data) for n,data in raw.items()}
    c,moon,log,beam,arch=[docs[n] for n in names[:5]]
    old=json.loads((BASE/'out/mercury_r1.json').read_bytes())
    bom=inventory();recipe=cell_recipe(bom);day=site();boot=bootstrap(site(.4)['longest_dark_days'])
    assert boot['pass_dark']
    # Counterfactual contracts explicitly stop after the last specified arrival. No perpetual imports.
    def dated(rate):return {y:rate for y in range(2070,2110)}
    common=generate(bom,recipe,day,dated(10000))
    cases={f'{t}t_seed_{q}kg_yr':summary(generate(bom,recipe,day,dated(q),seed_t=t)) for t in (30,100,300) for q in (3000,10000,100000)}
    timing={str(i):summary(generate(bom,recipe,day,dated(10000),interval=i)) for i in (3,5,10)}
    bad=generate(bom,recipe,day,dated(10000),loss_sku=next(k for k,v in bom['wear'].items() if v['machine']=='Machine tool and additive repair bed'))
    no_test=generate(bom,recipe,day,dated(10000),failed_test=True)
    hold=generate(bom,recipe,day,dated(10000),max_cells=1)
    assert common['first_granddaughter_acceptance'] and not no_test['first_granddaughter_acceptance']
    assert not bad['first_granddaughter_acceptance']
    fr=flight_recipe(c);host,transport=routes(c,beam,fr,docs.get(names[5]),docs.get(names[6]))
    surf=surface_energy(bom,day,common)
    freight=terminal();freight['optional_manifest']=queue(common,fr,host,transport,day)
    local=c['mass_kg']-fr['purchased_kg']
    closure=[]
    for fraction in (.9,.99,.999):
        for product,kg,imp in [('machinery',100000,sum(bom['purchases_kg_per_cell'].values())),('flight',c['mass_kg'],fr['purchased_kg'])]:
            net=kg*(1-fraction)
            closure.append(dict(product=product,local_mass_fraction_trial=fraction,required_import_kg=net,
                  current_purchase_kg=imp,purchase_mass_needing_new_process_kg=max(0,imp-net),
                  unconstrained_units_per_yr_at_3_10_100_t=[q/net for q in [3000,10000,100000]],
                  achievable_with_these_qualified_processes=False))
    def target_rows(c,fr):
        targets=[]
        for f in [1e-12,1e-9,*r1.P['targets']]:
            n=math.ceil(r1.LS*f/c['P_sun_intercepted_W']);mass=n*c['mass_kg'];ore=n*fr['feed_kg']/.96
            # Whole-generator replacement against installed wet mass vs downstream customer demand.
            rate=mass/20;w=rate*400e6/(YEAR_H*3600);a=w/(day['mean_process_W']/4000)
            targets.append(dict(capture_fraction=f,ideal_units=n,installed_kg=mass,installed_over_Mercury=mass/r1.MM,feed_first_fill_kg=ore,
                ore_over_Mercury=ore/r1.MM,ore_over_shallow=ore/r1.accessible()['planning_accessible_ore_kg'],
                whole_replacement_kg_yr=rate,industrial_W_at_400MJ_kg=w,
                required_surface_PV_planform_m2_at_local_dispatch=a,
                radiator_installed_one_sided_m2=w/day['mean_process_W']*(960+720),
                one_km2_industrial_sites=w/day['mean_process_W'],
                actual_calendar=None,first_fill_import_kg=n*fr['purchased_kg']/.96))
        for x in targets:
            x['hypothetical_calendar_from_10t_orbital_output_in_2070']={}
            for doubling in (3,5,10):
                growth=math.log(2)/doubling
                before=math.log1p(x['installed_kg']*growth/10000)/growth
                elapsed=before if before<=20 else math.log(x['installed_kg']*growth/(10000*(-math.expm1(-20*growth))))/growth
                x['hypothetical_calendar_from_10t_orbital_output_in_2070'][doubling]=2070+elapsed
        return targets
    targets=target_rows(c,fr)
    industrial=docs[names[7]];industrial_recipe=flight_recipe(industrial)
    prospective_cash=sum(common['proposed_receipts_kg_by_year'].values())
    # No qualified route or independent assembly test at receipt. Do not convert a monetary or mass allocation to hardware.
    receipts=log.get('commissioned_mercury_imports_kg_by_year',{})
    firm_kg=log.get('firm_receipts_kg',0)
    firm_years=list(range(2045,2141))
    firm=dict(calendar_year=firm_years,factory_mass_kg=[0]*len(firm_years),collector_elements_produced_per_year=[0]*len(firm_years),
        captured_power_W=[0]*len(firm_years),captured_fraction_L_sun=[0]*len(firm_years),confirmed_import_kg=firm_kg,
        reason='No accepted full factory manifest, serial-qualified second-generation product or accepted orbit/customer handoff.',
        conditional_log_receipts_kg_by_year=receipts)
    write('parts.json',dict(revision='r2',seed_hardware=bom['machines'],eligible_local_mass_fraction=bom['local_fraction'],
          total_productive_block_kg=100000,boot_rack=boot,wear_by_SKU=bom['wear'],machining_reject_kg=bom['net_machining_reject_kg']))
    write('replication.json',dict(revision='r2',case='dated design experiment; no qualified arrivals',central=common,hold_one=summary(hold),
          seed_import_sweep=cases,delay_sweep=timing,missing_spindle_kit=summary(bad),
          failed_yield_test=summary(no_test),fourfold_wear=summary(generate(bom,recipe,day,dated(10000),wear_multiplier=4)),
          recovered_heat_site=day,wet_hardware_closure_sweep=closure))
    # Keep small stable interfaces for downstream workers. R1 results remain in mercury_r1.json.
    power=dict(revision='r2',stage='calculated conditional; see physical input values and review dispositions',seed_mass_kg=100000,
       local_replica_mass_closure=bom['local_fraction'],recurring_import_fraction=1-bom['local_fraction'],r2_interface=dict(name='Mercury surface industrial cell',
       installed_factory_kg=100000,landed_boot_rack_kg=10000,qualified_freight_kg_yr=0,external_power_firm_W=0,
       nominal_service_buyer='surface strip-caster feed preheater; optional wired orbital compute',conditional_granddaughter_year=common['first_granddaughter_acceptance']),
       physical_inputs=dict(collector={k:c.get(k) for k in ['revision','mass_kg','area_m2','orbit_radius_AU','P_sun_intercepted_W','P_electric_W','P_named_load_W','propellant_kg']},
        collector_BOM_sha256=digest(c.get('parts',[])),log_firm_kg=firm_kg,log_receipts=receipts,moon_local_fraction=moon.get('local_new_factory_mass_fraction'),
        lunar_firm_export=moon.get('confirmed_export_kg_yr',0),feeder_mass_kg=beam.get('feeder_installed_kg'),arch_service_topology=arch.get('selected_topology')),
       peer_document_sha256={n:hashlib.sha256(data).hexdigest() for n,data in raw.items()},
       peer_revisions={n:x.get('revision') for n,x in docs.items()},site=dict(normal=day,hot_contaminated=site(.4,.30,.15,.8),
          clear_ridge=site(-.4)),bootstrap=boot,plant_recipe_per_100t=recipe,feed_recovery_stress=[
          dict(Al_relative_recovery=fac,feed_kg=cell_recipe(bom,fac)['feed_kg'],
             first_granddaughter=generate(bom,cell_recipe(bom,fac),day,dated(10000))['first_granddaughter_acceptance']) for fac in [1,.5,.25]],
       seed_import_sweep=cases,growth_interval_sweep=timing,critical_item_failure=summary(bad),surface_demand_trade=surf,
       generator_recipe=fr,orbital_customer=host,orbital_freight_and_energy=transport,
       conditional_dated_growth=summary(common),owned_freight_terminal=freight,
       conditional_bootstrap=common['startup_manifest'],missed_second_rack=landing(bom,day,100,missed=True),
       LOG_proposed_pilot_receipts=log.get('planned_mercury_payload_kg_by_year',{}),full_campaign_surface_energy=dict(seed_and_support_transport_only_GWh=(100000+prospective_cash)*5000/3.6e6,
           total_meter_across_sites_GWh=common['total_preheat_meter_MWh']/1000),
       material_inventory=r1.accessible(),targets=targets,firm=firm,qualified_mercury_to_ring_service_kg_yr=0,
       closure_sweep=closure,historical_comparison='mercury_r1.json',
       **{k:firm[k] for k in ['factory_mass_kg','collector_elements_produced_per_year','captured_power_W','captured_fraction_L_sun']})
    power['dated_energy_and_manifests']=at_transport_prices(surf,transport,log,arch,common)
    power['site']['LOG_85N_reference']=site(latitude=85)
    power['owned_freight_terminal']['LOG_separate_chemical_port_account']=log['mercury_to_ring']['port']
    # Cold-start energy is separate from passive heat storage. The water stays
    # precharged on descent; autonomous seasonal recharge is powered from its own PV.
    boot_cycles={}
    for latitude,env in [('89N',day),('85N',power['site']['LOG_85N_reference'])]:
        outer=boot['planning_MJ']/(boot['double_leak_endurance_days']*86400/1e6)
        cold_budget_Wh=200*95*.65
        minimum=boot['planning_MJ']-outer*env['longest_dark_days']*86400/1e6
        dawn_input_h=(boot['planning_MJ']-minimum)/(20*.85*3.6)
        bright_hours=env['direct_light_fraction']*176*24
        boot_cycles[latitude]=dict(cycles_simulated=64,elapsed_yr=64*176/365.25,draw_at_doubled_leak_W=outer,
           passive_floor_usable_MJ=minimum,light_h_per_cycle=bright_hours,recharge_h_per_cycle=dawn_input_h,
           startup_draw_Wh=3*2000,available_startup_Wh=cold_budget_Wh,
           all_recharges_fit=minimum>0 and dawn_input_h+8<bright_hours and cold_budget_Wh>=6000,
           assumptions='Repeated synthetic horizon; autonomous Sun-powered trigger and 200 kg of the 340 kg battery/control package at 65% of 95 Wh/kg. No demonstrated 31-year electronics, cell or bag life.')
    power['bootstrap_cycles']=boot_cycles
    power['existing_field_preheater']={'booked_new_import_kg':0,'incremental_generated_GWh':0,'existing_wing_count':4,'existing_field_wings':80,'named_meter_demand_5yr_GWh':next(x['results'][0]['load_GWh'] for x in surf if x['option']=='Local Si, 4 wings'),'account':'Four wings, one inverter and trunk inside the original 100 t. Assign part of existing electricity to the metered preheater. Count same work once only. No independent compound growth or additional-generation credit.'}
    power['industrial_targets']=target_rows(industrial,industrial_recipe)
    power['target_product_boundaries']={'targets':{'file':names[0],'purpose':'near-Earth pilot article comparator','radius_AU':c['orbit_radius_AU']},'industrial_targets':{'file':names[7],'purpose':'industrial multi-wing generator; primary planetary material and heat budget','radius_AU':industrial['orbit_radius_AU'],'first_interception_W':industrial['P_sun_intercepted_W'],'installed_wet_kg':industrial['mass_kg']}}
    power['industrial_generator_recipe']=industrial_recipe
    # Annual circulating material through specific components, including short-lived films and controls.
    # A second trial extends durable structures to 40 years, with 90% recovery only for those pieces.
    part_rates=[]
    for item in industrial['parts']:
        service=item['exchange_interval_yr'];annual=item['mass_kg']/service
        eligible=(service>=20 and item['material'] in ('Al','steel','CFRP','Ti') and 'bottle' not in item['name'].lower())
        reused=item['mass_kg']/40*.10 if eligible else annual
        part_rates.append({'name':item['name'],'life_yr':service,'exchange_kg_per_unit_yr':annual,'new_kg_per_unit_yr_with_40yr_frame_recovery':reused})
    count=power['industrial_targets'][2]['ideal_units']
    power['industrial_exchange_at_one_millionth']={'parts':part_rates,'first_fill_units':count,'new_kg_yr_supplier_intervals':sum(i['exchange_kg_per_unit_yr'] for i in part_rates)*count,'new_kg_yr_with_frame_recovery':sum(i['new_kg_per_unit_yr_with_40yr_frame_recovery'] for i in part_rates)*count,
        'power_field_module_kg_per_cell':bom['line_mass_kg']['power'],'thermal_module_kg_per_cell':bom['line_mass_kg']['thermal'],
        'power_field_kg_at_whole_replacement_rate':power['industrial_targets'][2]['one_km2_industrial_sites']*bom['line_mass_kg']['power'],
        'thermal_module_kg_at_whole_replacement_rate':power['industrial_targets'][2]['one_km2_industrial_sites']*bom['line_mass_kg']['thermal'],
        'basis':'Ideal survival and capture for 90% of eligible 40-year structural materials. No credit for controller, propellant, oxide, semiconductor or specialty seal recovery. Recovery and transport energy additional.'}
    power['calendar_year']=firm_years
    power['elements_extracted_per_daughter_kg']=recipe['shop_input_kg']
    power['doubling_after_seed_commission_yr']={name:next((round(e['year']-v['first_seed_commission'],4) for e in v['genealogy'] if e['generation']==1 and e['event'].startswith('accepted')),None) for name,v in [('optimistic',summary(generate(bom,recipe,day,dated(100000),interval=3))),('central',summary(common)),('pessimistic',summary(generate(bom,recipe,day,dated(3000),interval=10)))]}
    power['line_expansion']={'hardware_kg':dict(bom['line_mass_kg']),'nominal_annual_mine_kg':day['productive_h_yr']*170,'nominal_annual_MRE_kg':day['productive_h_yr']*recipe['current_limited_feed_kg_h'],'nominal_annual_shop_kg':day['productive_h_yr']*16,'nominal_annual_accepted_web_m2':day['productive_h_yr']*4.8,'parallel_daughter_hours':{'dig_and_civil':(recipe['feed_kg']+280000)/170,'refine':recipe['feed_kg']/recipe['current_limited_feed_kg_h'],'shop':100000/16,'power':(recipe['process_electric_MJ']+280000*.16+29025)/1980,'web':4000/4.8}}
    power['physical_inputs'].update(log_planned_pilot_kg=power['LOG_proposed_pilot_receipts'],host_material_and_exchange=digest(docs.get(names[5],{}).get('parts',[])),orbits_cases=docs.get(names[6],{}).get('cases',[]),feeder_import_kg=beam.get('feeder_import_kg'))
    power['physical_inputs'].update(LOG_candidate_freight_GWh_per_t=[x['expected_energy_GWh_per_accepted_t'] for x in log['mercury_sorties']],ARCH_service_result=digest(arch['selected_energy_return']))
    power['physical_inputs']['industrial_primary']={'target_article':power['target_product_boundaries']['industrial_targets'],'parts_digest':digest(industrial['parts'])}
    power['physical_interface_sha256']=digest(power['physical_inputs'])
    write('mercury.json',power)
    return power
if __name__=='__main__':
    d=run()
    print('Conditional granddaughter',d['conditional_dated_growth']['first_granddaughter_acceptance'])
