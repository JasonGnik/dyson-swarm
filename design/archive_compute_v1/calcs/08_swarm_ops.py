"""Swarm operations sizing and seeded point-source shading ensemble."""
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from common import P, Q_, phase_radius, read_output, save, ureg

C = P["constants"]
B = P["baseline"]
SUN_GM = Q_(C["GM_sun_m3_s2"], "m**3/s**2")
LIGHT = Q_(C["c_m_s"], "m/s")
LUMINOSITY = Q_(C["L_sun_W"], "W")
AU = Q_(C["AU_m"], "m")
RADIUS = B["orbit_radius_AU"] * AU
SIDE = Q_(B["collector_side_m"], "m")
AREA = SIDE**2
DENSITY = Q_(B["collector_areal_density_kg_m2"], "kg/m**2")
OPS = P["swarm_ops"]
PITCH = OPS["slot_pitch_sides"] * SIDE
LANE_PITCH = OPS["lane_pitch_sides"] * SIDE
KEEP_OUT = OPS["keep_out_sides"] * SIDE
POSITION_ERROR = OPS["position_error_sides_per_unit"] * SIDE
assert min(PITCH, LANE_PITCH) >= KEEP_OUT + 2 * POSITION_ERROR
YEAR = Q_(1, "julian_year")
MERCURY_GM = Q_(C["GM_mercury_m3_s2"], SUN_GM.units)
MERCURY_A = C["a_mercury_AU"] * AU
# JPL approximate elements and planetary mass parameters, linked in the note.
MERCURY_E = C["mercury_eccentricity"]
VENUS_A = 0.72333566 * AU
VENUS_GM = Q_(324858.592, "km**3/s**2").to(SUN_GM.units)
CANDIDATE = P["comparisons"]["interior_orbit_AU"] * AU
SHADING_SAMPLES = 100_000
RADIAL_BINS = 64
BAND_FRACTION = OPS["reference_band_fraction"]
N_PER_RELAY = 1024
REPORT = Q_(128, "byte")
REPORT_INTERVAL = Q_(60, "s")


def count(value):
    return Q_(value, ureg.dimensionless)


def solar_state(radius):
    """Absorbing, normally illuminated collector with zero thermal recoil."""
    gravity = (SUN_GM / radius**2).to("m/s**2")
    flux = LUMINOSITY / (4 * math.pi * radius**2)
    srp = (flux / (LIGHT * DENSITY)).to("m/s**2")
    beta = (srp / gravity).to("").magnitude
    speed = (SUN_GM * (1 - beta) / radius)**0.5
    period = (2 * math.pi * radius / speed).to("day")
    return gravity, flux, srp, beta, speed, period


def ring_inventory(radius, fraction):
    collectors = math.ceil((fraction * 4 * math.pi * radius**2 / AREA).to("").magnitude)
    inner = radius * (1 - BAND_FRACTION / 2)
    slots = math.floor(math.pi / math.asin((PITCH / (2 * inner)).m_as("")))
    full_rings, last_slots = divmod(collectors, slots)
    rings = full_rings + bool(last_slots)
    half_span = (rings - 1) * LANE_PITCH / 2
    return collectors, slots, full_rings, last_slots, rings, half_span


def laser_link(distance):
    """Far-field aperture budget with a lumped throughput and pointing factor."""
    aperture = Q_(0.10, "m")
    wavelength = Q_(1550, "nm").to("m")
    tx_power = Q_(1, "W")
    throughput = 0.1
    photons_per_bit = 1000
    photon_energy = ureg.planck_constant * LIGHT / wavelength
    gain_product = ((math.pi * aperture**2 / (4 * wavelength * distance)).to(""))**2
    received = (tx_power * throughput * gain_product).to("W")
    rate = ((received / photon_energy).to("1/s") / photons_per_bit) * ureg.bit
    return {
        "distance": distance.to("km"),
        "light_time": (distance / LIGHT).to("s"),
        "aperture_each_end": aperture,
        "wavelength": wavelength.to("nm"),
        "transmit_optical_power": tx_power,
        "lumped_throughput": count(throughput),
        "budget_photons_per_bit": count(photons_per_bit),
        "received_power": received,
        "photon_budget_ceiling": rate.to("Mbit/s"),
    }


