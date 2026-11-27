"""Count flight articles and fluids at successive handoffs. A stage's wet stack includes its payload."""
from collections import Counter
from industry import PACK
from ledger import P, close, leaf, normalized

LOG='logistics/out/logistics.json'
VB='logistics/out/vehicle_bom.json'


def fluid(assembly,mat,kg,src,body='Earth'):
    rate=P['fluid_production_MJ_kg'].get('storable mixture' if mat in ('MMH','MON-3') else mat)
    composition=None
    if mat=='MMH':
        atoms={'C':12.011,'H':6*1.008,'N':2*14.007}
        composition={el:m/sum(atoms.values()) for el,m in atoms.items()}
    elif mat=='MON-3':
        n_fraction=.97*28.014/(28.014+4*15.999)+.03*14.007/(14.007+15.999)
        composition={'N':n_fraction,'O':1-n_fraction}
    return leaf('logistics',assembly,mat,1,kg,mat,src,body={body:1},
                chem=composition,mjkg=rate,energy_basis='BOM fluid production sensitivity, chemical exhaust energy excluded',unit='fill lot')


def stage_rows(stage,label,src,ratio):
    n=stage['tank_pairs']
    counts={'tank_pair':n,'valves_and_feeds':n,'pod_truss':n,'engine':stage['engines']}
    result=[]
    hydro=stage['kind']=='hydrolox'
    materials={'tank_pair':'Al–Li tank shells, baffles and insulation' if hydro else 'Ti tank shells, supports and acquisition devices',
               'pod_truss':'CFRP and Al' if hydro else 'Al and Ti','valves_and_feeds':'valves, feed lines and pressurization hardware',
               'engine':'purchased engine assembly','avionics_power_and_thermal':'avionics, power and thermal control',
               'separation_ring':'structural ring and separation fittings'}
    for part,t in stage['component_t'].items():
        count=counts.get(part,1)
        result.append(leaf('logistics',label,part,count,t*1000/count,materials.get(part,'unspecified stage hardware'),src,unit='set' if part!='engine' else 'piece'))
    close(sum(r['total_mass_kg'] for r in result),1000*stage['stage_dry_t'],label)
    kg=1000*stage['prop_t']
    if stage['kind']=='hydrolox':
        result.extend([fluid(label,'hydrogen',kg/7,src),fluid(label,'oxygen',kg*6/7,src)])
    else:
        result.extend([fluid(label,'MMH',kg/(1+ratio),src),fluid(label,'MON-3',kg*ratio/(1+ratio),src)])
    return result


