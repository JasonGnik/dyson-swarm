"""Analytic and independent propagation checks for the SI tug model."""
from pathlib import Path
import sys

import numpy as np
import pytest
from scipy.integrate import solve_ivp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import model as m


def test_gravity_pull_and_transverse_cancellation():
    r = m.Ring()
    mass = r.mass_for_pull(1e-11)
    angles = 2*np.pi*np.arange(m.N_TUG)/m.N_TUG
    positions = np.column_stack((r.pos[0]*np.cos(angles), r.pos[0]*np.sin(angles),
                                 np.full_like(angles, r.pos[2])))
    np.testing.assert_allclose(m.G*mass*positions.mean(axis=0)/r.d**3, [0,0,1e-11], atol=4e-26)
    assert m.Ring(f=1).mass_for_pull(1e-11) == pytest.approx(1e-11*r.d**2/m.G)


@pytest.mark.parametrize("f", [0., .1, .3, .95])
def test_displaced_balance_and_common_acceleration(f):
    r = m.Ring(f=f)
    force = m.ring_force(r, 123., r.omega, 1e-11)
    np.testing.assert_allclose(force, [0,0,123*(r.g*f+1e-11)], atol=2e-12)


@pytest.mark.parametrize("u", [250e3, 618e3, 5000e3])
def test_fed_balance_in_all_components(u):
    r = m.Ring()
    vi, w, v, axis, mass = m.operating_state(r, u)
    thrust = vi*r.pos/r.d - (np.array([0,v,0]) + m.cone_mean(m.CONE)*u*axis)
    expected = m.ring_force(r,mass,v/r.pos[0])
    np.testing.assert_allclose(thrust, expected, atol=2e-7)
    assert np.linalg.norm(axis) == pytest.approx(1)
    assert thrust[2] == pytest.approx(w + vi*r.f)


def test_zero_inlet_limit():
    r = m.Ring()
    _, _, v, _, _ = m.operating_state(r, 618e3, inlet=0)
    assert v == pytest.approx(r.omega*r.pos[0])


@pytest.mark.parametrize("f", [.1, .3])
def test_kepler_release_periapsis_and_half_period(f):
    r = m.Ring(f=f)
    state, _ = m.integrate_fault(r, r.omega*r.pos[0], periods=1, count=3)
    expected = r.d*(1-f*f)/(1+f*f)
    assert state["integrated_rp_R"] == pytest.approx(expected/m.R, rel=2e-10)
    assert state["time_to_peri_days"] == pytest.approx(state["period_days"]/2, rel=2e-10)


def test_circular_and_pericenter_release_limits():
    r = m.Ring()
    assert m.fallback_apsides(r.d, np.sqrt(m.MU/r.d))[0] == pytest.approx(r.d)
    assert m.fallback_apsides(r.d, 1.1*np.sqrt(m.MU/r.d))[0] == r.d
    with pytest.raises(ValueError):
        m.fallback_apsides(r.d, 2*np.sqrt(m.MU/r.d))


@pytest.mark.parametrize("angle", [0, .09, .4])
def test_cone_integral_and_angular_momentum_flux(angle):
    r = m.Ring()
    vi, _, v, axis, _ = m.operating_state(r, 618e3, angle)
    dirs, weights = m.cone_samples(axis, angle)
    np.testing.assert_allclose(weights@dirs, m.cone_mean(angle)*axis, atol=8e-15)
    orbit = np.array([0,v,0])
    inlet = vi*r.pos/r.d
    hscale = r.pos[0]*v
    pickup = np.cross(r.pos, inlet-orbit)[2]
    exhaust = weights@np.cross(r.pos, -618e3*dirs)[:, 2]
    assert (pickup+exhaust)/hscale == pytest.approx(0, abs=1e-14)
    emitted = weights@np.cross(r.pos, orbit+618e3*dirs)[:,2]
    assert emitted/hscale == pytest.approx(0, abs=1e-14)


def test_counter_rotation_requires_flux_weighted_h():
    r1, r2 = m.Ring(), m.Ring(11*m.R,.1)
    j1, j2 = [r.pos[0]**2 * r.omega for r in (r1,r2)]
    q1 = 1e12
    q2 = q1*j1/j2
    assert abs((q1*j1-q2*j2)/(q1*j1)) < 1e-14
    assert q1*j1 != q1*j2


def test_ballistic_radial_escape_and_bound_rejection():
    r = np.array([0.,0.,-10*m.R])
    u = 618e3
    asym, rp = m.hyperbola(r, [[0,0,-u]])
    np.testing.assert_allclose(asym[0], [0,0,-np.sqrt(u*u-2*m.MU/np.linalg.norm(r))])
    assert rp[0] == np.linalg.norm(r)
    with pytest.raises(ValueError):
        m.hyperbola(r, [[0,0,-1]])


def test_focused_cone_and_shell_vs_cartesian_propagation():
    ring = m.Ring()
    vi, _, v, axis, _ = m.operating_state(ring, 618e3)
    initial = np.r_[ring.pos, np.array([0,v,0])+618e3*axis]
    shell = .688*m.AU

    def rhs(_, state):
        pos = state[:3]
        return np.r_[state[3:], -m.MU*pos/np.linalg.norm(pos)**3]

    def crossing(_, state):
        return np.linalg.norm(state[:3])-shell

    sol = solve_ivp(rhs, [0, 1e9], initial, events=crossing,
                    method="DOP853", rtol=1e-11, atol=1e-5)
    asym, _ = m.hyperbola(ring.pos, initial[3:])
    pos = m.shell_crossing(ring.pos, initial[None, 3:], shell)
    np.testing.assert_allclose(sol.y_events[0][0,:3], pos[0], atol=5)
    np.testing.assert_allclose(sol.y[3:,-1], asym[0], atol=1.)
    h0 = np.cross(initial[:3], initial[3:])
    hit = sol.y_events[0][0]
    np.testing.assert_allclose(np.cross(hit[:3],hit[3:]), h0, rtol=1e-9, atol=1.)
    assert vi > m.WIND