def architecture(radius, fraction, efficiency):
    collectors, slots, _, _, rings, half_span = ring_inventory(radius, fraction)
    _, flux, _, _, speed, period = solar_state(radius)
    outer = radius * (1 + BAND_FRACTION / 2)
    inner = radius * (1 - BAND_FRACTION / 2)
    lane_count = 1 + math.floor(((outer - inner) / LANE_PITCH).to("").magnitude)
    volume = 4 * math.pi / 3 * (outer**3 - inner**3)
    # Randomized tangential headings in a uniform shell. Spherical envelopes
    # bound face-to-face sheet cross sections at a fixed relative velocity.
    relative_speed = 4 * speed / math.pi
    collision_radius = math.sqrt(2) * SIDE
    rates = {}
    for label, threshold in (("contact_envelope", collision_radius),
                             ("keep_out_conjunction", KEEP_OUT)):
        rate = (collectors - 1) / volume * math.pi * threshold**2 * relative_speed
        rates[label] = {
            "center_distance": threshold.to("km"),
            "per_collector_rate": rate.to("1/day"),
            "per_collector_probability_one_orbit": count(-math.expm1(-(rate * period).to("").magnitude)),
            "fleet_pair_rate": (rate * collectors / 2).to("1/s"),
            "mean_wait_per_collector": (1 / rate).to("hour"),
        }
    per_node = (REPORT / REPORT_INTERVAL).to("bit/s")
    groups = math.ceil(collectors / N_PER_RELAY)
    relays = groups * OPS["relays_per_group"]
    return {
        "nominal_aperture_fraction": count(fraction),
        "collectors": count(collectors), "slots_per_full_ring": count(slots),
        "rings": count(rings), "unique_lane_span_required": (2 * half_span).to("km"),
        "lanes_available_in_reference_band": count(lane_count),
        "max_nominal_aperture_fraction_using_unique_lanes": count(
            (lane_count * slots * AREA / (4 * math.pi * radius**2)).to("").magnitude),
        "min_peak_rings_per_lane_in_reference_band": count(math.ceil(rings / lane_count)),
        "inner_lane": (inner / AU) * ureg.astronomical_unit,
        "outer_lane": (outer / AU) * ureg.astronomical_unit,
        "same_slot_spacing": (2 * inner * math.sin(math.pi / slots)).to("km"),
        "redundant_control_mass_within_collector_allowance": Q_(collectors * OPS["redundant_control_kg_per_unit"], "kg"),
        "additional_relay_mass": Q_(relays * OPS["relay_kg"], "kg"),
        "permanent_control_losses": Q_(collectors * OPS["permanent_control_losses_per_unit_yr"], "1/yr"),
        "retirements_at_steady_inventory": Q_(collectors / P["collector"]["life_scenario_yr"], "1/yr"),
        "ideal_unshaded_electric_power": (collectors * flux * AREA * efficiency).to("W"),
        "kinetic_gas_randomized_shell": {"shell_width": (outer - inner).to("km"),
                                         "mean_relative_speed": relative_speed.to("km/s"), **rates},
        "comms": {
            "relay_groups": count(groups), "total_nodes_including_relays": count(collectors + relays),
            "collectors_per_relay_max": count(N_PER_RELAY),
            "per_collector_payload_rate": per_node,
            "full_group_payload_rate": (per_node * N_PER_RELAY).to("kbit/s"),
            "fleet_raw_payload_rate": (per_node * collectors).to("Gbit/s"),
        },
    }


def ring_ray_probability(radius, slots):
    # Exact solid angle of a Sun-facing square. Random isotropic plane and
    # uniform phase give nonoverlapping angular tiles within each ring.
    half_side = (SIDE / (2 * radius)).to("").magnitude
    solid_angle = 4 * np.arctan(half_side**2 / np.sqrt(1 + 2 * half_side**2))
    return slots * solid_angle / (4 * math.pi)


