"""Unit-checked initial acceleration and architecture screening; see sources.md."""
import json
from math import pi, sqrt
from pathlib import Path

import numpy as np
from pint import UnitRegistry
from scipy.integrate import solve_ivp

u = UnitRegistry()
G = 6.67430e-11 * u.m**3 / (u.kg * u.s**2)
c = 299792458 * u.m / u.s
GM = 1.3271244e20 * u.m**3 / u.s**2
R = 6.957e8 * u.m
L = 3.828e26 * u.W
MS = GM / G
planet_gm = np.array([22031.868551, 324858.592000, 403503.235, 42828.375816,
                      126712764.100000, 37940584.841800, 5794556.400000,
                      6836527.100580]) * u.km**3 / u.s**2
planets = planet_gm / G
MP = planets.sum()
M = MS + MP
AU = 149597870700 * u.m
T = 1e6 * 365.25 * 86400 * u.s
b = GM / R
w = (2 * b)**0.5
acc = u.m / u.s**2
flow = u.kg / u.s
force = u.N
case_r = 4.5e-11 * acc
alpha_limit = 2.3e-12 * acc
pole_limit = 4.5e-11 * acc
oort_limit = 2e-14 * acc
kb_mass = 0.0197 * (398600.435507 * u.km**3 / u.s**2 / G)
kb_b = GM / (2 * 40 * AU)
wind = ((2e-14 * MS / (T / 1e6), 400 * u.km / u.s),
        (6.9e-14 * MS / (T / 1e6), 800 * u.km / u.s))
delivery = 0.8  # Illustrative common delivery fraction, not measured.
eta_jet = (0.57, 0.67)
eta_laser = (0.25 * 0.20, 0.476 * 0.50)
eta_solar_jet = (0.25 * eta_jet[0], 0.476 * eta_jet[1])
eta_he = (3 * 4.00260325413 - 12) / (3 * 4.00260325413)
fusion_energy = 0.25 * eta_he * c**2
ash_share = 1 - 0.25 * eta_he
solar_flow_cap = 0.01 * MS / T
names = {
    "EM": "Inductive extraction and magnetic exhaust",
    "AW": "Alfven-wave open-flux drive",
    "BEAM": "Particle-beam chromospheric drive",
    "RF": "Microwave coronal drive",
    "RING": "Displaced gravity-tug ring",
    "WIND": "Natural wind funnel and accelerator",
    "TRIM": "Planet photon trim plus solar mass drive",
    "KBO": "Kuiper-belt mass drivers",
    "OORT": "Intercept and eject stripped comets",
    "ISM": "Interstellar magnetic brake",
    "LASER": "Directional laser swarm",
    "HYBRID": "Photon and natural-wind gravity ring",
    "MIRROR": "Shkadov mirror plus electromagnetic drive",
    "FUSION": "Fusion feedback into electromagnetic lift",
    "OPT": "Ordinary-light lift control",
}


def cold(power, efficiency):
    return efficiency * power / (M * w)


def wind_force(power, rate, speed):
    # The isotropic inlet has zero net momentum. Credit inlet energy once.
    gamma = 1 / sqrt(1 - (speed / c).to_base_units().magnitude**2)
    kinetic = (gamma - 1) * rate * c**2 + power
    return (2 * rate * kinetic + (kinetic / c)**2)**0.5


def inventory_force(power, mass, binding):
    # Maximize q*v at fixed power, with q no greater than the inventory budget.
    rate = min(mass / T, power / (2 * binding))
    kinetic = power - rate * binding
    return (2 * rate * kinetic + (kinetic / c)**2)**0.5


def fusion(power, lift, recovery, nozzle):
    # Fixed terminal speed w. A finite feed cap applies even with surplus energy.
    cost = b / lift + ash_share * b / nozzle - recovery * fusion_energy
    rate = min(solar_flow_cap, power / cost) if cost > 0 * b else solar_flow_cap
    return ash_share * rate * w / M


def photon_trim(power, stellar_eff, photon_eff, *, retro=False, delivered=1):
    # Ideal axial Sun-source retroreflection leaves P/c in the escaping beam.
    reaction_share = 0.5 if retro else 0
    solar_force_per_acc = MS + reaction_share * MP
    beam_force_per_power = (2 if retro else 1) / c
    return delivered * power / (solar_force_per_acc * w / stellar_eff
                                + MP / (beam_force_per_power * photon_eff))


