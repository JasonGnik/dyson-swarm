"""Catch the original ore-versus-manufactured-stock regression in the producer."""
from math import isclose
from model import inventory


def test_recovery_changes_ore_but_does_not_change_finished_turnover():
    rows = inventory(area=1000, mass=950)["rows"]
    for row in rows:
        if row["life_yr"] == 50:
            assert isclose(row["gross_replacement_kg_s"] * 31557600, 20)
            assert isclose(row["virgin_ore_kg_s"], 10 * row["virgin_finished_makeup_kg_s"])
