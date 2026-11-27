"""Build the whole-project BOM from the completed R3 owner handoffs."""
import argparse
import hashlib
import json
import os
import tempfile
from collections import Counter
from pathlib import Path
from zipfile import ZipFile

from ledger import BOM, ROOT, OWNERS, ELEMENTS, BODIES, C, Ledger, close, snapshot
from assessment import scarcity
from r3_parts import GEN, LOC, HOST, MOON, MERC, PART, CAL, ENG, flight, lunar, lunar_annual, mercury
from r3_cases import transfers, capture, engine
from sync_r3 import markers
from r3_report import csv_text, report
from verify import verify


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def inputs():
    data={}; hashes={}
    for owner in OWNERS:
        base=ROOT/owner
        for p in sorted([*(base/'out').glob('*.json'),*(base/'notes').glob('*.md'),base/'params.yaml']):
            key=str(p.relative_to(ROOT));raw=p.read_bytes()
            hashes[key]=digest(raw)
            if p.suffix=='.json':
                data[key]=json.loads(raw)
    service='massdriver/out/massdriver.json'
    if (ROOT/service).is_file():
        raw=(ROOT/service).read_bytes();hashes[service]=digest(raw);data[service]=json.loads(raw)
    for key in (GEN,LOC,MOON,MERC,CAL,ENG):
        if data[key]['revision']!='r3':raise ValueError('Expected R3 handoff at '+key)
    return data,hashes


def inherited(b,hashes):
    with ZipFile(BOM/'inputs/round2-release.zip') as z:
        old=json.loads(z.read('out/bom.json'))
    for k in ('logistics/out/logistics.json','logistics/out/vehicle_bom.json','beaming/out/beaming.json','collector/out/element.json'):
        if hashes[k]!=old['input_sha256'][k]:
            raise ValueError('Carried R2 handoff has changed: '+k)
    for key,c in old['scenarios'].items():
        if key.startswith('capture_') or key=='one_industrial_generator':continue
        for art in c['article_counts']:
            b.catalog.setdefault(art,old['article_catalog'][art])
        # Preserve all procurement and operator-fleet qualifications of the old release.
        recorded=b.case(key,c['description'],c['article_counts'],basis='R2 retained configuration')
        for field,v in c.items():recorded.setdefault(field,v)
        close(recorded['total_mass_kg'],c['total_mass_kg'],key)
    return old


def zero_case():
    scratch=Ledger()
    return scratch.case('accepted','Accepted project inventory or flows',{})


