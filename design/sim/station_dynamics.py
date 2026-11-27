"""Three-dimensional dry-station hover with power-limited return thrust."""
from dataclasses import dataclass
import json
import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "2"

import numpy as np
from scipy.integrate import solve_ivp

from simcommon import OUT, load_calc, load_params, save_json

C_M_S = 299792458.
DAY = 86400.0
AXIS = np.array([1., 0., 0.])
ZERO = np.zeros(3)


@dataclass(frozen=True)
class Engine:
    radius: float
    photosphere: float
    solar_mass: float
    station_mass: float
    gm_sun: float
    primary: float
    published_return: float
    return_speed: float
    target: float
    hydrogen_flow: float
    ash_flow: float
    directed_power: float
    solar_return_power: float

    def available_return_power(self, primary_factor):
        if self.solar_return_power:
            return self.solar_return_power
        return max(0., self.directed_power - kinetic_power(
            self.primary * primary_factor, self.ash_flow))

    def return_cap(self, primary_factor):
        return momentum_cap(self.available_return_power(primary_factor), self.hydrogen_flow)

    @property
    def mass(self):
        return self.solar_mass + self.station_mass

    @property
    def reduced_mass(self):
        return self.station_mass * (self.solar_mass / self.mass)

    @property
    def time(self):
        return np.sqrt(self.radius**3 / (self.gm_sun * self.mass / self.solar_mass))

    @property
    def force(self):
        # Reduced mass times the relative gravity at the hover radius.
        return self.station_mass * (self.gm_sun / self.radius**2)

    @property
    def balance(self):
        return self.force + self.primary * (self.solar_mass / self.mass)

    @property
    def acceleration(self):
        return self.primary / self.mass


def kinetic_power(force, flow):
    return force**2 / (flow * (np.hypot(1., force / (flow * C_M_S)) + 1.))


def momentum_cap(power, flow):
    return np.sqrt(power * (2 * flow + power / C_M_S**2))


def attached_r_exclusion(engine, jet):
    gravity = engine.gm_sun / engine.radius**2
    weight = jet["station_and_radiators_mass"] * gravity
    minimum = weight**2 / (2 * engine.hydrogen_flow)
    return {
        "attached_mass_kg": jet["station_and_radiators_mass"],
        "zero_primary_minimum_nonrelativistic_return_power_W": minimum,
        "zero_primary_required_relativistic_return_power_W": kinetic_power(weight, engine.hydrogen_flow),
        "available_directed_jet_power_W": engine.directed_power,
        "minimum_power_over_available": minimum / engine.directed_power,
        "radiator_weight_over_zero_primary_return_cap":
            jet["radiator_mass"] * gravity / engine.return_cap(0.),
        "operating_point_feasible": bool(weight <= engine.return_cap(0.)),
    }


def patch_feed_screen(engine, jet):
    threshold = engine.force / engine.return_cap(0.) * jet["gross_lift"]
    path = OUT / "hotspot_lift.json"
    hotspot = json.loads(path.read_text()) if path.is_file() else {}
    footprint = hotspot.get("S1_footprint") or {}
    branches = (footprint.get("screen") or {}).get("photospheric_thermal", [])
    upper = max((row["incremental_mdot_kg_s"] for row in branches), default=None)
    return {
        "zero_primary_dry_minimum_gross_feed_kg_s": threshold,
        "S1_S5_max_thermal_gross_feed_kg_s": upper,
        "feed_over_minimum": upper / threshold if upper is not None else None,
        "zero_primary_dry_hover_feasible": bool(upper >= threshold) if upper is not None else None,
        "source": "hotspot_lift.json / S1_footprint / screen / photospheric_thermal",
        "assumptions": "Complete collection, fixed hydrogen fraction and directed fusion energy per kg",
    }


def inputs():
    constants = load_params(version="v2")["constants"]
    engine = load_calc("02_engine", version="v2")
    references = engine["station"]
    cases = load_calc("03_cases", version="v2")["cases"]
    gm = float(constants["GM_sun_m3_s2"])
    models = {}
    for name, branch in (("R", "realistic"), ("R0", "fallback")):
        jet = engine[branch]
        models[name] = Engine(
            references["radius"], float(constants["R_sun_m"]),
            gm / float(constants["G_m3_kg_s2"]), jet["station_mass"],
            gm, jet["thrust"], jet["sunward_jet_momentum"], jet["return_speed"],
            references["controller_response_target"], jet["hydrogen_return"],
            jet["escaping_ash"], jet["fusion_directed_power"], jet["solar_return_power"],
        )
    return models, references, cases


