"""Independent numerical/contract regressions for the conditional Run C profile."""
import math
import pytest
from scipy.integrate import quad
import ladder as l
import future as c
import schedule
from gate_C import evaluate


@pytest.fixture(scope='module')
def case():
    return c.design()


def test_three_reaction_channels(case):
    f=case['fusion']
    v=f['volume_m3']
    sv=f['rates_m3_s']
    n=f['n_D_m3']
    r3=n*f['n_He3_m3']*sv['DHe3']*v
    dd=.5*n*n*sv['DD']*v
    dt=n*f['n_T_m3']*sv['DT']*v
    assert dt==pytest.approx(dd/2)
    assert (r3+dd*2+dt)*2*c.U==pytest.approx(f['D_kg_s'])
    assert (r3-dd/2)*3*c.U==pytest.approx(f['He3_kg_s'])
    assert (r3*18.35+dd*(3.269+4.033)/2+dt*17.59)*c.MEV==pytest.approx(f['nuclear_W'])


def test_hover_boundary(case):
    s=case['station']
    maxmass=s['max_loaded_for_escape_kg']
    esc=math.sqrt(2*l.GM/l.STAND)
    qa,qh=s['primary_kg_s'],s['return_H_kg_s']
    w=math.sqrt((2*s['available_jet_W']-qa*esc**2)/qh)
    required=maxmass*(s['gravity_m_s2']-c.ACC)+qa*esc*s['primary_cosine']
    assert required==pytest.approx(s['inlet_N']+s['incident_light_N']+qh*w*s['return_cosine'])
    assert maxmass-s['loaded_kg']>1e6
    assert s['loaded_kg']>s['mass']['dry_reopened_kg']+s['mass']['liquid_charge_kg']


def test_hardware_path(case):
    t=case['station']['hot_loop']
    assert t['required_surface_m2']<t['emitting_surface_m2']
    assert t['hot_load_W']==pytest.approx(t['circulation_kg_s']*t['coolant_cp_J_kg_K']*(t['hot_inlet_K']-t['cold_outlet_K']))
    assert t['tube_wall_drop_K']+t['liquid_film_drop_K']<t['cold_outlet_K']-t['min_emitting_wall_K']
    assert t['core_barrel_hoop_Pa']<t['assumed_Mo_membrane_allowable_Pa']
    assert t['cold_total_conservative_W']<t['cold_capacity_W']
    assert t['magnet_pump_work_W']>=t['cold_parasitic_W']*(500/300-1)


def test_signed_events_and_variable_mass(case):
    p=l.read(c.EX/'sim_params.json')['profiles']['future']
    m=p['mission']
    x=v=0.
    for a,b in zip(p['events'],p['events'][1:]):
        dt=b['t_s']-a['t_s']
        accel=a['signed_acceleration_m_s2']
        t=a['t_s']
        ratio=schedule.mass_ratio(t,m['acceleration_events_SI'],m['mass_decay_k_s'],m['background_b'])
        assert a['signed_force_N']/(ratio*m['inertial_mass_kg'])==pytest.approx(accel,abs=1e-23)
        x+=v*dt+.5*accel*dt**2
        v+=accel*dt
    assert abs(v)<1e-12
    assert x==pytest.approx(l.D)
    T=m['arrival_s']
    events=m['acceleration_events_SI']
    on=sum(abs(acc)/c.ACC*quad(lambda z:schedule.mass_ratio(start+z*(stop-start),events,
                  m['mass_decay_k_s'],m['background_b']),0,1)[0]*(stop-start)
           for (start,acc),(stop,_) in zip(events,events[1:]))
    assert on*m['mass_flow_export_kg_s']==pytest.approx(m['mission_loss_kg'])
    assert p['events'][-1]['signed_force_N']==0
    assert all(a==-b for a,b in zip(p['first_leg_sun_direction'],p['second_leg_sun_direction']))


def test_captured_and_returned_material(case):
    s=case['station']
    n=case['fleet']['active_equivalent_trains']
    installed=case['fleet']['total_installed_reactors']
    feed=case['feed']
    captured=feed['capture_fraction']*feed['gross_launch_kg_s']
    assert captured==pytest.approx(n*s['gross_solar_kg_s']+(installed-n)*s['standby']['captured_kg_s'])
    escaped_solar=captured-(installed-n)*s['standby']['return_kg_s']-n*s['return_H_kg_s']
    assert escaped_solar==pytest.approx(case['climate']['engine_solar_mass_loss_kg']/case['mission']['effective_full_rate_seconds'])
    f=case['fuel_supply']
    processed=f['Jovian_raw_processed_mission_kg']
    recovered=f['modeled_Jovian_D_inventory_kg']*(-math.expm1(-.8*processed/1.898e27))
    assert recovered==pytest.approx(f['Jovian_D_mission_kg'])