def ring_fleet(thrust, radius, offset_fraction):
    return thrust / (offset_fraction * GM / radius**2)


def numbers():
    data = {}
    for eps in (0.01, 0.1, 1.0):
        power = eps * L
        results = {
            "EM": [cold(power, e) for e in (0.01, 0.30)],
            "AW": [cold(power, e) for e in (0.001, 0.10)],
            "BEAM": [cold(power, e) for e in (0.0001, 0.03)],
            "RF": [cold(power, e) for e in (0.0001, 0.03)],
            "RING": [cold(delivery * power, e) for e in (0.01, 0.30)],
            "WIND": [wind_force(j * power, f * q, v) / M for j, f, (q, v)
                     in zip(eta_solar_jet, (0.01, 1), wind)],
            "TRIM": [photon_trim(power, e, p, delivered=delivery) for e, p in zip((0.01, 0.30), eta_laser)],
            "KBO": [inventory_force(j * power, kb_mass * f, kb_b) / M
                    for j, f in zip(eta_solar_jet, (0.01, 1))],
            "OORT": [inventory_force(j * power, planets[2] * f, GM / (2 * 10000 * AU)) / M
                     for j, f in zip(eta_solar_jet, (0.01, 1))],
            "ISM": [e * 2 * (0.1 / u.cm**3) * (1.67262192595e-27 * u.kg) *
                    (26.6 * u.km / u.s)**2 * pi * (100 * AU)**2 / M for e in (0.1, 1)],
            "LASER": [e * power / (M * c) for e in eta_laser],
            "HYBRID": [(e * power / (2 * c) + wind_force(j * power / 2, f * q, v)) / M
                       for e, j, f, (q, v) in zip(eta_laser, eta_solar_jet, (0.01, 1), wind)],
            "MIRROR": [reflector * (eps / 2) * (1 - eps / 2) * L / (M * c)
                       + cold(power / 2, lift)
                       for reflector, lift in zip((0.5, 1.0), (0.01, 0.30))],
            "FUSION": [fusion(power, e, h, j) for e, h, j
                       in zip((0.01, 0.30), (0.01, 0.30), eta_jet)],
            "OPT": [cold(power, e) for e in (3e-8, 6e-6)],
        }
        ceiling = cold(power, 1)
        for key, (low, high) in results.items():
            assert 0 * acc <= low <= high, key
            if key not in {"FUSION", "OORT", "KBO", "WIND", "ISM", "HYBRID"}:
                assert high <= ceiling, key
            if key in {"LASER", "HYBRID", "WIND"}:
                assert high <= (power / c + max(wind_force(power, q, v)
                                                for q, v in wind)) / M
        data[str(eps)] = {key: [x.to(acc).magnitude for x in pair]
                          for key, pair in results.items()}
    return data


def verify_displaced_orbit(offset, expected_periapsis):
    # Dimensionless units: GM=1 and equilibrium spherical radius=1.
    rho = sqrt(1 - offset**2)
    initial = [rho, offset, 0, 0]
    angular_momentum = rho**2

    def integrate(thrust, state):
        def rhs(_, state):
            r, z, dr, dz = state
            inv_radius_cubed = (r**2 + z**2)**(-1.5)
            radial = angular_momentum**2 / r**3 - r * inv_radius_cubed
            return [dr, dz, radial, thrust - z * inv_radius_cubed]

        result = solve_ivp(rhs, (0, 20 * 2 * pi), state, rtol=1e-10, atol=1e-12,
                           max_step=0.05, dense_output=True)
        assert result.success
        return result.sol(np.linspace(0, 20 * 2 * pi, 12001))

    shut_down = integrate(0, initial)
    numerically_measured = np.min(np.hypot(*shut_down[:2]))
    assert abs(numerically_measured - expected_periapsis) < 1e-6
    perturbed = integrate(offset, [rho + 1e-4, offset, 0, 0])
    assert np.max(np.abs(perturbed[0] - rho)) < 3e-4
    return numerically_measured


