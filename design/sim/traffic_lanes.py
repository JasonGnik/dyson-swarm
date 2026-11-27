"""Radially separated, phase-locked heliocentric rings and their limits."""

import argparse
import math

import numpy as np
from scipy.integrate import quad
from scipy.special import log_ndtr

if __package__:
    from .mirror_dynamics import YEAR_S, encounters, initial_swarm, propagate
    from .simcommon import OUT, load_calc, load_params, save_json
else:
    from mirror_dynamics import YEAR_S, encounters, initial_swarm, propagate
    from simcommon import OUT, load_calc, load_params, save_json


# JPL J2000 approximate elements and DE440 gravitational parameters.
JPL_ELEMENTS = "https://ssd.jpl.nasa.gov/planets/approx_pos.html"
JPL_GM = "https://ssd.jpl.nasa.gov/astro_par.html"
PLANETS = {
    "Mercury": (0.38709927, 0.20563593, 22031.868551),
    "Venus": (0.72333566, 0.00677672, 324858.592000),
    "Earth-Moon": (1.00000261, 0.01671123, 398600.435507 + 4902.800118),
    "Mars": (1.52371034, 0.09339410, 42828.375816),
    "Jupiter": (5.20288700, 0.04838624, 126712764.100000),
    "Saturn": (9.53667594, 0.05386179, 37940584.841800),
    "Uranus": (19.18916464, 0.04725744, 5794556.400000),
    "Neptune": (30.06992276, 0.00859048, 6836527.100580),
}
SECULAR_PLANETS = ("Venus", "Earth-Moon", "Jupiter")
BANDS_AU = ((0.23, 0.30), (0.48, 0.68))
ACTIVE = 0.90
CADENCE_S = 60
BRIDGE_M = 5


def kinetic_rate(density, relative_speed, side):
    return density * relative_speed * (2 * np.pi * side**2) * YEAR_S


def random_annulus(params, beta, side):
    """Repeat S2's randomized orbits and swept-volume experiment at Case R area."""
    constants = params["constants"]
    radius = params["lifting_mirror"]["radius_AU"] * constants["AU_m"]
    time_unit = np.sqrt(radius**3 / constants["GM_sun_m3_s2"])
    full_count = load_calc("03_cases", version="v2")["cases"]["R"]["mirror_area"] / side**2
    rng = np.random.default_rng(73102)
    initial = initial_swarm(rng, 1600, beta)
    states, _ = propagate(initial, np.linspace(0, 5 * YEAR_S / time_unit, 241), beta)
    result = encounters(rng, states[::10], radius, radius / time_unit, full_count, side)
    result["kinetic_from_moments_per_year"] = kinetic_rate(
        result["mean_local_number_density_m^-3"], result["mean_local_relative_speed_m_s"], side
    )
    return result


def walker_pair(radius, mean_motion, inclination, raan, phase):
    """Exact two-slot screen for equal circular Walker orbits.

    raan and phase are pairs of ascending-node longitudes and initial arguments
    of latitude. Return minimum distance and passage times at the same mutual
    node, repeated at the opposite node half a period later.
    """
    node = np.asarray(raan)
    p = np.column_stack((np.cos(node), np.sin(node), np.zeros(2)))
    q = np.column_stack((-np.sin(node) * np.cos(inclination),
                         np.cos(node) * np.cos(inclination),
                         np.full(2, np.sin(inclination))))
    poles = np.cross(p, q)
    mutual_node = np.cross(*poles)
    length = np.linalg.norm(mutual_node)
    pole_dot = np.clip(poles[0] @ poles[1], -1., 1.)
    if length < 1e-14:
        if pole_dot > 0:
            vectors = np.cos(phase)[:, None] * p + np.sin(phase)[:, None] * q
            return radius * np.linalg.norm(vectors[1] - vectors[0]), None
        return 0., None  # Counter-rotating coplanar slots meet twice per orbit.
    mutual_node /= length
    node_argument = np.arctan2(q @ mutual_node, p @ mutual_node)
    offsets = np.asarray(phase) - node_argument
    delta = (offsets[1] - offsets[0] + np.pi) % (2 * np.pi) - np.pi
    separation = 2 * radius * np.sqrt((1 + pole_dot) / 2) * abs(np.sin(delta / 2))
    return separation, (-offsets % (2 * np.pi)) / mean_motion


