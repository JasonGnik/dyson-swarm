"""Retessellate the capture head and rail station at print resolution."""
import sys
from pathlib import Path
import numpy as np
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'cad'))
from exchange import decode
from OCP.BRepTools import BRepTools
_,solids,groups=decode(base/'exports/edge_link.step')
# The joined pair contains the two trusses. The parked tool comes from its native recipe.
from service_node import station
from core import Group
parts={}
def cad(obj):
    if isinstance(obj,Group):
        for inst in obj.children.values():cad(inst.obj)
    else:parts[obj.name]=obj.solid
station_model=station()
cad(station_model)
parts.update(solids)
g=groups['Compliant capture head']
pose={tag:m for tag,_,m in g}
import json
doc=json.loads((base/'.work/runB/engine_detail.json').read_text())
meshes={}
for n in doc['nodes'][121:280]:
    if 'mesh' not in n:continue
    name=n['extras']['definition']
    if name not in parts or name in meshes:continue
    if name.startswith(('Catenary','Shielded','Lattice','Splayed','Tapered','Five metre','Pickup head tension','Twin-lip')):continue
    print(name,flush=True)
    shape=parts[name];BRepTools.Clean_s(shape.wrapped)
    v,t=shape.tessellate(.04,.10)
    v=np.array([tuple(x) for x in v])*.001;t=np.asarray(t)
    # STEP coordinates are millimetres. Preserve the native placements in metres.
    meshes[name]=(v,t)
def collect(group,xf,key):
    for inst in group.children.values():
        mat=xf@inst.xf;tag=key+'/'+inst.label
        if isinstance(inst.obj,Group):yield from collect(inst.obj,mat,tag)
        else:yield tag,inst.obj.name,mat
bundle={}
for key,name,m in collect(station_model,np.eye(4),'detail'):
    if name not in meshes:continue
    m=m.copy();m[:3,3]*=.001;bundle['pose '+key]=m
for tag,m in pose.items():
    m=m.copy();m[:3,3]*=.001;bundle['pose detail/'+tag]=m
for name,(v,t) in meshes.items():
    bundle['v '+name]=v;bundle['t '+name]=t
np.savez_compressed(base/'.work/runB/print.npz',**bundle)
