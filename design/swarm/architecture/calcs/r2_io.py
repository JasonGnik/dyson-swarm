"""Round 2 inputs, atomic exports and content digests."""
import hashlib
import json
import math
import sys
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parents[1]
SWARM = HERE.parent
DESIGN = SWARM.parent
sys.path.insert(0, str(SWARM/'calcs'))
from swarm_common import C, Q_, save_json
AU = C.AU.to('m').m
L = C.L_sun.to('W').m
GM = C.GM_sun.to('m^3/s^2').m
LIGHT = C.c.to('m/s').m
SIGMA = C.sigma_SB.to('W/m^2/K^4').m
YEAR = Q_(1,'yr').to('s').m
SOL = L/(4*math.pi*AU**2)
def read(path):
    return path and json.loads(path.read_text())
def put(name,data):
    tmp=HERE/'out'/f'{name}.part'
    save_json(tmp,dict(revision='r2',**data))
    tmp.replace(tmp.with_suffix('.json'))
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def peer(name):
    return read(SWARM/name)
def old(name):
    return read(HERE/'round1'/f'{name}.json')
def params():
    return yaml.safe_load((HERE/'params.yaml').read_text())['r2']
