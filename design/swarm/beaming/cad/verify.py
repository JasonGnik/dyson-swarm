"""Release audit. Reconcile R2 CAD, units, lifecycle inventory, producer identity and plate format."""
import argparse
import math
import numpy as np
import trimesh
from PIL import Image
from detail import *
from plates import V
def near(a,b,abs_tol=1e-6):
    assert math.isclose(a,b,rel_tol=1e-8,abs_tol=abs_tol),(a,b)
def verify(check_images):
    bom=json.loads((EXPORT/'bom.json').read_text());models=bom['assemblies']
    assert bom['revision']==T['revision']==N['revision']==CHECKS['revision']=='r2'
    assert digest()==bom['sources']
    assert T['baseline_optical_head_count']==T['baseline_transmitter_mass_kg']==T['firm_external_W']==0
    assert N['system']['selected_host']['separate_100m_feeder_count']==0
    for k,m in models.items():
        assert m['STEP_max_solid_bound_error_mm']<.015
        assert (EXPORT/(k+'.step')).is_file()
        scene=trimesh.load(EXPORT/(k+'.glb'),force='scene',process=False)
        assert scene.metadata['revision']=='r2' and scene.metadata['assembly']==k
        assert len(scene.geometry)==m['GLB_meshes']
        delta=scene.extents[[0,2,1]]-np.array(m['CAD_size_xyz_m'])
        assert np.all(delta>=-.001) and np.all(delta<=.006),(k,delta)
        near(m['installed_kg'],sum(r['count']*r['unit_kg'] for r in m['parts']))
    for k,h in [('regional_source','regional_source_mass_kg'),('optical_payload','dedicated_optical_cost_floor_kg'),('independent_bay_kit','independent_bay_extra_kg')]:
        near(models[k]['installed_kg'],HARD[h])
    near(models['feeder']['installed_kg'],T['installed_feeder_kg'])
    near(models['rf_bay']['installed_kg'],BAYS['rf_space']['mass_kg'])
    for k,b in BAYS.items():
        near(models['bay_backbone']['installed_kg']+(b['side_m']/P['receivers']['tile_side_m'])**2*models[k]['installed_kg'],b['mass_kg'])
        near(sum(r['first_fill_import_kg'] for r in b['parts']),b['first_fill_import_kg'])
        for r in b['parts']:
            assert int(r['spares_count'])==r['spares_count'] and int(r['replacement_count_through_20yr'])==r['replacement_count_through_20yr']
    for child,kind,name in [('optical_submodule','optical_space','PV submodule'),('rf_receive_card','rf_space','patterned receive and rectifier card')]:
        near(models[child]['installed_kg'],rowmap(RECEIVERS[kind]['tile_parts'])[name]['unit_kg'])
    f=T['reference_feeder'];amps=Q_(f['source_W'],'W')/Q_(T['voltage_V'],'V')
    copper=(amps**2*Q_(f['hot_loop_ohm'],'ohm')).to('W').magnitude
    joint=(amps**2*Q_(P['round2']['feeder']['joint_resistance_loop_ohm'],'ohm')).to('W').magnitude
    near(copper,f['conductor_heat_W']);near(joint,f['joint_heat_W'])
    near(f['source_W'],f['conditioned_user_W']+copper+joint+f['converter_heat_W'])
    feed=rowmap(T['feeder_parts']);rho=Q_(2700,'kg/m^3')
    length=Q_(f['length_m'],'m');metal=Q_(dims(feed['phase conductors'])[1],'mm^2')
    near((rho*metal*length).to('kg').magnitude,feed['phase conductors']['unit_kg'])
    bays=round(f['length_m']/dims(feed['space truss chord'])[0])
    assert feed['space truss diagonal']['count']==feed['space truss chord']['count']==3*bays
    assert feed['triangular transverse tie']['count']==feed['node sleeve and captive pins']['count']==3*(bays+1)
    for kind in ('optical_space','rf_space'):
        near(models[kind]['CAD_size_xyz_m'][0],P['receivers']['tile_side_m'])
    for j in range(2):
        # Four per plate, two by two. Verify envelope clearances in plan.
        face=dims(feed['cold plate and adapter']);unit=dims(feed['isolated converter cassette'])
        assert unit[j]<(.49,.32)[j] and unit[j]+(.49,.32)[j]<face[j]
    s=N['structure_and_bay_bus'];assert TRAVEL>s['axial_free_expansion_m']
    packed=next(x for x in N['feeder_operating_points'] if x['source_W']==f['source_W'])
    near(models['endpoint_radiators']['installed_kg'],packed['additional_endpoint_cooling_kg'])
    assert HARD['regional_radiator_one_face_capacity_W']>HARD['regional_source_waste_W']
    near(HARD['dedicated_optical_source_DC_W'],HARD['dedicated_optical_heat_W']+HARD['dedicated_optical_post_train_W'])
    assert HARD['dedicated_optical_cooling_W']>HARD['dedicated_optical_heat_W']
    tile=rowmap(RECEIVERS['rf_space']['tile_parts'])['patterned receive and rectifier card']
    names=[*V,'network']
    if check_images:
        for key in names:
            with Image.open(SUB.parent/'renders'/f'beaming_{key}.png') as im:
                assert im.size==(1920,1080) and im.mode=='RGB'; im.verify()
    report=dict(revision='r2',status='Concept geometry and assumed engineering balances',assemblies=len(models),
                STEP_valid_solids=sum(x['STEP_valid_solids'] for x in models.values()),
                STEP_max_solid_bound_error_mm=max(x['STEP_max_solid_bound_error_mm'] for x in models.values()),
                GLB_mesh_batches=sum(x['GLB_meshes'] for x in models.values()),feeder_kg=models['feeder']['installed_kg'],
                user_kW=f['conditioned_user_W']/1000,thermal_expansion_margin_mm=(TRAVEL-s['axial_free_expansion_m'])*1000,
                feeder_heat_residual_W=f['source_W']-f['conditioned_user_W']-copper-joint-f['converter_heat_W'],
                RF_card_stack_mm=models['rf_receive_card']['CAD_size_xyz_m'][2]*1000,RF_card_allowance_mm=dims(tile)[2]*1000,
                r2_plates=names if check_images else [],sources=digest())
    if check_images:save_json(EXPORT/'verification.json',report)
    print(json.dumps(report,indent=2))
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--geometry-only',action='store_true');a=parser.parse_args()
    verify(not a.geometry_only)
