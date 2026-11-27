"""Finite-Sun Monte Carlo reflection from lifting mirrors onto the photosphere."""
import argparse
import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "2"

import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import beta

from simcommon import OUT, load_calc, load_params, save_json


DEFAULT_LIMB_DARKENING = 0.6


def radiance_bound(solar_flux, limb_darkening=DEFAULT_LIMB_DARKENING):
    """Lossless passive irradiance ceiling, pi times central solar radiance."""
    return solar_flux / (1 - limb_darkening / 3)


def cap_area(projected_radius, solar_radius):
    rho = projected_radius / solar_radius
    return 2 * np.pi * projected_radius**2 / (1 + np.sqrt(1 - rho**2))


def projected_cap_radius(area, solar_radius):
    """Invert spherical cap area on the target-facing hemisphere."""
    fraction = area / (2 * np.pi * solar_radius**2)
    if not 0 <= fraction <= 1:
        raise ValueError("Cap area must fit in one hemisphere")
    return solar_radius * np.sqrt(fraction * (2 - fraction))


def binomial_interval(hits, trials):
    """Exact two-sided 95% Clopper–Pearson interval for geometric hit rate."""
    return [beta.ppf(0.025, hits, trials - hits + 1) if hits else 0.0,
            beta.ppf(0.975, hits + 1, trials - hits) if hits < trials else 1.0]


def delivery_verdict(ratio):
    return "CONFIRMS" if ratio >= 1 else ("WEAKENS" if ratio >= 0.5 else "BREAKS")


def unit(vector):
    return vector / np.linalg.norm(vector, axis=-1, keepdims=True)


def dot(left, right):
    return np.sum(left * right, axis=-1)


def basis(normal):
    reference = np.eye(3)[np.argmin(np.abs(normal), axis=-1)]
    first = unit(np.cross(normal, reference))
    return first, np.cross(normal, first)


def orbit_positions(count, distance, band_deg, rng):
    """Random nodes/phases and inclinations giving uniform area within a band."""
    phase, node = rng.uniform(0, 2 * np.pi, (2, count))
    sin_inc = np.sin(np.deg2rad(band_deg)) * np.sqrt(1 - rng.random(count)**2)
    along, across = np.cos(phase), np.sin(phase)
    in_plane = across * np.sqrt(1 - sin_inc**2)
    return distance * np.column_stack((
        np.cos(node) * along - np.sin(node) * in_plane,
        np.sin(node) * along + np.cos(node) * in_plane,
        across * sin_inc,
    ))


def disk_rays(radial, ratio, samples):
    """Incoming rays, sampled uniformly on the projected apparent disk."""
    first, second = basis(radial)
    x, y = ratio * samples.T
    cosine = np.sqrt(1 - x*x - y*y)
    return cosine[:, None] * radial + x[:, None] * first + y[:, None] * second, cosine


def trace(centers, target, radius, side, disk_samples, aperture_samples,
          figure_samples, jitter_samples, slope_mrad, jitter_urad, limb_darkening):
    radial = unit(centers)
    incoming, cosine = disk_rays(radial, radius / np.linalg.norm(centers, axis=1),
                                 disk_samples)
    normal = radial if target is None else unit(radial + unit(centers - target))
    first, second = basis(normal)
    tilt = jitter_samples * (jitter_urad * 1e-6)
    aperture_normal = unit(normal + tilt[:, :1] * first + tilt[:, 1:] * second)
    first, second = basis(aperture_normal)
    origins = centers + side * (aperture_samples[:, :1] * first
                                + aperture_samples[:, 1:] * second)
    slope = figure_samples * (slope_mrad * 1e-3)
    local_normal = unit(aperture_normal + slope[:, :1] * first + slope[:, 1:] * second)
    outgoing = incoming - 2 * dot(incoming, local_normal)[:, None] * local_normal
    mu = np.sqrt(np.maximum(0, 1 - dot(disk_samples, disk_samples)))
    brightness = (1 - limb_darkening + limb_darkening * mu) / (1 - limb_darkening / 3)
    weights = brightness * dot(incoming, aperture_normal) / cosine
    return origins, outgoing, weights


def sphere_hits(origins, directions, radius):
    along = -dot(origins, directions)
    closest = origins + along[:, None] * directions
    discriminant = radius**2 - dot(closest, closest)
    hit = (discriminant >= 0) & (along > 0)
    return hit, closest[hit] - np.sqrt(discriminant[hit])[:, None] * directions[hit]