def test_whole_cone_exclusion_and_unsafe_limits():
    r = m.Ring()
    _, _, v, axis, _ = m.operating_state(r,618e3)
    orbit = np.array([0,v,0])
    assert m.cone_certificate(r.pos,orbit,axis,618e3,m.CONE,5*m.R)
    assert not m.cone_certificate(r.pos,orbit,axis,618e3,np.pi/2,5*m.R)
    assert not m.cone_certificate(r.pos,np.zeros(3),-r.pos/r.d,618e3,0,m.R)


def test_legacy_jet_benchmark_and_quadrature_convergence():
    r = m.Ring()
    u = np.sqrt(2*m.MU/m.R)
    v = [0,r.omega*r.pos[0],-u]
    asym, rp = m.hyperbola(r.pos,v)
    assert -asym[0,2]/1000 == pytest.approx(587,abs=1)
    assert rp[0]/m.R == pytest.approx(9.950,abs=.001)
    a, b = [m.ring_case(r,618e3,order=k) for k in (6,12)]
    assert a["combined_N_W"] == pytest.approx(b["combined_N_W"],rel=1e-10)


def test_power_budget_and_local_vs_escaping_target():
    r = m.Ring()
    row = m.ring_case(r,618e3)
    point = m.design_point(r,row)
    assert point["combined_W"]*row["combined_N_W"] == pytest.approx(m.MS*1e-11)
    assert point["q_kg_s"]*r.g*r.f*row["mass_per_flow_s"] == pytest.approx(
        point["per_tug_gravity_z_N"]*m.N_TUG)
    assert point["combined_W"] == pytest.approx(point["surface_incident_W"]+point["engine_incident_W"])


def test_hover_capture_split_power_and_radial_limits():
    u = 618e3
    row = m.hover_case(u,angle=0.)
    d = .4*m.AU
    vi = np.sqrt(m.WIND**2+2*m.MU/d)
    p = row["primary_fraction"]
    assert p*u - (1-p)*u*m.cone_mean(m.RETURN_CONE) == pytest.approx(vi)
    assert row["escape_north_N_per_kg_s"] == pytest.approx(p*np.sqrt(u*u-2*m.MU/d))
    assert row["station_N_W"] == pytest.approx(row["escape_north_N_per_kg_s"]*2*m.DRIVE/u**2)
    assert row["return_all_hit"]
    assert not m.hover_case(250e3)["feasible"]


def test_polar_lane_force_periapsis_and_cant():
    p = m.polar_case()
    r = m.Ring(10*m.R,np.cos(np.deg2rad(p["colatitude_deg"])))
    orbit = np.array([0,p["vphi_km_s"]*1000,0])
    inlet = np.sqrt(m.WIND**2+2*m.MU/r.d)*r.pos/r.d
    net = inlet - orbit - m.cone_mean(m.CONE)*5e6*np.array(p["directed_axis"])
    np.testing.assert_allclose(net, p["mass_per_flow_s"]*m.ring_force(r,1,orbit[1]/r.pos[0]),atol=1e-8)
    assert p["fallback_peri_R"] == pytest.approx(3.)
    assert p["all_clear_3R"]
    assert not m.polar_case(618e3)["feasible"]


def test_adjustable_return_reproduces_light_frame_and_improves_equal_speed():
    u = 1200e3
    row = m.hover_case(u)
    vi = np.sqrt(m.WIND**2 + 2*m.MU/(.4*m.AU))
    ur = row["best_adjustable_return_km_s"]*1000
    p = (vi+m.cone_mean(m.RETURN_CONE)*ur)/(u*m.cone_mean(m.CONE)+m.cone_mean(m.RETURN_CONE)*ur)
    beam = (p*u*u + (1-p)*ur*ur)/(2*m.DRIVE)
    unit_primary = row["escape_north_N_per_kg_s"]/row["primary_fraction"]
    assert row["best_adjustable_return_N_W"] == pytest.approx(p*unit_primary/(beam+m.WORK/m.ETA_LIFT))
    assert row["best_adjustable_return_N_W"] >= row["combined_N_W"]


def test_encounter_screen_and_radial_feed_travel():
    polar = m.polar_case()
    r = m.Ring(10*m.R,np.cos(np.deg2rad(polar["colatitude_deg"])))
    state, _ = m.integrate_fault(r,polar["vphi_km_s"]*1000,periods=5)
    assert state["closest_other_center_km"] < 2*.001*r.d/1000
    assert state["first_sample_bracketed_exclusion_entry_day"] < state["encounter_day"]
    low = m.Ring()
    point = m.design_point(low,m.ring_case(low,618e3))
    time = point["radial_feed_flight_hours"]*3600
    assert (low.d-m.R)/np.sqrt(m.WIND**2+2*m.MU/m.R) < time
    assert time < (low.d-m.R)/np.sqrt(m.WIND**2+2*m.MU/low.d)


def test_lingering_radial_intake_conserves_total_angular_momentum():
    r = m.Ring()
    _, _, v, _, mass_per_flow = m.operating_state(r, 618e3)
    delayed = m.late_intake_isolation(r,v,mass_per_flow)
    assert delayed["angular_momentum_ratio"] == pytest.approx(1., rel=2e-11)
    tiny = m.late_intake_isolation(r,v,mass_per_flow,delay=.001)
    assert tiny["osculating_peri_R"] == pytest.approx(m.fallback_apsides(r.d,v)[0]/m.R,rel=1e-8)
