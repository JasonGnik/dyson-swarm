"""Run with ../../design/.venv-dyson/bin/python speedup.py. No network needed."""
from dataclasses import dataclass, replace
from math import asin, atan2, cos, log, pi, sin, sqrt
from pathlib import Path
import json

import numpy as np
from pint import UnitRegistry
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

Q = UnitRegistry().Quantity
HERE = Path(__file__).resolve().parent
# Same constants as caplan_first_order.py. See sources.md for data provenance.
GM = Q(1.32712440018e20, "m^3/s^2")
G = Q(6.67430e-11, "m^3/kg/s^2")
M = GM / G
R = Q(6.957e8, "m")
L = Q(3.828e26, "W")
C = Q(299792458, "m/s")
AU = Q(149597870700, "m")
YEAR = Q(365.25, "day").to("s")
T = (1e6 * YEAR).m
LY = (C * YEAR).to("m").m
D = 4.37 * LY
E = (GM / R).to("J/kg")
VE = (2 * E)**0.5
TD = (R**3 / GM)**0.5
TK = (M * E / L).to("s")
FLOW = (L / E).to("kg/s")
MS = M.to("kg").m
LIGHT = C.m
V0 = 0.004 * C
VB = (GM / AU)**0.5
F_HE = 0.25
F_H = 0.7438
Y_HE = 0.2423
BUDGET = 0.1
EPS = 0.1
C_EFF = 0.1  # Selected engineering scenario, also evaluated at the ideal ceiling.
EARTH_FLUX_FLOOR = 0.95
EP_LIMITS = (0.01, 0.05)
# JPL short-interval J2000 elements, rounded to the precision needed here.
ELEMENTS = {
    "Mercury": (0.3871, 0.2056, 7.005), "Venus": (0.7233, 0.0068, 3.395),
    "Earth": (1.0000, 0.0167, 0.0), "Mars": (1.5237, 0.0934, 1.850),
    "Jupiter": (5.2029, 0.0484, 1.304), "Saturn": (9.5367, 0.0539, 2.486),
    "Uranus": (19.1892, 0.0473, 0.773), "Neptune": (30.0699, 0.0086, 1.770),
}

# AME2020 neutral atoms. Atomic masses include electron/positron accounting.
H, HE, C12 = (Q(m, "unified_atomic_mass_unit") for m in (1.007825031898, 4.00260325413, 12))
Q_ALPHA = ((3 * HE - C12) * C**2).to("MeV")
Q_H = ((4 * H - HE) * C**2).to("MeV")
Q_HE_KG = (Q_ALPHA / (3 * HE)).to("J/kg")
ME = Q(0.51099895069, "MeV")   # CODATA electron rest energy
END_O14 = Q(5.144364 - 2.312798, "MeV") - 2 * ME
END_O15 = Q(2.8556 - 0.1014381, "MeV") - 2 * ME  # Parent minus daughter mass excess


def beta_mean(endpoint):
    """Allowed positron phase space. Neglect Coulomb and subdominant branches."""
    def density(energy):
        kinetic = endpoint.m - energy
        return energy**2 * (kinetic + ME.m) * sqrt(kinetic * (kinetic + 2 * ME.m))
    return Q(quad(lambda en: en * density(en), 0, endpoint.m)[0]
             / quad(density, 0, endpoint.m)[0], "MeV")


NEUTRINOS = beta_mean(END_O14) + beta_mean(END_O15)
Q_H_KG = ((Q_H - NEUTRINOS) / (4 * H)).to("J/kg")
MIX_Q = F_H * (Q_H_KG + (HE / (4 * H)).to("").m * Q_HE_KG) + Y_HE * Q_HE_KG
NU_MASS_FRACTION = (F_H * NEUTRINOS / (4 * H * C**2)).to("").m
ASH_MASS_FRACTION = 1 - (MIX_Q / C**2).to("").m - NU_MASS_FRACTION
CNO = F_H * sum(a * 10**(abundance - 12) for a, abundance in [(12, 8.46), (14, 7.83), (16, 8.69)])
CYCLE = Q((70.621 + 122.266) / log(2), "s")
CAT_RATE = 4 / (CYCLE * ((14 * 70.621 + 15 * 122.266) / (70.621 + 122.266)))
DECL = -np.deg2rad(60 + 50/60 + 13.673/3600)
RA = np.deg2rad(15 * (14 + 39/60 + 40.2068/3600))
OBL = np.deg2rad(84381.412 / 3600)
LAT = asin(sin(DECL) * cos(OBL) - cos(DECL) * sin(OBL) * sin(RA))
G3 = Q(17.368, "arcsecond").to("radian").m / YEAR.m
EARTH_E = ELEMENTS["Earth"][1]
EARTH_G = GM.m / AU.m**2
EARTH_V = VB.to("m/s").m
STARK = 1.5 / EARTH_V
HORIZONS = ("1_Myr", "10_Myr", "accelerate_only", "accelerate_and_brake")
PROJECTIONS = {"in_plane": 1.0, "polar": 0.0, "Alpha_Cen": cos(LAT)}


