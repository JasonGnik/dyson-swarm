"""Convert supplier schedules to physical articles with traceable source lots."""
from collections import Counter
from copy import deepcopy
from ledger import ELEMENTS, close, leaf

GEN='collector/out/industrial_generator.json'
LOC='collector/out/industrial_localization.json'
HOST='collector/out/hosts.json'
MOON='moon/out/industrial.json'
MERC='mercury/out/mercury.json'
PART='mercury/out/parts.json'
CAL='architecture/out/capture_calendar.json'
ENG='architecture/out/engine_interface.json'
UN='unassigned'


def lots(row, fractions):
    """Joint fractions of whole part mass, preserving the assay of each source lot."""
    joint={body:{el:value for el,value in stock.items() if value>1e-15}
           for body,stock in fractions.items() if sum(stock.values())>1e-15}
    sums=Counter()
    for stock in joint.values():
        sums.update(stock)
    close(sum(sums.values()),1,row['part'])
    for el in sums.keys()|row['material_mass_fractions'].keys():
        close(sums[el],row['material_mass_fractions'].get(el,0),row['part']+' '+el)
    row.update(material_fraction_by_source_body=joint,
               source_body_mass_fraction={b:sum(c.values()) for b,c in joint.items()})
    return row


def flight(b,d):
    g,loc=d[GEN],d[LOC]
    recipes=g['material_recipes']
    for key,parts,process,expected in [
            ('industrial_current_grade',g['parts'],'current_estimate',g['mass_kg']),
            ('industrial_generator',loc['reference']['parts'],'reference_estimate',loc['reference']['mass_kg'])]:
        energy=loc['manufacturing'][process]
        imp=sum(p.get('earth_kg',p['mass_kg']*(1-p['current_mercury_fraction'])) for p in parts)
        local_rate=(energy['aggregate_proxy_MJ']-energy['precision_import_MJ'])/(expected-imp)
        rows=[]
        for p in parts:
            chem=p['composition'];m=p['mass_kg']
            if 'earth_kg' in p:
                share=p['earth_kg']/m
                earth={s:share*f for s,f in recipes[p['import_stock']].items()}
            else:
                share=1-p['current_mercury_fraction']
                earth={s:share*f for s,f in chem.items()}
            local={s:max(0,f-earth.get(s,0)) for s,f in chem.items()}
            row=leaf('collector',p['subsystem'],p['name'],p['count'],p['unit_mass_kg'],p['material'],
                     LOC if 'earth_kg' in p else GEN,chem=chem,dimensions=p['dims'],
                     mjkg=share*energy['precision_import_MJ']/imp+(1-share)*local_rate,
                     energy_basis='COL process estimate allocated in proportion to local and imported mass within each production account')
            rows.append(lots(row,{'Mercury':local,'Earth':earth}))
        b.article(key,rows,expected)
        close(sum(r['production_energy_MJ'] for r in rows),energy['aggregate_proxy_MJ'],key)
    for key,template in [('one_industrial_generator','industrial_generator'),('one_current_grade_generator','industrial_current_grade')]:
        b.case(key,'One industrial generator, gross wet flight mass excluding compute host',{template:1})
    # MERC regionally sources specialty goods. The actual supplier body is unspecified.
    rows=[]
    for p in d[HOST]['parts']:
        mat=p['material'];chem=recipes[mat]
        loc_share={'Al':.95,'glass':.95,'silicon':.95,'steel':.70}.get(mat,0)
        local={s:(f*loc_share if s in ('Al','Si','Fe','O') else 0) for s,f in chem.items()}
        row=leaf('collector',p['subsystem'],p['name'],p['count'],p['unit_mass_kg'],mat,HOST,
                 chem=chem,dimensions=p['dims'])
        rows.append(lots(row,{'Mercury':local,UN:{s:f-local[s] for s,f in chem.items()}}))
    b.article('regional_compute_host',rows,d[HOST]['host_increment_kg'])


def lunar(b,d):
    l=d[MOON]
    for src,key in [('parts_per_campus','moon_campus'),('depot_parts_per_campus','moon_depot')]:
        rows=[]
        for p in l[src]:
            local=p['conditional_local_kg_each']/p['kg_each']
            stock={s:v/p['kg_each'] for s,v in p.get('local_allocation_kg_each',{}).items()}
            if local and not stock:stock={'unspecified lunar stock':local}
            close(sum(stock.values()),local,p['article'])
            chem=Counter(stock)
            chem['unassayed purchased assembly']+=1-local
            row=leaf('moon',p['system'],p['article'],p['per_campus'],p['kg_each'],p['materials'],MOON,
                     chem=dict(chem),dimensions=p['size_m'],mjkg=150,energy_basis='MOON pilot 150 MJ/kg hardware trial extrapolated to industrial works, ASSUMPTION')
            rows.append(lots(row,{'Moon':stock,'Earth':{'unassayed purchased assembly':1-local}}))
        b.article(key,rows,sum(p['mass_kg_per_campus'] for p in l[src]))
    founder=deepcopy(b.catalog['moon_campus'])
    for row in founder:
        row['source_body_mass_fraction']={'Earth':1}
        row['material_fraction_by_source_body']={'Earth':row['material_mass_fractions']}
    b.article('moon_campus_all_import',founder)
    for key,phase in l['phases'].items():
        r=phase['reference_design'];n=r['campuses']
        surface={'moon_campus':n,'moon_pilot':1}
        case=b.case('moon_'+key,'Mature eligible local substitutions and exactly one retained pilot',surface)
        close(case['total_mass_kg'],r['surface_installed_hardware_kg'],key)
        b.case('moon_'+key+'_all_import','All installed hardware supplied by Earth, including the retained pilot',
               {'moon_campus_all_import':n,'moon_pilot':1})
        if n>1:
            b.case('moon_'+key+'_one_imported_founder','First campus supplied by Earth, subsequent campuses use mature local parts',
                   {'moon_campus_all_import':1,'moon_campus':n-1,'moon_pilot':1})
        b.case('moon_'+key+'_depot','Separate post-rendezvous receiving depot',{'moon_depot':n})
        b.case('moon_'+key+'_surface_and_depot','Weighed surface and receiving-depot hardware',{**surface,'moon_depot':n})