def plume_diagnostics(radius, offset, rate):
    # Ballistic test particle launched toward the midplane from a tug at +z.
    # In this Sun-frame illustration the nozzle adds axial velocity only.
    rho = radius * sqrt(1 - offset**2)
    circular = (GM / radius)**0.5
    tangential = circular * sqrt(1 - offset**2)
    r_vec = np.array([rho.to("m").magnitude, 0, (radius * offset).to("m").magnitude]) * u.m
    v_vec = np.array([0, tangential.to("m/s").magnitude, -w.to("m/s").magnitude]) * u.m/u.s
    h = np.cross(r_vec, v_vec)
    h_norm = (sum(h**2))**0.5
    e_vec = np.cross(v_vec, h) / GM - r_vec / radius
    eccentricity = float((sum(e_vec**2))**0.5)
    p_hat = e_vec / eccentricity
    q_hat = np.cross(h / h_norm, p_hat)
    outgoing = -p_hat / eccentricity + q_hat * sqrt(1 - 1/eccentricity**2)
    escape_speed = (sum(v_vec**2) - 2 * GM / radius)**0.5
    axial_speed = abs(outgoing[2]) * escape_speed
    solar_spin = 1.90e41 * u.kg * u.m**2 / u.s
    return {
        "ring_tangential_speed_km_s": tangential.to("km/s").magnitude,
        "ring_orbit_days": (2*pi*radius/circular).to("day").magnitude,
        "plume_periapsis_solar_radii": (h_norm**2 / (GM * (1 + eccentricity)) / R).to("").magnitude,
        "plume_total_escape_speed_km_s": escape_speed.to("km/s").magnitude,
        "plume_axial_escape_speed_km_s": axial_speed.to("km/s").magnitude,
        "plume_axial_force_at_reference_feed_N": (rate * axial_speed).to(force).magnitude,
        "nozzle_axial_force_at_reference_feed_N_before_inlet": (rate * w).to(force).magnitude,
        "plume_specific_axial_angular_momentum_m2_s": h[2].to("m^2/s").magnitude,
        "plume_angular_momentum_per_Myr_kg_m2_s": (rate*T*h[2]).to("kg*m^2/s").magnitude,
        "plume_solar_spins_per_Myr": (rate*T*h[2]/solar_spin).to("").magnitude,
        "ring_mass_as_days_of_feed": (ring_fleet(MS*case_r, radius, offset)/rate).to("day").magnitude,
    }