def laplace_coefficient(alpha, order=1):
    integrand = lambda angle: np.cos(order * angle) / (1 + alpha**2 - 2 * alpha * np.cos(angle))**1.5
    return 2 / np.pi * quad(integrand, 0, np.pi, epsabs=1e-11)[0]


def free_precession(radius, mu, planet_radius, planet_gm):
    """Positive apsidal and negative nodal free rate, in rad/s with SI inputs."""
    alpha = min(radius, planet_radius) / max(radius, planet_radius)
    alpha_bar = alpha if radius < planet_radius else 1
    return np.sqrt(mu / radius**3) * (planet_gm / mu) * alpha * alpha_bar * laplace_coefficient(alpha) / 4


def secular_screen(au, mu, pitch):
    arcsec_per_year = YEAR_S * 180 / np.pi * 3600
    grid = np.array([0.396, 0.4, 0.404])
    by_planet = {}
    eccentricity_forcing = {}
    for name in SECULAR_PLANETS:
        a, e, gm = PLANETS[name]
        by_planet[name] = [free_precession(r * au, mu, a * au, gm * 1e9) * arcsec_per_year
                           for r in grid]
        alpha = 0.4 / a
        eccentricity_forcing[name] = (by_planet[name][1] / arcsec_per_year * YEAR_S * e
                                      * laplace_coefficient(alpha, 2) / laplace_coefficient(alpha))
    total = np.sum(list(by_planet.values()), axis=0)
    adjacent = sum(
        free_precession(0.4 * au + pitch / 2, mu, PLANETS[name][0] * au, PLANETS[name][2] * 1e9)
        - free_precession(0.4 * au - pitch / 2, mu, PLANETS[name][0] * au, PLANETS[name][2] * 1e9)
        for name in SECULAR_PLANETS
    )
    return {
        "radii_AU": grid.tolist(),
        "apsidal_by_planet_arcsec_per_year": by_planet,
        "apsidal_total_arcsec_per_year": total.tolist(),
        "nodal_total_arcsec_per_year": (-total).tolist(),
        "apsidal_differential_across_annulus_arcsec_per_year": total[-1] - total[0],
        "nodal_differential_across_annulus_arcsec_per_year": total[0] - total[-1],
        "apsidal_differential_one_pitch_arcsec_per_year": adjacent * arcsec_per_year,
        "nodal_differential_one_pitch_arcsec_per_year": -adjacent * arcsec_per_year,
        "linear_secular_da_AU_per_year": 0.,
        "initial_eccentricity_vector_forcing_by_planet_per_year_at_0p4_AU": eccentricity_forcing,
        "phase_aligned_initial_ae_growth_upper_m_per_year_at_0p4_AU": 0.4 * au * sum(eccentricity_forcing.values()),
    }


def feather_outage(radius, gm, beta, seconds):
    """Osculating radial envelope after a fully edge-on interval."""
    time_unit = np.sqrt(radius**3 / gm)
    initial = np.array([[1., 0., 0., 0., np.sqrt(1 - beta), 0.]])
    feathered, _ = propagate(initial, [0, seconds / time_unit], 0.)
    position, velocity = feathered[-1, 0, :3], feathered[-1, 0, 3:]
    mu = 1 - beta
    distance = np.linalg.norm(position)
    angular_momentum = np.cross(position, velocity)
    semimajor = 1 / (2 / distance - velocity @ velocity / mu)
    eccentricity = np.linalg.norm(np.cross(velocity, angular_momentum) / mu - position / distance)
    inward = radius * (1 - semimajor * (1 - eccentricity))
    outward = radius * (semimajor * (1 + eccentricity) - 1)
    return {
        "semimajor_shift_m": (semimajor - 1) * radius,
        "inward_excursion_m": inward, "outward_excursion_m": outward,
        "max_radial_excursion_m": max(inward, outward),
        "radial_speed_at_restart_m_s": abs(position @ velocity) / distance * radius / time_unit,
    }


