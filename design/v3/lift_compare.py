"""Solar lift screening. Run with .venv-dyson/bin/python v3/lift_compare.py."""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import yaml
from scipy.constants import c, e, epsilon_0, m_e, m_p, h, k, mu_0

HERE = Path(__file__).resolve().parent
SOLAR = yaml.safe_load((HERE.parent / "params.yaml").read_text())["constants"]
GM, R, L_SUN = (SOLAR[key] for key in ("GM_sun_m3_s2", "R_sun_m", "L_sun_W"))
DISTANCE = 0.4 * SOLAR["AU_m"]
BINDING = GM / R
SPEED = 400e3  # common terminal wind speed, illustrative
WORK = BINDING + SPEED**2 / 2
FLUX = L_SUN / (4 * math.pi * DISTANCE**2)
REFERENCE_POWER = 1e21  # intercepted sunlight, normalization only
RF_HZ = 200e6
LASER_HZ = c / 1.06e-6
HEIGHT = 0.10 * R
APERTURE = 5e3
PV = 0.25  # JPL array-level benchmark around 1 AU, extrapolation unverified
LINK = 0.80  # assumed usable beam fraction
RF_DC = 0.50  # scenario, separate from the gyrotron evidence
LASER_DC = 0.20
MASS_PER_ELECTRON = m_p  # pure H slab


def plasma_hz(n):
    return math.sqrt(n * e**2 / (epsilon_0 * m_e)) / (2 * math.pi)


def free_free_tau(n, temperature, length, frequency, gaunt=10):
    """H plasma, unmagnetized, cgs prefactor with SI arguments converted."""
    n_cm3 = n * 1e-6
    alpha_cm = (3.692e8 * gaunt * n_cm3**2 * temperature**-0.5
                * frequency**-3 * -math.expm1(-h * frequency / (k * temperature)))
    return alpha_cm * length * 100


def column(n, temperature, depth, conduction_length, deposited, supply_speed):
    """Fixed-state heat and mass limit per unit open-field cross section."""
    thin_loss = n**2 * 1e-35 * depth  # illustrative effective Lambda, W m^3
    # Integrate classical Spitzer conduction with a cold lower boundary.
    conduction = (2 / 7) * 1e-11 * temperature**3.5 / conduction_length
    supply = MASS_PER_ELECTRON * n * supply_speed
    budget = max(deposited - thin_loss - conduction, 0)
    wind_flux = min(budget, supply * WORK)
    return dict(n_e_m3=n, temperature_K=temperature, absorption_depth_m=depth,
                conduction_length_m=conduction_length, supply_speed_m_s=supply_speed,
                heat_W_m2=deposited, radiation_W_m2=thin_loss,
                conduction_W_m2=conduction, wind_W_m2=wind_flux,
                supply_kg_m2_s=supply, heat_to_lift=wind_flux / deposited,
                rtv_static_apex_K=1400 * (20 * n * k * temperature
                                           * conduction_length * 100)**(1/3))


def mechanism(form, chain, eta, status, speed=SPEED):
    energy = BINDING + speed**2 / 2
    overall = None if chain is None or eta is None else chain * eta
    return dict(power_form=form, eta_chain=chain, eta_delivered=eta,
                eta_sunlight=overall, v_inf_m_s=speed, specific_work_J_kg=energy,
                mdot_at_reference_kg_s=None if overall is None else
                REFERENCE_POWER * overall / energy, status=status)


def beam(frequency, diameter):
    wavelength = c / frequency
    radius = 1.22 * wavelength * DISTANCE / diameter
    return dict(frequency_Hz=frequency, wavelength_m=wavelength, aperture_m=diameter,
                first_null_radius_m=radius, first_null_diameter_m=2 * radius)


