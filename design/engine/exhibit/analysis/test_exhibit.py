"""Regression anchors from the ENG release and independent force / mass balances."""
import math
import pytest
from budget import *

@pytest.fixture(scope='module')
def products():
    return read(EXPORT/'budget.json'),read(EXPORT/'optical_cases.json'),read(V5/'out/cap_v5.json')
@pytest.mark.parametrize('age,key,force,peak,reserve,time',[('fresh','polar',4.4844e17,325.88,.879,46.61),('aged','aged',4.3717e17,347.97,.807,47.21)])
def test_replayed_polar_and_separate_mission(products,age,key,force,peak,reserve,time):
    b,opt,ref=products;c=opt[age];r=ref[key];mission=b['conditional_cases'][age]
    assert c['thrust_N']==pytest.approx(force,rel=2e-5)
    assert c['peak_K']==pytest.approx(peak,abs=.01)
    assert c['min_steering_reserve']==pytest.approx(reserve,abs=.0005)
    assert mission['braking_clock_Myr']==pytest.approx(time,abs=.005)
    assert mission['mission_force_N']==ref['narrow_rim_'+age]['thrust_N']
    for target,source in [('thrust_N','thrust_N'),('mass_supported_kg','mass_kg'),('peak_K','peak_K'),('min_steering_reserve','min_collective_stop_reserve')]:
        assert c[target]==pytest.approx(r[source],rel=1e-11)
    for k,v in [('fixed_film_K','K_fixed'),('steering_film_K','K_steering'),('collective_reserve','collective_stop_reserve_fraction')]:
        assert c['rings'][k]==pytest.approx(r['rings_rim_to_pole'][v],rel=1e-10)
    earth=c['earth_equatorial']
    assert sum(earth['ir_by_class_face'])==pytest.approx(earth['cap_ir_over_bare'])
    assert c['shade_fraction_range']==pytest.approx(r['solar_north_shade_fraction_grid_min_max'],abs=1e-12)
    for e in c['earth_grid']+[earth]:
        assert e['direct_over_bare']*(1-e['block_direct_fraction'])+e['cap_ir_over_bare']==pytest.approx(1.,abs=2e-12)

def test_stock_and_mass(products):
    b,_,ref=products;m=b['mass'];g=b['geometry']
    assert m['v5_stock_with_availability_kg']==pytest.approx(ref['service']['stock_kg'])
    assert abs(m['installed_difference_pct'])<3
    assert m['cad_dry_kg']>read(LEGACY/'mass_properties.json')['dry_kg']>m['aged_dry_ceiling_kg']
    assert m['ceiling_g_per_m2']==pytest.approx(1.32959,abs=.00001)
    assert g['facet_count']==19992 and g['tear_stop_cells']==9996 and g['ridge_mm']==pytest.approx(87.275,abs=.001)
    assert g['native_projected_m2']/math.cos(math.radians(g['fold_deg']))==pytest.approx(g['native_physical_film_m2'])
def test_carriage_rail_and_force_balance(products):
    b,_,ref=products;m=b['mass'];c=service(m['cad_dry_kg'],m['CAD_carriage_kg'],ref)
    assert c==read(EXPORT/'carriage.json')
    assert c['reference_four_tile_margin_kg']==pytest.approx(15.162685)
    assert c['single_tile_reference_margin_kg']==pytest.approx(-55.413463)
    assert c['isolated_perfect_empty_margin_kg']<0
    assert c['four_tile_installed_margin_kg']<0 and c['three_contact_best_possible_margin_kg']<0 and not c['flight_service_pass']
    assert 0<c['rail']['stress_MPa']<c['rail']['assumed_allowable_MPa']
    assert c['unresolved_carriage_equipment_allowance_kg']>0
    assert c['minimum_external_reaction_newton_parked_mature']>0
    br=c['bridle']; assert br['sunward_separation_m']>0
    assert 4*br['static_tension_N']*br['sunward_separation_m']/br['length_each_m']==pytest.approx(br['total_service_kg']*c['gravity_m_s2'])
    link=read(EXPORT/'edge_link.json')
    assert all(p['mass_kg']>0 for p in link['parts'].values())
    assert link['parts']['Compliant inter-panel service tendon']['mass_kg']==pytest.approx(math.pi*.002**2*98.722*1440)
    from gate import glb,walk
    doc=glb(EXPORT/'engine_ring.glb')
    nodes=list(walk(doc,doc['scenes'][1]['nodes'][0]))
    heights={n['extras'].get('id'):n.get('matrix',[0]*16)[14] for n in nodes}
    assert heights['Suspended carriage']-.033-heights['Capture head 1-1']==pytest.approx(br['sunward_separation_m'])
    detail=glb(EXPORT/'engine_detail.glb')
    station=list(walk(detail,detail['scenes'][2]['nodes'][0]))
    bed=next(n for n in station if n['extras'].get('id')=='detail/carriage')
    assert bed['matrix'][10] < 0 and bed['matrix'][14] == pytest.approx(-.278)

    assert service(m['cad_dry_kg']+1,0,ref)['four_tile_installed_margin_kg']==pytest.approx(c['four_tile_installed_margin_kg']-4)
@pytest.mark.parametrize('age',['fresh','aged'])
def test_trace_and_beam(products,age):
    _,opt,ref=products;trace=read(EXPORT/'mission_trace.json')['series']
    p=trace[age+'_push'];b=trace[age+'_brake'];grid=b['samples']
    assert grid[50][0]==pytest.approx(b['reversal_Myr'])
    assert grid[50][1]==pytest.approx(4.37/2)
    assert grid[-1][1:]==pytest.approx([4.37,0.],abs=1e-10)
    assert p['samples'][10][1]==pytest.approx(ref['mission'][age]['polar_one_way_distance_ly']['10_Myr'])
    assert track(1e12,0)==(0,0)
    for (t,x,v),(t1,x1,v1) in zip(grid,grid[1:]):
        assert (x1-x)*LY==pytest.approx((v1+v)*.5*(t1-t)*MYR,rel=1e-10)
    f=read(EXPORT/'photon_flow.json');a=f['cases'][age]
    assert a['intercepted_axial_momentum_N']>0>a['escaped_reflection_axial_momentum_N']
    assert a['solar_recoil_correction_N']+a['intercepted_axial_momentum_N']-a['escaped_reflection_axial_momentum_N']+a['thermal_contribution_N']==pytest.approx(opt[age]['thrust_N'])
    assert a['direct_escape_fraction_L']+a['reflected_escape_fraction_L']+a['infrared_escape_fraction_L']==pytest.approx(1.)
    for support,pressure in zip(opt[age]['rings']['equilibrium_tile_kg'],a['ring_pressure_Pa']):
        assert pressure*1e6==pytest.approx(support*f['gravity_m_s2'])
    for ray in f['rays']:
        assert sum(v*v for v in ray['reflected'])==pytest.approx(1.) and ray['reflected'][2]<0
