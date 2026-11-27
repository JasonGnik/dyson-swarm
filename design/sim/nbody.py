"""Constant solar thrust in a coupled Newtonian Solar System."""
import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "2"

import ctypes
import json
import math
import time

import numpy as np
import rebound
from numba import carray, cfunc, types
from numba.extending import intrinsic

from simcommon import OUT, load_calc, load_params, save_json

YEAR_S = 365.25 * 86400
PARAMS = load_params(version="v2")
AU_M = float(PARAMS["constants"]["AU_m"])
GM_SUN = float(PARAMS["constants"]["GM_sun_m3_s2"])
ACCEL_UNIT = AU_M / YEAR_S**2
EARTH = 2
ELEMENTS_SOURCE = "https://ssd.jpl.nasa.gov/planets/approx_pos.html"
MASSES_SOURCE = "https://ssd.jpl.nasa.gov/astro_par.html"

# JPL Table 1 at J2000: a [AU], e, I, L, longitude of perihelion, node [deg].
ELEMENTS = {
    "Mercury": (0.38709927, 0.20563593, 7.00497902, 252.25032350, 77.45779628, 48.33076593),
    "Venus": (0.72333566, 0.00677672, 3.39467605, 181.97909950, 131.60246718, 76.67984255),
    "Earth": (1.00000261, 0.01671123, -0.00001531, 100.46457166, 102.93768193, 0.0),
    "Mars": (1.52371034, 0.09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891),
    "Jupiter": (5.20288700, 0.04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909),
    "Saturn": (9.53667594, 0.05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448),
    "Uranus": (19.18916464, 0.04725744, 0.77263783, 313.23810451, 170.95427630, 74.01692503),
    "Neptune": (30.06992276, 0.00859048, 1.77004347, -55.12002969, 44.96476227, 131.78422574),
}
# JPL DE440 system GM [km³/s²], including the Moon in the Earth entry.
GM_PLANETS = (22031.868551, 324858.592000, 398600.435507 + 4902.800118, 42828.375816,
              126712764.100000, 37940584.841800, 5794556.400000, 6836527.100580)


@intrinsic
def _double_pointer(typing_context, address):
    """Cast the particle array address from the REBOUND C struct."""
    signature = types.CPointer(types.float64)(address)

    def codegen(context, builder, sig, args):
        return builder.inttoptr(args[0], context.get_value_type(sig.return_type))

    return signature, codegen


