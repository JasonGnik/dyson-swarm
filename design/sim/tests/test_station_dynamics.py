"""Analytic checks for the station dynamics model."""
from pathlib import Path
import sys

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from station_dynamics import AXIS, DAY, Mode, forces, inputs, integrate, kinetic_power, momentum_cap, open_loop


@pytest.fixture(scope="module", params=["R", "R0"])
def engine(request):
    return inputs()[0][request.param]


def test_radial_kepler_fall(engine):
    gm = engine.gm_sun * engine.mass / engine.solar_mass
    center_time = np.pi * np.sqrt(engine.radius**3 / (8 * gm))
    q = engine.photosphere / engine.radius
    remaining = engine.time / np.sqrt(2) * (np.arcsin(np.sqrt(q)) - np.sqrt(q * (1 - q)))
    result = integrate(engine, 20 * DAY, Mode(primary_factor=0., return_factor=0.))
    impact = result.t_events[0][0] * engine.time
    assert (impact + remaining) / center_time == pytest.approx(1., rel=1e-4)


def test_open_loop_rate(engine):
    relative_g = engine.gm_sun * engine.mass / engine.solar_mass / engine.radius**2
    analytic = np.sqrt(2 * relative_g / engine.radius)
    assert 1 / open_loop(engine) == pytest.approx(analytic, rel=0.02)


def test_momentum_conservation(engine):
    mode = Mode(control=True, primary_factor=1.01, pointing_rad=1e-3)
    result = integrate(engine, 2 * DAY, mode)
    elapsed = result.t * engine.time
    velocity_scale = engine.radius / engine.time
    relative = result.y[3:6] * velocity_scale
    center = result.y[9:12] * velocity_scale
    sun = center - engine.station_mass / engine.mass * relative
    station = center + engine.solar_mass / engine.mass * relative
    momentum = engine.solar_mass * sun + engine.station_mass * station
    expected = -mode.primary_factor * engine.primary * elapsed * AXIS[:, None]
    error = np.linalg.norm(momentum - expected, axis=0)
    assert np.max(error[1:] / np.linalg.norm(expected[:, 1:], axis=0)) < 1e-8


@pytest.mark.parametrize("controlled", [False, True])
def test_perfect_balance(engine, controlled):
    mode = Mode(control=controlled)
    result = integrate(engine, 365 * DAY, mode)
    assert result.success
    assert np.max(np.abs(result.y[:6])) < 2e-14
    for state in result.y.T[::20]:
        assert np.linalg.norm(forces(engine, state, mode)[1] / engine.acceleration + AXIS) < 1e-12


def test_lateral_control_respects_solar_disk(engine):
    initial = np.zeros(15)
    initial[1:3] = [8e-4, 6e-4]
    mode = Mode(control=True, constrain_aim=True)
    result = integrate(engine, 90 * DAY, mode, initial)
    assert result.success and not len(result.t_events[0])
    for state in result.y.T[::10]:
        assert forces(engine, state, mode)[5] * engine.radius <= 0.500001 * engine.photosphere



def test_power_cap_and_primary_debit(engine):
    power = engine.available_return_power(1.)
    cap = momentum_cap(power, engine.hydrogen_flow)
    assert kinetic_power(cap, engine.hydrogen_flow) == pytest.approx(power)
    assert cap / engine.balance == pytest.approx(1., rel=1e-8)
    state = np.zeros(15)
    state[0] = -1e-3
    mode = Mode(control=True, primary_factor=1.01)
    _, _, throttle, _, clipped, _, _, _ = forces(engine, state, mode)
    assert clipped
    assert throttle * engine.balance == pytest.approx(engine.return_cap(1.01))
    assert kinetic_power(throttle * engine.balance, engine.hydrogen_flow) == pytest.approx(
        engine.available_return_power(1.01))



def test_deposition_conserves_momentum_with_prefilled_beam(engine):
    from station_dynamics import delayed_deposition

    delay = (engine.radius - engine.photosphere) / engine.return_speed
    times = np.array([0., delay / 2, delay, 1.5 * delay])
    launch = np.zeros((len(times), 3))
    solar, beam = delayed_deposition(engine, times, launch, launch)
    nominal = engine.return_cap(1.) * AXIS
    np.testing.assert_allclose(solar[0] * engine.solar_mass, -nominal, rtol=1e-10)
    np.testing.assert_allclose(solar[-1], np.zeros(3))
    np.testing.assert_allclose(beam[1] - beam[0], nominal * delay / 2, rtol=1e-10)
    np.testing.assert_allclose(beam[-1], np.zeros(3))
