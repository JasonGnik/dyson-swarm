"""Build visualization meshes directly from component solids. Scratch GLB uses glTF Y-up metres."""
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import argparse
import numpy as np
import trimesh
from build import color
from components import *
SCRATCH=Path("/tmp/dyson_satcad")
def mesh_shape(d):
    verts,faces=d.body.tessellate(.4,.35)
    return np.array([v.toTuple() for v in verts]),np.asarray(faces)
def export(root,path,explode=False,joint=False):
    path.parent.mkdir(exist_ok=True,parents=True)
    scene=trimesh.Scene();library={};solid_mesh={}
    # Render each reusable group as a handful of pre-batched material meshes, instances preserved.
    @lru_cache(None)
    def tess(name):
        return mesh_shape(DEFS[name])
    def bake(group):
        if group.name in library:return library[group.name]
        batches=defaultdict(list)
        for d,m in group.items:
            if isinstance(d,Group):continue
            # Photovoltaic gaps, electrical layers and conformal finishes share nearly coplanar surfaces.
            if d.row in ("Diced active cells","Cell bond pads","Rear dielectric emitter","Vane rear oxide emitter and optical overcoat","Emitter finish and dielectric","Pod radiator coating and root clamps") and "shoe" not in d.name:continue
            if d.name in ("Collector copper traces","Collected copper traces","Fold hinge tapes","Converter interconnect carrier") and not joint:continue
            vv,ff=tess(d.name);positions=vv@m[:3,:3].T+m[:3,3]
            batches[d.finish or d.mat].append((positions,ff,color(d)))
        keys=[]
        for mat,shapes in batches.items():
            vertices,faces=[],[];offset=0
            for verts,tris,_ in shapes:
                vertices.append(verts*0.001);faces.append(tris+offset);offset+=len(verts)
            mesh=trimesh.Trimesh(vertices=np.vstack(vertices),faces=np.vstack(faces),process=False)
            rgb=np.asarray(shapes[0][2]);linear=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
            mesh.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=mat,
                baseColorFactor=[*np.round(linear*255).astype(int),255],metallicFactor=.65 if mat in ("Al","Ti","steel","mirror","foil") else .2,
                roughnessFactor=.27 if mat in ("cells","mirror") else .44,doubleSided=True))
            key=f"{group.name} - {mat}";scene.geometry[key]=mesh;keys.append(key)
        library[group.name]=keys;return keys
    def add_group(group,m,pathid,level):
        # At assembly scale, flatten each populated tile into the actual plate. The contact-square
        # and board features subtend less than a render pixel. Native STEP retains every component.
        if group.name=="Populated grid card" and not joint:return
        m_si=m.copy();m_si[:3,3]*=.001
        for i,key in enumerate(bake(group)):
            scene.graph.update(frame_to=f"{pathid}-{i}",matrix=m_si,geometry=key)
        for i,(child,local) in enumerate(group.items):
            if isinstance(child,Definition):continue
            off=local.copy()
            if explode and level==0:
                x,y,z=off[:3,3]
                if child.name.startswith("Roll-out wing"):off[:3,3]+=(np.sign(x)*3800,np.sign(y)*2200,650)
                elif child.name.startswith("Compute and radiator leaf"):off[:3,3]+=(0,np.sign(y)*7000,0)
                elif child.name.startswith("Reflective trim vane"):off[:3,3]+=(np.sign(x)*6500,np.sign(y)*3200,1050)
                elif child.name.startswith("Magnesium propulsion pod"):off[:3,3]+=(0,0,np.sign(z)*3600)
            add_group(child,m@off,f"{pathid}-{i}",level+1)
    add_group(root,translate(xyz=(-90,0,0)),"R",0)
    path.write_bytes(scene.export(file_type="glb"))
def detail_exploded():
    g=clevis()
    for i,(d,loc) in enumerate(g.items):
        m=loc.copy()
        if d.name=="Pierced fork cheek":m[2,3]+=np.sign(m[2,3])*14
        elif d.name=="Pierced centre tongue":m[0,3]+=22
        elif d.name=="Ground shoulder pin":m[2,3]+=49
        elif d.name=="Pin head":m[2,3]+=49
        elif d.name=="Retaining washer":m[2,3]+=74
        elif d.name=="Drilled yoke shoe":m[0,3]-=12
        elif d.name.startswith("Mount bolt"):m[0,3]+=20
        elif d.name=="Through nut":m[0,3]-=24
        g.items[i]=(d,m)
    return g
def stage(root):
    export(root,SCRATCH/"deployed.glb");export(root,SCRATCH/"exploded.glb",explode=True)
    export(detail_exploded(),SCRATCH/"joint.glb",joint=True)
if __name__=="__main__":
    stage(spacecraft())
