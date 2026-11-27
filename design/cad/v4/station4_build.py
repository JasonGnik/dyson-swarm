"""Build the future electric research station with build123d. Construction units are km."""

from collections import defaultdict
from itertools import pairwise
import json
from math import pi, cos, sin, radians
import sys

from build123d import Axis, Box, Color, Compound, Face, Plane, Pos, Solid, Vector, Wire
from build123d import export_step, import_step
import numpy as np
from OCP.BRepCheck import BRepCheck_Analyzer
import trimesh

import station4_detail as S
from v4_params import EXPORTS, ledger, P

D = S.D


def profile(points, angle=360):
    return Solid.revolve(Face(Wire.make_polygon([(x, r, 0) for x, r in points])),
                         angle, Axis.X)


def rgba(material):
    color = bytes.fromhex(S.MATERIALS[material][0])
    return [*color, 255]


class Assembly:
    def __init__(self):
        self.groups = defaultdict(list)
        self.group = ""

    def add(self, shape, part, material):
        shape.label = f"{part} {1 + sum(p == part for _, p, _ in self.groups[self.group]):03d}"
        shape.color = Color(*[value / 255 for value in rgba(material)])
        self.groups[self.group].append((shape, part, material))

    def sector(self, points, arc, theta, part, material):
        # Six formed flats per service panel. Straight generators keep the
        # cut ends planar when kilometre parts are serialized in millimetres.
        wires = []
        angles = [theta + radians(arc) * i / S.LINER_FLATS for i in range(S.LINER_FLATS + 1)]
        for x in sorted({point[0] for point in points}):
            inner, outer = sorted(r for px, r in points if px == x)
            section = [(x, r*cos(a), r*sin(a)) for r, seq in
                       ((inner, angles), (outer, reversed(angles))) for a in seq]
            wires.append(Wire.make_polygon(section))
        self.add(Solid.make_loft(wires, ruled=True), part, material)

    def ring(self, x, inner, outer, width, part, material):
        left, right = x - width / 2, x + width / 2
        self.add(profile([(left, inner), (right, inner), (right, outer), (left, outer)]),
                 part, material)

    def hoop(self, x, radius, gauge, part, material):
        self.add(Solid.make_torus(radius, gauge, Plane(origin=(x, 0, 0), z_dir=(1, 0, 0))),
                 part, material)

    def rod(self, start, end, diameter, part, material=S.TI, bore=0):
        vector = Vector(end) - Vector(start)
        plane = Plane(origin=start, z_dir=vector)
        body = Solid.make_cylinder(diameter / 2, vector.length, plane)
        if bore:
            body -= Solid.make_cylinder(bore / 2, vector.length, plane)
        self.add(body, part, material)

    def node(self, point, size, part, material=S.SILVER):
        self.add(Pos(*point) * Solid.make_sphere(size), part, material)

    def box(self, point, size, part, material, theta=0):
        self.add((Pos(*point) * Box(*size)).rotate(Axis.X, theta * 180 / pi), part, material)

    def duct(self, path, diameter, part, material, bore=0):
        if bore:
            # A swept annulus at each mitre leaves an open lumen through bends.
            from build123d import Transition
            route = Wire.make_polygon(path, close=False)
            plane = Plane(origin=path[0], z_dir=Vector(path[1]) - Vector(path[0]))
            annulus = Face(Wire.make_circle(diameter/2, plane),
                           [Wire.make_circle(bore/2, plane)])
            self.add(Solid.sweep(annulus, route, transition=Transition.RIGHT), part, material)
            return
        for start, end in pairwise(path):
            self.rod(start, end, diameter, part, material, bore=bore)
        for point in path[1:-1]:
            self.node(point, diameter * .54, f"{part} elbow", material)




