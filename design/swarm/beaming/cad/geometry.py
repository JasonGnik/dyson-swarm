"""Named analytic solids and material batches; derived from v3 station's assembly/export pipeline."""
from collections import defaultdict
from functools import lru_cache
from math import cos, sin, radians, pi
import numpy as np
import trimesh
from build123d import Axis, Box, Color, Compound, Face, Plane, Pos, Rot, Solid, Vector, Wire, export_step, import_step
from detail import PALETTE

@lru_cache(maxsize=4096)
def primitive(kind, size):
    if kind=='box':
        return Box(*size)
    if kind=='channel':
        l,w,h = size
        gauge = min(w,h)*.09
        return Box(l,w,h)-Box(l*1.01,w-2*gauge,h-2*gauge)
    if kind=='sector':
        inner,outer,height,angle = size
        profile = Face(Wire.make_polygon([(inner,0,0),(outer,0,0),(outer,0,height),(inner,0,height)]))
        return Solid.revolve(profile,angle,Axis.Z)
    if kind=='rod':
        radius,length = size
        return Solid.make_cylinder(radius,length)
    raise ValueError(kind)

class Model:
    def __init__(self, name, rows):
        self.name=name
        self.rows=rows
        self.groups=defaultdict(list)
        self.instances=defaultdict(set)
        self.draw=defaultdict(list)

    def item(self, name, i=0):
        self.group=f'{name}~{i+1:02d}'
        self.instances[name].add(i)

    def add(self, shape, surface, label):
        self.groups[self.group].append((shape,surface,label))

    def box(self, point, size, surface, label='panel', rot=0, hollow=False):
        shape = primitive('channel' if hollow else 'box',tuple(size))
        self.add(Pos(*point)*Rot(0,0,rot)*shape, surface,label)

    def rod(self, a,b,r, surface,label='tube'):
        v=Vector(b)-Vector(a)
        shape=Solid.make_cylinder(r,v.length,Plane(origin=a,z_dir=v))
        self.add(shape,surface,label)

    def sector(self, r,R,h,z,angle,start, surface,label):
        self.add(Pos(0,0,z)*Rot(0,0,start)*primitive('sector',(r,R,h,angle)),surface,label)

    def trim(self, point, size, surface, rot=0):
        mesh=trimesh.creation.box(extents=size)
        mesh.apply_transform(trimesh.transformations.rotation_matrix(radians(rot),[0,0,1]))
        mesh.apply_translation(point)
        self.draw[(self.group,surface)].append(mesh)

    def export(self, folder, step=True):
        scene=trimesh.Scene()
        scene.metadata.update(revision="r2",assembly=self.name,status="UNVERIFIED concept CAD - swarm v2 (r2)")
        branches=[]
        count=0
        boxes=[]
        for part,solids in self.groups.items():
            kids=[]
            batches=defaultdict(list)
            for j,(shape,style,label) in enumerate(solids):
                if step:
                    # build123d scales about a shape's local placement. Scale its separate
                    # world translation too, including placements on rotation-only shapes.
                    s=Pos(*(shape.location.position*999))*shape.scale(1000)
                    source=shape.bounding_box()
                    bounds=np.array([tuple(source.min),tuple(source.max)])
                    boxes.append(bounds)
                    after=s.bounding_box()
                    assert np.allclose([tuple(after.min),tuple(after.max)],bounds*1000,atol=.005,rtol=0), label
                    s.label=f'{label} {j+1:03d}'
                    s.color=Color(*[c/255 for c in bytes.fromhex(PALETTE[style][0])])
                    kids.append(s)
                    count+=len(s.solids())
                verts,faces=shape.tessellate(.0005,.14)
                batches[style].append(trimesh.Trimesh(vertices=[tuple(v) for v in verts],faces=faces,process=False))
            if step:
                spec=next(r for r in self.rows if r['name']==part.split('~')[0])
                branches.append(Compound(label=f"{part} [{spec['material']}]",children=kids))
            for (grp,style), meshes in self.draw.items():
                if grp==part:
                    batches[style].extend(meshes)
            for style,meshes in batches.items():
                mesh=trimesh.util.concatenate(meshes)
                color,metal,rough=PALETTE[style]
                mesh.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
                    name=style,baseColorFactor=[*[round(255*((v/255+.055)/1.055)**2.4) if v>10 else round(v/12.92) for v in bytes.fromhex(color)],255],metallicFactor=metal,roughnessFactor=rough))
                mesh.apply_transform(trimesh.transformations.rotation_matrix(-pi/2,[1,0,0]))
                node=f'{part}|{style}'
                scene.add_geometry(mesh,node_name=node,geom_name=node)
        target=folder/self.name
        scene.export(target.with_suffix('.glb'))
        reload=trimesh.load(target.with_suffix('.glb'),force='scene',process=False)
        assert len(reload.geometry)==len(scene.geometry)
        if not step:
            return
        for row in self.rows:
            assert len(self.instances[row['name']])==row['count'], (row,self.instances[row['name']])
        assert export_step(Compound(label=f"{self.name} - swarm v2 (r2)",children=branches),target.with_suffix('.step'))
        opened=import_step(target.with_suffix('.step'))
        source=np.array(boxes)
        expected=[source[:,0].min(axis=0),source[:,1].max(axis=0)]
        actual=opened.bounding_box()
        assert np.allclose([tuple(actual.min),tuple(actual.max)],np.array(expected)*1000,atol=.01,rtol=0), self.name
        # STEP exporters can flatten labels or reorder children. Compare the full
        # multiset of solid bounding boxes, so a correctly sized misplaced part fails.
        solids=opened.solids()
        assert len(solids)==len(boxes)
        re_boxes=[]
        for solid in solids:
            bb=solid.bounding_box()
            re_boxes.append(np.array([tuple(bb.min),tuple(bb.max)])/1000)
        from scipy.spatial.distance import cdist
        from scipy.optimize import linear_sum_assignment
        error=cdist(source.reshape(-1,6),np.array(re_boxes).reshape(-1,6),'chebyshev')*1000
        match=linear_sum_assignment(error)
        max_error=float(error[match].max())
        assert max_error<.015, (self.name,max_error)
        assert len(solids)==count and all(s.is_valid for s in solids), (self.name,count,len(solids))
        return dict(STEP_valid_solids=len(solids),STEP_max_solid_bound_error_mm=max_error,GLB_meshes=len(reload.geometry),
                    CAD_size_xyz_m=[round(n/1000,6) for n in opened.bounding_box().size],
                    installed_kg=sum(r['count']*r['unit_kg'] for r in self.rows),parts=self.rows)

