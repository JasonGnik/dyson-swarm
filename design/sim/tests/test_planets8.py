"""Analytic limits, then published secular and unaveraged benchmarks."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import planets8 as p
import numpy as np
import pytest


def test_isolated_horizontal_stark_and_reversal():
    # With mutual gravity removed, the horizontal Stark slope is i K a.
    times = np.array([0., .001, .002])
    axis = p.ll.direction(0)
    system = np.zeros_like(p.ll.FREE)
    states = p.ll.pieces(times, times, np.array([axis, -axis]), system)
    expected = 1j * (axis[0] + 1j * axis[1]) * p.ll.K * times[1]
    np.testing.assert_allclose(states[1, :8] - states[0, :8], expected, atol=1e-15)
    np.testing.assert_allclose(states[-1], states[0], atol=1e-15)


def test_unaveraged_isolated_neptune_stark_slope():
    # Over many periods and at small impulse, de/dt = -3 (a × j) / (2 v).
    times = np.array([0., 100 * 2 * np.pi * p.ll.AXES[-1] * p.ll.AU / p.ll.SPEED[-1] / p.ll.YEAR])
    command = p.ll.direction(0)[None, :] * 1e-10
    control = p.integrate(times, times, command * 0, .05, indices=[7])
    forced = p.integrate(times, times, command, .05, indices=[7])
    e0, normal0 = control[0, :, 0]
    angular_momentum = normal0 * np.sqrt(1 - e0 @ e0)
    prediction = -1.5 * np.cross(command[0], angular_momentum) * times[-1] * p.ll.YEAR / p.ll.SPEED[-1]
    actual = forced[-1, 0, 0] - control[-1, 0, 0]
    assert np.linalg.norm(actual - prediction) < .01 * np.linalg.norm(prediction)


@pytest.mark.parametrize("latitude, brake, expected", [
    (-90, False, 6.02e-11), (-90, True, 4.45e-11),
    (-42.6, False, 2.23e-12), (-42.6, True, 2.32e-12),
])
def test_published_burn_only_limits(latitude, brake, expected):
    known = p.research_json("B_planets", "secular")
    source = next(x for x in known["checks"] if x["duration_Myr"] == 1
                  and x["latitude"] == latitude and x["braking"] == brake)
    a, planet, metric = p.ll.limits(1, latitude, brake, 2080)["0.01"]
    assert a == pytest.approx(expected, rel=.01)
    assert a == pytest.approx(source["fine"]["0.01"][0], rel=.01)
    assert (planet, metric) == ("Neptune", "e")


def test_published_80_kyr_rebound_check():
    source = p.research_json("B_planets", "validation")["longer"]
    t, edges = p.ll.grids(.08, True, 201)
    axis = p.ll.direction(-42.6)
    commands = source["acceleration"] * np.array([axis, -axis])
    base = p.integrate(t * 1e6, edges * 1e6, commands * 0, source["step_yr"])
    fired = p.integrate(t * 1e6, edges * 1e6, commands, source["step_yr"])
    delta_xy = fired[:, 0, -1, :2] - base[:, 0, -1, :2]
    peak = np.linalg.norm(delta_xy, axis=1).max()
    secular = abs(p.secular_delta(t, edges, commands)[0][:, 7]).max()
    assert peak == pytest.approx(.00799, rel=.01)
    assert peak == pytest.approx(source["nbody"]["e"][-1], rel=.01)
    assert secular == pytest.approx(source["secular"]["e"][-1], rel=.01)


@pytest.mark.parametrize("frequency_model", ["nominal", "alternate"])
def test_zero_acceleration_and_brake_coast_history(frequency_model):
    for latitude in (-90, 90):
        row, times, eccentricity = p.screen(
            0., latitude, .01, "brake_coast", .01, frequency_model=frequency_model)
        assert row["edges_Myr"] == [0, .005, .01, 3.01]
        assert all(edge in times for edge in row["edges_Myr"])
        assert eccentricity.max() < 1e-14
        assert row["earth_scalar_status"] == row["status"] == "PASS"


def test_oort_interpolation_reports_source_nodes():
    nodes = [{"acceleration_m_s2": 1e-12, "value": .2},
             {"acceleration_m_s2": 1e-10, "value": .6}]
    assert p.interpolate_nodes(nodes, 1e-11) == (pytest.approx(.4), nodes)
    assert p.interpolate_nodes(nodes, 1e-10) == (.6, [nodes[-1]])
    assert p.interpolate_nodes(nodes, 1e-9) == (None, [])


def test_belt_retention_circular_kepler_limit():
    mu = 4 * np.pi**2
    state = np.array([[[1., 0., 0.], [0., 2 * np.pi, 0.]]])
    final, mass, margin = p.retention_orbits(
        state, .0005, .1, .5, .5, mu, np.zeros(3), 0., 1., 1., 0.)
    np.testing.assert_allclose(final, state, atol=3e-4)
    assert mass == 1.
    assert margin[0] == pytest.approx(.5, abs=1e-5)
