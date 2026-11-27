"""Order-of-magnitude Case R hotspot and wind screen in SI."""
import json
from math import exp, expm1, log, log1p, pi, sqrt
import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "2"

import numpy as np
from scipy.constants import proton_mass
from scipy.optimize import brentq
from scipy.special import lambertw

from light_delivery import cap_area, projected_cap_radius, radiance_bound
from simcommon import OUT, load_calc, load_params, save_json

KAPPA_ES = 0.034
MEAN_PARTICLE_MASS = 0.62 * proton_mass
BASE_ELECTRON_DENSITY_M3 = (1e14, 2e14)
MASS_PER_ELECTRON_KG = 1.18 * proton_mass
BASE_HEATING_W_M2 = 800.0
PHOTOSPHERIC_TRANSFER = (1e-5, 1e-4)
DEPOSITION_SWEEP = (1e-5, 1e-4, 1e-3, 0.01, 0.1, 0.5, 0.51, 0.6, 0.75, 1.0)


def spot_temperature(intrinsic_flux, delivered_flux, sigma):
    return ((intrinsic_flux + delivered_flux) / sigma) ** 0.25


def eddington_flux(gm, radius, light_speed, opacity=KAPPA_ES):
    return light_speed * gm / (radius**2 * opacity)


def energy_limited_mdot(power, deposition_fraction, gm, radius):
    return deposition_fraction * power / (gm / radius)


def sonic_radius(gm, sound_speed):
    # Zero of the numerator of the radial isothermal momentum equation.
    def scaled_force(radius):
        return 2 * sound_speed**2 - gm / radius

    scale = gm / sound_speed**2
    return brentq(scaled_force, 0.1 * scale, scale)


def parker_velocity(radius, critical_radius, sound_speed):
    """Smooth transonic branch, via y - ln(y) = 4 ln(r/rc) + 4 rc/r - 3."""
    offset = (radius - critical_radius) / critical_radius
    if abs(offset) < 1e-5:
        return sound_speed * (1 + offset)
    rhs = 4 * (log1p(offset) + critical_radius / radius) - 3
    if rhs > 700 and offset < 0:
        return sound_speed * exp(-rhs / 2)
    branch = 0 if offset < 0 else -1
    return sound_speed * sqrt(-lambertw(-exp(-rhs), branch).real)


def heated_wind(heating_flux, density, gm, radius, boltzmann):
    """Balance heat with conduction to lower layers and binding work.

    The isothermal solution is restricted to subsonic injection. Above
    its sonic-base limit, record surplus heating instead of extrapolating.
    """
    binding = gm / radius
    max_temperature = binding * MEAN_PARTICLE_MASS / (2 * boltzmann)

    def fluxes(temperature):
        sound_speed = sqrt(boltzmann * temperature / MEAN_PARTICLE_MASS)
        critical = sonic_radius(gm, sound_speed)
        mass_flux = density * parker_velocity(radius, critical, sound_speed)
        # Effective loss normalization, not a resolved transition region.
        downward_heat = BASE_HEATING_W_M2 * (temperature / 1e6) ** 3.5
        return mass_flux, downward_heat

    def needed_heat(temperature):
        mass_flux, loss = fluxes(temperature)
        return mass_flux * binding + loss

    temperature = max_temperature
    if heating_flux < needed_heat(max_temperature):
        temperature = brentq(lambda t: needed_heat(t) - heating_flux, 1.0, max_temperature)
    mass_flux, loss = fluxes(temperature)
    return temperature, mass_flux, loss, max(0.0, heating_flux - needed_heat(temperature))


def tiring_efficiency(gamma):
    """Maximum zero-terminal-speed work fraction in a cold radial grey flow."""
    if gamma <= 1:
        return 0.0
    # x = kappa * mass flux * R / c. Escape needs gamma*(1-exp(-x)) >= x.
    def escape_margin(x):
        return gamma * (-expm1(-x) / x) - 1 if x else gamma - 1

    x = brentq(escape_margin, 0.0, gamma, xtol=1e-15)
    return -expm1(-x)