@dataclass(frozen=True)
class Engine:
    label: str
    grade: str
    exhaust: float  # m/s or asymptotic momentum per kg of stellar mass spent
    loss: float     # kg/s
    photon: float = 0.0  # initial net photon thrust in N
    power_law: float = 3.3  # gross lifting follows L/(GM/R)
    velocity_law: float = 0.0
    external_stock: float = 0.0

    fixed_lift_cost_share: float = 0.0
    fusion_lift_charge: float = 0.0  # J per kg feed at present solar mass

    def flow_factor(self, x):
        # A fixed return-jet cost scales differently from the changing binding energy.
        share = self.fixed_lift_cost_share
        return x**self.power_law / (1 - share + share * x**-0.2)

    def momentum(self, x):
        if self.fusion_lift_charge:
            k = (MIX_Q.m - self.fusion_lift_charge * x**0.2) / LIGHT**2
            return LIGHT * sqrt(k * (k + 2 * ASH_MASS_FRACTION))
        return self.exhaust * x**self.velocity_law

    def acceleration(self, x):
        return (self.loss * self.momentum(x) * self.flow_factor(x)
                + self.photon * x**3.5) / (MS * x)


def mass_engine(label, grade, v, loss, **kwargs):
    return Engine(label, grade, v.to("m/s").m, loss.to("kg/s").m, **kwargs)


def solar_outflow(label, grade, efficiency):
    return mass_engine(label, grade, VE, EPS * efficiency * FLOW / 2,
                       power_law=3.3, velocity_law=0.1)