def coverage(bands, au, side, pitch, along_pitch=None):
    """Sum exact discrete slot capacity in chunks without materializing a swarm."""
    if along_pitch is None:
        along_pitch = pitch
    half_width, half_height = ACTIVE * side / 2, side / 2
    log_clear = 0.
    sum_p = sum_p2 = twice_clear = 0.
    count = rings = 0
    rows = []
    for start, stop in bands:
        ring_count = math.floor((stop - start) * au / pitch)
        slots_in_band = 0
        start_log_clear = log_clear
        for first in range(0, ring_count, 250_000):
            index = np.arange(first, min(first + 250_000, ring_count))
            radii = start * au + (index + 0.5) * pitch
            # The arcsin form guarantees a center-to-center chord of at least pitch.
            slots = np.floor(np.pi / np.arcsin(along_pitch / (2 * radii))).astype(np.int64)
            p = slots * np.arctan(
                half_width * half_height / (radii * np.sqrt(radii**2 + half_width**2 + half_height**2))
            ) / np.pi
            log_steps = np.log1p(-p)
            log_inner = log_clear + np.r_[0., np.cumsum(log_steps[:-1])]
            twice_clear += np.sum(p * np.exp(2 * log_inner))
            log_clear += np.sum(log_steps)
            sum_p += p.sum()
            sum_p2 += np.sum(p**2)
            slots_in_band += int(slots.sum())
        rings += ring_count
        count += slots_in_band
        rows.append({"bounds_AU": [start, stop], "rings": ring_count, "elements": slots_in_band,
                     "isolated_unique_fraction": -np.expm1(log_clear - start_log_clear)})
    unique = -np.expm1(log_clear)
    return {
        "bands": rows, "rings": rings, "elements": count,
        "summed_aperture_fraction": sum_p, "unique_intercept_fraction": unique,
        "isolated_aperture_lost_to_incident_shadows_fraction": 1 - unique / sum_p if sum_p else 0.,
        "outermost_radial_path_blocking_fraction": unique,
        "retrace_additional_return_loss_fraction": 0.,
        "independent_return_blocking_given_illumination_fraction": 1 - twice_clear / unique if unique else 0.,
        "independent_return_delivered_fraction_before_reflectivity": twice_clear,
        "log10_probability_intercept_below_10pct_upper": (
            -2 * max(unique - 0.10, 0.)**2 / (sum_p2 * np.log(10)) if sum_p2 else 0.
        ),
    }


def close_approach_bound(count, pitch, side, sigma, extra_excursion=0.):
    """All-pair union bound under the specified continuous tracking envelope."""
    margin = (pitch - np.sqrt(2) * side) / 2 - BRIDGE_M - extra_excursion
    x = max(0., margin / sigma)
    log_tail = 0. if x == 0 else np.logaddexp(
        np.log(2) + log_ndtr(-x), np.log(np.sqrt(2 / np.pi) * x) - x**2 / 2
    )
    log_budget = np.log(2 * (count - 1) * np.ceil(YEAR_S / CADENCE_S))
    return (log_budget + log_tail) / np.log(10)


def mutual_gravity_bound(mass, min_radius, max_radius, pitch, ring_count, gravity):
    """Bound Newtonian sum with chord/lattice bounds, including the same ring."""
    # At most one ring on each side in each radial pitch interval. Within one
    # ring, bound the sum by two peaks plus the integral of the inverse square.
    chord_factor = np.sqrt(2 * min_radius / max_radius) / np.pi
    harmonic_bound = 1 + np.log(ring_count)
    inverse_square = np.pi**2 / 3 + 2 * (np.pi**2 / 3 + np.pi * harmonic_bound / chord_factor)
    return gravity * mass / pitch**2 * inverse_square


