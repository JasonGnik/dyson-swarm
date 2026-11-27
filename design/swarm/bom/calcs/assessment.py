"""Scenario sizing, elemental availability, interface diffs and independent balance checks."""
import math
from collections import Counter
from decimal import Decimal, ROUND_CEILING

from industry import ARCH_HOST, BEAM, HOST, IND, LUNA, MERC, PACK, PILOT, REP
from freight import LOG
from ledger import BODIES, C, ELEMENTS, P, Q_, close


def ceilings(numerator,denominator):
    return int((Decimal(str(numerator))/Decimal(str(denominator))).to_integral_value(rounding=ROUND_CEILING))


def scenarios(book,data,recipe):
    g,m=data[IND],data[MERC]
    arch=data['architecture/out/architecture.json']
    capacity=min(arch['sustainable_capacity'],key=lambda p:(abs(p['radius_AU']-g['orbit_radius_AU']),p['imports_kg_yr']))
    planet=C.mercury_mass.to('kg').magnitude
    inventory=m['material_inventory']['planning_accessible_ore_kg']
    fraction=recipe['accepted_fraction']; life=g['lifetime_yr']
    products={}
    for f in P['capture_fractions']:
        key=f'capture_{f:g}'
        power=Decimal(str(C.L_sun.to('W').magnitude))*Decimal(str(f))
        n=ceilings(power,g['P_sun_intercepted_W'])
        feed=n*recipe['feed_kg']/fraction
        annual_feed=feed/life
        # Only generator lines; shop, web and MRE sustained capacities from MERC's surface dispatch.
        expand=m['line_expansion']
        replica_by_limit={
            'mining':ceilings(annual_feed,expand['nominal_annual_mine_kg']),
            'electrolysis_feed':ceilings(annual_feed,expand['nominal_annual_MRE_kg']),
            'local_forming':ceilings(n*sum(recipe['local_finished_kg'].values())/fraction/life,expand['nominal_annual_shop_kg'])}
        mr=next((p for p in m.get('industrial_targets',[]) if p['capture_fraction']==f),None)
        if mr:
            close(feed,mr['feed_first_fill_kg'],'MERC industrial raw ore')
        additional_case=key+'_with_surface_capacity'
        scenario=book.case(key,'Ideal first fill at the industrial generator operating point',{'industrial_generator':n},
                  target_fraction=f,intercepted_target_W=float(power),generator_count=n,generator_count_exact=str(n),
                  installed_over_mercury=n*g['mass_kg']/planet,mercury_finished_over_planet=n*sum(recipe['local_finished_kg'].values())/planet,
                  ore_first_fill_kg=feed,ore_over_mercury=feed/planet,ore_over_planning_inventory=feed/inventory,
                  first_fill_purchases_with_losses_kg=n*recipe['purchase_kg']/fraction,
                  first_fill_local_process_electricity_with_losses_MJ=n*recipe['process_electric_MJ']/fraction,
                  full_replacement_kg_yr=n*g['mass_kg']/life,ore_with_full_replacement_kg_yr=annual_feed,
                  slots_in_reference_band=capacity['limit_active_by_resource']['geometry'],
                  generator_count_over_reference_slots=n/capacity['limit_active_by_resource']['geometry'],
                  geometric_capture_at_reference_band_capacity=capacity['geometric_capture'],
                  qualified_dense_admission=capacity['qualified_dense_admission'],commissioning_year=None,
                  firm_external_W=g['firm_external_W'],reference_factory_count_by_replacement_constraint=replica_by_limit)
        products[key]=scenario
        book.case(additional_case,'Sensitivity: generators plus reference productive cells sized to the strongest modeled local annual replacement constraint; excludes delivery fleet, extraction for the cells themselves, commissioning, support and customers',
                  {'industrial_generator':n,'mercury_daughter':max(replica_by_limit.values())},
                  capacity_cells=max(replica_by_limit.values()),sizing_limit=max(replica_by_limit,key=replica_by_limit.get),
                  actual_feasible=False)
        book.case(key+'_with_loads','Installed fleet if every industrial generator carries one Earth-procured COL compute host including its short feeder and heat sink; illustrative demand only',
                  {'industrial_generator':n,'compute_host':n},host_count=n,concurrent_commissioned_load_W=0)
        if mr:
            scenario.update(mercury_owner_reference_sites_at_400MJkg=mr['one_km2_industrial_sites'],
                            mercury_owner_radiator_m2=mr['radiator_installed_one_sided_m2'],
                            mercury_owner_industrial_W=mr['industrial_W_at_400MJ_kg'])
    return products