def split_power(intercepted, reflectivity, absorptance):
    if not np.isclose(reflectivity + absorptance, 1):
        raise ValueError("Opaque facets require reflectivity plus absorptance of one")
    return intercepted * reflectivity, intercepted * absorptance


def screen_transmission(tau):
    return -np.expm1(-tau) / tau if tau else 1.0


def screen_ray_test(tau, rng, count=200_000):
    """Trace straight rays through randomly placed opaque periodic square tiles."""
    layers, tiles = 8, 64
    half_side = 0.5 * np.sqrt(tau / (tiles * layers))
    points = rng.random((count, 2))
    # Positions at successive planes on an oblique trajectory through the box.
    survive = np.ones(count, dtype=bool)
    for depth in np.linspace(0, 1, layers):
        tree = cKDTree(rng.random((tiles, 2)), boxsize=1)
        nearest, _ = tree.query((points + depth * np.array([0.31, 0.19])) % 1, p=np.inf)
        survive &= nearest > half_side
    exact = (1 - tau / (layers * tiles))**(layers * tiles)
    return {"optical_depth": tau, "ray_count": count, "ray_transmission": survive.mean(),
            "finite_tile_transmission": exact, "poisson_transmission": np.exp(-tau)}


def summarize(hit, points, weights, target_axis, radius, radii, nominal_W,
              inbound, two_leg, reflectivity, intercept_assumption, baseline_W,
              solar_flux, sigma_sb):
    cosine = np.clip(points @ target_axis / radius, -1, 1)
    front = cosine >= 0
    projected = np.linalg.norm(np.cross(points, target_axis), axis=1) / radius
    spot_coordinate = np.where(front, projected, np.inf)
    order = np.argsort(spot_coordinate)
    cumulative = np.concatenate(([0.0], np.cumsum(weights[hit][order])))
    indices = np.searchsorted(spot_coordinate[order], radii, side="right")
    intercepted = nominal_W * weights.mean() * inbound
    reflected = intercepted * reflectivity
    delivered = nominal_W * cumulative[indices] / len(weights) * reflectivity * two_leg
    rows = []
    for rho, power, count in zip(radii, delivered, indices):
        area = cap_area(rho * radius, radius)
        flux = power / area
        fraction = power / intercepted
        ratio = power / baseline_W
        rows.append({"spot_radius_over_R_sun": rho, "spot_radius_m": rho * radius,
                     "spot_surface_area_m2": area, "delivered_W": power,
                     "geometric_hit_count": int(count),
                     "geometric_hit_fraction_95_binomial_interval": binomial_interval(count, len(weights)),
                     "delivered_fraction": fraction,
                     "intercept_efficiency_after_reflection": power / reflected,
                     "ratio_to_intercept_assumption": power / reflected / intercept_assumption,
                     "ratio_to_reflectivity_times_intercept": fraction / (
                         reflectivity * intercept_assumption),
                     "ratio_to_design_delivered_power": ratio,
                     "verdict": delivery_verdict(ratio),
                     "added_flux_W_m2": flux,
                     "brightness_temperature_K": ((solar_flux + flux) / sigma_sb)**0.25})
    return rows, intercepted, cosine


