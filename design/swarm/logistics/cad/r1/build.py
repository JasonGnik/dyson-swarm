"""Named STEP and glTF assemblies, plus validation. Run with design Python."""
from collections import Counter,defaultdict
from functools import lru_cache
from math import pi
import sys
import numpy as np
import trimesh
from build123d import Axis, Color, Compound, Face, Location, Plane, Pos, Solid, Wire, export_step, import_step
from geometry import vehicles,fleet
from detail import *

sys.path.insert(0,str(ROOT/'calcs'))
from swarm_common import Q_
EXPORT.mkdir(exist_ok=True)
WORK.mkdir(exist_ok=True)

@lru_cache(None)
def proto(kind,size):
    # CAD kernel coordinates are millimetres. Mesh coordinates are converted to metres below.
    a=np.array(size,dtype=float)*1000
    if kind=='profile':
        path=[(r,0,z) for r,z in a]
        return Solid.revolve(Face(Wire.make_polygon(path)),360,Axis.Z)
    if kind=='fin':
        s,hh,ww=size
        face=Face(Wire.make_polygon([(1000*x,-140,1000*z) for x,z in [(0,0),(s*ww,.12*hh),(s*.85*ww,.67*hh),(0,hh)]]))
        return Solid.extrude(face,(0,280,0))
    if kind=='box':
        return Solid.make_box(*a,Plane(origin=tuple(-a/2)))
    if kind=='cyl':
        r,h=a
        return Solid.make_cylinder(r,h,Plane(origin=(0,0,-h/2)))
    if kind=='sphere':
        return Solid.make_sphere(a[0])
    if kind=='torus':
        return Solid.make_torus(*a)
    if kind=='halfskin':
        r,h=a
        profile=Face(Wire.make_polygon([(r,0,-h/2),(r,0,h/2),(r-38,0,h/2),(r-38,0,-h/2)]))
        return Solid.revolve(profile,180,Axis.Z)
    raise KeyError(kind)

@lru_cache(None)
def mesh(kind,size):
    v,f=proto(kind,size).tessellate(3, .19 if kind in ('sphere','profile') else .28)
    return trimesh.Trimesh(np.array([tuple(p) for p in v])*.001,f)

def color(mat):
    val,metal,rough=PAL[mat]
    return np.array([int(val[k:k+2],16)/255 for k in (0,2,4)]),metal,rough

def export(g,path,step):
    groups=defaultdict(lambda: defaultdict(list))
    render=defaultdict(list)
    solids_by_part=Counter()
    for group,name,kind,size,at,mat,rot,fine in g.items:
        # build123d Location uses intrinsic XYZ. glTF rotation below is extrinsic
        # XYZ, so use an explicit matching Z-Y-X composed placement for STEP.
        if step and not fine:
            loc=Pos(*map(float,np.array(at)*1000))*Location((0,0,0),(0,0,rot[2]))*Location((0,0,0),(0,rot[1],0))*Location((0,0,0),(rot[0],0,0))
            sh=proto(kind,size).moved(loc)
            sh.label=f'{name} - {mat} {1+len(groups[group][name]):02d}'
            sh.color=Color(*color(mat)[0],1)
            groups[group][name].append(sh)
            solids_by_part[name]+=1
        m=mesh(kind,size).copy()
        xf=trimesh.transformations.euler_matrix(*np.deg2rad(rot))
        xf[:3,3]=at
        m.apply_transform(xf)
        render[group,mat].append(m)
    scene=trimesh.Scene()
    for (group,mat),meshes in render.items():
        m=trimesh.util.concatenate(meshes)
        rgb,metal,rough=color(mat)
        lin=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
        m.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=mat,baseColorFactor=(*lin,1.),metallicFactor=metal,roughnessFactor=rough))
        m.apply_transform(trimesh.transformations.rotation_matrix(-pi/2,(1,0,0)))
        name=f'{group}__{mat}'
        scene.add_geometry(m,node_name=name,geom_name=name)
    scene.export(path.with_suffix('.glb'))
    if not step:
        return
    root=Compound(label=path.stem,children=[
        Compound(label=group,children=[Compound(label=n,children=shapes) for n,shapes in parts.items()])
        for group,parts in groups.items()])
    assert export_step(root,path.with_suffix('.step'))
    reopened=import_step(path.with_suffix('.step'))
    solids=reopened.solids()
    assert len(solids)==sum(solids_by_part.values())
    assert all(s.is_valid for s in solids)
    assert len(reopened.children)==len(groups)
    bounds=reopened.bounding_box()
    dims_m=np.array(tuple(bounds.size))*.001
    # Independent GLB reader checks metre scale and axis orientation.
    gscene=trimesh.load_scene(path.with_suffix('.glb'))
    glb_dim=gscene.extents[[0,2,1]]
    assert np.allclose(glb_dim,dims_m,atol=.16),(dims_m,glb_dim)
    return dict(solids=len(solids),valid_solids=len(solids),subgroups=len(groups),size_m=dims_m.round(4).tolist(),glb_size_m=glb_dim.round(4).tolist(),named_solid_counts=dict(solids_by_part))