def diagnostics():
    radius = 10 * R
    offset = 0.1
    # Fixed axial forcing. The effective-potential Hessian is in units GM/r^3.
    cross = -3 * offset * sqrt(1 - offset**2)
    eigenvalues = np.linalg.eigvalsh([[1 + 3 * offset**2, cross],
                                    [cross, 1 - 3 * offset**2]])
    assert np.all(eigenvalues > 0)
    # Instantaneous shutdown from the displaced equilibrium: zero radial velocity.
    # v^2/(GM/r) = 1-h^2 < 1, so shutdown occurs at osculating apocentre.
    periapsis = radius * (1 - offset**2) / (1 + offset**2)
    assert periapsis > R
    simulated_periapsis = verify_displaced_orbit(offset, (periapsis / radius).to('').magnitude)
    mu0 = 1.25663706127e-6 * u.N / u.A**2
    target_area = 0.01 * 4 * pi * R**2
    field_floor = (2 * mu0 * M * case_r / target_area)**0.5
    assert abs((cold(L, 1) * M * w / L).to('').magnitude - 1) < 1e-12
    assert abs((wind_force(0 * u.W, *wind[0]) / (wind[0][0] * wind[0][1])).to('').magnitude - 1) < 1e-5
    high_wind_rate, high_wind_speed = wind[-1]
    p_over_mc = (wind_force(eta_solar_jet[-1] * L, high_wind_rate, high_wind_speed)
                 / (high_wind_rate * c)).to('').magnitude
    ideal_case_r_force = M * case_r
    wind_min_power = ((ideal_case_r_force**2 + (high_wind_rate * c)**2)**0.5 -
                      high_wind_rate * c) * c
    planet_forces = (planets * case_r).to(force)
    ideal_trim_power = (MP * case_r * c / L).to('').magnitude
    feed = ideal_case_r_force / w
    aw_power = 0.01 * L
    oort_high = inventory_force(eta_solar_jet[-1] * 0.1 * L, planets[2],
                                GM / (2 * 10000 * AU)) / M
    electron_charge = 1.602176634e-19 * u.C
    electron_mass = 9.1093837139e-31 * u.kg
    return {
        **plume_diagnostics(radius, offset, feed),
        "common_delivery_fraction_assumed": delivery,
        "case_r_mechanical_power_W": (feed * w**2).to("W").magnitude,
        "case_r_mechanical_flux_W_m2": (feed * w**2 / target_area).to("W/m^2").magnitude,
        "case_r_feed_over_high_wind": (feed / high_wind_rate).to("").magnitude,
        "aw_useful_mechanical_flux_at_1pct_footprint_W_m2": (aw_power / target_area).to("W/m^2").magnitude,
        "aw_delta_B_G_at_assumed_1000_km_s_Alfven_speed": (
            (mu0 * aw_power / (target_area * 1000 * u.km/u.s))**0.5 / (1e-4 * u.T)).to("").magnitude,
        "aw_power_over_natural_mechanical": [
            (aw_power/(q*(b+v**2/2))).to("").magnitude for q, v in wind[::-1]],
        "rf_third_harmonic_resonance_G_at_1_and_20_GHz": [
            (2*pi*f*u.GHz*electron_mass/(3*electron_charge)/(1e-4*u.T)).to("").magnitude
            for f in (1, 20)],
        "case_r_stark_saddle_AU": ((GM/case_r)**0.5 / AU).to("").magnitude,
        "case_r_over_oort_screen": (case_r/oort_limit).to("").magnitude,
        "high_oort_saddle_AU": ((GM/oort_high)**0.5 / AU).to("").magnitude,
        "assumed_oort_high_flow_kg_s": (planets[2]/T).to(flow).magnitude,
        "case_r_ideal_retro_beam_fraction_L": ideal_trim_power / 2,
        "high_oort_1Myr_dv_m_s": (oort_high*T).to("m/s").magnitude,
        "assumed_oort_10000_AU_circular_period_Myr": (2*pi*((10000*AU)**3/GM)**0.5/T).to("").magnitude,
        "fusion_high_net_cost_J_kg": (b/0.30 + ash_share*b/0.67 - 0.30*fusion_energy).to("J/kg").magnitude,
        "fusion_3pct_lift_10pct_capture_m_s2": fusion(0.1*L, 0.03, 0.30, 0.67).to(acc).magnitude,
        "solar_mass_kg": MS.to(u.kg).magnitude,
        "planet_mass_fraction_of_sun": (MP / MS).to('').magnitude,
        "escape_km_s": w.to(u.km / u.s).magnitude,
        "sun_only_mass_bound_at_eps1_m_s2": (L / (MS * w)).to(acc).magnitude,
        "sun_only_photon_bound_at_eps1_m_s2": (L / (MS * c)).to(acc).magnitude,
        "cold_bound_at_eps1_m_s2": cold(L, 1).to(acc).magnitude,
        "photon_bound_at_eps1_m_s2": (L / (M * c)).to(acc).magnitude,
        "wind_mass_flow_kg_s": [q.to(flow).magnitude for q, _ in wind],
        "high_wind_exhaust_speed_fraction_c_at_eps1": p_over_mc / sqrt(1 + p_over_mc**2),
        "case_r_high_wind_kinetic_power_fraction_L": (wind_min_power / L).to('').magnitude,
        "wind_base_binding_share_Wang_eq4": [(b / (b + v**2 / 2)).to('').magnitude
                                            for _, v in wind],
        "wind_base_mechanical_power_fraction_L_Wang_eq4": [
            (q * (b + v**2 / 2) / L).to('').magnitude for q, v in wind],
        "kuiper_mass_kg": kb_mass.to(u.kg).magnitude,
        "ring_fleet_at_case_r_kg": ring_fleet(MS * case_r, radius, offset).to(u.kg).magnitude,
        "em_field_stress_scale_at_1pct_solar_area_T": field_floor.to(u.tesla).magnitude,
        "ring_numerical_shutdown_periapsis_solar_radii": simulated_periapsis * (radius / R).to('').magnitude,
        "ring_shutdown_periapsis_solar_radii": (periapsis / R).to('').magnitude,
        "ring_dimensionless_stiffness_eigenvalues": eigenvalues.tolist(),
        "cold_exhaust_at_case_r_kg_s": (M * case_r / w).to(flow).magnitude,
        "solar_mass_fraction_lost_at_case_r_in_1Myr": (M * case_r * T / (w * MS)).to('').magnitude,
        "cold_effective_efficiency_times_eps_at_case_r": (case_r / cold(L, 1)).to('').magnitude,
        "case_r_planet_forces_N_in_order_from_mercury": planet_forces.magnitude.tolist(),
        "case_r_planet_directed_photon_fraction_L": ideal_trim_power,
        "case_r_neptune_directed_photon_fraction_L": (planet_forces[-1] * c / L).to('').magnitude,
        "jupiter_cloud_top_escape_km_s": (
            (2*planet_gm[4]/(71492*u.km))**0.5).to("km/s").magnitude,
        "case_r_planet_ion_fraction_L_ideal_kinetic": (MP * case_r * (2800 * u.s * 9.80665 * u.m / u.s**2)
                                                      / (2 * L)).to('').magnitude,
        "case_r_planet_ion_feed_fraction_of_planets_Myr": (case_r * T /
                                                          (2800 * u.s * 9.80665 * u.m / u.s**2)).to('').magnitude,
        "case_r_coaccelerated_power_fraction_high": (case_r / photon_trim(L, 0.30, eta_laser[-1])).to('').magnitude,
        "case_r_combined_trim_with_delivery": (
            case_r / photon_trim(L, 0.30, eta_laser[-1], delivered=delivery)).to("").magnitude,
        "case_r_combined_retro_trim_ideal": (
            case_r / photon_trim(L, 0.30, eta_laser[-1], retro=True)).to("").magnitude,
        "case_r_combined_retro_trim_with_delivery": (
            case_r / photon_trim(L, 0.30, eta_laser[-1], retro=True, delivered=delivery)).to("").magnitude,
        "case_r_alpha_residual_fraction": (alpha_limit / case_r).to('').magnitude,
        "fusion_lift_only_threshold_at_30pct_recovery": (b / (0.30 * fusion_energy)).to('').magnitude,
        "fusion_threshold_including_nozzle_at_30pct_recovery": (
            b / (0.30 * fusion_energy - ash_share * b / 0.67)).to('').magnitude,
        "fusion_max_flow_kg_s": solar_flow_cap.to(flow).magnitude,
        "oort_differential_screen_m_s2": oort_limit.to(acc).magnitude,
        "north_pole_screen_m_s2": pole_limit.to(acc).magnitude,
        "alpha_cen_screen_m_s2": alpha_limit.to(acc).magnitude,
    }