def main():
    ret = F_HE * V0 / (1 - F_HE)
    ret_cost = ((1 - F_HE) * ret**2 / 2).to("J/kg")
    jet_cost = (F_HE * V0**2 / 2).to("J/kg")
    he_fusion = F_HE * Q_HE_KG
    leftover = he_fusion - ret_cost - jet_cost
    eq7 = mass_engine("Eq. 7 all exhaust, 10%", "D", V0, EPS * FLOW)
    eq7_full = mass_engine("Eq. 7 all exhaust, 100%", "D", V0, FLOW)
    fixed_cost = (ret_cost / (E + ret_cost)).to("").m
    base = mass_engine("Corrected He baseline, 10%", "D", V0,
                       F_HE * EPS * L / (E + ret_cost), fixed_lift_cost_share=fixed_cost)
    corrected_full = mass_engine("Corrected He, 100%", "D", V0,
                                 F_HE * L / (E + ret_cost), fixed_lift_cost_share=fixed_cost)
    he = mass_engine("Fusion pays for return", "D", V0, F_HE * EPS * FLOW)
    low_lift = mass_engine("10% lift efficiency, corrected He", "D", V0,
                           F_HE * EPS * L / (E / C_EFF + ret_cost),
                           fixed_lift_cost_share=(ret_cost / (E / C_EFF + ret_cost)).to("").m)
    nozzle_eta = 0.25
    # Exact relativistic two-body momentum with equal/opposite jets and finite ash rest mass.
    helium_ash = F_HE * (C12 / (3 * HE)).to("").m
    returned = 1 - F_HE

    def he_nozzle(eta):
        total_energy = helium_ash + returned + eta * (he_fusion / C**2).to("").m
        momentum = LIGHT * sqrt((total_energy**2 - (helium_ash + returned)**2)
                                * (total_energy**2 - (helium_ash - returned)**2)) / (2 * total_energy)
        return mass_engine("He nozzle and fusion return", "D", Q(momentum / F_HE, "m/s"),
                           F_HE * EPS * FLOW)

    nozzle = he_nozzle(nozzle_eta)
    nozzle_proper_speed = nozzle.exhaust * F_HE / helium_ash
    loop = (0.01 * leftover / E).to("").m
    # Recycling into the lift region adds stellar coupling and feedback beyond the D pusher.
    boot = mass_engine("He feedback, 1% net recycling", "E", V0,
                       he.loss * Q(1 / (1 - loop), "kg/s"))
    # Use ash rest mass and relativistic momentum consistently for both full-burn cases.
    k = (nozzle_eta * MIX_Q / C**2).to("").m
    h_burn = mass_engine("H+He nozzle, sunlight lifts", "E",
                         C * sqrt(k * (k + 2 * ASH_MASS_FRACTION)), EPS * FLOW)
    # Conditional bound: a chosen one-luminosity cap on lift work, not stellar stability.
    # At mdot=M/t_KH, L/mdot=GM/R, hence full capture would offset all lift.
    # Here use 10% capture to preserve direct Earth illumination geometry.
    # v/c uses the relativistic energy-to-momentum expression.
    effective_kinetic = MIX_Q - (1 - EPS) * E
    k = (effective_kinetic / C**2).to("").m
    specific_momentum = C * sqrt(k * (k + 2 * ASH_MASS_FRACTION))
    physical = mass_engine("Fastest physical in model (polar)", "E",
                           specific_momentum, M / TK, fusion_lift_charge=((1 - EPS) * E).m)
    thermal_margin = mass_engine("Full burn, 10 KH mass-loss margin", "E",
                                 specific_momentum, M / (10 * TK), fusion_lift_charge=((1 - EPS) * E).m)
    plausible = solar_outflow("No-fusion polar outflow", "C", C_EFF)
    c_ceiling = solar_outflow("Solar outflow, ideal C-family ceiling", "C*", 1)
    shkadov = Engine("Shkadov, hemispherical cap", "B", 0, 0, (L / (4 * C)).to("N").m)
    # The hybrid reserves 10% of the original light for lifting and uses
    # the separate hemispherical cap. Beam pumps and shadows are idealized.
    hybrid = Engine("Corrected He plus separate Shkadov", "D", base.exhaust,
                    base.loss, shkadov.photon, fixed_lift_cost_share=fixed_cost)
    photon = Engine("Ideal outgoing photon beam, 10%", "C", 0, 0, (EPS * L / C).to("N").m)
    antimatter = Engine("Antimatter photon beam, ideal solar factory", "E", 0, 0,
                        (EPS * L / C).to("N").m)
    sw = Q(1e9, "kg/s")  # Caplan EM comparison
    gamma = 1 + (L / (sw * C**2)).to("").m
    wind_em = mass_engine("Solar-wind EM, 100%", "C", C * sqrt(gamma**2 - 1), sw, power_law=0)
    gamma_c = 1 + (EPS * L / (sw * C**2)).to("").m
    wind_em_c = mass_engine("Solar-wind EM, 10%", "C", C * sqrt(gamma_c**2 - 1), sw, power_law=0)
    wind_he = mass_engine("Natural wind helium", "D", V0, Q(1e8, "kg/s"), power_law=0)
    # Optical thrust proxy for 10% redirected via a scaled passive geometry.
    passive_c = Engine("Scaled Shkadov, 10% interception", "B", 0, 0,
                       (EPS * (1 - EPS) * L / C).to("N").m)
    mj = (Q(126712764.1, "km^3/s^2") / G).to("kg")
    vj = (GM / (ELEMENTS["Jupiter"][0] * AU))**0.5
    j_energy = (mj * (vj**2 + VE**2) / 2).to("J")
    jupiter = mass_engine("Mined Jupiter, ideal 10% solar", "E", VE,
                          (EPS * L * mj / j_energy).to("kg/s"),
                          power_law=0, external_stock=mj.m)
    baseline = base.acceleration(1)
    engines = [base, eq7, eq7_full, corrected_full, low_lift, he, nozzle, boot, h_burn,
               plausible, c_ceiling, physical, thermal_margin, shkadov, hybrid, photon, antimatter,
               wind_em, wind_em_c, wind_he, passive_c, jupiter]
    rows = {e.label: mission(e, baseline, eq7.acceleration(1)) for e in engines}

    # Solve the mission-dependent polar eccentricity limit at fixed specific exhaust.
    def polar_braking_delta(scale):
        throttled = replace(physical, loss=physical.loss * scale)
        run = mission(throttled, baseline, eq7.acceleration(1))["accelerate_and_brake"]
        return run["planet_screen"]["earth_polar_delta_e_J2000_screen"]

    polar_brake_scale = brentq(lambda scale: polar_braking_delta(scale) - 0.01, 0.01, 1)
    # Read the reference output, avoiding execution of its out-of-scope writer.
    prior = json.loads((HERE.parent / "out/caplan_first_order.json").read_text())
    # Use purely relative tolerance for accelerations many orders below the default atol.
    assert np.isclose(eq7_full.acceleration(1), prior["eq7_check_a_eps1_v0p004c"], rtol=1e-8, atol=0)
    assert np.isclose(ret.to("km/s").m, prior["active"][1]["counterjet_speed_needed_km_s"])
    ref_he = prior["active"][1]
    assert np.isclose(baseline, ref_he["a_m_s2"] * EPS / ref_he["P_total_over_L"], rtol=1e-8, atol=0)
    assert rows[physical.label]["accelerate_and_brake"]["planet_screen"]["polar_bound_proxy_pass"]
    assert rows[plausible.label]["accelerate_and_brake"]["planet_screen"]["earth_flux_pass"]

    approach = alpha_cen()
    diagnostics = {
        "lift_J_kg": E.m, "escape_km_s": VE.to("km/s").m, "gross_lift_at_L_kg_s": FLOW.m,
        "sun_mass_kg": MS, "L_over_c_N": (L / C).to("N").m,
        "baseline_thrust_N": baseline * MS,
        "maximum_station_reflection_over_baseline_thrust": (2 * L / C / Q(baseline * MS, "N")).to("").m,
        "return_special_lift_min_J_per_N_s": VE.to("m/s").m,
        "polar_strict_braking_a_m_s2": physical.acceleration(1) * polar_brake_scale,
        "physical_stage_gains": [(E + ret_cost).m / E.m, 1/F_HE, 1/EPS, specific_momentum.m/V0.m],
        "plausible_stage_gains": [he.acceleration(1) / baseline, nozzle.acceleration(1) / he.acceleration(1)],
        "He_nozzle_efficiency_sensitivity": {str(eta): {
            "a_m_s2": he_nozzle(eta).acceleration(1),
            "gain_vs_corrected": he_nozzle(eta).acceleration(1) / baseline}
            for eta in (0.05, 0.1, 0.25, 0.5)},
        "return_km_s": ret.to("km/s").m,
        "old_return_momentum_fraction": (0.0001 * C / ret).to("").m,
        "return_over_lift_power": (ret_cost / E).to("").m,
        "return_over_He_fusion": (ret_cost / he_fusion).to("").m,
        "jet_over_He_fusion": (jet_cost / he_fusion).to("").m,
        "alpha_MeV": Q_ALPHA.m, "H_gross_MeV": Q_H.m, "H_neutrino_MeV": NEUTRINOS.m,
        "He_J_kg": Q_HE_KG.m, "H_J_kg": Q_H_KG.m, "mixed_J_kg": MIX_Q.m,
        "pure_He_v_ideal_c": ((2 * Q_HE_KG)**0.5 / C).to("").m,
        "pure_H_v_ideal_c": ((2 * Q_H_KG)**0.5 / C).to("").m,
        "He_nozzle_v_km_s": LIGHT / 1e3 / sqrt(1 + (LIGHT / nozzle_proper_speed)**2),
        "He_nozzle_return_v_km_s": LIGHT / 1e3 / sqrt(
            1 + (LIGHT * returned / (nozzle.exhaust * F_HE))**2),
        "pure_H_v_relativistic_c": sqrt(1 - (1 + Q_H_KG.m /
            (LIGHT**2 * (HE / (4 * H)).to("").m))**-2),
        "CNO_native_residence_h": (F_H / (CAT_RATE * CNO)).to("hour").m,
        "feedback_loop_gain": loop, "feedback_critical_net_fraction": (E / leftover).to("").m,
        "physical_fusion_power_over_L": (MIX_Q / E).to("").m,
        "physical_net_fusion_to_lift_fraction": ((1 - EPS) * E / MIX_Q).to("").m,
        "CNO_mass_fraction": CNO, "CNO_cycle_s": CYCLE.m,
        "H_burn_kg_per_kg_catalyst_s": CAT_RATE.to("1/s").m,
        "CNO_inventory_sunlight_case_kg": (F_H * EPS * FLOW / CAT_RATE).to("kg").m,
        "CNO_inventory_physical_case_kg": (F_H * M / TK / CAT_RATE).to("kg").m,
        "CNO_unenriched_to_inventory_kg_physical": (F_H * M / TK / CAT_RATE / CNO).to("kg").m,
        "CNO_single_pass_H_burn_fraction": (CNO * CAT_RATE * CYCLE / F_H).to("").m,
        "dynamical_hours": TD.to("hour").m, "KH_Myr": TK.m / T,
        "thermal_flow_Msun_yr": YEAR.m / TK.m,
        "flux_after_10pct": [0.9**6, 0.9**5.5], "lifetime_multiplier_after_10pct": [0.9**-2.5, 0.9**-3],
        "Neptune_gravity_m_s2": (GM / (ELEMENTS["Neptune"][0] * AU)**2).to("m/s^2").m,
        "planet_elements": ELEMENTS, "target": approach,
        "rocket_delta_v_km_s": {str(f): {
            e.label: e.exhaust * -log(1-f) / 1e3 for e in (base, nozzle, h_burn, physical)}
            for f in (0.01, 0.1, 0.25, 0.5)},
        "wind_EM_speed_c": sqrt(1 - gamma**-2),
        "natural_wind_mechanical_over_L": (4 * pi * AU**2 * Q(1.5e-3, "W/m^2") / L).to("").m,
        "jupiter": {"escape_from_circular_orbit_J": (mj * vj**2 / 2).to("J").m,
                    "eject_at_vesc_sun_J": j_energy.m, "delta_v_m_s": (mj / M * VE).to("m/s").m,
                    "years_at_10pct_solar": (j_energy / (EPS * L) / YEAR).to("").m,
                    "max_reflex_rearrangement_m_s": (mj / M * vj).to("m/s").m,
                    "thrust_gain_at_10pct_solar_ideal": (EPS * L / j_energy * mj * VE / M
                                                        / Q(baseline, "m/s^2")).to("").m},
    }
    tiers = {"Baseline": base.label, "Fastest plausible": nozzle.label,
             "Stretch": h_burn.label, "Fastest physically allowed in the model": physical.label}
    for label in tiers.values():
        rows[label]["earth_circular_initial_de_per_Myr"] = {
            geometry: STARK * projection * rows[label]["a_m_s2"] * T
            for geometry, projection in PROJECTIONS.items()}
    report = {"tiers": tiers, "cases": rows, "physics": diagnostics,
              "orbit_integration": planet_numerical(),
              "earth_1_Myr_constant_limits": constant_limits(T)}
    assert np.isclose(np.prod(diagnostics["physical_stage_gains"]), physical.acceleration(1) / baseline)
    assert np.isclose(np.prod(diagnostics["plausible_stage_gains"]), nozzle.acceleration(1) / baseline)
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    (out / "speedup.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    write_summary(report, out / "speedup.md")
    print(f"Wrote {len(rows)} cases to {out / 'speedup.json'} and speedup.md")


def alpha_cen():
    # Kervella et al. Table 2 gives ICRS data at epoch 1991.25.
    distance = Q(1000 / 747.17, "parsec").to("m")
    vt = distance * Q(sqrt(3619.9**2 + 693.8**2), "milliarcsecond").to("radian").m / YEAR
    vr = Q(-22.332, "km/s")
    speed = sqrt(vt.to("km/s").m**2 + vr.m**2)
    closest_t = (-distance * vr / Q(speed**2, "km^2/s^2")).to("s")
    return {"astrometry_epoch": 1991.25, "initial_distance_ly": distance.m / LY,
            "transverse_projection": cos(LAT), "ecliptic_lat_deg": np.rad2deg(LAT), "tangential_km_s": vt.to("km/s").m,
            "radial_km_s": vr.m, "closest_yr": closest_t.m / YEAR.m,
            "closest_ly": distance.m / LY * vt.to("km/s").m / speed,
            "LSR_solar_peculiar_km_s": sqrt(11.1**2 + 12.24**2 + 7.25**2)}


def stark_excursion(phase, projection):
    """Polar scalar excursion or a conservative bound for the tilted case."""
    if not projection:
        return EARTH_E * (1 - cos(min(phase, pi/2)))
    amplitude = sqrt(1 - EARTH_E**2) * projection
    phase = min(phase, pi - atan2(amplitude, EARTH_E))
    return EARTH_E * (1 - cos(phase)) + amplitude * sin(phase)


def constant_limits(duration):
    # A single fixed apsidal frequency bounds the response to a step, without dissipation.
    response = 2 * sin(min(G3 * duration, pi) / 2) / G3
    return {geometry: {str(limit): {
        "undamped_m_s2": (brentq(lambda phase: stark_excursion(phase, projection) - limit, 0, pi)
                          / (STARK * duration)
                          if stark_excursion(pi, projection) > limit else None),
        "g3_step_m_s2": (limit / (STARK * response * projection) if projection else None)}
        for limit in EP_LIMITS} for geometry, projection in PROJECTIONS.items()}


def orbital_screen(peak, end_mass, phase, duration, reversal):
    # The polar secular bound follows conservation of the z projections of
    # angular momentum and eccentricity in the singly averaged Stark problem.
    polar = {}
    for name, (semimajor, eccentricity, inc) in ELEMENTS.items():
        bound = sqrt(eccentricity**2 + (1 - eccentricity**2) * sin(np.deg2rad(inc))**2)
        max_r = semimajor * AU.m * (1 + bound) / end_mass
        ratio = peak / (GM.m * end_mass / max_r**2)
        polar[name] = {"e_bound": bound, "peak_a_over_g_at_aphelion": ratio}
    orbits = list(ELEMENTS.items())
    disjoint = all(inner[0] * (1 + polar[inner_name]["e_bound"]) <
                   outer[0] * (1 - polar[outer_name]["e_bound"])
                   for (inner_name, inner), (outer_name, outer) in zip(orbits, orbits[1:]))
    # Separate orbital-period terms from the secular excursion and use signed burn phase.
    local_ratio = peak / (EARTH_G * end_mass**3)
    polar_short = 10 * (EARTH_E * local_ratio + local_ratio**2)
    polar_delta = stark_excursion(phase, 0) + polar_short
    aligned = stark_excursion(phase, 1)
    aimed = stark_excursion(phase, cos(LAT))
    # Step envelopes for monotone forcing; a reversal can double the launch transient.
    precess = (4 if reversal else 2) * STARK * peak * cos(LAT) / (end_mass * G3)
    return {
        "polar_planets": polar, "polar_radial_ranges_disjoint": disjoint,
        "polar_bound_proxy_pass": disjoint and all(
            entry["e_bound"] < 0.5 and entry["peak_a_over_g_at_aphelion"] < 0.01 for entry in polar.values()),
        "earth_polar_short_period_allowance": polar_short,
        "earth_polar_delta_e_J2000_screen": polar_delta,
        "earth_polar_e_pass": {str(e): polar_delta < e for e in EP_LIMITS},
        "earth_in_plane_stark_delta_e_bound": aligned, "earth_target_stark_delta_e_bound": aimed,
        "earth_target_e_pass_no_precession": {str(e): aimed < e for e in EP_LIMITS},
        "earth_target_precession_bound_one_mode": precess,
        "earth_target_precession_e_pass_one_mode": {str(e): precess < e for e in EP_LIMITS},
        "earth_constant_acceleration_limits": constant_limits(duration),
        "earth_mean_flux_ratio": end_mass**5.5,
        "earth_conservative_flux_ratio": end_mass**6,
        "earth_flux_pass": end_mass**6 >= EARTH_FLUX_FLOOR,
    }


def mission(engine, baseline, headline):
    a0 = engine.acceleration(1)
    rate = engine.loss * T / MS  # initial propellant flow in solar masses per Myr
    # Analytical mass history and numerical quadrature in Myr to condition the solve.
    p = engine.power_law
    share = engine.fixed_lift_cost_share

    def mass_clock(x):
        # Integrate the reciprocal flow, including the fixed and mass-dependent costs.
        return ((1 - share) * (1 - x**(1 - p)) / (1 - p)
                + share * (1 - x**(0.8 - p)) / (0.8 - p))

    max_t = mass_clock(1 - BUDGET) / rate if rate else None

    def mass(t):
        if engine.external_stock or not rate:
            return 1.0
        if share:
            return brentq(lambda x: mass_clock(x) - rate * t, 1 - BUDGET - 1e-9, 1, xtol=1e-15)
        return (1 + (p - 1) * rate * t)**(1 / (1 - p))

    if engine.external_stock:
        max_t = engine.external_stock / engine.loss / T

    def thrust(t):
        return engine.acceleration(mass(t)) * T**2 / LY

    def integrals(t, start=0):
        dv = quad(thrust, start, t)[0]
        dx = quad(lambda u: (t - u) * thrust(u), start, t)[0]
        return dv, dx

    def result(t, v, d, burn_t, peak, switch=None):
        # Orbital speed scales with surviving mass for adiabatic expansion.
        def stark_phase(start, end):
            return STARK * LY / T * quad(lambda u: thrust(u) / mass(u), start, end)[0]

        if switch is None:
            phase = stark_phase(0, burn_t)
        else:
            outgoing = stark_phase(0, switch)
            phase = max(outgoing, abs(outgoing - stark_phase(switch, burn_t)))
        x = mass(burn_t)
        return {"time_Myr": t, "distance_ly": d, "final_speed_km_s": v * LY / T / 1e3,
                "solar_mass_consumed": 1 - x, "within_0p1_Msun": 1 - x <= BUDGET + 1e-12,
                "engine_on_Myr": burn_t,
                "external_mass_consumed_in_Msun": engine.loss * burn_t * T / MS if engine.external_stock else 0,
                "planet_screen": orbital_screen(peak, x, phase, burn_t * T, switch is not None)}

    def fixed(t):
        burn = min(t, max_t) if max_t is not None else t
        v, d = integrals(burn)
        d += v * (t - burn)
        row = result(t, v, d, burn, max(a0, engine.acceleration(mass(burn))))
        row["initial_a_distance_ly"] = a0 * (t * T)**2 / (2 * LY)
        row["initial_a_speed_km_s"] = a0 * t * T / 1e3
        row["initial_flow_unthrottled_mass_spent_in_Msun"] = rate * t
        row["continuous_burn_within_budget"] = bool(engine.external_stock) or max_t is None or t <= max_t
        row["external_stock_exhausted"] = bool(engine.external_stock and t > max_t)
        if engine.external_stock:
            row["initial_flow_unthrottled_mass_spent_in_Msun"] = 0
        return row

    accel_t0 = sqrt(2 * D / a0) / T
    brake_t0 = 2 * sqrt(D / a0) / T
    time_upper = 10 * accel_t0
    if max_t is not None and max_t < time_upper:
        cap_speed, _ = integrals(max_t)
        time_upper = max_t + 4.37 / cap_speed
    def displacement(t):
        burn = min(t, max_t) if max_t is not None else t
        speed, distance = integrals(burn)
        return distance + speed * (t - burn)

    arrival_t = brentq(lambda t: displacement(t) - 4.37, 1e-12, time_upper)
    arrival = fixed(arrival_t)

    def braking(burn):
        v_total, _ = integrals(burn)
        switch = brentq(lambda t: integrals(t)[0] - v_total / 2, 0, burn)
        _, d_out = integrals(switch)
        _, d_brake = integrals(burn, switch)
        distance = d_out + (burn - switch) * v_total / 2 - d_brake
        return distance, v_total, switch

    cap = max_t if max_t is not None else 10 * brake_t0
    cap_d, cap_v, _ = braking(cap)
    if cap_d < 4.37:
        burn = cap
        coast = (4.37 - cap_d) / (cap_v / 2)
    else:
        burn = brentq(lambda t: braking(t)[0] - 4.37, 1e-10, cap)
        coast = 0
    actual_distance, impulse, switch = braking(burn)
    assert abs(actual_distance + coast * impulse / 2 - 4.37) < 1e-7
    assert abs(arrival["distance_ly"] - 4.37) < 1e-7
    stop = result(burn + coast, 0, 4.37, burn,
                  max(a0, engine.acceleration(mass(burn))), switch)
    stop["peak_speed_km_s"] = impulse / 2 * LY / T / 1e3
    stop["coast_Myr"] = coast
    stop["first_leg_Myr"] = switch
    return {"grade": engine.grade, "external_propellant": bool(engine.external_stock), "a_m_s2": a0, "gain_vs_corrected": a0 / baseline,
            "gain_vs_headline": a0 / headline, "initial_thrust_N": a0 * MS,
            "initial_mass_loss_kg_s": 0 if engine.external_stock else engine.loss, "momentum_per_kg_m_s": engine.exhaust,
            "initial_mass_loss_Msun_yr": 0 if engine.external_stock else rate / 1e6,
            "initial_whole_sun_rate_timescale_Myr": 1 / rate if rate and not engine.external_stock else None,
            "budget_burn_time_Myr": max_t,
            "1_Myr": fixed(1), "10_Myr": fixed(10), "accelerate_only": arrival,
            "accelerate_and_brake": stop, "initial_a_accel_only_Myr": accel_t0,
            "initial_a_accel_brake_Myr": brake_t0}


def planet_numerical():
    # Resolve the unaveraged Stark cycle with scaled forcing over hundreds of Earth orbits.
    orbital_time = AU.m / EARTH_V
    years = np.arange(501)
    times = years * YEAR.m / orbital_time
    output = {}
    trials = [
        (1e-6, "in_plane", 0.0), (1.5e-6, "in_plane", 0.0),
        (1e-6, "polar", 0.0), (1e-5, "polar", 0.0),
        (1e-6, "Alpha_Cen", 0.0), (1e-5, "Alpha_Cen", 0.0),
        (1e-5, "polar", EARTH_E),
    ]
    for acceleration, geometry, e0 in trials:
        projection = PROJECTIONS[geometry]
        force = acceleration / EARTH_G * np.array([-projection, 0, sqrt(1 - projection**2)])

        def rhs(_, state):
            x, y, z, vx, vy, vz = state
            factor = -(x*x + y*y + z*z)**-1.5
            return (vx, vy, vz, factor*x + force[0], factor*y, factor*z + force[2])

        sol = solve_ivp(rhs, (0, times[-1]),
                        [1 - e0, 0, 0, 0, sqrt((1 + e0) / (1 - e0)), 0],
                        method="DOP853", rtol=2e-12, atol=2e-14, t_eval=times)
        assert sol.success
        r, v = sol.y[:3].T, sol.y[3:].T
        radius = np.linalg.norm(r, axis=1)
        e = np.linalg.norm(np.cross(v, np.cross(r, v)) - r / radius[:, None], axis=1)
        energy = np.sum(v**2, axis=1) / 2 - 1 / radius - r @ force
        phase = STARK * acceleration * years * YEAR.m
        analytic = (e0 * np.abs(np.cos(phase)) if e0
                    else projection * np.abs(np.sin(phase)))
        # Fit only the linear portion. The full run also tests turnover and saturation.
        fit = phase <= 0.1
        slope = float(np.polyfit(years[fit], e[fit], 1)[0])
        error = float(max(abs(e - analytic)))
        assert error < 0.01 and max(abs(energy - energy[0])) < 1e-7, (
            acceleration, geometry, error, max(abs(energy - energy[0])))
        expected = projection * STARK * acceleration * YEAR.m
        if not e0:
            assert abs(slope - expected) < 0.01 * STARK * acceleration * YEAR.m
        output[f"{acceleration:g} {geometry}" + (" eccentric" if e0 else "")] = {
            "years": int(years[-1]), "initial_e": e0,
            "fitted_early_de_per_year": slope, "analytic_initial_de_per_year": expected,
            "max_e": float(max(e)), "max_error_from_stark": error,
            "max_dimensionless_energy_drift": float(max(abs(energy - energy[0]))),
            "linear_fit_scaled_de_per_Myr_at_1e-10": (
                slope * 1e6 * 1e-10 / acceleration if projection and not e0 else None),
        }
    return output


def tier_table(report):
    lines = [
        "| Tier | Grade | Initial a (m/s²) | × baseline | ly at 1 / 10 Myr | 4.37 ly, accelerate only | 4.37 ly, accelerate and brake |",
        "|---|---|---:|---:|---:|---|---|",
    ]
    for tier, label in report["tiers"].items():
        row = report["cases"][label]
        distances = " / ".join(f"{row[key]['distance_ly']:,.3g}" for key in HORIZONS[:2])
        if not row["10_Myr"]["continuous_burn_within_budget"]:
            distances += " (10 Myr includes coasting)"
        trips = []
        for key in HORIZONS[2:]:
            trip = row[key]
            speed = trip.get("peak_speed_km_s", trip["final_speed_km_s"])
            trips.append(f"{trip['time_Myr']:.3g} Myr, {speed:.3g} km/s, "
                         f"{trip['solar_mass_consumed']:.3g} M☉")
        lines.append(f"| {tier} | {row['grade']} | {row['a_m_s2']:.4g} | "
                     f"{row['gain_vs_corrected']:.3g} | {distances} | " + " | ".join(trips) + " |")
    return lines


def earth_table(report):
    lines = [
        "| Tier and burn | Myr | Polar Δe | Alpha Cen Δe, no precession | Alpha Cen Δe, g₃ envelope |",
        "|---|---:|---:|---:|---:|",
    ]
    for tier, label in report["tiers"].items():
        for key in HORIZONS:
            run = report["cases"][label][key]
            orbit = run["planet_screen"]
            values = [orbit[name] for name in ("earth_polar_delta_e_J2000_screen",
                                               "earth_target_stark_delta_e_bound",
                                               "earth_target_precession_bound_one_mode")]
            verdicts = [f"{value:.3g} ({'pass' if value < 0.01 else '0.05 only' if value < 0.05 else 'fail'})"
                        for value in values]
            lines.append(f"| {tier}, {key.replace('_', ' ')} | {run['engine_on_Myr']:.3g} | "
                         + " | ".join(verdicts) + " |")
    return lines


def limit_table(report):
    lines = [
        "| Constant step | Myr on | Plane, no precession | Polar, no precession | Alpha Cen, no precession | Plane, g₃ | Alpha Cen, g₃ |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]

    def row(label, time, limits):
        columns = []
        for model, geometries in (("undamped_m_s2", PROJECTIONS),
                                  ("g3_step_m_s2", ("in_plane", "Alpha_Cen"))):
            for geometry in geometries:
                columns.append(" / ".join(f"{value:.3g}" if value is not None else "—"
                                          for value in (limits[geometry][str(e)][model] for e in EP_LIMITS)))
        lines.append(f"| {label} | {time:.3g} | " + " | ".join(columns) + " |")

    row("1 Myr", 1, report["earth_1_Myr_constant_limits"])
    for tier, label in report["tiers"].items():
        for key in HORIZONS[1:]:
            run = report["cases"][label][key]
            row(f"{tier}, {key.replace('_', ' ')}", run["engine_on_Myr"],
                run["planet_screen"]["earth_constant_acceleration_limits"])
    return lines


def write_summary(report, path):
    lines = [
        "# Stellar engine calculation", "",
        "Straight-line displacement from rest relative to the unforced Sun. Galactic gravity ignored. "
        "Variable stellar mass and sunlight are used. The engine coasts after the 0.1 solar-mass cap. "
        "The unthrottled, fixed-initial-acceleration comparisons are in JSON.", "",
        "P = polar planet-bound proxy passed. E = polar Δe<0.01. F = 95% direct-flux proxy. "
        "Tilted-target limits and stricter details are in JSON. Final speed in the braking column is zero.", "",
        "| Case | Grade | Initial a (m/s²) | × corrected / headline | Horizon | Distance (ly) | Time (Myr) | Final or peak km/s | Solar masses lost | Screen |",
        "|---|---|---:|---:|---|---:|---:|---:|---:|---|",
    ]
    phys = report["physics"]
    eq7 = report["cases"]["Eq. 7 all exhaust, 10%"]
    no_fusion = report["cases"]["No-fusion polar outflow"]
    sensitivity = ", ".join(f"{float(eta):.0%} → {data['gain_vs_corrected']:.3g}×"
                            for eta, data in phys["He_nozzle_efficiency_sensitivity"].items())
    header = [
        "# Stellar engine calculation", "",
        "Distances are straight-line displacements. Trip columns give elapsed time, peak speed "
        "and solar mass consumed. Braking ends at rest.", "",
        *tier_table(report), "",
        f"Caplan Eq. 7 at 10% gives {eq7['a_m_s2']:.3g} m/s² with all lifted gas escaping. "
        f"If no fusion reactor ever works, the grade-C polar outflow gives "
        f"{no_fusion['gain_vs_corrected']:.3g}× baseline thrust.", "",
        f"He nozzle efficiency to both jets versus baseline thrust¹ — {sensitivity}.", "",
        "¹ The selected grade-D case uses 25% combined efficiency and 10% capture. "
        "The stretch burns hydrogen as well and retains solar lifting. The model maximum "
        "recycles fusion power into lift and is capped at one solar luminosity of lift work. "
        "The 0.1 M☉ budget ends the long burn. A stricter polar eccentricity screen "
        f"would cap the 4.37 ly braking case near {phys['polar_strict_braking_a_m_s2']:.3g} m/s².", "",
        "## Earth eccentricity screens", "",
        "Pass means Δe < 0.01. The intermediate verdict meets Δe < 0.05 only. "
        "The g₃ envelope is a linear one-mode sensitivity calculation.", "",
        *earth_table(report), "",
        "Constant, unreversed acceleration boundaries in m/s² for Δe = 0.01 / 0.05. "
        "A dash marks no crossing in the averaged model. Pure polar forcing has zero direct "
        "drive in the linear g₃ model. Use the undamped polar column to retain the finite-e response.", "",
        *limit_table(report), "",
        "## All modeled cases", "",
    ]
    lines = header + lines[2:]
    for name, row in report["cases"].items():
        for key in ("1_Myr", "10_Myr", "accelerate_only", "accelerate_and_brake"):
            r = row[key]
            orbit = r["planet_screen"]
            flag = ("P" if orbit["polar_bound_proxy_pass"] else "") + (
                "E" if orbit["earth_polar_e_pass"]["0.01"] else "") + (
                "F" if orbit["earth_flux_pass"] else "")
            flag = flag or "—"
            if row["external_propellant"]:
                flag = "planet sacrificed"
            if not r.get("continuous_burn_within_budget", True):
                flag += ", capped"
            if r.get("external_stock_exhausted", False):
                flag += ", stock exhausted"
            lines.append(f"| {name} | {row['grade']} | {row['a_m_s2']:.4g} | "
                         f"{row['gain_vs_corrected']:.3g} / {row['gain_vs_headline']:.3g} | "
                         f"{key.replace('_', ' ')} | {r['distance_ly']:.4g} | {r['time_Myr']:.4g} | "
                         f"{r.get('peak_speed_km_s', r['final_speed_km_s']):.4g} | "
                         f"{r['solar_mass_consumed']:.4g} | {flag} |")
    lines.extend(["", "## Numerical Earth check · 500 years", "",
                  "| Acceleration (m/s²) and geometry | Early de/yr | Stark initial de/yr | Max e | Max error |",
                  "|---|---:|---:|---:|---:|"])
    for label, values in report["orbit_integration"].items():
        lines.append(f"| {label} | {values['fitted_early_de_per_year']:.4g} | "
                     f"{values['analytic_initial_de_per_year']:.4g} | {values['max_e']:.4g} | "
                     f"{values['max_error_from_stark']:.3g} |")
    lines.extend(["", "The fitted early slopes scale with acceleration only in the "
                  "linear secular regime. At 1e-10 m/s² the analytic circular initial rates "
                  "are 0.159 per Myr in-plane, 0.117 per Myr at the Alpha Cen tilt and zero polar.", "",
                  "## Derived limits", "",
                  f"- Solar escape speed {phys['escape_km_s']:.3f} km/s. "
                  f"Dynamical time {phys['dynamical_hours']:.3f} h. "
                  f"Kelvin–Helmholtz time {phys['KH_Myr']:.2f} Myr.",
                  f"- Corrected return speed {phys['return_km_s']:.3f} km/s. "
                  f"Return power / helium fusion power {phys['return_over_He_fusion']:.4%}.",
                  f"- Hot-CNO mean cycle {phys['CNO_cycle_s']:.2f} s. "
                  f"Catalyst inventory at thermal cap {phys['CNO_inventory_physical_case_kg']:.3g} kg.",
                  f"- Alpha Centauri AB rectilinear closest approach {phys['target']['closest_ly']:.3f} ly "
                  f"in {phys['target']['closest_yr']:,.0f} yr. Current ecliptic latitude "
                  f"{phys['target']['ecliptic_lat_deg']:.2f}°.", ""])
    path.write_text("\n".join(lines))


if __name__ == "__main__":
    main()
