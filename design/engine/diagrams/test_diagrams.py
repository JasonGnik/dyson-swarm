from pathlib import Path
import json
import re
import importlib.util
import math

from PIL import Image
import pytest

# Load this sibling explicitly, even with pytest's importlib import mode.
script = Path(__file__).with_name("make_diagrams.py")
spec = importlib.util.spec_from_file_location("engine_diagrams", script)
diagrams = importlib.util.module_from_spec(spec)
spec.loader.exec_module(diagrams)


@pytest.mark.parametrize("missing", [False, True], ids=["project-results", "results-pending"])
def test_six_complete_pngs(tmp_path, missing):
    root = tmp_path / "empty" if missing else diagrams.ROOT
    out = tmp_path / "out"
    diagrams.render(root, out)
    assert {p.name for p in out.glob("*.png")} == {
        "01_photon_cap.png", "02_lifting_gas.png", "03_active_lift_flow.png",
        "04_station_and_tugs.png", "05_push_per_joule.png", "06_loop_verdict.png",
    }
    for path in out.glob("*.png"):
        with Image.open(path) as im:
            im.load()
            assert im.format == "PNG"
            assert im.size == (1920, 1080)
            low, high = im.convert("L").getextrema()
            assert high > low


def test_beam_accounts_have_separate_losses():
    # Lossless routing reduces to thrust divided by total delivered power.
    assert diagrams.all_in_rate(-6, (4, 1), (2, 1)) == 1
    # With two independent routes sum the collected watts, not their efficiencies.
    assert diagrams.all_in_rate(6, (4, .25), (2, .5)) == pytest.approx(.3)
    assert diagrams.all_in_rate(0, (4, 1)) == 0
    assert math.isnan(diagrams.all_in_rate(6, (4, float("nan"))))


def test_zero_and_unknown_remain_distinct():
    assert diagrams.num(0) == "0"
    assert diagrams.pct(float("nan")) == "pending"


def test_live_zero_port_is_separate_from_archived_route(tmp_path):
    current = tmp_path / diagrams.DS
    current.parent.mkdir(parents=True)
    current.write_text(json.dumps({"installed_relay_field_capacity": {"coronal_RF_W": 0}}))
    legacy = tmp_path / diagrams.R1
    legacy.parent.mkdir(parents=True)
    legacy.write_text(json.dumps({"routes": {"optical_gateway_RF_at_column_per_collected_W": .5}}))
    loaded = diagrams.Data(tmp_path)
    assert loaded.v(diagrams.DS, "installed_relay_field_capacity", "coronal_RF_W") == 0
    assert loaded.radio == .5
    assert math.isnan(loaded.opt)


@pytest.fixture
def data():
    return diagrams.Data(diagrams.ROOT)


def saved(path):
    return json.loads((diagrams.ROOT / path).read_text())


def labels(fig):
    return [text.get_text() for text in fig.axes[0].texts]


@pytest.mark.parametrize("filename", diagrams.FIGURES)
def test_published_figure_and_footnote_sources(filename, data):
    with Image.open(diagrams.HERE / "out" / filename) as png:
        assert png.size == (1920, 1080)
        png.verify()
    fig = diagrams.FIGURES[filename](data)
    try:
        footer, = [s for s in labels(fig) if s.startswith("Project sources")]
        paths = re.split(r"\s*·\s*", footer.removeprefix("Project sources").strip())
        for path in paths:
            assert (diagrams.ROOT / path).is_file(), path
            if path.endswith(".json"):
                assert saved(path), path
        if filename.startswith(("05", "06")):
            assert {diagrams.ANT, diagrams.WAVE, diagrams.CASE, diagrams.R1, diagrams.TUG} <= set(paths)
        if filename.startswith("03"):
            assert diagrams.DS in paths
    finally:
        diagrams.plt.close(fig)


