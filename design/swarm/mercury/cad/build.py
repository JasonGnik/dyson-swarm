"""Build123d assembly in mm. Tessellate the same solids in metres for glTF."""
from functools import lru_cache
import json
from math import pi
from pathlib import Path
import sys
import numpy as np
from build123d import Axis, Color, Face, Location, Pos, Solid, Wire, import_step
import trimesh
from trimesh.transformations import rotation_matrix
import detail as d

sys.path.insert(0,str(d.SUB.parent/'calcs'))
from swarm_common import Q_, C, save_json

OUT=d.HERE/'exports'
def grade(x,y):
    """Level crest at process and freight halls, transitioning to a 3 degree grade."""
    return -np.tan(np.radians(3))*(max(0,y-104)+min(0,y-60))

def place(p):
    x,y,z,*degrees=p
    return d.tf((x,y,z+grade(x,y)),degrees or (0,0,0))

@lru_cache(maxsize=None)
def solid(key):
    if key[0]=='box':
        _,l,w,h,f=key
        r=min(l,w)*f
        xy=[(-l/2+r,-w/2),(l/2-r,-w/2),(l/2,-w/2+r),(l/2,w/2-r),(l/2-r,w/2),(-l/2+r,w/2),(-l/2,w/2-r),(-l/2,-w/2+r)]
        wire=Wire.make_polygon([(1000*x,1000*y,-500*h) for x,y in xy],close=True)
        return Solid.extrude(Face(wire),(0,0,1000*h))
    _,profile,arc=key
    wire=Wire.make_polygon([(r*1000,0,z*1000) for r,z in profile],close=True)
    return Solid.revolve(Face(wire),arc,Axis.Z)

@lru_cache(maxsize=None)
def mesh(key):
    v,f=solid(key).tessellate(.7,.19)
    return trimesh.Trimesh(vertices=np.asarray([tuple(p) for p in v])/1000, faces=f)

def color(mat):
    return list(bytes.fromhex(d.MATS[mat][0]))+[255]

def partloc(matrix):
    from OCP.gp import gp_Trsf
    from OCP.TopLoc import TopLoc_Location
    a=matrix[:3,:].copy();a[:,3]*=1000
    t=gp_Trsf();t.SetValues(*a.ravel().tolist())
    return Location(TopLoc_Location(t))

@lru_cache(maxsize=None)
def pbr(mat):
    _,metal,rough=d.MATS[mat]
    return trimesh.visual.material.PBRMaterial(name=mat,baseColorFactor=[*((c/255/12.92 if c/255<=.04045 else ((c/255+.055)/1.055)**2.4) for c in color(mat)[:3]),1.0],metallicFactor=metal,roughnessFactor=rough)

def batches(model):
    by={}
    for item in model:
        m=mesh(item.shape).copy()
        m.apply_transform(item.pose)
        by.setdefault(item.mat,[]).append(m)
    result={}
    for mat,pieces in by.items():
        m=trimesh.util.concatenate(pieces)
        m.visual=trimesh.visual.TextureVisuals(material=pbr(mat))
        result[mat]=m
    return result

def export_scene(assets,placements,path):
    scene=trimesh.Scene()
    conv=rotation_matrix(-pi/2,[1,0,0])
    for i,(key,pose) in enumerate(placements):
        for mat,m in assets[key].items():
            gname=f'{key} / {mat}'
            node=f'{i:04d} {gname}'
            if gname not in scene.geometry:
                scene.add_geometry(m,geom_name=gname,node_name=node,transform=conv@pose)
            else:
                scene.graph.update(frame_to=node,geometry=gname,matrix=conv@pose)
    path.write_bytes(scene.export(file_type='glb'))
    return scene

