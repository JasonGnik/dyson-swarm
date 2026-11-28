"""Independent arithmetic and release regressions for the actual exported article."""
from collections import Counter
from functools import lru_cache
import math
import pytest
from gate import read, evaluate, glb, OUT
B=read('budget.json');A=read('assembly.json')
@lru_cache(None)
def inventory(name):
    if name in A['parts']:return Counter([name])
    result=Counter()
    for child in A['assemblies'][name]:result.update(inventory(child['definition']))
    return result
def test_product_tree_and_gauges():
    n=inventory(A['root'])
    assert n==Counter({k:v['count'] for k,v in A['parts'].items()})
    assert n['Diced solar cell']==n['Individual cover slip']==160000
    assert n['Compute package ceramic lid']==192*64
    assert n['Through spacer with shoulder']==192*4
    assert n['Captive deployment locking pin']==8
    assert A['parts']['Diced solar cell']['volume_mm3']==pytest.approx(60*60*.06)
    assert A['parts']['Individual cover slip']['volume_mm3']==pytest.approx(61*61*.05)
def test_mass_by_volume_and_fill():
    wet=sum(p['count']*p['volume_mm3']*p['density_kg_m3'] for p in A['parts'].values())/1e9
    assert wet==pytest.approx(B['mass']['wet_kg'])
    assert wet-B['mass']['dry_kg']==pytest.approx(80)
    assert abs(wet/B['mass']['drawing_kg']-1)<.03
    assert all(abs(v['difference_pct'])<3 for v in B['mass']['by_subsystem'].values())
@pytest.mark.parametrize('mode',['nominal','full_burn'])
def test_energy_at_every_meter_and_surface(mode):
    case=B[mode];p=case['power']
    assert p['cell_DC_W']-sum(p[k] for k in ['PV_string_loss_W','collector_cabling_W','MPPT_loss_W','wing_HV_loss_W'])==pytest.approx(p['bus_W'])
    assert p['bus_W']-sum(p[k] for k in ['hotel_W','pods_W','protected_feeder_W','endpoint_loss_W','leaf_distribution_W','POL_loss_W'])==pytest.approx(100000)
    assert sum(case['tile_W'])==pytest.approx(100000,abs=.01)
    for v in case['radiators']:
        assert v['net_radiated_W']==pytest.approx(v['generated_W']+v['absorbed_solar_W'],abs=1e-7)
    assert min(case['temperature_margins_K'].values())>5
    assert abs(case['whole_vehicle_radiative_residual_W'])<1e-4
def test_heater_and_delta_v():
    f=B['feed'];assert sum(f['terms'].values())==pytest.approx(f['hot_feed_W'])
    assert f['hot_feed_W']<f['available_heater_W']
    assert f['required_mg_s']<f['capacity_mg_s']
    p=B['propellant'];kg=max(B['mass']['wet_kg'],B['mass']['drawing_kg'])*1.18
    assert p['available_m_s']==pytest.approx(9.80665*1170*math.log(kg/(kg-72)))
    assert p['available_m_s']>p['required_m_s']
    assert p['available_m_s']<p['aged_reference_held_slot_m_s']
def test_cutaway_reassembles():
    poses=read('exploded_transforms.json');d=glb(OUT/'collector_v2.glb');node_ids={n['extras'].get('id') for n in d['nodes']}
    for pose in poses['poses']:
        for q in pose['offsets']:
            assert q['id'] in node_ids and len(q['delta_parent_m'])==3
def test_contacts_cover_all_paths():
    c=read('contacts.json');assert c['source']=='reopened STEP'
    assert not c['failed_pairs'] and not c['disconnected_components']
    assert all(0<=r[4]<=.5 for r in c['pairs'])
    assert sum(r[5] for r in c['pairs'] if r[3]=='tile support')==768
    assert sum(r[5] for r in c['pairs'] if r[3]=='positive vane lock')==16
@pytest.mark.parametrize('route',list(read('inspection_paths.json')['paths']))
def test_labels_resolve_to_installed_parts(route):
    for step in read('inspection_paths.json')['paths'][route]:
        n=A['root']
        for k in step['id'].split('/')[1:]:
            n=next(i['definition'] for i in A['assemblies'][n] if i['id']==k)
        assert n==step['part'] and n in A['parts']
def test_release_gate():
    report=evaluate()
    assert [k for k,r in report['collector_checks'].items() if not r['passed']]==[]
    assert report['visual_rubric']['score'] is None