@pytest.mark.parametrize("draw", [diagrams.comparison, diagrams.verdict])
def test_plotted_rates_match_saved_power_boundaries(draw, data):
    cases = saved(diagrams.CASE)["cases"]
    cap = cases["S"]["thrust"]["value"] / (
        cases["C"]["captured_power"]["value"] * cases["S"]["active_sky_fraction"]
    )
    antenna = saved(diagrams.ANT)
    actuator = antenna["cases"]["single_pass_step_no_cascade"]
    interval = actuator["N_per_sunlight_W"]
    wave = saved(diagrams.WAVE)
    ideal, = [r for r in wave["relay"] if r["coupling"] == 1]
    reference = ideal["axial_force_magnitude_N"] / wave["relay_RF_W"] * wave["sun_to_incident_RF"]
    tug = saved(diagrams.TUG)
    target = tug["design_target"]
    costs = saved(diagrams.R1)["routes"]
    ring, = [r for r in tug["ring"] if math.isclose(
        (r["lift_J_per_kg"] + r["beam_J_per_kg"]) * target["q_kg_s"], target["combined_W"])]
    ring_rate = ring["escape_north_N_per_kg_s"] / (
        ring["beam_J_per_kg"] / costs["requested_optical_target_per_collected_W"]
        + ring["lift_J_per_kg"] / costs["optical_gateway_RF_at_column_per_collected_W"]
    )
    fig = draw(data)
    try:
        chart = fig.axes[1]
        assert chart.get_xscale() == "log"
        cap_line, = [line for line in chart.lines if line.get_label() == "Photon cap S"]
        actuator_bar, = [line for line in chart.lines if "(R3a)" in line.get_label()]
        assert list(cap_line.get_xdata()) == pytest.approx([cap, cap], abs=0)
        assert list(actuator_bar.get_xdata()) == pytest.approx(interval, abs=0)
        plotted = [bar.get_x() + bar.get_width() for bar in chart.patches]
        for expected in (cap, reference, ring_rate):
            assert any(math.isclose(v, expected) for v in plotted)
        text = "\n".join(labels(fig))
        assert "UNVERIFIED" in text
        assert "Chosen baseline" in text
        assert diagrams.num(interval[0]) + " – " + diagrams.num(interval[1]) in text
        if draw is diagrams.comparison:
            assert diagrams.num(actuator["eta_c_basal_bus"]) in text
            assert diagrams.unit(antenna["article"]["radius_Rsun"], "solar radii") in text
            for threshold in antenna["break_even_optical_to_basal"]:
                assert diagrams.pct(threshold, ".2f") in text
        else:
            assert len(chart.patches) == 3
            assert text.count("○   0 credited") == 3
            assert text.count("no sustained wind") == 2
            assert "Simulated wind" in text
            rows = diagrams.verdict_rows(data)
            assert len(rows) == 7
            assert [row.name for row in rows] == [
                "Photon cap S", "Alfvén driving, engineered actuator (R3a)",
                "Alfvén driving, ideal coupling (R2d)", "Orbiting tug ring",
                "Photospheric thermal lift", "Laser heating", "Radio heating (RF)",
            ]
            assert actuator_bar.get_ydata()[0] == 1
    finally:
        diagrams.plt.close(fig)


def test_flow_uses_live_firm_request(data):
    expected = saved(diagrams.DS)["antenna_article"]["consumer_port"]["firm_requested_W"]
    for value in (expected, 37):
        data.swarm["antenna_article"]["consumer_port"]["firm_requested_W"] = value
        fig = diagrams.flow(data)
        try:
            text = " ".join(labels(fig))
            assert "DS-10 firm propulsion power  " + diagrams.unit(value, "W") in text
            assert "research only — no propulsion credit" in text
            assert "Archived DS-10 relay" in text
        finally:
            diagrams.plt.close(fig)


def test_missing_evidence_has_no_zero_credit_markers(tmp_path):
    fig = diagrams.verdict(diagrams.Data(tmp_path))
    try:
        assert labels(fig).count("pending") == 7
        assert not any("○" in s for s in labels(fig))
        assert not fig.axes[1].patches
    finally:
        diagrams.plt.close(fig)
