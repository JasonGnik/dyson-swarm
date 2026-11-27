"""Rebuild the annual service ledger and finite-capacity stress cases."""
import hashlib
import json
import math
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

sys.dont_write_bytecode = True
BASE = Path(__file__).resolve().parents[1]
SWARM = BASE.parent
sys.path.insert(0, str(SWARM / "calcs"))
from swarm_common import C, Q_, load_params, save_json

PEERS = {
    "moon": "moon/out/moon.json", "shops": "moon/out/industrial.json",
    "mercury": "mercury/out/mercury.json", "package": "collector/out/assembly_details.json",
    "structure": "collector/out/verification.json", "flight": "collector/out/element.json",
    "industrial": "collector/out/industrial_generator.json", "local": "collector/out/industrial_localization.json",
    "routes": "logistics/out/logistics.json", "lanes": "architecture/out/traffic.json",
}


def close(a, b):
    if not math.isclose(a, b, rel_tol=1e-8, abs_tol=1e-7):
        raise ValueError(f"Balance or cross-interface mismatch: {a} vs {b}")


def warehouse(rate, capacity, duration):
    """One-hour steps. Hold overflow at source. Zero onward collections during outage."""
    stock = held = tender = 0.
    for _ in range(duration):
        take = min(rate, capacity - stock)
        stock += take
        held += rate - take
        tender += rate
        close(tender, stock + held)
    return {"starting_stock_kg": 0, "stock_kg": stock, "held_upstream_receivable_kg": held,
            "potential_receipts_kg": tender, "outage_productive_h": duration}


def moon_model(p, d, year):
    f = d["moon"]["mass_driver"]["mature_service_scenarios"]["phase_3"]
    site = d["moon"]["industrial_reference"]["phases"]["phase_3"]["reference_design"]
    hours = Q_(site["process_hours_per_campus_yr"], "h")
    mass = Q_(f["surface_tender_kg_yr"], "kg")
    yield_ = f["reference_received_kg_yr"] / mass.m_as("kg")
    unit_kinetic = Q_(p["departure_energy_scale_km_s"], "km/s")**2 / 2
    cargo_work = mass * unit_kinetic
    carrier_work = p["additional_moving_mass_fraction"] * cargo_work
    electricity = (cargo_work + carrier_work) / p["grid_to_moving_kinetic"]
    heat = electricity - cargo_work - carrier_work
    close(electricity.m_as("kWh"), f["departure_kWh_yr"])
    close(heat.m_as("kWh"), f["departure_conversion_loss_kWh_yr"])
    close(electricity.m_as("kWh"), site["campuses"] * d["shops"]["nominal_year_per_campus"]["energy_kWh"]["freight_service"])
    close((electricity - heat).m_as("kWh"), (cargo_work + carrier_work).m_as("kWh"))
    close(mass.m_as("kg"), f["reference_received_kg_yr"] + f["unreceived_or_rejected_kg_yr"])
    depot = d["shops"]["depot_parts_per_campus"]
    close(site["campuses"] * sum(r["mass_kg_per_campus"] for r in depot), f["post_rendezvous_depot_hardware_kg"])
    rate = f["reference_received_kg_yr"] / hours.m_as("h")
    held = warehouse(rate, f["post_rendezvous_buffer_kg"], p["warehouse_outage_productive_hours"])
    local = d["local"]["reference"]
    densities = {
        "flight_generator": d["flight"]["specific_power_W_kg"],
        "localized_generator": d["industrial"]["P_electric_W"] / local["mass_kg"],
        "localized_named_load": d["industrial"]["P_named_load_W"] / local["installed_with_host_grown_kg"],
    }
    scale = {}
    for case, density in densities.items():
        received = Q_(1, "PW") / Q_(density, "W/kg")
        scale[case] = {"W_per_kg": density, "received_kg_per_year": received.m_as("kg"),
                       "multiples_of_phase3": received.m_as("kg") / f["reference_received_kg_yr"],
                       "mean_departure_GW": ((received / yield_) * electricity / mass / year).m_as("GW")}
    close(scale["localized_generator"]["mean_departure_GW"], f["PW_by_collector_boundary"]["Industrial Si localized reference"]["average_departure_electric_GW_for_generator_increment"])
    return {"site": d["moon"]["site"], "destination": f["destination"],
            "surface_tender_kg_yr": mass.m_as("kg"), "received_reference_kg_yr": f["reference_received_kg_yr"],
            "qualified_receipts_kg_yr": d["moon"]["mass_driver"]["qualified_delivered_kg_yr"],
            "departure_MJ_per_kg_tendered": (electricity/mass).m_as("MJ/kg"),
            "departure_bus_MWh_yr": electricity.m_as("MWh"), "cargo_kinetic_MWh_yr": cargo_work.m_as("MWh"),
            "ancillary_kinetic_MWh_yr": carrier_work.m_as("MWh"), "conversion_heat_MWh_yr": heat.m_as("MWh"),
            "fully_dissipative_ground_return_heat_MWh_yr": (heat + carrier_work).m_as("MWh"),
            "calendar_bus_kW": (electricity/year).m_as("kW"), "productive_bus_kW": (electricity/hours).m_as("kW"),
            "ground_heat_kW_productive_with_dissipative_return": ((heat+carrier_work)/hours).m_as("kW"),
            "depot_power_MWh_yr": f["post_rendezvous_energy_kWh_yr"]/1000,
            "warehouse_capacity_kg": f["post_rendezvous_buffer_kg"], "warehouse_mass_kg": f["post_rendezvous_depot_hardware_kg"],
            "inspection_utilization": f["reference_received_kg_yr"]/f["post_rendezvous_inspection_capacity_kg_yr"],
            "fill_time_active_h": f["post_rendezvous_buffer_kg"]/rate, "blocked_offtake_case": held,
            "stress_received_kg_yr": p["receipt_fraction_stress"] * mass.m_as("kg"),
            "PW_comparison": scale, "depot_bom_per_campus_existing": depot}


