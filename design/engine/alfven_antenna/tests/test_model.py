"""Analytic checks for the R3a actuator and boundary accounting."""
import math
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad
from scipy.special import j0, j1

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import model as m


def test_magnetic_and_kinetic_energy_equipartition():
    rho, field = 2e-13, 4e-5
    speed = m.alfven_speed(-field, rho)
    assert rho*speed**2/2 == pytest.approx(field**2/(2*m.MU))
    assert m.conductance(speed)*speed == pytest.approx(1/m.MU)


def test_passive_poynting_flux_and_geometry():
    b, v, va = 4e-5, 2e3, 1e6
    db = b*v/va
    expected = 2*db**2*va/m.MU*20*30
    assert m.passive_sheet(b,v,20,30,va) == pytest.approx(expected)
    assert m.passive_sheet(b,2*v,40,30,va) == pytest.approx(8*expected)
    assert m.passive_sheet(b,0,20,30,va) == 0


def test_disk_impedance_independent_hankel_integral():
    ratio = 0.15
    def energy(k):
        return (1-j0(k))*(2*j1(k*ratio)/(k*ratio))**2/(math.pi*k)
    numeric = quad(energy,0,4000,limit=1500)[0]
    assert numeric == pytest.approx(m.disk_factor(1,ratio),rel=2e-7)


def test_wing_characteristic_limits():
    va = 7e5
    r0, split = m.wing_load(va,0,1.)
    assert split == 0.5
    assert r0 == pytest.approx(m.MU*va/2)
    r, split = m.wing_load(va,va/2,1.)
    assert r == pytest.approx(.75*r0)
    assert split == pytest.approx(.75)
    with pytest.raises(ValueError):
        m.wing_load(va,va,1.)


def test_swept_dipole_low_frequency_asymptote():
    # In the small-|p| limit the normalized marginal is |p|/(4πg).
    length, radius, v, hi = 2e4, 3e3, 2e5, 1e-4
    pmax = 2*math.pi*length*hi/v
    analytic = pmax**2/(4*math.pi*m.disk_factor(length,radius))
    assert m.band_fraction(length,radius,v,0,0,hi) == pytest.approx(analytic,rel=5e-4)
    assert m.band_fraction(length,radius,0,.01,.001,.05) == 1
    assert m.band_fraction(length,radius,0,1.,.001,.05) == 0


def test_wire_ohmic_loss_and_equilibrium():
    resistivity, current, area, length = 5e-7, 100, .01, 2e4
    r = m.resistance(resistivity,length,area)
    assert current**2*r == pytest.approx(10000)
    # Joule-only two-sided gray plate with a known temperature.
    heat = 2*.8*m.SB*800**4
    assert m.equilibrium(heat,2,.8) == pytest.approx(800)
    assert m.equilibrium(16*heat,2,.8) == pytest.approx(1600)
    t, rho = m.hot_wire(m.irradiance(6),area,current)
    d = 2*math.sqrt(area/math.pi)
    eps = np.interp(t,m.W_T,m.W_EPS)
    assert math.pi*d*eps*m.SB*t**4 == pytest.approx(.4*m.irradiance(6)*d+current**2*rho/area)


def test_statite_force_ratio():
    loading = 0.03
    for r in (1.5,6,10):
        force_ratio = 2*m.irradiance(r)/m.C/(m.GM/(m.R*r)**2*loading)
        assert m.beta(loading) == pytest.approx(force_ratio)
    assert m.beta(m.beta(1.)) == pytest.approx(1.)
    assert m.beta(loading,1.) == pytest.approx(m.beta(loading)/2)


def test_transport_uniform_medium():
    class Uniform(m.Tube):
        def __init__(self):
            pass
        def state(self,x):
            one = np.ones_like(x)
            return one, one, one, 2e5*one, 6e5*one, one, 1e4*one
    t, tau, factor = Uniform().path(m.BASE+.5,1e6)
    assert t == pytest.approx(.5*m.R/4e5)
    assert tau == pytest.approx(t*.02)
    assert factor == pytest.approx(1)


def test_tube_flux_and_inaccessible_surface():
    tube = m.Tube()
    area, _, field, *_ = tube.state(np.array([m.BASE,1.5,6,10]))
    assert area*field == pytest.approx(np.full(4,tube.bb))
    with pytest.raises(ValueError):
        tube.path(12.)
    assert tube.path(m.BASE)[0:2] == (0.,0.)


def test_loop_dipole_and_power_distance_limits():
    tube = m.Tube()
    first, second = [m.loop_screen(tube,m.BASE+d) for d in (.5,1.)]
    assert first["field_fraction"]/second["field_fraction"] == pytest.approx(8,rel=1e-6)
    assert first["wave_equiv_ohm"]/second["wave_equiv_ohm"] == pytest.approx(64,rel=1e-6)
    assert m.loop_screen(tube,m.BASE)["field_fraction"] == 1.


