"""Build procurement boundaries for alternatives, transfers, and long-term inventory."""
import math
from copy import deepcopy
from ledger import C,Q_,close,leaf
from r3_parts import GEN,LOC,HOST,MOON,MERC,CAL,ENG,UN


def regional_variants(b):
    rows=deepcopy(b.catalog['industrial_generator'])
    for r in rows:
        for key in ('source_body_mass_fraction','material_fraction_by_source_body'):
            if 'Earth' in r[key]:
                r[key][UN]=r[key].pop('Earth')
    b.article('regional_generator',rows)


def transfers(b,d):
    regional_variants(b)
    m=d[MERC]['reference'];service=m['customer_energy']['regional']
    q=m['reference_parameters'];initial=service['manifest_by_service_age'][0]
    # Reconcile MERC's service costing. Bulk shop and ore electricity are shared by co-products.
    # Allocate the combined local account to the two finished articles by local material mass.
    regional_rows=b.catalog['regional_generator']+b.catalog['regional_compute_host']
    owner_rows=d[LOC]['reference']['parts']+d[HOST]['parts']
    cost=initial['article']
    for row,p in zip(regional_rows,owner_rows,strict=True):
        part_kg=row['total_mass_kg'];local=part_kg*row['source_body_mass_fraction'].get('Mercury',0)
        stock=p.get('import_stock',p['material'])
        purchase=(part_kg-local)*q['compute_embodied_MJ_kg' if stock=='board' else 'precision_embodied_MJ_kg']
        if p['name']=='Diced active cells':purchase+=p['mercury_kg']*800
        mj=purchase+cost['local_fabrication_MJ']*local/cost['local_kg']
        row.update(production_MJ_per_kg=mj/part_kg,production_energy_MJ=mj,energy_basis='MERC precision production plus co-product fabrication allocated by locally made kg')
    close(sum(r['production_energy_MJ'] for r in regional_rows),cost['precision_production_MJ']+cost['local_fabrication_MJ'],'MERC regional pair manufacturing energy')
    rows=[]
    for name,kg,mat,dim in service['stages']:
        rows.append(leaf('logistics','Mercury transfer stage',name,1,kg,mat,MERC,
                         body={'Mercury':.5,UN:.5},dimensions=dim,mjkg=q['machine_MJ_kg']+.5*q['precision_embodied_MJ_kg'],
                         energy_basis='MERC fabricated support plus purchased precision production'))
    tare=initial['stage_dry_kg']-sum(r['total_mass_kg'] for r in rows)
    rows.append(leaf('logistics','Mercury transfer stage','Mg cartridge and tank tare',1,tare,'unassayed tank assembly',MERC,
                     body={'Mercury':.5,UN:.5},mjkg=q['machine_MJ_kg']+.5*q['precision_embodied_MJ_kg'],
                     energy_basis='MERC fabricated support plus purchased precision production'))
    racks=m['article']['package_source']['rack_count']
    rows.append(leaf('logistics','Mercury freight packaging','Loaded-customer payload rack',racks,initial['packaging_kg']/racks,
                     'rack stock, assay unspecified',MERC,body={'Mercury':.9,UN:.1},mjkg=q['machine_MJ_kg']+.1*q['precision_embodied_MJ_kg'],
                     energy_basis='MERC fabricated packaging plus bought parts'))
    # Reduction and feed treatment for this separate Mg batch, excluding cruise electricity.
    rows.append(leaf('logistics','Mercury transfer consumables','Cruise magnesium',1,initial['cruise_propellant_kg'],'Mg',MERC,
                     body={'Mercury':1},mjkg=2.6/(.13*.60*.90)+75/.90,energy_basis='MERC R3 Mg processing, 13% grade, 60% recovery, 90% acceptance'))
    b.article('regional_transfer_kit',rows,initial['surface_departure_cargo_kg']-initial['article']['mass_kg'])
    pair={'regional_generator':1,'regional_compute_host':1}
    b.case('regional_active_pair','One installed regional generator and compute customer',pair)
    k=b.case('regional_first_dispatch','One departing customer shipment, before freight losses',
             {**pair,'regional_transfer_kit':1},acceptance=initial['acceptance'])
    close(k['total_mass_kg'],initial['surface_departure_cargo_kg'],'regional departure gross')
    alts={}
    for article in ('regional_generator','regional_compute_host','regional_transfer_kit'):
        rows=deepcopy(b.catalog[article])
        for row in rows:
            row['source_body_mass_fraction']={'Mercury':1}
            row['material_fraction_by_source_body']={'Mercury':row['material_mass_fractions']}
        name=article.replace('regional','all_local')
        b.article(name,rows);alts[name]=1
    b.case('all_local_first_dispatch','One initial shipment, including specialty goods made on Mercury on the all-local hypothesis',alts)
    for ep in service['manifest_by_service_age'][1:]:
        age=ep['age_yr'];parts=[]
        for row,owner in zip(regional_rows,owner_rows,strict=True):
            if age%owner['exchange_interval_yr']==0:parts.append(deepcopy(row))
        # Vehicles, packaging and transfer Mg are pro-rated shipments in this model.
        for row in b.catalog['regional_transfer_kit']:
            part=deepcopy(row)
            ratio=ep['service_mass_fraction']
            part.update(count=1,count_unit='allocated shipment lot',unit_mass_kg=row['total_mass_kg']*ratio,
                        total_mass_kg=row['total_mass_kg']*ratio,production_energy_MJ=row['production_energy_MJ']*ratio)
            parts.append(part)
        key=f'regional_replacement_dispatch_age_{age}'
        b.article(key,parts,ep['surface_departure_cargo_kg'])
        b.case(key,'One repair shipment attempt, with prorated stage, racks and Mg, at customer service age '+str(age),{key:1})



