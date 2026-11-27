import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import light_delivery as light
import numpy as np
import pytest


def reflect(distance, radius, disk, jitter=None, jitter_urad=0):
    count = len(disk)
    centers = np.tile([distance, 0., 0.], (count, 1))
    zeros = np.zeros_like(disk)
    return light.trace(centers, np.zeros(3), radius, 0, disk, zeros, zeros,
                       zeros if jitter is None else jitter, 0, jitter_urad, 0)


def test_point_source_reflects_to_center():
    origins, rays, weights = reflect(90, 0, np.zeros((10, 2)))
    np.testing.assert_allclose(rays, np.tile([-1., 0., 0.], (10, 1)))
    np.testing.assert_allclose(origins + 90 * rays, 0)
    np.testing.assert_allclose(weights, 1)


def test_finite_disk_angle_and_image_size():
    radius, distance = 6.957e8, 0.4 * 1.495978707e11
    angle = np.linspace(0, 2 * np.pi, 128)
    origins, rays, _ = reflect(distance, radius, np.column_stack(
        (np.cos(angle), np.sin(angle))))
    ray_angles = np.arctan2(np.linalg.norm(rays[:, 1:], axis=1), -rays[:, 0])
    np.testing.assert_allclose(ray_angles, radius / distance, rtol=0.02)
    image = origins - (distance / rays[:, :1]) * rays
    image_radius = np.linalg.norm(image[:, 1:], axis=1)
    expected = radius / np.sqrt(1 - (radius / distance)**2)
    np.testing.assert_allclose(image_radius, expected, rtol=0.02)
    hits, points = light.sphere_hits(origins, rays, expected)
    assert hits.all()
    assert np.all(points[:, 0] >= 0)


def test_point_source_gaussian_jitter_matches_rayleigh():
    count, distance, normal_sigma = 150_000, 100., 140e-6
    jitter = np.random.default_rng(71).normal(size=(count, 2))
    origins, rays, _ = reflect(distance, 0, np.zeros_like(jitter),
                                  jitter, normal_sigma * 1e6)
    image = origins - (distance / rays[:, :1]) * rays
    radii = np.linalg.norm(image[:, 1:], axis=1)
    beam_width = 2 * normal_sigma * distance
    for rho in beam_width * np.array([0.5, 1, 2]):
        expected = -np.expm1(-rho**2 / (2 * beam_width**2))
        error = np.sqrt(expected * (1 - expected) / count)
        assert abs((radii <= rho).mean() - expected) < 4 * error


def test_intercepted_power_is_reflected_plus_absorbed():
    mirror = light.load_params(version="v2")["lifting_mirror"]
    power = 3.828e25
    reflected, absorbed = light.split_power(power, mirror["reflectivity"], mirror["absorptance"])
    assert reflected + absorbed == pytest.approx(power)
    assert reflected / power == pytest.approx(mirror["reflectivity"])


@pytest.mark.parametrize("tau", [0.1, 0.2, 0.6])
def test_random_square_screens_approach_poisson(tau):
    result = light.screen_ray_test(tau, np.random.default_rng(43))
    # Rays share a screen realization, so use a tolerance for tile overlaps.
    assert result["ray_transmission"] == pytest.approx(np.exp(-tau), abs=0.012)
    assert result["finite_tile_transmission"] == pytest.approx(np.exp(-tau), abs=0.001)
    assert tau * light.screen_transmission(tau) == pytest.approx(1 - np.exp(-tau))


def test_radial_facets_return_the_full_finite_disk():
    radius, distance = 1.0, 86.0
    disk = np.array([[0, 0], [0.3, 0.4], [0, 0.99]])
    centers = np.tile([distance, 0., 0.], (len(disk), 1))
    zeros = np.zeros_like(disk)
    origins, rays, _ = light.trace(centers, None, radius, 0, disk, zeros, zeros,
                                    zeros, 0, 0, 0.6)
    hits, points = light.sphere_hits(origins, rays, radius)
    assert hits.all()
    np.testing.assert_allclose(np.linalg.norm(points, axis=1), radius)
    np.testing.assert_allclose(np.linalg.norm(np.cross(origins, rays), axis=1),
                               radius * np.linalg.norm(disk, axis=1))


def test_radiance_ceiling_and_cap_area():
    constants = light.load_params(version="v2")["constants"]
    radius = constants["R_sun_m"]
    flux = constants["L_sun_W"] / (4 * np.pi * radius**2)
    bound = light.radiance_bound(flux, 0.6)
    assert bound == pytest.approx(7.87e7, rel=0.01)
    assert light.radiance_bound(flux, 0) == flux
    power = light.load_calc("02_engine", version="v2")["realistic"]["delivered"]
    projected = light.projected_cap_radius(power / bound, radius)
    angle = np.arccos(1 - power / (bound * 2 * np.pi * radius**2))
    assert projected == pytest.approx(radius * np.sin(angle))
    assert projected / radius == pytest.approx(0.4794, rel=0.001)
    assert light.cap_area(projected, radius) * bound == pytest.approx(power)


def test_binomial_interval_zero_hits():
    assert light.binomial_interval(0, 100) == pytest.approx(
        [0, 1 - 0.025**(1 / 100)])


def test_production_spot_fluxes_respect_radiance_bound(monkeypatch):
    results = {}
    monkeypatch.setattr(light, "save_json", results.__setitem__)
    monkeypatch.setattr(light, "plot_results", lambda *args: None)
    light.main([])
    data = results["light_delivery"]
    for case in [*data["cases"], data["radial_return_case"]]:
        assert all(row["added_flux_W_m2"] <= data["radiance_bound_W_m2"]
                   for row in case["spots"])
        assert case["spots"][-1]["delivered_W"] <= case["whole_sun_W"]
    assert data["radial_return_ratio_to_design_delivered_power"] == pytest.approx(0.958, abs=0.005)


def test_bad_calc_unit_identifies_file_key_and_unit(tmp_path, monkeypatch):
    import simcommon

    path = tmp_path / "calcs" / "out" / "bad.json"
    path.parent.mkdir(parents=True)
    path.write_text('{"group": [{"power": {"value": 1, "unit": "bad_watts"}}]}')
    monkeypatch.setattr(simcommon, "ROOT", tmp_path)
    with pytest.raises(ValueError, match=r"bad\.json.*group\[0\]\.power.*bad_watts"):
        simcommon.load_calc("bad")
