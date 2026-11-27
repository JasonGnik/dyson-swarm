"""Reconcile the v3 cap stock with factory throughput at two assumed retirement ages."""
import json
from swarm_common import C, Q_, ROOT, load_params, save_json


def quantity(row):
    return Q_(row["value"], row["unit"])


def calculate():
    params = load_params(ROOT.parent / "params.yaml")["industry"]
    build = json.loads((ROOT.parent / "calcs/out/07_build.json").read_text())
    inventory = build["replacement_inventory"]
    stock = quantity(inventory["stock"])
    horizon = quantity(inventory["horizon"])
    yield_fraction = params["mirror_recovery"]
    recovery = params["retired_panel_recycle_fraction"]
    generator = json.loads((ROOT / "collector/out/industrial_generator.json").read_text())
    peak = Q_(generator["P_wired_bus_W"], "W")
    installed = Q_(generator["mass_kg"], "kg")
    virgin_energy = Q_(101.29, "MJ/kg")  # inherited manufacturing scenario
    result = {
        "scope": "Case S v3 whole supported stock, including reserve. All processes are assumptions.",
        "stock_kg": stock.m_as("kg"),
        "initial_ore_kg": (stock / yield_fraction).m_as("kg"),
        "generator_peak_W": peak.m_as("W"),
        "commissioned_factory_power_W": 0,
        "power_boundary": "Peak-equivalent generator floors. Operating mass requires a measured time-average factory delivery per generator.",
        "initial_build_W_by_years": {years: (stock * virgin_energy / Q_(years, "yr")).m_as("W") for years in (100, 1000)},
        "scenarios": {},
    }
    for life in dict.fromkeys((params["mirror_life_yr"], 5)):
        rate = stock / Q_(life, "yr")
        makeup = rate * (1 - recovery)
        ore = (stock + makeup * horizon) / yield_fraction
        powers = {}
        for energy in (20, 101.29):
            power = rate * recovery * Q_(energy, "MJ/kg") + makeup * virgin_energy
            count = (power / peak).m_as("")
            powers[str(energy)] = dict(sustain_W=power.m_as("W"), peak_equivalent_generators=count,
                                       minimum_generator_mass_kg=(installed * count).m_as("kg"))
        result["scenarios"][str(life)] = dict(finished_turnover_kg_s=rate.m_as("kg/s"),
            virgin_finished_makeup_kg_s=makeup.m_as("kg/s"), ore_including_first_stock_Mercury=(ore / C.mercury_mass).m_as(""),
            no_recovery_ore_Mercury=((stock + rate * horizon) / yield_fraction / C.mercury_mass).m_as(""),
            power_by_assumed_reprocessing_MJ_per_kg=powers)
    return result


if __name__ == "__main__":
    save_json(ROOT / "out/cap_build.json", calculate())
