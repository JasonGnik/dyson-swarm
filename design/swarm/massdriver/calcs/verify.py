"""Independent checks on published service quantities. Run after model.py."""
import hashlib
import json
import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE.parent / "calcs"))
from swarm_common import C, Q_, load_params


def equal(actual, expected):
    if not math.isclose(actual, expected, abs_tol=1e-7, rel_tol=1e-8):
        raise ValueError(f"{actual:g} differs from {expected:g}")


def main():
    data = json.loads((BASE / "out/massdriver.json").read_text())
    for name, digest in data["peer_sha256"].items():
        if hashlib.sha256((BASE.parent/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Stale peer: {name}")
    p = load_params(BASE/"params.yaml")
    m, r = data["moon"], data["mercury"]
    year = Q_(p["calendar_days"], "days")
    equal(m["departure_bus_MWh_yr"], sum(m[k] for k in (
        "conversion_heat_MWh_yr", "cargo_kinetic_MWh_yr", "ancillary_kinetic_MWh_yr")))
    equal(m["fully_dissipative_ground_return_heat_MWh_yr"], m["departure_bus_MWh_yr"] - m["cargo_kinetic_MWh_yr"])
    equal((Q_(m["calendar_bus_kW"], "kW")*year).m_as("MWh"), m["departure_bus_MWh_yr"])
    store = m["blocked_offtake_case"]
    equal(store["stock_kg"], min(store["potential_receipts_kg"], m["warehouse_capacity_kg"]))
    equal(store["potential_receipts_kg"], store["stock_kg"] + store["held_upstream_receivable_kg"])
    for row in m["PW_comparison"].values():
        equal((Q_(row["received_kg_per_year"], "kg") * Q_(row["W_per_kg"], "W/kg")).m_as("PW"), 1)
    equal(r["ground_heat_GWh_yr"]*3600000, r["annual_gross_kg"]*r["ground_heat_allocation_MJ_per_kg"])
    equal((Q_(r["mean_MW"], "MW")*year).m_as("GWh"), r["bus_GWh_yr"])
    equal(r["initial_consignment_gross_kg"], r["gross_racks"]["gross_cargo_mass_kg"] + r["stage_dry_kg"] + r["SEP_propellant_kg"])
    support = r["support_bom_per_group_existing"]
    panel = next(part for part in support if part["part"] == "shielded cooling panel")
    width, length, _ = map(float, panel["dimensions"].split(" x "))
    area_group = Q_(width*length*panel["count_per_group"], "m^2")
    for case in r["thermal_cases"].values():
        active = case["dedicated_groups"] - case["groups_offline"]
        net = p["mercury"]["emissivity"] * C.sigma_SB * (
            Q_(p["mercury"]["panel_face_K"], "K")**4 - Q_(case["effective_sink_K"], "K")**4)
        equal((active*area_group*net).m_as("MW"), case["signed_heat_rejection_MW"])
        energy = Q_(max(0, case["signed_heat_rejection_MW"]), "MW") * Q_(case["productive_h"], "h")
        heat_bound = (energy/Q_(r["ground_heat_allocation_MJ_per_kg"], "MJ/kg")).m_as("metric_ton")
        electric_bound = Q_(r["productive_bus_MW"]*case["productive_h"], "MWh") / Q_(r["surface_budget_MJ_per_kg"], "MJ/kg")
        equal(case["thermal_only_tonnes_yr"], heat_bound)
        equal(case["served_tonnes_with_original_bus_yr"], min(heat_bound, electric_bound.m_as("metric_ton"), r["annual_gross_kg"]/1000))
    equal(r["thermal_cases"]["sink_above_face"]["thermal_only_tonnes_yr"], 0)
    print(f"Verified {len(data['peer_sha256'])} peer digests, Moon mass/energy/storage, PW normalization, Mercury consignment and all {len(r['thermal_cases'])} heat and power cases.")


if __name__ == "__main__":
    main()