def planet_tides(radius, au):
    acceleration = {}
    for name, (a, e, gm) in PLANETS.items():
        peri, apo = a * au * (1 - e), a * au * (1 + e)
        gap = max(peri - radius, radius - apo)
        if gap <= 0:
            raise ValueError(f"Radius intersects {name}'s radial range")
        direct_indirect = 1 / gap**2 + 1 / peri**2
        # For an exterior planet also use the tidal tensor norm bound along
        # the path from the Sun to the element.
        inverse_square = min(direct_indirect, 2 * radius / gap**3) if radius < peri else direct_indirect
        acceleration[name] = gm * 1e9 * inverse_square
    return acceleration


def stationkeeping(params, beta_full, pitch, side, loading, ring_count, sigma):
    constants = params["constants"]
    au, gm, speed_of_light = (constants[key] for key in ("AU_m", "GM_sun_m3_s2", "c_m_s"))
    lo, hi = BANDS_AU[0][0] * au, BANDS_AU[-1][-1] * au
    beta = ACTIVE * beta_full
    mutual = mutual_gravity_bound(loading * side**2, lo, hi, pitch,
                                  ring_count, constants["G_m3_kg_s2"])
    rows = []
    for edge in [edge for band in BANDS_AU for edge in band]:
        radius = edge * au
        gravity = gm / radius**2
        speed = np.sqrt((1 - beta) * gm / radius)
        tides = planet_tides(radius, au)
        # Explicit engineering allowances, separate from the Newtonian bounds.
        velocity_light_allowance = 2 * beta * gravity * speed / speed_of_light
        residual_srp = 0.01 * beta * gravity
        environmental = sum(tides.values()) + mutual + velocity_light_allowance
        rows.append({
            "radius_AU": edge, "planet_tide_bound_by_planet_m_s2": tides,
            "velocity_dependent_light_allowance_m_s2": velocity_light_allowance,
            "one_percent_residual_srp_m_s2": residual_srp,
            "environmental_delta_v_per_year_m_s": YEAR_S * environmental,
            "with_residual_srp_delta_v_per_year_m_s": YEAR_S * (environmental + residual_srp),
            "full_dark_hold_acceleration_m_s2": beta * gravity + environmental,
            "unshadowed_outward_srp_reserve_m_s2": (beta_full - beta) * gravity,
            "illuminated_trim_tilt_rad_screen": environmental / (beta * gravity),
            "along_track_sigma_time_equivalent_s": sigma / speed,
        })
    # Inward acceleration for 10 s, then immediately brake at full SRP.
    outage_s = 10.
    inward_accel = beta * gm / lo**2
    outward_accel = (beta_full - beta) * gm / lo**2
    turnaround = (inward_accel + inward_accel**2 / outward_accel) * outage_s**2 / 2
    # The planet terms are monotone within each band, as are the light allowances.
    # Sum their individual maxima to bound the budget over both complete bands.
    tides_peak = sum(max(row["planet_tide_bound_by_planet_m_s2"][name] for row in rows)
                     for name in PLANETS)
    budget_bound = tides_peak + mutual + max(row["velocity_dependent_light_allowance_m_s2"] for row in rows)
    return {"sampled_band_edges": rows, "mutual_gravity_bound_m_s2": mutual,
            "mutual_gravity_delta_v_bound_per_year_m_s": mutual * YEAR_S,
            "all_bands_environmental_delta_v_upper_m_s_per_year": budget_bound * YEAR_S,
            "all_bands_with_residual_srp_delta_v_upper_m_s_per_year": YEAR_S * (
                budget_bound + max(row["one_percent_residual_srp_m_s2"] for row in rows)),
            "fast_outage_handover_s": outage_s,
            "fast_outage_turnaround_excursion_m": turnaround,
            "fast_outage_braking_time_s": inward_accel * outage_s / outward_accel}