def sample_shading(radius, fraction, rng, lane_cap=None):
    """Draw ring hit counts for randomly rotated, independently phased rings.

    Each bin substitutes its mean lane radius for the member radii. The ray is
    fixed while the ring orientation and phase are integrated into a Bernoulli
    probability. Sum binomial draws to avoid materializing billions of sheets.
    """
    collectors, slots, full_rings, last_slots, rings, _ = ring_inventory(radius, fraction)
    inner = radius * (1 - BAND_FRACTION / 2)
    if lane_cap is not None:
        collectors = min(collectors, lane_cap * slots)
        full_rings, last_slots = divmod(collectors, slots)
        rings = full_rings + bool(last_slots)
        fraction = (collectors * AREA / (4 * math.pi * radius**2)).m_as("")
    spacing_proxy = LANE_PITCH if lane_cap is not None else radius * BAND_FRACTION / max(1, rings - 1)
    hits = np.zeros(SHADING_SAMPLES, dtype=int)
    log_clear = 0.0
    mean_hits = 0.0
    boundaries = np.linspace(0, full_rings, RADIAL_BINS + 1, dtype=int)
    for start, stop in zip(boundaries[:-1], boundaries[1:]):
        mean_radius = inner + ((start + stop - 1) / 2) * spacing_proxy
        probability = ring_ray_probability(mean_radius, slots)
        hits += rng.binomial(stop - start, probability, SHADING_SAMPLES)
        log_clear += (stop - start) * np.log1p(-probability)
        mean_hits += (stop - start) * probability
    probability = ring_ray_probability(inner + full_rings * spacing_proxy, last_slots)
    hits += rng.binomial(1, probability, SHADING_SAMPLES)
    log_clear += np.log1p(-probability)
    mean_hits += probability
    captured = np.mean(hits > 0)
    incident = hits.mean()
    # First hit absorbs the ray. Overlapping downstream hits represent lost
    # ideal aperture power. Capture and loss use an analytic mean check.
    return {
        "ray_samples": count(SHADING_SAMPLES), "seeded_configurations": count(SHADING_SAMPLES),
        "collectors": count(collectors),
        "nominal_aperture_fraction": count(fraction),
        "sampled_unshaded_optical_depth": count(incident),
        "sampled_captured_fraction": count(captured),
        "sampled_capture_standard_error": count(math.sqrt(captured * (1 - captured) / SHADING_SAMPLES)),
        "sampled_shading_loss": count(1 - captured / incident if incident else 0),
        "analytic_captured_fraction": count(-np.expm1(log_clear)),
        "analytic_shading_loss": count(1 + np.expm1(log_clear) / mean_hits),
    }


def planar_forcing(radius, planet_radius, gm):
    """Heliocentric differential acceleration over circular coplanar phase."""
    phase = np.linspace(0, 2 * math.pi, 32768, endpoint=False)
    x_planet = planet_radius * np.cos(phase)
    y_planet = planet_radius * np.sin(phase)
    separation = np.sqrt((x_planet - radius)**2 + y_planet**2)
    radial = gm * ((x_planet - radius) / separation**3 - x_planet / planet_radius**3)
    tangential = gm * (y_planet / separation**3 - y_planet / planet_radius**3)
    total = np.hypot(radial, tangential)
    return {
        "min_circular_separation": separation.min().to("km"),
        "peak_total_acceleration": total.max().to("m/s**2"),
        "peak_tangential_acceleration": np.abs(tangential).max().to("m/s**2"),
        "mean_total_acceleration": total.mean().to("m/s**2"),
        "force_cancellation_annualized": (total.mean() * YEAR).to("m/s"),
    }


