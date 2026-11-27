"""V3 orbital and throughput checks with versioned calculation inputs."""
import argparse

import planets8 as p

import matplotlib.pyplot as plt
import numpy as np

import mission_profile as mp
import nbody
from simcommon import OUT, load_calc, load_params, save_json

ll = p.ll
E_LIMIT = .01
CADENCE_MYR = .0015
G8_NODES = 25
STEP_DAYS = 8


def status(ratio, margin):
    if ratio <= margin:
        return "PASS"
    return "WARN" if ratio <= 1 else "FAIL"


def bound_between_samples(history, scale, system, free, sampled):
    """Bound temporal interpolation error using the curvature of the difference."""
    _, basis, inverse = free
    control_modes = abs(inverse @ ll.INITIAL)
    control_squared = system @ system
    coefficients = np.zeros_like(system)
    offsets = np.zeros(16)
    for _, _, axis in history:
        ax, ay, az = axis * scale
        zero = np.zeros_like(ll.D)
        coupling = -ll.D * az
        forced_system = system + np.block([[zero, coupling], [coupling, zero]])
        forced_squared = forced_system @ forced_system
        drive = 1j * np.r_[ll.K * (ax + 1j * ay), np.zeros(8)]
        # On each leg, delta'' = -A_f^2 delta + (A_c^2 - A_f^2) control + i A_f drive.
        curvature_offset = (abs((control_squared - forced_squared) @ basis) @ control_modes
                            + abs(forced_system @ drive))
        factor = CADENCE_MYR**2 / 8
        coefficients = np.maximum(coefficients, factor * abs(forced_squared))
        offsets = np.maximum(offsets, factor * curvature_offset)
    # The coefficient matrix has row sums below one, so the inverse is nonnegative.
    assert coefficients.sum(axis=1).max() < 1
    return np.linalg.solve(np.eye(16) - coefficients, sampled + offsets)


def secular_screen(history, acceleration, burn, margin, *, reverse=True):
    """Sample both frequency models across the g8 band on a Lobatto grid."""
    times = np.concatenate([
        np.linspace(lo, hi, int(np.ceil((hi - lo) / CADENCE_MYR)) + 1)
        for lo, hi, _ in history
    ])
    during_burn = times <= burn
    peaks = np.zeros(16)
    earth = 0.
    for _, _, _, system, free in mp.frequency_cases(G8_NODES, chebyshev=True):
        control = mp.propagate(times[during_burn], ll.INITIAL, free)[:, nbody.EARTH].copy()
        control_scalar = abs(control)
        for sign in ((1, -1) if reverse else (1,)):
            directed = [(lo, hi, sign * axis) for lo, hi, axis in history]
            scale = acceleration / ll.UNIT
            delta, _, _ = mp.response(directed, scale, system, free, cadence=CADENCE_MYR,
                                       trace=True, bounded=False)
            peaks = np.maximum(peaks, bound_between_samples(
                directed, scale, system, free, abs(delta).max(axis=0)))
            forced = control + delta[during_burn, nbody.EARTH]
            earth = max(earth, abs(abs(forced) - control_scalar).max())
    e = peaks[:8] / E_LIMIT
    tilt = np.rad2deg(peaks[8:])
    ratios = np.r_[e, tilt / p.PLANE_LIMIT_DEG]
    binding = ratios.argmax()
    return dict(peak_ratio=e.max(), tilt_deg=tilt.max(), planet=ll.NAMES[binding % 8],
                binding_metric="delta_e" if binding < 8 else "plane_tilt",
                status=status(ratios[binding], margin), earth_max_abs_delta_e=earth,
                earth_scalar_status="PASS" if earth <= E_LIMIT else "FAIL",
                acceleration_m_s2=acceleration, burn_Myr=burn, end_Myr=history[-1][1])


def matched_rebound(acceleration, years):
    """Return fixed-step times and osculating eccentricity vectors for each twin."""
    dt = STEP_DAYS / 365.25
    last = int(np.ceil(years / dt))
    stride = round(100 / dt)
    samples = np.r_[np.arange(0, last, stride), last]
    control = nbody.make_sim(step_days=STEP_DAYS)
    forced = nbody.make_sim(acceleration, step_days=STEP_DAYS)
    control_vectors = np.empty((len(samples), 8, 3))
    forced_vectors = np.empty_like(control_vectors)
    for sim, vectors in ((control, control_vectors), (forced, forced_vectors)):
        vectors[0] = p.orbital_vectors(sim)[0]
        for i, count in enumerate(np.diff(samples), start=1):
            sim.steps(int(count))
            sim.synchronize()
            vectors[i] = p.orbital_vectors(sim)[0]
    return samples * dt, forced_vectors, control_vectors