def capture(b,d):
    m=d[MERC]['reference'];cal=d[CAL];g=d[GEN];solar=C.L_sun.to('W').magnitude
    mil=[];regen=1/g['lifetime_yr']
    growth=m['growth']['regional']['25yr_bounded']
    rate=growth['first_operating_year']['accepted_pair_equivalents_dispatched']
    cap=cal['bounded_district_count_ceiling']
    for owner in m['milestones']:
        f=owner['fraction'];n=owner['active_pairs_required'];key='capture_'+str(f)
        close(n*g['P_sun_intercepted_W']/solar,f,key+' unshadowed fraction')
        item=b.case(key,'Localized generators alone, COL as-published supplier designations',{'industrial_generator':n})
        close(item['total_mass_kg'],owner['generator_kg'],key+' generator stock')
        item.update(target_fraction=f,intercepted_target_W=solar*f,generator_count=n,generator_count_exact=str(n),
                    installed_over_mercury=owner['generator_fraction_Mercury'],
                    mercury_finished_over_planet=item['mass_by_source_body_kg']['Mercury']/C.mercury_mass.to('kg').magnitude,
                    commissioning_year=None,firm_external_W=0,
                    ore_first_fill_kg=d[LOC]['manufacturing']['reference_estimate']['single_feed_kg']*n,
                    ore_basis='COL generator-only nominal gross feed at assumed shop yield; MERC full route ore is a separate boundary.')
        b.case(key+'_with_loads','Active generator and compute-host stock, MERC regional supplier case',
               {'regional_generator':n,'regional_compute_host':n})
        districts=math.ceil(n*regen/rate)
        b.case(key+'_with_surface_capacity','Active pairs and a district/port stock sensitivity sized for 20-year fleet turnover',
               {'regional_generator':n,'regional_compute_host':n,'mercury_regional_district':districts,'mercury_regional_port':districts},
               assumed_new_pairs_per_district_year=rate,assumed_service_years=g['lifetime_yr'],
               districts_required=districts,finite_site_ceiling=cap,
               boundary='Uniform retirements; first operating-year accepted dispatch rate held constant. Excludes initial buildout, traffic delays and stocks in transit.')
        b.case(key+'_gross_first_fill','Regional launch manifest scaled to one first attempt per pair; excludes rejects and repeat launches',
               {'regional_generator':n,'regional_compute_host':n,'regional_transfer_kit':n})
        # Integrated first-fill procurement boundary. Choose one lunar build and one
        # Mercury supply regime. Pilot and port stock occur only once in these counts.
        surface=b.cases[key+'_with_surface_capacity']['article_counts']
        luna=b.cases['moon_phase_3_one_imported_founder']['article_counts']
        integrated={**surface,**luna,'moon_depot':d[MOON]['phases']['phase_3']['reference_design']['campuses'],
                    'regional_transfer_kit':n}
        b.case(key+'_project_first_fill','Conditional identified project procurement for one first-fill attempt per pair, one lunar district, Mercury industry and surface/transfer freight',
               integrated,missing_or_unpriced=['Lunar departure and orbit matching hardware','delivery of the first industrial districts',
                   'operator launch vehicles, transit losses, construction history and renewals','non-Earth specialty source and reserves'],
               full_project_procurement_kg=None,
               boundary='Includes the retained lunar pilot once. Assumes the founder campus imported and nine mature campuses. The engine and wireless baseline add zero. The dated LOG campaign and near-Earth pilot are separate alternatives.')
        dates={mode:r['dates'][str(f)] for mode,r in m['conditional_calendar_summary'].items()}
        mil.append(dict(scenario=key,fraction=f,qualified_today=dict(live_generators=0,achieved_capture_fraction=0,
                        operational_year=None,installed_kg=0,ore_kg=0),
                        reference={**owner,'bounded_year':growth['dates'][str(f)],'uncapped_years':dates,
                            'generator_only_process_MJ':item['production_energy_MJ'],'turnover_districts':districts,
                            'known_route_feed_kg':owner['first_fill_known_ore_fraction_Mercury']*C.mercury_mass.to('kg').magnitude,
                            'same_count_optical_sensitivity':next((v for v in cal['unbounded_sensitivities'] if v['owner_nominal_target']==f),None)}))
    peak=cal['peak']['reference']
    b.case('bounded_peak_operating_stock','Ceiling of fractional active pair equivalents at bounded capture peak, with district and port capital',
           {'regional_generator':math.ceil(peak['live_elements']),'regional_compute_host':math.ceil(peak['live_elements']),
            'mercury_regional_district':math.ceil(peak['factory_site_count']),'mercury_regional_port':math.ceil(peak['factory_site_count'])},
           year=cal['peak']['year'],expected_live_elements=peak['live_elements'])
    return mil


