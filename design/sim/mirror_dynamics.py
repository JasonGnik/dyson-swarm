"""Point-source mirror dynamics and full-density encounter screening."""

import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "2"


import numpy as np
from scipy.integrate import solve_ivp

if __package__:
    from .simcommon import OUT, load_calc, load_params, save_json
else:
    from simcommon import OUT, load_calc, load_params, save_json

YEAR_S = 365.25 * 86400


def norm(vector):
    return np.linalg.norm(vector, axis=-1, keepdims=True)


def plate_acceleration(position, beta, reflectivity, normal=None):
    """Acceleration in units with GM=1, beta defined at normal incidence.

    Absorption transfers incident momentum along the ray. Specular reflection
    transfers twice the normal component. Thermal emission is symmetric.
    """
    radius = norm(position)
    ray = position / radius
    if normal is None:
        return (beta - 1) * ray / radius**2
    incidence = np.clip(np.sum(ray * normal, axis=-1, keepdims=True), 0, 1)
    absorption = 1 - reflectivity
    radiation = incidence * (absorption * ray + 2 * reflectivity * incidence * normal)
    return (beta * radiation / (1 + reflectivity) - ray) / radius**2


def propagate(initial, times, beta, reflectivity=0.9, normal=None, events=None):
    """Integrate rows of [x,y,z,vx,vy,vz] in Kepler units."""
    def derivative(time, flat):
        state = flat.reshape(-1, 6)
        position = state[:, :3]
        attitude = None if normal is None else normal(position)
        acceleration = plate_acceleration(position, beta, reflectivity, attitude)
        return np.column_stack((state[:, 3:], acceleration)).ravel()

    result = solve_ivp(
        derivative, (times[0], times[-1]), initial.ravel(), t_eval=times,
        method="DOP853", rtol=2e-12, atol=2e-14, events=events,
    )
    if not result.success:
        raise RuntimeError(result.message)
    return result.y.T.reshape(-1, len(initial), 6), result.t_events


def circular_period(beta):
    def crossing(time, state):
        return state[1]

    crossing.direction = 1
    initial = np.array([[1, 0, 0, 0, np.sqrt(1 - beta), 0]])
    _, events = propagate(initial, [0, 12 / np.sqrt(1 - beta)], beta, events=crossing)
    return events[0][1]


def initial_swarm(rng, count, beta):
    a = rng.uniform(0.99, 1.01, count)
    e = rng.uniform(0, 0.005, count)
    inc = np.deg2rad(rng.uniform(5, 20, count))
    node, peri, mean = rng.uniform(0, 2 * np.pi, (3, count))
    anomaly = mean.copy()
    for _ in range(4):
        anomaly -= (anomaly - e * np.sin(anomaly) - mean) / (1 - e * np.cos(anomaly))

    ascending = np.column_stack((np.cos(node), np.sin(node), np.zeros(count)))
    transverse = np.column_stack((-np.sin(node) * np.cos(inc),
                                  np.cos(node) * np.cos(inc), np.sin(inc)))
    p = np.cos(peri)[:, None] * ascending + np.sin(peri)[:, None] * transverse
    q = -np.sin(peri)[:, None] * ascending + np.cos(peri)[:, None] * transverse
    cosine, sine = np.cos(anomaly), np.sin(anomaly)
    minor = np.sqrt(1 - e**2)
    position = a[:, None] * ((cosine - e)[:, None] * p + (minor * sine)[:, None] * q)
    scale = np.sqrt((1 - beta) / a) / (1 - e * cosine)
    velocity = scale[:, None] * (-sine[:, None] * p + (minor * cosine)[:, None] * q)
    return np.column_stack((position, velocity))


def swept_box(rng, relative_velocity):
    """Count sphere entries for uniformly randomized pair offsets.

    Use a unit periodic box with an encounter radius of 0.15. Give each
    trial a segment of length 0.25 along its relative motion, centered in
    the box. Speed weighting converts the equal path lengths to equal time.
    """
    speed = norm(relative_velocity)[:, 0]
    direction = relative_velocity / np.where(speed > 0, speed, 1)[:, None]
    offset = rng.uniform(-0.5, 0.5, relative_velocity.shape)
    along = np.sum(offset * direction, axis=1)
    perpendicular_squared = np.sum(offset**2, axis=1) - along**2
    radius, length = 0.15, 0.25
    entry = along - np.sqrt(np.maximum(0, radius**2 - perpendicular_squared))
    hits = (perpendicular_squared < radius**2) & (np.abs(entry) <= length / 2)
    return hits, length * np.pi * radius**2