def direct_check(acceleration, axis, years):
    command = acceleration * axis
    times, forced, control = matched_rebound(command, years)
    secular = p.secular_delta(times / 1e6, [0, times[-1] / 1e6], [command])[0][:, :8]
    direct = np.linalg.norm((forced - control)[:, :, :2], axis=2).max(axis=0)
    model = abs(secular).max(axis=0)
    ratios = direct / model
    scalar = abs(np.linalg.norm(forced[:, nbody.EARTH], axis=1)
                 - np.linalg.norm(control[:, nbody.EARTH], axis=1))
    return dict(years=times[-1], step_days=STEP_DAYS,
                neptune_ratio_nbody_over_secular=ratios[-1],
                max_abs_ratio_dev=abs(ratios - 1).max(),
                earth_max_abs_delta_e=scalar.max(),
                by_planet={name: dict(nbody_peak_delta_e_xy=a, secular_peak_delta_e_xy=b, ratio=r)
                           for name, a, b, r in zip(ll.NAMES, direct, model, ratios)})


def retention(acceleration, axis):
    mu = ll.GM * ll.YEAR**2 / ll.AU**3
    setup = p.rebound.Simulation()
    setup.G = mu
    setup.add(m=1.)
    for radius in (30, 50):
        for eccentricity, inclination in ((0., 0.), (.1, 10.), (.2, 25.)):
            for anomaly in (0., 90., 180.):
                setup.add(primary=setup.particles[0], a=radius / (1 + eccentricity),
                          e=eccentricity, inc=np.deg2rad(inclination), omega=np.deg2rad(35),
                          f=np.deg2rad(anomaly))
    states = np.array([[particle.xyz, particle.vxyz] for particle in list(setup.particles)[1:]])
    args = (0., 100e6, 0., mu, acceleration * axis * ll.YEAR**2 / ll.AU, 0., 1., 1., 0.)
    _, _, coarse = p.retention_orbits(states, 1., *args)
    _, mass, fine = p.retention_orbits(states, .5, *args)
    return {"30AU_bound": bool(np.all(fine[:9] > 0)), "50AU_bound": bool(np.all(fine[9:] > 0)),
            "min_binding_margin": fine.min(), "max_step_change_in_min_binding_margin": abs(fine - coarse).max(),
            "remaining_solar_mass_fraction": mass}


def oort_check(acceleration):
    forward = p.research_json("C_oort", "runs")
    rare = p.research_json("C_oort", "rare")
    steps = {r["acc"]: r for r in forward.values() if r["profile"] == "step"
             and r["direction"] == "polar" and r["acc"] > 0 and r["dt_yr"] == 2000}
    backward = {r["acc"]: r for r in rare.values()
                if r["direction"] == "polar" and r["acc"] > 0 and r["step"] == 2000}
    nodes = {
        "unbound_fraction": [dict(acceleration_m_s2=a, value=r["stats"]["32"]["escape"])
                             for a, r in sorted(steps.items())],
        "shower_ratio_q1": [p.direct_node(a, r, rare["0/polar/2000"], "1", a in backward)
                            for a, r in sorted((steps | backward).items())],
    }
    estimates = {}
    brackets = {}
    grid_edges = {}
    note = "C_oort polar step, 3 Myr thrust + 2 Myr coast. Interpolated in log acceleration."
    for key, grid in nodes.items():
        value, brackets[key] = p.interpolate_nodes(grid, acceleration)
        estimates[key] = p.round_to_two_sigfigs(value)
        bottom, top = grid[0]["acceleration_m_s2"], grid[-1]["acceleration_m_s2"]
        grid_edges[key] = [bottom, top]
        if value is None:
            position = "below" if acceleration < bottom else "above"
            note += f" S is {position} the sampled positive-acceleration grid for {key}."
    return dict(**estimates, note=note, brackets=brackets, grid_edges_m_s2=grid_edges)


def film_life_years(target_mass, finished_output):
    """Lifetime in Julian years at which replacement exactly uses the output."""
    return target_mass / finished_output / ll.YEAR


def film_check():
    build = load_calc("07_build")
    logistics = load_calc("05_logistics")
    energy = load_calc("06_energy")
    mass = logistics["cap_film_mass"]
    np.testing.assert_allclose(mass, build["cap_finished_mass"])
    joules_per_kg = energy["total_build_per_kg"]
    np.testing.assert_allclose(mass * joules_per_kg, energy["cap_build_energy"])
    np.testing.assert_allclose(mass * joules_per_kg / build["assumed_lifetime"],
                               energy["cap_replacement_electric_power"])
    required = {}
    details = {}
    for name in ("tight", "relaxed"):
        scenario = build["commissioning_sensitivity"][f"{name}_ore"]
        output = scenario["finished_output_cap"]
        target = scenario["availability_adjusted_target"]
        required[name] = film_life_years(target, output)
        details[name] = dict(bare_cap_life_yr=film_life_years(mass, output),
                             finished_output_kg_s=output, availability_adjusted_cap_mass_kg=target,
                             replacement_power_at_threshold_W=output * joules_per_kg)
    return required, details