def compare():
    # Sensitivity states, not a posterior or solutions of the wind equations.
    columns = {
        "low": column(5e13, 1.5e6, 3e7, 5e7, 150, 2e3),
        "central": column(1e14, 1.2e6, 5e7, 7e7, 300, 5e3),
        "high": column(1.7e14, 1.0e6, 7e7, 1e8, 450, 8e3),
    }
    rf_cases = {}
    for name, state in columns.items():
        n, temperature, depth = (state[key] for key in
                                 ("n_e_m3", "temperature_K", "absorption_depth_m"))
        cutoff = plasma_hz(n)
        tau = free_free_tau(n, temperature, depth, RF_HZ)
        absorbed = -math.expm1(-tau) if RF_HZ > cutoff else 0
        result = mechanism("200 MHz radio", PV * RF_DC * LINK,
                           absorbed * state["heat_to_lift"], "UNVERIFIED scenario")
        rf_cases[name] = dict(result, tau=tau, absorbed=absorbed, plasma_Hz=cutoff,
                              incident_RF_W_m2=state["heat_W_m2"] / absorbed if absorbed else None)
    state = columns["central"]
    rf = rf_cases["central"]
    laser_tau = free_free_tau(state["n_e_m3"], state["temperature_K"],
                              state["absorption_depth_m"], LASER_HZ)
    # Matloff scenario D, evaluated with the common binding energy.
    matloff_rate = 0.03 * (GM / SOLAR["G_m3_kg_s2"]) / (600e6 * 365.25 * 86400)
    mechanisms = {
        "photospheric_mirror": mechanism("reflected sunlight", 0.9 * 0.85,
                                         6e-6, "local v2 upper case, binding only", 0),
        "coronal_thermal_wind": dict(
            mechanism("heat in open field", None, state["heat_to_lift"],
                      "UNVERIFIED absorber-independent scenario"),
            mdot_at_reference_absorbed_heat_kg_s=REFERENCE_POWER * state["heat_to_lift"] / WORK),
        "radio_free_free": rf,
        "laser_free_free": dict(mechanism("1.06 micron laser", PV * LASER_DC * LINK,
                                          -math.expm1(-laser_tau) * state["heat_to_lift"],
                                          "free-free channel only, fixed-state proxy"),
                                tau=laser_tau),
        "electron_cyclotron": mechanism("resonant RF", PV * RF_DC * LINK, None,
                                        "UNVERIFIED mode access/absorption"),
        "ion_cyclotron": mechanism("locally launched plasma waves", None, None,
                                   "UNVERIFIED launcher and damping"),
        "huff_n_puff": mechanism("pulsed electrical", PV, None,
                                  "UNVERIFIED coupling, no point estimate"),
        "ring_or_pinch": mechanism("electrical", PV, None,
                                   "UNVERIFIED coupling, no point estimate"),
        "direct_electric_ceiling": mechanism("electrical", PV, 1,
                                             "energy ceiling, quasi-neutral coupling unknown"),
        "matloff_photospheric_scenario_D": dict(
            mechanism("collimated laser/maser", PV * LASER_DC * LINK,
                      BINDING * matloff_rate / 6.1e25,
                      "inferred published scenario with arithmetic errors, binding only", 0),
            published_delivered_W=6.1e25, inferred_published_mdot_kg_s=matloff_rate),
        "svoronos_lift": mechanism("unspecified in accessible text", None, None,
                                   "UNVERIFIED lift coupling"),
        "caplan_ceiling": mechanism("ideal delivered energy", 1, 1,
                                    "binding-only idealization", 0),
        "shkadov": mechanism("redirected photons", None, 0, "zero induced lift", 0),
    }
    mechanisms["shkadov"].update(eta_sunlight=0, mdot_at_reference_kg_s=0,
                                  photon_momentum_reference_N=REFERENCE_POWER / c)
    fields = []
    for field in (1e-4, 1e-3, 1e-2):  # illustrative 1, 10, 100 G
        fields.append(dict(B_T=field, electron_Hz=e * field / (2 * math.pi * m_e),
                           proton_Hz=e * field / (2 * math.pi * m_p),
                           loop_ampere_turns=2 * (R + HEIGHT) * field / mu_0))
    for key in ("electron_cyclotron", "ion_cyclotron"):
        # Conditional on all delivered waves thermalizing in the central column.
        mechanisms[key]["central_thermalization_eta_delivered_ceiling"] = state["heat_to_lift"]
    mechanisms["electron_cyclotron"]["central_thermalization_eta_sunlight_ceiling"] = (
        PV * RF_DC * LINK * state["heat_to_lift"]
    )
    for key in ("huff_n_puff", "ring_or_pinch"):
        mechanisms[key]["steady_external_energy_eta_delivered_ceiling"] = 1
        mechanisms[key]["steady_external_energy_eta_sunlight_ceiling"] = PV
    reference_area = REFERENCE_POWER * rf["eta_chain"] / rf["incident_RF_W_m2"]
    rf_beam = beam(RF_HZ, APERTURE)
    footprint = math.pi * rf_beam["first_null_radius_m"]**2
    shell_area = 4 * math.pi * (R + HEIGHT)**2
    historic_rate = 6.5e21 / (365.25 * 86400)  # secondary report, metric tons assumed
    caplan_target = 1e12  # Caplan section 3.2 order-of-magnitude target
    tile_area = 1e6
    tile_flux = tile_area * FLUX * rf["eta_chain"] / footprint
    required_area = caplan_target * WORK / state["wind_W_m2"]
    return dict(illustrative_chromosphere=dict(n_e_m3=1e16,
                    ordinary_mode_cutoff_Hz=plasma_hz(1e16)),
                criswell_secondary_UNVERIFIED=dict(mdot_kg_s=historic_rate,
                    binding_only_minimum_W=BINDING * historic_rate,
                    binding_only_minimum_fraction_Lsun=BINDING * historic_rate / L_SUN),
                caplan_reference_target=dict(mdot_kg_s=caplan_target,
                    central_linear_extrapolation_sunlight_W=caplan_target * WORK / rf["eta_sunlight"],
                    central_required_open_area_m2=required_area,
                    central_required_open_area_over_full_shell=required_area / shell_area),
                illustrative_collector_tile=dict(area_m2=tile_area,
                    array_only_mass_kg=tile_area * 338 / 150,
                    emitted_RF_W=tile_area * FLUX * PV * RF_DC,
                    reference_tile_count=REFERENCE_POWER / (tile_area * FLUX),
                    mean_target_RF_W_m2_in_first_null=tile_flux,
                    tiles_per_footprint_for_central_flux=rf["incident_RF_W_m2"] / tile_flux),
                reference_sunlight_W=REFERENCE_POWER, binding_J_kg=BINDING, work_J_kg=WORK,
                cases=mechanisms, columns=columns, radio_cases=rf_cases, fields=fields,
                rf_beam=rf_beam, laser_beam=beam(LASER_HZ, 1),
                deposition_height_m=HEIGHT, solar_flux_W_m2=FLUX,
                pv_array_areal_density_kg_m2=338 / 150,
                pv_output_W_m2=FLUX * PV, emitted_RF_W_m2=FLUX * PV * RF_DC,
                incident_target_RF_per_collector_m2_W=FLUX * rf["eta_chain"],
                central_illuminated_area_at_reference_m2=reference_area,
                reference_collector_area_m2=REFERENCE_POWER / FLUX,
                central_supply_if_all_surface_open_kg_s=shell_area * state["supply_kg_m2_s"],
                direct_electric_proton_equivalent_V=m_p * WORK / e,
                direct_electric_proton_equivalent_A_per_kg_s=e / m_p,
                wind_reference_kg_s=1e9, wind_reference_work_W=1e9 * WORK,
                solar_binding_only_limit_kg_s=L_SUN / BINDING)