def scarcity(book,recipe,data):
    planning=data[MERC]['material_inventory']['planning_accessible_ore_kg']
    reserves={k:{**v,'source':f"https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-{v['chapter']}.pdf"} for k,v in P['sources'].items()}
    out={}
    for name,s in book.cases.items():
        rows=[]
        for b,els in s['element_by_source_body_kg'].items():
            for el,kg in sorted(els.items()):
                if kg<=0:continue
                record=dict(source_body=b,element=el,identified_demand_kg=kg,available_reserve_kg=None,
                            reserve_ratio=None,assessment='No comparable project reserve established')
                if b=='Earth' and el in reserves:
                    ref=reserves[el]
                    if 'earth_reserve_kg' in ref:
                        cap=ref['earth_reserve_kg']
                        record.update(available_reserve_kg=cap,reserve_ratio=kg/cap,
                            assessment='Identified demand exceeds reported world reserves' if kg>cap else 'Identified demand within world reserve benchmark')
                    else:
                        record.update(reserve_lower_bound_kg=ref['lower_bound_reserve_kg'],
                                      ratio_upper_bound=kg/ref['lower_bound_reserve_kg'],assessment='Published reserve is a lower bound')
                    record['source']=ref['source']
                elif b=='Mercury':
                    material=planning*recipe['assumed_assay'].get(el,0)*recipe['assumed_recovery'].get(el,0)
                    if material:
                        record.update(hypothetical_recovered_inventory_kg=material,identified_demand_over_recovered_inventory=kg/material,
                                      assessment='MERC shallow assumed grade × recovery; before shop losses')
                    record['source']=P['other_sources']['Mercury']
                elif b=='Earth' and el=='Xe':
                    record.update(historical_annual_production_kg=53000,historical_production_years=kg/53000,
                                  atmospheric_inventory_kg=2e12,demand_over_atmospheric_inventory=kg/2e12,
                                  assessment='Atmospheric inventory and historical production; no allocated reserve',source=P['other_sources']['Xe'])
                elif b=='Earth' and el in ('Ga','In'):
                    record.update(assessment='Byproduct; USGS reports production/capacity. No comparable reserve denominator in source',
                                  source=P['other_sources'][el])
                elif b in ('Moon','asteroid'):
                    record['source']=P['other_sources'][b]
                rows.append(record)
        out[name]=rows
    return dict(earth_references=reserves,other_sources=P['other_sources'],by_case=out,
                body_qualification={'Earth':'World reserves are changing economic inventories; none allocated to this project.',
                          'Moon':'Connecting Ridge has no site-qualified mineral reserve in this design. Local products are conditional only.',
                          'Mercury':'MESSENGER surface elemental variation is measured. Ore tonnage, grade at depth and recoverability are MERC planning assumptions.',
                          'asteroid':'No target, mining contract, reserve or material shipment. OSIRIS-REx returned research samples.'})


