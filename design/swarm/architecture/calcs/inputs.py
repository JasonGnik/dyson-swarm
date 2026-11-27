"""Read-only subsystem and v3 inputs. Run python -B from any directory."""
import json
import sys
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parents[1]
SWARM = HERE.parent
DESIGN = SWARM.parent
sys.path.insert(0, str(SWARM / 'calcs'))
sys.path.insert(0, str(DESIGN / 'sim'))
from swarm_common import C, Q_, save_json

def read(path):
    return json.loads(path.read_text())

def yml(path):
    return yaml.safe_load(path.read_text())

A = yml(HERE / 'params.yaml')
P = yml(DESIGN / 'params.yaml')
L = C.L_sun.to('W').m
AU = C.AU.to('m').m
GM = C.GM_sun.to('m^3/s^2').m
C0 = C.c.to('m/s').m
YEAR = Q_(1, 'year').to('s').m
COL = read(SWARM / 'collector/out/element.json')
BEAM = read(SWARM / 'beaming/out/transmitter_spec.json')
B = yml(SWARM / 'beaming/params.yaml')
CAP = read(DESIGN / 'sim/out/statite_cap_v3.json')
ENG = read(DESIGN / 'calcs/out/02_engine.json')
MERC = read(SWARM / 'mercury/out/mercury.json')
def publish(name, data):
    dest = HERE / 'out' / (name + '.json')
    tmp = dest.with_suffix('.part')
    save_json(tmp, data)
    tmp.replace(dest)
