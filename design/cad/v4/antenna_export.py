"""Run A geometric vocabulary. Authoring in metres, STEP/STL in mm and glTF in m.
Shape records drive both CAD and display geometry. Fine repeated fittings are mesh-only.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import json, math
import numpy as np
import trimesh as tm
from v4_params import EXPORTS

# Materials are illustrative finishes.
PALETTE = {
 'graphite':('364957',.46,.38), 'carbon':('526475',.38,.36),
 'ceramic':('cdd8d3',.26,.33), 'ivory':('eee6c7',.24,.33),
 'silver':('a7c3d2',.66,.28), 'tungsten':('8d909c',.74,.26),
 'copper':('d78e55',.65,.29), 'amber':('e3ae52',.54,.30),
 'oxide':('a66149',.46,.36), 'turquoise':('62bdb8',.46,.27),
 'receiver':('284983',.56,.23), 'night':('182936',.35,.38),
 'screen':('6b9fbd',.64,.27), 'film_b':('456e8b',.57,.29),
 'film_c':('acbac4',.62,.27), 'sapphire':('40788f',.50,.22),
 'trace':('d9be83',.60,.30), 'hot':('76594f',.43,.35),
 'warm':('c6d4d6',.32,.33), 'mark':('eadabb',.08,.41)}
I=np.eye(4)
def pose(p=(0,0,0),ang=0):
 c,s=math.cos(ang),math.sin(ang)
 return np.array([[c,-s,0,p[0]],[s,c,0,p[1]],[0,0,1,p[2]],[0,0,0,1.]])
def along(a,b):
 a,b=np.asarray(a),np.asarray(b); n=b-a
 T=tm.geometry.align_vectors([0,0,1],n/np.linalg.norm(n))
 T[:3,3]=(a+b)/2
 return T

@lru_cache(2048)
def mesh_of(kind,d):
 if kind=='box': return tm.creation.box(extents=d)
 if kind=='rod': return tm.creation.cylinder(radius=d[0],height=d[1],sections=int(d[2]))
 if kind=='ring' or kind=='sector':
  ri,ro,h,arc,n=d
  aa=np.linspace(0,arc,int(n)+1)
  full=abs(arc-2*math.pi)<1e-7
  if full: aa=aa[:-1]
  v=[(r*math.cos(a),r*math.sin(a),z) for a in aa for r,z in ((ri,-h/2),(ro,-h/2),(ro,h/2),(ri,h/2))]
  f=[]
  for i in range(len(aa) if full else len(aa)-1):
   j=(i+1)%len(aa)
   for k in range(4):
    l=(k+1)%4
    f.extend([(4*i+k,4*j+k,4*j+l),(4*i+k,4*j+l,4*i+l)])
  if not full: f.extend([(0,1,2),(0,2,3),(-4,-2,-3),(-4,-1,-2)])
  m=tm.Trimesh(v,np.array(f)%len(v),process=False)
  if m.volume<0:m.invert()
  return m
 if kind=='poly':
  h,*xy=d; xy=np.array(xy).reshape(-1,2); n=len(xy)
  v=[(*p,z) for z in (-h/2,h/2) for p in xy]
  f=[(0,k+1,k) for k in range(1,n-1)]+[(n,n+k,n+k+1) for k in range(1,n-1)]
  for i in range(n):
   j=(i+1)%n; f.extend([(i,j,n+j),(i,n+j,n+i)])
  m=tm.Trimesh(v,f,process=False)
  if m.volume<0:m.invert()
  return m
 raise KeyError(kind)

class Model:
 def __init__(self):
  self.parts=[]; self.group='assembly'; self.frame=I
 def add(self,kind,d,T,name,mat,cad=True):
  self.parts.append((self.group,name,mat,kind,tuple(d),self.frame@T,cad))
 def box(self,p,size,name,mat,cad=True,a=0):
  self.add('box',size,pose(p,a),name,mat,cad)
 def rod(self,a,b,r,name,mat,cad=True,n=12):
  self.add('rod',(r,np.linalg.norm(np.asarray(b)-a),n),along(a,b),name,mat,cad)
 def ring(self,p,ri,ro,h,name,mat,cad=True,a=0,arc=math.tau,n=48):
  self.add('ring' if arc==math.tau else 'sector',(ri,ro,h,arc,n),pose(p,a),name,mat,cad)
 def poly(self,p,xy,h,name,mat,cad=True):
  self.add('poly',(h,*np.ravel(xy)),pose(p),name,mat,cad)
 def scene(self,modify=None,select=None):
  batches=defaultdict(lambda:[[],[],0])
  for g,name,mat,kind,d,T,cad in self.parts:
   if select and not select(g):continue
   if modify: d,T=modify(g,name,kind,d,T.copy())
   primitive=mesh_of(kind,tuple(d))
   key=(g,mat); vs,fs,offset=batches[key]
   vs.append(primitive.vertices @ T[:3,:3].T + T[:3,3]);fs.append(primitive.faces+offset)
   batches[key][2]+=len(primitive.vertices)
  scene=tm.Scene()
  for (g,mat),(v,f,_) in batches.items():
   m=tm.Trimesh(np.vstack(v),np.vstack(f),process=False)
   color,metal,rough=PALETTE[mat]
   m.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(name=mat,baseColorFactor=[*bytes.fromhex(color),255],metallicFactor=metal,roughnessFactor=rough))
   scene.add_geometry(m,node_name=g+' | '+mat,geom_name=g+' | '+mat)
  return scene
 def step(self,path,title):
  from build123d import Solid,Wire,Face,Axis,Compound,Location,Color,Vector,export_step,Plane
  from OCP.gp import gp_Trsf
  cache={}; groups=defaultdict(list)
  for g,name,mat,k,d,T,cad in self.parts:
   if not cad:continue
   key=(k,d)
   if key not in cache:
    if k=='box':
     x,y,z=np.array(d)*1000
     body=Solid.make_box(x,y,z).translate((-x/2,-y/2,-z/2))
    elif k=='rod':
     r,h,n=d; body=Solid.make_cylinder(r*1000,h*1000).translate((0,0,-h*500))
    elif k=='poly':
     h,*xy=d
     pts=[(x*1000,y*1000,-h*500) for x,y in np.array(xy).reshape(-1,2)]
     body=Solid.extrude(Face(Wire.make_polygon(pts)),(0,0,h*1000))
    else:
     ri,ro,h,arc,n=d
     pts=[(r*1000,0,z*1000) for r,z in [(ri,-h/2),(ro,-h/2),(ro,h/2),(ri,h/2)]]
     body=Solid.revolve(Face(Wire.make_polygon(pts)),math.degrees(arc),Axis.Z)
    cache[key]=body
   tr=gp_Trsf(); A=T[:3,:].copy();A[:,3]*=1000; tr.SetValues(*A.ravel())
   body=cache[key].moved(Location(tr)); body.label=name
   body.color=Color(*(n/255 for n in bytes.fromhex(PALETTE[mat][0])))
   groups[g].append(body)
  assert export_step(Compound(label=title,children=[Compound(label=g,children=p) for g,p in groups.items()]),path)
 def export(self,stem,title,bom):
  path=EXPORTS/stem
  self.step(path.with_suffix('.step'),title)
  scene=self.scene()
  write_glb(scene,path.with_suffix('.glb'))
  stl=scene.to_geometry();stl.apply_scale(1000);stl.export(path.with_suffix('.stl'))
  bom.update(status='UNVERIFIED concept CAD - v4',units={'STEP':'mm','STL':'mm','GLB':'m'},step_solids=sum(p[-1] for p in self.parts),modeled_parts=dict(Counter(g+' / '+n for g,n,*_ in self.parts)))
  path.with_suffix('.bom.json').write_text(json.dumps(bom,indent=2)+'\n')

def write_glb(scene,path):
 scene=scene.copy()
 # glTF baseColorFactor is linear; the design palette is sRGB.
 for mesh in scene.geometry.values():
  mat=mesh.visual.material
  rgba=mat.baseColorFactor.copy()
  rgb=rgba[:3]/255.
  rgba[:3]=np.round(255*np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)).astype('uint8')
  mesh.visual=tm.visual.TextureVisuals(material=tm.visual.material.PBRMaterial(name=mat.name,baseColorFactor=rgba,metallicFactor=mat.metallicFactor,roughnessFactor=mat.roughnessFactor))
 scene.apply_transform(tm.transformations.rotation_matrix(-math.pi/2,[1,0,0]));scene.export(path)