def engine(b,d):
    e=d[ENG];link=e['v3_optional_research_link'];r=link['receiver_hardware']
    # Account for the science receiver as an external interface. Its source body is unassigned.
    materials={'tungsten_spine':'W','tungsten_spokes':'W','molybdenum_collectors':'Mo','xenon_one_year':'Xe'}
    rows=[leaf('architecture','Engine-owner science receiver',name.replace('_',' '),1,kg,materials.get(name,'unassayed assembly'),
               ENG,body={UN:1},unit='installed lot') for name,kg in r['mass_kg'].items()]
    b.article('v3_owner_receiver',rows,r['total_kg'])
    b.case('engine_v3_receiver','Engine-owner science test article; external to swarm supply',{'v3_owner_receiver':1})
    source=[leaf('beaming','Laboratory optical source',p['name'],p['count'],p['unit_kg'],p['material'],ENG,
                 dimensions=p.get('dimensions_m')) for p in link['source_BOM']]
    b.article('v3_source_head',source,link['package_mass_kg'])
    b.case('engine_v3_source_floor','Ideal simultaneous source-head mass floor only; Earth origin is a procurement assumption',
           {'v3_source_head':link['ideal_minimum_simultaneous_heads']})
    b.case('engine_v3_source_and_power_floor','Source-head floor and dedicated localized generator floor, excluding structures and receiving equipment',
           {'v3_source_head':link['ideal_minimum_simultaneous_heads'],'industrial_generator':link['ideal_minimum_generators']})
    enclosed=link.get('local_enclosed_optical_injection_trade')
    if enclosed:
        b.case('engine_v3_enclosed_lab','Alternate attached science apparatus, sources and equivalent power generators only',
               {'v3_source_head':enclosed['independent_BEAM_packages'],'industrial_generator':enclosed['conditioned_generator_bus_equivalents']})
    b.case('engine_v2_withdrawn','Withdrawn demand study. No reference procurement awarded and no accepted supply',{})
    return dict(qualified_today={'firm_W':e['firm_propulsion_demand_W'],'supplied_mass_kg':0,'qualified_annual_kWh':link['qualified_annual_kWh'],
                                 'operational_date':None},
                reference={'v2_withdrawn':[{k:v for k,v in opt.items() if k in ('basal_W','antenna_bus_W','incident_optical_W','eta_electrical_to_basal','receiver_conversion_heat_W')} for opt in e['v2_withdrawn_planning_option']['options']],
                           'v3_research':{k:link[k] for k in ['required_incident_on_W','average_incident_W','annual_bus_kWh','ideal_minimum_simultaneous_heads',
                                  'ideal_minimum_generators','minimum_source_mass_kg','operational_date','reference_generator_inventory_year_only','package_mass_kg']},
                           'external_receiver_kg':r['total_kg'],'baseline_swarm_supply_kg':0})