@dataclass(frozen=True)
class Mode:
    control: bool = False
    primary_factor: float = 1.
    return_factor: float = 1.
    pointing_rad: float = 0.
    max_throttle: float = 1.25
    constrain_aim: bool = False


def forces(engine, state, mode):
    """Return dimensionless relative acceleration, Sun acceleration in SI, and jet command."""
    offset, velocity, integral = state[:3], state[3:6], state[12:15]
    position = AXIS + offset
    gravity = position / np.linalg.norm(position)**3
    command = engine.balance * AXIS
    if mode.control:
        rate = engine.time / engine.target
        correction = 3 * rate**2 * offset + 3 * rate * velocity + rate**3 * integral
        command = engine.balance * AXIS + engine.force * (gravity - AXIS - correction)
    requested = command.copy()
    steering_limited = False
    if mode.constrain_aim:
        distance = np.linalg.norm(position)
        line = position / distance
        along = np.dot(command, line)
        sideways = command - along * line
        transverse = np.linalg.norm(sideways)
        max_transverse = max(0., along) * np.tan(
            np.arcsin(0.5 * engine.photosphere / (distance * engine.radius))
        )
        if transverse > max_transverse:
            steering_limited = True
            command = along * line + max_transverse / transverse * sideways
    throttle = np.linalg.norm(command) / engine.balance
    cap = engine.return_cap(mode.primary_factor) / engine.balance
    scale = min(1., min(cap, mode.max_throttle) / throttle) if throttle else 1.
    command *= scale
    cosine, sine = np.cos(mode.pointing_rad), np.sin(mode.pointing_rad)
    actual = mode.return_factor * np.array([
        cosine * command[0] - sine * command[1],
        sine * command[0] + cosine * command[1],
        command[2],
    ])
    # Equal and opposite gravity and return impulses cancel from barycentric motion.
    # Subtract the hover balance before adding the small gravity perturbation.
    relative = (
        (actual - engine.balance * AXIS) / engine.force + AXIS - gravity
        - (mode.primary_factor - 1.) * (engine.primary / engine.station_mass)
        / (engine.radius / engine.time**2) * AXIS
    )
    solar = -mode.primary_factor * engine.acceleration * AXIS - (
        engine.station_mass / engine.mass * engine.radius / engine.time**2 * relative
    )
    angle = np.arctan2(np.linalg.norm(command[1:]), command[0])
    beam_offset = (
        np.linalg.norm(np.cross(position, actual)) / np.linalg.norm(actual)
        if np.any(actual) else 0.
    )
    return (relative, solar, mode.return_factor * throttle * scale, angle,
            scale < 1. - 1e-12 or steering_limited, beam_offset, requested - command, actual)


def integrate(engine, duration_s, mode=Mode(), initial=None):
    """Integrate relative and barycentric positions/velocities in radius and time units."""
    def rhs(_, state):
        relative, _, _, _, _, _, unserved, _ = forces(engine, state, mode)
        center = -mode.primary_factor * engine.acceleration * engine.time**2 / engine.radius
        integral_rate = ZERO
        if mode.control and mode.return_factor:
            rate = engine.time / engine.target
            # Back-calculation avoids integrating toward a force the jet cannot deliver.
            integral_rate = state[:3] + unserved / (engine.force * rate**2)
        return np.concatenate((state[3:6], relative, state[9:12], center * AXIS, integral_rate))

    def impact(_, state):
        return np.linalg.norm(AXIS + state[:3]) - engine.photosphere / engine.radius

    impact.terminal = True
    impact.direction = -1
    # Controlled trajectories subtract opposing jets much larger than dry weight.
    # One-metre-scale absolute tolerance keeps force roundoff from setting the step.
    absolute_tolerance = 2e-11 if mode.control else 2e-14
    return solve_ivp(
        rhs, (0., duration_s / engine.time), np.zeros(15) if initial is None else initial,
        method="DOP853", rtol=2e-12, atol=absolute_tolerance, dense_output=True, events=impact,
        max_step=min(0.2, engine.target / engine.time) if mode.control else 0.2,
    )