def stage_one_footprint():
    """Read S1's baseline comparison spot and its areal-mean irradiance."""
    path = OUT / "light_delivery.json"
    if not path.exists():
        return None
    spot = json.loads(path.read_text())["comparison_spot"]
    return {
        "source": "light_delivery.json / comparison_spot",
        "spot_radius_m": spot["spot_radius_m"],
        "spot_area_m2": spot["spot_surface_area_m2"],
        "delivered_power_W": spot["delivered_W"],
        "delivered_flux_W_m2": spot["added_flux_W_m2"],
    }


def screen(include_s1=True):
    params = load_params(version="v2")
    constants = params["constants"]
    engine = load_calc("02_engine", version="v2")["realistic"]
    gm, radius = constants["GM_sun_m3_s2"], constants["R_sun_m"]
    c, sigma = constants["c_m_s"], constants["sigma_SB"]
    luminosity = constants["L_sun_W"]
    boltzmann = constants["k_B_J_K"]
    power = engine["delivered"]
    assumption = params["engine"]["lift_efficiency"]
    intrinsic_flux = luminosity / (4 * pi * radius**2)
    flux_bound = radiance_bound(intrinsic_flux)
    minimum_area = power / flux_bound
    eddington = eddington_flux(gm, radius, c)
    binding = gm / radius
    densities = [n * MASS_PER_ELECTRON_KG for n in BASE_ELECTRON_DENSITY_M3]

    def wind_case(fraction, flux, area, rho):
        incident_power = flux * area
        extra_heat = fraction * flux
        temperature, mass_flux, loss, surplus = heated_wind(
            BASE_HEATING_W_M2 + extra_heat, rho, gm, radius, boltzmann)
        energy_cap = energy_limited_mdot(incident_power, fraction, gm, radius)
        background = heated_wind(BASE_HEATING_W_M2, rho, gm, radius, boltzmann)[1]
        incremental = min((mass_flux - background) * area, energy_cap)
        return {
            "deposited_fraction": fraction,
            "incremental_delivered_power_W": incident_power,
            "deposited_power_W": extra_heat * area,
            "base_density_kg_m3": rho,
            "base_temperature_K": temperature,
            "downward_heat_flux_W_m2": loss,
            "surplus_heat_flux_W_m2": surplus,
            "energy_limited_mdot_kg_s": energy_cap,
            "incremental_mdot_kg_s": incremental,
            "lift_work_W": incremental * binding,
            "lift_efficiency": incremental * binding / incident_power,
        }

    # Uniform upper-end density over a full solar radius, deliberately generous
    # for the quiet Thomson column. Scattering probability is not heat uptake.
    tau_es = KAPPA_ES * max(densities) * radius

    def spot(spot_radius, area, flux):
        gamma = (intrinsic_flux + flux) / eddington
        return {
            "spot_radius_m": spot_radius,
            "spot_radius_over_R_sun": spot_radius / radius,
            "spot_area_m2": area,
            "delivered_flux_W_m2": flux,
            "photospheric_reradiation_limit_temperature_K": spot_temperature(intrinsic_flux, flux, sigma),
            "electron_eddington_ratio": gamma,
            "minimum_CAK_line_multiplier_for_launch": max(0.0, 1 / gamma - 1),
            "photospheric_thermal": [
                wind_case(fraction, flux, area, rho)
                for fraction in PHOTOSPHERIC_TRANSFER for rho in densities
            ],
            "ideal_direct_coronal_heating": [wind_case(1.0, flux, area, rho) for rho in densities],
            "deposition_sensitivity": [
                wind_case(fraction, flux, area, rho)
                for fraction in DEPOSITION_SWEEP for rho in densities
            ],
            # Incremental binding work relative to the unilluminated benchmark.
            "electron_continuum_cold_wind_efficiency": (
                tiring_efficiency(gamma) * (intrinsic_flux + flux)
                - tiring_efficiency(intrinsic_flux / eddington) * intrinsic_flux
            ) / flux,
        }

    sweep = []
    for area in np.geomspace(minimum_area, cap_area(radius, radius), 61):
        spot_radius = projected_cap_radius(area, radius)
        sweep.append(spot(spot_radius, area, min(flux_bound, power / area)))

    # Solve the fixed-closure inverse at the maximum allowed flux. Densities are
    # imposed at the base, and the background wind is recomputed at each density.
    required_conditions = []
    for fraction in DEPOSITION_SWEEP:
        if fraction <= assumption:
            continue

        def target_residual(log_density):
            return wind_case(fraction, flux_bound, minimum_area, exp(log_density))["lift_efficiency"] - assumption

        rho = exp(brentq(target_residual, log(min(densities)), log(1e-2)))
        required_conditions.append({
            **wind_case(fraction, flux_bound, minimum_area, rho),
            "base_electron_density_m3": rho / MASS_PER_ELECTRON_KG,
            "base_density_over_quiet_high": rho / max(densities),
        })

    s1 = stage_one_footprint() if include_s1 else None
    if s1:
        s1["screen"] = spot(s1["spot_radius_m"], s1["spot_area_m2"], s1["delivered_flux_W_m2"])
        thermal_cases = s1["screen"]["photospheric_thermal"]
        efficiencies = [case["lift_efficiency"] for case in thermal_cases]
        mass_ratios = [case["incremental_mdot_kg_s"] / engine["gross_lift"] for case in thermal_cases]
        s1["thermal_efficiency_range"] = [min(efficiencies), max(efficiencies)]
        s1["thermal_sim_over_assumption_range"] = [min(efficiencies) / assumption, max(efficiencies) / assumption]
        s1["thermal_gross_lift_over_design_range"] = [min(mass_ratios), max(mass_ratios)]

    def efficiency_range(key):
        values = [case["lift_efficiency"] for row in sweep for case in row[key]]
        return [min(values), max(values)]

    thermal = efficiency_range("photospheric_thermal")
    direct = efficiency_range("ideal_direct_coronal_heating")
    # For a work fraction of 0.5, x = ln(2) and Gamma = 2 ln(2).
    half_gamma = 2 * log(2)
    half_flux = half_gamma * eddington - intrinsic_flux
    onset_flux = eddington - intrinsic_flux
    continuum = [row["electron_continuum_cold_wind_efficiency"] for row in sweep]
    continuum = [min(continuum), max(continuum)]
    return {
        "model": "Order-of-magnitude steady radial screen",
        "verdict": "BREAKS",
        "verdict_scope": "No modeled delivery and lift pathway with quiet-Sun base densities supports the design efficiency.",
        "broader_exclusion_verdict": "WEAKENS",
        "broader_exclusion_status": "Unresolved pending radiation-MHD and collection modeling.",
        "assumed_quiet_Sun_deposition_fraction_range": PHOTOSPHERIC_TRANSFER,
        "legacy_quiet_Sun_sensitivity_including_optically_excluded_pairs": [3.542e-8, 8.338e-6],
        "radiance_bound_W_m2": flux_bound,
        "electron_eddington_ratio_at_radiance_bound": (intrinsic_flux + flux_bound) / eddington,
        "minimum_full_power_cap_area_m2": minimum_area,
        "minimum_full_power_cap_radius_over_R_sun": projected_cap_radius(minimum_area, radius) / radius,
        "binding_only_required_deposition_fraction_at_least": assumption,
        "conditions_for_design_efficiency_at_radiance_bound": required_conditions,
        "quiet_density_deposition_sweep_summary": [
            {"deposited_fraction": fraction,
             "lift_efficiency_range": [
                 min(case["lift_efficiency"] for row in sweep for case in row["deposition_sensitivity"]
                     if case["deposited_fraction"] == fraction),
                 max(case["lift_efficiency"] for row in sweep for case in row["deposition_sensitivity"]
                     if case["deposited_fraction"] == fraction),
             ]}
            for fraction in DEPOSITION_SWEEP
        ],
        "case_R_delivered_power_W": power,
        "design_lift_efficiency": assumption,
        "design_gross_lift_kg_s": engine["gross_lift"],
        "binding_energy_J_kg": binding,
        "intrinsic_solar_flux_W_m2": intrinsic_flux,
        "Eddington_flux_W_m2": eddington,
        "sweep_source": "Uniform spherical caps satisfying the passive optical radiance ceiling; saturation assumes full hemispheric sky coverage",
        "S1_footprint": s1,
        "photospheric_thermal_efficiency_range": thermal,
        "photospheric_thermal_sim_over_assumption_range": [x / assumption for x in thermal],
        "ideal_direct_coronal_Parker_efficiency_range": direct,
        "ideal_direct_coronal_Parker_sim_over_assumption_range": [x / assumption for x in direct],
        "ideal_direct_coronal_energy_only_efficiency_range": [0.0, 1.0],
        "quiet_corona_Thomson_optical_depth": tau_es,
        "quiet_corona_Thomson_interaction_fraction": -expm1(-tau_es),
        "Thomson_column_length_m": radius,
        "electron_continuum_sweep_efficiency_range": continuum,
        "electron_continuum_sim_over_assumption_range": [x / assumption for x in continuum],
        "cold_electron_scattering_benchmark": {
            "geometry": "Cold radial grey flow using optimistic outward intrinsic plus delivered flux",
            "verdict": "CONFIRMS failure of launch at allowed fluxes",
            "onset_added_flux_W_m2": onset_flux,
            "half_of_total_outward_power_tiring_Gamma": half_gamma,
            "half_of_total_outward_power_tiring_added_flux_W_m2": half_flux,
        },
        "CAK_mass_loading_and_efficiency": "UNVERIFIED: requires atmosphere, spectrum and velocity-gradient dependent opacity",
        "sweep": sweep,
    }