class Exchange:
    """Create one XDE definition per equipment type, with unit occurrence transforms."""
    def __init__(self):
        from OCP.TDocStd import TDocStd_Document
        from OCP.TCollection import TCollection_ExtendedString as ES
        from OCP.XCAFDoc import XCAFDoc_DocumentTool
        from OCP.XCAFApp import XCAFApp_Application
        app=XCAFApp_Application.GetApplication_s()
        self.doc=TDocStd_Document(ES('XmlOcaf'))
        app.NewDocument(ES('MDTV-XCAF'),self.doc)
        app.InitDocument(self.doc)
        XCAFDoc_DocumentTool.SetLengthUnit_s(self.doc,.001)
        self.shapes=XCAFDoc_DocumentTool.ShapeTool_s(self.doc.Main())
        self.colors=XCAFDoc_DocumentTool.ColorTool_s(self.doc.Main())
        self.root=self.assembly('Mercury deployed seed')
    def name(self,label,text):
        from OCP.TDataStd import TDataStd_Name
        from OCP.TCollection import TCollection_ExtendedString
        TDataStd_Name.Set_s(label,TCollection_ExtendedString(text))
        return label
    def assembly(self,text):
        return self.name(self.shapes.NewShape(),text)
    def add_unit(self,key,leaves,poses):
        import copy
        from OCP.XCAFDoc import XCAFDoc_ColorType
        assy=self.assembly(key)
        for leaf in leaves:
            # A unique product definition preserves the label and finish per feature.
            canonical=copy.deepcopy(leaf)
            canonical.location=Location()
            label=self.name(self.shapes.AddShape(canonical.wrapped,False),leaf.label)
            self.colors.SetColor(label,leaf.color.wrapped,XCAFDoc_ColorType.XCAFDoc_ColorGen)
            self.shapes.AddComponent(assy,label,leaf.location.wrapped)
        for j,pose in enumerate(poses):
            ref=self.shapes.AddComponent(self.root,assy,partloc(pose).wrapped)
            self.name(ref,f'{key} {j+1:03d}')
    def write(self,path):
        from OCP.STEPCAFControl import STEPCAFControl_Writer
        from OCP.STEPControl import STEPControl_StepModelType
        from OCP.IFSelect import IFSelect_ReturnStatus
        self.shapes.UpdateAssemblies()
        writer=STEPCAFControl_Writer()
        writer.SetColorMode(True);writer.SetNameMode(True)
        assert writer.Transfer(self.doc,STEPControl_StepModelType.STEPControl_AsIs)
        assert writer.Write(str(path))==IFSelect_ReturnStatus.IFSelect_RetDone

def exchange_file(stem,definitions,site=False):
    """Export reusable part definitions and their placement transforms."""
    exchange=Exchange();exchange.name(exchange.root,stem)
    instances=[];assets={};expected=0;unit_count=0
    for name,model,poses in definitions:
        leaves=[]
        for j,part in enumerate(model):
            if part.fine or (site and j>0):
                continue
            shape=solid(part.shape).moved(partloc(part.pose))
            shape.label=f'{part.name} {j+1:02d} [{part.mat}]'
            shape.color=Color(*[c/255 for c in color(part.mat)])
            leaves.append(shape)
        if not leaves:raise ValueError(name)
        exchange.add_unit(name,leaves,poses)
        expected+=len(leaves)*len(poses);unit_count+=len(poses)
        assets[name]=batches(model)
        instances.extend((name,t) for t in poses)
    step=OUT/(stem+'.step');glb=OUT/(stem+'.glb')
    exchange.write(step);del exchange
    shape=import_step(step);ss=shape.solids()
    assert len(ss)==expected,(stem,len(ss),expected)
    assert all(s.is_valid for s in ss),stem
    export_scene(assets,instances,glb)
    scene=trimesh.load(glb,force='scene')
    assert len(scene.graph.nodes_geometry)==sum(len(assets[n]) for n,t in instances)
    report={'units':unit_count,'reopened_valid_solids':len(ss),'glb_meshes':len(scene.geometry),
            'glb_nodes':len(scene.graph.nodes_geometry),'bounds_m':np.asarray([list(shape.bounding_box().min),list(shape.bounding_box().max)]).tolist()}
    report['bounds_m']=(np.asarray(report['bounds_m'])/1000).tolist()
    print(stem, 'verified',len(ss),'solids',flush=True)
    return report

def boot_positions(i):
    if i==4:return [d.tf(((j-1.5)*4.65,4.1,1.14),(20,0,0)) for j in range(4)]
    points={0:(0,0,.18),1:(0,0,0),2:(0,0,0),3:(2.4,-.15,0),5:(-3.6,-2.6,0),6:(2.85,-2.8,0),7:(-2.5,-.4,0),8:(0,0,0)}
    return [d.tf(points[i])]

