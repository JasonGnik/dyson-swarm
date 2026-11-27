"""Combine the subsystem budgets and distinguish milestones from scaling bounds."""

from importlib import import_module
from math import ceil, expm1, log

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from common import P, Q_, ROOT, read_output, save
from mercury_bootstrap import feedback, reflector_trade, surface_link

SUBSYSTEMS = (
    "01_mission", "02_collector", "03_thermal", "04_power_beaming",
    "05_mercury_materials", "06_manufacturing", "07_logistics", "08_swarm_ops",
)
EARTH = P["phase1"]
LAUNCHER = P["launcher"]
LIFE = Q_(P["collector"]["life_scenario_yr"], "yr")


def energy_budget(inputs, electric_power):
    total = sum(inputs.values()).to("J")
    return {
        "energy_inputs": {name: energy.to("J") for name, energy in inputs.items()},
        "energy_input_total": total,
        "credited_power": electric_power.to("W"),
        "first_full_year_electric_energy_at_rated_load": (electric_power * Q_(1, "yr")).to("J"),
        "energy_payback_after_full_output": (total / electric_power).to("day"),
    }


def earth_campaign(mission, collector, thermal, link):
    power = mission["delivered_power"]
    collectors = mission["installed_collector_mass"]
    compute = power * Q_(EARTH["compute_kg_per_kW"], "kg/kW")
    radiator = thermal["installed_compute_radiator"]["mass"]
    transport = thermal["heat_transport"]["hardware_mass"]
    data_mass = link["data_terminal_flight_mass"]
    payload = (collectors + compute + radiator + transport + data_mass).to("kg")
    unit_payload = Q_(EARTH["net_payload_per_launch_kg"], "kg")
    launches = ceil((payload / unit_payload).m_as(""))
    commissioning = Q_(EARTH["commissioning_years"], "yr")
    available = LIFE - commissioning
    build = Q_(EARTH["production_years"], "yr")
    if available.magnitude <= 0:
        raise ValueError("Collector service window must exceed Phase 1 commissioning time")

    def deployment(cadence):
        duration = Q_(launches / cadence, "yr")
        return {
            "launch_cadence": Q_(cadence, "1/yr"),
            "deployment_only": duration,
            "first_TW_elapsed": build + duration + commissioning if duration <= available else None,
        }

    mass = {"collectors": collectors, "compute": compute.to("kg"), "cluster_radiators": radiator, "heat_transport": transport,
            "data_terminals": data_mass, "total_modeled_payload": payload}
    prices = P["cost"]
    starship = prices["starship_flight_USD"]
    falcon_leo = prices["falcon9_flight_USD"] / prices["falcon9_leo_kg"]
    insertion_fraction = unit_payload.m_as("kg") / (1000 * LAUNCHER["earth_payload_to_LEO_t"])
    launch_low = launches * starship[0]
    launch_high = payload.m_as("kg") * falcon_leo / insertion_fraction
    rated_collector_power = (mission["collector_count"] * collector["hybrid_eol_scenario"]["bus_dc"]).m_as("W")
    hardware = [
        rated_collector_power * pv + (payload - collectors).m_as("kg") * other
        for pv, other in zip(prices["hardware_USD_per_aged_W"], prices["hardware_USD_per_kg"])
    ]
    cost = {
        "starship_USD_per_LEO_kg": [price / (1000 * LAUNCHER["earth_payload_to_LEO_t"]) for price in starship],
        "starship_USD_per_net_kg": [price / unit_payload.m_as("kg") for price in starship],
        "falcon9_USD_per_LEO_kg": falcon_leo,
        "falcon9_scaled_USD_per_net_kg": falcon_leo / insertion_fraction,
        "rated_aged_collector_bus_W": rated_collector_power,
        "annual_collector_only_replacement_USD_low_high": [
            (rated_collector_power * pv + collectors.m_as("kg") * transport_rate) / LIFE.m_as("yr")
            for pv, transport_rate in zip(prices["hardware_USD_per_aged_W"],
                (starship[0] / unit_payload.m_as("kg"), falcon_leo / insertion_fraction))
        ],
        "launch_USD_low_high": [launch_low, launch_high],
        "hardware_USD_low_high": hardware,
        "total_USD_low_high": [launch_low + hardware[0], launch_high + hardware[1]],
    }
    return {
        "cost": cost, "architecture": mission["architecture"], "delivery_path": mission["delivery_path"],
        "mass": mass, "launches": launches, "terrestrial_production": build,
        "commissioning": commissioning,
        "minimum_launch_cadence_to_build_inside_service_window": (launches / available).to("1/yr"),
        "steady_payload_replacement_cadence_if_all_payload_retires_with_collectors": (launches / LIFE).to("1/yr"),
        "reference_cadence": deployment(EARTH["launches_per_year"]),
        "surge_case": deployment(EARTH["surge_launches_per_year"]),
        "collector_dc": link["collector_dc_with_example_data"],
        "energy": energy_budget({
            "terrestrial_production_embodied_energy_allowance": (
                payload * Q_(EARTH["terrestrial_production_MJ_kg"], "MJ/kg")),
            "earth_launch_and_insertion_allowance": (
                launches * unit_payload * Q_(EARTH["earth_launch_MJ_per_kg_delivered"], "MJ/kg")),
        }, power),
    }


