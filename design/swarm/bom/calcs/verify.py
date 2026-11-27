"""Independently extend published scenario lines and check owner interface quantities with Pint."""
import csv
import hashlib
import json
import math
from collections import Counter,defaultdict
from decimal import Decimal,ROUND_CEILING
from ledger import BOM,ROOT,C,Q_,BODIES,ELEMENTS,close
from r3_parts import GEN,LOC,MOON,MERC,CAL,ENG,HOST


def verify(doc,csv_path,d):
    cases=doc['scenarios'];mass=Counter();prices=Counter();unknown=Counter()
    body=defaultdict(Counter);els=defaultdict(Counter);residual=defaultdict(Counter);paired=defaultdict(Counter);counts=Counter();lines=0
    with csv_path.open(newline='') as f:
        for row in csv.DictReader(f):
            key=row['scenario'];lines+=1;counts[key]+=1
            for k,v in row.items():
                if k.startswith('reference_'):assert v==row[k.removeprefix('reference_')]
                if k.startswith('qualified_today_'):assert v in ('0','{}')
            if row['row_kind']=='unpriced hardware':
                assert row['total_mass_kg']==row['count']==row['production_energy_MJ']==''
                assert any(x['part']==row['part'] for x in cases[key]['reference']['unpriced_hardware'])
                continue
            m=float(row['total_mass_kg']);mass[key]+=m
            if row['unit_mass_kg']:close(int(row['count'])*float(row['unit_mass_kg']),m,row['part'])
            if row['production_energy_MJ']:prices[key]+=float(row['production_energy_MJ'])
            else:unknown[key]+=m
            body[key].update(json.loads(row['source_body_kg']));els[key].update(json.loads(row['elements_kg']))
            residual[key].update(json.loads(row['unresolved_material_kg']))
            for b,atoms in json.loads(row['elements_by_source_body_kg']).items():
                paired[(key,b)].update(atoms)
    assert counts.keys()==cases.keys()
    def compare_map(a,b,key):
        for s in a.keys()|b.keys():close(a.get(s,0),b.get(s,0),f'{key}: {s}')
    for key,case in cases.items():
        ref=case['reference'];q=case['qualified_today']
        assert q['total_mass_kg']==q['known_production_energy_MJ']==q['production_energy_MJ']==0
        assert not q['article_counts'] and all(v==0 for v in q['mass_by_source_body_kg'].values())
        close(mass[key],ref['total_mass_kg'],key)
        close(prices[key],ref['known_production_energy_MJ'],key);close(unknown[key],ref['unknown_production_energy_mass_kg'],key)
        compare_map(body[key],ref['mass_by_source_body_kg'],key);compare_map(els[key],ref['element_kg'],key)
        compare_map(residual[key],ref['unresolved_material_kg'],key)
        close(sum(els[key].values())+sum(residual[key].values()),mass[key],key)
        assert set(els[key])<=ELEMENTS
        atom_sums=Counter()
        for b in BODIES:
            atom_sums.update(paired[key,b]);compare_map(paired[key,b],ref['element_by_source_body_kg'][b],key)
        compare_map(atom_sums,els[key],key)
    loc=d[LOC]['reference'];s=cases['one_industrial_generator']
    close(s['total_mass_kg'],loc['mass_kg'],'reference wet mass')
    close(s['mass_by_source_body_kg']['Earth'],loc['earth_import_kg'],'reference imported kg')
    for name,lots in [('earth','Earth'),('mercury','Mercury')]:
        compare_map(s['element_by_source_body_kg'][lots],
                    {k:v for k,v in loc[name+'_materials_by_mass_kg'].items() if k in ELEMENTS},name)
    assert s['element_kg'].get('Xe',0)==0
    close(s['known_production_energy_MJ'],d[LOC]['manufacturing']['reference_estimate']['aggregate_proxy_MJ'],'COL fabrication MJ')
    ref=d[MERC]['reference']
    for mode,dist in ref['selected_districts'].items():
        close(cases['mercury_'+mode+'_district']['total_mass_kg'],dist['district_kg'],mode)
        close(cases['mercury_'+mode+'_district']['production_energy_MJ'],dist['factory_MJ_per_copy'],mode)
    pair=cases['regional_active_pair']
    owner=ref['customer_energy']['regional']['manifest_by_service_age'][0]['article']
    close(pair['mass_by_source_body_kg']['Mercury'],owner['local_kg'],'regional pair local kg')
    close(pair['mass_by_source_body_kg']['unassigned'],owner['regional_kg'],'regional pair bought kg')
    terminal=ref['terminal']
    close(terminal['operating_bus_MW']*ref['reference_parameters']['terminal_to_heat_fraction'],
          terminal['operating_heat_MW'],'Mercury operating heat')
    close((Q_(terminal['annual_cargo_kg'],'kg')*Q_(terminal['terminal_price_MJ_kg'],'MJ/kg')).to('MWh').magnitude,
          terminal['annual_bus_MWh'],'Mercury terminal electricity')
    if 'massdriver/out/massdriver.json' in d:
        audit=d['massdriver/out/massdriver.json'];moon=audit['moon']
        close(moon['cargo_kinetic_MWh_yr']+moon['ancillary_kinetic_MWh_yr']+moon['conversion_heat_MWh_yr'],
              moon['departure_bus_MWh_yr'],'lunar transport electricity and heat')
    for phase,v in d[MOON]['phases'].items():
        r=v['reference_design'];f=r['freight']
        close(f['reference_received_kg_yr']+f['unreceived_or_rejected_kg_yr'],f['surface_tender_kg_yr'],'lunar transfer closure')
        assert v['qualified_today']['delivered_freight_kg_yr']==0
        close(cases['moon_'+phase]['mass_by_source_body_kg']['Earth'],
              r['minimum_imported_hardware_kg_if_local_substitution_succeeds'],'lunar sourcing')
        close(cases['moon_'+phase+'_all_import']['mass_by_source_body_kg']['Earth'],
              r['surface_installed_hardware_kg'],'lunar all-import startup')

    minimum={}
    for x in doc['capture_milestones']:
        f=x['fraction'];n=x['reference']['active_pairs_required']
        solar=Decimal(str(C.L_sun.to('W').magnitude));incident=Decimal(str(d[GEN]['P_sun_intercepted_W']))
        exact=int((solar*Decimal(str(f))/incident).to_integral_value(rounding=ROUND_CEILING))
        assert n>=exact and n-exact<=math.ulp(float(n))
        minimum[str(f)]={'decimal_minimum':exact,'additional_units_in_owner_count':n-exact}
        close((Q_(s['total_mass_kg'],'kg')*n/C.mercury_mass).to('').magnitude,x['reference']['generator_fraction_Mercury'],'mass fraction')
        assert x['qualified_today']['operational_year'] is None
        assert x['reference']['bounded_year'] is None
    link=d[ENG]['v3_optional_research_link']
    close(cases['engine_v3_source_floor']['total_mass_kg'],link['minimum_source_mass_kg'],'source mass floor')
    assert link['operational_date'] is None
    close((Q_(link['average_incident_W'],'W')*Q_(8766,'hour')).to('kWh').magnitude,link['annual_incident_kWh'],'research illumination')
    for row in d[CAL]['annual']:
        assert all(v==0 for v in row['qualified_today'].values())
    return dict(scenarios=len(cases),articles=len(doc['article_catalog']),csv_part_or_boundary_rows=lines,
                decimal_generator_count_check=minimum,calendar_year_rows=len(d[CAL]['annual']),
                passed=['count × unit mass','scenario, body and elemental closure','source-specific chemistry',
                  'production energy and unpriced mass','zero qualified inventory, flows and dispatch','generator and district masses',
                  'regional customer material balance','factory energy','freight electricity and heat balances','lunar freight loss balance','Pint engine energy and planetary mass fractions'])


if __name__=='__main__':
    obj=json.loads((BOM/'out/bom.json').read_bytes())
    for key,val in obj['input_sha256'].items():
        assert hashlib.sha256((ROOT/key).read_bytes()).hexdigest()==val,key
    d={k:json.loads((ROOT/k).read_bytes()) for k in (GEN,LOC,MOON,MERC,CAL,ENG,HOST)}
    if 'massdriver/out/massdriver.json' in obj['input_sha256']:
        d['massdriver/out/massdriver.json']=json.loads((ROOT/'massdriver/out/massdriver.json').read_bytes())
    result=verify(obj,BOM/'out/bom.csv',d)
    assert result==obj['checks']
    print('Verified',result)
