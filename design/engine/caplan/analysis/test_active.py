"""Run D regressions on shipped products, control commands and limiting conditions."""
from math import cos,pi,radians,sqrt
import numpy as np
import pytest
from scipy.integrate import quad
import active_control as ac
from active_profile import command_SI
from active_planets import initial,target,flight_masses,scalars,derivative,gravity,M,GG,MOON_FRAC
from gate_D import audit,glb

read=lambda name:ac.l.read(ac.EX/name)


def test_slew_clock_velocity_and_rocket_integration():
    l=ac.l
    m=read('caplan_design.json')['active']['mission']
    # Independent bang-bang with symmetric rise times; the average speed is
    # half the peak by symmetry of acceleration on each half of the mission.
    assert m['acceleration_m_s2']*ac.T*(ac.T-2*ac.RAMP)/4==pytest.approx(l.D)
    a=lambda t: np.interp(t,ac.TIMES,ac.LEVEL)*ac.A
    integral=sum(quad(lambda t:abs(a(t)),s,e)[0] for s,e in zip(ac.TIMES,ac.TIMES[1:]))
    assert m['peak_m_s']==pytest.approx(integral/2)
    assert ac.state(m['arrival_s'])[1]==pytest.approx(np.exp(-integral/ac.UAX))
    mass=(ac.SUN0-ac.NAT*ac.T)*np.exp(-integral/ac.UAX)+sum(ac.M0[:4])+sum(ac.M0[4:])*ac.FINAL
    assert m['end_system_kg']==pytest.approx(mass,rel=1e-14)
    assert abs(ac.integrals(ac.T,ac.LEVEL)[0])*ac.A<1e-9


def test_exhaust_and_photon_recipient_do_not_double_count():
    d=read('caplan_design.json')['active']
    p=read('sim_params.json')['profiles']['active']
    for ev in p['events']:
        a=ev['signed_acceleration_m_s2']
        if a:
            f=ev['primary_export_kg_s']*ev['primary_infinity_m_s']*cos(radians(8))*np.sign(a)
            assert f==pytest.approx(ev['signed_force_N'])
        rock=sum(ev['planet_main_common_force_N'][k] for k in ac.NAMES[:4])
        assert ev['solar_common_net_force_N']+rock==pytest.approx(ev['signed_force_N'])
        assert ev['signed_force_N']+sum(ev['planet_main_common_force_N'][k] for k in ac.NAMES[4:])==pytest.approx(ev['system_force_N'])
    assert all(d['planets'][n]['rated_mass_kg_s']==0 for n in ac.NAMES[:4])
    assert sum(d['planets'][n]['consumable_kg'] for n in ac.NAMES[4:])==pytest.approx(sum(ac.M0[4:])*(1-ac.FINAL))


@pytest.mark.parametrize('epoch',[0.,594960.,1189980.])
def test_profile_evaluator_matches_independently_propagated_ten_body_rhs(epoch):
    y=initial(epoch)
    r,z=y.reshape(2,10,6)
    t=epoch*ac.l.YR
    mass=M.copy()
    mass[0]-=ac.NAT*t
    _,x,_,_,_=scalars(epoch)
    g0=gravity(r,mass)
    g=gravity(z,flight_masses(mass,x))
    ga=ac.l.AU/ac.l.YR**2
    scaling=np.array([ac.l.AU]*3+[ac.l.AU/ac.l.YR]*3)
    u=command_SI(t,r*scaling,z*scaling,g0*ga,g*ga)
    dy,_=derivative(0.,y,epoch,1,0.)
    actual=dy.reshape(2,10,6)[1,:,3:]*ga+ac.state(t)[0]*ac.AXIS
    assert np.allclose(u+g*ga,actual,atol=8e-16,rtol=2e-13)
    free=np.delete(r,9,axis=0)
    free[3]=(1-MOON_FRAC)*r[3]+MOON_FRAC*r[9]
    observed=np.delete(z,9,axis=0)
    observed[3]=(1-MOON_FRAC)*z[3]+MOON_FRAC*z[9]
    assert command_SI(t,free*scaling,observed*scaling,g0[:9]*ga,g[:9]*ga).shape==(9,3)


def test_cloud_arms_reproducible_rates_and_no_census_inference():
    d=read('caplan_design.json')['active']['comet_defense']
    f=read('active_cloud_fine.json')
    assert f['arms']['unprotected']['q15_1AU']['per_year']>1
    for key,arm in f['arms']['unprotected'].items():
        mean=np.average(arm['per_year_by_window'],weights=np.diff(f['bin_edges_yr']))
        assert mean==pytest.approx(arm['per_year'])
        assert f['arms']['shepherded'][key]['raw_hits']==0
    assert d['conditional_proxy_pass'] and not d['measured_coverage']
    assert d['unavailable_inventory_ceiling']/min(np.diff(f['bin_edges_yr']))<=d['passage_limit_per_year']
    assert not d['rate_rows']['q32_1AU']['strict_natural_with_misses']
    # The reserve and performance are sized in proportion to mass, not count.
    assert d['mass_scaled_upper_installed_heads']>d['available_fleet']
    assert d['optical_power']['credited_capture']<d['optical_power']['perfect_airy_fraction']<.001


def test_orbital_refinement_fault_and_phase_tracking():
    base=read('active_orbits_departure.json')
    refined=read('active_orbits_refinement.json')
    assert np.max(abs(np.array(base['peak_delta_e'])-refined['peak_delta_e']))<1e-10
    assert read('active_orbits_passive.json')['peak_delta_e'][7]>100*base['peak_delta_e'][7]
    fault=read('active_orbits_outage.json')
    assert fault['mode']=='60 s Earth outage' and max(fault['trim_rating_fraction'])<1
    assert read('active_orbits_arrival.json')['peak_fractional_a_change'][2]==pytest.approx(1-ac.FINAL**(1/3),rel=1e-5)
    assert all(v['fits_orbit_envelope'] for v in read('active_secular.json')['modes'].values())


def test_cad_assets_and_previous_profiles():
    for key in ('caplan_design.json','sim_params.json'):
        now=read(key)
        old=ac.l.read(ac.EX/'run_C'/key)
        case=now if key=='caplan_design.json' else now['profiles']
        case.pop('active')
        assert now==old
    for key in ('caplan_modules','caplan_overall'):
        prior=glb(ac.EX/'run_C'/(key+'.glb'))
        now=glb(ac.EX/(key+'.glb'))
        assert prior['scene']==now['scene'] and prior['scenes']==now['scenes'][:len(prior['scenes'])]
    for part in read('active_hardware.json').values():
        rebuilt=sum(p['count']*p['geometric_volume_mm3']*p['density_kg_m3']*1e-9 for p in part['parts'].values())
        assert rebuilt==pytest.approx(part['drawing_stock_kg'],rel=1e-6)


def test_gate_keeps_real_exposure_open():
    gate=audit()
    assert gate['conditional_engineering_passed'] and not gate['passed']
    assert gate['fastest_in_dispatch_model_Myr']==1.19
    assert gate['fastest_all_hard_limits_established_Myr'] is None
    assert 'actual_comet_risk' in gate['open_checks']
    assert 'solar_plasma_and_biosphere_dose' in gate['open_checks']
