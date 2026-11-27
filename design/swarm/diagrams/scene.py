"""Headless architecture scene, using the v3 plate's camera, CPU lighting and projection."""
import sys
sys.dont_write_bytecode = True
import json
import math
import importlib.util
from pathlib import Path
import bpy
from mathutils import Vector, Matrix

here=Path(__file__).resolve().parent
work=Path(sys.argv[sys.argv.index('--')+1])
libpath=here.parents[1]/'cad/v3/swarm_blender.py'
# v3's module preamble expects its compositor's work directory and plate ID.
sys.argv=[*sys.argv[:sys.argv.index('--')],'--',str(work),'context']
spec=importlib.util.spec_from_file_location('v3_plate',libpath)
v3=importlib.util.module_from_spec(spec);spec.loader.exec_module(v3)
c=json.loads((work/'config.json').read_text())
s=v3.reset();s.cycles.samples=14;s.render.threads=4
center=Vector((0,0,.12));span=2.26
v3.camera(s,center,(0,-1,.56),span,(1400,990));v3.lights(center,span)
blue=v3.emissive('Planet orbits',(.21,.33,.44),1)
aqua=v3.emissive('Selected industrial orbit',(.17,.85,.66),1.35)
muted=v3.emissive('Candidate annuli',(.08,.28,.34),.8)
foil=[v3.principled('Mirror foil '+str(i),col,.65,.32,.12) for i,col in enumerate([(.34,.55,.65),(.23,.36,.46),(.48,.64,.73),(.28,.47,.58)])]
def ring(r,inc=0):
    inc=math.radians(inc)
    return [Vector((r*math.cos(t*math.tau/240),r*math.sin(t*math.tau/240)*math.cos(inc),r*math.sin(t*math.tau/240)*math.sin(inc))) for t in range(241)]
def line(name,points,r,mat):
    v3.tubes(name,[list(map(Vector,points))],r,mat)
def sphere(name,center,r,mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=r,location=center)
    obj=bpy.context.object;obj.name=name;obj.data.materials.append(mat)
    for f in obj.data.polygons:f.use_smooth=True
    return obj
anchors={}
for name,pts in c['orbits'].items():
    line(name,pts,.0013,blue)
    if name=='Venus':continue
    pos=pts[c['marks'][name]];anchors[name]=pos
    mat=v3.principled(name+' surface',(.45,.49,.52) if name=='Mercury' else (.08,.40,.70),.12,.6,.15)
    sphere(name,pos,c['display_radius'][name],mat)
for lo,hi in c['bands']:
    for r in [lo,(lo+hi)/2,hi]:
        active=abs(r-c['active'])<.00001
        line('Candidate lane',ring(r,c['inc']),.0023 if active else .0009,aqua if active else muted)
# A cutaway cap of aggregated tiles; true sphere radius and rim, symbolic tile pitch.
verts=[];faces=[];indices=[]
for i in range(21):
    for j in range(100):
        # Open the near side to expose the Sun; the cut is a display choice only.
        phi=(j+.5)*math.tau/100
        if math.sin(phi)<-.24:continue
        z0=len(verts)
        for ii,jj in [(i+.035,j+.045),(i+.965,j+.045),(i+.965,j+.955),(i+.035,j+.955)]:
            th=math.radians(c['rim'])*ii/21;ph=math.tau*jj/100
            verts.append(tuple(c['cap']*k for k in (math.sin(th)*math.cos(ph),math.sin(th)*math.sin(ph),math.cos(th))))
        faces.append(tuple(range(z0,z0+4)));indices.append((i//3+j//7)%4)
cap=v3.mesh('Northern Shkadov cap, near side cut away',verts,faces,foil)
for face,idx in zip(cap.data.polygons,indices):face.material_index=idx
v3.solar_sphere()
earth=Vector(anchors['Earth'])
moon=earth+Vector((.89,0,.456)).normalized()*c['moon_spacing']
sphere('Moon',moon,c['display_radius']['Moon'],v3.principled('Moon surface',(.54,.55,.52),.05,.7,.13))
anchors['Moon']=tuple(moon)
anchors['Sun']=(0,0,0)
anchors['Cap']=verts[3*len(verts)//4]
anchors['Lanes']=ring(c['bands'][-1][1],c['inc'])[168]
anchors['Generator']=ring(c['active'],c['inc'])[210]
anchors['Station']=(0,0,c['station'])
station_m=json.loads((v3.EXPORTS/'station_v3_bom.json').read_text())['nominal_axial_span_km']*1000
axis_scale=c['station_scale']*c['station_span']/station_m
v3.import_asset('station',Matrix.Translation(Vector(anchors['Station'])) @ Matrix.Rotation(-math.pi/2,4,'Y') @ Matrix.Scale(axis_scale,4))
v3.tubes('North engine axis',[[Vector((0,0,0)),Vector(anchors['Station'])]],.0012,blue)
projection=v3.render(s,'geometry',span,anchors)
(work/'anchors.json').write_text(json.dumps(projection))
