"""Build material-grouped GLBs using the same transforms as the mechanical assembly."""
import argparse
from collections import defaultdict
from functools import lru_cache
import trimesh
from PIL import Image, ImageDraw
from views import *

def color(mat):
    h=PALETTE[mat][0];return [int(h[i:i+2],16) for i in (0,2,4)]+[255]

@lru_cache(None)
def material(mat):
    srgb=np.array(color(mat)[:3])/255
    linear=np.where(srgb<=.04045,srgb/12.92,((srgb+.055)/1.055)**2.4)
    rgb=[round(float(v)*255) for v in linear]+[255];m,r=PALETTE[mat][1:];image=None
    if mat in ('pv','gaas','tileboard'):
        # Single diced cell or single board repeat. Mesh UVs encode the physical pitch.
        image=Image.new('RGB',(128,128),tuple(rgb[:3]));d=ImageDraw.Draw(image)
        if mat=='tileboard':
            d.rectangle((0,0,127,127),fill=(176,189,187))
            for off in (1,63,124):
                d.rectangle((off-3,0,off+3,127),fill=(41,92,81))
                d.rectangle((0,off-3,127,off+3),fill=(41,92,81))
            for i in [32,96]:
                for j in [32,96]:
                    d.rectangle((i-8,j-8,i+8,j+8),fill=(145,101,70))
                    d.rectangle((i-5,j-5,i+5,j+5),fill=(43,49,57))
        else:
            tint=(44,80,132) if mat=='pv' else (80,61,114)
            d.rectangle((0,0,127,127),fill=(106,122,132))
            d.rounded_rectangle((3,3,124,124),radius=6,fill=tint)
            for j in range(8,122,6):d.line((5,j,122,j),fill=tuple(min(255,v+20) for v in tint))
            for x in (38,89):d.line((x,4,x,123),fill=(132,149,163),width=1)
        rgb=[255]*4
    return trimesh.visual.material.PBRMaterial(name=mat,baseColorFactor=rgb,baseColorTexture=image,
                    metallicFactor=m,roughnessFactor=r,doubleSided=True)

@lru_cache(None)
def primitive(kind,size):
    if kind=='box':return trimesh.creation.box(extents=size)
    if kind=='sphere':return trimesh.creation.icosphere(subdivisions=2,radius=size[0])
    r,h,bore=size
    if bore:return trimesh.creation.annulus(r_min=bore,r_max=r,height=h,sections=24)
    return trimesh.creation.cylinder(radius=r,height=h,sections=24)

PALETTE['tileboard']=('658b81',.32,.53)
PALETTE['vanefoil']=('d0d6d8',.72,.36)
def glb(group,dest):
    scene=trimesh.Scene(base_frame='world'); idx=0; completed={}
    def visit(g,m,path):
        nonlocal idx
        if id(g) not in completed:
            batches=defaultdict(list)
            for s in g.shapes:
                if s.name=='Back emitter':
                    # Both sides of this thin stack fall inside ray-tracing epsilon at
                    # ship scale. One two-sided glTF surface carries the optical proxy.
                    continue
                item=primitive(s.kind,s.size).copy()
                if s.name=='Reflective Al foil':
                    w,h,_=s.size
                    item=trimesh.Trimesh(vertices=[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],
                                         faces=[(0,1,2),(0,2,3)],process=False)
                v=item.vertices.copy()
                mat='tileboard' if s.name=='Electronics population map' else s.mat
                if s.name=='Reflective Al foil':mat='vanefoil'
                if mat in ('pv','gaas'):
                    uv=v[:,:2]/PITCH
                elif mat=='tileboard':uv=v[:,1:]/.245
                else:uv=np.zeros((len(v),2))
                item.apply_transform(s.matrix)
                batches[mat].append((item,uv))
            ids=[]
            for mat,items in batches.items():
                mesh=trimesh.util.concatenate([t[0] for t in items])
                mesh.visual=trimesh.visual.TextureVisuals(uv=np.vstack([t[1] for t in items]),material=material(mat))
                key=f'{g.name} / {mat} / {len(scene.geometry):04d}'
                scene.geometry[key]=mesh;ids.append(key)
            completed[id(g)]=ids
        for key in completed[id(g)]:
            idx+=1;scene.graph.update(frame_to=f'{path} / {idx}',matrix=m,geometry=key)
        for j,(child,loc) in enumerate(g.children):visit(child,m@loc,f'{path}.{j}')
    visit(group,roll(-90),'assembly')
    extents=scene.extents[[0,2,1]]
    if dest.stem in ('hero','generator','pilot','pilot_host'):
        expected=2*VANE_CX+VANE_SIDE if dest.stem in ('hero','generator') else 2*XTIP
        assert abs(extents[0]-expected)<.15,(dest.stem,extents)
        assert extents[1]<=2*(LEAF_COLS+LEAF_ROOT)+.05 and extents[2]<2*MAST[0]+.5
    dest.write_bytes(scene.export(file_type='glb'))

if __name__=='__main__':
    import sys
    out=Path(sys.argv[1]);out.mkdir(exist_ok=True,parents=True)
    for name in sys.argv[2:] or CAM:
        print(name,flush=True);g=assembly(name);glb(g,out/(name+'.glb'))
    (out/'inputs.json').write_text(json.dumps(digest(),indent=2))
    (out/'views.json').write_text(json.dumps(dict(camera=CAM,anchors=ANCH,pitch=TRIAL_PITCH,vane_x=VANE_CX,vane_y=min(VANE_Y))))
