"""Current Moon design inputs. All numeric dimensions are metres unless specified."""
import hashlib,json,re,sys
from pathlib import Path

BASE=Path(__file__).resolve().parent
MOON=BASE.parent
sys.path.insert(0,str(MOON.parent/'calcs'))
from swarm_common import Q_,load_params,save_json
P=load_params(MOON/'params.yaml')
def read(k):return json.loads((MOON/'out'/(k+'.json')).read_text())
IND=read('industrial')
PILOT=read('parts')
PARTS={r['part']:r for r in PILOT['parts']}
ROWS=IND['parts_per_campus']
DEPOT=IND['depot_parts_per_campus']
PHASE=IND['phases']
FIELD=read('field')['layouts']['split']['mast_EN_and_height_above_datum_m']
TOWERS=[(x,y,z-FIELD[0][2]) for x,y,z in FIELD]
SPEC=(MOON/'notes/cad_spec.md').read_text()
def numbers(s):return tuple(float(x) for x in re.findall(r'[-+]?\d+(?:\.\d+)?',s.replace('−','-')))
def dims(p):return numbers(PARTS[p]['dimensions_m'])
def stated(pattern):
    m=re.search(pattern,SPEC)
    if not m:raise ValueError(pattern)
    return tuple(float(i.replace('−','-')) for i in m.groups())
def court(feature):
    line=next(s for s in SPEC.splitlines() if s.startswith('| '+feature+' |'))
    return numbers(line.split('|')[2])
CENTERS={k:court(t) for k,t in [('ore','Ore inlet and sorting'),('mre','Direct electrolysis'),('retort','Carbothermal and FFC'),('al','Alumina and Al refining'),('si','Silicon and clean fab'),('glass','Glass and machine shop'),('power','Power protection and storage'),('gas','O₂ buffer and service'),('freight','Receiving yard for surface cargo'),('heat','Heat-rejection courts'),('pad','Landing/service area')]}
WELL=stated(r'rectangular liquid well ([\d.]+) × ([\d.]+) × ([\d.]+) m')
PLATE=stated(r'A ([\d.]+) m wide × ([\d.]+) m immersed-height electrode')
ZPLATE=stated(r'plate bottoms ([\d.]+) m above floor and tops ([\d.]+) m high')
GAP=stated(r'Face-to-face liquid path ([\d.]+) mm')[0]/1000
def hashes():
    files=[MOON/'params.yaml',MOON/'notes/cad_spec.md',MOON/'notes/design.md',*sorted((MOON/'out').glob('*.json')),MOON.parent/'massdriver/notes/cad_spec.md',MOON.parent/'massdriver/out/massdriver.json']
    return {str(f.relative_to(MOON.parent)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
def validate():
    assert P['revision']==IND['revision']==read('moon')['revision']=='r3'
    pilot=sum(p['kg_total'] for p in PARTS.values())
    campus=sum(p['kg_each']*p['per_campus'] for p in ROWS)
    for phase in PHASE.values():
        ref=phase['reference_design']
        assert Q_(pilot+campus*ref['campuses'],'kg')==Q_(ref['surface_installed_hardware_kg'],'kg')
        assert phase['qualified_today']['commissioned_surface_hardware_kg']==0
    assert pilot+PILOT['mass_margin_kg']==PILOT['landed_budget_kg']
    assert len(TOWERS)==P['power']['pv_wings']
    assert abs(ZPLATE[1]-ZPLATE[0]-PLATE[1])<1e-8 and GAP<WELL[1] and PLATE[0]<WELL[0]
    calc=IND['nominal_year_per_campus']
    assert abs(calc['bus_residual_kWh'])<.01
    assert all(a>b for a,b in zip(PHASE['phase_2']['reference_design']['warm_and_cold_rejection_limit_kW'],calc['thermal_peaks_kW']))