def seed_delivery(logistics, factory):
    stacks = logistics["independent_stacks"]
    sep_energy = stacks * logistics["power_electric_per_tug"] * logistics["continuous_thrust_time"]
    chemical = stacks * (logistics["landing_propellant_per_lander"] +
                         logistics["injection_propellant_per_ship"])
    energy = {
        "earth_ascent": logistics["total_earth_launches"] * Q_(LAUNCHER["seed_earth_input_GJ_per_launch"], "GJ"),
        "injection_and_landing_chemical": chemical * Q_(LAUNCHER["seed_chemical_input_MJ_kg_propellant"], "MJ/kg"),
        "solar_electric_cruise": sep_energy,
        "seed_production": factory["seed"] * factory["factory_specific_electrical_energy"],
    }
    campaign = Q_(LAUNCHER["earth_seed_campaign_years"], "yr")
    landed = campaign + logistics["continuous_thrust_years"]
    commissioned = landed + Q_(P["manufacturing"]["commissioning_years"], "yr")
    return {
        "seed_mass": factory["seed"], "earth_launches": logistics["total_earth_launches"],
        "injection_campaign": campaign, "arrives_at_year": landed, "commissioned_at_year": commissioned,
        "spacecraft_injected_mass": (stacks * logistics["heliocentric_start_mass_per_stack"]).to("kg"),
        "energy_by_leg": {name: item.to("J") for name, item in energy.items()},
    }


def mercury_budget(phase, mission, materials, factory, logistics, ops, seed, start):
    resource_model = import_module("05_mercury_materials")
    build = factory["phases"][phase]
    growth = build["conditional_unlimited_factory_imports"]
    capped = build["landed_factory_import_cap_case"]
    active = growth["active_collector_mass"]
    campaign = growth["cumulative_collector_mass"] + materials["reference_pilot"]["collector_mass"]
    area = mission["installed_projected_area"] * campaign / active
    resource = resource_model.operations(resource_model.resource_budget(
        area, materials["surface"]["crust_inventory"] * P["mercury"]["accessible_crust_fraction"]
    ))
    transfer = logistics["eccentric_mercury_coplanar_apsidal_examples"][phase]["aphelion"]
    gross = campaign / LAUNCHER["net_payload_fraction"]
    peak_flow = growth["collector_output_rate"] / LAUNCHER["net_payload_fraction"]
    deployment = Q_(LAUNCHER["capture_and_deployment_years"], "yr")
    exhaust_speed = Q_(LAUNCHER["sep_isp_s"], "s") * Q_(1, "standard_gravity")
    payload_only_propellant_ratio = expm1((transfer["collector_circularization_dv"] / exhaust_speed).m_as(""))
    replacement_flow = active / (LIFE * LAUNCHER["net_payload_fraction"])
    electrical = mission["electrical_at_target"]
    surface_ceiling = materials["surface"]["surface_solar_electric_ceiling_at_aphelion"]
    launch_draw = peak_flow * transfer["electrical_energy_per_kg"]
    replication_rate = (growth["factory_mass_including_seed"]
                        * factory["replication_capacity_share"] * log(2) / factory["engineering_doubling"])
    process_draw = (replication_rate * factory["factory_specific_electrical_energy"]
                    + growth["collector_output_rate"] * resource["plant_specific_energy"])
    # Favorable bound: allocate the entire disk-equivalent solar supply to
    # crust-grade collector production and launch at steady state.
    sustaining_energy = (materials["reference_pilot"]["plant_specific_energy"]
                         + transfer["electrical_energy_per_kg"] / LAUNCHER["net_payload_fraction"])
    sustained_collectors = (surface_ceiling / sustaining_energy * LIFE).to("kg")
    energy = energy_budget({
        **resource["energy_by_process"],
        "factory_replication": ((growth["factory_mass_including_seed"] - factory["seed"])
                                * factory["factory_specific_electrical_energy"]),
        "mercury_mass_driver": gross * transfer["electrical_energy_per_kg"],
        "endpoint_capture_and_deployment": (
            campaign * Q_(LAUNCHER["capture_specific_energy_MJ_kg"], "MJ/kg")),
        **seed["energy_by_leg"],
    }, electrical)
    return {
        "coverage_target": mission["fraction_of_solar_luminosity"],
        "incident_solar_power": mission["incident_target"],
        "mass": {
            "active_collectors": active, "manufactured_including_retirements_and_pilot": campaign,
            "gross_mass_driver_payload": gross, "installed_factory": growth["factory_mass_including_seed"],
            "factory_imports_at_assumed_closure": growth["factory_imports_after_seed"],
            "crust_feed": resource["crust_first_feed"], "mantle_feed": resource["supplemental_mantle_feed"],
            "specialty_requiring_local_equivalents": resource["specialty_material_requiring_local_equivalent"],
        },
        "modeled_mantle_fraction_consumed": resource["mantle_fraction_of_upper_inventory"],
        "energy": energy,
        "operations": {
            "peak_mass_driver_throughput": peak_flow.to("kg/s"),
            "steady_replacement_gross_flow": replacement_flow.to("kg/s"),
            "steady_replacement_shots_per_second": (replacement_flow / logistics["shot_mass_gross"]).to("1/s"),
            "one_way_endpoint_propellant_lower_bound": (active * payload_only_propellant_ratio).to("kg"),
            "peak_mass_driver_draw": launch_draw.to("W"),
            "peak_surface_process_and_launcher_draw": (process_draw + launch_draw).to("W"),
            "disk_equivalent_surface_solar_electric_ceiling_at_aphelion": surface_ceiling,
            "peak_surface_power_multiple_of_ceiling": ((process_draw + launch_draw) / surface_ceiling).to(""),
            "optimistic_sustainable_collector_mass_on_surface_solar_only": sustained_collectors,
            "parallel_tracks_for_peak_at_assumed_cadence": ceil(
                ((peak_flow / logistics["shot_mass_gross"]) /
                 Q_(LAUNCHER["illustrative_shots_per_track_per_min"], "1/min")).m_as("")),
            "peak_shots_per_second": (peak_flow / logistics["shot_mass_gross"]).to("1/s"),
            "endpoint_circularization_dv": transfer["collector_circularization_dv"],
            "unique_lane_capacity_fraction": ops["max_nominal_aperture_fraction_using_unique_lanes"],
            "required_aperture_fraction": ops["nominal_aperture_fraction"],
            "ray_sample_capture": ops["shading"]["sampled_captured_fraction"],
        },
        "conditional_elapsed_factory_gate": start + growth["time_after_pilot_at_factory_gate"],
        "conditional_elapsed_after_deployment": start + growth["time_after_pilot_at_factory_gate"] + deployment,
        "import_capped_elapsed_after_deployment_mathematical_only": (
            start + capped["time_after_pilot_at_factory_gate"] + deployment),
        "operational_milestone_elapsed": None,
    }