def main():
    output = Path(__file__).resolve().parent / "out"
    output.mkdir(exist_ok=True)
    data = numbers()
    diag = diagnostics()
    assert diag["plume_periapsis_solar_radii"] > 1
    assert diag["plume_axial_escape_speed_km_s"] < diag["plume_total_escape_speed_km_s"]
    assert diag["case_r_combined_retro_trim_ideal"] < diag["case_r_coaccelerated_power_fraction_high"]
    assert diag["case_r_combined_trim_with_delivery"] > 1
    (output / "new_designs.json").write_text(json.dumps({
        "accelerations_m_s2_by_epsilon": data, "diagnostics": diag,
        "developed_concepts_by_independent_result": ["TRIM", "RING", "WIND", "EM", "AW"],
        "mission_qualified": [],
        "scenarios": {"RING": "Conditional point-tug feed power with delivery derating",
                      "TRIM": "Independent emission with delivery derating"},
    }, indent=2) + "\n")
    lines = ["# Initial acceleration screen", "",
             "Each cell gives low to high conditional scenarios in m/s². See ../sources.md.",
             "", "| Concept | ε=0.01 | ε=0.1 | ε=1 |", "|---|---:|---:|---:|"]
    for key, name in names.items():
        cells = ["–".join(f"{number:.3g}" for number in row[key]) for row in data.values()]
        lines.append("| " + " | ".join([name, *cells]) + " |")
    lines.extend(["", "## Diagnostics", ""])
    for key, value in diag.items():
        lines.append(f"- {key} = {value}")
    (output / "new_designs.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