def mercury_model(p, d, year):
    r = d["mercury"]["reference"]
    t, contract = r["terminal"], r["reference_parameters"]
    plant = r["selected_districts"]["regional"]
    mass = Q_(t["annual_cargo_kg"], "kg")
    unit = Q_(t["terminal_price_MJ_kg"], "MJ/kg")
    heat_share = contract["terminal_to_heat_fraction"]
    hours = Q_(plant["productive_equivalent_h_yr"], "h")
    annual = mass * unit
    working = annual / hours
    close(annual.m_as("MWh"), t["annual_bus_MWh"])
    close((annual/year).m_as("MW"), t["mean_bus_MW"])
    close(working.m_as("MW"), t["operating_bus_MW"])
    close((working * heat_share).m_as("MW"), t["operating_heat_MW"])
    groups = plant["additional_support_groups"]
    group_area = Q_(t["dedicated_installed_one_sided_m2"] / groups, "m^2")
    face = Q_(p["panel_face_K"], "K")
    def flux(sink):
        return p["emissivity"] * C.sigma_SB * (face**4 - Q_(sink, "K")**4)
    nominal_flux = flux(t["thermal_sink_assumed_K"])
    close((working * heat_share / nominal_flux).m_as("m^2"), t["required_one_sided_port_m2"])
    reduced_hours = hours * (1 - p["productive_hours_lost_fraction"])
    def capacity(n, sink, outage):
        offline = math.ceil(n * outage)
        return (n - offline) * group_area * flux(sink)
    def required_groups(sink, work_hours, outage):
        demand = annual * heat_share / work_hours
        return next((n for n in range(1, groups+1) if capacity(n, sink, outage) >= demand), None)
    nominal_count = required_groups(t["thermal_sink_assumed_K"], hours, 0)
    down = p["cooling_groups_unavailable_fraction"]
    chosen = required_groups(p["stress_sink_K"], reduced_hours, down)
    if chosen is None:
        raise ValueError("Contract fails warm-sink case even with all support groups")
    cases = {}
    for name, n, sink, work_h, offline in [
        ("peer_nominal", nominal_count, t["thermal_sink_assumed_K"], hours, 0),
        ("nominal_groups_under_stress", nominal_count, p["stress_sink_K"], reduced_hours, down),
        ("selected_warm", chosen, p["stress_sink_K"], reduced_hours, down),
        ("selected_hotter", chosen, p["severe_sink_K"], reduced_hours, down),
        ("all_groups_hotter", groups, p["severe_sink_K"], reduced_hours, down),
        ("sink_above_face", groups, p["hot_sink_K"], reduced_hours, down),
    ]:
        power = capacity(n, sink, offline)
        possible = max(0., (power * work_h / (heat_share * unit)).m_as("kg"))
        fixed_bus = (working * work_h / unit).m_as("kg")
        cases[name] = {"effective_sink_K": sink, "productive_h": work_h.m_as("h"),
                       "dedicated_groups": n, "groups_offline": math.ceil(n * offline),
                       "signed_heat_rejection_MW": power.m_as("MW"), "required_heat_MW": (annual * heat_share/work_h).m_as("MW"),
                       "thermal_only_tonnes_yr": possible/1000, "thermal_contract_fraction": min(1., possible/mass.m_as("kg")),
                       "served_tonnes_with_original_bus_yr": min(fixed_bus, possible, mass.m_as("kg"))/1000}
    if chosen > 1 and capacity(chosen - 1, p["stress_sink_K"], down) >= annual * heat_share/reduced_hours:
        raise ValueError("Redundant allocation in stress solution")
    article = r["article"]
    cargo = article["package_source"]
    close(cargo["gross_cargo_mass_kg"], article["industrial_generator_wet_kg"] + article["host_kg"] + cargo["packaging_kg"])
    close(article["industrial_generator_wet_kg"], d["local"]["reference"]["mass_kg"])
    if cargo["external_envelope_each_m"] != d["package"]["external_envelope_each_m"]:
        raise ValueError("Collector rack exchange geometry mismatch")
    initial = r["customer_energy"]["regional"]["manifest_by_service_age"][0]
    close(initial["surface_departure_cargo_kg"], cargo["gross_cargo_mass_kg"] + initial["cruise_propellant_kg"] + initial["stage_dry_kg"])
    kinetic = Q_(p["escape_scale_km_s"], "km/s")**2/2
    balance = unit*(1-heat_share)-kinetic
    close((unit*heat_share + kinetic + balance).m_as("MJ/kg"), unit.m_as("MJ/kg"))
    # Ideal Sun-only orbital energy comparison, without a surface flight phase.
    inner = p["circular_orbit_comparator_AU"] * C.AU
    outer = p["lane_center_AU"] * C.AU
    semimajor = (inner + outer)/2
    inner_increment = (C.GM_sun * (2/inner - 1/semimajor))**0.5 - (C.GM_sun/inner)**0.5
    outer_increment = (C.GM_sun/outer)**0.5 - (C.GM_sun * (2/outer - 1/semimajor))**0.5
    if not any(lane["band_AU"][0] < p["lane_center_AU"] < lane["band_AU"][1] for lane in d["lanes"]["lanes"]):
        raise ValueError("Comparator destination no longer inside an architecture lane")
    return {"annual_gross_kg": mass.m_as("kg"), "bus_GWh_yr": annual.m_as("GWh"), "mean_MW": (annual/year).m_as("MW"),
            "productive_h_yr": hours.m_as("h"), "productive_bus_MW": working.m_as("MW"),
            "productive_bus_MW_after_time_loss": (annual/reduced_hours).m_as("MW"),
            "max_kg_at_original_bus_and_short_hours": (working*reduced_hours/unit).m_as("kg"),
            "sun_only_circular_coplanar_comparison_km_s": {"inner_velocity_difference": inner_increment.m_as("km/s"),
                "outer_velocity_difference": outer_increment.m_as("km/s"), "sum": (inner_increment+outer_increment).m_as("km/s")},
            "ground_heat_GWh_yr": (annual*heat_share).m_as("GWh"),
            "surface_budget_MJ_per_kg": unit.m_as("MJ/kg"), "escape_kinetic_comparator_MJ_per_kg": kinetic.m_as("MJ/kg"),
            "ground_heat_allocation_MJ_per_kg": (unit*heat_share).m_as("MJ/kg"),
            "unassigned_in_escape_comparison_MJ_per_kg": balance.m_as("MJ/kg"),
            "nominal_radiator_m2": (working * heat_share/nominal_flux).m_as("m^2"),
            "stress_allocation_m2": (chosen * group_area).m_as("m^2"), "thermal_cases": cases,
            "conditional_grant_of_groups": chosen, "registry_limit_groups": groups,
            "annual_thermal_shortfall_t_at_350K": max(0, mass.m_as("kg")/1000-cases["selected_hotter"]["thermal_only_tonnes_yr"]),
            "gross_racks": cargo, "certified_payload_g_limit": article["certified_acceleration_limit"],
            "collector_static_analysis_g": d["structure"]["packing"]["load_g"], "collector_static_analysis_racks": d["package"]["rack_count"],
            "initial_consignment_gross_kg": initial["surface_departure_cargo_kg"], "SEP_propellant_kg": initial["cruise_propellant_kg"],
            "stage_dry_kg": initial["stage_dry_kg"], "initial_SEP_GWh": Q_(initial["SEP_MJ"], "MJ").m_as("GWh"),
            "service_capital_allowance_kg": contract["transport_capital_kg_per_district"],
            "qualified_surface_to_lane_t": d["routes"]["qualified_mercury_surface_to_ring_t"],
            "support_bom_per_group_existing": [row for row in plant["support_parts"] if row["function"] == "Electrical and heat services"],
            "architecture_lane_bands_AU": [lane["band_AU"] for lane in d["lanes"]["lanes"]]}