def freight(book,data):
    l,v=data[LOG],data[VB]
    assert l['generation']==v['generation']==data['logistics/out/seed_manifest.json']['generation']
    recipes=data[PACK]['material_recipes']
    for key,field in [('log_workcell','useful_workshop'),('log_frame','landed_frame_kit'),('log_service','paired_load_service'),
                      ('log_electric_pod','SEP_module'),('log_inner_gen','generator'),('log_near_gen','near_Earth_generator'),
                      ('log_host','ARCH_host_parts'),('log_pack','packaging_rows')]:
        # All material in the dated pilot shipments starts on Earth, including locally fabricable metals.
        recipe=recipes if field in ('generator','near_Earth_generator','packaging_rows') else None
        owner='collector' if recipe else ('architecture' if field=='ARCH_host_parts' else 'logistics')
        book.article(key,normalized(v[field],owner,field,VB+'#'+field,recipes=recipe))
    all_items=Counter()
    launch_roles=Counter()
    fluid_only=Counter()
    earth_params=data['logistics/params.yaml']['earth']
    ratio=data['logistics/params.yaml']['mission']['storable_OF']
    def add_fluid_article(key,rows):
        book.article(key,rows)
        fluid_only[key]+=1
        all_items[key]+=1
    for key in ('pilot','expansion'):
        leg=l['earth_to_moon'][key]
        for role in ('recipients','depots','tankers'):
            launch_roles['lunar '+role]+=leg[role]
        rows=[]
        # Offloaded mass per tanker before depot venting and transfer losses, reconstructed from LOG's
        # event logic. The difference from loaded_t includes venting, line loss and remaining depot stock.
        delivery_events=[x for x in leg['events'] if x[1].startswith('tanker')]
        net=leg['loaded_t']
        # Each successful tanker carries 80 t transferable commodity. Subtract the final loaded
        # lunar ship to isolate the depot's unissued balance and all line/vent losses.
        tanker_gross=len(delivery_events)*earth_params['tanker_gross_offload_t']
        unused=tanker_gross-net
        assert unused>=0
        for mat,frac in leg['fluid_split'].items():
            rows.append(fluid('Earth pad',mat,leg['ground_prop_t']*1000*frac,LOG+'#earth_to_moon/'+key))
            rows.append(fluid('lunar ship orbital fill',mat,net*1000*frac,LOG+'#earth_to_moon/'+key))
            rows.append(fluid('depot stock, vent and transfer losses',mat,unused*1000*frac,LOG+'#earth_to_moon/'+key))
        add_fluid_article('moon_transport_fluids_'+key,rows)
        book.case('moon_freight_'+key,'Lunar transport assigned ground propellant and loaded orbital fill',
                  {'moon_transport_fluids_'+key:1},launch_manifest={k:leg[k] for k in ('recipients','depots','tankers','launches')},
                  net_payload_kg=leg['net_t']*1000,orbital_gross_tanker_offloads_kg_estimate=len(delivery_events)*77600)
    # In LOG, the optional 72 t cargo and unused lunar landing margin have no signed contents.
    allowance=l['earth_to_moon']['pilot']['net_t']*1000-book.cases['moon_pilot']['total_mass_kg']
    expansion=l['earth_to_moon']['expansion']['net_t']*1000
    all_items['moon_pilot']+=1
    trajectories={(p['departure'],p['arrival']):p for p in l['dated_trajectory_results'] if 'stages_from_payload' in p}
    for i,trip in enumerate(l['mercury_sorties'],1):
        src=LOG+f'#mercury_sorties/{i-1}'
        t=trajectories[trip['departure'],trip['orbit_capture']]
        stages=[v['parking_lander'],*t['stages_from_payload']]
        dry,fuels=[],[]
        for j,s in enumerate(stages):
            label=f"sortie {i} / "+('lander' if j==0 else f"{s['kind']} stage {j}")
            for r in stage_rows(s,label,src,ratio):
                (fuels if r['count_unit']=='fill lot' else dry).append(r)
        port=trip['assembly']
        close(sum(p['total_mass_kg'] for p in dry+fuels)+
              sum(r['total_mass_kg'] for k in ('log_workcell','log_frame') for r in book.catalog[k]),
              trip['LEO_t']*1000,src+' injected')
        pod_count=sum(stage['tank_pairs'] for stage in stages if stage['kind']=='hydrolox')
        station=[('orbital station core',1,8000,'station structure, berths, power and control'),
                 ('compressor and cold head',pod_count,22,'cryocooler hardware'),
                 ('drive and line',pod_count,11,'drive electronics and plumbing'),
                 ('folded photovoltaic patch',pod_count,13,'solar laminate and support'),
                 ('rejection surface',pod_count,9,'radiator and heat transport')]
        close(sum(n*w for _,n,w,_ in station),port['orbital_station_t']*1000,'station modules')
        for name,n,kg,mtl in station:
            dry.append(leaf('logistics',f'sortie {i} support',name,n,kg,mtl,'logistics/notes/cad_spec.md',unit='assembly'))
        drykey=f'mercury_sortie_{i}_dry';book.article(drykey,dry)
        wet=port['wet_storage_t']
        for mat in ('hydrogen','oxygen','MMH','MON-3'):
            loaded=sum(r['total_mass_kg'] for r in fuels if r['material']==mat)
            fuels.append(fluid('fluid-delivery loss',mat,loaded*port['delivery_loss_t']/wet,src))
        for mat,frac in l['earth_to_moon']['pilot']['fluid_split'].items():
            fuels.append(fluid('Earth pad',mat,port['ground_prop_t']*1000*frac,src))
        fuelkey=f'mercury_sortie_{i}_fluids'
        add_fluid_article(fuelkey,fuels)
        items={drykey:1,'log_workcell':1,'log_frame':1}
        all_items.update(items)
        launch_roles['Mercury dry cargo flights']+=port['dry_launches']
        launch_roles['Mercury propellant flights']+=port['propellant_launches']
        book.case(f'mercury_sortie_{i}','Independent Mercury workshop and support through landing, including Earth pad fluids',
                  {**items,fuelkey:1},departure=trip['departure'],surface_net_kg=trip['net_t']*1000,
                  launches=port['launches'],injected_wet_kg=trip['LEO_t']*1000)
    for place in ('near','inner'):
        near=place=='near'
        plan=next(x for x in l['near_Earth']['records'] if x['service_life_yr']==10) if near else l['inner_lane']['10']
        gen='log_near_gen' if near else 'log_inner_gen'
        items={gen:1,'log_host':1,'log_pack':1,'log_service':1}
        parts=[]
        spares=[]
        for key,raw,interval in [(gen,v['near_Earth_generator' if near else 'generator'],'exchange_interval_yr'),
                                 ('log_host',v['ARCH_host_parts'],'replacement_yr')]:
            for part,row in zip(raw,book.catalog[key]):
                mult=9//part.get(interval,20)
                if mult:
                    s=dict(row,assembly='spares / '+row['assembly'],count=row['count']*mult,
                           total_mass_kg=row['total_mass_kg']*mult)
                    if s['production_energy_MJ'] is not None:s['production_energy_MJ']*=mult
                    spares.append(s)
        expected_sp=plan['spares_kg' if near else 'spares_each_kg']
        rest=expected_sp-sum(s['total_mass_kg'] for s in spares)
        if near and abs(rest-108)<1e-7:
            spares.append(leaf('logistics','service spares','eclipse battery replacement',3,36,'flight battery and control',
                              'logistics/calcs/services.py#demo'))
        elif rest>1e-7:
            spares.append(leaf('logistics','service spares','other booked replacement allocation',1,rest,
                               'supplemental battery / service hardware',LOG,unit='lot'))
        key='flight_spares_'+place;book.article(key,spares,expected_sp);items[key]=1
        if near:
            qty=1;gas=plan['extra_gas_kg'];wet=plan['packed_kg']
        else:
            qty=plan['stacks'];gas=plan['transfer']['flight_gas_kg'];wet=plan['dispatch_each_kg']
            items['log_electric_pod']=1
        prop=place+'_extra_xenon'
        book.article(prop,[fluid(place+' flight','xenon',gas,LOG)])
        items[prop]=1;fluid_only[prop]+=qty
        accounted=sum(r['total_mass_kg']*n for k,n in items.items() for r in book.catalog[k])
        residual=wet-accounted
        if residual>1e-7:
            if near and abs(residual-114)<1e-7:
                parts.extend([leaf('logistics','near flight','reboost head, tank shell and processor',1,78,'bought propulsion kit',
                                   'logistics/calcs/services.py#demo',unit='assembly'),
                              leaf('logistics','near flight','eclipse battery',1,36,'flight battery and control',
                                   'logistics/calcs/services.py#demo')])
            else:
                parts.append(leaf('logistics',place+' flight','additional flight support allocation',1,residual,
                              'pack, propulsion or power accessories, lot basis',LOG,unit='lot'))
            key='flight_support_'+place
            book.article(key,parts);items[key]=1
        elif residual < -1e-7:
            raise ValueError(f'{place} loaded mass mismatch: {residual}')
        manifest={k:n*qty for k,n in items.items()}
        all_items.update(manifest)
        launch_roles['Falcon 9 near-Earth flight' if near else 'Falcon Heavy inner-lane flight']+=1
        bundle=book.case('logistics_'+place,'LOG ten-year flight configuration, Earth-built cargo and carried spares',
                         manifest,accepted_kg=0,expected_input_GWh=plan['expected_total_input_GWh'])
        close(bundle['total_mass_kg'],qty*wet,place)
    for where,raw in [('surface','surface_assets'),('orbit','orbit_assets')]:
        port=l['mercury_to_ring']['port']
        key='optional_mercury_export_'+where
        book.article(key,[leaf('logistics','optional '+where+' terminal',n,1,kg,'terminal equipment, composition unpublished',
                               LOG+'#mercury_to_ring/port',unit='assembly') for n,kg in port[raw]],port[where+'_t']*1000)
        book.case(key,'Separate export terminal option; no qualified outbound cargo',{key:1})
    exporter=l['mercury_to_ring']['surface_chemical_exporter']
    term=l['mercury_to_ring']['port']['orbit_terminal_first_launch']
    for key,stage in [('optional_mercury_exporter',exporter),('optional_orbit_terminal_launcher',term)]:
        rows=stage_rows(stage,key,LOG+'#mercury_to_ring',ratio)
        # Optional all-purchased carrier and propellant; accepted local oxygen is zero.
        book.article(key,rows,1000*(stage['stage_dry_t']+stage['prop_t']))
        book.case(key,'Single optional chemical stage, payload carried separately',
                  {key:1},downstream_payload_kg=stage['downstream_t']*1000)
    lift=l['moon_to_mercury']
    lunar_rows=[]
    for name in ('lunar_ascent_to_common_orbit','lunar_return_to_common_LEO'):
        stage=lift[name]
        for r in stage_rows(stage,name,LOG+'#moon_to_mercury',ratio):
            if r['count_unit']=='fill lot':
                r['source_body_mass_fraction']={'Moon':1}
            lunar_rows.append(r)
    book.article('lunar_origin_freight_hardware',lunar_rows)
    book.case('lunar_detour','Alternative lunar ascent and return transfer for one shipment; water feed is upstream of propellant',
              {'lunar_origin_freight_hardware':1},raw_lunar_water_kg=lift['water_t']*1000,
              lunar_processing_MWh=lift['surface_processing_MWh'],qualified_kg=0)
    book.case('campaign_fluids','Dated campaign separate flight and pad fluid lots; wet generators contain additional xenon',
              dict(fluid_only),xenon_procurement_t=l['gas_procurement']['scheduled_ring_procurement_t'])
    # Events do not determine the number of distinct airframes when a provider reuses a ship.
    provider=[]
    for role,flights in launch_roles.items():
        known_hull=earth_params['ship_dry_t']*1000 if role=='lunar recipients' else None
        provider.append(dict(role=role,flight_events=flights,distinct_procured_count=None,
                             unit_dry_mass_kg=known_hull,origin='Earth',operator='launch provider',
                             total_procured_kg=None,production_energy_MJ=None,
                             source='logistics/notes/cad_spec.md and logistics/params.yaml'))
    case=book.case('dated_program','LOG central phases, purchased first-fill hardware and fluids; lower bound on procurement',
                   dict(all_items),launch_roles=dict(launch_roles),provider_fleet=provider,total_launches=l['campaign_launches'],
                   lunar_unassigned_landed_allowance_kg=allowance,unitemized_expansion_payload_kg=expansion,
                   provider_mass_proxies=dict(lunar_recipient_unit_dry_kg=earth_params['ship_dry_t']*1000,
                                             earth_pad_kerolox_upper_bound_kg=l.get('totals',{}).get('Earth_pad_kerolox_upper_bound_t',0)*1000),
                   exclusions=['Provider fleet dry manufacture and reuse counts','Falcon 9 and Heavy pad propellant (LOG publishes gross-mass energy proxy)',
                               'unallocated lunar cargo and operating replenishment',
                               'Mercury factory experiment and its hypothetical import contract','loss-recovery flights beyond scheduled manifest'])
    close(sum(launch_roles.values()),l['campaign_launches'],'allocated launch events')
    # Cargo budget sensitivity isolates unsplit, potentially unfilled allowance from the physical inventory.
    budget='lunar_unassigned_freight_capacity'
    book.article(budget,[leaf('moon','unallocated payload budget',name,1,kg,'unassigned cargo capacity',
                             LOG+'#earth_to_moon',unit='budget lot') for name,kg in
                             [('pilot growth allowance',allowance),('expansion allowance',expansion)]])
    book.case('dated_program_full_cargo_envelope','Procurement sensitivity if both lunar allowances are filled with Earth hardware; composition unknown',
              {**all_items,budget:1})
    return case