def plot(result):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = result["sweep"]
    radius = [row["spot_radius_over_R_sun"] for row in rows]
    fig, axes = plt.subplots(2, 1, figsize=(7.5, 7), sharex=True, layout="constrained")
    fig.suptitle("Case R hotspot lift")
    axes[0].loglog(radius, [row["electron_eddington_ratio"] for row in rows], color="#126d83")
    axes[0].axhline(1, color="0.45", linestyle="--", label="Electron-scattering threshold")
    axes[0].set_ylabel("Outward flux / Eddington flux")
    axes[0].legend(loc="best")
    for key, label, color in (
        ("photospheric_thermal", "Quiet-Sun deposition sensitivity", "#126d83"),
        ("ideal_direct_coronal_heating", "Full deposition, quiet-Sun base densities", "#ba611c"),
    ):
        values = [[case["lift_efficiency"] for case in row[key]] for row in rows]
        axes[1].fill_between(radius, [min(v) for v in values], [max(v) for v in values],
                             alpha=0.55, color=color, label=label)
    axes[1].axhline(result["design_lift_efficiency"], color="0.45", linestyle="--", label="Design assumption")
    axes[1].set(xscale="log", yscale="log", xlabel="Spot radius / solar radius", ylabel="Lift efficiency")
    axes[1].legend(loc="best")
    for ax in axes:
        ax.grid(True, which="major", alpha=0.2)
    fig.savefig(OUT / "hotspot_lift.png", dpi=160)
    plt.close(fig)


