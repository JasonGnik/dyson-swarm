"""ILLUSTRATIVE concept detail, not sized by calcs. Lengths in metres.
Loaded envelopes/counts/masses and rack placements are owned by LOG.
Offsets, frame sections, fasteners, surface pattern and stowage are artwork allocations.
"""
import hashlib
import json
import math
import re
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
LOG = HERE.parent
ROOT = LOG.parent
EXPORT = HERE/'exports'
WORK = HERE/'.work'
FILES = [LOG/'params.yaml', LOG/'notes/cad_spec.md', LOG/'notes/design.md',
         *sorted((LOG/'out').glob('*.json')), ROOT/'collector/out/element.json', ROOT/'collector/notes/cad_spec.md']
def hashes():
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in FILES}
def load(path):
    return json.loads(path.read_text())

SPEC = FILES[1].read_text()
P = yaml.safe_load(FILES[0].read_text())
BOM = load(LOG/'out/vehicle_bom.json')
ROWS = {r['part']: r for r in BOM['parts']}
FLIGHT = load(LOG/'out/logistics.json')
M = FLIGHT['moon_to_mercury']
RACK = load(LOG/'out/seed_manifest.json')['racks'][0]
COL = load(ROOT/'collector/out/element.json')
def dims(part):
    return [float(n) for n in re.findall(r'\d+(?:\.\d+)?', ROWS[part]['envelope_m'])]
def count(part):
    return ROWS[part]['count']
def spec_values(pattern):
    match = re.search(pattern, SPEC)
    if not match:
        raise ValueError(f'LOG drawing convention changed: {pattern}')
    return tuple(map(float, match.groups()))
SHIP_H,SHIP_D,BOOST_H = spec_values(r'Reference upper stage ([\d.]+) m high, ([\d.]+) m diameter on ([\d.]+) m')
MAST,SPAN,CHORD = spec_values(r'at least ([\d.]+) m long, giving an approximately ([\d.]+) × ([\d.]+) m')
FOOT, = spec_values(r'([\d.]+) m deployed foot circle')
THRUST_OD, = spec_values(r'aft thrust frame approximately ([\d.]+) m')
W,L,T = dims('Photovoltaic wing')
N = count('Photovoltaic wing')//2
ROOT_X = (SPAN-2*L)/2
PITCH = (CHORD-W)/(N-1)
RACK_DIMS = RACK['rack_clear_dims_m']
# axial stations in the cruise attitude. Engines face -Z; payload and Sun at +Z.
SPINE_D,SPINE_H = dims('Central spine and load rings')
XE_D=dims('Xenon tank')[0]
XE_RADIUS=SPINE_D/2+XE_D/2+.15
THRUST_Z = -0.55
LAND_Z = SPINE_H+2
TANK_D, = dims('Fuel tank')
OUTER_POST_RADIUS=2**.5*(TANK_D+.07)/2+TANK_D/2+.21
LO = LAND_Z+1.8+TANK_D/2
HI = LO+TANK_D+.16
DECK = HI+TANK_D/2+dims('Primary deck and cargo rails')[1]/2
PAY = DECK+dims('Primary deck and cargo rails')[1]/2+.10
TOP = PAY+RACK_DIMS[2]
HUMAN = 1.75 # assumed standing adult
# One illustrative bulk carrier contains a folded collector set. Fit remains open.
# Preserve the COL sealed terminal keep-outs. Arrange five layers on a 2 × 5
# pallet, with a third longitudinal lane allocated for folded structure/blankets.
pack_spec=(ROOT/'collector/notes/cad_spec.md').read_text()
TERMINAL=tuple(map(float,re.search(r'full ([\d.]+) × ([\d.]+) × ([\d.]+) m box',pack_spec).groups()))
TIER_COUNT=math.ceil(COL['transmitter_count']/10)
PACK_PITCH=(TERMINAL[0]+.20,TERMINAL[1]+.20,TERMINAL[2]+.18)
PACKAGE=(PACK_PITCH[0]*3,PACK_PITCH[1]*5,PACK_PITCH[2]*TIER_COUNT)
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
