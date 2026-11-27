"""Native millimetre STEP assemblies, material-grouped metre GLBs and mass reconciliation."""
from collections import Counter
from functools import lru_cache
import shutil,sys
from build123d import Color, Plane, Solid, import_step
from OCP.gp import gp_Trsf
from OCP.IFSelect import IFSelect_ReturnStatus
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.STEPControl import STEPControl_StepModelType
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDocStd import TDocStd_Document
from OCP.TopLoc import TopLoc_Location
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorType
from OCP.XCAFApp import XCAFApp_Application
from stage import *

@lru_cache(None)
def solid(kind,size):
    v=np.array(size)*1000
    if kind=='box':return Solid.make_box(*v,Plane(origin=tuple(-v/2)))
    if kind=='sphere':return Solid.make_sphere(v[0])
    r,h,bore=v;p=Plane(origin=(0,0,-h/2));s=Solid.make_cylinder(r,h,p)
    return s.cut(Solid.make_cylinder(bore,h,p)) if bore else s

def location(m):
    t=gp_Trsf();v=m[:3].copy();v[:,3]*=1000;t.SetValues(*v.ravel());return TopLoc_Location(t)

def export(group,path):
    st=TCollection_ExtendedString;app=XCAFApp_Application.GetApplication_s()
    doc=TDocStd_Document(st('XmlOcaf'));app.NewDocument(st('MDTV-XCAF'),doc);app.InitDocument(doc)
    XCAFDoc_DocumentTool.SetLengthUnit_s(doc,.001)
    tree=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main());colors=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    parts={};groups={};counts=Counter()
    def named(n,k):
        TDataStd_Name.Set_s(n,st(k));return n
    def walk(g):
        if id(g) in groups:return groups[id(g)]
        node=named(tree.NewShape(),g.name);total=0
        for s in g.shapes:
            if not s.step:continue
            key=(s.kind,s.size,s.mat,s.name)
            if key not in parts:
                label=named(tree.NewShape(),s.name+' ['+s.mat+']');body=solid(s.kind,s.size)
                assert body.is_valid
                tree.SetShape(label,body.wrapped)
                cols=[v/255 for v in color(s.mat)[:3]];colors.SetColor(label,Color(*cols).wrapped,XCAFDoc_ColorType.XCAFDoc_ColorGen)
                parts[key]=label
            counts[s.name]+=1;named(tree.AddComponent(node,parts[key],location(s.matrix)),s.name+' '+str(counts[s.name]));total+=1
        for j,(child,m) in enumerate(g.children):
            sub,n=walk(child);named(tree.AddComponent(node,sub,location(m)),f'{child.name} {j+1}');total+=n
        groups[id(g)]=(node,total);return node,total
    _,expected=walk(group);tree.UpdateAssemblies()
    writer=STEPCAFControl_Writer();writer.SetNameMode(True);writer.SetColorMode(True)
    assert writer.Transfer(doc,STEPControl_StepModelType.STEPControl_AsIs)
    assert writer.Write(str(path))==IFSelect_ReturnStatus.IFSelect_RetDone
    opened=import_step(path);n=len(opened.solids());assert expected==n,(path,expected,n)
    return dict(expected_solids=expected,reopened_solids=n,unique_part_definitions=len(parts),
                reopened_bounds_mm=[list(opened.bounding_box().min),list(opened.bounding_box().max)])