def plot(results, path):
    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 5), layout="constrained")
    cases = results["cases"]
    keys = ["laser_free_free", "photospheric_mirror", "radio_free_free",
            "direct_electric_ceiling", "caplan_ceiling"]
    left.barh(["Laser free-free", "v2 mirror upper case", "Radio free-free",
               "Ideal electrical ceiling", "Caplan ideal ceiling"],
              [cases[key]["eta_sunlight"] for key in keys], color="#276c88")
    left.set_xscale("log")
    left.set_xlabel("Sunlight to escaping-flow work")
    left.set_title("Screening cases and ceilings")
    left.grid(axis="x", alpha=0.25)
    bottom = np.zeros(3)
    states = list(results["columns"].values())
    for key, label, color in [
        ("radiation_W_m2", "Coronal radiation", "#d9795b"),
        ("conduction_W_m2", "Downward conduction", "#e1ae53"),
        ("wind_W_m2", "Escaping flow", "#276c88"),
    ]:
        fractions = np.array([min(s[key] / s["heat_W_m2"], 1 - b)
                              for s, b in zip(states, bottom)])
        right.bar(["Low", "Central", "High"], fractions, bottom=bottom, label=label,
                  color=color)
        bottom += fractions
    right.bar(["Low", "Central", "High"], 1 - bottom, bottom=bottom,
              label="Unallocated at fixed state", color="#cbced3")
    right.set_ylabel("Fraction of absorbed heat")
    right.set_title("Open-field column sensitivity")
    right.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=2)
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main():
    output = HERE / "out"
    output.mkdir(exist_ok=True)
    results = compare()
    (output / "lift_compare.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
    plot(results, output / "lift_compare.png")


if __name__ == "__main__":
    main()