def plot_results(result, times, excursions):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    optical = result["organised"]
    secular = result["secular_screen"]
    budget = result["stationkeeping"]["sampled_band_edges"]
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.5), layout="constrained")
    ax = axes[0, 0]
    labels = ["Narrow annulus", "Split bands", "Split bands\nwith passive outage guard"]
    cases = [result["narrow_annulus"], optical, result["passive_outage_spacing"]["capacity"]]
    ax.barh(labels, [100 * case["unique_intercept_fraction"] for case in cases], color="#287988")
    ax.axvline(10, color="#ae4b35", linestyle="--", label="10% target")
    ax.set(xlabel="Unique point-source interception (%)", title="Interception at full occupancy")
    ax.legend(loc="lower right")

    ax = axes[0, 1]
    ax.loglog(times / 60, excursions / 1000, color="#287988", label="Free radial excursion at 0.4 AU")
    ax.axhline(result["inputs"]["pitch_m"] / 1000, color="#ae4b35", linestyle="--", label="Nominal radial pitch")
    ax.set(xlabel="Edge-on duration (minutes)", ylabel="Excursion after restart (km)", title="Uncorrected attitude outage")
    ax.legend()

    ax = axes[1, 0]
    for name, rates in secular["apsidal_by_planet_arcsec_per_year"].items():
        ax.plot(secular["radii_AU"], rates, "o-", label=name)
    ax.set(xlabel="Radius (AU)", ylabel="Free apsidal rate (arcsec/yr)", title="Linear secular screening")
    ax.legend()

    ax = axes[1, 1]
    positions = np.arange(len(budget))
    ax.bar(positions - 0.18, [row["environmental_delta_v_per_year_m_s"] for row in budget],
           width=0.36, label="Gravity + velocity/light allowance", color="#287988")
    ax.bar(positions + 0.18, [row["with_residual_srp_delta_v_per_year_m_s"] for row in budget],
           width=0.36, label="With 1% residual SRP", color="#ae4b35")
    ax.set_xticks(positions, [f"{row['radius_AU']:.2f}" for row in budget])
    ax.set(xlabel="Band edge (AU)", ylabel="Equivalent Δv (m/s per year)", yscale="log",
           title="Continuous cancellation budget")
    ax.legend()
    fig.savefig(OUT / "traffic_lanes.png", dpi=150)
    plt.close(fig)


