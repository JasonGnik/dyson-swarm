"""Paired-jet fault envelope. Run with .venv-dyson/bin/python sim/station_fault.py."""
from dataclasses import asdict, dataclass, replace
import argparse
import json
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

from simcommon import OUT, load_calc, load_params, save_json
from station_dynamics import C_M_S, DAY, kinetic_power, momentum_cap

AXIS = np.array([1., 0.])
LIMIT = 1e7
SURGE = 0.01
POINTING = 0.001
RECOVERY_S = 600.
# Bounds for energy-only comparison, UNVERIFIED technology assumptions.
SPECIFIC_ENERGY = {"SMES": 3e3, "flywheel": 1e5, "capacitor": 1e4}


@dataclass(frozen=True)
class Plant:
    thrust_N: float
    mass_kg: float
    ash_kg_s: float
    hydrogen_kg_s: float
    feed_kg_s: float
    shared_power_W: float
    dedicated_return_W: float  # zero selects shared primary/return bus
    radius_m: float
    solar_radius_m: float
    gm: float
    luminosity_W: float

    @property
    def weight(self):
        return self.mass_kg * self.gm / self.radius_m**2

    @property
    def return_power(self):
        return float(kinetic_power(self.thrust_N + self.weight, self.hydrogen_kg_s))

    def required_reserve(self, primary, returning, fraction):
        if self.dedicated_return_W:
            if primary > fraction * self.shared_power_W * (1 + 1e-12):
                return math.inf
            baseline = fraction * self.dedicated_return_W
        else:
            baseline = fraction * self.shared_power_W - primary
        return max(0., (returning - baseline) / self.return_power)


@dataclass(frozen=True)
class Architecture:
    n_modules: int = 10
    return_power_margin: float = 0.20
    trip_latency_s: float = 0.001
    sensor_latency_s: float = 0.10
    throttle_slew_per_s: float = 0.01  # of nominal aggregate return thrust
    common_loss: float = 0.10
    station_count: int = 1


def load_plants():
    engine, cases = load_calc("02_engine", version="v2"), load_calc("03_cases", version="v2")["cases"]
    constants = load_params(version="v2")["constants"]
    plants = {}
    for key, branch in (("R", "realistic"), ("R0", "fallback")):
        jet = engine[branch]
        plants[key] = Plant(
            cases[key]["thrust"], jet["station_mass"], jet["escaping_ash"],
            jet["hydrogen_return"], jet["gross_lift"], jet["fusion_directed_power"],
            jet["solar_return_power"], cases[key]["radius"], float(constants["R_sun_m"]),
            float(constants["GM_sun_m3_s2"]), float(constants["L_sun_W"]),
        )
    return plants


def radial_fall_time(radius, destination, gm):
    q = destination / radius
    return math.sqrt(radius**3 / (2 * gm)) * (
        math.acos(math.sqrt(q)) + math.sqrt(q * (1 - q))
    )


def gravity(plant, offset):
    position = np.asarray(offset) + plant.radius_m * AXIS
    return -plant.gm * position / np.linalg.norm(position, axis=-1, keepdims=True)**3


def propagate(plant, duration, primary, returning, initial=None, matched_ramp=False):
    """Apply a fixed force phase from hover with an exact inverse-square field."""
    if initial is None:
        initial = np.zeros(4)
    if duration == 0:
        return np.array([0.]), initial[None, :], False

    jet_acceleration = (returning - primary * AXIS) / plant.mass_kg

    def rhs(time, state):
        scale = time / duration if matched_ramp else 1.
        return np.r_[state[2:], scale * jet_acceleration + gravity(plant, state[:2])]

    def impact(_, state):
        return np.linalg.norm(state[:2] + plant.radius_m * AXIS) - plant.solar_radius_m

    impact.terminal = True
    impact.direction = -1
    result = solve_ivp(rhs, (0., duration), initial, events=impact,
                       rtol=2e-10, atol=1e-8, dense_output=True)
    if not result.success:
        raise RuntimeError(result.message)
    t = np.linspace(0., result.t[-1], 201)
    return t, result.sol(t).T, bool(len(result.t_events[0]))


def momentum_rates(primary, returning, gravity_force, deposition):
    """Station, Sun, and in-flight/escaping jet momentum rates in a closed ledger."""
    return np.array([
        returning - primary * AXIS + gravity_force,
        -gravity_force - deposition,
        primary * AXIS - returning + deposition,
    ])