def interface(book,data,hashes,recipe):
    g,p,m,l,a=data[IND],data[PILOT],data[MERC],data[LOG],data['architecture/out/architecture.json']
    rows=[]
    def emit(subject,left,right,decision):
        rows.append(dict(interface=subject,left=left,right=right,disposition=decision))
    mt=m['physical_inputs']['collector']
    if 'industrial_targets' in m:
        i=next(row for row in m['industrial_targets'] if row['capture_fraction']==1e-6)
        ref=next(row for row in m['targets'] if row['capture_fraction']==1e-6)
        emit('MERC target table selection',f"Near-Earth comparator gives {ref['ideal_units']:,} units at one millionth of solar luminosity",
             f"Industrial table gives {i['ideal_units']:,} units", 'Use industrial_targets. The Mercury supplier now publishes both variants.')
    elif abs(mt['P_sun_intercepted_W']-g['P_sun_intercepted_W'])>1:
        emit('MERC milestone generator',f"MERC used {mt['mass_kg']:.3f} kg at {mt['orbit_radius_AU']} AU, {mt['P_sun_intercepted_W']:,.0f} W",
             f"COL industrial article {g['mass_kg']:.3f} kg at {g['orbit_radius_AU']} AU, {g['P_sun_intercepted_W']:,.0f} W",
             'Recomputed counts and applied the Mercury factory process to the correct part list.')
    emit('Flight-grade purchases',f"COL component purchasing allowances total {g['first_fill_precision_import_kg']:.3f} kg",
         f"MERC grade-constrained purchases for the industrial bill {recipe['purchase_kg']:.3f} kg",
         'Local production limited to permitted Al and glass fractions. Buy cells, contacts, electronics, gas and complete composites.')
    if a.get('milestone_screens'):
        row=next(r for r in a['milestone_screens'] if r['fraction']==1e-6)
        reference=row['generator_mass_kg']/row['independent_full_sky_screen_count']
        emit('ARCH full-sky material screen',f"ARCH counts overlap and prices {reference:.3f} kg per generator",
             f"Industrial BOM uses {g['mass_kg']:.3f} kg at the clear first-pass boundary",
             'Compare like capture geometries and generator bills before using the published mass.')
    emit('Wired customer',f"COL short-root host {data[HOST]['host_increment_kg']:.3f} kg",f"LOG interchangeable host {l['inner_lane']['10']['incremental_host_each_kg']:.3f} kg; MERC orbital customer {m['orbital_customer']['mass_kg']:.3f} kg",
         'Select one host per mission. The Mercury comparison also includes a stand-off feeder.')
    emit('Lunar expansion',f"LOG schedules {l['earth_to_moon']['expansion']['net_t']:g} t beyond the pilot",
         f"MOON active reference has at most {max(p['installed_blocks'] for p in data[LUNA]['phases'])} installed pilot block",
         'Publish the 100 t reference and district as alternatives. Expansion cargo contents remain unassigned in the dated program.')
    emit('Mercury factory freight',f"LOG schedules {sum(t['net_t'] for t in l['mercury_sorties']):g} t of independent workshop cargo",
         f"MERC founder manifest {m['seed_mass_kg']/1000:g} t",
         'Different purchasing programs. The pilot workcells earn zero replication credit.')
    emit('Pilot orbit',data['collector/out/selection.json']['selected']['option'],f"LOG comparable pilot at {l['near_Earth']['altitude_km']} km",
         'Use COL for the proposed baseline and LOG for its dated launch manifest. Lifetime freight and eclipse service are orbit-specific.')
    for f,tag in [(k,'COL') for k in [IND,PILOT]]:
        contracted=data[f]['mass_kg']
        key='generator' if f==IND else 'near_Earth_generator'
        lg=sum(p['mass_kg'] for p in data['logistics/out/vehicle_bom.json'][key])
        if abs(contracted-lg)>1e-5:
            emit(tag+'/LOG vehicle version',f'{f} {contracted:.3f} kg',f'LOG embedded {lg:.3f} kg','LOG campaign uses its embedded hardware; production milestones use COL.')
    if book.cases['engine_interface']['firm_engine_W']==0:
        emit('Engine request and delivered service','Active-engine comparison requests externally supplied power','BEAM and ARCH supply 0 W firm',
             'No commissioned relay, RF source, receiver or external cap propulsion hardware. Local cap controls belong to the engine.')
    from lunar_parts import PLATE_URL
    shell=data['moon/out/balances.json']['hardware']['gas_vessel']
    emit('Lunar oxygen vessel alloy density',f"MOON uses 2.70 Mg/m³ and {shell['wall_kg']:.2f} kg for the shell",
         f"Kaiser 2219 sheet density 2.84 Mg/m³ implies {shell['wall_kg']*2.84/2.70:.2f} kg at the same dimensions",
         'Retain weighed lunar mass and flag a roughly 5.7 kg candidate increase. [Kaiser 2219 sheet]('+PLATE_URL+')')
    checks={'ARCH':a['input_sha256'],'MERC':m['peer_document_sha256'],
            'BEAM':{k:v['sha256'] for k,v in data[BEAM]['peer_snapshot'].items() if 'sha256' in v},
            'COL':{data['collector/out/peer_reconciliation.json']['source_paths'][k]:v for k,v in data['collector/out/peer_reconciliation.json']['input_sha256'].items()},
            'LOG':{path:l['peer_input_sha256'][k] for k,path in {'COL':PILOT,'COL_inner':IND,'COL_pack':PACK,'ARCH_host':ARCH_HOST,
                  'BEAM':BEAM,'ARCH':'architecture/out/architecture.json','MERC':MERC,'MOON':LUNA}.items() if k in l['peer_input_sha256']}}
    differences=[]
    for consumer,pins in checks.items():
        for path,expected in pins.items():
            path=path.removeprefix('swarm/')
            if path in hashes and hashes[path]!=expected:
                differences.append(dict(consumer=consumer,path=path,consumer_sha256=expected,read_sha256=hashes[path]))
    return rows,differences


