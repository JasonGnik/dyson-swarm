"""Analytic and regression checks for the paired station model."""
from dataclasses import replace
from pathlib import Path
import sys

import numpy as np
import pytest
from scipy.optimize import brentq

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from station_fault import (
    AXIS, DAY, Architecture, fault_suite, load_plants, momentum_rates, power_bridge,
    propagate, radial_fall_time, scenario,
)


@pytest.fixture(scope="module", params=["R", "R0"])
def plant(request):
    return load_plants()[request.param]


def test_photosphere_impact_time(plant):
    expected = radial_fall_time(plant.radius_m, plant.solar_radius_m, plant.gm)
    t, states, impact = propagate(plant, 20 * DAY, 0., np.zeros(2))
    assert impact
    assert expected / DAY == pytest.approx(16.3, abs=0.06)
    assert t[-1] == pytest.approx(expected, rel=1e-8)
    assert plant.radius_m + states[-1, 0] == pytest.approx(plant.solar_radius_m)


def test_one_module_latency(plant):
    n, latency = 10, 0.025
    primary, balance = plant.thrust_N, plant.thrust_N + plant.weight
    lost_acceleration = (plant.thrust_N + plant.weight) / (n * plant.mass_kg)
    assert lost_acceleration == pytest.approx(plant.thrust_N / (n * plant.mass_kg), rel=2e-7)
    _, states, _ = propagate(plant, latency, primary, balance * (1 - 1 / n) * AXIS)
    assert states[-1, 2] == pytest.approx(-lost_acceleration * latency, rel=1e-10)
    assert states[-1, 0] == pytest.approx(-0.5 * lost_acceleration * latency**2, rel=1e-10)


def test_both_off_kepler_state(plant):
    duration = 2 * DAY
    _, states, _ = propagate(plant, duration, 0., np.zeros(2))
    expected_radius = brentq(
        lambda r: radial_fall_time(plant.radius_m, r, plant.gm) - duration,
        plant.solar_radius_m, plant.radius_m,
    )
    expected_speed = np.sqrt(2 * plant.gm * (1 / expected_radius - 1 / plant.radius_m))
    assert states[-1, 0] == pytest.approx(expected_radius - plant.radius_m, rel=2e-9)
    assert states[-1, 2] == pytest.approx(-expected_speed, rel=2e-9)


def test_momentum_conservation(plant):
    returning = (plant.thrust_N + plant.weight) * np.array([0.999, 0.001])
    gravity = -plant.weight * AXIS
    for deposition in (np.zeros(2), returning * 0.6):
        rates = momentum_rates(plant.thrust_N, returning, gravity, deposition)
        _, states, _ = propagate(plant, 0.02, plant.thrust_N, returning)
        assert states[-1, 2:] * plant.mass_kg == pytest.approx(rates[0] * 0.02, rel=1e-10)
        assert np.linalg.norm(np.sum(rates, axis=0)) <= 4 * np.finfo(float).eps * np.max(abs(rates))


def test_recommended_design_and_negative_controls(plant):
    arch = Architecture()
    assert all(record["passes"] for record, _, _ in fault_suite(plant, arch).values())
    assert not scenario(plant, arch, 3600, 1., 0.)[0]["passes"]
    assert not scenario(plant, replace(arch, return_power_margin=0), 3600, 0., 0.)[0]["passes"]
    assert not power_bridge(plant, 1)["fits_dry_mass_even_without_feed"]


def test_full_return_bank_trip_timing_matters():
    plant = load_plants()["R"]
    assert not scenario(plant, Architecture(), 3600, 0., 0., skew=0.01)[0]["passes"]
