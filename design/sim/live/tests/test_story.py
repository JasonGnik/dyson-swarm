"""Close the exhibit's full-thrust accounting at the collector and the laser."""
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
EXPORTS = ROOT / "design/engine/caplan/exports"


def read(path):
    return json.loads(path.read_text())


def test_active_power_budget():
    p = read(ROOT / "web/sim/data/parameters.json")["values"]
    active = read(EXPORTS / "caplan_design.json")["active"]
    swarm = active["swarm"]
    assert p["power_total_W"] == swarm["total_collector_W"]
    assert p["power_polar_W"] == active["escape"]["polar_collector_W"]
    assert p["power_planets_W"] == swarm["planet_collector_W"]
    assert p["power_shepherds_W"] == swarm["cloud_collector_W"]
    allocations = [p[k] for k in ("power_polar_W", "power_planets_W", "power_shepherds_W")]
    assert sum(allocations) == pytest.approx(p["power_total_W"], rel=1e-14)
    assert [round(100 * w / p["power_total_W"], 2) for w in allocations] == [81.06, 18.80, 0.14]
    assert swarm["rated_W"] == pytest.approx(1.05 * sum(allocations))
    chain = p["polar_conversion"]
    emitted = allocations[0] * chain["concentrated_sun_to_DC"] * chain["DC_to_light"]
    profile = read(EXPORTS / "sim_params.json")["profiles"]["active"]
    assert emitted == pytest.approx(profile["events"][1]["beam_power_upper_W"]
                                    - profile["events"][0]["beam_power_upper_W"])
    assert round(100 * emitted / p["power_total_W"], 2) == 59.44