def plot_timeline(timeline):
    fig, ax = plt.subplots(figsize=(10.8, 4.9), layout="constrained")
    for row, (label, time, status) in enumerate(timeline):
        ax.hlines(row, 0, time.m_as("yr") if time is not None else 0, color="#b9c8cb")
        if time is not None:
            t = time.m_as("yr")
            ax.scatter(t, row, color="#16676b" if status == "transport" else "#a45a2c", zorder=3)
            ax.annotate(f"{t:.1f} yr", (t, row), xytext=(8, 0), textcoords="offset points", va="center")
        else:
            ax.text(2, row, status, va="center", color="#733b36")
    ax.set(yticks=range(len(timeline)), yticklabels=[row[0] for row in timeline],
           xlabel="Years from parallel Earth and Mercury program start",
           title="Dyson swarm milestones and conditional production bounds")
    ax.set_xlim(0, max(time.m_as("yr") for _, time, _ in timeline if time is not None) * 1.18)
    ax.invert_yaxis()
    ax.grid(axis="x", alpha=0.2)
    fig.savefig(ROOT / "calcs" / "out" / "09_timeline.png", dpi=170)
    plt.close(fig)


def main():
    mission, collector, thermal, beaming, materials, factory, transport, fleet = map(read_output, SUBSYSTEMS)
    phases = mission["phases"]
    for case in collector["phases"].values():
        if case["areal_density"] > case["baseline_areal_density"]:
            raise ValueError("Modeled hardware exceeds the installed collector mass allowance")
    phase1 = earth_campaign(phases["phase1"], collector["phases"]["phase1"], thermal["phase1"],
                            beaming["local_wired_compute"])
    seed = seed_delivery(transport["solar_electric"], factory)
    pilot = (seed["commissioned_at_year"] + factory["reference_pilot_production"]
             + Q_(LAUNCHER["capture_and_deployment_years"], "yr"))
    later = {
        phase: mercury_budget(phase, phases[phase], materials, factory, transport["launcher_and_transfers"],
                              fleet["baseline_cases"][phase], seed, pilot)
        for phase in ("phase2", "phase3")
    }
    phase2_active = phases["phase2"]["installed_collector_mass"]
    process = materials["phases"]["phase2"]["plant_specific_energy"]
    launcher_energy = transport["launcher_and_transfers"]["eccentric_mercury_coplanar_apsidal_examples"]["phase2"]["aphelion"]["electrical_energy_per_kg"]
    outbound_energy = process + launcher_energy / LAUNCHER["net_payload_fraction"]
    power_link = surface_link()
    bootstrap_start = seed["commissioned_at_year"] + Q_(P["mercury_power"]["pilot_seed_launch_window_yr"]
                                 + P["mercury_power"]["rack_deployment_yr"], "yr")
    bootstrap = {
        mode: feedback(phase2_active.m_as("kg"), process.m_as("J/kg"), outbound_energy.m_as("J/kg"),
                       factory["seed"].m_as("kg"), bootstrap_start, mode, power_link)
        for mode in ("unlimited_imports", "landed_import_cap", "surface_heat_cap", "combined_limits")
    }
    phase1.update(scenario_id="earth_trailing_wired_compute", selected=True)
    for phase, budget in later.items():
        budget.update(scenario_id=f"legacy_surface_power_thick_{phase}", selected=False)
    reflector = reflector_trade(phases["phase3"], materials)
    pilot_mass = materials["reference_pilot"]["collector_mass"]
    endpoint = transport["launcher_and_transfers"]["eccentric_mercury_coplanar_apsidal_examples"]["phase2"]["aphelion"]
    endpoint_exhaust = Q_(LAUNCHER["sep_isp_s"], "s") * Q_(1, "standard_gravity")
    pilot_propellant = pilot_mass * expm1((endpoint["collector_circularization_dv"] / endpoint_exhaust).m_as(""))
    timeline = [
        ("Seed launch campaign ends", seed["injection_campaign"], "transport"),
        ("Seed arrives on Mercury", seed["arrives_at_year"], "transport"),
        ("First Mercury orbital power", bootstrap_start, "conditional"),
        ("Pilot deployed, legacy surface-only proxy", pilot, "conditional"),
        ("First 1 TW at reference cadence", phase1["reference_cadence"]["first_TW_elapsed"],
         "Launch cadence below service-window requirement"),
        ("First 1 TW with launch surge", phase1["surge_case"]["first_TW_elapsed"],
         "Launch cadence below service-window requirement"),
        ("Phase 2 with unlimited imports", bootstrap["unlimited_imports"]["conditional_elapsed"], "No modeled milestone"),
        ("Selected Phase 2 with combined limits", bootstrap["combined_limits"]["conditional_elapsed"], "No modeled milestone"),
        ("Phase 2 with surface heat cap", bootstrap["surface_heat_cap"]["conditional_elapsed"], "No modeled milestone"),
        ("Phase 2 with capped imports", bootstrap["landed_import_cap"]["conditional_elapsed"], "No modeled milestone"),
        ("99% capture, thick collectors", None, "Mercury mantle budget exceeded"),
        ("100% capture", None, "No finite solution under random overlap"),
    ]
    save("09_integration", {
        "phase1": phase1, "mercury_seed": seed, "mercury_phases": later,
        "phase2_orbital_power_bootstrap": bootstrap,
        "mercury_orbit_to_surface_link": power_link,
        "pilot_outbound": {
            "one_way_payload_only_propellant": pilot_propellant,
            "average_launcher_draw_aphelion": endpoint["mean_electrical_power"],
            "energy_buffer_at_electrical_input_per_shot": endpoint["electrical_energy_per_shot"],
        },
        "phase3_reflector_trade": reflector,
        "full_capture": mission["phase3_full_capture"],
        "timeline": [{"milestone": label, "elapsed": time, "status": status}
                     for label, time, status in timeline],
        "critical_path": {
            "phase1": ["qualify orbit insertion and thermal lifetime", "Earth production",
                       "launch inside service window", "commission cluster buses and heat rejection"],
            "mercury": ["seed launch and SEP delivery", "commission refinery and launch pilot",
                        "qualify local replacements and replication", "grow factories and replenish collectors",
                        "qualify orbital capacity, insertion and disposal", "prove net capture"],
            "bounds": "Legacy factory-gate estimates assume unconstrained power, local precursor supply and zero factory retirement. The orbital-power cases model deployment delays, retirement and two independent constraints on scaling. No operational Mercury date is claimed.",
            "energy_boundary": "Comparative stock energy divided by rated output. Factory import delivery, operational stationkeeping, factory aging, radiator/relay/load mass for Mercury phases, and replacement after each milestone are outside the estimate.",
        },
    })
    plot_timeline(timeline)


if __name__ == "__main__":
    main()
