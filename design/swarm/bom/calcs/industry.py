"""Trace flight and surface hardware to publisher part lists."""
from collections import Counter

from lunar_parts import expand
from ledger import P, close, leaf, normalized

IND = 'collector/out/industrial_generator.json'
PILOT = 'collector/out/element.json'
PACK = 'collector/out/assembly_details.json'
HOST = 'collector/out/hosts.json'
ARCH_HOST = 'architecture/out/service_host.json'
MERC = 'mercury/out/mercury.json'
MP = 'mercury/out/parts.json'
REP = 'mercury/out/replication.json'
LUNA = 'moon/out/moon.json'
LP = 'moon/out/parts.json'
BEAM = 'beaming/out/beaming.json'
TX = 'beaming/out/transmitter_spec.json'


def industrial_recipe(data):
    """Apply MERC's flight-grade eligibility screen to the industrial SKU, even if MERC priced the pilot."""
    generator=data[IND]
    params=data['mercury/params.yaml']
    recipes=data[PACK]['material_recipes']
    finished=Counter()
    for p in generator['parts']:
        if p['material'] in ('Al','glass'):
            for el, f in recipes[p['material']].items():
                finished[el]+=p['mass_kg']*(1-p['import_fraction'])*f
    gross={el:m/.85 for el,m in finished.items()}
    grade=params['feed_mass_fractions']
    recovery=params['recovery']
    feed=max(m/(grade[el]*recovery[el]) for el,m in gross.items())
    # MERC accounts for electrolytic Al only; the finished oxide glass retains its oxygen.
    from scipy.constants import physical_constants
    mol_e=1000*gross['Al']*3/26.9815
    charge=mol_e*physical_constants['Faraday constant'][0]/.70
    oxygen=mol_e*.031998/4
    material=sum(params['factory']['extract_and_purify_MJ_kg'][el]*m for el,m in gross.items())
    process=2.6*feed+max(material,charge*4.2/1e6)+75*sum(finished.values())+oxygen*.85*3
    return dict(local_finished_kg=dict(finished), feed_kg=feed, process_electric_MJ=process,
                purchase_kg=generator['mass_kg']-sum(finished.values()), gross_kg=gross,
                assumed_assay=grade, assumed_recovery=recovery,
                accepted_fraction=params['delivery']['landed_fraction'])


def flight(book,data):
    recipe=industrial_recipe(data)
    mats=data[PACK]['material_recipes']
    g=data[IND]
    rows=normalized(g['parts'],'collector','industrial wing',IND,recipes=mats)
    local_kg=sum(recipe['local_finished_kg'].values())
    for row,p in zip(rows,g['parts']):
        local=(1-p['import_fraction']) if p['material'] in ('Al','glass') else 0
        row['source_body_mass_fraction']={b:f for b,f in [('Earth',1-local),('Mercury',local)] if f}
        if local:
            rate=local*recipe['process_electric_MJ']/local_kg+(1-local)*P['purchased_hardware_MJ_kg']
            row.update(production_MJ_per_kg=rate,production_energy_MJ=rate*row['total_mass_kg'],
                       energy_basis='local share of MERC process electricity by finished kg; purchased share LOG 400 MJ/kg')
    book.article('industrial_generator',rows,g['mass_kg'])
    for key,src,entry,field in [('earth_pilot',PILOT,'parts','mass_kg'),('compute_host',HOST,'parts','host_increment_kg'),
                                ('shipping_racks',PACK,'packaging_parts','packaging_kg')]:
        book.article(key,normalized(data[src][entry],'collector',key,src,recipes=mats),data[src][field])
    book.article('interchangeable_host',normalized(data[ARCH_HOST]['parts'],'architecture','interchangeable host',ARCH_HOST),data[ARCH_HOST]['mass_kg'])
    book.case('one_industrial_generator','Mercury-built wet silicon generator at the flight boundary',{'industrial_generator':1})
    book.case('one_earth_pilot','Earth-built near-Earth wet flight generator',{'earth_pilot':1})
    book.case('earth_pilot_with_compute','Wired pilot with the COL co-located customer and its own short feeder',{'earth_pilot':1,'compute_host':1})
    return recipe