def main():
    work=Path(sys.argv[1]);EXPORT.mkdir(exist_ok=True)
    docs={}
    for asset,view in [('industrial_generator','generator'),('industrial_compute','hero'),('pilot_generator','pilot'),('pilot_compute','pilot_host'),('compute_host','compute_host'),('service_witness','detail_transmitter')]:
        g=assembly(view)
        if view=='compute_host':
            # Incremental host consists of two leaves, protected root and converters. Flight bus belongs to generator.
            g.children=[(c,m) for c,m in g.children if c.name=='Compute leaf']
            # Root hardware is already present as top-level solids.
        target=EXPORT/(asset+'.step');docs[asset]=export(g,target)
        if view=='compute_host':glb(g,EXPORT/(asset+'.glb'))
        else:shutil.copyfile(work/(view+'.glb'),EXPORT/(asset+'.glb'))
        scene=trimesh.load_scene(EXPORT/(asset+'.glb'));assert len(scene.geometry)>0
        docs[asset]['glb_mesh_groups']=len(scene.geometry)
    for label in ['G','U1']:
        g=rack(label);asset='rack_'+label
        docs[asset]=export(g,EXPORT/(asset+'.step'));glb(g,EXPORT/(asset+'.glb'))
    for asset,make in [('si_coupon',bonded_pair),('compute_tile',installed_tile),('mg_propulsion_pod',pod),('photon_vane',vane)]:
        g=make()
        docs[asset]=export(g,EXPORT/(asset+'.step'))
        glb(g,EXPORT/(asset+'.glb'))
    # Inspect the native STEP bounds and glTF metre bounds independently. The
    # glTF Y-up system maps native Z to +Y and native Y to -Z.
    for asset,record in docs.items():
        scene=trimesh.load_scene(EXPORT/(asset+'.glb'))
        record['glb_mesh_groups']=len(scene.geometry)
        steps=np.diff(np.asarray(record['reopened_bounds_mm']),axis=0)[0]/1000
        extents=scene.extents[[0,2,1]]
        assert np.isfinite(extents).all() and np.all(extents>0)
        if asset in ('industrial_generator','industrial_compute','pilot_generator','pilot_compute'):
            for span in (steps[0],extents[0]):
                expected=2*VANE_CX+VANE_SIDE if asset.startswith('industrial') else 2*XTIP
                assert expected-.01 < span < expected+.10,(asset,span)
            if asset.endswith('compute'):
                assert np.isclose(steps[1],2*(LEAF_ROOT+LEAF_COLS*TILE_SIDE),atol=.006)
                if asset.startswith('industrial'):
                    assert 2*MAST[0] < steps[2] < 2*MAST[0]+.5
                else:assert np.isclose(steps[2],LEAF_ROWS*TILE_SIDE,atol=.006)
        if asset.startswith('rack_'):
            assert np.allclose(steps,RACK,atol=.0001) and np.allclose(extents,RACK,atol=.001),(asset,extents)
        record['glb_extents_native_xyz_m']=extents.tolist()
    checks={}
    for label,item,rows,k in [('industrial',I,I['parts'],'mass_kg'),('pilot',E,E['parts'],'mass_kg'),('host',H,H['parts'],'host_increment_kg'),('racks',NEST,NEST['packaging_parts'],'packaging_kg')]:
        value=sum(Q_(p['mass_kg'],'kg') for p in rows);assert abs((value-Q_(item[k],'kg')).to('g').m)<.01
        checks[label]=value.to('kg').m
    assert abs((4*Q_(W,'m')*Q_(L,'m')-Q_(I['area_m2'],'m^2')).m)<1e-8
    assert abs(4*W*L/PITCH**2-PART['Diced active cells']['count'])<1e-8
    assert max(abs(I['operating_point'][k]) for k in ['panel_residual_W','rack_residual_W'])<.001
    for k,item,rows in [('witness_source',WIRE,[p for p in WIRE['parts'] if p['subsystem']=='source']),
                        ('witness_receiver',WIRE,[p for p in WIRE['parts'] if p['subsystem']=='receiver'])]:
        value=sum(q['mass_kg'] for q in rows)
        assert abs(value-item['baseline_generator_increment_kg' if k.endswith('source') else 'matched_receiver_increment_kg'])<1e-8
        checks[k]=value
    dispatched=Q_(I['P_bus_dispatched_W'],'W')
    assert Q_(I['P_named_load_W'],'W')<dispatched<Q_(I['P_wired_bus_W'],'W')
    assert np.isclose(H['active_packages'],count('Radiating tile faceplate')*64)
    assert WIRE['scenarios'][1]['net_rail_W']>=WIRE['scenarios'][1]['logger_load_W']
    assert digest()==read(work/'inputs.json'),'Source changed after geometry staging'
    assert np.isclose(I['materials_by_mass_kg'].get('Xe',0),0)
    assert I['propellant_material']=='Mg' and np.isclose(I['propellant_kg'],PART['Magnesium feedstock']['mass_kg'])
    assert np.isclose(I['solar_trim_area_m2'],count('Vane reflective foil')*VANE_SIDE**2)
    bom=dict(revision='R2 family with current-grade R3 industrial article',input_sha256=digest(),materials=NEST['material_recipes'],
             mass_basis='Designer procurement masses. Envelopes, diagram sections and render hardware are excluded from mass accounting. Select one generator. Rack U2 uses the U1 article.',
             industrial_generator=I['parts'],industrial_localized_reference=LOCAL['reference'],pilot_generator=E['parts'],compute_host=H['parts'],
             packaging_for_three_racks=NEST['packaging_parts'],optional_wireless=WIRE['parts'],
             reconciled_mass_kg=checks,assemblies=docs)
    (EXPORT/'collector_bom.json').write_text(json.dumps(bom,indent=2)+'\n')
    print(json.dumps(docs,indent=2))
if __name__=='__main__':main()
