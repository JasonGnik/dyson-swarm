"""Closed-form geometry and reviewer controls for the slotted cap."""
import math
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.stats import qmc

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from simcommon import load_params
from statite_cap import earth_cap_ir, face_radiosity, slotted_trace


@pytest.mark.parametrize("fill", [0., .4, 1.])
def test_equatorial_hemisphere_uniform_radiance(fill):
    # At an external equatorial observer the hemisphere occupies half the
    # apparent disk. Every far-side ray exits through the near hemisphere.
    ratio = .688
    outer = np.full(32, 2.)
    inner = np.full(32, 3.)
    observed = earth_cap_ir(inner, outer, np.linspace(0, 1, 33), ratio, fill, 1.)
    half_disk_over_pi = 1-math.sqrt(1-ratio**2)
    assert observed["outer"] == pytest.approx(2*fill*half_disk_over_pi, rel=1e-5)
    assert observed["inner"] == pytest.approx(3*fill*(1-fill)*half_disk_over_pi, rel=1e-5)


def test_two_face_gray_energy_budget():
    illumination = np.linspace(1, 2)
    f = .3
    _, inner, outer = face_radiosity(illumination, f, 100, .1, .45)
    # All outer light and the un-intercepted fraction of inner light escape.
    assert np.mean(outer+(1-f)*inner) == pytest.approx(np.mean(illumination)*10)


def test_mission_rim_reference_and_regraded_support():
    p = load_params()
    cfg, k = p["statite"], p["constants"]
    rim = (abs(p["planets"]["alpha_cen_latitude_deg"]) - cfg["max_planet_inclination_deg"]
           - math.degrees(math.asin(k["R_sun_m"]/(cfg["radius_AU"]*k["AU_m"]))))
    sample = qmc.Sobol(7, scramble=True, seed=19).random_base2(17)
    row = slotted_trace(p, rim, .1, models=("local",), samples=sample, bins=32)["local"]
    assert row["thrust_N"] == pytest.approx(6.501e16, rel=.005)
    lo, _, hi = row["panel_loading_g_m2_min_mean_max"]
    assert [lo, hi] == pytest.approx([1.70, 1.74], rel=.005)


def test_shade_audit_rejects_solar_only_area():
    from importlib.util import module_from_spec, spec_from_file_location

    spec = spec_from_file_location("shade_audit", Path(__file__).resolve().parents[2]/"evals/run_evals.py")
    audit = module_from_spec(spec)
    spec.loader.exec_module(audit)
    suite = audit.Suite()
    # The actual area implies the shaded flux. Reinstating a solar-only area
    # while retaining the published bolometric target must fail the audit.
    assert suite.shade_sizing()[0] == "WARN"
    shade = suite.shade
    direct_only = 1-1/shade["earth_gain_local_design"]
    shade["area"]["value"] *= direct_only/shade["blocking_fraction"]
    with pytest.raises(ValueError):
        suite.shade_sizing()