def polar(r,deg,z):
    a=radians(deg)
    return (r*cos(a),r*sin(a),z)

def crate(model,point,size,finish='gold'):
    """Chamfered-equipment appearance via separate clamp rails and lid flanges."""
    x,y,z=point
    l,w,h=size
    # An octagonal planform leaves room for the corner clamp rails.
    L,W=l*.485,w*.485
    corner=min(l,w)*.085
    ring=[(-L+corner,-W),(L-corner,-W),(L,-W+corner),(L,W-corner),
          (L-corner,W),(-L+corner,W),(-L,W-corner),(-L,-W+corner)]
    outline=Face(Wire.make_polygon([(a,b,0) for a,b in ring]))
    model.add(Pos(x,y,z-h*.455)*Solid.extrude(outline,(0,0,h*.91)),finish,'sealed chamfered housing')
    for sign in (-1,1):
        for k in range(4):
            model.box((x+(k-1.5)*l*.205,y+sign*w*.486,z),(l*.16,w*.008,h*.63),finish,'removable service cover')
            for j in (-1,1):
                model.trim((x+(k-1.5)*l*.205+l*.064*j,y+sign*w*.492,z+h*.25),(l*.015,w*.01,h*.025),'aluminum')
        # Captive handles mounted to the clamp rail on each short end.
        ex=x+sign*l*.482
        for v in (-1,1):
            model.rod((x+sign*l*.46,y+v*w*.22,z),(ex,y+v*w*.22,z),min(w,h)*.03,'titanium','handle standoff')
        model.rod((ex,y-w*.22,z),(ex,y+w*.22,z),min(w,h)*.03,'titanium','handle')

    for side in (-1,1):
        model.box((x,y,z+h*(.458 if side>0 else -.475)),(l,w,h*.05),'aluminum','edge flange')
        for sign in (-1,1):
            model.trim((x+side*l*.435,y+sign*w*.49,z),(l*.045,w*.032,h*.91),'titanium')
    for sign in (-1,1):
        for other in (-1,1):
            u=x+sign*l*.46
            v=y+other*w*.44
            model.rod((u,v,z+h*.483),(u,v,z+h*.5),min(l,w)*.014,'titanium','lid fastener')
    for i in range(9):
        model.trim((x+l*(i-4)*.091,y,z+h*.489),(l*.012,w*.84,h*.012),'titanium')
    for i in range(6):
        for sign in (-1,1):
            model.trim((x+(i-2.5)*l*.16,y+sign*w*.45,z+h*.492),(l*.019,w*.025,h*.016),'gold')