def plot_results(points, cosine, hit_weights, normalization, radius, radii, cases,
                 reflectivity, intercept_assumption):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Lambert azimuthal equal area, centered on the +x target.
    front = cosine >= 0
    xy = points[front, 1:] / radius * np.sqrt(2 / (1 + cosine[front, None]))
    edges = np.linspace(-np.sqrt(2), np.sqrt(2), 91)
    histogram, _, _ = np.histogram2d(*xy.T, bins=(edges, edges),
                                     weights=hit_weights[front])
    flux = histogram.T * normalization / ((edges[1] - edges[0]) * radius)**2
    fig, (surface, curves) = plt.subplots(1, 2, figsize=(11, 4.6), layout="constrained")
    masked = np.ma.masked_where(flux == 0, flux)
    image = surface.imshow(masked, origin="lower", extent=[edges[0], edges[-1]] * 2,
                           cmap="inferno")
    for rho in (0.1, 0.5, 1):
        ring_radius = np.sqrt(2 * (1 - np.sqrt(1 - rho*rho)))
        surface.add_patch(plt.Circle((0, 0), ring_radius, fill=False, color="grey", lw=0.7))
    surface.set(title="Baseline added photospheric flux",
                xlabel="Equal-area east / solar radius", ylabel="Equal-area north / solar radius")
    fig.colorbar(image, ax=surface, label="W/m²")
    for case in cases:
        fractions = [row["delivered_fraction"] for row in case["spots"]]
        label = (f'{case["slope_sigma_mrad"]:g} mrad slope, '
                 f'{case["pointing_sigma_urad"]:g} µrad pointing')
        if case["geometry"] == "radial_return":
            label = "Radial return, baseline errors"
        curves.plot(radii, fractions, label=label)
    curves.axhline(reflectivity * intercept_assumption, color="black", ls="--",
                   label="Design optics product")
    curves.set(xscale="log", xlabel="Projected spot radius / solar radius",
               ylabel="Spot power / intercepted power", ylim=(0, 0.97))
    curves.legend(fontsize=8)
    fig.savefig(OUT / "light_flux_map.png", dpi=170)
    plt.close(fig)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--band-deg", type=float, default=30)
    parser.add_argument("--rays", type=int, default=800_000)
    parser.add_argument("--limb-darkening", type=float, default=DEFAULT_LIMB_DARKENING)
    args = parser.parse_args(argv)
    if not (0 < args.band_deg <= 90 and args.rays > 0 and 0 <= args.limb_darkening <= 1):
        parser.error("Require 0 < band <= 90, positive ray count, and 0 <= limb darkening <= 1")

    params = load_params(version="v2")
    mirror, constants = params["lifting_mirror"], params["constants"]
    sphere_fraction = load_calc("03_cases", version="v2")["cases"]["R"]["sphere_area_fraction"]
    design = load_calc("02_engine", version="v2")["realistic"]
    radius, luminosity = constants["R_sun_m"], constants["L_sun_W"]
    distance = mirror["radius_AU"] * constants["AU_m"]
    reflectivity, absorptance = mirror["reflectivity"], mirror["absorptance"]
    intercept = mirror["intercept"]
    sigma_sb = constants["sigma_SB"]
    solar_flux = luminosity / (4 * np.pi * radius**2)
    flux_bound = radiance_bound(solar_flux, args.limb_darkening)
    min_area = design["delivered"] / flux_bound
    nominal = luminosity * sphere_fraction
    band_fraction = np.sin(np.deg2rad(args.band_deg))
    tau = sphere_fraction / band_fraction
    inbound, two_leg = screen_transmission(tau), screen_transmission(2 * tau)

    rng = np.random.default_rng(11621)
    centers = orbit_positions(args.rays, distance, args.band_deg, rng)
    angle = rng.uniform(0, 2 * np.pi, args.rays)
    disk = np.sqrt(rng.random(args.rays))[:, None] * np.column_stack(
        (np.cos(angle), np.sin(angle)))
    aperture = rng.uniform(-0.5, 0.5, (args.rays, 2))
    figure, jitter = rng.normal(size=(2, args.rays, 2))
    axis = np.array([1., 0., 0.])
    radii = np.unique(np.round(np.r_[np.geomspace(0.01, 1, 41), 0.03, 0.1, 0.3, 0.5], 12))
    cases = []
    patch_errors = ((0, 0), (0.1, 0), (0, 100), (0.1, 100),
                    (1, 100), (0.1, 1000), (5, 1000))
    geometries = [(axis * radius, errors) for errors in patch_errors]
    for target, (slope, pointing) in [*geometries, (None, patch_errors[3])]:
        origins, directions, weights = trace(
            centers, target, radius, mirror["side_m"], disk, aperture,
            figure, jitter, slope, pointing, args.limb_darkening)
        hit, points = sphere_hits(origins, directions, radius)
        rows, intercepted, cosine = summarize(
            hit, points, weights, axis, radius, radii, nominal, inbound, two_leg,
            reflectivity, intercept, design["delivered"], solar_flux, sigma_sb)
        reflected, absorbed = split_power(intercepted, reflectivity, absorptance)
        spill_fraction = weights[~hit].sum() / weights.sum()
        escaped = reflected * (two_leg / inbound)
        cases.append({"geometry": "radial_return" if target is None else "patch_aimed",
                      "slope_sigma_mrad": slope, "pointing_sigma_urad": pointing,
                      "intercepted_W": intercepted, "absorbed_W": absorbed,
                      "reflected_W": reflected, "blocked_on_return_W": reflected - escaped,
                      "spillover_fraction_of_unblocked_reflection": spill_fraction,
                      "spillover_W": escaped * spill_fraction,
                      "whole_sun_W": escaped * (1 - spill_fraction), "spots": rows})
        if target is not None and (slope, pointing) == patch_errors[3]:
            map_data = (points, cosine, weights[hit],
                        nominal * reflectivity * two_leg / args.rays)

    radial_return = cases.pop()
    alpha = np.arcsin(radius / distance)
    baseline = cases[3]
    selected = next(row for row in baseline["spots"] if row["spot_radius_over_R_sun"] == 0.1)
    broad_ratio = radial_return["whole_sun_W"] / design["delivered"]
    save_json("light_delivery", {
        "radial_return_whole_sun_W": radial_return["whole_sun_W"],
        "radial_return_ratio_to_design_delivered_power": broad_ratio,
        "broad_optical_delivery_verdict": delivery_verdict(broad_ratio),
        "patch_aimed_baseline_spots": baseline["spots"],
        "patch_aimed_baseline_whole_sun_W": baseline["whole_sun_W"],
        "patch_aimed_baseline_whole_sun_ratio_to_design_delivered_power":
            baseline["whole_sun_W"] / design["delivered"],
        "compact_patch_concentration_verdict": selected["verdict"],
        "radiance_bound_W_m2": flux_bound,
        "min_cap_area_full_power_m2": min_area,
        "min_cap_radius_full_R_power_Rsun": projected_cap_radius(min_area, radius) / radius,
        "compact_cap_full_power_required_flux_over_radiance_bound":
            design["delivered"] / selected["spot_surface_area_m2"] / flux_bound,
        "radial_return_case": radial_return,
        "sampling_intervals": "Exact binomial intervals for geometric hit fractions before shadowing and power weighting",
        "seed": 11621, "rays_per_case": args.rays, "mirror_orbit_radius_m": distance,
        "mirror_side_m": mirror["side_m"], "limb_darkening": args.limb_darkening,
        "band_half_width_deg": args.band_deg, "target_axis_xyz": axis.tolist(),
        "solar_angular_radius_rad": alpha, "solar_angular_diameter_deg": np.rad2deg(2 * alpha),
        "normal_return_center_plane_image_radius_m": distance * np.tan(alpha),
        "solar_radius_m": radius, "sphere_area_fraction": sphere_fraction,
        "nominal_intercepted_without_overlap_W": nominal, "design_intercepted_W": design["captured_power"],
        "design_delivered_W": design["delivered"], "design_intercept_efficiency": intercept,
        "design_reflectivity": reflectivity, "design_optics_product": reflectivity * intercept,
        "photosphere_flux_W_m2": solar_flux, "photosphere_temperature_K": (solar_flux / sigma_sb)**0.25,
        "occlusion": {"model": "Independent shadow legs conditional on shared mirror depth. Ray draws are shared across aiming geometries. No spatial shadow correlation or retracing credit.",
                      "band_area_fraction": band_fraction, "band_optical_depth": tau,
                      "global_blocked_fraction": band_fraction * -np.expm1(-tau),
                      "inbound_factor": inbound, "combined_factor": two_leg,
                      "return_transmission_given_intercept": two_leg / inbound,
                      "isotropic_ray_test": screen_ray_test(sphere_fraction, rng),
                      "band_ray_test": screen_ray_test(tau, rng)},
        "baseline_case_index": 3, "comparison_spot": selected,
        "verdict_rule": "CONFIRMS at or above design watts, WEAKENS from 0.5 to below 1, BREAKS below 0.5",
        "cases": cases})
    plot_results(*map_data, radius, radii, [*cases, radial_return], reflectivity, intercept)
    print(f"Radial return anywhere: {radial_return['whole_sun_W']:.3e} W, {broad_ratio:.3f}× design | {delivery_verdict(broad_ratio)}")
    print(f"Patch-aimed baseline anywhere: {baseline['whole_sun_W']:.3e} W, {baseline['whole_sun_W'] / design['delivered']:.3f}× design")
    print(f"Patch-aimed 0.1 R_sun: {selected['delivered_W']:.3e} W, {selected['ratio_to_design_delivered_power']:.4g}× design | {selected['verdict']}")
    print(f"Passive flux ceiling: {flux_bound:.3e} W/m²")
    print(f"Full-power minimum projected radius: {projected_cap_radius(min_area, radius) / radius:.3f} R_sun")
    print("Shadow legs independent conditional on mirror depth.")


if __name__ == "__main__":
    main()