def sample(engine, segments):
    times, states, acceleration, throttle, angles, beam_offsets, launch = [], [], [], [], [], [], []
    start = 0.
    for solution, mode in segments:
        if not solution.success:
            raise RuntimeError(solution.message)
        intervals = max(1600, round(solution.t[-1] * engine.time / (30 * DAY)) * 1600)
        grid = np.linspace(0., solution.t[-1], intervals + 1)
        trajectory = solution.sol(grid).T
        outputs = [forces(engine, state, mode) for state in trajectory]
        times.extend(start + grid * engine.time)
        states.extend(trajectory)
        acceleration.extend(output[1] for output in outputs)
        throttle.extend(output[2] for output in outputs)
        angles.extend(output[3] for output in outputs)
        beam_offsets.extend(output[5] for output in outputs)
        launch.extend(output[7] for output in outputs)
        start = times[-1]
    return tuple(map(np.asarray, (times, states, acceleration, throttle, angles, beam_offsets, launch)))


def delayed_deposition(engine, times, solar, launch):
    """Postprocess the light-station trajectory with a nominal ballistic transit time."""
    flight = (engine.radius - engine.photosphere) / engine.return_speed
    nominal = min(engine.balance, engine.return_cap(1.)) * AXIS
    earlier = times - flight
    deposited = np.column_stack([
        np.interp(earlier, times, launch[:, axis], left=nominal[axis])
        for axis in range(3)
    ])
    increments = np.diff(times)[:, None] * (launch[1:] + launch[:-1]) / 2
    cumulative = np.vstack((ZERO, np.cumsum(increments, axis=0)))
    past_cumulative = np.column_stack([
        np.interp(earlier, times, cumulative[:, axis]) + np.minimum(earlier, 0) * nominal[axis]
        for axis in range(3)
    ])
    # The exhaust travels sunward while in flight, then transfers its momentum.
    return solar + (launch - deposited) / engine.solar_mass, past_cumulative - cumulative


def open_loop(engine):
    initial = np.zeros(15)
    initial[0] = 1e-7
    initial[3] = np.sqrt(2) * initial[0]
    solution = integrate(engine, 4 * engine.time, initial=initial)
    grid = np.linspace(0, solution.t[-1], 200)
    rate = np.polyfit(grid, np.log(solution.sol(grid)[0]), 1)[0] / engine.time
    return 1 / rate


def settling_time(times, states, engine, start_s):
    displacement = np.linalg.norm(states[:, :3], axis=1) * engine.radius
    speed = np.linalg.norm(states[:, 3:6], axis=1) * engine.radius / engine.time
    outside = np.flatnonzero((times >= start_s) & ((displacement > 1e5) | (speed > 1.)))
    if not outside.size:
        return 0.
    last = outside[-1]
    return None if last == len(times) - 1 else times[last + 1] - start_s


