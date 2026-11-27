"""Regression checks for the mission propagator and command history."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mission_profile as mission


@pytest.mark.parametrize("latitude, expected", [(-90, 6.02e-11), (-42.6, 2.23e-12)])
def test_published_one_myr_burn_only(latitude, expected):
    system, free = mission.p.FREQUENCY_MODELS["nominal"]
    history = mission.legs([mission.pulse(0, 1, mission.ll.direction(latitude))])
    from scipy.optimize import brentq

    def excess(scale):
        peaks = mission.response(history, scale, system, free, cadence=.0005,
                                 coast=False, bounded=False)
        return max(peaks / mission.LIMITS) - 1

    result = mission.ll.UNIT * brentq(excess, 0, 1)
    assert result == pytest.approx(expected, rel=.01)


def test_zero_ramp_reproduces_piecewise_step():
    system, free = mission.p.FREQUENCY_MODELS["nominal"]
    edges = np.array([0., .5, 1.])
    history = mission.legs(mission.brake(1., 0.))
    controls = .01 * np.array([mission.ALPHA, -mission.ALPHA])
    times = np.linspace(0, 1, 2001)
    direct = abs(mission.ll.pieces(times, edges, controls) - mission.ll.free(times)).max(axis=0)
    actual = mission.response(history, .01, system, free, cadence=.0005,
                              coast=False, bounded=False)
    np.testing.assert_allclose(actual, direct, rtol=0, atol=1e-14)


def test_linear_response_small_polar_thrust():
    system, free = mission.p.FREQUENCY_MODELS["nominal"]
    history = mission.legs([mission.pulse(0, 1, mission.POLE, .01)])
    args = dict(bounded=False)
    low = max(mission.response(history, 2e-7, system, free, **args) / mission.LIMITS)
    high = max(mission.response(history, 4e-7, system, free, **args) / mission.LIMITS)
    assert high / low == pytest.approx(2., abs=1e-6, rel=0)


def test_symmetric_brake_ramps_preserve_zero_velocity():
    profile = mission.brake(2, .1)
    v, d = mission.kinematics(profile, 1e-10, 2)
    np.testing.assert_allclose(v, 0, atol=1e-10)
    expected = 1e-10 * mission.ll.MYR**2 / mission.LY * .9 * mission.ALPHA
    np.testing.assert_allclose(d, expected, rtol=1e-13)


def test_frequency_interval_bound_dominates_off_grid_and_smooth_ramp():
    profile = [mission.pulse(0, .2, mission.POLE, .1, "cosine")]
    acceleration = 3e-11
    coarse = mission.legs(profile, mission.VERIFY_RAMP_STEP)
    exact_like = mission.legs(profile, .0001)
    bound = {(model, sign): peak + mission.ramp_error(profile, acceleration)
             for model, sign, peak in mission.frequency_interval_peaks(coarse, acceleration, True)}
    for model, shift, sign, peak in mission.scenario_peaks(exact_like, acceleration, poles=True, nodes=7):
        assert np.all(peak <= bound[model, sign] + 1e-12), (model, shift, sign)


def test_integer_period_pulses_finish_before_horizon():
    period = mission.frequency_cases(1)[0][2]
    profile = mission.period_train(10, period, 1, 1, .1)
    assert profile[-1][1] <= 10
    for index, (start, stop, _, _, _) in enumerate(profile):
        assert start == pytest.approx(2 * index * period)
        assert stop - start == pytest.approx(period)
