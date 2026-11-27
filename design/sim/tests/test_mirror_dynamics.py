import numpy as np
import pytest

from sim.mirror_dynamics import circular_period, plate_acceleration, propagate, swept_box


def test_kepler_period_without_srp():
    assert circular_period(0) == pytest.approx(2 * np.pi, rel=1e-6)


@pytest.mark.parametrize("beta", [0.2424555214, 0.8])
def test_radial_beta_period(beta):
    assert circular_period(beta) == pytest.approx(2 * np.pi / np.sqrt(1 - beta), rel=1e-9)


def test_conservation_for_ten_eccentric_orbits():
    beta, eccentricity = 0.2424555214, 0.35
    mu = 1 - beta
    speed = np.sqrt(mu * (1 + eccentricity) / (1 - eccentricity))
    initial = np.array([[1 - eccentricity, 0, 0, 0, speed, 0]])
    states, _ = propagate(initial, np.linspace(0, 20 * np.pi / np.sqrt(mu), 1001), beta)
    position, velocity = states[:, 0, :3], states[:, 0, 3:]
    energy = np.sum(velocity**2, axis=1) / 2 - mu / np.linalg.norm(position, axis=1)
    momentum = np.linalg.norm(np.cross(position, velocity), axis=1)
    assert np.max(np.abs(energy / energy[0] - 1)) < 1e-8
    assert np.max(np.abs(momentum / momentum[0] - 1)) < 1e-8


def test_isotropic_periodic_box_collision_rate():
    rng = np.random.default_rng(8393)
    velocity = rng.normal(size=(2, 400_000, 3))
    velocity /= np.linalg.norm(velocity, axis=2, keepdims=True)
    relative = velocity[0] - velocity[1]
    hits, _ = swept_box(rng, relative)
    # Unit number density, mean relative speed 4/3 for unit-speed isotropic
    # particles, encounter cross section pi b^2 and trial time 0.25 / speed.
    simulated = np.mean(hits * np.linalg.norm(relative, axis=1)) / 0.25
    assert simulated == pytest.approx(np.pi * 0.15**2 * 4 / 3, rel=0.10)


def test_statite_radial_offset_is_neutral():
    initial = np.array([[1, 0, 0, 0, 0, 0], [1.00001, 0, 0, 0, 0, 0]])
    states, _ = propagate(initial, np.linspace(0, 50, 101), 1)
    np.testing.assert_allclose(states, np.broadcast_to(initial, states.shape), rtol=0, atol=1e-14)


def test_plate_oblique_absorption_and_reflection():
    normal = np.array([[0.6, 0.8, 0]])
    position = np.array([[2., 0, 0]])
    expected_srp = 0.6 * (0.1 * np.array([1., 0, 0]) + 2 * 0.9 * 0.6 * normal[0]) / 4
    computed = plate_acceleration(position, 1.9, 0.9, normal)
    np.testing.assert_allclose(computed[0] + [0.25, 0, 0], expected_srp)