def production(engine, references, case_reference):
    analytic = engine.time / np.sqrt(2)
    efold = open_loop(engine)
    failure = {}
    for label, mode in {
        "both_jets_off": Mode(primary_factor=0., return_factor=0.),
        "return_only_off": Mode(return_factor=0.),
    }.items():
        result = integrate(engine, 45 * DAY, mode)
        if not result.success or not len(result.t_events[0]):
            raise RuntimeError(f"Expected photospheric impact in {label}")
        duration = result.t_events[0][0] * engine.time
        failure[label] = {
            "impact_s": duration,
            "impact_over_design_free_fall": duration / references["free_fall_to_photosphere"],
        }

    offset = np.zeros(15)
    offset[1:3] = [8e-4, 6e-4]
    lateral = integrate(engine, 2 * np.pi * engine.time, initial=offset)
    lateral_grid = np.linspace(0., lateral.t[-1], 2001)
    lateral_states = lateral.sol(lateral_grid)
    lateral_amplitude = np.linalg.norm(lateral_states[1:3], axis=0)
    # Fit the linear transverse period from zero crossings, before radial coupling grows.
    crossings = np.flatnonzero(np.diff(np.signbit(lateral_states[1])))
    crossing_times = [
        np.interp(0., np.sort(lateral_states[1, index:index+2]),
                  lateral_grid[index:index+2][np.argsort(lateral_states[1, index:index+2])])
        for index in crossings[:2]
    ]
    lateral_period = 2 * np.diff(crossing_times)[0] * engine.time

    outage_s = 3600.
    outage = Mode(return_factor=0.)
    interruption = integrate(engine, outage_s, outage)
    short_outage_s = 10.
    short_interruption = integrate(engine, short_outage_s, outage)
    control = Mode(control=True)
    scenarios = {
        "balanced": (control, None, []),
        "feed_interruption": (control, interruption.y[:, -1], [(interruption, outage)]),
        "short_feed_interruption": (control, short_interruption.y[:, -1], [(short_interruption, outage)]),
        "primary_mismatch": (Mode(control=True, primary_factor=1.01), None, []),
        "lateral_offset": (control, offset, []),
        "lateral_offset_solar_disk_limit": (Mode(control=True, constrain_aim=True), offset, []),
        "return_pointing_error": (Mode(control=True, pointing_rad=1e-3), None, []),
    }
    results, traces = {}, {}
    for label, (mode, initial, prefix) in scenarios.items():
        start = prefix[0][0].t[-1] * engine.time if prefix else 0.
        segments = list(prefix)
        if not prefix or not len(prefix[0][0].t_events[0]):
            duration = (90 if mode.constrain_aim else 30) * DAY
            segments.append((integrate(engine, duration, mode, initial), mode))
        impact = bool(len(segments[-1][0].t_events[0]))
        time, states, solar, throttle, angle, beam_offsets, launch = sample(engine, segments)
        beam_momentum = None
        if prefix:
            solar, beam_momentum = delayed_deposition(engine, time, solar, launch)
        relative_offset = states[:, :3] * engine.radius
        radius = np.linalg.norm(AXIS + states[:, :3], axis=1)
        target_accel = engine.acceleration * mode.primary_factor
        recovery = None if impact else settling_time(time, states, engine, start)
        active = throttle > 0.
        lateral_error = np.linalg.norm(relative_offset[:, 1:3], axis=1)
        results[label] = {
            "max_position_error_m": np.max(np.linalg.norm(relative_offset, axis=1)),
            "max_separation_error_m": np.max(np.abs(radius - 1.)) * engine.radius,
            "max_lateral_error_m": np.max(lateral_error),
            "max_return_ray_impact_parameter_over_solar_radius": (
                beam_offsets.max() * engine.radius / engine.photosphere
            ),
            "recovery_s": recovery,
            "impact": impact,
            "impact_s": time[-1] if impact else None,
            "restart_attempted": len(segments) > 1 if prefix else None,
            "recovered_under_power_cap": recovery is not None,
            "return_cap_N": engine.return_cap(mode.primary_factor),
            "available_return_power_W": engine.available_return_power(mode.primary_factor),
            "peak_return_power_W": kinetic_power(throttle.max() * engine.balance, engine.hydrogen_flow),
            "steady_hover_feasible": bool(
                (engine.force + mode.primary_factor * (engine.balance - engine.force))
                <= min(engine.return_cap(mode.primary_factor), mode.max_throttle * engine.balance)
                * (1 + 1e-12)
            ),
            "recovery_over_design_response_target": recovery / engine.target if recovery is not None else None,
            "return_throttle_min": throttle.min(),
            "return_throttle_min_when_on": throttle[active].min() if active.any() else None,
            "return_throttle_max": throttle.max(),
            "max_command_gimbal_rad": angle.max(),
            "final_solar_acceleration_over_primary_transfer": -solar[-1, 0] / target_accel,
            "peak_solar_acceleration_vector_error_over_primary_transfer": np.max(
                np.linalg.norm(solar / target_accel + AXIS, axis=1)
            ),
            "solar_acceleration_history": {
                "t_s": time[::8].tolist(),
                "acceleration_m_s2": solar[::8].tolist(),
            },
        }
        if beam_momentum is not None:
            results[label]["in_flight_beam_momentum_history"] = {
                "t_s": time[::8].tolist(), "momentum_kg_m_s": beam_momentum[::8].tolist()
            }
        traces[label] = time, relative_offset, solar, throttle
    return {
        "station_mass_kg": engine.station_mass,
        "hydrogen_return_flow_kg_s": engine.hydrogen_flow,
        "nominal_return_cap_over_hover": engine.return_cap(1.) / engine.balance,
        "solar_mass_kg": engine.solar_mass,
        "hover_radius_m": engine.radius,
        "primary_momentum_flux_N": engine.primary,
        "published_return_momentum_flux_N": engine.published_return,
        "balanced_return_momentum_flux_N": engine.balance,
        "balanced_over_published_return": engine.balance / engine.published_return,
        "open_loop_efold_s": efold,
        "analytic_efold_s": analytic,
        "efold_over_analytic": efold / analytic,
        "efold_over_design": efold / references["open_loop_efold"],
        "controller_pole_time_s": engine.target,
        "return_speed_m_s": engine.return_speed,
        "return_nominal_flight_scale_s": (engine.radius - engine.photosphere) / engine.return_speed,
        "outage_s": outage_s,
        "short_outage_s": short_outage_s,
        "controller_throttle_limit": control.max_throttle,
        "design_free_fall_s": references["free_fall_to_photosphere"],
        "failure": failure,
        "lateral_open_loop": {
            "initial_offset_m": np.linalg.norm(offset[1:3]) * engine.radius,
            "max_offset_m": lateral_amplitude.max() * engine.radius,
            "period_s": lateral_period,
            "period_over_analytic": lateral_period / (2 * np.pi * engine.time),
        },
        "expected_balanced_solar_acceleration_m_s2": engine.acceleration,
        "design_solar_acceleration_m_s2": case_reference["acceleration"],
        "balanced_acceleration_over_design": (
            results["balanced"]["final_solar_acceleration_over_primary_transfer"]
            * engine.acceleration / case_reference["acceleration"]
        ),
        "scenarios": results,
        "verdict": "WEAKENS",
    }, traces


