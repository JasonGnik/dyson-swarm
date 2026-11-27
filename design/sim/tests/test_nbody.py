"""Analytic limits exercised before the full-system run."""
import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from nbody import ACCEL_UNIT, make_sim


def test_unforced_two_body_energy():
    sim = make_sim(circular_earth_only=True)
    initial = sim.energy()
    errors = []
    for year in range(1, 1001):
        sim.integrate(year, exact_finish_time=0)
        sim.synchronize()
        errors.append(abs(sim.energy() / initial - 1))
    assert max(errors) < 1e-9


def circular_trial(acceleration, direction, years, integrator):
    sim = make_sim(acceleration * ACCEL_UNIT * np.asarray(direction),
                   integrator=integrator, circular_earth_only=True)
    n = math.sqrt(sim.G * sum(p.m for p in sim.particles))
    times = np.linspace(0, years, 161)
    e = []
    for t in times:
        sim.integrate(t, exact_finish_time=(integrator == "ias15"))
        sim.synchronize()
        e.append(sim.particles[1].orbit(primary=sim.particles[0]).e)
    return times, np.array(e), n


@pytest.mark.parametrize("integrator", ["ias15", "whfast"])
def test_in_plane_stark_slope(integrator):
    acceleration = 1e-3
    times, e, n = circular_trial(acceleration, (1, 0, 0), 100, integrator)
    measured = np.polyfit(times, e, 1)[0]
    assert measured == pytest.approx(1.5 * acceleration / n, rel=0.03)


@pytest.mark.parametrize("integrator", ["ias15", "whfast"])
def test_polar_circular_stark_limit(integrator):
    acceleration = 1e-3
    _, e, n = circular_trial(acceleration, (0, 0, 1), 100, integrator)
    # No first-order eccentricity. At this phase the finite-force residual
    # is well below even one instantaneous acceleration/gravity ratio.
    assert max(e) < 0.1 * acceleration / n**2


@pytest.mark.parametrize("integrator", ["ias15", "whfast"])
def test_equal_impulse_stark_scaling(integrator):
    base = 2.5e-4
    _, e1, n = circular_trial(2 * base, (1, 0, 0), 100, integrator)
    _, e2, _ = circular_trial(4 * base, (1, 0, 0), 50, integrator)
    assert e1[-1] == pytest.approx(e2[-1], rel=0.05)
    assert e1[-1] == pytest.approx(math.sin(1.5 * base * 200 / n), rel=0.03)


def test_planet_peaks_use_vector_difference_and_orbital_plane_angle():
    from nbody import ELEMENTS, summarize

    names = list(ELEMENTS)
    neptune = names.index("Neptune")
    elements = np.zeros((2, len(names), 3))
    elements[:, :, 0] = 0.1
    elements[:, :, 1] = [row[0] for row in ELEMENTS.values()]
    elements[:, :, 2] = 30
    times = np.array([0., 100.])
    normals = np.broadcast_to([0.5, 0, math.sqrt(3) / 2], elements.shape).copy()
    vectors = np.broadcast_to([0, 0.1, 0], elements.shape).copy()
    control = (times, elements, vectors, 0, normals)

    forced_vectors = vectors.copy()
    forced_vectors[1, neptune] = [0, -0.1, 0]
    forced_normals = normals.copy()
    forced_normals[1, neptune, 0] = -0.5
    forced = (times, elements, forced_vectors, 0, forced_normals)

    metrics = summarize(forced, control)
    assert metrics["binding_planet"] == "Neptune"
    assert set(metrics["per_planet"]) == set(names)
    assert metrics["per_planet"]["Neptune"] == pytest.approx({
        "max_delta_e_vec": 0.2, "max_abs_delta_e": 0, "max_tilt_deg": 60,
    })
    assert summarize(control, control)["binding_planet"] is None


def test_configured_pole_and_epoch_matching():
    from nbody import polar_direction, vector_difference

    np.testing.assert_array_equal(polar_direction(-90), [0, 0, -1])
    np.testing.assert_array_equal(polar_direction(90), [0, 0, 1])
    control = (np.array([0., 9.99, 20.01]), None, np.zeros((3, 8, 3)))
    forced = (np.array([0., 20.01]), None, np.ones((2, 8, 3)))
    delta, indices = vector_difference(forced, control)
    np.testing.assert_array_equal(indices, [0, 2])
    np.testing.assert_array_equal(delta, forced[2])
    with pytest.raises(ValueError, match="epochs"):
        vector_difference((np.array([0., 20.]), *forced[1:]), control)