def disk_miss(plant, offset, returning):
    position = offset + plant.radius_m * AXIS
    norm = np.linalg.norm(returning, axis=-1)
    # An unpowered beam has no ray. Returning is the outward recoil vector.
    safe_norm = np.where(norm > 0, norm, 1.)
    projection = np.sum(position * returning, axis=-1)
    cross = position[..., 0] * returning[..., 1] - position[..., 1] * returning[..., 0]
    return np.where(norm == 0, 0., np.where(projection > 0, abs(cross) / safe_norm, np.inf))


def capture(plant, initial, duration=RECOVERY_S):
    """Gravity-compensated quintic command from measured state to hover."""
    u = np.linspace(0., 1., 601)
    x, v = initial[:2], initial[2:]
    position = (1 - 10*u**3 + 15*u**4 - 6*u**5)[:, None] * x
    position += (u - 6*u**3 + 8*u**4 - 3*u**5)[:, None] * duration * v
    acceleration = (-60*u + 180*u**2 - 120*u**3)[:, None] * x / duration**2
    acceleration += (-36*u + 96*u**2 - 60*u**3)[:, None] * v / duration
    jerk = (-60 + 360*u - 360*u**2)[:, None] * x / duration**3
    jerk += (-36 + 192*u - 180*u**2)[:, None] * v / duration**2
    return u * duration, position, acceleration, jerk


def scenario(plant, arch, duration, primary_factor, return_factor, *,
             running_fraction=1., angle=0., skew=0.):
    primary = primary_factor * plant.thrust_N
    returning = return_factor * (plant.thrust_N + plant.weight) * np.array(
        [math.cos(angle), math.sin(angle)]
    )
    pre_primary = plant.thrust_N if skew >= 0 else 0.
    pre_return = (plant.thrust_N + plant.weight) * AXIS if skew < 0 else np.zeros(2)
    pre_t, pre_state, impact = propagate(plant, abs(skew), pre_primary, pre_return)
    t, state, coast_impact = propagate(
        plant, 0. if impact else duration, primary, returning, pre_state[-1]
    )
    impact = impact or coast_impact
    miss = max(float(np.max(disk_miss(plant, state[:, :2], returning))),
               float(np.max(disk_miss(plant, pre_state[:, :2], pre_return))))
    t = np.r_[pre_t, abs(skew) + t[1:]]
    state = np.vstack((pre_state, state[1:]))
    restart_ramp = 0.
    if not impact and primary_factor == return_factor == 0.:
        # Both banks scale together at restored feed. The precomputed pair
        # mismatch is just the gravity feedforward at the capture start.
        restart_ramp = 1. / arch.throttle_slew_per_s
        ramp_t, ramp_state, impact = propagate(
            plant, restart_ramp, plant.thrust_N,
            np.array([plant.thrust_N + plant.weight, 0.]), state[-1], matched_ramp=True
        )
        t = np.r_[t, t[-1] + ramp_t[1:]]
        state = np.vstack((state, ramp_state[1:]))
        miss = max(miss, float(np.max(abs(ramp_state[:, 1]))))
    offset = state[:, :2]
    peak = float(np.max(np.linalg.norm(offset, axis=1)))
    reserve, slew = math.inf, math.inf
    if not impact:
        recovery_primary = plant.thrust_N * running_fraction
        recovery_t, track, acceleration, jerk = capture(plant, state[-1])
        radial = track + plant.radius_m * AXIS
        # Bound track speed from the polynomial basis on [0,1].
        speed_bound = (1.875 * np.linalg.norm(state[-1, :2]) / RECOVERY_S
                       + np.linalg.norm(state[-1, 2:]))
        gravity_rate_bound = 2 * plant.gm * speed_bound / np.min(
            np.linalg.norm(radial, axis=1))**3
        force = recovery_primary * AXIS + plant.mass_kg * (acceleration - gravity(plant, track))
        force_peak = float(np.max(np.linalg.norm(force, axis=1)))
        primary_power = kinetic_power(recovery_primary, plant.ash_kg_s * running_fraction)
        return_power = kinetic_power(force_peak, plant.hydrogen_kg_s * running_fraction)
        reserve = plant.required_reserve(primary_power, return_power, running_fraction)
        # Online modules at nominal per-module rating plus the independent spare bank.
        reserve = max(reserve, return_power / plant.return_power - running_fraction)
        slew = (plant.mass_kg * (np.max(np.linalg.norm(jerk, axis=1)) + gravity_rate_bound)
                / (plant.thrust_N + plant.weight))
        peak = max(peak, float(np.max(np.linalg.norm(track, axis=1))))
        miss = max(miss, float(np.max(disk_miss(plant, track, force))))
    within = peak <= LIMIT and miss <= plant.solar_radius_m and not impact
    passed = within and reserve <= arch.return_power_margin and slew <= arch.throttle_slew_per_s
    record = {
        "passes": bool(passed), "impact": impact, "peak_displacement_m": peak,
        "max_ray_impact_parameter_m": miss if math.isfinite(miss) else None,
        "clearance_velocity_m_s": state[-1, 2:].tolist(),
        "minimum_return_power_margin": float(reserve) if math.isfinite(reserve) else None,
        "required_throttle_slew_per_s": float(slew) if math.isfinite(slew) else None,
        "fault_phase_s": float(t[-1] - restart_ramp),
        "restart_ramp_s": restart_ramp,
    }
    if not impact:
        t = np.r_[t, t[-1] + recovery_t[1:]]
        offset = np.vstack((offset, track[1:]))
    return record, t, offset


