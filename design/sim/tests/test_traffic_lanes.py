import numpy as np
import pytest
import rebound

from sim.mirror_dynamics import propagate
from sim.simcommon import load_params
from sim.traffic_lanes import PLANETS, free_precession, random_annulus, walker_pair


def test_equal_period_coplanar_slots_preserve_separation_for_ten_orbits():
    beta = 0.24
    speed = np.sqrt(1 - beta)
    phase = np.array([0., 0.7])
    position = np.column_stack((np.cos(phase), np.sin(phase), np.zeros(2)))
    velocity = speed * np.column_stack((-np.sin(phase), np.cos(phase), np.zeros(2)))
    states, _ = propagate(np.column_stack((position, velocity)),
                          np.linspace(0, 20 * np.pi / speed, 1201), beta)
    separation = np.linalg.norm(states[:, 1, :3] - states[:, 0, :3], axis=1)
    np.testing.assert_allclose(separation / separation[0], 1., atol=1e-9, rtol=0.)


def test_walker_pair_minimum_and_mutual_node_timing():
    # Opposite ascending nodes leave the reference plane's x axis as the mutual node line.
    radius, motion, inc = 3., 2., np.deg2rad(35)
    delay = 0.4
    node = [0., np.pi]
    phase = [0., np.pi - delay]
    distance, times = walker_pair(radius, motion, inc, node, phase)
    assert distance == pytest.approx(2 * radius * np.cos(inc) * np.sin(delay / 2))
    np.testing.assert_allclose(times, [np.pi / motion, (np.pi + delay) / motion], atol=1e-14)

    def vectors(t):
        u = motion * np.asarray(t)[..., None] + phase
        cos_u, sin_u = np.cos(u), np.sin(u)
        return radius * np.stack((cos_u * [1, -1], sin_u * np.cos(inc) * [1, -1],
                                  sin_u * np.sin(inc)), axis=-1)

    sampled = vectors(np.linspace(0, 2 * np.pi / motion, 10001))
    assert np.min(np.linalg.norm(sampled[:, 1] - sampled[:, 0], axis=1)) == pytest.approx(distance, rel=1e-5)
    np.testing.assert_allclose(vectors(times)[[0, 1], [0, 1]], [[-radius, 0, 0]] * 2, atol=1e-14)
    collision, _ = walker_pair(radius, motion, inc, node, [0., np.pi])
    assert collision == pytest.approx(0., abs=1e-14)


def test_randomized_annulus_reproduces_swept_and_kinetic_rates():
    params = load_params(version="v2")
    mirror, constants = params["lifting_mirror"], params["constants"]
    beta = constants["L_sun_W"] * (1 + mirror["reflectivity"]) / (
        4 * np.pi * constants["c_m_s"] * constants["GM_sun_m3_s2"] * mirror["areal_density_g_m2"] / 1000
    )
    result = random_annulus(params, beta, mirror["side_m"])
    assert result["sphere_simulated_rate_per_mirror_year"] == pytest.approx(378., rel=0.025)
    assert result["sphere_kinetic_rate_per_mirror_year"] == pytest.approx(378., rel=0.025)
    assert result["kinetic_from_moments_per_year"] == pytest.approx(378., rel=0.025)


def test_rebound_nodal_regression_matches_laplace_lagrange():
    params = load_params(version="v2")["constants"]
    planet_radius, _, planet_gm = PLANETS["Venus"]
    mass = planet_gm * 1e9 / params["GM_sun_m3_s2"]
    beta = 0.218
    simulation = rebound.Simulation()
    simulation.G = 1.
    simulation.integrator = "ias15"
    simulation.add(m=1.)
    simulation.add(m=mass, a=planet_radius)
    radius, inc = 0.4, 0.01
    speed = np.sqrt((1 - beta) / radius)
    simulation.add(x=radius, vy=speed * np.cos(inc), vz=speed * np.sin(inc))
    simulation.N_active = 2
    simulation.move_to_com()

    def radiation_pressure(pointer):
        sun, _, sail = pointer.contents.particles
        dx, dy, dz = sail.x - sun.x, sail.y - sun.y, sail.z - sun.z
        coefficient = beta / (dx**2 + dy**2 + dz**2)**1.5
        sail.ax += coefficient * dx
        sail.ay += coefficient * dy
        sail.az += coefficient * dz

    simulation.additional_forces = radiation_pressure
    times = np.linspace(0., 200 * 2 * np.pi, 401)
    nodes = []
    for time in times:
        simulation.integrate(time)
        sun, _, sail = simulation.particles
        # The pole direction is independent of the gravity parameter used to extract it.
        nodes.append(sail.orbit(primary=sun).Omega)
    rate = np.polyfit(times, np.unwrap(nodes), 1)[0]
    expected = -free_precession(radius, 1 - beta, planet_radius, mass)
    assert rate == pytest.approx(expected, rel=0.05)