def lunar_glass_recipe(data):
    # Explicit sensitivity for locally produced glass only: bulk cation composition tracks the feed.
    from re import fullmatch
    weights={'Si':28.085,'Al':26.98154,'Fe':55.845,'Ti':47.867,'Ca':40.078,'Mg':24.305,'O':15.999}
    oxides=data['moon/calcs/r1_params.yaml']['processing']['oxide_fraction']
    out=Counter()
    for oxide,w in oxides.items():
        if oxide=='other':
            out['uncharacterized feed oxides']+=w
            continue
        symbol,n,no=fullmatch(r'([A-Z][a-z]?)([0-9]*)O([0-9]*)',oxide).groups()
        cation=weights[symbol]*int(n or 1)
        frac=cation/(cation+weights['O']*int(no or 1))
        out[symbol]+=w*frac
        out['O']+=w*(1-frac)
    return dict(out)


def moon(book,data):
    m,parts=data[LUNA],data[LP]
    rate=P['lunar_hardware_MJ_kg']
    for key,raw,src in [('moon_pilot',parts['parts'],LP),('moon_prospector',parts['prospector_parts'],LP),
                        ('moon_reference',data['moon/calcs/r1_parts.tsv'],'moon/calcs/r1_parts.tsv')]:
        rows=normalized(raw,'moon',key,src,rate=rate)
        book.article(key,expand(rows))
        book.case(key,key.replace('_',' ')+' first installation', {key:1})
    close(book.cases['moon_pilot']['total_mass_kg'],m['weighed_allocation_kg'],'MOON seed')
    close(book.cases['moon_reference']['total_mass_kg'],100000,'MOON comparator')
    stock={p['part']:p for p in parts['parts']}
    buyer=data['moon/out/balances.json']['annual_products']['local_buyer']
    life_counts=Counter()
    for phase in m['phases']:
        y=phase['start_year']
        rows=[]
        for name,kg in phase['recurring_imports_kg_yr'].items():
            if not kg:continue
            p=stock.get(name)
            each=p['kg_each'] if p else kg
            count=round(kg/each)
            close(count*each,kg,name)
            rows.append(leaf('moon',p['assembly'] if p else 'annual consumables',name,count,each,
                             p['material_or_contents'] if p else 'purchased research feed and wear',
                             LUNA+'#phases',mjkg=rate,energy_basis='MOON pilot trial',unit='piece' if p else 'lot'))
        for name,kg in phase['conditional_local_receipt_by_product_kg_yr'].items():
            if not kg:continue
            p=buyer[name]
            count=round(kg/p['unit_kg']);close(count*p['unit_kg'],kg,name)
            rows.append(leaf('moon','local replacement products',name,count,p['unit_kg'],p['candidate_material']+' stock',
                             LUNA+'#phases',body={'Moon':1},chem=lunar_glass_recipe(data) if p['candidate_material']=='glass' else None,
                             mjkg=rate,energy_basis='MOON 150 MJ/kg generic proxy on accepted local output'))
        key=f'moon_year_{y:02d}_flows'
        book.article(key,expand(rows))
        life_counts[key]=1
        book.case(key,'Incremental receipts during this operating year', {key:1}, **phase)
    book.case('moon_lifetime_procurement','One pilot installed plus 20 operating years of planned material receipts',
              {'moon_pilot':1,**life_counts}, landed_allowance_excluded_kg=parts['mass_margin_kg'])
    # Maximum all-eligible copy sensitivity is the same boundary used by the R2 district ranking.
    district=data['moon/out/trades.json']['daughter_closure']
    best=max(district,key=lambda p:sum(p['local_qualified_if_pass_kg'].values()))
    ref=data['moon/calcs/r1_parts.tsv']
    rows=[]
    for p in ref:
        n=best['whole_part_counts'].get(p['part'],0)
        mtl=p['material_or_contents']
        if p['part']=='Fixture ballast blanks' and 'glass' in best['ballast_design'].lower():
            mtl='glass ceramic'
        for count,body in [(n,'Moon'),(int(p['count'])-n,'Earth')]:
            if count:
                rows.append(leaf('moon',p['assembly'],p['part'],count,float(p['kg_each']),mtl,
                                 'moon/out/trades.json#daughter_closure + moon/calcs/r1_parts.tsv',
                                 body={body:1},chem=lunar_glass_recipe(data) if body=='Moon' and 'glass' in mtl.lower() else None,
                                 mjkg=rate,energy_basis='MOON design trial'))
    book.article('moon_reference_daughter',expand(rows),100000)
    book.case('moon_district','Eight-block design sensitivity with highest tested local share; no accepted daughter',
              {'moon_reference':1,'moon_reference_daughter':7},daughter_trade=best)