def make_bom(exports):
    import reference as r
    localizations={c['sku']:c for c in r.DISTRICT['new_local_SKUs']}
    cells=[]
    for item in d.ROWS:
        children=[]
        for child in item['children']:
            upgrade=localizations.get(child['sku'],{})
            frac=upgrade.get('share',float(child['material']!='P'))
            mass=child['kg_per_machine']
            children.append({**child,'reference_local_fraction':frac,'local_kg_per_machine':mass*frac})
        assert np.isclose(sum(c['kg_per_machine'] for c in children),item['each_kg'])
        count=item['count']*r.DISTRICT['r2_cell_count']
        cells.append({**item,'children':children,'regional_count':count,'regional_mass_kg':count*item['each_kg'],
                      'regional_local_kg':count*sum(c['local_kg_per_machine'] for c in children),
                      'wear':d.PARTS['wear_by_SKU'][item['id']+'-W']})
    support=[]
    for item in r.SUPPORT:
        count=r.DISTRICT['additional_support_groups']*item['count_per_group']
        support.append({**item,'regional_count':count,'regional_mass_kg':count*item['each_kg'],
                        'regional_local_kg':count*item['each_kg']*item['local_fraction']})
    regional=cells+support
    total=sum(Q_(row['regional_mass_kg'],'kg') for row in regional)
    local=sum(row['regional_local_kg'] for row in regional)
    assert total.magnitude==r.DISTRICT['district_kg']
    assert np.isclose(local,r.DISTRICT['local_content_kg'])
    site_area=Q_(r.WIDTH,'m')*Q_(r.DEPTH,'m')
    assert site_area.to('km**2').magnitude==r.DISTRICT['surface_km2']
    def alternate_lines(parts,mult):
        return [dict(article=n,count_per_set=q,set_count=mult,total_count=q*mult,each_kg=kg,total_kg=q*mult*kg,
                     material=m,envelope_m=ds,local_fraction=f) for n,q,kg,m,ds,f in parts]
    parks=alternate_lines(r.ALT['power_park_parts'],r.ALT['power_park_count'])
    clean=alternate_lines(r.ALT['clean_works_parts'],1)
    assert total.magnitude+sum(row['total_kg'] for row in parks+clean)==r.ALT['district_kg']
    area=sum(d.ROWS[i]['count']*np.prod(d.ROWS[i]['envelope_m'][:2]) for i in [25,26])*r.DISTRICT['r2_cell_count']
    aux=r.SUPPORT[5]['count_per_group']*np.prod(r.dims(r.SUPPORT[5]['dimensions'])[:2])*r.DISTRICT['additional_support_groups']
    assert area+aux==r.DISTRICT['one_sided_radiators_m2']
    heat=Q_(r.TERM['operating_heat_MW'],'MW')/Q_(r.TERM['surface_heat_flux_W_m2'],'W/m**2')
    assert np.isclose(heat.to('m**2').magnitude,r.TERM['required_one_sided_port_m2'])
    assert len(list(r.district_centres()))==r.COLS*r.ROWS+r.DISTRICT['additional_support_groups']
    mass=r.ARTICLE['industrial_generator_wet_kg']+r.ARTICLE['host_kg']+r.ARTICLE['package_source']['packaging_kg']
    assert np.isclose(mass,r.ARTICLE['industrial_packed_payload_kg'])
    cell_pv=d.ROWS[21]['count']*np.prod(d.ROWS[21]['envelope_m'][:2])
    support_pv=r.SUPPORT[4]['count_per_group']*np.prod(r.dims(r.SUPPORT[4]['dimensions'])[:2])
    assert np.isclose(cell_pv*r.DISTRICT['r2_cell_count']+support_pv*r.DISTRICT['additional_support_groups'],r.DISTRICT['surface_PV_m2'])
    cruise=r.REF['customer_energy']['regional']
    manifest=cruise['manifest_by_service_age'][0]
    fixed=sum(line[1] for line in cruise['stages'])
    tare=manifest['stage_dry_kg']-fixed
    assert tare>0 and np.isclose(mass+manifest['stage_dry_kg']+manifest['cruise_propellant_kg'],manifest['surface_departure_cargo_kg'])
    assert np.isclose(sum(row['mass_kg'] for row in r.BOOT['parts']),10_000)
    return {'revision':'r3','basis':'Regional-supply reference, installed equipment. Capital allowance and flight consignments have independent accounts.',
        'inputs_sha256':d.fingerprints(),'exports':exports,'productive_cells':cells,'support_groups':support,
        'regional_plant_kg':total.magnitude,'regional_local_kg':local,'regional_purchased_kg':total.magnitude-local,
        'regional_area_km2':site_area.to('km**2').magnitude,'regional_pv_m2':r.DISTRICT['surface_PV_m2'],
        'workshop_radiator_m2':area,'support_radiator_m2':aux,'terminal_heat_allocation_m2':heat.to('m**2').magnitude,
        'unallocated_terminal_and_berth_kg':r.REF['reference_parameters']['transport_capital_kg_per_district'],
        'alternate_additions':{'power_parks':parks,'specialty_works':clean,'inclusive_plant_kg':r.ALT['district_kg']},
        'cargo_per_consignment':r.ARTICLE,'one_way_cruise_hardware':r.REF['customer_energy']['regional']['stages'],
        'initial_dispatch_kg':{'packed_product':mass,'fixed_cruise_hardware':fixed,'cartridge_tare':tare,
                               'transfer_propellant':manifest['cruise_propellant_kg'],'gross_surface_mass':manifest['surface_departure_cargo_kg']},
        'transfer_consumable':cruise['transfer_propellant'],'pilot_boot_rack':r.BOOT,'qualified_factory_kg':max(d.RESULT['qualified_today']['accepted']['factory_mass_kg']),
        'qualified_throughput_kg_yr':d.RESULT['qualified_today']['actual_factory_and_orbit_throughput_kg_yr']}

