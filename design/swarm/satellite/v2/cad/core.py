"""Millimetre stock recipes, product structure and explicit B-rep mating interfaces."""
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
import math
import json
import numpy as np
import yaml
from scipy.spatial.transform import Rotation
from build123d import (Solid, Wire, Edge, Face, Vector, Plane, Location, Pos, Axis,
                       Shape, RectangleRounded)
from OCP.gp import gp_Trsf
from OCP.TopLoc import TopLoc_Location

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / 'out'
LEGACY = BASE.parent / 'cad'
PARAM = yaml.safe_load((LEGACY/'params.yaml').read_text())
DENS = dict(PARAM['densities_kg_m3'], Al=2700, battery=2260, TIM=2200)
# Model assumes one material per volume. Applied anodize/conversion finishes use substrate volume.
STYLE = {
    'Al':('Anodized aluminium',(.43,.53,.62),.76,.32),
    'Ti':('Satin titanium',(.36,.36,.40),.83,.29),
    'steel':('Ground bearing steel',(.42,.46,.49),.90,.21),
    'CFRP':('Wound carbon fibre',(.035,.067,.075),.35,.39),
    'Cu':('Drawn copper',(.72,.28,.095),.82,.29),
    'PI':('Amber Kapton',(.58,.24,.035),.30,.39),
    'gold':('Quilted aluminized Kapton',(.83,.52,.13),.81,.30),
    'radiator':('White radiator paint',(.88,.90,.88),.01,.79),
    'black':('Black solar cell',(.009,.019,.046),.25,.32),
    'glass':('PV cover glass',(.041,.09,.21),.52,.22),
    'optic':('Coated optical glass',(.04,.37,.36),.53,.13),
    'FR4':('Solder mask',(.022,.15,.115),.16,.48),
    'Mg':('Magnesium billet',(.60,.63,.65),.84,.34),
    'graphite':('Pyrolytic graphite',(.095,.085,.087),.30,.42),
    'ceramic':('Alumina',(.80,.75,.65),.08,.58),
    'water':('Water charge',(.10,.28,.56),.05,.3),
    'TIM':('Thermal interface',(.60,.57,.54),.1,.6),
    'battery':('Cell electrode stack',(.20,.22,.23),.4,.49),
    'tungsten':('Emitter tungsten',(.27,.29,.32),.66,.37),
    'silicon':('Passivated silicon',(.044,.047,.05),.36,.4),
    'mirror':('Aluminium mirror foil',(.77,.80,.83),.94,.18),
}
def pose(x=0,y=0,z=0,rx=0,ry=0,rz=0):
    m=np.eye(4); m[:3,:3]=Rotation.from_euler('xyz',(rx,ry,rz),degrees=True).as_matrix()
    m[:3,3]=(x,y,z)
    return m
def along(a,b):
    a,b=np.asarray(a,float),np.asarray(b,float)
    d=b-a; length=np.linalg.norm(d); k=d/length
    ref=(0,0,1) if abs(k[2])<.9 else (1,0,0)
    u=np.cross(ref,k); u/=np.linalg.norm(u)
    m=np.eye(4);m[:3,:3]=np.column_stack((u,np.cross(k,u),k));m[:3,3]=(a+b)/2
    return m,round(length,8)
def loc(m):
    t=gp_Trsf();t.SetValues(*m[:3,:].flatten())
    return Location(TopLoc_Location(t))
def stock(s,v): return s,float(v)
@lru_cache(None)
def slab(w,h,t,r=0,holes=(),windows=()):
    """Rounded plate cut from constant gauge stock. Punched features are through holes."""
    if r:
        outer=RectangleRounded(w,h,r).face().outer_wire()
    else:
        outer=Wire.make_rect(w,h)
    inside=[Wire.make_circle(d/2,Plane(origin=(x,y,0))) for x,y,d in holes]
    inside += [Wire.make_rect(a,b,Plane(origin=(x,y,0))) for x,y,a,b in windows]
    face=Face(outer,inside)
    area=w*h-(4-math.pi)*r*r-sum(math.pi*d*d/4 for x,y,d in holes)-sum(a*b for x,y,a,b in windows)
    return stock(Solid.extrude(face,(0,0,t)).moved(Pos(0,0,-t/2)),area*t)
