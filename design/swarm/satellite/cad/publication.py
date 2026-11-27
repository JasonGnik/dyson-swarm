"""Assemble viewing meshes and six labelled plates, preserving model scale in native STEP."""
from pathlib import Path
from collections import defaultdict
from functools import lru_cache
import hashlib
import json
import numpy as np
import trimesh
from components import *
from build import color
from mesh import detail_exploded
from equipment import make as equipment
from photonics import two_cells
SCR=Path("/tmp/dyson_satcad")
NAMES=["deployed","exploded","section","mechanisms","optics","pv_detail"]
def hierarchy(root):
    yield root
    for o,_ in root.items:
        if isinstance(o,Group):yield from hierarchy(o)
def section_pod():
    # Through the head and can +Y side; subtract that halfspace from components that cross it.
    p=pod();g=Group("Section through the pod");cut=move(box(4000,2000,4000),(0,-1000,0))
    def walk(group,m):
        for d,l in group.items:
            q=m@l
            if isinstance(d,Group):walk(d,q);continue
            from build import location
            shape=cq.Shape.cast(d.body.wrapped.Moved(location(q)))
            bb=shape.BoundingBox()
            if bb.ymax<=0:continue
            if bb.ymin<0:shape=shape.cut(cut)
            if shape.Volume()<1e-6:continue
            g.part("Cut "+str(len(g.items))+" "+d.name,d.row,d.mat,shape,finish=d.finish)
    walk(p,np.eye(4));return g
def cell_coupon():
    # Open the physical interconnect and illustrate the gauges at their true depth in the print.
    g=two_cells()
    exploded=Group("Layer separation view")
    for d,m in g.items:
        delta={"Segmented cover slips":19,"Diced active cells":8,"Cell bond pads":-2,"Serpentine traces":-7,"Bypass dies with bonds":-15}
        q=m.copy();q[2,3]+=delta.get(d.row,0);exploded.add(d,matrix=q)
    return exploded

def prepare(root):
    SCR.mkdir(exist_ok=True,parents=True)
    for name in NAMES:
        if name in ("deployed","exploded"):scene=root
        elif name=="section":scene=section_pod()
        elif name=="mechanisms":
            scene=Group("Vane and pin")
            scene.add(equipment("Vane root azimuth and elevation set","Vane root azimuth and elevation set",220.,160.,120.,1,"equipment"))
            scene.add(detail_exploded(),(175,35,35),(0,0,0))
        elif name=="optics":scene=equipment("Crosslink transceiver with shutter","Crosslink transceiver with shutter",140.,140.,240.,1,"equipment")
        else:scene=cell_coupon()
        make_mesh(scene,name)
@lru_cache(None)
def mesh(dname):
    d=DEFS[dname];v,f=d.body.tessellate(.6,.31)
    return np.array([a.toTuple() for a in v]),np.asarray(f)
def make_mesh(root,name):
    merged=defaultdict(list);wide=name in ("deployed","exploded")
    def push(d,m):
        vv,ff=mesh(d.name);merged[d.finish or d.mat].append(((vv@m[:3,:3].T+m[:3,3])*.001,ff,color(d)))
    def walk(group,m,level):
        if wide and group.name in ("320-cell silicon string","Populated grid card"):return
        if wide and group.name=="Replaceable photovoltaic cassette":
            # Camera texture substitutes the repeated silicon/slip coupon below a pixel.
            d=Definition("Viewport cell mosaic","Segmented cover slips","glass",box(4998.5,1248.5,.050),finish="cells")
            DEFS[d.name]=d;push(d,m@translate((0,0,.105)))
        for d,xf in group.items:
            l=xf.copy()
            if isinstance(d,Group):
                if name=="exploded" and level==0:
                    x,y,z=l[:3,3]
                    if d.name.startswith("Roll-out wing"):l[:3,3]+=(np.sign(x)*3800,np.sign(y)*2200,650)
                    if d.name.startswith("Compute and radiator leaf"):l[:3,3]+=(0,np.sign(y)*7100,0)
                    if d.name.startswith("Reflective trim vane"):l[:3,3]+=(np.sign(x)*6500,np.sign(y)*3200,1050)
                    if d.name.startswith("Magnesium propulsion pod"):l[:3,3]+=(0,0,np.sign(z)*3600)
                walk(d,m@l,level+1)
            else:
                if wide and (d.name.endswith("CV2946") or d.row in ("Trunk and tap insulation","Cell bond pads","Emitter finish and dielectric","Vane rear oxide emitter and optical overcoat") or "cradle" in d.name or d.name.startswith("Tile branch ")):continue
                push(d,m@l)
    walk(root,translate(xyz=(-90,0,0)),0)
    scene=trimesh.Scene()
    for mat,items in merged.items():
        verts=[];tri=[];ofs=0
        for v,f,c in items:verts.append(v);tri.append(f+ofs);ofs+=len(v)
        obj=trimesh.Trimesh(vertices=np.vstack(verts),faces=np.vstack(tri),process=False)
        rgb=np.array(items[0][2]);linear=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
        obj.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=mat,baseColorFactor=[*np.round(255*linear).astype(int),255],metallicFactor=.62 if mat in ("steel","Ti","Al","foil","Cu","mirror") else .22,roughnessFactor=.3,doubleSided=True))
        scene.add_geometry(obj,geom_name=mat)
    (SCR/(name+".glb")).write_bytes(scene.export(file_type="glb"));print("staged",name,flush=True)
if __name__=="__main__":prepare(spacecraft())