def fault_suite(plant, arch):
    fraction = min(1., math.ceil(arch.common_loss * arch.n_modules) / arch.n_modules)
    single = 1. / arch.n_modules
    # Primary surge is cut on detection in both cases. A dedicated return bus
    # cannot supply the extra primary power needed to sustain it in R0.
    runs = {
        "nominal": scenario(plant, arch, 0., 1., 1.),
        "single_return_trip": scenario(plant, arch, arch.trip_latency_s, 1., 1. - single,
                                       running_fraction=1. - single),
        "common_return_trip": scenario(plant, arch, arch.trip_latency_s, 1., 1. - fraction,
                                       running_fraction=1. - fraction),
        "primary_surge": scenario(plant, arch, arch.sensor_latency_s, 1. + SURGE, 1.),
        "pointing_bias": scenario(plant, arch, arch.sensor_latency_s, 1., 1., angle=POINTING),
        "all_return_trip_then_feed_off_1h": scenario(plant, arch, 3600., 0., 0., skew=arch.trip_latency_s),
    }
    for duration in (1, 60, 3600):
        runs[f"feed_off_{duration}s"] = scenario(plant, arch, duration, 0., 0.)
    if arch.n_modules > 2:
        double = 2. / arch.n_modules
        runs["two_return_trip"] = scenario(
            plant, arch, arch.trip_latency_s, 1., 1. - double, running_fraction=1. - double
        )
    runs["all_primary_trip_then_feed_off_1h"] = scenario(
        plant, arch, 3600., 0., 0., skew=-arch.trip_latency_s
    )
    return runs


def power_bridge(plant, duration):
    primary = float(kinetic_power(plant.thrust_N, plant.ash_kg_s))
    power = primary + plant.return_power
    energy = power * duration
    _, states, _ = propagate(
        plant, duration, plant.thrust_N, (plant.thrust_N + plant.weight) * AXIS
    )
    return {
        "duration_s": duration,
        "ideal_hover_if_supplied_m": float(np.max(np.linalg.norm(states[:, :2], axis=1))),
        "energy_J": energy,
        "discharge_power_W": power,
        "return_only_energy_J": plant.return_power * duration,
        "gross_feed_buffer_kg": plant.feed_kg_s * duration,
        "energy_storage_mass_kg": {tech: energy / density for tech, density in SPECIFIC_ENERGY.items()},
        "fits_dry_mass_even_without_feed": bool(energy / max(SPECIFIC_ENERGY.values()) <= plant.mass_kg),
    }