def main():
    from antenna_export import write_glb
    from pathlib import Path
    station=Assembly()
    for fn in (S.intake,S.manifold,S.channels,S.platforms):fn(station)
    scene=trimesh.Scene(); shells=[]; step=[]; counts={}
    for group,parts in station.groups.items():
        print(group,len(parts),flush=True)
        by_mat=defaultdict(list); children=[]; counts[group]={}
        for solid,name,mat in parts:
            v,f=solid.tessellate(.02,.26)
            mesh=trimesh.Trimesh(vertices=[tuple(t) for t in v],faces=f,process=False)
            by_mat[(mat,name)].append(mesh)
            counts[group][name]=counts[group].get(name,0)+1
            # Keep major hardware, module topology, both spare feeds and complete ports.
            if not any(s in name.lower() for s in ['bead','saddle','diagonal','lid rib','heat pipe','winding collar','spacer','rail','harness','lattice node']):
                q=solid.scale(1e6);q.label=solid.label;q.color=solid.color;children.append(q)
        step.append(Compound(label=group,children=children))
        for (mat,name),meshes in by_mat.items():
            mesh=trimesh.util.concatenate(meshes);mesh.apply_scale(1000)
            shells.append(mesh); _,metal,rough=S.MATERIALS[mat]
            mesh.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
                name=mat,baseColorFactor=rgba(mat),metallicFactor=metal,roughnessFactor=rough))
            scene.add_geometry(mesh,geom_name=group+' | '+name,node_name=group+' | '+name)
    stem=EXPORTS/'station4_v4'
    write_glb(scene,stem.with_suffix('.glb'))
    stl=trimesh.util.concatenate(shells);stl.apply_scale(1000);stl.export(stem.with_suffix('.stl'))
    assert export_step(Compound(label='Future electric station / representative cell sector',children=step),stem.with_suffix('.step'))
    reopened = import_step(stem.with_suffix('.step'))
    assert BRepCheck_Analyzer(reopened.wrapped).IsValid()
    assert all(BRepCheck_Analyzer(s.wrapped).IsValid() for s in reopened.solids())
    assert len(reopened.solids()) == sum(len(q.children) for q in step)
    tmp=Path('/tmp/cad1-review/assets');tmp.mkdir(parents=True,exist_ok=True)
    for file,groups in [('station4_channels',['Pair P10','Spare S01','Spare S02']),('station4_platform',['Warm independent platform'])]:
        subset=scene.copy()
        subset.delete_geometry([k for k in subset.geometry if not any(k.startswith(g+' |') for g in groups)])
        write_glb(subset,tmp/(file+'.glb'))
    # One warm supply joint at its native coordinates. Keep the two tube ends
    # and fasteners, trim long upstream/downstream stubs for the detail view.
    joint=trimesh.Scene()
    parts=station.groups['Warm independent platform']
    for idx,(solid,name,mat) in enumerate(parts):
        if not any(k in name for k in ('isolation fitting','10 m pumped','bellows','Bellows','tie stud')):
            continue
        center=solid.center()
        if abs(center.X-(1.7+.52))>.02: continue
        clip=Pos(2.22,12.595,.13)*Box(.02,.028,.02)
        trimmed=solid.intersect(clip)
        if not trimmed: continue
        vs,fs=trimmed[0].tessellate(.00004,.18)
        mesh=trimesh.Trimesh(vertices=np.array([tuple(v) for v in vs])*1000,faces=fs,process=False)
        _,metal,rough=S.MATERIALS[mat]
        mesh.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
            name=mat,baseColorFactor=rgba(mat),metallicFactor=metal,roughnessFactor=rough))
        joint.add_geometry(mesh,node_name=f'{name} {idx}',geom_name=f'{name} {idx}')
    assert len(joint.geometry)>=20
    write_glb(joint,tmp/'station4_joint.glb')
    summary=dict(status='FUTURE RESEARCH HARDWARE - NOT IN MISSION ASSEMBLY - 0 N credited',
        source='engine/station/out/station_mass_budget.json → reference.balanced_electric; params.yaml; station REPORT.md',
        units={'GLB':'m','STL':'mm','STEP':'mm'},future_reference_radius_AU=S.ENGINE['radius_AU'],
        mass_items_kg=S.BAL['mass_kg'],full_formation_mass_kg=S.BAL['sized_mass_kg'],credited_mission_thrust_N=0,
        hardware_counts=counts,step_solids=sum(len(q.children) for q in step),
        representation='V3 magnetic intake envelopes retained as a representative local layout. Ten paired logical channel types and two return spares shown once each. Full E3 intake and radiator fields are distributed across the formation.',
        intake_radius_m=S.BAL['intake']['radius_m'],warm_area_m2=S.BAL['warm_radiator_area_m2'],hot_area_m2=S.BAL['hot_radiator_area_m2'],
        radiator_temperature_K=[S.TH['warm_K'],S.TH['hot_K']],solar_projection=S.TH['solar_projection'],sky_fraction=S.TH['sky_fraction'],
        pumped_port_gap_m=S.HOSE_KM*1000,return_reserve_fraction=S.TH['return_margin'],fault=S.FD,
        assumptions='Representative platform sources are local. Hose motion, thermal margins, pump routing and local formation force remain unqualified. Dry-plant trips do not establish loaded restart. No fusion or species separation.')
    (stem.with_suffix('.bom.json')).write_text(json.dumps(summary,indent=2)+'\n')
if __name__=='__main__':main()
