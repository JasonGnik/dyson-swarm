"""Small B-rep vocabulary. Positions in metres, STEP geometry in millimetres."""
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from math import pi
import numpy as np
from build123d import Solid, Face, Wire, Axis, Plane, Location, Vector, Color, Compound
import trimesh

# ILLUSTRATIVE surface finishes. Hex values are display sRGB.
PALETTE = {
    'alloy':('a5b3bf',.71,.34), 'white':('d9dcd3',.32,.38),
    'iron':('3b4954',.72,.37), 'dark':('24323a',.42,.44),
    'seal':('1a242a',.08,.72), 'foil':('cb9a56',.68,.34),
    'copper':('b36c43',.69,.38), 'oxide':('c5784d',.16,.71),
    'ceramic':('e0ccaa',.13,.62), 'teal':('338882',.42,.39),
    'blue':('23466f',.44,.27), 'ice':('8ca7b5',.47,.33),
    'orange':('da6736',.35,.40), 'bath':('ee8d39',.22,.34),
    'basalt':('363c42',.04,.85), 'cloth':('898071',.04,.87),
    'glass':('729b9f',.47,.25), 'cell':('283f63',.52,.24),
}

@dataclass
class Item:
    key: tuple
    pos: tuple
    rot: tuple
    name: str
    mat: str
    layer: str
    main: bool

class Asset:
    def __init__(self,name):
        self.name=name
        self.items=[]
        self.layer='fixed'
    def put(self,shape,dim,pos,name,mat,rot=(0,0,0),main=True):
        self.items.append(Item((shape,*[round(float(x),7) for x in dim]),tuple(pos),tuple(rot),name,mat,self.layer,main))
    def box(self,p,d,n,m,rot=(0,0,0),main=True):
        self.put('bevel' if n in {'Dust-shielded battery lid','Avionics chassis','Stereo camera enclosure','Honeycomb side panel','Gate actuator case'} else 'box',d,p,n,m,rot,main)
    def tube(self,p,d,h,n,m,*,inner=0,arc=360,rot=(0,0,0),main=True,top=None):
        self.put('tube',(d,h,inner,arc,top if top is not None else d),p,n,m,rot,main)
    def ball(self,p,d,n,m,main=True):
        self.put('ball',(d,),p,n,m,main=main)
    def bar(self,p,q,d,n,m,main=True):
        v=np.subtract(q,p)
        l=np.linalg.norm(v)
        a,b,c=v/l
        self.tube((np.array(p)+q)/2,d,l,n,m,rot=(0,np.degrees(np.arccos(c)),np.degrees(np.arctan2(b,a))),main=main)
    def path(self,pts,d,n,m,main=True):
        for a,b in zip(pts,pts[1:]):
            self.bar(a,b,d,n,m,main)
        for p in pts[1:-1]:
            self.ball(p,d*1.04,n+' elbow',m,main)
    def revolve(self,p,profile,n,m,rot=(0,0,0),arc=360,main=True):
        self.put('profile',(arc,*np.array(profile).flatten()),p,n,m,rot,main)
@lru_cache(None)
def shape(key):
    kind,*d=key
    if kind in ('box','bevel'):
        a,b,c=np.array(d)*1000
        block=Solid.make_box(a,b,c,Plane(origin=(-a/2,-b/2,-c/2)))
        if kind=='bevel':
            return block.chamfer(min(a,b,c)*.17,None,block.edges())
        return block
    if kind=='ball':
        return Solid.make_sphere(d[0]*500)
    if kind=='tube':
        diam,h,inside,angle,top=d
        profile=[(inside/2,-h/2),(diam/2,-h/2),(top/2,h/2),(inside/2,h/2)]
    else:
        angle,*rz=d
        profile=list(zip(rz[::2],rz[1::2]))
    # Collapse repeated points (ends on the rotation axis).
    coords=[]
    for r,z in profile:
        pt=(r*1000,0,z*1000)
        if not coords or coords[-1]!=pt: coords.append(pt)
    return Solid.revolve(Face(Wire.make_polygon(coords)),angle,Axis.Z)
@lru_cache(None)
def local_mesh(key):
    vs,fs=shape(key).tessellate(1.0,.22)
    mesh=trimesh.Trimesh(np.array([tuple(v) for v in vs])/1000,fs)
    mesh.update_faces(mesh.nondegenerate_faces() & mesh.unique_faces())
    mesh.remove_unreferenced_vertices()
    return mesh
def tf(p,r):
    m=trimesh.transformations.euler_matrix(*np.radians(r),axes='sxyz')
    m[:3,3]=p
    return m
def location(p,r):
    # Extrinsic XYZ in column-vector convention.
    return Location(tuple(np.array(p)*1000)) * Location((0,0,0),(0,0,1),r[2]) * Location((0,0,0),(0,1,0),r[1]) * Location((0,0,0),(1,0,0),r[0])
def color(mat):
    return tuple(bytes.fromhex(PALETTE[mat][0]))
def build_asset(asset):
    solids=[]
    meshes=defaultdict(list)
    for item in asset.items:
        if item.main:
            solid=shape(item.key).moved(location(item.pos,item.rot))
            solid.label=f'{item.name} [{item.mat}]'
            solid.color=Color(*(x/255 for x in color(item.mat)))
            solids.append(solid)
        mesh=local_mesh(item.key).copy()
        mesh.apply_transform(tf(item.pos,item.rot))
        meshes[(item.layer,item.mat)].append(mesh)
    grouped={}
    for (layer,mat),parts in meshes.items():
        mesh=trimesh.util.concatenate(parts)
        rgb=np.array(color(mat))/255
        linear=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
        mesh.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
            name=mat,baseColorFactor=[*linear,1.],metallicFactor=PALETTE[mat][1],roughnessFactor=PALETTE[mat][2]))
        grouped[(layer,mat)]=mesh
    return Compound(label=asset.name,children=solids),grouped

def sized_asset(asset):
    """Adapt R1 vehicle structures to the allocated R3 exterior and retain shared meshes."""
    compound,meshes=build_asset(asset)
    if not hasattr(asset,'fit_size'):
        return compound,meshes
    bounds=np.array([m.bounds for m in meshes.values()])
    lo,hi=bounds[:,0].min(axis=0),bounds[:,1].max(axis=0)
    scale=np.array(asset.fit_size)/(hi-lo)
    shift=-np.array([(hi[0]+lo[0])/2,(hi[1]+lo[1])/2,lo[2]])*scale
    m=np.diag([*scale,1.]);m[:3,3]=shift
    from build123d import Matrix
    mm=m.copy();mm[:3,3]*=1000
    solids=[]
    for s in compound.children:
        p=s.transform_geometry(Matrix(mm.tolist()))
        p.label,p.color=s.label,s.color
        solids.append(p)
    for mesh in meshes.values():mesh.apply_transform(m)
    return Compound(label=asset.name,children=solids),meshes
