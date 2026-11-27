"""COL Round 2 source adapter. All bare depiction offsets, section gaps, edge radii,
fixture and display details in the CAD scripts are ILLUSTRATIVE concept detail,
not sized by calcs. Engineering dimensions below are read directly from COL.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

CAD = Path(__file__).resolve().parent
COL = CAD.parent
ROOT = COL.parent
sys.path.insert(0, str(ROOT / "calcs"))
from swarm_common import Q_, load_params

def read(path):
    return json.loads(path.read_text())

P = load_params(COL / "params.yaml")
E = read(COL / "out/element.json")
NEST = read(COL / "out/assembly_details.json")
I = read(COL / "out/industrial_generator.json")
H = read(COL / "out/hosts.json")
WIRE = read(COL / "out/wireless_host.json")
VERIFY = read(COL / "out/verification.json")
ARCH = load_params(ROOT / "architecture/params.yaml")
PART = {p["name"]: p for p in E["parts"] + I["parts"] + H["parts"] + WIRE["parts"] + NEST["packaging_parts"]}
def dims(name):
    return [float(n) for n in re.findall(r'[0-9]+(?:\.[0-9]+)?', PART[name]["dims"])]
def first(name,n=3):
    return dims(name)[:n]
def digest():
    paths = sorted((COL/'out').glob('*.json')) + [COL/'params.yaml',COL/'notes/cad_spec.md',COL/'notes/design.md',ROOT/'architecture/params.yaml']
    return {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}

# Datum-only dimensions are extracted from the designer's prose when absent in JSON.
spec = (COL/'notes/cad_spec.md').read_text()
def match(pattern):
    return tuple(map(float,re.search(pattern,spec).groups()))
XROOT,XTIP = match(r'Roots span from .x. = [0-9.]+ to ([0-9.]+) m. Wing tips lie at .x. = ([0-9.]+) m')
YMIN,YMAX = match(r'y = \+([0-9.]+)…\+([0-9.]+) m')
L,W = XTIP-XROOT,YMAX-YMIN
YC = (YMIN+YMAX)/2
PITCH = match(r'on ([0-9.]+) mm pitch')[0]/1000
HUB = first('Hub yoke and panel frames')
CELL = dims('Diced active cells')[0]/1000
CW,CL = first('Blanket carrier',2)
CANT = I['operating_point']['cant_deg']
RACK = NEST['external_envelope_each_m']
PERSON = 1.75
TRIAL_PITCH = next(v['trial_lane_pitch_m'] for v in ARCH.values() if isinstance(v,dict) and 'trial_lane_pitch_m' in v)
EXPORT = CAD/'exports'
# ILLUSTRATIVE concept detail, not sized by calcs. Includes all placement offsets, housing
# fillets, contact geometry, viewing gaps, internal routes, finishes and staging below.
# Colors use sRGB. Metallic and roughness values are display choices.
PALETTE = {
 "pv":("233c72",.50,.24), "rad":("cedce0",.52,.27), "trim":("c6a369",.70,.26),
 "carbon":("394854",.48,.38),"al":("9cabb4",.75,.28),"ti":("667787",.70,.25),
 "black":("25313b",.40,.35),"mli":("ba8b3d",.72,.30),"kapton":("c27b29",.47,.28),
 "port":("45677c",.76,.22),"blue":("448dac",.64,.26),"copper":("bc7756",.65,.25),
 "seal":("273538",.15,.62),"ceramic":("c0c9c7",.12,.40),"glass":("b7dedf",.38,.17),
 "bond":("aca9a1",.18,.39),"silver":("c3ced5",.83,.18),"oxide":("588b8c",.45,.29),
 "gainp":("885669",.50,.29),"gaas":("4b587e",.50,.28),"ingaas":("505f71",.55,.28),
 "buffer":("71627e",.48,.32),"nickel":("9da1ab",.81,.24),"pcb":("28786e",.38,.36),
 "suit":("e0ded1",.12,.46),"mark":("e59d55",.55,.28),"fluid":("4daab0",.19,.22)
}

def metres(name,count=3):
    """First dimensions on an all-mm line of the procurement schedule."""
    return tuple(value/1000 for value in first(name,count))

def count(name):
    return PART[name]['count']

# Names of schedule lines have stable meaning across the two generator variants.
TILES_PER_LEAF=count('Radiating tile faceplate')//2
LEAF_COLS,LEAF_ROWS=map(int,match(r'Each has ([0-9]+) × ([0-9]+) square tiles'))
assert LEAF_COLS*LEAF_ROWS==TILES_PER_LEAF
TILE_SIDE=first('Radiating tile faceplate',1)[0]
FIN_LENGTH,FIN_HEIGHT,FIN_GAUGE_MM=first('MPPT radiating fins')
BOARD_SIDE=first('Card SRAM local POL and board',1)[0]
BOOM_LEN,BOOM_OD_MM,BOOM_WALL_MM=first('Wing longitudinal tube segments')
BATTEN_L,BATTEN_OD_MM,BATTEN_WALL_MM=first('Deployable battens')
LEAF_ROOT=match(r'spans y = [+]([0-9.]+)…[+]([0-9.]+) m')[0]
SLEEVE_LEN,SLEEVE_OD,SLEEVE_WALL=metres('Keyed sleeve and captive pin')

CTRL=read(COL/'out/industrial_control.json')
LOCAL=read(COL/'out/industrial_localization.json')
VANE_CX=match(r'Centre them at x = ±([0-9.]+) m')[0]
VANE_Y=list(map(float,re.search(r'and y = −([0-9.]+), −([0-9.]+),',spec).groups()))
VANE_SIDE=first('Vane reflective foil',1)[0]
MAST=first('Axial telescoping pod mast')