def run(preview=False):
    sizes=markers()
    if not preview and not all(sizes.values()):raise SystemExit('R3 publisher completion markers pending: '+str(sizes))
    d,h=inputs();b=Ledger();old=inherited(b,h)
    flight(b,d);lunar(b,d);lunar_annual(b,d);mercury(b,d);transfers(b,d)
    milestones=capture(b,d);eng=engine(b,d)
    open_lunar=[dict(subsystem='logistics',assembly='Lunar freight service',part=part,count=None,unit_mass_kg=None,
                     source_body='unassigned',source=MOON) for part in ('Departure service hardware','Orbit-matching and intercept hardware')]
    for phase,v in d[MOON]['phases'].items():
        case=b.case('moon_'+phase+'_freight_system','End-to-end departure and receipt system, including weighed depot',
                    {'moon_depot':v['reference_design']['campuses']},unpriced_hardware=open_lunar,full_procurement_kg=None)
    for x in milestones:
        b.cases[x['scenario']+'_project_first_fill']['unpriced_hardware']=open_lunar
    for name in ('dated_program','dated_program_full_cargo_envelope'):
        op=b.cases['dated_program']['provider_fleet']
        b.cases[name]['unpriced_hardware']=[dict(subsystem='logistics',assembly='Provider fleet',part=r['role'],
             count=r['distinct_procured_count'],unit_mass_kg=r['unit_dry_mass_kg'],source_body=r['origin'],source=r['source']) for r in op]
        b.cases[name]['full_procurement_kg']=None
    legacy,_=snapshot()
    risk=scarcity(b,old['industrial_process'],legacy)
    risk['body_qualification']['unassigned']='External non-Earth regional supplier, or unspecified engine-owner source. No body or reserve assumed.'
    risk['by_case']={k:{'qualified_today':[],'reference':rows} for k,rows in risk['by_case'].items()}
    ref=d[MERC]['reference'];cal=d[CAL];loc=d[LOC]
    # Check the exact versions consumed by cross-subsystem calculations.
    stale=[]
    for path in (GEN,LOC,MERC,CAL,ENG):
        for field in ('input_sha256','input_sha256_r3','parent_sha256'):
            p=d[path].get(field,{})
            if isinstance(p,dict):
                for upstream,expected in p.items():
                    if upstream in h and h[upstream]!=expected:
                        stale.append({'consumer':path,'supplier':upstream,'pinned':expected,'current':h[upstream]})
    syncfile=BOM/'out/synchronization_r3.json'
    sync=json.loads(syncfile.read_bytes())
    q=zero_case()
    paired={k:{**v,'qualified_today':q,'reference':v} for k,v in b.cases.items()}
    for rows in b.catalog.values():
        for row in rows:
            row['qualified_today']={'count':0,'total_mass_kg':0,'production_energy_MJ':0}
            row['reference']={k:row[k] for k in ('count','unit_mass_kg','total_mass_kg','production_energy_MJ')}
    g=d[GEN];m=d[MOON]
    def compare(accepted,design):return {'qualified_today':accepted,'reference':design}
    def gen(name):
        v=b.cases[name]
        return {**{k:g[k] for k in ('product','baseline_PV','P_electric_W','P_beamed_W','P_named_load_W')},
                'mass_kg':v['total_mass_kg'],'materials_by_mass_kg':{**v['element_kg'],**v['unresolved_material_kg']},
                **compare({'accepted_units':0,'installed_mass_kg':0,'delivered_W':0},v)}
    issues=[
        'COL assigns precision inserts to Earth. MERC regional economics assume a non-Earth supplier with no named body or contract. The generator-only schedule follows COL. Regional installed pairs and dispatches move that same lot into unassigned. The all-local factory is a separate sourcing alternative.',
        'LOG retains the R2 inner-lane xenon article and its 521-flight dated campaign. Neither the Mg generator nor the industrial Moon and Mercury freight services have a replacement signed manifest. Operator flight events and unique procured hulls are separate quantities.',
        'The lunar surface budget includes mass margin. The freight depot is separate, and the launcher and orbit-matching equipment require independent hardware budgets. An accepted depot tonne is distinct from a tonne tendered at the surface.',
        'MERC milestone counts use unobscured aperture. ARCH applies shadow and cap geometry. An unconstrained date for an aperture count does not establish the first-sunlight capture date. Neither bounded branch reaches even the first milestone.',
        'The passive engine has zero external power demand. The withdrawn Alfvén case quotes basal power, while the test article quotes incident optical power. The external receiver, heads, generator floors and local science alternative have different procurement boundaries.',
        'The R2 packing standard and a localized customer shipment differ in load and rack count. MERC prices fresh packaging, transfer stage and a separate Mg cruise charge for each departure. Generator stationkeeping Mg remains aboard.',
        'MERC purchase codes marked P identify purchased assemblies. Their composition stays unassayed. P in a collector chemistry recipe denotes phosphorus.',
    ]
    for x in stale:issues.append('Version pin differs: '+x['consumer']+' read an earlier '+x['supplier']+'.')
    doc=dict(revision='r3',sync={'status':'complete' if all(sizes.values()) else 'preview','marker_bytes':sizes,
             'observations':sync['observations']},input_sha256=h,
             round2_release_sha256=digest((BOM/'inputs/round2-release.zip').read_bytes()),
             conventions={'legacy_flat_fields':'Scenario mass and count fields at the top level mirror the reference column. Qualified means installed/accepted project assets. Reference covers hypothetical hardware, shipments and service flows in their named boundaries.',
                        'unassigned':'Supplier body unspecified. Never allocated to an asteroid or to Earth by default.',
                        'energy':'MJ of estimated production, before transport and use unless tagged. Null means unpriced, with the priced subtotal and uncovered kg retained.',
                        'inventory':'Scenarios are alternatives or overlapping boundaries and must never be summed.'},
             one_collector={**gen('one_industrial_generator'),'reference_propellant_kg':loc['reference']['propellant_kg']},current_grade_collector=gen('one_current_grade_generator'),
             pilot_collector={**old['pilot_collector'],**compare(q,b.cases['one_earth_pilot'])},
             article_catalog=b.catalog,scenarios=paired,milestones=[x['scenario'] for x in milestones],
             capture_milestones=milestones,industrial_process=compare({'accepted_units':0,'actual_throughput_kg_yr':0},loc['manufacturing']),
             moon_phases={k:compare(v['qualified_today'],v['reference_design']) for k,v in m['phases'].items()},
             mercury=compare(d[MERC]['qualified_today'],{k:ref[k] for k in ('article','terminal','selected_doubling_years',
                  'critical_grade_screen','supplier_rate_screen','conditional_calendar_summary','as_published_Earth_components','customer_energy')}),
             capture_calendar={k:cal[k] for k in ('definition','epoch_assumption','annual','samples','peak','reference_end_state_dates','unbounded_sensitivities','first_active_year')},
             engine_interface=eng,scarcity=risk,interface_mismatches=issues,stale_peer_pins=stale)
    md=d.get('massdriver/out/massdriver.json')
    if md:
        doc['freight_service']=compare({'moon_received_kg_yr':md['moon']['qualified_receipts_kg_yr'],'mercury_surface_to_lane_t':md['mercury']['qualified_surface_to_lane_t']},{
            'launcher_installed_mass_kg':md['launcher_installed_mass_kg'],'orbital_capture_hardware_kg':md['orbital_capture_hardware_kg'],
            'moon':{k:md['moon'][k] for k in ('surface_tender_kg_yr','received_reference_kg_yr','departure_bus_MWh_yr','depot_power_MWh_yr','warehouse_mass_kg')},
            'mercury':{k:md['mercury'][k] for k in ('annual_gross_kg','bus_GWh_yr','ground_heat_GWh_yr','service_capital_allowance_kg','annual_thermal_shortfall_t_at_350K')},
            'boundary':'MDRIVE service audit; existing MERC support groups and MOON receiving depot already appear in the bill.'})
    with tempfile.TemporaryDirectory(dir=BOM) as tmp:
        stage=Path(tmp)
        (stage/'bom.csv').write_text(csv_text(b))
        doc['checks']=verify(doc,stage/'bom.csv',d)
        (stage/'bom.json').write_text(json.dumps(doc,ensure_ascii=False,allow_nan=False,indent=2)+'\n')
        (stage/'BOM.md').write_text(report(doc))
        if not preview:
            if inputs()[1]!=h:raise RuntimeError('A supplier changed during verification. Rebuild with latest inputs.')
            for name in ('bom.csv','bom.json','BOM.md'):
                os.replace(stage/name,(BOM if name=='BOM.md' else BOM/'out')/name)
    print(doc['sync']['status'],doc['checks'])


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--preview',action='store_true',help='Test staged artifacts without publishing')
    run(ap.parse_args().preview)