def plot(data):
    polar = data["S_polar"]
    rows = [*polar.values(), data["S_alpha_cen"], data["R_RF_polar"]]
    labels = [*(f"S {yr} Myr" for yr in polar), "S Alpha Cen", "R_RF 1 Myr"]
    fig, (screen, direct) = plt.subplots(1, 2, figsize=(12, 5), layout="constrained")
    x = np.arange(len(rows))
    screen.bar(x - .18, [r["peak_ratio"] for r in rows], .36, label="Eccentricity / 0.01")
    screen.bar(x + .18, [r["tilt_deg"] / p.PLANE_LIMIT_DEG for r in rows], .36,
               label="Tilt / 1°")
    screen.axhline(.7, color="0.25", linestyle="--", label="30% margin")
    screen.set(xticks=x, xticklabels=labels, yscale="log", ylabel="Fraction of orbital limit",
               title="Eight-planet secular screens")
    screen.tick_params(axis="x", rotation=25)
    screen.legend()
    comparison = data["nbody_S_polar"]
    rows = comparison["by_planet"]
    x = np.arange(len(rows))
    direct.bar(x - .18, [r["nbody_peak_delta_e_xy"] for r in rows.values()], .36, label="WHFast")
    direct.bar(x + .18, [r["secular_peak_delta_e_xy"] for r in rows.values()], .36, label="Secular")
    direct.set(xticks=x, xticklabels=list(rows), yscale="log", ylabel="Peak |Δe vector| in xy",
               title=f"S polar at {comparison['years']/1000:,.0f} kyr")
    direct.tick_params(axis="x", rotation=35)
    direct.legend()
    fig.savefig(OUT / "v3_planets.png", dpi=160)
    plt.close(fig)


def secular_checks(cases, design, axis):
    margin = design["allowed_fraction_of_project_orbital_limits"]
    acceleration = cases["S"]["acceleration"]
    alpha = design["alpha_cen"]
    trip = alpha["trips"]["benchmark"]
    alpha_duration = trip["push_brake_time"] / ll.MYR
    alpha_axis = np.array(trip["orbit_screen"]["pulses"][0]["direction_xyz"])
    midpoint = alpha_duration / 2
    rf = cases["R_RF"]
    rf_command = rf["energy_limited"]["polar_command"]["1"]
    data = dict(
        S_polar={str(duration): secular_screen([(0., duration, axis)], acceleration, duration, margin)
                 for duration in (1, 10, 100)},
        S_alpha_cen=secular_screen([(0., midpoint, alpha_axis), (midpoint, alpha_duration, -alpha_axis)],
                                  alpha["acceleration"], alpha_duration, margin, reverse=False),
        R_RF_polar=secular_screen([(0., 1., axis), (1., 4., np.zeros(3))],
                                  min(rf_command["acceleration"], rf_command["cap"]), 1., margin),
    )
    data["R_RF_polar"].update(energy_bound_acceleration_m_s2=rf["energy_limited"]["acceleration"],
                             supply_bound_acceleration_m_s2=rf["supply_limited"]["acceleration"],
                             cap_m_s2=rf_command["cap"])
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--years", type=int, default=3_000_000, help="Direct WHFast comparison window")
    args = parser.parse_args()
    if args.years <= 0:
        parser.error("--years must be positive")
    cases = load_calc("03_cases")["cases"]
    design = load_calc("04_planets")
    axis = ll.direction(load_params()["planets"]["thrust_latitude_deg"])
    acceleration = cases["S"]["acceleration"]
    shade = load_calc("01_mirrors")["earth_sunshade"]
    life, _ = film_check()
    data = secular_checks(cases, design, axis)
    data.update(
        nbody_S_polar=direct_check(acceleration, axis, args.years),
        oort_S=oort_check(acceleration),
        retention_S=retention(acceleration, axis),
        earth_brightening={key: shade[key] for key in ("earth_gain_uniform", "earth_gain_local_design",
                            "earth_cap_ir_over_bare", "unshaded_bolometric_ratio",
                            "net_flux_ratio", "max_residual_fraction", "blocking_fraction")},
        film_life_required_yr=life,
    )
    save_json("v3_checks", data)
    plot(data)
    comparison = data["nbody_S_polar"]
    print("S polar secular screens: " + ", ".join(
        f"{duration} Myr {row['status']}" for duration, row in data["S_polar"].items()))
    print(f"S Alpha Cen {data['S_alpha_cen']['status']}. R_RF polar {data['R_RF_polar']['status']}.")
    print(f"WHFast: {comparison['years']:,.0f} yr, Neptune ratio "
          f"{comparison['neptune_ratio_nbody_over_secular']:.3f}")
    print(f"Oort: q<1 AU ratio {data['oort_S']['shower_ratio_q1']}, "
          f"unbound fraction {data['oort_S']['unbound_fraction']}")
    print(f"Belt retention: 30 AU {data['retention_S']['30AU_bound']}, "
          f"50 AU {data['retention_S']['50AU_bound']}. Nominal bolometric residual {abs(shade['net_flux_ratio']-1):.3%}.")
    print(f"Film life: tight {life['tight']:.2f} yr and relaxed {life['relaxed']:.2f} yr")


if __name__ == "__main__":
    main()