def plot(models, traces):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(3, 2, figsize=(12, 8), sharex="col", layout="constrained")
    labels = {
        "feed_interruption": "1 h return interruption",
        "short_feed_interruption": "10 s return interruption",
        "primary_mismatch": "+1% primary thrust",
        "lateral_offset": "Lateral offset (unrestricted)",
        "lateral_offset_solar_disk_limit": "Lateral offset (solar disk limit)",
        "return_pointing_error": "1 mrad return pointing bias",
    }
    for column, (name, engine) in enumerate(models.items()):
        for scenario, label in labels.items():
            time, displacement, solar, throttle = traces[name][scenario]
            days = time / DAY
            axes[0, column].plot(days, np.linalg.norm(displacement, axis=1) / 1e3, label=label)
            axes[1, column].plot(days, throttle)
            axes[2, column].plot(days, -solar[:, 0] / engine.acceleration)
        axes[0, column].set_title(f"Case {name} · dry station")
        axes[0, column].set_yscale("symlog", linthresh=100.)
        axes[0, column].axhline(100., color="grey", linestyle=":", linewidth=1)
        axes[2, column].axhline(1., color="grey", linestyle=":", linewidth=1)
        axes[2, column].set_xlabel("Time (days)")
        for axis in axes[:, column]:
            axis.grid(alpha=0.22)
            axis.set_xlim(0, 45)
    axes[0, 0].legend(fontsize=8)
    axes[0, 0].set_ylabel("Position error (km)")
    axes[1, 0].set_ylabel("Return thrust / hover thrust")
    axes[2, 0].set_ylabel("Sun axial acceleration / baseline")
    fig.savefig(OUT / "station_control.png", dpi=160)
    plt.close(fig)


def main():
    models, references, cases = inputs()
    results, traces = {}, {}
    for name, model in models.items():
        results[name], traces[name] = production(model, references, cases[name])
    jet = load_calc("02_engine", version="v2")["realistic"]
    exclusion = attached_r_exclusion(models["R"], jet)
    feed = patch_feed_screen(models["R"], jet)
    save_json("station_dynamics", {
        "attached_R": exclusion,
        "patch_feed_R": feed,
        "verdict": "WEAKENS",
        "impact_model": "Complete capture; ray geometry diagnostic only",
        "outage_deposition_model": "Fixed nominal flight delay in solar acceleration and beam momentum; "
                                   "solar backreaction on the relative trajectory is neglected",
        "frame": "Positive x points from the Sun to the station at nominal hover",
        "recovery_position_tolerance_m": 1e5,
        "recovery_speed_tolerance_m_s": 1.,
        "cases": results,
    })
    plot(models, traces)
    for name, result in results.items():
        print(f"{name} dry hover/design {result['balanced_over_published_return']:.6f}×, "
              f"e-fold/design {result['efold_over_design']:.6f}×.")
        recovered = [key for key, row in result["scenarios"].items()
                     if key != "balanced" and row["recovered_under_power_cap"]]
        print(f"{name} recovered with cap: {', '.join(recovered) or 'none'}.")
    print(f"Attached R lower bound {exclusion['zero_primary_minimum_nonrelativistic_return_power_W']:.2g} W "
          f"vs {exclusion['available_directed_jet_power_W']:.2g} W available.")
    print(f"WEAKENS dry control: S1/S5 feed/minimum = {feed['feed_over_minimum']}.")


if __name__ == "__main__":
    main()