def test_neutral_energy_momentum_and_optical_depth():
    tube = m.Tube()
    data = m.beam_screen(tube,6)
    v = data["neutral_speed_m_s"]
    assert data["neutral_momentum_N_per_W"] == pytest.approx(data["neutral_kg_s_per_W"]*v)
    assert data["neutral_kg_s_per_W"]*v**2/2 == pytest.approx(1.)
    assert data["neutral_transmission_trial"]["1e-23"] == pytest.approx(math.exp(-1e-23*data["column_m2"]))
    base = tube.state(m.BASE)
    assert data["base_stress_wave_per_W"] == pytest.approx((2*11000/m.C)**2/(base[1]*base[4]*11000))


def test_orbit_duty_projection_and_corridor():
    duty, projection = m.orbit_window(90,5,30)
    assert duty == pytest.approx(25/180)
    phases = np.linspace(-math.pi,math.pi,100000,endpoint=False)
    mu = math.sin(math.radians(82))*np.cos(phases)
    in_window = (mu > math.cos(math.radians(30))) & (mu < math.cos(math.radians(5)))
    duty, projection = m.orbit_window(82,5,30)
    assert duty == pytest.approx(in_window.mean(),abs=2e-5)
    assert projection == pytest.approx(mu[in_window].mean(),abs=2e-5)
    assert m.orbit_window(30,5,30) == (0.,0.)


@pytest.fixture(scope="module")
def hardware():
    spec = m.Article()
    return m.article_budget(spec, m.environment(m.Tube(),6,spec))


def test_cycle_energy_and_mass(hardware):
    h = hardware
    ac_and_aux = sum(h[k] for k in ["both_wings_W","wire_heat_W","contact_heat_W","converter_loss_W","aux_W"])
    assert ac_and_aux == pytest.approx(h["bus_W"])
    on_seconds = h["geometric_duty"]*h["orbital_period_s"]
    on_losses = h["cold_heat_W"] + h["wire_heat_W"]
    assert (h["optical_W"]-h["both_wings_W"]-on_losses)*on_seconds == pytest.approx(h["off_window_J"])
    assert h["total_kg"] == pytest.approx(sum(h["mass_kg"].values()))


def test_fault_orbit_vis_viva(hardware):
    r = 6*m.R
    v = math.sqrt(m.GM*(1-hardware["beta_upper"])/r)
    energy = v**2/2-m.GM/r
    eccentricity = math.sqrt(1+2*energy*(r*v)**2/m.GM**2)
    assert -m.GM/(2*energy)*(1-eccentricity) == pytest.approx(hardware["fail_periapsis_m"],rel=1e-10)


def test_port_boundary_and_recoil_sign():
    e = m.mission(.2,.3,.95)
    assert e["escape_work_per_bus_W"] == pytest.approx(.2*.843)
    assert e["double_cap_optical_W"]*e["axial_N_per_optical_W"] == pytest.approx(m.F_CAP)
    assert e["N_per_sunlight_W"][0] == pytest.approx(.1*.3*.2*.95*m.PUSH)
    assert m.mission(0,.3)["double_cap_bus_W"] is None
    assert m.mission(.2,.3,-.95)["axial_N_per_bus_W"] == pytest.approx(-e["axial_N_per_bus_W"])


def test_step_impedance_energy_conservation():
    for ratio in (.01, 1., 4., 100.):
        transmitted = 4*ratio/(ratio+1)**2
        assert m.step_reflection(ratio)+transmitted == pytest.approx(1.)
    assert m.step_reflection(1.) == 0.


def test_structural_load_and_spoke_loss(hardware):
    h = hardware
    s = m.Article()
    force = h["total_kg"]*h["tidal_accel_m_s2"] + h["lorentz_peak_N"] + h["solar_force_upper_N"]
    assert 2*100*h["symmetric_chord_load_N"] == pytest.approx(force*13000/2)
    # Subtract the missing solid core from the outer cylinder moment of inertia.
    inertia = math.pi*(.4**4-.396**4)/4
    assert h["chord_Euler_N"] == pytest.approx(math.pi**2*60e9*inertia/20**2)
    def current_per_spoke(r):
        return s.current_rms_A*(1-(r/s.contact_radius_m)**2)/s.spokes_per_end
    rho = np.interp(h["spoke_max_K"],m.W_T,m.W_RES)
    spoke_heat = 2*s.spokes_per_end*quad(lambda r: current_per_spoke(r)**2*rho/s.spoke_section_m2,
                                         0,s.contact_radius_m)[0]
    spine_rho = np.interp(h["spine_K"],m.W_T,m.W_RES)
    spine_heat = s.current_rms_A**2*spine_rho*s.separation_m/s.spine_section_m2
    assert h["wire_heat_W"] == pytest.approx(spine_heat+spoke_heat)
