"""Millimetre CadQuery geometry and reusable XCAF component placements."""
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
import json
import math
import re

import cadquery as cq
import numpy as np
import yaml
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
DESIGN = HERE.parents[2]
COL = DESIGN / "swarm/collector"
P = yaml.safe_load((HERE / "params.yaml").read_text())
DENSITY = dict(P["densities_kg_m3"])
DENSITY["Al"] = yaml.safe_load((DESIGN / "params.yaml").read_text())["constants"]["aluminum_density_kg_m3"]
G, H = (json.loads((COL / f"out/{name}.json").read_text()) for name in ("industrial_generator", "hosts"))
ROWS = {r["name"]:r for r in G["parts"] + H["parts"]}
SPEC = (COL / "notes/cad_spec.md").read_text()
def first_match(expr):
    return tuple(float(a)*1000 for a in re.search(expr, SPEC).groups())
ROOT, TIP = first_match(r"Roots span from .x. = [0-9.]+ to ([0-9.]+) m. Wing tips lie at .x. = ([0-9.]+) m")
YMIN,YMAX = first_match(r"y = \+([0-9.]+)…\+([0-9.]+) m")
YC = (YMIN+YMAX)/2
W,L = YMAX-YMIN,TIP-ROOT
CANT = P["thermal_install"]["wing_cant_deg"]
VANE_X, = first_match(r"are x = ±([0-9.]+),")
VANE_Y = first_match(r"y = −([0-9.]+), −([0-9.]+),")
def dims(row):
    return list(map(float,re.findall(r"[0-9]+(?:\.[0-9]+)?",ROWS[row]["dims"])))
def translate(p=(0,0,0), xyz=(0,0,0)):
    m=np.eye(4); m[:3,:3]=Rotation.from_euler("xyz",xyz,degrees=True).as_matrix();m[:3,3]=p
    return m
def axis_pose(a,b):
    a,b=np.array(a),np.array(b)
    z=b-a; dz=np.linalg.norm(z);z=z/dz
    u=np.array([0,0,1]) if abs(z[2])<.95 else np.array([1,0,0])
    x=np.cross(u,z);x=x/np.linalg.norm(x)
    m=translate((a+b)/2);m[:3,:3]=np.stack((x,np.cross(z,x),z),axis=1)
    return m,round(float(dz),8)
def move(shape,p):
    return shape.moved(cq.Location(cq.Vector(*p)))
@lru_cache(None)
def box(x,y,z):
    return cq.Workplane("XY").box(x,y,z).val()
@lru_cache(None)
def tube(d,h,inner=0):
    w=cq.Workplane("XY").circle(d/2)
    if inner:w=w.circle(inner/2)
    return w.extrude(h).translate((0,0,-h/2)).val()
def compound(shapes):
    return cq.Compound.makeCompound(shapes)
def plate(x,y,z,windows=(),holes=()):
    item=box(x,y,z)
    for cx,cy,w,h in windows:item=item.cut(move(box(w,h,z+2),(cx,cy,0)))
    for cx,cy,d in holes:item=item.cut(move(tube(d,z+2),(cx,cy,0)))
    return item.clean()
@dataclass
class Definition:
    name:str
    row:str
    mat:str
    body:object
    allowance:float=0 # number of units of the separately owned design-to equipment mass
    finish:str=""
DEFS={}
@dataclass
class Group:
    name:str
    items:list=field(default_factory=list)
    def add(self,item,p=(0,0,0),xyz=(0,0,0),matrix=None):
        self.items.append((item,translate(p,xyz) if matrix is None else matrix))
    def part(self,name,row,mat,body,p=(0,0,0),xyz=(0,0,0),matrix=None,allowance=0,finish=""):
        if name not in DEFS:DEFS[name]=Definition(name,row,mat,body,allowance,finish)
        else:
            prior=DEFS[name]
            assert prior.mat==mat and prior.row==row and (prior.body is body or abs(prior.body.Volume()-body.Volume())<max(1e-3,1e-9*body.Volume())),name
        self.add(DEFS[name],p,xyz,matrix)
    def rod(self,name,row,mat,a,b,d,wall=None,finish=""):
        loc,h=axis_pose(a,b)
        self.part(name,row,mat,tube(d,h,d-2*wall if wall else 0),matrix=loc,finish=finish)
    def stock(self,row,mat,body,p=(0,0,0),xyz=(0,0,0),name=None,finish=""):
        self.part(name or row,row,mat,body,p,xyz,finish=finish)
    def equipment(self,row,body,p=(0,0,0),xyz=(0,0,0),finish="equipment",name=None,allowance=1):
        if row not in ("Bypass dies with bonds","String blocking and fuse","Compute package","Card SRAM local POL and board","Local harness telemetry and heater straps"):
            from equipment import populate
            self.add(populate(row,name or row,body,allowance,finish),p,xyz)
            return
        self.part(name or row,row,"equipment",body,p,xyz,allowance=allowance,finish=finish)