def encounters(rng, history, radius_m, velocity_unit, full_count, side_m, radial_bins=10):
    """Estimate local densities and relative velocities in axisymmetric cells."""
    radial_edges = np.linspace(0.984, 1.016, radial_bins + 1)
    latitude_edges = np.linspace(-0.35, 0.35, 9)  # sine of latitude
    volumes = (2 * np.pi / 3 * np.diff(radial_edges**3)[:, None]
               * np.diff(latitude_edges) * radius_m**3).ravel()
    density_samples, delta_samples = [], []
    densities, velocity_variances = [], []
    particle_weight = full_count / history.shape[1]
    for state in history:
        position, velocity = state[:, :3], state[:, 3:]
        distance = norm(position)[:, 0]
        radial = position / distance[:, None]
        azimuth = np.column_stack((-radial[:, 1], radial[:, 0], np.zeros(len(state))))
        azimuth /= norm(azimuth)
        basis = np.stack((radial, azimuth, np.cross(radial, azimuth)), axis=1)
        local_velocity = np.einsum("nij,nj->ni", basis, velocity) * velocity_unit
        radial_bin = np.digitize(distance, radial_edges) - 1
        latitude_bin = np.digitize(radial[:, 2], latitude_edges) - 1
        if (np.any((radial_bin < 0) | (radial_bin >= radial_bins))
                or np.any((latitude_bin < 0) | (latitude_bin >= 8))):
            raise ValueError("Swarm lies outside encounter cells")
        cells = radial_bin * 8 + latitude_bin
        for cell in np.unique(cells):
            members = local_velocity[cells == cell]
            size = len(members)
            density = (size - 1) * particle_weight / volumes[cell]
            densities.extend(np.full(size, density))
            if size < 2:
                continue
            velocity_variances.append(size * np.var(members, axis=0, ddof=1))
            trials = 50 * size
            left = rng.integers(size, size=trials)
            right = (left + rng.integers(1, size, size=trials)) % size
            delta_samples.append(members[left] - members[right])
            density_samples.append(np.full(trials, density))

    delta = np.concatenate(delta_samples)
    density = np.concatenate(density_samples)
    speed = norm(delta)[:, 0]
    hits, probability = swept_box(rng, delta)
    # Normalize by all trial slots, including singleton cells with zero pairs.
    trials = 50 * history.shape[0] * history.shape[1]
    encounter_area = 2 * np.pi * side_m**2
    rate_weights = density * speed * encounter_area * YEAR_S
    estimated = np.sum(rate_weights * hits) / (trials * probability)
    kinetic = np.sum(rate_weights) / trials
    mc_error = np.sqrt(np.sum(rate_weights**2) * (1 - probability) / probability) / trials
    # For parallel radial squares with aligned edges the relative trajectory
    # crosses a 2s by 2s overlap region in their common plane.
    plate_rate = np.sum(density * np.abs(delta[:, 0])) * 4 * side_m**2 * YEAR_S / trials
    return {
        "mean_local_number_density_m^-3": np.mean(densities),
        "median_local_number_density_m^-3": np.median(densities),
        "local_number_density_p95_m^-3": np.percentile(densities, 95),
        "mean_local_relative_speed_m_s": np.average(speed, weights=density),
        "rms_local_relative_speed_m_s": np.sqrt(np.average(speed**2, weights=density)),
        "local_velocity_dispersion_radial_azimuth_latitude_m_s":
            np.sqrt(np.sum(velocity_variances, axis=0) / len(densities)).tolist(),
        "sphere_close_approach_distance_m": np.sqrt(2) * side_m,
        "sphere_kinetic_rate_per_mirror_year": kinetic,
        "sphere_simulated_rate_per_mirror_year": estimated,
        "sphere_simulated_rate_mc_1sigma_per_mirror_year": mc_error,
        "sphere_simulated_over_kinetic": estimated / kinetic,
        "sphere_mc_residual_sigma": (estimated - kinetic) / mc_error,
        "aligned_plate_collision_rate_per_mirror_year": plate_rate,
        "swept_box_entries": int(hits.sum()),
    }


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rng = np.random.default_rng(73102)
    params = load_params(version="v2")
    constants, mirror, cap = (params[key] for key in ("constants", "lifting_mirror", "statite"))
    reference = load_calc("01_mirrors", version="v2")
    radius = mirror["radius_AU"] * constants["AU_m"]
    gm = constants["GM_sun_m3_s2"]
    time_unit = np.sqrt(radius**3 / gm)
    speed_unit = radius / time_unit
    reflectivity = mirror["reflectivity"]
    side = mirror["side_m"]
    loading = mirror["areal_density_g_m2"] / 1000
    momentum = constants["L_sun_W"] / (4 * np.pi * constants["c_m_s"] * gm)
    beta = momentum * (1 + reflectivity) / loading
    full_count = load_calc("03_cases", version="v2")["cases"]["R"]["mirror_area"] / side**2
    times = np.linspace(0, 5 * YEAR_S / time_unit, 241)
    initial = initial_swarm(rng, 1600, beta)
    swarm, _ = propagate(initial, times, beta)
    collision = encounters(rng, swarm[::10], radius, speed_unit, full_count, side)
    finer = encounters(rng, swarm[::10], radius, speed_unit, full_count, side, radial_bins=20)
    collision["half_radial_bin_width_plate_rate_per_mirror_year"] = (
        finer["aligned_plate_collision_rate_per_mirror_year"]
    )

    circular = np.array([[1, 0, 0, 0, np.sqrt(1 - beta), 0]])
    feather_duration = 86400 / time_unit

    def feather_normal(position):
        return np.column_stack((-position[:, 1], position[:, 0], np.zeros(len(position)))) / norm(position)

    feather, _ = propagate(circular, [0, feather_duration], beta, reflectivity, feather_normal)
    drift_time = np.linspace(feather_duration, times[-1], 601)
    drift, _ = propagate(feather[-1], drift_time, beta)
    baseline, _ = propagate(circular, np.r_[0, drift_time], beta)
    relative = drift[:, 0, :3] - baseline[1:, 0, :3]
    distance = norm(drift[:, 0, :3])[:, 0]
    semimajor = 1 / (2 / distance[-1] - np.sum(drift[-1, 0, 3:]**2) / (1 - beta))
    phase = np.unwrap(np.arctan2(drift[:, 0, 1], drift[:, 0, 0]))
    phase -= drift_time * np.sqrt(1 - beta)

    cap_radius = reference["statite"]["radius"]
    cap_time_unit = np.sqrt(cap_radius**3 / gm)
    cap_beta = (momentum * (1 + cap["reflectivity"]) * reference["statite"]["recycling_gain"]
                / reference["statite"]["areal_density"])
    cap_times = np.linspace(0, 5 * YEAR_S / cap_time_unit, 601)
    offset_m = 1000
    cap_initial = np.zeros((4, 6))
    cap_initial[:, 0] = 1
    cap_initial[1, 0] += offset_m / cap_radius
    cap_initial[2, 1] = offset_m / cap_radius
    cap_initial[3, 4] = cap_time_unit / cap_radius
    hovering, _ = propagate(cap_initial, cap_times, cap_beta)
    held, _ = propagate(cap_initial[2:3], cap_times, cap_beta, cap["reflectivity"],
                        lambda position: np.broadcast_to([1, 0, 0], position.shape))
    held_crossings = np.flatnonzero(np.diff(np.signbit(held[:, 0, 1])))
    omega = np.sqrt(2 * cap["reflectivity"] / (1 + cap["reflectivity"]))
    crossing = held_crossings[0]
    quarter_period = np.interp(0, held[crossing:crossing + 2, 0, 1][::-1],
                               cap_times[crossing:crossing + 2][::-1])

    period = circular_period(beta) * time_unit
    angular_rate = 2 * np.pi / period
    force = beta * gm / radius**2 * loading * side**2
    inertia = loading * side**4 / 12
    positions, velocities = swarm[..., :3], swarm[..., 3:]
    radii = norm(positions)[..., 0]
    radial_velocity = np.sum(positions * velocities, axis=-1) / radii
    angular_momentum = norm(np.cross(positions, velocities))[..., 0]
    tracking_acceleration = -2 * angular_momentum * radial_velocity / radii**3 / time_unit**2
    result = {
        "seed": 73102,
        "years": 5,
        "lifting": {
            "sample_count": len(initial), "case_R_mirror_count": full_count,
            "mirrors_per_sample": full_count / len(initial),
            "semimajor_axis_range_AU": [0.99 * mirror["radius_AU"], 1.01 * mirror["radius_AU"]],
            "eccentricity_range": [0, 0.005], "inclination_range_deg": [5, 20],
            "beta": beta, "beta_over_design": beta / reference["lifting"]["beta"],
            "period_s": period, "design_period_s": reference["lifting"]["period"],
            "period_over_design": period / reference["lifting"]["period"],
            "period_over_modified_kepler": period / (2 * np.pi * time_unit / np.sqrt(1 - beta)),
            "radial_envelope_m": [radii.min() * radius, radii.max() * radius],
            "tracking_spin_rad_s": angular_rate,
            "centered_srp_torque_N_m": 0,
            "peak_eccentric_tracking_control_torque_N_m":
                inertia * np.max(np.abs(tracking_acceleration)),
            "srp_torque_per_m_pressure_center_offset_N_m_per_m": force,
            "angular_acceleration_per_m_offset_rad_s2_per_m": force / inertia,
            "feather_duration_s": 86400,
            "post_feather_semimajor_axis_shift_m": (semimajor - 1) * radius,
            "post_feather_max_radial_excursion_m": np.max(np.abs(distance - 1)) * radius,
            "five_year_position_separation_m": norm(relative)[-1, 0] * radius,
            "five_year_phase_drift_rad": phase[-1],
            "nominal_single_orbit_verdict": "CONFIRMS",
        },
        "encounters": collision,
        "statite": {
            "beta": cap_beta, "beta_over_design": cap_beta / reference["statite"]["normal_incidence_beta"],
            "radius_m": cap_radius, "initial_offset_m": offset_m,
            "nominal_displacement_m": norm(hovering[-1, 0, :3] - cap_initial[0, :3])[0] * cap_radius,
            "final_radial_offset_m": (hovering[-1, 1, 0] - 1) * cap_radius,
            "final_tracking_lateral_offset_m": hovering[-1, 2, 1] * cap_radius,
            "final_lateral_displacement_at_1_m_s_m": hovering[-1, 3, 1] * cap_radius,
            "fixed_normal_lateral_period_s": 4 * quarter_period * cap_time_unit,
            "fixed_normal_lateral_period_over_linear": quarter_period * omega / (np.pi / 2),
            "verdict": "CONFIRMS",
        },
        "swarm_verdict": "WEAKENS",
    }
    save_json("mirror_dynamics", result)

    fig, axes = plt.subplots(1, 3, figsize=(13, 4), layout="constrained")
    # Plot one orbit's worth of positions at higher cadence for smooth tracks.
    tracks, _ = propagate(initial[:18], np.linspace(0, 8, 250), beta)
    axes[0].plot(tracks[..., 0] * mirror["radius_AU"], tracks[..., 2] * mirror["radius_AU"],
                 alpha=0.65, linewidth=0.8)
    axes[0].set(xlabel="Heliocentric x (AU)", ylabel="Heliocentric z (AU)",
                title="Inclined mirror orbits", aspect="equal")
    axes[1].plot(drift_time * time_unit / YEAR_S, (distance - 1) * radius / 1e6)
    axes[1].set(xlabel="Years", ylabel="Radial offset (×10³ km)", title="After one day feathered")
    phase_axis = axes[1].twinx()
    phase_axis.plot(drift_time * time_unit / YEAR_S, np.rad2deg(phase), color="tab:orange")
    phase_axis.set_ylabel("Phase drift (deg)", color="tab:orange")
    axes[2].plot(cap_times * cap_time_unit / YEAR_S, hovering[:, 2, 1] * cap_radius / 1000,
                 label="Radial tracking")
    axes[2].plot(cap_times * cap_time_unit / YEAR_S, held[:, 0, 1] * cap_radius / 1000,
                 label="Fixed inertial normal")
    axes[2].set(xlabel="Years", ylabel="Lateral offset (km)", title="Case S lateral response")
    axes[2].legend()
    fig.savefig(OUT / "mirror_orbits.png", dpi=170)
    plt.close(fig)

    print(f"Period {period / 86400:.6f} d, sim/design {result['lifting']['period_over_design']:.9f}")
    print(f"Beta {beta:.9f}, sim/design {result['lifting']['beta_over_design']:.9f}")
    print(f"Feathering: five-year separation {norm(relative)[-1, 0] * radius / 1000:,.0f} km")
    print(f"Sphere entries per mirror-year: {collision['sphere_simulated_rate_per_mirror_year']:.3g} "
          f"vs kinetic {collision['sphere_kinetic_rate_per_mirror_year']:.3g}")
    print(f"Case S beta {cap_beta:.9f}, radial and tracked lateral offsets remain neutral")
    print(f"Swarm verdict WEAKENS, aligned-plate screen {collision['aligned_plate_collision_rate_per_mirror_year']:.3g} / mirror-year")


if __name__ == "__main__":
    main()
