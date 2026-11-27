from math import pi
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hotspot_lift import (  # noqa: E402
    eddington_flux,
    energy_limited_mdot,
    parker_velocity,
    sonic_radius,
    spot_temperature,
    tiring_efficiency,
)

GM = 1.3271244e20
R = 6.957e8
L = 3.828e26
C = 299792458
SIGMA = 5.670374419e-8


def test_parker_critical_radius_and_sonic_velocity():
    sound_speed = 150_000.0
    critical = sonic_radius(GM, sound_speed)
    assert critical == pytest.approx(GM / (2 * sound_speed**2), rel=1e-12)
    assert parker_velocity(critical, critical, sound_speed) == pytest.approx(sound_speed)
    inner = parker_velocity(0.99 * critical, critical, sound_speed)
    outer = parker_velocity(1.01 * critical, critical, sound_speed)
    assert inner < sound_speed < outer
    assert (outer - inner) / (0.02 * critical) == pytest.approx(sound_speed / critical, rel=1e-4)


@pytest.mark.parametrize("fraction", [0.0, 0.17, 1.0])
def test_energy_limited_mass_loss(fraction):
    power = 2.92842e25
    assert energy_limited_mdot(power, fraction, GM, R) * GM / R == pytest.approx(fraction * power)


def test_unilluminated_spot_recovers_iau_temperature():
    assert spot_temperature(L / (4 * pi * R**2), 0, SIGMA) == pytest.approx(5772, abs=1)


def test_eddington_flux():
    flux = eddington_flux(GM, R, C, 0.034)
    analytic_gravity = 274.20011165737316
    assert flux == pytest.approx(C * analytic_gravity / 0.034, rel=1e-8)
    assert 0.034 * flux / C == pytest.approx(GM / R**2)


def test_grey_continuum_tiring_limit():
    from math import log

    assert tiring_efficiency(1.0) == 0
    assert tiring_efficiency(2 * log(2)) == pytest.approx(0.5)


def test_reachable_full_power_caps_and_incremental_lift():
    from hotspot_lift import screen

    result = screen(include_s1=False)
    bound = result["radiance_bound_W_m2"]
    assert bound == pytest.approx(7.87e7, rel=0.01)
    assert result["electron_eddington_ratio_at_radiance_bound"] == pytest.approx(5.9e-5, rel=0.01)
    for row in result["sweep"]:
        assert row["delivered_flux_W_m2"] <= bound
        assert row["spot_area_m2"] * row["delivered_flux_W_m2"] == pytest.approx(
            result["case_R_delivered_power_W"])
        assert row["electron_continuum_cold_wind_efficiency"] == 0
        for case in row["deposition_sensitivity"]:
            assert 0 <= case["lift_efficiency"] <= case["deposited_fraction"] + 1e-15
            assert case["lift_efficiency"] == pytest.approx(
                case["lift_work_W"] / result["case_R_delivered_power_W"])


def test_required_density_at_half_efficiency():
    from hotspot_lift import screen

    result = screen(include_s1=False)
    assert result["ideal_direct_coronal_Parker_efficiency_range"][1] < 0.5
    for case in result["conditions_for_design_efficiency_at_radiance_bound"]:
        assert case["deposited_fraction"] > 0.5
        assert case["base_density_over_quiet_high"] > 1000
        assert case["lift_efficiency"] == pytest.approx(0.5)