def main():
    gravity, flux, srp, beta, speed, period = solar_state(RADIUS)
    perihelion = MERCURY_A * (1 - MERCURY_E)
    aphelion = MERCURY_A * (1 + MERCURY_E)
    hill_at_perihelion = perihelion * (MERCURY_GM / (3 * SUN_GM))**(1 / 3)
    collector = read_output("02_collector")["phases"]["phase2"]
    patch_area_fraction = (
        collector["vane_count"] * collector["vane_width"] * collector["vane_length"] / AREA
    ).m_as("")
    tilt = collector["vane_cant_for_torque"]
    tilt_rad = tilt.to("rad").magnitude
    patch_accel = 2 * srp * P["collector"]["vane_reflectivity"] * patch_area_fraction * math.cos(tilt_rad)**2
    radial_accel = collector["net_radial_acceleration"] * collector["mass"] / (AREA * DENSITY)
    hardware_beta = (radial_accel / gravity).m_as("")
    hardware_speed = (SUN_GM * (1 - hardware_beta) / RADIUS)**0.5
    delta_beta = 0.01 * hardware_beta
    fixed_radius_drift = hardware_speed * delta_beta / (2 * (1 - hardware_beta))
    node_angle = Q_(60, "degree")
    half_angle = node_angle.to("rad").magnitude / 2
    node_closing = 2 * speed * math.sin(half_angle)
    node_window = (KEEP_OUT / (speed * math.cos(half_angle))).to("s")
    outer_speed = solar_state(RADIUS + LANE_PITCH)[4]
    synodic = 2 * math.pi / abs(speed / RADIUS - outer_speed / (RADIUS + LANE_PITCH))
    flyby_speed = Q_(10, "km/s")
    flyby_distance = Q_(10_000, "km")

    mission = read_output("01_mission")
    phases = ("phase2", "phase3")
    fractions = [mission["phases"][phase]["nominal_aperture_fraction"] for phase in phases]
    efficiencies = mission["reference"]["aged_aperture_to_bus_efficiencies"]
    cases = {
        phase: architecture(phase_radius(phase), fraction, efficiencies[phase])
        for phase, fraction in zip(phases, fractions)
    }
    candidate_edge = CANDIDATE * (1 + BAND_FRACTION / 2)
    rng = np.random.default_rng(808)
    fractions_plot = np.geomspace(fractions[0], max(5.0, fractions[-1]), 24)
    shading = [sample_shading(RADIUS, fraction, rng) for fraction in fractions_plot]
    for label, fraction in zip(cases, fractions):
        case = cases[label]
        case["scenario_id"] = f"{label}_unique_radial_lanes"
        case["selected"] = label == "phase2"
        case["shading"] = sample_shading(phase_radius(label), fraction, rng,
                                         int(case["lanes_available_in_reference_band"].m_as("")))
        cases[label]["Lacki_orbit_over_nominal_fraction"] = (solar_state(phase_radius(label))[5] / fraction).to("year")
    fig, ax = plt.subplots(figsize=(8.2, 4.5), layout="constrained")
    ax.plot(fractions_plot, [v["analytic_captured_fraction"].magnitude * 100 for v in shading],
            color="#155d71", label="Captured sunlight (analytic check)")
    ax.scatter(fractions_plot, [v["sampled_captured_fraction"].magnitude * 100 for v in shading],
               facecolors="none", edgecolors="#155d71", s=25, label="Captured sunlight (seeded rays)")
    ax.plot(fractions_plot, [v["sampled_shading_loss"].magnitude * 100 for v in shading],
            color="#ae4a24", label="Ideal aperture power lost to shading")
    for fraction in fractions:
        ax.axvline(fraction, color="0.8", linewidth=1, zorder=0)
    ax.set(xscale="log", xlabel="Nominal aperture / sphere area",
           ylabel="Percent", title="Optical sensitivity with unconstrained lane pitch")
    ax.grid(axis="y", alpha=0.2)
    ax.legend(loc="upper left", frameon=False)
    out = Path(__file__).parent / "out"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "08_shading_or_collisions.png", dpi=160)
    plt.close(fig)

    earth = AU
    save("08_swarm_ops", {
        "radius": (RADIUS / AU) * ureg.astronomical_unit,
        "collector_side": SIDE.to("km"), "collector_mass": (AREA * DENSITY).to("kg"),
        "center_keep_out_all_pairs": KEEP_OUT, "position_error_per_unit": POSITION_ERROR,
        "slot_pitch_nominal": PITCH.to("km"), "lane_pitch": LANE_PITCH.to("km"),
        "radial_excursion_sum_budget_inside_keep_out": (LANE_PITCH - KEEP_OUT).to("km"),
        "period": period, "orbital_speed": speed.to("km/s"),
        "baseline_cases": cases,
        "candidate_radius": (CANDIDATE / AU) * ureg.astronomical_unit,
        "candidate_outer_edge_mercury_perihelion_clearance": (perihelion - candidate_edge).to("km"),
        "poisson_aperture_fraction_for_99_percent_interception": count(-math.log1p(-P["mercury"]["near_full_fraction"])),
        "same_radius_node_example": {
            "mutual_inclination": node_angle,
            "v_rel": node_closing.to("km/s"),
            "keep_out_arrival_time_offset_abs_minimum": node_window,
            "intersections_per_ring_pair": count(2),
            "best_minimum_arrival_offset_at_nominal_slot_pitch": (PITCH / (2 * speed)).to("s"),
            "best_minimum_center_clearance_at_nominal_slot_pitch": (PITCH / 2 * math.cos(half_angle)).to("km"),
            "min_slot_pitch_for_full_keep_out_at_example_angle": (2 * speed * node_window).to("km"),
            "one_lane_semimajor_axis_shift_impulse_first_order": (speed * LANE_PITCH / (2 * RADIUS)).to("m/s"),
            "one_lane_beta_change_at_fixed_speed_first_order": count(((1 - beta) * LANE_PITCH / RADIUS).to("").magnitude),
            "adjacent_lane_relative_period": synodic.to("year"),
        },
        "station_keeping": {
            "solar_flux": flux.to("W/m**2"),
            "hybrid_radial_acceleration": radial_accel, "hybrid_lightness_number": count(hardware_beta),
            "hybrid_circular_speed": hardware_speed.to("km/s"),
            "solar_gravity": gravity, "srp_absorbing": srp, "beta_absorbing": count(beta),
            "srp_perfect_specular_facing_sun": 2 * srp, "beta_perfect_specular": count(2 * beta),
            "assumed_fractional_beta_mismatch": count(0.01),
            "fixed_radius_circular_speed_mismatch": fixed_radius_drift.to("m/s"),
            "fixed_radius_phase_drift_per_day": (fixed_radius_drift * Q_(1, "day")).to("km"),
            "steerable_specular_area_fraction": count(patch_area_fraction), "patch_tilt": tilt,
            "patch_transverse_authority": (patch_accel * math.sin(tilt_rad)).to("m/s**2"),
            "patch_radial_acceleration_at_tilt": (patch_accel * math.cos(tilt_rad)).to("m/s**2"),
            "mercury_perihelion": (perihelion / AU) * ureg.astronomical_unit,
            "mercury_aphelion": (aphelion / AU) * ureg.astronomical_unit,
            "mercury_perihelion_hill_radius": hill_at_perihelion.to("km"),
            "mercury_flyby_impact_parameter": flyby_distance,
            "mercury_flyby_speed": flyby_speed,
            "mercury_flyby_peak_acceleration": (MERCURY_GM / flyby_distance**2).to("m/s**2"),
            "mercury_flyby_impulse": (2 * MERCURY_GM / (flyby_distance * flyby_speed)).to("m/s"),
            "mercury_circular_baseline_nonbounding": planar_forcing(RADIUS, MERCURY_A, MERCURY_GM),
            "venus_circular_baseline": planar_forcing(RADIUS, VENUS_A, VENUS_GM),
            "mercury_near_perihelion_candidate_outer_edge_circular_proxy":
                planar_forcing(candidate_edge, perihelion, MERCURY_GM),
            "venus_circular_candidate_outer_edge": planar_forcing(candidate_edge, VENUS_A, VENUS_GM),
        },
        "links": {
            "neighbor": {"distance": PITCH.to("km"), "light_time": (PITCH / LIGHT).to("us")},
            "collector_to_relay_range_proxy": laser_link(PITCH * N_PER_RELAY / 2),
            "trunk_range_proxy": laser_link(Q_(100_000, "km")),
            "swarm_diameter_light_time": (2 * RADIUS / LIGHT).to("s"),
            "earth_min_geometric_light_time": ((earth - RADIUS) / LIGHT).to("min"),
            "earth_max_geometric_light_time": ((earth + RADIUS) / LIGHT).to("min"),
        },
        "shading_sweep": shading,
    })


if __name__ == "__main__":
    main()
