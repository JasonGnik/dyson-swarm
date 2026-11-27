"""Analytic limits and mesh convergence for each E2 mechanism."""
import math
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import model as m


def test_frequencies_and_units():
    assert m.plasma_frequency(1e16) == pytest.approx(898e6, rel=.001)
    assert m.plasma_frequency(1e18) == pytest.approx(10*m.plasma_frequency(1e16))
    assert m.gyro(1.) == pytest.approx(28e9, rel=.001)
    assert m.gyro(1., m.MP)/m.gyro(1.) == pytest.approx(m.ME/m.MP)


def test_rtv_and_ff_units():
    assert m.rtv(1e5) == pytest.approx(10**(-21.2-13), abs=0, rel=1e-8)
    assert m.rtv(3e6)/m.rtv(6e6) == pytest.approx(2**(2/3))
    assert m.ff(1e14, 1e6, 2e8) == pytest.approx(4.5e-9, abs=0)
    assert m.ff(2e14,1e6,4e8) == pytest.approx(m.ff(1e14,1e6,2e8), abs=0)
    with pytest.raises(ValueError):
        m.rtv(1e4)


def test_parker_sonic_and_integral():
    t = 2e6
    cs2 = 2*m.K*t/m.MP
    rs = m.GM/(2*cs2)
    assert m.parker(rs,t)**2 == pytest.approx(cs2)
    for x in [.4,.9,1.1,5.]:
        mach2 = m.parker(x*rs,t)**2/cs2
        assert mach2-np.log(mach2) == pytest.approx(4*np.log(x)+4/x-3)
        assert bool(mach2 < 1) == (x < 1)


def test_parker_continuity_and_bernoulli():
    r, dr, n, ub, cs = m.profile(2e6)
    i = m.NODES//2
    assert n[i]*m.parker(r[i],2e6)*r[i]**2 == pytest.approx(ub*m.RB**2)
    rs = m.GM/(2*cs**2)
    assert .5*cs**2 + 2.5*cs**2 - m.GM/rs == pytest.approx(cs**2)


def test_turning_ray_linear_g_and_uniform_slab():
    g1,g2 = np.array([-1., .25, -2.]), np.array([1., .25, -1.])
    assert m.ray_depth(1.,1.,g1,g2) == pytest.approx([1.,2.,0.])
    assert m.absorb(1e-10) == pytest.approx(1e-10,abs=0,rel=1e-9)
    assert m.absorb(1e3) == 1


@pytest.mark.parametrize("angle",[0.,30.,75.])
def test_transfer_conservation_and_convergence(angle):
    s = m.replace(m.SCENARIOS["central"],incidence_deg=angle)
    args = (1.33e17,1e5,3.5e6,s)
    a = m.column(*args,256)
    b = m.column(*args,1024)
    assert sum(b[k] for k in ["post_fraction","sub_fraction","tr_fraction","uncredited_fraction"]) == pytest.approx(1)
    assert a["shell_W_m2"] == pytest.approx(b["shell_W_m2"], rel=.006)
    assert b["shell_W_m2"] >= b["required_W_m2"] >= b["redistributed_W_m2"]*.9999999
    if angle == 0:
        assert m.initial_column(2e8) == 0
        assert m.initial_column(1e16) == pytest.approx(1)


def test_heat_balance_and_conductive_recycling():
    assert m.minimum_flux(1,0,100,0,0,0,0) == 100
    assert m.minimum_flux(1,0,100,20,10,0,0) == 120
    assert m.minimum_flux(1,0,100,20,10,1,10) == 110
    assert m.minimum_flux(.5,.5,100,0,0,1,20) == 160
    assert math.isinf(m.minimum_flux(0,1,100,0,0,1,0))


def test_illuminated_area_and_energy_limits():
    assert m.annulus(m.R,5,1) == 0
    r = dict(induced_flux_kg_m2_s=1/m.WORK, f=2, uncredited_fraction=0)
    assert m.operate(r,10,100,"f")["power_W"] == 20
    assert m.operate(r,100,10,"f")["mdot_kg_s"] == pytest.approx(5/m.WORK, abs=0, rel=1e-12)
    assert m.operate(r,10,0,"f")["mdot_kg_s"] == 0


def test_ring_field_storage_pressure_and_recovery():
    b = .001
    r = m.ring(b,1.)
    a = 1.1*m.R
    assert m.MU*r["ampere_turn"]*a**2/(2*(a*a+m.R*m.R)**1.5) == pytest.approx(b)
    assert r["stored_J"] == pytest.approx(.5*r["inductance_H"]*r["ampere_turn"]**2)
    assert r["switching_loss_W"] == 0
    assert m.ring(2*b)["ideal_PdV_W"] == pytest.approx(4*r["ideal_PdV_W"])
    assert 2*np.pi*m.R*r["electric_field_V_m"] == pytest.approx(np.pi*m.R**2*b/(r["period_s"]/2))