def test_long_history_and_untrimmed_counterexample():
    variants=l.read(c.EX/'planetary_screen.json')['future']['models']
    for v in variants.values():
        assert not v['including_secular_phase_drift']['all_planets_with_margin']
        assert v['with_orbital_trim']['all_planets_with_margin']
        assert max(v['trim_capacity_fraction'])<1.
    result=l.read(c.EX/'working_cloud_flux_2e-14_14_2000.json')
    assert result['n']==131072
    assert all(v['upper95_excess_over_twice_control_per_million']<0 for v in result['results'].values())
    assert result['trip_Myr']==pytest.approx(schedule.profile()[-1][0]/l.MYR)


def test_gate_and_historical_data():
    report=evaluate()
    assert report['passed'],report['failed_checks']
    assert not report['flight_qualified']
    historic=l.read(c.A/'caplan_design.json')
    current=l.read(c.EX/'caplan_design.json')
    for key in historic:
        assert historic[key]==current[key]
    assert l.read(c.EX/'gate_A.json')==l.read(c.A/'gate_A.json')


def test_reflected_trim_force_clearance_and_gravity():
    cases=l.read(c.EX/'caplan_design.json')
    for name in ('future','outflow_working'):
        trim=cases[name]['planetary_trim']
        angle=math.radians(trim['optics']['incidence_deg'])
        # Normal photon momentum gained from the incident and reflected rays.
        gain=(1+trim['optics']['specular_reflectivity'])*math.cos(angle)
        assert 1<gain<2
        for body in trim['planets'].values():
            assert body['delivered_optical_W']==pytest.approx(body['planet_force_N']*l.C)
            assert body['ray_bundle_inner_edge_planet_radii']>1
            R=math.sqrt(body['collecting_surface_m2']/math.pi)
            d=body['separation_m']
            avg=quad(lambda t:2*t*d/(d*d+(R*t)**2)**1.5,0,1)[0]
            assert l.ref.G*body['active_tug_mass_kg']*avg==pytest.approx(body['rated_acceleration_m_s2'],abs=1e-25)
            assert body['collecting_surface_m2']*.1<body['active_tug_mass_kg']
        assert trim['sum_optical_rating_W']<trim['pre_audit_optical_rating_W']/2


def test_direct_outflow_energy_optimum_and_variable_mass_events():
    d=l.read(c.EX/'caplan_design.json')
    p=l.read(c.EX/'sim_params.json')['profiles']['outflow_working']
    out=d['outflow_working']
    m=p['mission']
    assert p['hardware_model'] is None
    assert m['acceleration_events_SI']==d['future']['mission']['acceleration_events_SI']
    flow=p['escaping_material_kg_s']
    e=out['escape']
    u=p['primary_infinity_m_s']
    fixed=l.GM/l.R+e['ionization_J_kg']
    axial=math.cos(math.radians(e['maximum_axial_angle_deg']))
    def work_per_newton(speed):
        return (fixed+speed**2/2)/(axial*speed)
    assert work_per_newton(.95*u)>work_per_newton(u)<work_per_newton(1.05*u)
    link=out['swarm']['customers']['polar_outflow']
    assert link['captured_W']*.30*.625*.8*(2/3)==pytest.approx(flow*(fixed+u*u/2))
    assert link['captured_W']<d['electric']['intercept_W']/150
    assert abs(out['climate']['engine_solar_mass_loss_fraction'])<.0001
    natural=m['natural_loss_kg']/m['arrival_s']
    mass=m['inertial_mass_kg']
    x=v=0.
    for left,right in zip(p['events'],p['events'][1:]):
        dt=right['t_s']-left['t_s']
        a=left['signed_acceleration_m_s2']
        assert left['signed_force_N']==pytest.approx(a*mass)
        assert left['primary_export_kg_s']*u*axial==pytest.approx(abs(a)*mass)
        assert left['beam_power_upper_W']==pytest.approx(out['swarm']['customers']['planetary_trim']['laser_emitted_W']
                       +link['laser_emitted_W']*left['primary_export_kg_s']/flow)
        k=abs(a)/(u*axial)
        mass=mass*math.exp(-k*dt)+natural*math.expm1(-k*dt)/k
        x+=v*dt+.5*a*dt**2
        v+=a*dt
    assert mass==pytest.approx(m['end_inertial_mass_kg'])
    assert m['inertial_mass_kg']-mass-m['natural_loss_kg']==pytest.approx(m['mission_loss_kg'])
    assert x==pytest.approx(l.D) and abs(v)<1e-12
    assert p['events'][-1]['primary_export_kg_s']==p['events'][-1]['signed_force_N']==0
