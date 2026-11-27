"""Mercury production bounds measured from commissioning of the landed seed."""

import math
import os
from pathlib import Path
from tempfile import TemporaryDirectory

plot_config = TemporaryDirectory(dir=Path(__file__).resolve().parent)
os.environ["MPLCONFIGDIR"] = plot_config.name

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
import numpy as np
from scipy.optimize import brentq

from common import Q_, P, read_output, save


def switched(target, seed, factory_rate, collector_rate, closure, import_budget=None):
    """Grow at maximum rate, use spare capacity, then stop replication."""
    equivalent = target / collector_rate
    switch_mass = max(seed, factory_rate * equivalent).to("kg")
    factory_cap = None
    early_collectors = 0 * target
    if import_budget is not None and closure < 1:
        factory_cap = import_budget / (1 - closure)
        cap_mass = factory_cap / factory_rate
        linear_start = max(seed, cap_mass)
        if switch_mass > linear_start:
            # During capped growth dC/dF = collector_rate * (F - cap_mass) / factory_cap.
            # Switching is optimal when the remaining target equals collector_rate * F / factory_rate.
            switch_mass = (
                linear_start**2 - 2 * cap_mass * linear_start + 2 * factory_cap * equivalent
            ) ** 0.5
            added_mass = switch_mass - linear_start
            early_collectors = (
                collector_rate / factory_cap * added_mass
                * ((switch_mass + linear_start) / 2 - cap_mass)
            )

    exponential_end = switch_mass
    if factory_cap is not None:
        exponential_end = max(seed, min(switch_mass, factory_cap / factory_rate))
    growth_time = math.log((exponential_end / seed).to("").magnitude) / factory_rate
    if factory_cap is not None:
        growth_time += (switch_mass - exponential_end) / factory_cap
    production_time = (target - early_collectors) / (collector_rate * switch_mass)
    peak_replication = factory_rate * switch_mass if switch_mass > seed else 0 * factory_rate * seed
    if factory_cap is not None:
        peak_replication = min(peak_replication, factory_cap)
    return {
        "switch_factory_mass": switch_mass,
        "switch_time": growth_time.to("year"),
        "collector_mass_made_before_switch": early_collectors.to("kg"),
        "post_switch_production_time": production_time.to("year"),
        "total_time": (growth_time + production_time).to("year"),
        "landed_vitamins_after_seed": ((1 - closure) * (switch_mass - seed)).to("kg"),
        "peak_landed_vitamins_before_switch": ((1 - closure) * peak_replication).to("tonne/year"),
        "collector_output_at_switch": (collector_rate * switch_mass).to("kg/second"),
        "new_factory_plus_collector_mass": (switch_mass - seed + target).to("kg"),
    }


def plot_growth(targets, seed, baseline_doubling):
    seed_values = Q_(np.geomspace(1e4, 1e7, 140), "kg")
    doubling = Q_(np.geomspace(0.25, 20, 140), "year")
    panels = []
    for target in targets:
        ratio = (target / seed_values).to("").magnitude
        # Equal factory and collector rates, unlimited landed vitamins.
        factor = np.where(ratio > 1, 1 + np.log(ratio), ratio)
        panels.append(doubling.magnitude[:, None] * factor[None, :] / math.log(2))

    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), layout="constrained", sharey=True)
    norm = LogNorm(min(panel.min() for panel in panels), max(panel.max() for panel in panels))
    for index, (ax, panel) in enumerate(zip(axes, panels), start=1):
        mesh = ax.pcolormesh(seed_values.magnitude, doubling.magnitude, panel,
                             shading="auto", cmap="viridis", norm=norm)
        ax.scatter(seed.to("kg").magnitude, baseline_doubling.to("year").magnitude,
                   color="white", edgecolor="black", marker="o", label="Seed design point")
        ax.set(xscale="log", yscale="log", xlabel="Commissioned factory seed (kg)",
               title=f"Phase {index + 1}")
    axes[0].set_ylabel("All-factory doubling time (years)")
    axes[0].legend(loc="upper right", fontsize="small")
    fig.colorbar(mesh, ax=axes, label="Years to cumulative collector mass")
    fig.suptitle("Optimal switch with equal production rates and unconstrained imports")
    fig.savefig(Path(__file__).resolve().parent / "out" / "06_growth.png", dpi=170)
    plt.close(fig)