def test_wave_match_and_saturation():
    assert m.coupling(1) == 1
    assert m.coupling(0) == 0
    assert m.coupling(.01) == pytest.approx(m.coupling(100))
    args = (.001,1e14,1e16,.1,1,.5)
    a = m.wave(*args)
    assert m.wave(*args,budget=1)["power_W"] == pytest.approx(1)
    assert m.wave(*args,budget=2*m.BUDGET)["energy_only_mdot_kg_s"] == a["energy_only_mdot_kg_s"]
    assert m.wave(*args,direction=0)["energy_only_mdot_kg_s"] == 0
    assert a["flux_W_m2"] == pytest.approx(1e14*m.MP*a["vA_m_s"]**3*.1**2)


def test_receiver_thermal_balance_and_ion_supply():
    a,b = m.near_sun(m.R),m.near_sun(2*m.R)
    assert a["irradiance_W_m2"] == pytest.approx(4*b["irradiance_W_m2"])
    assert b["black_one_face_K"] == pytest.approx(a["black_one_face_K"]/np.sqrt(2))
    assert m.radiator(2,600) == pytest.approx(m.radiator(2,300)/16)
    h = m.mechanisms()
    for name,w in h["waves"].items():
        ion = h["ions"][name]
        assert ion["supply_capped_kg_s"] <= w["throughput_5km_s_kg_s"]
        assert ion["eta_on"] <= ion["mode_and_escape_eta"]
        assert w["supply_capped_kg_s"] <= w["energy_only_mdot_kg_s"]


def test_frequency_sweep_separates_density_from_frequency():
    s = m.SCENARIOS["central"]
    low = m.column(1.33e17,1e5,3.5e6,s,freq=2e8)
    high = m.column(1.33e17,1e5,3.5e6,s,freq=6e9)
    assert low["tr_fraction"] == 0
    assert high["tr_fraction"] > 0
    assert low["gross_flux_kg_m2_s"] == high["gross_flux_kg_m2_s"]


def test_subsonic_front_preserves_mass_and_momentum():
    t0,th,ub = 1e5,3.5e6,1.3e5
    ratio,u0 = m.layer_mass_flux(t0,th,ub)
    assert u0 == pytest.approx(ratio*ub)
    for t in [t0,1e6,th]:
        density = m.layer_density_ratio(t,t0,u0)
        assert density*(2*m.K*t/m.MP+(u0/density)**2) == pytest.approx(2*m.K*t0/m.MP+u0**2)
    assert m.layer_density_ratio(th,t0,u0) == pytest.approx(ratio)
    assert m.layer_mass_flux(t0,th,0)[0] == pytest.approx(t0/th)


def test_two_zone_energy_root_closes_at_sonic_point():
    roots = m.balanced_column(10**17.125,1e5,2.45e9,m.SCENARIOS["central"])
    assert roots
    for r in roots:
        assert abs(r["sub_residual_W_m2"]) < 1e-8*r["balance_W_m2"]
        assert r["post_fraction"]*r["balance_W_m2"] == pytest.approx(r["gross_flux_kg_m2_s"]*r["sonic_extra_J_kg"])
        assert 0 <= r["eta_on"] <= r["eta_deposited"] <= 1
        assert r["implied_temperature_span_over_Th"] >= 0


def test_minimum_conductive_depth_limits():
    t0,th,flux = 1e5,3e6,1e5
    expected = (2/7)*m.KAPPA*(th**3.5-t0**3.5)/flux
    assert m.min_transport_depth(t0,th,flux,np.full(16,2*flux),16) == pytest.approx(expected)
    assert m.min_transport_depth(t0,th,flux,np.full(16,.5*flux),16) == 0


def test_gateway_and_beam_handoff():
    r = dict(freq_Hz=914e6, eta_on=.25, balance_W_m2=1e5)
    h = m.handoff([r])
    assert h["open_area_for_1e10_kg_s_m2"]*1e5 == pytest.approx(1e10*m.WORK/.25)
    assert h["conditional_gateway_W"] == pytest.approx(6.21149e21,rel=2e-6)
    assert h["first_null_diameter_at_0p4_AU_m"] == pytest.approx(2.44*m.c/914e6*.4*m.AU/5000)
