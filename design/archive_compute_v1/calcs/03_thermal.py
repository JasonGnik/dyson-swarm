"""Steady-state gray radiative balances and an unresolved waste-heat spectrum."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq

from common import ureg, Q_, P, phase_radius, read_output, save

constants = P["constants"]
baseline = P["baseline"]
L_SUN = Q_(constants["L_sun_W"], "W")
AU = Q_(constants["AU_m"], "m")
SIGMA = Q_(constants["sigma_SB"], "W / m**2 / K**4")
C_LIGHT = Q_(constants["c_m_s"], "m/s")
H_PLANCK = Q_(1, "planck_constant").to("J s")
K_B = Q_(1, "boltzmann_constant").to("J/K")
REF_T = Q_(28, "degC").to("K")
# Beginning-of-life maximum-power voltage and current slopes from AZUR's 3G30A sheet.
V_MP, I_MP = Q_(2400, "mV"), Q_(1185, "mA")
BETA = (Q_(6.7, "mV/K") / V_MP - Q_(0.57, "mA/K") / I_MP).to("1/K")
ETA_REF = baseline["collector_conversion_eff"]
PV_ALPHA = 0.91
PV_EMISSIVITY = (0.85, 0.85)
FILMS = {
    "absorbing_film": (0.90, 0.85, 0.85),
    "mirror_high_emittance_back": (0.08, 0.04, 0.85),
    "mirror_low_emittance_back": (0.08, 0.04, 0.04),
}
RAD_EMISSIVITY = P["thermal"]["radiator_emissivity"]
RAD_AREAL_DENSITY = Q_(P["thermal"]["radiator_kg_m2"], "kg/m**2")  # Assumed per footprint, including local plumbing.
BASE_RADIUS = Q_(baseline["orbit_radius_AU"], "dimensionless")
TW = Q_(1, "TW")
DISTANCE = Q_(10, "parsec")


def solar_flux(radius_au):
    return (L_SUN / (4 * np.pi * (radius_au * AU)**2)).to("W/m**2")


def efficiency(temperature):
    return float(np.clip(ETA_REF * (1 - (BETA * (temperature - REF_T)).m_as("")), 0, ETA_REF))


def pv_state(flux):
    def residual(kelvin):
        temp = Q_(kelvin, "K")
        return (sum(PV_EMISSIVITY) * SIGMA * temp**4 -
                (PV_ALPHA - efficiency(temp)) * flux).m_as("W/m**2")

    temperature = Q_(brentq(residual, 0, 2000), "K")
    eta = efficiency(temperature)
    return {
        "temperature": temperature,
        "temperature_C": temperature.to("degC"),
        "efficiency": Q_(eta, "").to("percent"),
        "loss_percentage_points": Q_(ETA_REF - eta, "").to("percent"),
        "relative_loss": Q_(1 - eta / ETA_REF, "").to("percent"),
        "electric_output_per_area": eta * flux,
        "waste_heat_per_area": (PV_ALPHA - eta) * flux,
    }


def temperature_limits(flux):
    results = {}
    for celsius in (100, 125, 150):
        temp = Q_(celsius, "degC").to("K")
        eta = efficiency(temp)
        black_exitance = SIGMA * temp**4
        epsilon_sum = (((PV_ALPHA - eta) * flux) / black_exitance).m_as("")
        results[f"{celsius}_C"] = {
            "efficiency_at_limit": Q_(eta, "").to("percent"),
            "required_emissivity_sum": epsilon_sum,
            "max_solar_absorptance_at_nominal_emissivity":
                eta + (sum(PV_EMISSIVITY) * black_exitance / flux).m_as(""),
            "max_solar_absorptance_with_two_black_faces":
                eta + (2 * black_exitance / flux).m_as(""),
            "max_incident_concentration_same_area":
                sum(PV_EMISSIVITY) / epsilon_sum,
            "minimum_unconcentrated_orbit_radius":
                Q_(np.sqrt(epsilon_sum * (solar_flux(1) / flux).m_as("")
                           / sum(PV_EMISSIVITY)), "astronomical_unit"),
            "additional_shaded_two_face_radiator_footprint_per_pv_area":
                max(0, epsilon_sum - sum(PV_EMISSIVITY)) / (2 * RAD_EMISSIVITY),
        }
    return results


def radiator(temperature, waste_power, emitting_faces):
    flux = (emitting_faces * RAD_EMISSIVITY * SIGMA * temperature**4).to("W/m**2")
    footprint = waste_power / flux
    return {
        "temperature": temperature,
        "waste_power": waste_power.to("TW"),
        "net_flux_per_footprint": flux,
        "footprint": footprint.to("km**2"),
        "emitting_area": (emitting_faces * footprint).to("km**2"),
        "mass": (footprint * RAD_AREAL_DENSITY).to("kg"),
    }


def spectrum(temperature, power):
    # Planck spectrum normalized to its bolometric luminosity.
    result = {
        "temperature": temperature,
        "luminosity": power.to("W"),
        "luminosity_fraction_solar": (power / L_SUN).m_as(""),
        "lambda_peak_B_lambda": (Q_(1, "wien_wavelength_displacement_law_constant")
                                  .to("m K") / temperature).to("micrometer"),
        "bolometric_flux": (power / (4 * np.pi * DISTANCE**2)).to("W/m**2"),
    }
    for microns in (12, 22):
        frequency = C_LIGHT / Q_(microns, "micrometer")
        x = (H_PLANCK * frequency / (K_B * temperature)).m_as("")
        planck = 2 * H_PLANCK * frequency**3 / C_LIGHT**2 / np.expm1(x)
        spectral_fraction = np.pi * planck / (SIGMA * temperature**4)
        flux_density = result["bolometric_flux"] * spectral_fraction
        result[f"flux_density_{microns}_um"] = flux_density.to("jansky")
    return result


def run():
    sites = {}
    for radius in sorted({P["comparisons"]["hot_orbit_AU"],
                          *(phase_radius(p).m_as("astronomical_unit") for p in ("phase1", "phase2", "phase3"))}):
        flux = solar_flux(radius)
        sites[f"{radius:g}_AU"] = {
            "solar_flux": flux,
            "pv": pv_state(flux),
            "pv_temperature_limits": temperature_limits(flux),
            "film_temperatures": {
                name: (alpha * flux / ((front + back) * SIGMA))**0.25
                for name, (alpha, front, back) in FILMS.items()
            },
        }

    mission = read_output("01_mission")["phases"]
    collector = read_output("02_collector")["phases"]
    case = collector["phase1"]["hybrid_eol_scenario"]
    local_phase1 = (case["membrane_heat"] + case["gross_dc"] - case["bus_dc"]
                    ) * mission["phase1"]["collector_count"] * P["phase1"]["illumination_availability"]
    phase1 = mission["phase1"]["electrical_at_target"]
    compute_temp = Q_(P["phase1"]["compute_temperature_K"], "K")
    settings = P["thermal"]
    panel_temp = Q_(settings["panel_temperature_K"], "K")
    span = Q_(settings["coolant_span_K"], "K")
    coolant_cp = Q_(settings["coolant_cp_J_kg_K"], "J/kg/K")
    coolant_density = Q_(settings["coolant_density_kg_m3"], "kg/m^3")
    pressure_drop = Q_(settings["pump_pressure_drop_Pa"], "Pa")
    shaft_fraction = (pressure_drop / (coolant_density * coolant_cp * span)
                      / settings["pump_efficiency"]).m_as("")
    heat = phase1 / (1 - shaft_fraction)
    flow = (heat / (coolant_cp * span)).to("kg/s")
    pumps = (heat * shaft_fraction).to("GW")
    reserve = 1 + settings["failed_loop_spare_fraction"]
    transport_mass = (heat * Q_(settings["transport_kg_per_kW"], "kg/kW") * reserve).to("kg")
    installed_panels = radiator(panel_temp, heat * reserve, settings["radiator_faces"])
    converter_eta = 0.40
    phases = {}
    for name in ("phase2", "phase3"):
        fraction = mission[name]["fraction_of_solar_luminosity"].m_as("")
        shell_heat = fraction * L_SUN
        # Effective emitting temperature for one black outward spherical surface.
        shell_temperature = (shell_heat / (4 * np.pi * phase_radius(name)**2 * SIGMA))**0.25
        required_area = (shell_heat / (RAD_EMISSIVITY * SIGMA * compute_temp**4)).to("km**2")
        phases[name] = {
            "assumed_thermalized_fraction": fraction,
            "350_K_signature": spectrum(compute_temp, shell_heat),
            "black_shell_signature_at_baseline_radius": spectrum(shell_temperature, shell_heat),
            "350_K_required_emitting_area": required_area,
        }

    save("03_thermal", {
        "inputs": {
            "pv_reference_efficiency": ETA_REF, "pv_reference_temperature": REF_T,
            "pv_absorptance": PV_ALPHA, "pv_face_emissivities": PV_EMISSIVITY,
            "pv_relative_temperature_derating": BETA,
            "film_alpha_front_epsilon_back_epsilon": FILMS,
            "radiator_emissivity": RAD_EMISSIVITY, "radiator_areal_density": RAD_AREAL_DENSITY,
            "converter_efficiency": converter_eta, "observer_distance": DISTANCE,
        },
        "sites": sites,
        "radiators_per_TW": {
            f"{kelvin}_K": {
                "two_faces": radiator(Q_(kelvin, "K"), TW, 2),
                "one_face": radiator(Q_(kelvin, "K"), TW, 1),
            } for kelvin in (300, 350, 400, 500, 600)
        },
        "phase1": {
            "collector": spectrum(case["temperature"], local_phase1),
            "onboard_compute_and_distribution": spectrum(panel_temp, heat),
            "collector_hardware_temperatures": {key: val["hybrid_eol_scenario"]["temperature"]
                                                for key, val in collector.items()},
            "total_with_onboard_compute": (local_phase1 + heat).to("TW"),
            "compute_radiator": radiator(panel_temp, phase1, settings["radiator_faces"]),
            "installed_compute_radiator": installed_panels,
            "heat_transport": {
                "compute_hot_side_temperature": compute_temp,
                "aggregate_coolant_flow": flow, "pump_power_from_bus_reserve": pumps,
                "hardware_mass": transport_mass, "design_heat_load_including_pumps": heat,
            },
            "converter_radiator_at_500_K":
                radiator(Q_(500, "K"), phase1 * (1 / converter_eta - 1), 2),
        },
        "high_coverage_scenarios": phases,
    })

    radii = np.geomspace(0.25, 2.0, 180)
    fluxes = solar_flux(radii)
    fig, ax = plt.subplots(figsize=(8.5, 5.1), layout="constrained")
    for name, (alpha, front, back) in FILMS.items():
        temperature = (alpha * fluxes / ((front + back) * SIGMA))**0.25
        ax.plot(radii, temperature.m_as("K"), label=name.replace("_", " ").capitalize())
    ax.plot(radii, [pv_state(flux)["temperature"].m_as("K") for flux in fluxes],
            label="PV with temperature derating", linewidth=2.5)
    ax.axhspan(Q_(100, "degC").m_as("K"), Q_(150, "degC").m_as("K"),
               color="#997300", alpha=0.13, label="PV temperature limits")
    ax.axvline(BASE_RADIUS.magnitude, color="0.55", linestyle=":")
    ax.axvline(P["phase1"]["orbit_radius_AU"], color="0.55", linestyle=":")
    ax.set(xlabel="Heliocentric radius (AU)", ylabel="Equilibrium temperature (K)",
           title="Sun-facing films with both faces radiating to space")
    ax.legend(frameon=False)
    ax.grid(alpha=0.2)
    fig.savefig(Path(__file__).resolve().parent / "out" / "03_temperature_vs_radius.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    run()