def main():
    params = load_params(version="v2")
    constants, mirror = params["constants"], params["lifting_mirror"]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side-m", type=float, default=mirror["side_m"])
    parser.add_argument("--areal-density-kg-m2", type=float, default=mirror["areal_density_g_m2"] / 1000)
    parser.add_argument("--sigma-m", type=float, default=5.)
    parser.add_argument("--pitch-factor", type=float, default=1.6)
    parser.add_argument("--no-write", action="store_true")
    args = parser.parse_args()
    side, loading, sigma = args.side_m, args.areal_density_kg_m2, args.sigma_m
    if min(side, loading, sigma) <= 0 or args.pitch_factor <= np.sqrt(2):
        parser.error("Positive side, loading and sigma required, with pitch factor above sqrt(2)")
    pitch = args.pitch_factor * side
    au, gm, c = (constants[key] for key in ("AU_m", "GM_sun_m3_s2", "c_m_s"))
    if pitch >= min(stop - start for start, stop in BANDS_AU) * au:
        parser.error("Pitch must fit inside each radial band")
    beta_full = constants["L_sun_W"] * (1 + mirror["reflectivity"]) / (4 * np.pi * c * gm * loading)
    if beta_full >= 1:
        parser.error("The baseline comparison requires a bound fully illuminated orbit (beta < 1)")
    beta = ACTIVE * beta_full
    radius = mirror["radius_AU"] * au
    narrow = coverage(((0.396, 0.404),), au, side, pitch)
    organised = coverage(BANDS_AU, au, side, pitch)
    organised["mass_kg"] = organised["elements"] * loading * side**2
    organised["mass_in_mercury_masses"] = organised["mass_kg"] / constants["M_mercury_kg"]
    organised["nominal_geometric_crossings"] = 0
    budget = stationkeeping(params, beta_full, pitch, side, loading, organised["rings"], sigma)
    organised["nominal_log10_close_pair_intervals_per_element_year_upper"] = close_approach_bound(
        organised["elements"], pitch, side, sigma
    )
    organised["fast_recovery_log10_close_pair_intervals_per_element_year_upper"] = close_approach_bound(
        organised["elements"], pitch, side, sigma, budget["fast_outage_turnaround_excursion_m"]
    )
    outage_radii = [edge for band in BANDS_AU for edge in band]
    outages = {str(edge): feather_outage(edge * au, gm, beta, 86400) for edge in outage_radii}
    max_in = max(case["inward_excursion_m"] for case in outages.values())
    max_out = max(case["outward_excursion_m"] for case in outages.values())
    spaced_pitch = max(pitch, max_in + max_out + np.sqrt(2) * side + 2 * (BRIDGE_M + 10 * sigma))
    result = {
        "inputs": {
            "element_side_m": side, "areal_density_kg_m2": loading, "pitch_m": pitch,
            "reflectivity": mirror["reflectivity"], "optically_active_fraction": ACTIVE,
            "beta_full_aperture": beta_full, "beta_design_setpoint": beta,
            "one_axis_slot_sigma_m": sigma, "interval_s": CADENCE_S, "between_sample_bridge_m": BRIDGE_M,
            "close_distance_m": np.sqrt(2) * side,
            "planet_data_sources": [JPL_ELEMENTS, JPL_GM],
        },
        "organised": organised,
        "narrow_annulus": narrow,
        "one_day_edge_on_at_0p4_AU_full_aperture": feather_outage(radius, gm, beta_full, 86400),
        "one_day_edge_on_at_0p4_AU_design_setpoint": feather_outage(radius, gm, beta, 86400),
        "passive_outage_spacing": {
            "scope": "inter-ring radial clearance only",
            "conservative_edge_sampled_guard_pitch_m": spaced_pitch,
            "one_day_excursions_by_band_edge_AU": outages,
            "capacity": coverage(BANDS_AU, au, side, spaced_pitch, along_pitch=pitch),
        },
        "secular_screen": secular_screen(au, gm * (1 - beta), pitch),
        "stationkeeping": budget,
        "random_annulus_control": random_annulus(params, beta_full, side),
    }
    if not args.no_write:
        times = np.geomspace(10, 86400, 45)
        excursions = np.array([feather_outage(radius, gm, beta, t)["max_radial_excursion_m"] for t in times])
        save_json("traffic_lanes", result)
        plot_results(result, times, excursions)

    random_rate = result["random_annulus_control"]["sphere_simulated_rate_per_mirror_year"]
    outage = result["one_day_edge_on_at_0p4_AU_full_aperture"]
    rate_log = organised["nominal_log10_close_pair_intervals_per_element_year_upper"]
    print(f"Randomized control: {random_rate:.2f} close passes per element-year.")
    print(f"Split-band layout: {organised['rings']:,} rings, {organised['elements']:,} elements, zero nominal crossings.")
    print(f"Unique point-source interception: {100 * organised['unique_intercept_fraction']:.3f}%.")
    print(f"Tracking model: log10 close-pair interval rate upper bound {rate_log:.1f} per element-year.")
    print(f"One-day feathering at 0.4 AU: {outage['max_radial_excursion_m'] / 1000:,.0f} km radial excursion.")
    print("Optical coverage is conditional on continuous station-keeping and rapid fault recovery.")


if __name__ == "__main__":
    main()