def install_thrust(sim, acceleration_m_s2):
    """Install a C callback to avoid Python overhead on every WHFast step."""
    if not np.any(acceleration_m_s2):
        return
    acceleration = np.asarray(acceleration_m_s2) / ACCEL_UNIT
    # Subtract the same acceleration from every body to keep the barycentre
    # stationary. The resulting planet-minus-Sun acceleration is exactly -a.
    mass_fraction = sim.particles[0].m / sum(p.m for p in sim.particles)
    sun = acceleration * (1 - mass_fraction)
    planets = -acceleration * mass_fraction
    count = sim.N
    word_size = ctypes.sizeof(ctypes.c_size_t)
    pointer_offset = rebound.Simulation._particles.offset
    assert pointer_offset % word_size == 0
    pointer_slot = pointer_offset // word_size
    particle_size = ctypes.sizeof(rebound.Particle)
    double_size = ctypes.sizeof(ctypes.c_double)
    assert particle_size % double_size == 0
    stride = particle_size // double_size
    offsets = tuple(getattr(rebound.Particle, field).offset for field in ("ax", "ay", "az"))
    assert all(offset % double_size == 0 for offset in offsets)
    slots = tuple(offset // double_size for offset in offsets)

    @cfunc(types.void(types.CPointer(types.uintp)))
    def callback(simulation):
        particles = carray(_double_pointer(simulation[pointer_slot]), count * stride)
        for axis in range(3):
            particles[slots[axis]] += sun[axis]
            for index in range(1, count):
                particles[index * stride + slots[axis]] += planets[axis]

    # Simulation owns the callback for as long as REBOUND can call it.
    sim.additional_forces = ctypes.cast(callback.address, rebound.simulation.AFF)
    sim._afp.thrust_callback = callback


def make_sim(acceleration_m_s2=(0, 0, 0), *, integrator="whfast", step_days=8,
             circular_earth_only=False):
    """Build a simulation in AU, Julian years and solar masses."""
    sim = rebound.Simulation()
    sim.G = GM_SUN * YEAR_S**2 / AU_M**3
    sim.add(m=1)
    for (name, row), gm in zip(ELEMENTS.items(), GM_PLANETS):
        if circular_earth_only and name != "Earth":
            continue
        a, e, inc, longitude, perihelion, node = row
        if circular_earth_only:
            a, e, inc, longitude, perihelion, node = 1, 0, 0, 0, 0, 0
        sim.add(primary=sim.particles[0], m=gm * 1e9 / GM_SUN, a=a, e=e,
                inc=math.radians(inc), Omega=math.radians(node),
                omega=math.radians(perihelion - node),
                M=math.radians((longitude - perihelion + 180) % 360 - 180))
    sim.move_to_com()
    sim.integrator = integrator
    if integrator == "whfast":
        sim.dt = step_days / 365.25
        sim.integrator.safe_mode = 0
        sim.integrator.keep_unsynchronized = 1
        sim.integrator.corrector = 11
    install_thrust(sim, acceleration_m_s2)
    return sim


def alpha_direction(latitude_deg):
    # Alpha Centauri A, approximate J2000 RA/Dec for the longitude; use the
    # https://simbad.u-strasbg.fr/simbad/sim-basic?Ident=Alpha+Centauri+A
    # configured project latitude to preserve the Stark comparison.
    ra, dec, obliquity = np.radians([219.9021, -60.8340, 23.43928])
    x = np.cos(dec) * np.cos(ra)
    y = np.cos(dec) * np.sin(ra) * np.cos(obliquity) + np.sin(dec) * np.sin(obliquity)
    longitude = np.arctan2(y, x)
    latitude = np.radians(latitude_deg)
    return np.array([np.cos(latitude) * np.cos(longitude),
                     np.cos(latitude) * np.sin(longitude), np.sin(latitude)])


def integrate(acceleration, duration_yr, step_days, sample_yr):
    sim = make_sim(acceleration, step_days=step_days)
    # Use integer step targets to avoid changing the symplectic timestep.
    years = np.linspace(0, duration_yr, round(duration_yr / sample_yr) + 1)
    steps = np.rint(years / sim.dt).astype(np.int64)
    times = np.empty(len(steps))
    elements = np.empty((len(steps), 8, 3))
    vectors = np.empty_like(elements)
    normals = np.empty_like(elements)
    initial_energy = sim.energy()
    max_energy_error = 0.0
    for row, step in enumerate(steps):
        sim.integrate(int(step) * sim.dt, exact_finish_time=0)
        sim.synchronize()
        times[row] = sim.t
        for index, orbit in enumerate(sim.orbits(primary=sim.particles[0])):
            elements[row, index] = orbit.e, orbit.a, math.degrees(orbit.inc)
            vector, momentum = orbit.evec, orbit.hvec
            vectors[row, index] = vector.x, vector.y, vector.z
            normals[row, index] = momentum.x, momentum.y, momentum.z
        if not np.any(acceleration):
            max_energy_error = max(max_energy_error, abs(sim.energy() / initial_energy - 1))
    normals /= np.linalg.norm(normals, axis=2, keepdims=True)
    return times, elements, vectors, max_energy_error, normals


def vector_difference(run, control):
    times = run[0]
    indices = np.searchsorted(control[0], times)
    if np.any(indices == len(control[0])) or not np.array_equal(control[0][indices], times):
        raise ValueError("Forced and control outputs must share actual integration epochs")
    return run[2] - control[2][indices], indices


def polar_direction(latitude_deg):
    if abs(latitude_deg) == 90:
        return np.array([0., 0., np.sign(latitude_deg)])
    return alpha_direction(latitude_deg)


def short_diagnostics(acceleration, latitude_deg):
    from planets8 import secular_delta

    step_days, duration_yr, cadence_yr = 4, 20000, 10
    control = integrate(np.zeros(3), duration_yr, step_days, cadence_yr)
    forced = integrate(acceleration, duration_yr, step_days, cadence_yr)
    times = forced[0]
    vectors, _ = vector_difference(forced, control)
    neptune_xy = np.linalg.norm(vectors[:, -1, :2], axis=1)
    secular_xy = abs(secular_delta(
        times / 1e6, [0., times[-1] / 1e6], acceleration[None, :]
    )[0][:, list(ELEMENTS).index("Neptune")])
    # This nested grid isolates output cadence from integration timestep.
    sparse_run = tuple(array[::10] if isinstance(array, np.ndarray) else array for array in forced)
    sparse = summarize(sparse_run, control)["per_planet"]
    dense = summarize(forced, control)["per_planet"]
    convergence = {
        planet: {
            metric: {"at_100_yr": sparse[planet][metric], "at_10_yr": peak,
                     "fraction_missed_at_100_yr": 1 - sparse[planet][metric] / peak if peak else 0.}
            for metric, peak in metrics.items()
        }
        for planet, metrics in dense.items()
    }
    return dict(
        latitude_deg=latitude_deg, step_days=step_days, window_yr=[times[0], times[-1]],
        nominal_sampling_interval_yr=cadence_yr, time_yr=times.tolist(),
        nbody_delta_e_xy=neptune_xy.tolist(), secular_delta_e_xy=secular_xy.tolist(),
        nbody_peak_delta_e_xy=neptune_xy.max(), secular_peak_delta_e_xy=secular_xy.max(),
        nbody_over_secular=neptune_xy.max() / secular_xy.max(),
        cadence_convergence_by_planet=convergence,
    )


def summarize(run, control):
    times, elements, _, energy_error, normals = run
    vector_difference_xyz, indices = vector_difference(run, control)
    matched_normals = control[4][indices]
    element_delta = elements - control[1][indices]
    delta = element_delta[:, EARTH]
    vector_deltas = np.linalg.norm(vector_difference_xyz, axis=2)
    vector_delta = vector_deltas[:, EARTH]
    tilt_deg = np.degrees(np.arctan2(
        np.linalg.norm(np.cross(normals, matched_normals), axis=2),
        np.sum(normals * matched_normals, axis=2),
    ))
    peak_vector = vector_deltas.max(axis=0)
    peak_scalar = np.abs(element_delta[:, :, 0]).max(axis=0)
    peak_tilt = tilt_deg.max(axis=0)
    e, a, inc = elements.transpose(2, 0, 1)
    bound = (e < 1) & (a > 0)
    perihelion, aphelion = a * (1 - e), a * (1 + e)
    crossings = {}
    names = list(ELEMENTS)
    for inner in range(len(names)):
        for outer in range(inner + 1, len(names)):
            overlap = (bound[:, inner] & bound[:, outer]
                       & (aphelion[:, inner] >= perihelion[:, outer])
                       & (aphelion[:, outer] >= perihelion[:, inner]))
            if np.any(overlap):
                crossings[f"{names[inner]}-{names[outer]}"] = float(times[np.argmax(overlap)])
    return {
        "time_yr": times.tolist(),
        "eccentricity": e.tolist(), "semimajor_axis_AU": a.tolist(), "inclination_deg": inc.tolist(),
        "per_planet": {
            name: {"max_delta_e_vec": peak_vector[index],
                   "max_abs_delta_e": peak_scalar[index],
                   "max_tilt_deg": peak_tilt[index]}
            for index, name in enumerate(names)
        },
        "binding_planet": names[int(np.argmax(peak_vector))] if np.any(peak_vector) else None,
        "earth_delta_e_vs_control": delta[:, 0].tolist(),
        "earth_delta_a_vs_control_AU": delta[:, 1].tolist(),
        "earth_delta_i_vs_control_deg": delta[:, 2].tolist(),
        "earth_e_vector_delta_vs_control": vector_delta.tolist(),
        "earth_max_abs_delta_e": float(np.max(np.abs(delta[:, 0]))),
        "earth_max_e_vector_delta": float(np.max(vector_delta)),
        "earth_max_abs_delta_a_AU": float(np.max(np.abs(delta[:, 1]))),
        "earth_max_abs_delta_i_deg": float(np.max(np.abs(delta[:, 2]))),
        "bound_at_end": dict(zip(names, bound[-1].tolist())),
        "ever_osculating_unbound": dict(zip(names, (~bound).any(axis=0).tolist())),
        "first_radial_overlap_yr": crossings,
        "max_relative_energy_error_unforced": energy_error if run is control else None,
    }


def stark_reference(acceleration_m_s2, latitude_deg, years):
    """Constant-mass analogues of the design screens for short comparisons."""
    p = PARAMS["planets"]
    speed = math.sqrt(GM_SUN / AU_M)
    slope = 1.5 * acceleration_m_s2 * YEAR_S / speed
    phase = slope * years
    gravity_ratio = acceleration_m_s2 / (GM_SUN / AU_M**2)
    e0 = p["earth_initial_eccentricity"]
    allowance = p["short_period_allowance_factor"] * (e0 * gravity_ratio + gravity_ratio**2)
    if abs(latitude_deg) == 90:
        polar = e0 * (1 - math.cos(min(phase, math.pi / 2))) + allowance
        return polar, polar, 0.0
    projected_slope = slope * abs(math.cos(math.radians(latitude_deg)))
    g3 = math.radians(p["earth_g3_arcsec_per_yr"] / 3600)
    undamped = e0 * (1 - math.cos(min(phase, math.pi))) + (
        projected_slope / slope * math.sin(min(phase, math.pi / 2))) + allowance
    return undamped, projected_slope * 2 * math.sin(min(g3 * years, math.pi) / 2) / g3 + allowance, projected_slope


def comparisons(metrics, undamped, g3, slope, limit):
    peak = metrics["earth_max_abs_delta_e"]
    return {
        "stark_undamped_max_delta_e": undamped,
        "stark_g3_max_delta_e": g3,
        "stark_projected_initial_slope_per_yr": slope,
        "sim_over_stark_undamped": peak / undamped,
        "sim_over_stark_g3": peak / g3,
        "sim_over_requirement": peak / limit,
        "verdict": "BREAKS" if peak >= limit else "WEAKENS" if peak > g3 else "CONFIRMS",
    }


def render(control, polar, alpha, case_c, limit):
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.animation import FuncAnimation, PillowWriter

    curves = [
        ("R polar", polar, "#007e80"),
        ("R Alpha Centauri", alpha, "#7241a0"),
        ("C polar", case_c, "#b55c20"),
    ]
    fig, axes = plt.subplots(4, 1, figsize=(10, 9), sharex=True, layout="constrained")
    axes[0].plot(control[0] / 1e6, control[1][:, EARTH, 0], color="#555555", label="Unforced")
    for label, run, color in curves:
        x = run[0] / 1e6
        earth = run[1][:, EARTH]
        delta = earth - control[1][:len(x), EARTH]
        axes[0].plot(x, earth[:, 0], label=label, color=color, lw=0.9)
        for axis, values in zip(axes[1:], delta.T):
            axis.plot(x, values, color=color, lw=0.9)
    axes[1].axhline(limit, color="#888888", lw=0.8, ls="--")
    axes[1].axhline(-limit, color="#888888", lw=0.8, ls="--")
    axes[0].legend(ncols=4)
    axes[0].set_title("Earth–Moon barycentre under constant solar thrust")
    for axis, label in zip(axes, ("Eccentricity", "Δe vs control", "Δa vs control (AU)", "Δi vs control (°)")):
        axis.set_ylabel(label)
        axis.grid(alpha=0.2)
    axes[-1].set_xlabel("Time (Myr)")
    fig.savefig(OUT / "earth_orbit.png", dpi=145)
    plt.close(fig)

    fig, (orbit_ax, history_ax) = plt.subplots(1, 2, figsize=(6.4, 3.2), layout="constrained")
    orbit_ax.set(xlim=(-1.10, 1.10), ylim=(-1.10, 1.10), aspect="equal",
                 xlabel="Ecliptic x (AU)", ylabel="Ecliptic y (AU)")
    orbit_ax.scatter([0], [0], s=35, color="#e3a82b")
    history_ax.set(xlabel="Time (Myr)", ylabel="Eccentricity", xlim=(0, control[0][-1] / 1e6))
    history_ax.grid(alpha=0.2)
    animated = [(control, "#555555", "Unforced"), (polar, "#007e80", "R polar"),
                (alpha, "#7241a0", "R Alpha Cen")]
    orbit_lines, markers, dots = [], [], []
    for run, color, label in animated:
        orbit_lines.append(orbit_ax.plot([], [], color=color, lw=1, label=label)[0])
        markers.append(orbit_ax.plot([], [], marker="o", ms=3, color=color)[0])
        history_ax.plot(run[0] / 1e6, run[1][:, EARTH, 0], color=color, lw=0.85)
        dots.append(history_ax.plot([], [], marker="o", ms=3, color=color)[0])
    orbit_ax.legend(loc="lower left", fontsize=7)
    title = fig.suptitle("")
    anomaly = np.linspace(0, 2 * np.pi, 121)

    def update(index):
        title.set_text(f"Earth orbit and perihelion · {control[0][index] / 1e6:.3f} Myr")
        for (run, _, _), line, marker, dot in zip(animated, orbit_lines, markers, dots):
            t, elements, vectors, _, _ = run
            e, a, _ = elements[index, EARTH]
            perihelion = vectors[index, EARTH] / e
            # Draw the near-ecliptic orbit as planar for this visualization.
            longitude = np.arctan2(perihelion[1], perihelion[0])
            x = a * (np.cos(anomaly) - e)
            y = a * np.sqrt(1 - e**2) * np.sin(anomaly)
            x_ecl = x * np.cos(longitude) - y * np.sin(longitude)
            y_ecl = x * np.sin(longitude) + y * np.cos(longitude)
            line.set_data(x_ecl, y_ecl)
            marker.set_data([x_ecl[0]], [y_ecl[0]])
            dot.set_data([t[index] / 1e6], [e])

    frames = np.linspace(0, len(control[0]) - 1, 48, dtype=int)
    animation = FuncAnimation(fig, update, frames=frames)
    animation.save(OUT / "earth_orbit.gif", writer=PillowWriter(fps=10), dpi=80)
    plt.close(fig)


def render_diagnostics(diagnostic):
    import matplotlib.pyplot as plt

    fig, panels = plt.subplots(1, 2, figsize=(10, 4), layout="constrained")
    times_kyr = np.asarray(diagnostic["time_yr"]) / 1000
    panels[0].plot(times_kyr, diagnostic["nbody_delta_e_xy"], label="WHFast")
    panels[0].plot(times_kyr, diagnostic["secular_delta_e_xy"], "--", label="Secular")
    panels[0].set(xlabel="Time (kyr)", ylabel="Neptune |Δe vector xy|")
    panels[0].legend()
    peaks = diagnostic["cadence_convergence_by_planet"]
    for metric, label in (("max_delta_e_vec", "Vector eccentricity"),
                          ("max_abs_delta_e", "Scalar eccentricity"),
                          ("max_tilt_deg", "Plane tilt")):
        panels[1].plot(list(peaks), [100 * p[metric]["fraction_missed_at_100_yr"]
                                   for p in peaks.values()], "o-", label=label)
    panels[1].set(ylabel="Peak missed at 100 yr cadence (%)")
    panels[1].tick_params(axis="x", rotation=45)
    panels[1].legend()
    fig.savefig(OUT / "nbody_diagnostics.png", dpi=160)
    plt.close(fig)


def main():
    start = time.monotonic()
    cases = load_calc("03_cases", version="v2")["cases"]
    screens = load_calc("04_planets", version="v2")["eccentricity_baseline"]
    p = PARAMS["planets"]
    mission_yr = p["mission_burn_Myr"] * 1e6
    limit = p["earth_max_delta_e"]
    polar_latitude = p["thrust_latitude_deg"]
    polar = polar_direction(polar_latitude)
    alpha = alpha_direction(p["alpha_cen_latitude_deg"])
    r_accel, c_accel = (cases[k]["acceleration"] for k in ("R", "C"))
    c_years = mission_yr / 10
    configurations = {
        "control": (np.zeros(3), mission_yr),
        "R_polar": (polar * r_accel, mission_yr),
        "R_alpha_cen": (alpha * r_accel, mission_yr),
        "C_polar": (polar * c_accel, c_years),
    }
    path = OUT / "nbody.json"
    saved = json.loads(path.read_text()) if path.exists() else {}
    reuse = (
        saved.get("mission_burn_yr") == mission_yr
        and saved.get("solar_gm_m3_s2") == GM_SUN
        and saved.get("earth_max_delta_e_requirement") == limit
        and all((OUT / name).is_file() for name in ("earth_orbit.png", "earth_orbit.gif"))
        and all(np.array_equal(saved.get("runs", {}).get(name, {}).get("acceleration_xyz_m_s2"),
                               acceleration)
                for name, (acceleration, _) in configurations.items())
    )
    if reuse:
        runs = saved["runs"]
        output = saved
    else:
        sample_yr = 100
        primary, coarse = {}, {}
        for step_days, destination in ((8, coarse), (4, primary)):
            for name, (acceleration, years) in configurations.items():
                destination[name] = integrate(acceleration, years, step_days, sample_yr)

        control = primary["control"]
        runs = {}
        for name, run in primary.items():
            acceleration, years = configurations[name]
            metrics = summarize(run, control)
            coarse_metrics = summarize(coarse[name], coarse["control"])
            metrics["coarse_step_earth_max_abs_delta_e"] = coarse_metrics["earth_max_abs_delta_e"]
            metrics["coarse_step_max_relative_energy_error_unforced"] = coarse_metrics[
                "max_relative_energy_error_unforced"]
            metrics["coarse_step_same_retention_flags"] = all(
                metrics[field] == coarse_metrics[field] for field in
                ("ever_osculating_unbound", "bound_at_end"))
            metrics["coarse_step_same_radial_overlap_pairs"] = (
                metrics["first_radial_overlap_yr"].keys() == coarse_metrics["first_radial_overlap_yr"].keys())
            metrics["acceleration_xyz_m_s2"] = acceleration.tolist()
            if name != "control":
                latitude = p["alpha_cen_latitude_deg"] if name == "R_alpha_cen" else polar_latitude
                undamped, g3, slope = stark_reference(np.linalg.norm(acceleration), latitude, years)
                reference = "constant-mass Stark screen evaluated at comparator duration"
                if name.startswith("R_"):
                    screen = screens["R"][str(p["mission_burn_Myr"])][
                        "alpha_cen" if name == "R_alpha_cen" else "configured"]
                    undamped, g3 = screen["delta_e"], screen["g3_delta_e"]
                    reference = "04_planets.json, eccentricity_baseline.R, mission burn"
                metrics.update(comparisons(metrics, undamped, g3, slope, limit))
                metrics["stark_reference"] = reference
            runs[name] = metrics

        render(control, primary["R_polar"], primary["R_alpha_cen"], primary["C_polar"], limit)
        elapsed = time.monotonic() - start
        output = {
            "model": "Newtonian solar-system point masses with fixed solar GM and fixed thrust",
            "integrator": "REBOUND WHFast (Jacobi, corrector 11)",
            "rebound_version": rebound.__version__,
            "planet_order": list(ELEMENTS),
            "initial_elements_source": ELEMENTS_SOURCE,
            "planetary_gm_source": MASSES_SOURCE,
            "primary_step_days": 4, "comparison_step_days": 8,
            "nominal_sampling_interval_yr": sample_yr,
            "earth_max_delta_e_requirement": limit, "mission_burn_yr": mission_yr,
            "solar_gm_m3_s2": GM_SUN,
            "earth_definition": "Earth-Moon barycentre",
            "retention_definition": "sampled bound heliocentric osculating orbit; radial overlap is a crossing proxy",
            "acceleration_scaling_used": False,
            "case_C_mission_reference": screens["C"][str(p["mission_burn_Myr"])]["configured"],
            "runtime_s_before_json": elapsed,
            "binding_planet_definition": "planet with largest sampled eccentricity-vector difference; null for control",
            "runs": runs,
        }
    diagnostic = short_diagnostics(configurations["R_polar"][0], polar_latitude)
    output.update(
        R_polar_Neptune_cross_check=diagnostic,
        earth_scalar_reference="Absolute eccentricity magnitude difference vs unforced control at matching epochs",
        configured_polar_latitude_deg=polar_latitude,
        alpha_cen_latitude_deg=p["alpha_cen_latitude_deg"],
        reused_long_integrations=reuse,
        verdict="CONFIRMS" if runs["R_polar"]["sim_over_requirement"] < 1 else "BREAKS",
    )
    render_diagnostics(diagnostic)
    save_json("nbody", output)
    print(f"WHFast 4 d and 8 d · true acceleration · R/control {mission_yr / 1e6:g} Myr · C {c_years / 1e6:g} Myr")
    for name in ("R_polar", "R_alpha_cen", "C_polar"):
        result = runs[name]
        print(f"{name}: peak |Δe|={result['earth_max_abs_delta_e']:.6g}; "
              f"sim/Stark={result['sim_over_stark_undamped']:.3g}; "
              f"sim/g3={result['sim_over_stark_g3']:.3g}; {result['verdict']}")
    print(f"Neptune peak xy N-body/secular over 20 kyr = {diagnostic['nbody_over_secular']:.4g}.")
    print(f"20 kyr cadence comparison written in {time.monotonic() - start:.1f} s; "
          f"long integrations reused={reuse}.")


if __name__ == "__main__":
    main()
