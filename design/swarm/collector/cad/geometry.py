"""Named, reusable shapes. All scene coordinates are SI metres, +Z sunward."""
from dataclasses import dataclass, field
from math import cos, sin, radians
import numpy as np
import trimesh.transformations as tf
from detail import *

def pose(p=(0,0,0), yaw=0):
    return tf.translation_matrix(p) @ tf.rotation_matrix(radians(yaw),(0,0,1))

@dataclass
class Shape:
    name:str
    kind:str
    mat:str
    size:tuple
    matrix:np.ndarray
    step:bool

@dataclass
class Group:
    name:str
    shapes:list=field(default_factory=list)
    children:list=field(default_factory=list)
    def box(self,name,mat,p,size,step=True,yaw=0):
        self.shapes.append(Shape(name,'box',mat,tuple(size),pose(p,yaw),step))
    def sph(self,name,mat,p,r,step=True):
        self.shapes.append(Shape(name,'sphere',mat,(r,),pose(p),step))
    def rod(self,name,mat,a,b,r,bore=0,step=True):
        a,b=np.array(a,dtype=float),np.array(b,dtype=float)
        axis=b-a
        length=np.linalg.norm(axis)
        unit=axis/length
        import trimesh
        m=trimesh.geometry.align_vectors([0,0,1],unit)
        m[:3,3]=(a+b)/2
        self.shapes.append(Shape(name,'tube',mat,(r,length,bore),m,step))
    def disc(self,name,mat,p,r,h,bore=0,step=True):
        x,y,z=p
        self.rod(name,mat,(x,y,z-h/2),(x,y,z+h/2),r,bore,step)
    def add(self,g,p=(0,0,0),yaw=0):
        self.children.append((g,pose(p,yaw)))
    def add_m(self,g,m):
        self.children.append((g,m))

def frame(g, x,y,z,w,d,section,mat='al'):
    for sign in [-1,1]:
        g.box('Edge extrusion',mat,(x,y+sign*(d-section)/2,z),(w,section,section))
        g.box('End extrusion',mat,(x+sign*(w-section)/2,y,z),(section,d-2*section,section))

def bolts(g,x,y,z,w,d,r):
    for dx in [-w/2,w/2]:
        for dy in [-d/2,d/2]:
            g.disc('Captive bolt','ti',(x+dx,y+dy,z),r,r*.75,step=False)

def equip(g,name,mat,p,size,fins=0):
    x,y,z=p; w,d,h=size
    g.box(name,mat,p,size)
    g.box(name+' lid','al',(x,y,z+.50*h),(w*.96,d*.96,h*.05),False)
    bolts(g,x,y,z+.55*h,w*.84,d*.83,min(w,d)*.045)
    for i in range(fins):
        g.box('Cover rib','ti',(x+w*((i+.5)/fins-.5)*.78,y,z+.55*h),(w*.026,d*.69,h*.10),False)

