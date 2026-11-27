"""Named STEP and glTF assemblies, plus validation. Run with design Python."""
from collections import Counter,defaultdict
from functools import lru_cache
from math import pi
import sys
import numpy as np
import trimesh
from build123d import Axis, Color, Compound, Face, Location, Plane, Pos, Solid, Wire, export_step, import_step
from geometry import *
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
    if kind=='box':return trimesh.creation.box(size)
    if kind=='cyl':return trimesh.creation.cylinder(radius=size[0],height=size[1],sections=16)
    if kind=='torus':return trimesh.creation.torus(major_radius=size[0],minor_radius=size[1],major_sections=32,minor_sections=6)
    if kind=='sphere':return trimesh.creation.uv_sphere(radius=size[0],count=(14,20))
    v,f=proto(kind,size).tessellate(8,.34)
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
        m=mesh(kind,size)
        xf=trimesh.transformations.euler_matrix(*np.deg2rad(rot))
        vertices=m.vertices@xf[:3,:3].T+np.array(at)
        render[group,mat].append((vertices,m.faces))
    scene=trimesh.Scene()
    for (group,mat),meshes in render.items():
        v,f=trimesh.util.append_faces([v for v,_ in meshes],[f for _,f in meshes]);m=trimesh.Trimesh(v,f,process=False)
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
    if sys.argv[1:]==['rack_detail']:
        export(rack_detail(),WORK/'rack_detail',False)
        return
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('names',nargs='*')
    args=parser.parse_args()
    def stack():return combine(stacked(),lander(),(0,0,STATION_Z[-1]))
    def pods():
        g=Geometry()
        for x,h in [(-3,True),(3,False)]:
            g.part('hydro' if h else 'store','tandem pair')
            pod(g,x,0,0,h,True)
            g.part('isolation','engine isolation station');engine(g,(x,0,-2.2 if h else -1.3),HY_ED if h else ST_ED,HY_EH if h else ST_EH,not h)
        return g
    def portkit(orbital):
        g=export_port()
        g.items=[row for row in g.items if (row[0]=='orbiter')==orbital]
        return g
    funcs={'optional_port':lambda:portkit(False),'optional_receiver':lambda:portkit(True),'seed_transporter':stack,'landing_platform':lambda:lander(True),'staging_station':station,
           'lane_service_unit':generator,'near_earth_service':lambda:generator(False),'stand_off_service':lambda:generator(False,FEEDER),
           'sep_pod':sep,'paired_freight':packed,'tank_sections':pods,'public_fleet':public_ships}
    if not args.names:
        export(rack_detail(),WORK/'rack_detail',False)
    for n in args.names or funcs:
        g=funcs[n]()
        print(n,len(g.items),flush=True)
        to_step=n not in ('public_fleet','tank_sections')
        result=export(g,(EXPORT if to_step else WORK)/n,to_step)
        if result:
            (WORK/(n+'_inventory.json')).write_text(json.dumps(result,indent=2))
    if all((WORK/(n+'_inventory.json')).exists() for n in list(funcs)[:-2]):
        mass=sum(x['stage_dry_t']+x['prop_t'] for x in STAGES)+STAGES[-1]['downstream_t']
        assert abs(Q_(mass-S['LEO_t'],'t').to('kg').magnitude)<.001
        assert sum(x['kg'] for x in CARGO['useful_equipment_layout'])==10000
        data=dict(revision='r2',status=STATUS,generation=B['generation'],inputs_sha256=hashes(),units={'STEP':'mm','GLB':'m, Y-up'},
                  optional_export=D['mercury_to_ring'],extra_feeder_kg=BEAM['feeder_installed_kg'],source_bom=B,departure_kg=mass*1000,stage_breakdown=STAGES,LOG_station=S['assembly']['orbital_station_t'],
                  landed_workshop=CARGO,stage_datums_m=STATION_Z,stage_outer_radii_m=STAGE_R,stage1_cold_load_kW=S['assembly']['cold_power_kW'],
                  scope='One copy of the lane flight article is exported. Two fly. Station and ground scenes have independent custody. No mass inferred from CAD volume.',
                  step_reopen={n:load(WORK/(n+'_inventory.json')) for n in list(funcs)[:-2]})
        data['module_families']={
            'hydrolox':{'external_diameter_m':HY_D,'tandem_length_m':HY_L,'pitch_m':HY_P,
                       'materials':'Al-Li shells, MLI, CFRP/Al truss, metal-sealed disconnects',
                       'design_capacity_t':12,'engine_diameter_height_m':[HY_ED,HY_EH],
                       'engine_material':'illustrative nickel-alloy chamber, refractory nozzle and metal gimbal'},
            'storable':{'external_diameter_m':ST_D,'tandem_length_m':ST_L,'pitch_m':ST_P,
                       'materials':'Ti shell, MMH/MON-3 management devices, Al/Ti truss, MLI, He feed package',
                       'design_capacity_t':10,'engine_diameter_height_m':[ST_ED,ST_EH]},
            'stage_common':{'avionics_power_thermal_t':STAGES[0]['component_t']['avionics_power_and_thermal'],
                            'separation_t':STAGES[0]['component_t']['separation_ring']}}
        data['drawn_pose']={'lander_tank_radius_m':LAND_R,'feeder_extra_span_m':FEEDER,
                            'deck_floor_m':FLOOR,'landing_pad_radius_m':HAND['stability_half_foot_base_m'],
                            'isolated_support_and_packaging_masses_in_parent_allocations':True}
        (EXPORT/'cad_bom.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':main()