def main():
    files = {k: SWARM/v for k,v in PEERS.items()}
    data, digests = {}, {}
    for key, path in files.items():
        raw = path.read_bytes()
        digests[PEERS[key]] = hashlib.sha256(raw).hexdigest()
        data[key] = json.loads(raw)
    p = load_params(BASE/"params.yaml")
    year = Q_(p["calendar_days"], "day")
    result = {"revision": p["revision"], "scope": p["scope"], "peer_sha256": digests,
              "moon": moon_model(p["moon"], data, year), "mercury": mercury_model(p["mercury"], data, year),
              "launcher_installed_mass_kg": None, "launcher_peak_electrical_MW": None,
              "launcher_local_mass_fraction": None, "orbital_capture_hardware_kg": None,
              "unresolved": ["surface accelerator hardware and site", "dynamic pack rating", "flight transfer and receipt",
                             "instantaneous power, storage and recovery", "qualified source fractions and life"]}
    if any(hashlib.sha256((SWARM/path).read_bytes()).hexdigest() != digest for path,digest in digests.items()):
        raise RuntimeError("Peer changed during calculation; rerun with new release")
    target = BASE/"out/massdriver.json"
    with NamedTemporaryFile(dir=target.parent, suffix=".partial", delete=False) as handle:
        temp = Path(handle.name)
    try:
        save_json(temp, result)
        temp.chmod(0o644)
        temp.replace(target)
    finally:
        temp.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