def mercury(book,data):
    parts,m=data[MP],data[MERC]
    central=data[REP]['central']
    start=central['startup_manifest']
    defer={p['sku']:p['deferred_stock_kg'] for p in start['deferred_local_stock']}
    local_rate=m['plant_recipe_per_100t']['process_electric_MJ']/sum(m['plant_recipe_per_100t']['local_finished_kg'].values())
    deferred_rate=start['startup_process_MJ']/start['local_finish_kg']
    founder,finish,daughter=[],[],[]
    for machine in parts['seed_hardware']:
        count=machine['count']
        close(sum(p['kg_per_machine'] for p in machine['children']),machine['each_kg'],machine['id'])
        for p in machine['children']:
            sku=p['sku'];asm=f"{machine['line']} / {machine['id']} {machine['name']}"
            mat='proprietary purchased assembly' if p['material']=='P' else p['material']
            name=sku+' '+p['name'];each=p['kg_per_machine'];kg=each*count
            src=MP+'#'+sku
            local='elemental_fractions' in p
            for group,per_machine,b,rate in [(founder,each-defer.get(sku,0)/count,'Earth',400),
                       (finish,defer.get(sku,0)/count,'Mercury',deferred_rate),
                       (daughter,each,'Mercury' if local else 'Earth',local_rate if local else 400)]:
                if per_machine>1e-10:
                    group.append(leaf('mercury',asm,name,count,per_machine,mat,src,body={b:1},
                                      chem=p.get('elemental_fractions'),mjkg=rate,dimensions=p['dimensions'],
                                      energy_basis='MERC process model prorated by local finished mass' if b=='Mercury' else 'LOG generic hardware trial',
                                      unit='component kit per machine' if per_machine==each else 'stock allocation per machine'))
    boot=[leaf('mercury','arrival boot rack',p['name'],1,p['mass_kg'],p['material'],MP+'#boot_rack',
               dimensions=p['envelope'],unit='assembly') for p in parts['boot_rack']['parts']]
    # The startup rack specifies 84 sealed 50 kg water cells. Shell mass is not separately published.
    for row in boot:
        if row['part']=='phase-change storage' and row['material'].startswith('84 sealed 50 kg'):
            row.update(count=84,unit_mass_kg=50,count_unit='sealed cell')
    book.article('mercury_boot',boot,start['landed_boot_kg'])
    book.article('mercury_shipped_machines',founder,start['initial_shipped_productive_hardware_kg'])
    book.article('mercury_deferred_stock',finish,start['local_finish_kg'])
    book.article('mercury_daughter',daughter,parts['total_productive_block_kg'])
    seed={'mercury_boot':1,'mercury_shipped_machines':1}
    book.case('mercury_seed_freight','Ten conditional industrial freight lots including the boot rack',seed,
              planned_racks=len(start['manifest']),qualified_receipts_kg=m['firm']['confirmed_import_kg'])
    founder_items={**seed,'mercury_deferred_stock':1}
    book.case('mercury_commissioned_founder','Productive founder plus retained startup rack',founder_items,
              local_sitework_kg_separate=start['local_civil_moved_kg'])
    book.case('mercury_one_daughter','One complete repeatable workshop, including bought precision hardware',
              {'mercury_daughter':1},ore_feed_kg=m['plant_recipe_per_100t']['feed_kg'])
    children=[p for p in central['genealogy'] if p['event'].startswith('accepted')]
    book.case('mercury_grown','Founder, retained boot rack and all accepted daughters in the central contract experiment',
              {**founder_items,'mercury_daughter':len(children)},conditional_genealogy=central['genealogy'],
              productive_mass_kg=parts['total_productive_block_kg']*(1+len(children)),
              civil_moved_kg_separate=start['local_civil_moved_kg']*(1+len(children)),
              wear_issued_kg_separate=sum(x['wear_issued_kg'] for x in central['annual']),
              conditional_campaign_processed_feed_kg=central['total_feed_kg'])
    book.case('mercury_firm','Confirmed industrial fleet',{},firm_factory_mass_kg=max(m['firm']['factory_mass_kg']))

    # Purchased spare and serial inventory is an independent procurement boundary.
    # Receipts include parts subsequently installed in daughters and sold as field wings.
    lookup={}
    for machine in parts['seed_hardware']:
        for p in machine['children']:
            if p['material']=='P':
                lookup[p['sku']]=(machine['name'],p['name'],p['kg_per_machine'])
    for code,p in parts['wear_by_SKU'].items():
        lookup[code]=(p['machine'],p['kit'],p['unit_kg'])
    wing=next(a for a in parts['seed_hardware'] if a['name']=='Articulated PV wing')
    for code,part in [('PV-CONTACT','contact and dopant kit'),('PV-DRIVE','gimbal drive')]:
        component=next(c for c in wing['children'] if c['name']==part)
        lookup[code]=('surface power wing',part,component['kg_per_machine'])
    procured=[]
    for sku,stock in central['stock_balance_by_SKU'].items():
        line,name,kg=lookup[sku]
        number=stock['received']
        close(number,sum(stock[k] for k in ('issued','expired','remaining')),sku)
        if number:
            procured.append(leaf('mercury',line,sku+' '+name,number,kg,'purchased precision or wear kit',
                                 REP+'#central/stock_balance_by_SKU',unit='SKU'))
    book.article('mercury_growth_receipts',procured,sum(central['proposed_receipts_kg_by_year'].values()))
    book.case('mercury_growth_procurement','Seed freight plus all subsequent contract receipts; includes expired, installed and unissued stock',
              {**seed,'mercury_growth_receipts':1},receipts_by_year_kg=central['proposed_receipts_kg_by_year'])
    wing_rows=[]
    for p in wing['children']:
        purchased=p['material']=='P'
        wing_rows.append(leaf('mercury','surface preheater PV wing',p['name'],1,p['kg_per_machine'],
                       'purchased precision subassembly' if purchased else p['material'],MP+'#'+p['sku'],
                       body={'Earth':1} if purchased else {'Mercury':1},chem=p.get('elemental_fractions'),
                       mjkg=400 if purchased else local_rate,energy_basis='LOG purchase trial' if purchased else 'MERC daughter mean local-process intensity proxy'))
    book.article('surface_wing',wing_rows,wing['each_kg'])
    book.case('mercury_surface_wing_output','Cumulative accepted surface power wings in the conditional growth simulation',
              {'surface_wing':central['accepted_surface_wings']},stock_boundary='Cumulative output; wing retirement and downstream work are separate.')
    terminal=m['owned_freight_terminal']
    known=terminal['optional_LOX_works_kg']
    share=terminal['purchased_LOX_works_kg']/known
    # The owner allocates imports at the complete works boundary only.
    book.article('mercury_oxygen_works',[leaf('mercury','optional oxygen works',name,1,mass,mtl,
                 MERC+'#owned_freight_terminal/optional_parts',dimensions=dims,unit='assembly',
                 body={'Earth':share,'Mercury':1-share}) for name,mass,mtl,dims in terminal['optional_parts']],known)
    book.case('mercury_oxygen_works','Optional export oxygen works. Assembly origin prorated to published aggregate purchase split.',
              {'mercury_oxygen_works':1}, qualified_O2_kg=terminal['qualified_O2_kg'])
