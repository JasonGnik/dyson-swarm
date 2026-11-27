"""ILLUSTRATIVE concept detail, not sized by calcs.

All relative placements, fastener patterns, section profiles, routing, finishes
and display offsets in the CAD sources are illustrative unless read from BEAM.
Coordinates are metres. Numerical package dimensions come from the handoff.
"""
from pathlib import Path
import hashlib
import json
import re
import sys

HERE = Path(__file__).resolve().parent
SUB = HERE.parent
sys.path.insert(0, str(SUB.parent / 'calcs'))
from swarm_common import load_params, Q_, save_json

FILES = [SUB/'params.yaml', SUB/'out/transmitter_spec.json', SUB/'out/beaming.json',
         SUB/'notes/cad_spec.md', SUB/'notes/design.md']
P = load_params(FILES[0])
T, N = [json.loads(p.read_text()) for p in FILES[1:3]]
SPEC = FILES[3].read_text()
CHECKS=json.loads((SUB/'out/verification.json').read_text())
FILES.extend([SUB/'out/verification.json',SUB/'out/network.png'])
assert T['revision']==N['revision']==CHECKS['revision']=='r2'
HARD=N['receiver_and_optional_source_BOM']
BAYS=HARD['bays']
BAY_NAMES={r[0] for r in P['round2']['bay']['parts']}
RECEIVERS={}
for kind,bay in BAYS.items():
    tile_count=round((bay['side_m']/P['receivers']['tile_side_m'])**2)
    tile_rows=[{k:r[k] for k in ('name','material','dimensions_m','unit_kg')} | {'count':r['count']//tile_count}
               for r in bay['parts'] if r['name'] not in BAY_NAMES]
    assert all(r['count']%tile_count==0 for r in bay['parts'] if r['name'] not in BAY_NAMES)
    RECEIVERS[kind]={'tile_parts':tile_rows,'unit_tile_mass_kg':sum(r['count']*r['unit_kg'] for r in tile_rows)}
EXPORT = HERE/'exports'
SPACING = .035
SKIN_MAG = 20
# Display proxy for segmented ribs and cabinet finishes (sRGB, metallic, roughness).
PALETTE = {
    'glass': ('a5ced2', .09, .16),
    'mirror': ('9fb8c7', .94, .16), 'aluminum': ('b7c5cd', .68, .33),
    'carbon': ('33494e', .48, .35), 'black': ('343e48', .62, .34),
    'titanium': ('798896', .75, .29), 'gold': ('c48f49', .72, .32),
    'white': ('d6e1df', .31, .37), 'copper': ('ca824a', .72, .27),
    'supply': ('348d9f', .55, .28), 'return': ('bb6547', .55, .28),
    'pv': ('28445e', .56, .25), 'cell': ('31577b', .55, .22),
    'cell2': ('3e6284', .57, .26), 'dielectric': ('7e492d', .4, .38),
    'ceramic': ('d2c5aa', .2, .36), 'ground': ('797772', .08, .78),
}
def digest():
    return {str(p.relative_to(SUB)):hashlib.sha256(p.read_bytes()).hexdigest() for p in FILES}

def dims(row):
    return tuple(float(n) for n in re.findall(r'\d+(?:\.\d+)?',row['dimensions_m']))

def rowmap(rows):
    return {r['name']:r for r in rows}

def spec_count(pattern):
    match = re.search(pattern, SPEC)
    if not match:
        raise ValueError(f'CAD spec changed: {pattern}')
    return int(match.group(1))

def spec_values(pattern):
    match=re.search(pattern,SPEC)
    if not match:raise ValueError(pattern)
    return tuple(map(float,match.groups()))
DIES=int(spec_values(r'Its (\d+) × (\d+) active patches')[0])**2
PATCH=spec_values(r'active patches measure ([\d.]+) × ([\d.]+) mm')
EPI,=spec_values(r'Model ([\d.]+) µm of')
GAAS,=spec_values(r'and a ([\d.]+) µm GaAs')
DIE_MM=(*PATCH,(EPI+GAAS)/1000)
RF_PACKAGES=int(spec_values(r'tile contains (\d+) receiving paths')[0])//rowmap(RECEIVERS['rf_space']['tile_parts'])['patterned receive and rectifier card']['count']
POLE_PITCH,=spec_values(r'([\d.]+) m center spacing')
TRAVEL,=spec_values(r'Show ([\d.]+) m sliding travel')
def nested_rows(optical):
    def row(name,material,size,n,mass):
        return dict(name=name,material=material,dimensions_m=' x '.join(f'{v:.9f}' for v in size),count=n,unit_kg=mass/n)
    planar=P['receivers']['tile_side_m']/4
    sheet=(planar,planar)
    if optical:
        epi,gaas=spec_values(r'layers weigh ([\d.]+) and ([\d.]+) kg')
        cm,ct,km,kt=spec_values(r'Allocate ([\d.]+) kg to a ([\d.]+) mm silica cover, ([\d.]+) kg to a ([\d.]+) mm composite carrier')
        total=rowmap(RECEIVERS['optical_space']['tile_parts'])['PV submodule']['unit_kg']
        patches=tuple(n/1000 for n in PATCH)
        return [row('GaAs carrier patch','GaAs',(*patches,GAAS*1e-6),DIES,gaas),
                row('InGaAs film','InGaAs',(*patches,EPI*1e-6),DIES,epi),
                row('cover','silica',(*sheet,ct/1000),1,cm),row('carrier','composite',(*sheet,kt/1000),1,km),
                row('edge contacts and seal','metallization and encapsulant',sheet,1,total-epi-gaas-cm-km)]
    th,core,cu,metal=spec_values(r'a ([\d.]+) mm polyimide core \(([\d.]+) kg\), patterned Cu within ([\d.]+) µm per face \(([\d.]+) kg combined')
    a,b,c,m=spec_values(r'packages of ([\d.]+) × ([\d.]+) × ([\d.]+) mm \(([\d.]+) kg total')
    bond,=spec_values(r'encapsulation and connector \(([\d.]+) kg\)')
    return [row('core','polyimide',(*sheet,th/1000),1,core),row('patterned copper','Cu',(*sheet,cu*1e-6),2,metal),
            row('receiving package','encapsulated die',(a/1000,b/1000,c/1000),RF_PACKAGES,m),
            row('edge connector and bond','encapsulant and metallization',sheet,1,bond)]