def mercury(b,d):
    ref=d[MERC]['reference'];q=ref['reference_parameters']
    for mode,district in ref['selected_districts'].items():
        rows=[]
        external='Mercury' if mode=='all_local' else UN
        def add(assembly,name,n,each,mat,local,dim,chem=None):
            body=Counter({'Mercury':local});body[external]+=1-local
            row=leaf('mercury',assembly,name,n,each,mat,MERC,body=body,chem=chem,dimensions=dim,
                     mjkg=district['factory_MJ_per_copy']/district['district_kg'],
                     energy_basis='MERC factory energy per copy allocated by finished hardware mass')
            row['fabricable_in_district_fraction']=local
            rows.append(row)
        gains={x['sku']:x['share'] for x in district['new_local_SKUs']}
        for machine in d[PART]['seed_hardware']:
            for p in machine['children']:
                stock=p['material'];purchased=stock=='P'
                local=gains.get(p['sku'],0) if purchased else 1
                add(machine['id']+' '+machine['name'],p['sku']+' '+p['name'],
                    machine['count']*district['r2_cell_count'],p['kg_per_machine'],
                    'purchased machine component' if purchased else stock,local,p['dimensions'],
                    p.get('elemental_fractions',{'unassayed purchased assembly':1}))
        for p in district['support_parts']:
            add(p['function'],p['part'],district['additional_support_groups']*p['count_per_group'],p['each_kg'],
                p['material'],p['local_fraction'],p['dimensions'])
        for group,count,parts in [('industrial power park',district['power_park_count'],district['power_park_parts']),
                                  ('specialty works',1,district.get('clean_works_parts',[]))]:
            if count:
                for name,n,each,mat,dim,local in parts:
                    add(group,name,n*count,each,mat,local,dim)
        key='mercury_'+mode+'_district';b.article(key,rows,district['district_kg'])
        close(sum(r['total_mass_kg']*r['fabricable_in_district_fraction'] for r in rows),district['local_content_kg'],key)
        port='mercury_'+mode+'_port';kg=q['transport_capital_kg_per_district']
        body={'Mercury':1} if mode=='all_local' else {'Mercury':.70,UN:.30}
        b.article(port,[leaf('mercury','Surface freight service','Port capital allowance',1,kg,'unitemized capital',MERC,
                             body=body,mjkg=q['machine_MJ_kg'],energy_basis='MERC transport capital × machine MJ/kg')],kg)
        b.case(key,'One mature industrial district, excluding its separately funded freight port',{key:1})
        b.case(key+'_with_port','One mature industrial district and one purchased freight port',{key:1,port:1})


def lunar_annual(b,d):
    """Each flow scenario carries one surface/receipt boundary for one nominal year."""
    labels={'carbon_anodes':'C','carbothermal_methane':'methane','instrument_grade_O2':'O',
            'refined_6N_Si_after_fab':'Si','Al_equivalent_ingot':'Al','Fe_equivalent_in_cast_stock':'Fe','Ti_equivalent_in_sponge':'Ti'}
    for key,phase in d[MOON]['phases'].items():
        r=phase['reference_design']
        for group,source,body in [('makeup','imported_process_makeup_kg_yr','Earth'),
                                  ('waste','annual_waste_including_witness_kg','Moon'),
                                  ('products','product_before_freight_kg_yr','Moon')]:
            rows=[]
            for name,kg in r[source].items():
                mat=labels.get(name,name)
                # Wastes can contain imported reagents. Moon denotes finished product origin only.
                if group=='waste' or name=='PV_laminate':origin=UN
                else:origin=body
                part = 'Accepted cast stock (Fe equivalent)' if name == 'Fe_equivalent_in_cast_stock' else name
                row=leaf('moon','One year '+group,part,1,kg,mat,MOON,body={origin:1},unit='annual lot')
                if group!='makeup':
                    row.update(production_energy_MJ=None,production_MJ_per_kg=None,
                               energy_basis='Shared campus production energy; coproduct allocation unavailable')
                rows.append(row)
            art='moon_'+key+'_annual_'+group
            b.article(art,rows)
            b.case(art,'One year of '+group+'; products include reported metal equivalents. Shared plant energy and reject flows are separate.',{art:1})
