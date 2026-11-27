"""R2 inputs. Extra dimensions in geometry.py are ILLUSTRATIVE concept detail, not sized by calcs."""
from pathlib import Path
import math, json, re, hashlib
import yaml
HERE=Path(__file__).resolve().parent
LOG=HERE.parent
ROOT=LOG.parent
WORK=HERE/'.work/r2'
EXPORT=HERE/'exports'
WORK.mkdir(exist_ok=True,parents=True)
def load(p):return json.loads(Path(p).read_text())
FILES=[LOG/'params.yaml',LOG/'notes/cad_spec.md',LOG/'notes/design.md',*sorted((LOG/'out').glob('*.json')),ROOT/'collector/round2/out/industrial_generator.json',LOG/'calcs/de440s_knots.npz']
def hashes():return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in FILES}
SPEC=FILES[1].read_text()
P=yaml.safe_load(FILES[0].read_text())
D,B,WINS,MAN=[load(LOG/'out'/f'{n}.json') for n in ('logistics','vehicle_bom','mission_windows','seed_manifest')]
assert all(x['revision']=='r2' for x in (D,B,WINS,MAN,load(LOG/'out/source_access.json')))
assert len({x['generation'] for x in (D,B,WINS,MAN)})==1
S=D['mercury_sorties'][0]
SOL=next(x for x in WINS['solved_arrivals'] if x['departure']==S['departure'] and x['route']=='EVMe')
TRAJ=next(x for x in WINS['lambert_records'] if x['departure']==S['departure'] and x['route']=='EVMe')
STAGES=list(reversed(SOL['stages_from_payload']))+[B['parking_lander']]
INNER=D['inner_lane']['10']; HAND=D['handling']; CARGO=D['cargo_fit']
def nums(s):return tuple(map(float,re.findall(r'\d+(?:\.\d+)?',s)))
def spec(pattern,s=SPEC):
    m=re.search(pattern,s)
    if not m:raise ValueError(pattern)
    return tuple(map(float,m.groups()))
ROWS={r['name']:r for name in ('SEP_module','landed_frame_kit','paired_load_service','useful_workshop','ARCH_host_parts') for r in B[name]}
def dim(n):
    r=ROWS[n];return nums(r.get('dimensions_m',r.get('dimensions','')))
def count(n):return ROWS[n]['count']
SHIP_H,SHIP_D,BOOST_H=spec(r'Reference upper ([\d.]+) m long × ([\d.]+) m OD, Super Heavy ([\d.]+) m')
HY_D,=spec(r'Use ([\d.]+) m OD for the hydrogen')
OX_D,HY_ID=spec(r'diameters are about ([\d.]+) and ([\d.]+) m')
HY_L,=spec(r'Use ([\d.]+) m tandem length')
ST_D,ST_L=spec(r'Allow ([\d.]+) m OD per sphere × ([\d.]+) m')
HY_P,ST_P=spec(r'on a ([\d.]+) m or ([\d.]+) m hexagonal pitch')
ST_ED,ST_EH=spec(r'about Ø([\d.]+) × ([\d.]+) m')
HY_ED,HY_EH=spec(r'approximately Ø([\d.]+) × ([\d.]+) m')
LX,=spec(r'centers on approximately ([\d.]+) m radius')
FLOOR,=spec(r'Floor height target ([\d.]+) m')
WING_W,WING_L=spec(r'four ([\d.]+) × ([\d.]+) m wings')
HUMAN=1.75
STATUS='UNVERIFIED concept CAD - swarm v2 (r2)'
PAL = {
    'alloy':('b9c9cc',.76,.30), 'dark':('344951',.72,.35),
    'carbon':('30424c',.38,.38), 'gold':('cf9654',.67,.32),
    'foil':('efd195',.73,.27), 'cell':('2e4b83',.46,.30),
    'pvtrace':('9aacc9',.55,.29), 'silver':('d9e3e7',.68,.24),
    'thermal':('dbe6e8',.32,.39), 'copper':('b97044',.74,.33),
    'fuel':('b79564',.60,.31), 'oxid':('94acb7',.63,.32),
    'grid':('617780',.57,.31), 'white':('e2ddd0',.26,.44),
    'blue':('597980',.48,.44),'amber':('c57942',.36,.39),
    'rubber':('262d35',.11,.66),'glass':('25444e',.48,.16)
}
BEAM=load(ROOT/'beaming/out/beaming.json')
FILES.append(ROOT/'beaming/out/beaming.json')
FEEDER=BEAM['feeder']['length_m']

COL_R2=load(ROOT/'collector/round2/out/industrial_generator.json')
assert COL_R2['revision']==BEAM['revision']=='r2'
assert math.isclose(4*WING_W*WING_L,COL_R2['area_m2'])