def build():
    import reference as r
    assert d.RESULT['revision']=='r3'
    OUT.mkdir(exist_ok=True)
    exports={}
    # The 900 operating cells retain the same equipment instances and nominal envelopes.
    pos=d.site()
    seed=[(item['name'],d.build(i),[place(v) for v in pos[i]]) for i,item in enumerate(d.ROWS)]
    exports['mercury_seed']=exchange_file('mercury_seed',seed)
    positions=r.group_poses()
    exports['mercury_support_group']=exchange_file('mercury_support_group',
        [(row['part'],r.support_unit(i),[d.tf(v) for v in positions[i]]) for i,row in enumerate(r.SUPPORT)])
    regional=[(name,r.layout_block(i==1),[d.tf(xyz) for k,xyz in r.district_centres() if k==name])
              for i,name in enumerate(('Productive plot','Support group'))]
    exports['mercury_district']=exchange_file('mercury_district',regional,site=True)
    exports['mercury_boot_pilot']=exchange_file('mercury_boot_pilot',[(row['name'],model,boot_positions(i))
        for i,(row,model) in enumerate(zip(r.BOOT['parts'],r.boot_models()))])
    exports['mercury_cargo']=exchange_file('mercury_cargo',[(f'Rack {n}',r.shipping_frame(i>=2),[d.tf(((i%2)*4.35,(i//2)*2.4,0))])
        for i,n in enumerate(('G1','G2','H1','H2'))])
    exports['mercury_cruise_stage']=exchange_file('mercury_cruise_stage',r.cruise_equipment())
    exports['mercury_cooling_panel']=exchange_file('mercury_cooling_panel',[('One opened auxiliary cassette',r.auxiliary_panel(),[d.tf()])])
    save_json(OUT/'mercury_bom.json',make_bom(exports))
    print('R3 inventory and balances verified',flush=True)

def verify_delivery():
    from PIL import Image
    from stage import NAMES, RENDER_STEMS
    ledger=json.loads((OUT/'mercury_bom.json').read_text())
    assert ledger['inputs_sha256']==d.fingerprints()
    for stem,info in ledger['exports'].items():
        solids=import_step(OUT/(stem+'.step')).solids()
        assert len(solids)==info['reopened_valid_solids'] and all(s.is_valid for s in solids)
        scene=trimesh.load(OUT/(stem+'.glb'),force='scene')
        assert len(scene.graph.nodes_geometry)==info['glb_nodes']
    for k in NAMES:
        with Image.open(d.SUB.parent/'renders'/f'mercury_{RENDER_STEMS[k]}.png') as im:
            assert im.size==(1920,1080);im.verify()
    print(f"{len(ledger['exports'])} STEP/GLB pairs, seven R3 plates and current source fingerprints verified.")
if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--verify',action='store_true')
    if ap.parse_args().verify:verify_delivery()
    else:build()