def validate(book,data,recipe):
    checks={}
    for key,template in [(IND,'industrial_generator'),(PILOT,'earth_pilot')]:
        g=data[key];b=g['operating_point'];name=g['baseline_PV']
        mass=sum((Q_(p['count']*p['unit_mass_kg'],'kg') for p in book.catalog[template]),Q_(0,'kg'))
        close(mass.to('tonne').magnitude,g['mass_kg']/1000,key)
        material=Counter()
        for p in book.catalog[template]:
            for token,f in p['material_mass_fractions'].items():material[token]+=f*p['total_mass_kg']
        for el in material.keys()|g['materials_by_mass_kg'].keys():
            close(material[el],g['materials_by_mass_kg'].get(el,0),f'{key}: {el}')
        incident=(C.L_sun*Q_(g['area_m2'],'m**2')*b['cosine']/(4*math.pi*(g['orbit_radius_AU']*C.AU)**2)).to('W')
        close(incident.magnitude,g['P_sun_intercepted_W'],key+' gross intercepted')
        pv=b['PV_direct_incident_W']+b['PV_secondary_incident_W']-sum(b[k] for k in ('PV_direct_reflected_W','PV_secondary_reflected_W','PV_emitted_W','PV_transmitted_W','dispatched_gross_W','PV_to_rack_net_IR_W'))
        rack=b['rack_emitted_W']-b['rack_net_electrical_heat_W']-b['rack_external_absorbed_W']
        close(pv,0,'PV thermal');close(rack,0,'rack thermal')
        checks[name]=dict(mass_kg=mass.magnitude,raw_material_buckets_checked=len(material),
                          pv_balance_residual_W=pv,rack_balance_residual_W=rack,
                          one_hour_incident_MJ=(incident*Q_(1,'hour')).to('MJ').magnitude)
    # Identical local Al/glass tallies imply an independent comparison is possible even when the bought PV stack differs.
    mr=data[MERC].get('industrial_generator_recipe',data[MERC]['generator_recipe'])
    if mr['local_finished_kg']==recipe['local_finished_kg']:
        close(mr['feed_kg'],recipe['feed_kg'],'local ore replay')
        close(mr['process_electric_MJ'],recipe['process_electric_MJ'],'local process energy replay')
    for key,c in book.cases.items():
        close(c['total_mass_kg'],sum(c['mass_by_source_body_kg'].values()),key)
        close(sum(c['element_kg'].values()),sum(sum(v.values()) for v in c['element_by_source_body_kg'].values()),key)
    return checks