def alternatives(plant, arch):
    theta = math.radians(30.)  # Example cone; all architectures compared at the same radius.
    weight = plant.weight
    flux = plant.luminosity_W / (4 * math.pi * plant.radius_m**2)
    return {
        "statite_half_weight_perfect_reflector_area_m2": weight * C_M_S / (4 * flux),
        "statite_half_weight_over_primary_thrust": weight / (2 * plant.thrust_N),
        "cone_angle_deg": math.degrees(theta),
        "displaced_orbit_axial_support_N": weight * math.cos(theta),
        "displaced_orbit_period_s": 2 * math.pi * math.sqrt(plant.radius_m**3 / plant.gm),
        "gravity_tractor_mean_axial_pull_N": weight * math.cos(theta),
        "jet_mean_axial_push_N": plant.thrust_N * math.cos(theta),
        "ring_example_station_count": 4,
        "ring_fractional_loss_one_station": 0.25,
        "ring_one_station_axial_push_lost_N": plant.thrust_N * math.cos(theta) / 4,
        "ring_remaining_transverse_push_N": plant.thrust_N * math.sin(theta) / 4,
        "ring_installed_module_count_for_independent_qualification": 4 * arch.n_modules,
    }


def pass_boundary(check, upper):
    """Find the first passing-envelope boundary on a zero-to-upper bracket."""
    if not check(0.):
        return None
    if check(upper):
        return upper
    low = 0.
    for _ in range(34):
        mid = (low + upper) / 2
        if check(mid):
            low = mid
        else:
            upper = mid
    return low


def summarize(plant, arch, runs, bridge):
    required = [row["minimum_return_power_margin"] for row, _, _ in runs.values()]
    trip_limit = pass_boundary(
        lambda delay: all(scenario(plant, arch, 3600., 0., 0., skew=sign*delay)[0]["passes"]
                          for sign in (1, -1)), 10.
    )
    sensor_limit = pass_boundary(
        lambda delay: all(scenario(plant, arch, delay, primary, 1., angle=angle)[0]["passes"]
                          for primary, angle in ((1 + SURGE, 0.), (1., POINTING))), 1e5
    )
    # Radial coast alone first leaves the displacement box. Brake certification
    # additionally accounts for overshoot during the specified capture trajectory.
    coast_limit = radial_fall_time(plant.radius_m, plant.radius_m - LIMIT, plant.gm)
    restart_limit = pass_boundary(
        lambda duration: scenario(plant, arch, duration, 0., 0.)[0]["passes"], coast_limit
    )
    target_loss = 0.10  # Require 90% service after a single or specified common loss.
    minimum_n = next((n for n in range(2, 1001)
                      if max(1, math.ceil(arch.common_loss * n)) / n <= target_loss), None)
    surge_power = kinetic_power(plant.thrust_N * (1 + SURGE), plant.ash_kg_s)
    sustained = plant.required_reserve(
        surge_power, kinetic_power(plant.thrust_N * (1 + SURGE) + plant.weight,
                                   plant.hydrogen_kg_s), 1.
    )
    present_bus = plant.required_reserve(
        kinetic_power(plant.thrust_N, plant.ash_kg_s), plant.return_power, 1.
    )
    return {
        "inputs": asdict(plant),
        "faults": {name: item[0] for name, item in runs.items()},
        "all_screened_faults_pass_with_requested_reserve": all(row[0]["passes"] for row in runs.values()),
        "current_bus_nominal_margin_shortfall": present_bus if math.isfinite(present_bus) else None,
        "minimum_margin_for_screen_at_requested_timing": max(required) if None not in required else None,
        "minimum_n_for_90_percent_service": minimum_n,
        "maximum_trip_latency_full_asymmetry_then_hour_coast_s": trip_limit,
        "maximum_sensor_latency_surge_and_pointing_s": sensor_limit,
        "sustained_primary_surge_return_margin": sustained if math.isfinite(sustained) else None,
        "sustained_surge_extra_primary_power_W": float(
            surge_power - kinetic_power(plant.thrust_N, plant.ash_kg_s)
        ),
        "impact_s_both_off_analytic": radial_fall_time(plant.radius_m, plant.solar_radius_m, plant.gm),
        "coast_to_displacement_limit_s": coast_limit,
        "latest_symmetric_restart_s": restart_limit,
        "off_to_impact": scenario(plant, arch, 20 * DAY, 0., 0.)[0],
        "restart_after_16_3_days": scenario(plant, arch, 16.3 * DAY, 0., 0.)[0],
        "full_return_loss_10ms_skew_then_hour_off": scenario(
            plant, arch, 3600., 0., 0., skew=0.010
        )[0],
        "unprotected_asymmetric_outage": scenario(plant, arch, 3600., 1., 0.)[0],
        "uncorrected_pointing_1h": scenario(plant, arch, 3600., 1., 1., angle=POINTING)[0],
        "storage_assumptions_UNVERIFIED_J_kg": SPECIFIC_ENERGY,
        "energy_storage": [power_bridge(plant, t) for t in sorted({1., 60., 3600., bridge})],
        "recommended_bridge_s": 0.,
        "requested_bridge_s": bridge,
        "recommended_storage_energy_J": 0.,
        "recommended_storage_mass_kg": 0.,
        "added_return_power_W": arch.return_power_margin * plant.return_power,
        "spare_return_module_equivalents": math.ceil(arch.return_power_margin * arch.n_modules),
        "alternatives": alternatives(plant, arch),
    }


