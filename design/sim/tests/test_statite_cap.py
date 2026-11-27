import sys
from pathlib import Path

import numpy as np
from scipy.stats import qmc

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from statite_cap import (disk_factor, eq34, optical_balance, ray_bundle,
                         sphere_hit, thermal_balance, trace)


def samples():
    return qmc.Sobol(7, scramble=True, seed=21).random_base2(15)


def test_point_returns_to_center_and_finite_disk_preserves_impact():
    for q in (0, .00832, .25):
        _, radial, incident, reflected = ray_bundle(samples(), q, 1.31, 0, 0)
        incident_b = np.linalg.norm(np.cross(radial, incident), axis=1)
        reflected_b = np.linalg.norm(np.cross(radial, reflected), axis=1)
        np.testing.assert_allclose(incident_b, reflected_b, atol=5e-16)
        hit, landing = sphere_hit(radial, reflected, q)
        assert hit.all()
        np.testing.assert_allclose(np.linalg.norm(landing, axis=1), q, atol=5e-16)
        np.testing.assert_allclose((incident*radial).sum(axis=1).mean(),
                                   disk_factor(q), atol=1e-8)
        if q:
            _, source = sphere_hit(radial, -incident, q)
            assert np.median(np.linalg.norm(landing - source, axis=1)) > q


def test_eq34_limits_and_uniform_perfect_momentum():
    assert eq34(1, 1, 0) == 0
    np.testing.assert_allclose(eq34(1, 1, np.pi/2), .5)
    rim, q = np.deg2rad(75), .00832
    f = eq34(1, 1, rim)
    rays = trace(samples(), q, rim, 0, 0, 32)
    model = optical_balance(rays, 32, 1, 1, 0, f, 1, False)
    assert model["return_fraction"] == 1
    np.testing.assert_allclose(model["gain"], 1/(1 - f))
    np.testing.assert_allclose(model["solar_plus_specular_thrust_N"],
                               f*disk_factor(q), atol=1e-8)


def test_local_recycling_conserves_power_and_slope_loses_return():
    rim = np.deg2rad(75)
    f = eq34(1, 1, rim)
    for slope in (.0001, .005):
        rays = trace(samples(), .00832, rim, slope, .0001, 32)
        model = optical_balance(rays, 32, 1, .9, .1, f, 1, True)
        assert 0 < model["return_fraction"] < 1
        np.testing.assert_allclose(model["emitted_luminosity_over_L"],
                                   1 + model["returned_power_W"])
        escaped_solar = model["emitted_luminosity_over_L"] - f*model["gain"]
        np.testing.assert_allclose(escaped_solar + model["missed_reflected_power_W"]
                                   + model["absorbed_power_W"], 1)
        if slope == .005:
            assert model["return_fraction"] < .3


def test_thermal_exchange_heats_and_adds_radial_pressure():
    rim = np.deg2rad(75)
    args = (np.ones(32), samples(), rim)
    bare, pressure, recoil = thermal_balance(*args, 0, 100, .1, .45, 1, 1)
    warm, trapped_pressure, _ = thermal_balance(
        *args, eq34(1, 1, rim), 100, .1, .45, 1, 1)
    assert np.all(warm > bare)
    assert np.all(trapped_pressure > 0)
    np.testing.assert_allclose(pressure, 0)
    assert recoil == 0