def main():
    g=vehicles()
    summary={}
    for name,lunar in [('seed_transporter',False),('lunar_ascent',True)]:
        subset=type(g)()
        subset.items=[row for row in g.items if row[0].startswith('ascent')==lunar]
        summary[name]=export(subset,EXPORT/name,True)
        print(name,summary[name]['solids'],flush=True)
    export(fleet(),WORK/'fleet',False)
    area=Q_(2*N*W*L,'m^2')
    rad=Q_(count('Shadowed radiator panel')*np.prod(dims('Shadowed radiator panel')[:2]),'m^2')
    assert area==Q_(P['mission']['array_area_m2'],'m^2')
    assert rad==Q_(P['mission']['radiator_area_m2'],'m^2')
    dry=M['design_dry_t']
    wet=Q_(dry['bus']+dry['lander']+M['mercury_payload_capacity_t']+sum(M['tank_load_t'][x] for x in ('xenon','MMH','MON3')),'t')
    assert abs(wet-Q_(M['NRHO_departure_wet_t'],'t'))<Q_(.001,'kg')
    assert M['radiator_net_kW']>M['thrusting_heat_rejection_kW']
    assert M['solar_bus_kW_1AU']>M['SEP_input_kW']+P['mission']['hotel_kW']
    # Verify 3-D packing, allowing coincident faces. Use the upstream clear hold.
    boxes=RACK['box_placements_name_min_xyz_size_m']
    for i,(_,c,s) in enumerate(boxes):
        c=np.array(c); end=c+s
        assert np.all(c>=0) and np.all(end<=np.array(RACK_DIMS)+1e-8)
        for _,p,t in boxes[:i]:
            assert np.any(np.minimum(end,np.array(p)+t)-np.maximum(c,p)<1e-8)
    report=dict(status='UNVERIFIED concept CAD - swarm v1',inputs_sha256=hashes(),units={'step':'mm','glb':'m, glTF Y-up'},step_reopen=summary,
                flight_hardware_bom=BOM,render_instance_counts=dict(g.instances),rack_01=RACK,
                drawing_materials=PAL,checks=dict(pv_area_m2=float(area.magnitude),radiator_area_m2=float(rad.magnitude),
                cruise_wet_kg=wet.to('kg').magnitude,radiator_headroom_kW=M['radiator_net_kW']-M['thrusting_heat_rejection_kW'],
                electrical_headroom_at_1AU_kW=M['solar_bus_kW_1AU']-M['SEP_input_kW']-P['mission']['hotel_kW'],rack_boxes=len(boxes)),
                caveats='Vendor masses and envelopes are LOG allocations. Sub-solids split a line item visually. No mass inferred from CAD volume. Rack frame represents support hardware within the interfaces, with no separately allocated mass. Surface dress is GLB-only. Public reference fleet is comparative scenery.')
    (EXPORT/'cad_bom.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['checks'],flush=True)
if __name__=='__main__':
    main()