def plot(plants, results, traces):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
    for column, (label, plant) in enumerate(plants.items()):
        top, bottom = axes[:, column]
        for key, name in (("feed_off_3600s", "Synchronous off"),
                          ("all_return_trip_then_feed_off_1h", "Full loss with trip skew"),
                          ("single_return_trip", "Single return trip"),
                          ("pointing_bias", "Pointing correction")):
            _, time, offset = traces[label][key]
            top.plot(time / 60, np.linalg.norm(offset, axis=1) / 1000, label=name,
                     linestyle="--" if key == "pointing_bias" else "-")
        top.axhline(LIMIT / 1000, linestyle=":", color="black", label="Displacement limit")
        top.set(title=f"{label} fault and capture", xlabel="Elapsed time (min)",
                ylabel="Displacement (km)", yscale="symlog", ylim=(0, 2e4))
        top.legend(fontsize=8)
        data = results[label]["energy_storage"]
        durations = [item["duration_s"] for item in data]
        for tech in SPECIFIC_ENERGY:
            bottom.loglog(durations, [item["energy_storage_mass_kg"][tech] for item in data],
                          marker="o", label=f"{tech} (unverified)")
        bottom.axhline(plant.mass_kg, linestyle=":", color="black", label="Dry station")
        bottom.set(xlabel="Bridge duration (s)", ylabel="Energy buffer mass (kg)")
        bottom.legend(fontsize=8)
    fig.savefig(OUT / "station_fault.png", dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, help="JSON with per-case Plant overrides and architecture overrides")
    parser.add_argument("--bridge-s", type=float, default=1.)
    args = parser.parse_args()
    plants = load_plants()
    configuration = json.loads(args.inputs.read_text()) if args.inputs else {}
    arch = Architecture(**configuration.get("architecture", {}))
    for name, overrides in configuration.get("cases", {}).items():
        plants[name] = replace(plants[name], **overrides)
    if (arch.n_modules < 2 or not 0 <= arch.common_loss < 1
            or math.ceil(arch.common_loss * arch.n_modules) >= arch.n_modules
            or min(arch.trip_latency_s, arch.sensor_latency_s, arch.return_power_margin) < 0
            or arch.throttle_slew_per_s <= 0 or arch.station_count != 1
            or not math.isfinite(args.bridge_s) or args.bridge_s <= 0):
        parser.error("require a single station with surviving modules, valid latency and reserve, and positive slew and bridge")
    for plant in plants.values():
        if (not all(math.isfinite(value) and value > 0 for key, value in asdict(plant).items()
                    if key != "dedicated_return_W")
                or not math.isfinite(plant.dedicated_return_W) or plant.dedicated_return_W < 0
                or plant.radius_m <= plant.solar_radius_m + LIMIT):
            parser.error("require positive finite plant inputs and an orbit beyond the displacement limit")
    traces = {label: fault_suite(plant, arch) for label, plant in plants.items()}
    results = {label: summarize(plant, arch, traces[label], args.bridge_s)
               for label, plant in plants.items()}
    save_json("station_fault", {"architecture": asdict(arch), "cases": results})
    plot(plants, results, traces)
    for label, data in results.items():
        passed = sum(row["passes"] for row in data["faults"].values())
        print(f"{label} screened faults: {passed}/{len(data['faults'])} pass on requested reserve")
        print(f"{label} impact with both jets off: {data['impact_s_both_off_analytic'] / DAY:.3f} d")
        print(f"{label} added return power: {data['added_return_power_W']:.4g} W; propulsion buffer: 0 J")


if __name__ == "__main__":
    main()
