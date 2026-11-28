"""Independent regression and limiting-case checks on the published operating points."""
import math
import pytest
from scipy.integrate import quad
import ladder as l

@pytest.fixture(scope='module')
def model():return l.calculate()

def test_published_comparisons(model):
    d,s=model
    for v,ref in [(d['mirror']['fresh']['live']['clock_Myr'],46.636582),
                  (d['mirror']['aged']['live']['clock_Myr'],47.245497),
                  (d['electric']['sun']['clock_Myr'],7.33499),
                  (d['helium_ideal']['sun']['clock_Myr'],1.185425)]:
        assert v==pytest.approx(ref,rel=2e-6)
    h=d['helium_ideal']
    assert h['return_W']/h['main_W']==pytest.approx(1/3)
    assert .75e12*.0001*l.C/(.25e12*.004*l.C)==pytest.approx(.075)

def test_outflow_optimum(model):
    d,s=model
    e=d['electric']
    assert e['binding_J_kg']==pytest.approx(e['terminal_m_s']**2/2)
    assert (e['terminal_kinetic_W']+e['lift_W'])==pytest.approx(e['useful_W'])
    for speed in (50e3,400e3,800e3,3e6):
        assert speed/(l.B+speed**2/2)<1/e['terminal_m_s']

@pytest.mark.parametrize('key',['electric','full_fusion_lift','full_fusion_service','packed_lift','packed_service'])
def test_power_ledger(model,key):
    _,s=model; row=s[key]
    assert sum(row[k] for k in ('sender_heat_or_reflection_W','spill_W','receiver_loss_W','useful_W'))==pytest.approx(row['captured_W'])
    assert row['unique_aperture_m2']*l.L/(4*math.pi*(.65*l.AU)**2)==pytest.approx(row['captured_W'])

def test_station_conservation(model):
    d,_=model;t=d['train']
    assert t['gross_kg_s']==pytest.approx(t['ash_kg_s']+t['mass_defect_kg_s']+t['hydrogen_kg_s'])
    assert t['main_W']+t['return_W']+t['hardware_residual_W']==pytest.approx(t['nuclear_W'])
    assert t['primary_local_m_s']**2-t['primary_infinity_m_s']**2==pytest.approx(2*l.GM/l.STAND)
    signed=sum(t[k] for k in ('main_recoil_N','return_recoil_N','inlet_N','sunlight_N'))-t['weight_N']
    assert abs(signed-t['loaded_mass_kg']*t['station_acceleration_m_s2'])<1e-6
    assert t['return_W']>t['main_W']
    assert t['external_axial_N']==pytest.approx(t['ash_kg_s']*t['primary_infinity_m_s']*t['primary_cosine'])
    assert t['solar_impact_W']==pytest.approx(t['return_W']+t['hydrogen_kg_s']*(l.B-l.GM/l.STAND))

def test_unliftable_station_rejected(model):
    d,_=model
    with pytest.raises(ValueError):l.flow_balance(1e12,d['fuel']['minimum_loaded_mass_full_bore_kg'])

def test_helium_limits(model):
    d,_=model; f=d['fuel']
    rho=f['thermal_screen_density_kg_m3']
    eps=5.1e8*(rho*1e-3)**2*math.exp(-4.4027)*1e-4
    assert eps*rho*f['chamber_clear_volume_m3']==pytest.approx(1e12)
    assert f['thermal_bore_hover_margin_kg']<0

def test_mass_loss_clock_by_quadrature(model):
    d,_=model;m=d['loaded_parallel_ceiling']['mission']
    q=m['mass_flow_export_kg_s'];mass=m['inertial_mass_kg'];U=m['thrust_N']/q
    ts=m['variable_mass_turn_s'];tf=m['frozen_rate_variable_mass_Myr']*l.MYR
    v=lambda t:-U*math.log1p(-q*t/mass)
    assert abs(2*v(ts)-v(tf))<1e-7
    distance=quad(v,0,ts)[0]+quad(lambda t:2*v(ts)-v(t),ts,tf)[0]
    assert distance==pytest.approx(l.D,rel=1e-9)

def test_thermal_admission(model):
    d,_=model;t=d['thermal_per_train']
    assert t['required_hot_planform_m2'] < t['hot_planform_m2']
    assert t['cold_headroom_W']>0
    assert t['solid_fin_heat_limit_W'] < 1e-4*d['train']['hardware_residual_W']

def test_polar_packing_and_link(model):
    d,s=model;p=d['packed_polar_case']; f=d['loaded_parallel_ceiling']; n=p['trains']
    assert n*d['layout']['per_train_cell_m2']<=d['layout']['polar_cap_area_m2']*.65
    assert n%12==0 and p['banks']==d['layout']['max_one_pole_banks']
    assert p['mission']['thrust_N']==pytest.approx(n*d['train']['external_axial_N']*p['mean_axial_cosine'])
    assert f['gross_lift_kg_s']*d['fuel']['total_feed_work_J_kg']==pytest.approx(.1*l.L)
    assert s['service_90pct_pointing_limit_rad']>0
    assert s['service_hubs_packed']*s['service_receivers_per_hub']>=n
    assert s['packed_service']['received_W']==pytest.approx(n*d['thermal_per_train']['service_received_W'])

def test_timeline(model):
    d,s=model
    for name,p in l.simulation(d,s)['profiles'].items():
        m=p['mission'];x=v=0
        for a,b in zip(p['events'],p['events'][1:]):
            dt=b['t_s']-a['t_s'];acc=a['signed_force_N']/m['inertial_mass_kg']
            x+=v*dt+acc*dt**2/2;v+=acc*dt
        assert x==pytest.approx(l.D,rel=1e-12)
        assert abs(v)<1e-8
        if p['first_leg_sun_direction']:
            assert math.hypot(*p['first_leg_sun_direction'])==pytest.approx(1.)

def test_radiation_quadrature(model):
    d,_=model
    fine=l.irradiance_at_earth(.75*d['packed_polar_case']['nuclear_W'],5,48,96)
    coarse=d['climate']['packed_two_face_residual_earth_flux_range_W_m2']
    assert coarse==pytest.approx(fine,rel=1e-5)
    assert 0<coarse[0]<coarse[1]<d['climate']['earth_flux_equivalent_packed_residual_W_m2']
