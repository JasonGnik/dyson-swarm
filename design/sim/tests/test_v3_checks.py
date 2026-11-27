"""Regression checks for the v3 orbital and throughput models."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import v3_checks as v3


def test_reproduce_published_planets8_polar_limit():
    published = json.loads((v3.OUT / "planets8.json").read_text())
    limit = published["R_polar_acceleration_margins"]["step_coast"]["limit_m_s2"]
    row, _, _ = v3.p.screen(limit, 90, 1, "step_coast", v3.E_LIMIT)
    assert max(row["delta_e_over_limit"], row["plane_tilt_over_limit"]) == pytest.approx(1, rel=1e-7)
    assert row["binding_planet"] == "Neptune"
    history = [(0., 1., v3.ll.POLE), (1., 4., np.zeros(3))]
    system, free = v3.p.FREQUENCY_MODELS["nominal"]
    scale = limit / v3.ll.UNIT
    delta, _, _ = v3.mp.response(history, scale, system, free, cadence=v3.CADENCE_MYR,
                                 trace=True, bounded=False)
    bounded = v3.bound_between_samples(history, scale, system, free, abs(delta).max(axis=0))
    assert 1 <= bounded[7] / v3.E_LIMIT < 1.01


def test_matched_whfast_zero_thrust():
    _, fired, control = v3.matched_rebound(np.zeros(3), 300)
    np.testing.assert_array_equal(fired - control, np.zeros_like(control))


def test_film_life_identity():
    required, details = v3.film_check()
    for scenario, life in required.items():
        row = details[scenario]
        replacement = row["availability_adjusted_cap_mass_kg"] / (life * v3.ll.YEAR)
        assert replacement == pytest.approx(row["finished_output_kg_s"])
    assert required["tight"] / required["relaxed"] == pytest.approx(3)