def main():
    result = screen()
    save_json("hotspot_lift", result)
    plot(result)
    low, high = result["photospheric_thermal_efficiency_range"]
    low_ratio, high_ratio = result["photospheric_thermal_sim_over_assumption_range"]
    direct_low, direct_high = result["ideal_direct_coronal_Parker_efficiency_range"]
    print(f"Case R full-power caps start at {result['minimum_full_power_cap_radius_over_R_sun']:.3f} R_sun")
    print(f"Quiet-Sun deposition sensitivity {low:.3g}–{high:.3g}; sim/design {low_ratio:.3g}–{high_ratio:.3g}")
    print(f"Full deposition at quiet-Sun densities: {direct_low:.3g}–{direct_high:.3g}")
    print(f"Cold electron-scattering benchmark: Gamma_e <= {result['electron_eddington_ratio_at_radiance_bound']:.3g}; zero lift")
    threshold = result["conditions_for_design_efficiency_at_radiance_bound"][-1]
    print(f"At full deposition and the radiance ceiling, 0.5 requires n_e={threshold['base_electron_density_m3']:.3g} m^-3 in this closure")
    print(f"{result['verdict']} within the prescription; broader exclusion {result['broader_exclusion_verdict']} / unresolved.")


if __name__ == "__main__":
    main()