def main():
    baseline = P["baseline"]
    settings = P["manufacturing"]
    seed = Q_(baseline["seed_mass_kg"], "kg")
    baseline_doubling = Q_(baseline["doubling_time_yr"], "year")
    materials = read_output("05_mercury_materials")

    closure = settings["factory_mass_closure"]
    process_power = Q_(settings["process_power_W_kg_factory"], "W/kg")
    factory_energy = Q_(settings["factory_specific_energy_MJ_kg"], "MJ/kg")
    factory_throughput = Q_(settings["factory_throughput_per_yr"], "1/year")
    collector_throughput = Q_(settings["collector_throughput_per_yr"], "1/year")
    import_budget = Q_(settings["landed_factory_import_t_yr"], "tonne/year")
    factory_rate = min((process_power / factory_energy).to("1/yr"),
                       factory_throughput, math.log(2) / baseline_doubling)
    share = settings["replication_capacity_share"]
    if not 0 < share < 1 or not 0 <= closure <= 1 or import_budget.magnitude <= 0:
        raise ValueError("Require positive import capacity, closure in [0, 1] and replication share in (0, 1)")
    life = Q_(P["collector"]["life_scenario_yr"], "yr")
    pilot = materials["reference_pilot"]
    pilot_rate = min((process_power / pilot["plant_specific_energy"]).to("1/yr"),
                     collector_throughput)
    pilot_duration = (pilot["collector_mass"] / (pilot_rate * seed)).to("yr")

    # One production path for both milestones. Continue allocating a fixed
    # collector share after imports bind. With that cap, factory mass is linear.
    growth = (share * factory_rate).m_as("1/yr")
    seed_kg = seed.m_as("kg")
    lifetime = life.m_as("yr")

    def milestone(target, collector_rate, capped):
        rate = ((1 - share) * collector_rate).m_as("1/yr")
        cap = (import_budget / (1 - closure)).m_as("kg/yr") if capped and closure < 1 else math.inf
        cap_mass = max(seed_kg, cap / growth)
        cap_time = math.log(cap_mass / seed_kg) / growth

        def factory(t):
            return (seed_kg * math.exp(growth * t) if t <= cap_time
                    else cap_mass + cap * (t - cap_time))

        def production(t):
            exponential_end = min(t, cap_time)
            integral = seed_kg * math.expm1(growth * exponential_end) / growth
            if t > cap_time:
                elapsed = t - cap_time
                integral += elapsed * (cap_mass + cap * elapsed / 2)
            return integral * rate

        def installed(t):
            start = max(0, t - lifetime)
            if start >= cap_time:
                duration = min(t, lifetime)
                return duration * rate * (cap_mass + cap * (t - cap_time - duration / 2))
            return production(t) - production(start)

        target_kg = target.m_as("kg")
        upper = 1.0
        while installed(upper) < target_kg:
            upper *= 2
        time = brentq(lambda t: installed(t) / target_kg - 1, 0, upper)
        factory_mass = Q_(factory(time), "kg")
        return {
            "time_after_pilot_at_factory_gate": Q_(time, "yr"),
            "active_collector_mass": target,
            "cumulative_collector_mass": Q_(production(time), "kg"),
            "factory_mass_including_seed": factory_mass,
            "factory_imports_after_seed": (1 - closure) * (factory_mass - seed),
            "collector_output_rate": Q_(rate * factory_mass.m_as("kg"), "kg/yr"),
        }

    results = {}
    for phase, budget in materials["phases"].items():
        target = budget["collector_mass"]
        design_energy = budget["plant_specific_energy"]
        collector_rate = min((process_power / design_energy).to("1/yr"),
                             collector_throughput)
        lower_bound = switched(target, seed, factory_rate, collector_rate, closure)
        results[phase] = {
            "cumulative_collector_mass_floor": target,
            "collector_specific_energy": budget["plant_specific_energy"],
            "collector_rate_design_specific_energy": design_energy,
            "collector_all_capacity_rate": collector_rate,
            "no_retirement_optimal_switch_lower_bound": lower_bound,
            "conditional_unlimited_factory_imports": milestone(target, collector_rate, False),
            "landed_factory_import_cap_case": milestone(target, collector_rate, True),
        }

    save("06_manufacturing", {
        "sources_reported_concept_inputs": {
            "metzger_bootstrap_horizon": Q_(settings["metzger_bootstrap_horizon_yr"], "yr"),
        },
        "seed": seed, "factory_mass_closure_assumed": closure,
        "landed_factory_import_rate_cap_assumed": import_budget,
        "net_electrical_power_per_factory_mass": process_power,
        "seed_net_electrical_process_power": (seed * process_power).to("MW"),
        "factory_specific_electrical_energy": factory_energy,
        "engineering_doubling": (math.log(2) / factory_rate).to("yr"),
        "doubling_at_fixed_replication_share": (math.log(2) / (share * factory_rate)).to("yr"),
        "replication_capacity_share": share,
        "reference_pilot_production": pilot_duration,
        "collector_service_window": life,
        "phases": results,
    })
    plot_growth([item["collector_mass"] for item in materials["phases"].values()],
                seed, baseline_doubling)


if __name__ == "__main__":
    main()
