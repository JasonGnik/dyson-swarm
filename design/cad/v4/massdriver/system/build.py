"""Civil utility envelopes, dry-laid apron coupon and parked cart. STEP in mm, GLB in m."""
import json
import re
from collections import Counter
from functools import lru_cache
from pathlib import Path

import build123d as b

HERE = Path(__file__).resolve().parent
SYSTEM = HERE.parents[3]/'swarm/massdriver/accelerator/system'
data = json.loads((SYSTEM/'out/accelerator_system.json').read_text())['mercury']
apron = json.loads((SYSTEM/'notes/apron.json').read_text())
selected = next(d for d in data['first_site_designs'] if d['groups_per_branch']==data['selected_groups_per_branch'])
parts = {r['part']:r for r in selected['rows']}
# CAD envelopes use the BLK1 component outer sizes, in m. Spacings and positions are MD2 assumptions.
import csv
with (SYSTEM.parents[1]/'out/blk1_terminal_parts.csv').open() as f:
    dims = {r['component']:tuple(map(float,re.findall(r'\d+(?:\.\d+)?',r['dimensions_m'])[:3])) for r in csv.DictReader(f)}
PANEL, PUMP, BUS, BAY, CART, STORE, DUCT = (next(k for k in parts if k.startswith(prefix))
        for prefix in ['shielded','pump','bus','covered','cargo handling','return','utility'])
APRON = 'Exterior ceramic standing area'
TILE = 'Removable ceramic paver'
dims[APRON]=(apron['tiles_across']*apron['tile_pitch_m'],apron['tiles_deep']*apron['tile_pitch_m'],apron['thickness_m'])
side=apron['tile_pitch_m']-apron['joint_m']
dims[TILE]=(side,side,apron['thickness_m'])
rgb={PANEL:(.29,.64,.68),PUMP:(.20,.34,.41),BUS:(.95,.60,.26),BAY:(.84,.86,.84),CART:(.92,.56,.24),
     STORE:(.54,.65,.70),DUCT:(.44,.53,.59),APRON:(.59,.42,.32),TILE:(.59,.42,.32)}
items=[]
positions=[]


@lru_cache(None)
def envelope(name):
    obj=b.Box(*(1000*v for v in dims[name]),align=(b.Align.CENTER,b.Align.CENTER,b.Align.MIN))
    obj.color=b.Color(*rgb[name])
    return obj


def put(name,x,y,z=0,angle=0):
    obj=envelope(name).moved(b.Location((1000*x,1000*y,1000*z),(0,0,angle)))
    obj.label=f'{name} {len(items)+1}'
    items.append(obj)
    positions.append(dict(part=name,center_xy_m=[x,y],base_z_m=z,yaw_deg=angle))


def save(name, description, accounting):
    model=b.Compound(label=name,children=items)
    assert b.export_step(model,HERE/f'{name}.step',write_pcurves=False)
    assert b.export_gltf(model,HERE/f'{name}.glb',binary=True)
    counts=Counter(r['part'] for r in positions)
    bom=dict(name=name,description=description,accounting=accounting,part_counts=counts,
        dimensions_m={k:dims[k] for k in counts},bounds_mm=list(model.bounding_box().size),placements=positions[:])
    (HERE/f'{name}_bom.json').write_text(json.dumps(bom,indent=2)+'\n')
    items.clear()
    positions.clear()
    return counts


def site():
    for branch in range(2):
        x0=branch*86
        for g in range(selected['groups_per_branch']):
            y0=g*54
            for ix in range(5):
                for iy in range(4):
                    put(PANEL,x0+ix*11.5,y0+iy*11.5)
            for j in range(4):
                put(PUMP,x0+j*13,y0+42)
        for j in range(2):
            # Broadside apron kept entirely outside each covered bay.
            x=x0+j*30
            put(BAY,x,-27)
            put(APRON,x,-18)
            put(STORE,x,-43)
            for k in [-1,1]:
                put(CART,x+4*k,-10)
                put(BUS,x+4*k,-52)
        for j in range(4):
            put(DUCT,x0+55,-25+51*j,0,90)
    counts = save('mercury_service_site','Two civil utility branches, three radiator groups per branch. Dry exterior aprons shown as extent solids; all other shapes are equipment envelopes.',
        dict(utility_rows=selected['rows'], exterior_aprons_t=data['dated_capital']['apron_t'],deduplication='Aprons are within the residual. Coupon and cart detail views are subsets.'))
    assert all(counts[r['part']]==r['count'] for r in selected['rows'])
    assert counts[APRON]==apron['aprons']


if __name__=='__main__':
    site()
    for i in range(4):
        for j in range(3):
            put(TILE,i*apron['tile_pitch_m'],j*apron['tile_pitch_m'])
    save('apron_section','Four by three tile pavement sample. Twelve tiles are a subset of the four exterior aprons.',
         dict(mass_kg=12*data['dated_capital']['tile_kg'],stock='concept geometric mass at assumed density'))
    put(CART,0,0)
    save('parked_handling_cart','Stationary cargo and metrology cart clearance envelope, one of eight units in the site.',
         dict(mass_kg=parts[CART]['kg']/parts[CART]['count'],stock='existing owner allowance'))
