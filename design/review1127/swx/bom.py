"""Cross-foot all article extensions and CSV scenarios. Compare lunar outputs across owners."""
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from common import SWARM, INPUTS, data, save


def close(x,y,label):
    if not math.isclose(x,y,rel_tol=5e-10,abs_tol=1e-5):
        raise ValueError((label,x,y))


def audit():
    b=data('bom/out/bom.json')
    catalog=b['article_catalog']
    counts=Counter()
    for name,lines in catalog.items():
        for p in lines:
            m=p['count']*p['unit_mass_kg']
            close(m,p['total_mass_kg'],name)
            close(sum(p['material_mass_fractions'].values()),1,name)
            close(sum(p['source_body_mass_fraction'].values()),1,name)
            if p['production_MJ_per_kg'] is not None:
                close(m*p['production_MJ_per_kg'],p['production_energy_MJ'],name)
            counts['catalog_lines']+=1
    raw=(SWARM/'bom/out/bom.csv').read_bytes()
    INPUTS['bom/out/bom.csv']=hashlib.sha256(raw).hexdigest()
    totals=defaultdict(Counter)
    unpriced=defaultdict(list)
    rows=Counter()
    elements=defaultdict(Counter)
    origins=defaultdict(Counter)
    unresolved=defaultdict(Counter)
    body_elements=defaultdict(Counter)
    for r in csv.DictReader(raw.decode().splitlines()):
        kind=r['row_kind']
        rows[kind]+=1
        name=r['scenario']
        t=totals[name]
        if kind!='weighed line':
            if kind=='unpriced hardware':unpriced[name].append(r['part'])
            continue
        m=float(r['total_mass_kg'])
        close(int(r['count'])*float(r['unit_mass_kg']),m,name)
        close(m,float(r['reference_total_mass_kg']),name)
        close(float(r['qualified_today_total_mass_kg']),0,name)
        t['mass']+=m
        src,el,unk,cross=[json.loads(r[k]) for k in ('source_body_kg','elements_kg','unresolved_material_kg','elements_by_source_body_kg')]
        close(sum(src.values()),m,name)
        close(sum(el.values())+sum(unk.values()),m,name)
        check_el=Counter()
        for body,values in cross.items():
            check_el.update(values)
            body_elements[name].update({(body,el):v for el,v in values.items()})
            if sum(values.values())>src[body]+max(1e-5,m*1e-10):raise ValueError((name,body))
        for key in set(check_el)|set(el):close(check_el[key],el.get(key,0),key)
        origins[name].update(src)
        elements[name].update(el)
        unresolved[name].update(unk)
        if r['production_energy_MJ']:t['MJ']+=float(r['production_energy_MJ'])
        else:t['unknown_energy_mass']+=m
    for name,v in b['scenarios'].items():
        t=totals[name]
        expected=v['reference']
        for field,key in [('mass','total_mass_kg'),('MJ','known_production_energy_MJ'),('unknown_energy_mass','unknown_production_energy_mass_kg')]:
            close(t[field],expected[key],name)
        for checked,key in [(origins,'mass_by_source_body_kg'),(elements,'element_kg'),(unresolved,'unresolved_material_kg')]:
            for symbol in set(checked[name])|set(expected[key]):close(checked[name][symbol],expected[key].get(symbol,0),name)
        cross=expected['element_by_source_body_kg']
        for (body,symbol),value in body_elements[name].items():close(value,cross[body][symbol],name)
        article_mass=sum(n*sum(line['count']*line['unit_mass_kg'] for line in catalog[a]) for a,n in expected['article_counts'].items())
        close(article_mass,t['mass'],name)
    names=['one_current_grade_generator','one_industrial_generator','one_earth_pilot','regional_active_pair','moon_pilot','moon_phase_3','mercury_regional_district_with_port','capture_1e-06']
    summaries={k:dict(mass_kg=totals[k]['mass'],source_kg=origins[k],unresolved_kg=sum(unresolved[k].values()),resolved_elements_kg=elements[k],unknown_energy_mass_kg=totals[k]['unknown_energy_mass']) for k in names}
    loc=data('collector/out/industrial_localization.json')['reference']
    req=loc['mercury_materials_by_mass_kg']
    recovery={'Al':.65,'Si':.6,'Mg':.6,'Fe':.7,'O':.55}
    grades={'Al':.06,'Si':.25,'Mg':.13,'Fe':.018,'O':.42}
    def feeds(grade,yield_):
        return {k:req[k]/(recovery[k]*g*yield_) for k,g in grade.items()}
    limits={}
    for al,yield_ in [(.06,.82),(.071,.82),(.062,.65),(.03,.65)]:
        limits[f'Al={al},shop={yield_}']=feeds(dict(grades,Al=al),yield_)
    industrial=data('moon/out/industrial.json')
    deviations={}
    for name,v in industrial['phases'].items():
        expected=v['reference_design']
        products=expected['product_before_freight_kg_yr']
        mass=totals['moon_'+name+'_annual_products']['mass']
        hourly=industrial['process_per_campus']
        # Each iron atom is assigned to distinct fractions 15% in FeSi, 72% cast, 13% reject.
        fe=sum(hourly[k]['Fe'] for k in ['mre_reduced_metal_content_kg_h','carbothermal_reduced_metal_content_kg_h'])
        calc=.72*fe*expected['process_hours_per_campus_yr']*expected['campuses']
        close(sum(products.values())-mass,calc,name)
        deviations[name]=dict(BOM_kg=mass,process_output_kg=sum(products.values()),missing_iron_kg=calc)
    reserves={'Ag':610000000,'Li':37000000000,'Cu':980000000000,'Ni':140000000000}
    reserve_ratio={k:body_elements['capture_1e-06']['Earth',k]/v for k,v in reserves.items()}
    return dict(article_schedules=len(catalog),catalog_lines=counts['catalog_lines'],scenario_count=len(totals),rows=rows,
                unpriced_rows_by_scenario=unpriced,scenarios=summaries,ore_per_generator_kg=limits,
                earth_reserve_ratio_generator_only=reserve_ratio,lunar_cross_owner_differences=deviations,
                audit='All internally priced mass, chemistry, source, and known energy extensions passed. Boundary rows have no inferred value.')

if __name__=='__main__':save('bom.json',audit())