@lru_cache(None)
def ann(ro,l,ri=0):
    pl=Plane(origin=(0,0,-l/2))
    f=Face(Wire.make_circle(ro,pl),[Wire.make_circle(ri,pl)] if ri else [])
    return stock(Solid.extrude(f,(0,0,l)),math.pi*(ro**2-ri**2)*l)
@lru_cache(None)
def cone(r1,r2,l,wall):
    pl=Plane(origin=(0,0,-l/2))
    body=Solid.make_cone(r1,r2,l,pl)-Solid.make_cone(r1-wall,r2-wall,l,pl)
    return stock(body,math.pi*l*wall*(r1+r2-wall))
@lru_cache(None)
def socket(r,l):
    cap=ann(r*1.68,r*1.35)[0].moved(Pos(0,0,l/2+r*.675))
    ap=r*.77
    xy=[(ap*math.cos(i*math.pi/3),ap*math.sin(i*math.pi/3),l/2+r*.55) for i in range(6)]
    cutter=Solid.extrude(Face(Wire.make_polygon(xy)),(0,0,2*r))
    return stock((ann(r,l)[0]+cap)-cutter,math.pi*r*r*l+math.pi*(1.68*r)**2*1.35*r-3*math.sqrt(3)/2*ap**2*.80*r)
@lru_cache(None)
def trace(points,rad,bend,inner=0):
    """Constant-radius elbows and tangent straight runs, swept round conductor or sleeve."""
    pts=np.array(points,float); edges=[]; start=pts[0]; developed=0
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        u=b-a;u/=np.linalg.norm(u);v=c-b;v/=np.linalg.norm(v)
        angle=math.acos(np.clip(u@v,-1,1))
        if angle<1e-6:continue
        cut=bend*math.tan(angle/2)
        assert cut < min(np.linalg.norm(b-a),np.linalg.norm(c-b))*.95,(points,bend)
        p,q=b-u*cut,b+v*cut
        edges.append(Edge.make_line(start,p))
        edges.append(Edge.make_tangent_arc(p,u,q))
        developed+=np.linalg.norm(p-start)+angle*bend;start=q
    edges.append(Edge.make_line(start,pts[-1]));developed+=np.linalg.norm(pts[-1]-start)
    plane=Plane(origin=pts[0],z_dir=pts[1]-pts[0]); path=Wire(edges)
    section=Face(Wire.make_circle(rad,plane),[Wire.make_circle(inner,plane)] if inner else [])
    return stock(Solid.sweep(section,path),math.pi*(rad*rad-inner**2)*developed)

@dataclass(eq=False)
class Part:
    name:str
    sub:str
    material:str
    style:str
    solid:Shape
    stock_mm3:float

parts={}
def part(name,sub,mat,recipe,style=None):
    if name not in parts:
        s,v=recipe
        parts[name]=Part(name,sub,mat,style or mat,s,v)
    else:
        old=parts[name]
        assert old.sub==sub and old.material==mat and abs(old.stock_mm3-recipe[1])<max(1e-5,recipe[1]*1e-7),name
    return parts[name]

@dataclass
class Item:
    label:str
    obj:object
    xf:np.ndarray

groups={}
@dataclass(eq=False)
class Group:
    name:str
    sub:str
    children:dict=field(default_factory=dict)
    mates:list=field(default_factory=list)
    def __post_init__(self):
        assert self.name not in groups,self.name
        groups[self.name]=self
    def add(self,id,obj,xf=None,to=None,via=None,role='mount'):
        assert id not in self.children
        self.children[id]=Item(id,obj,pose() if xf is None else xf)
        if to:self.link(id+('/'+via if via else ''),to,role)
        return id
    def link(self,a,b,role):
        self.mates.append((a,b,role))
    def reach(self,path):
        m=pose();node=self
        for key in path.split('/'):
            i=node.children[key];m=m@i.xf;node=i.obj
        assert isinstance(node,Part),path
        return node,m
    def put(self,id,name,mat,recipe,xf=None,to=None,role='mount',style=None):
        return self.add(id,part(name,self.sub,mat,recipe,style),xf,to,role=role)
    def rod(self,id,name,mat,a,b,r,wall=None,to=None,role='mount',style=None):
        xf,l=along(a,b)
        return self.put(id,name,mat,ann(r,l,r-wall if wall else 0),xf,to,role,style)

def write(name,data):
    (OUT/name).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
