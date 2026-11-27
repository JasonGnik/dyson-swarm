"""Unit-checked stellar-engine comparisons. Run with the project Python."""
import json
from math import log1p, pi, tanh
from pathlib import Path

import pint
from astropy.constants import codata2022 as codata, iau2015 as iau

def sqrt(value):
    return value**0.5


U = pint.UnitRegistry()
Q = U.Quantity
G = Q(codata.G.value, "m**3/kg/s**2")
C = Q(codata.c.value, "m/s")
MU = Q(iau.GM_sun.value, "m**3/s**2")
L = Q(iau.L_sun.value, "W")
R = Q(iau.R_sun.value, "m")
M = MU / G
EARTH = Q(iau.GM_earth.value, "m**3/s**2") / G
JUPITER = Q(iau.GM_jup.value, "m**3/s**2") / G
PROTON = Q(codata.m_p.value, "kg")
ELECTRON = Q(codata.m_e.value, "kg")
ALPHA = Q(6.6446573450e-27, "kg")  # CODATA 2022 alpha particle mass
B = MU / R
W = sqrt(2 * B)
DISTANCE = Q(4.37, "light_year")  # project displacement benchmark
FRACTIONS = (0.01, 0.1, 1.0)
ACC = "m/s**2"
SPECIFIC = "J/kg"
S = Q(2.2475e-13, ACC)  # handoff reference, retired v2 hardware
R_CASE = Q(4.517264498962832e-11, ACC)  # project 03_cases.json retired_v2.R
R_FLOW = Q(76756248095506.36, "kg/s")
R_THROUGHPUT = R_CASE * M / R_FLOW
R_OPTICAL_DELIVERY = 0.765  # retired project design, 85% × 90%
PLANET_FRACTION = 0.0013  # rounded scenario input from project brief
ALPHA_LIMIT = Q(2.32e-12, ACC)  # B_planets, 1 Myr brake
POLE_LIMIT = Q(4.45e-11, ACC)
OORT_SCREEN = Q(2e-14, ACC)
ISM_V = Q(26.3, "km/s")  # Slavin & Frisch §1, Witte measurement
ISM_RADIUS = Q(100, "au")  # assumed effective capture radius
ISM_H = Q(0.192 + 0.0554, "1/cm**3")  # Slavin & Frisch Table 4 model 26
ISM_HE = Q(0.0151 / (1 - 0.385), "1/cm**3")
ISM_DENSITY = ISM_H * (PROTON + ELECTRON) + ISM_HE * (ALPHA + 2 * ELECTRON)
ISM_FLOW = ISM_DENSITY * pi * ISM_RADIUS**2 * ISM_V


def value(quantity, unit):
    return float(quantity.to(unit).magnitude)


def impulse_per_mass(kinetic_per_mass, rest_mass_fraction=1):
    """Relativistic p per reference kg for remaining rest mass fraction s."""
    return sqrt(kinetic_per_mass * (2 * rest_mass_fraction + kinetic_per_mass / C**2))


def travel(acceleration):
    time = sqrt(2 * DISTANCE / acceleration)
    return {
        "accelerate_Myr": value(time, "Myr"),
        "accelerate_brake_Myr": value(time * sqrt(2), "Myr"),
    }


def fusion():
    # Neglect atomic binding at this precision. Net charge-balanced reaction
    # includes positron annihilation and neutrino energy in the total Q-value.
    hydrogen = 4 * (PROTON + ELECTRON)
    helium = 3 * (ALPHA + 2 * ELECTRON)
    carbon = 12 * Q(codata.u.value, "kg")
    results = {}
    for name, defect in (("He_to_C", 1 - carbon / helium),
                         ("H_to_He", 1 - (ALPHA + 2 * ELECTRON) / hydrogen)):
        defect = value(defect, "")
        momentum = impulse_per_mass(defect * C**2, 1 - defect)
        rapidity = [value(momentum / C, "") * -log1p(-f) for f in (0.001, 0.01, 0.1)]
        results[name] = {
            "mass_defect": defect,
            "Q_J_kg": value(defect * C**2, SPECIFIC),
            "effective_exhaust_km_s": value(momentum, "km/s"),
            "delta_v_km_s": [value(C, "km/s") * tanh(x) for x in rapidity],
        }
    return results


def swarm():
    hardware = {"mirror": (0.006, 1.90, 0.76), "PV": (0.29, 1, 0.0326)}
    return {
        name: {
            "areal_density_kg_m2": sigma,
            "useful_fraction_of_intercept": efficiency,
            "beta": value(momentum_factor * L / (4 * pi * C * MU * Q(sigma, "kg/m**2")), ""),
            "mass_kg_by_radius_AU": {
                str(r): [value(4 * pi * Q(r, "au")**2 * Q(sigma, "kg/m**2") * f, "kg")
                         for f in FRACTIONS]
                for r in (0.1, 0.4, 1)
            },
        }
        for name, (sigma, momentum_factor, efficiency) in hardware.items()
    }


def ejection():
    # Radii are scenario choices, not measured mean orbital elements.
    reservoirs = [
        ("Kuiper belt", 0.0197 * EARTH, Q(40, "au")),
        ("Inner Oort subset", 6.7 * EARTH, Q(5000, "au")),
        ("Jupiter", JUPITER, Q(5.2, "au")),
    ]
    return {
        name: {
            "mass_kg": value(mass, "kg"),
            "launch_radius_AU": value(radius, "au"),
            "assumed_terminal_km_s": value(sqrt(2 * MU / radius), "km/s"),
            "retained_recoil_m_s": value(mass / M * sqrt(2 * MU / radius), "m/s"),
            "impulsive_coast_Gyr": value(DISTANCE / (mass / M * sqrt(2 * MU / radius)), "Gyr"),
        }
        for name, mass, radius in reservoirs
    }


def comparisons(fusion_results):
    photon = L / (M * C)
    he_p = Q(fusion_results["He_to_C"]["effective_exhaust_km_s"], "km/s")
    h_p = Q(fusion_results["H_to_He"]["effective_exhaust_km_s"], "km/s")

    def powered_ism(f):
        kinetic = ISM_V**2 / 2 + f * L / ISM_FLOW
        return ISM_FLOW * (ISM_V + impulse_per_mass(kinetic)) / M

    # Parabolic ray steering of the selected cap. Untouched flux adds recoil.
    cases = [
        ("One-sided photon beam", "εL/(Mc)", lambda f: f * photon, "Neptune screen; below 1 Myr limits"),
        ("Selected-cap photon ceiling", "(2−ε)εL/(Mc)", lambda f: f * (2-f) * photon,
         "Neptune screen; below 1 Myr limits"),
        ("Shkadov, 90° cap, fixed emission", "0.9 min(ε,½)L/(2Mc)",
         lambda f: 0.9 * min(f, 0.5) * photon / 2, "Neptune screen; statite support"),
        ("Project S hardware (fixed reference)", "a_S at reference geometry", lambda _f: S,
         "Neptune screen; statite support and comet history"),
        ("Cold solar ejecta", "εL/(M w)", lambda f: f * L / (M * W), "Lift implementation; Neptune"),
        ("He→C ideal fusion feed", "εL p_eff/(M b)", lambda f: f * L / B * he_p / M,
         "Lift; Neptune"),
        ("H→He ideal fusion feed", "εL p_eff/(M b)", lambda f: f * L / B * h_p / M,
         "Lift; Neptune; reactor unverified"),
        ("Retired R He-pusher", "(ε/0.1) a_R", lambda f: f / 0.1 * R_CASE, "Optical lift; hover; Neptune"),
        ("Caplan Eq. 7 all-stream", "εL (0.004c)/(M b)", lambda f: f * L / B * 0.004 * C / M,
         "Optical lift; Neptune; coupling unclosed"),
        ("ISM ideal passive reflection", "2 ρ A V²/M", lambda _f: 2 * ISM_FLOW * ISM_V / M,
         "Neptune screen; flow direction and speed vary"),
        ("ISM ideal powered collector", "q(V+p_out/kg)/M", powered_ism,
         "Neptune; capture and coupling unclosed"),
        ("Neptune, 1 Myr Alpha Cen screen", "project trajectory limit", lambda _f: ALPHA_LIMIT,
         "At criterion for specified history"),
        ("Neptune, 1 Myr polar screen", "project trajectory limit", lambda _f: POLE_LIMIT,
         "At criterion for specified history"),
        ("Oort gentle screening reference", "project trajectory reference", lambda _f: OORT_SCREEN,
         "Comet-history screen"),
    ]
    rows = []
    for name, formula, get_a, issues in cases:
        row = {"engine": name, "formula": formula, "issues": issues}
        for fraction in (0.1, 1.0):
            acceleration = get_a(fraction)
            row[str(fraction)] = {"a_m_s2": value(acceleration, ACC), **travel(acceleration)}
        rows.append(row)
    return rows


def calculate():
    fusion_results = fusion()
    remaining = Q(5.33, "Gyr")  # A_speedlimit §3 solar-analogue time budget
    for fraction in (0.1, 1.0):
        flow = fraction * L / B
        times = [value(f * M / flow, "Myr") for f in (0.001, 0.01, 0.1)]
        for result in fusion_results.values():
            result[f"lift_time_Myr_eps_{fraction}"] = times
            result[f"lift_fraction_of_window_eps_{fraction}"] = [
                time / value(remaining, "Myr") for time in times
            ]

    lift = {}
    for name, acceleration, impulse in (
        ("S equivalent jet (S itself needs zero lift)", S, R_THROUGHPUT),
        ("R", R_CASE, R_THROUGHPUT),
        ("Caplan Eq. 7", L * 0.004 * C / (B * M), 0.004 * C),
        ("Alpha Cen 1 Myr (R-like jet)", ALPHA_LIMIT, R_THROUGHPUT),
        ("Polar 1 Myr (R-like jet)", POLE_LIMIT, R_THROUGHPUT),
    ):
        power = M * acceleration / impulse * B
        lift[name] = {
            "gravity_floor_W": value(power, "W"),
            "eta_at_eps_0.1": value(power / (0.1 * L), ""),
            "eta_at_eps_1": value(power / L, ""),
        }

    earth_radius_ratio = sqrt(2.2)  # Korycansky et al. §1
    earth_energy = MU * EARTH / (2 * Q(1, "au")) * (1 - 1 / earth_radius_ratio)
    ship_speed = 0.01 * C  # illustrative generation ship
    ship_mass = Q(1e9, "kg")
    beta = value(ship_speed / C, "")
    gamma = 1 / sqrt(1 - beta**2)
    ship_energy = ship_mass * ship_speed**2 * gamma**2 / (gamma + 1)
    hot, cold = Q(500, "K"), Q(300, "K")  # illustrative receiver/sink
    thermal_eta = 1 - cold / hot
    data = {
        "solar": {"luminosity_W": value(L, "W"), "mass_kg": value(M, "kg"),
                  "radius_m": value(R, "m"), "escape_km_s": value(W, "km/s"),
                  "lift_J_kg": value(B, SPECIFIC)},
        "capture_fractions": list(FRACTIONS),
        "power_W": [value(f * L, "W") for f in FRACTIONS],
        "remaining_main_sequence_Gyr": value(remaining, "Gyr"),
        "supported_sigma_g_m2": [value(q * L / (4*pi*C*MU), "g/m**2") for q in (1, 2)],
        "swarm": swarm(),
        "thermal_example": {"hot_K": value(hot, "K"), "cold_K": value(cold, "K"),
                            "Carnot_max": value(thermal_eta, ""),
                            "ideal_black_sink_area_m2_eps_0.1": value(
                                0.1 * L * (1 - thermal_eta)
                                / (Q(codata.sigma_sb.value, "W/m**2/K**4") * cold**4), "m**2")},
        "fusion_feed_budget_fractions": [0.001, 0.01, 0.1],
        "fusion": fusion_results,
        "lift": lift,
        "R_sim_lift_a_at_eps_0.1_m_s2": [
            value(0.1 * L * R_OPTICAL_DELIVERY * f * R_THROUGHPUT / (B * M), ACC)
            for f in (3e-8, 6e-6, 0.0024)
        ],
        "cold_delta_v_km_s": [value(-log1p(-f) * W, "km/s") for f in (0.001, 0.01, 0.1)],
        "ejection": ejection(),
        "ism": {"effective_radius_AU": value(ISM_RADIUS, "au"),
                "density_kg_m3": value(ISM_DENSITY, "kg/m**3"),
                "flow_kg_s": value(ISM_FLOW, "kg/s"),
                "reflection_radius_AU_at_alpha_screen": value(
                    ISM_RADIUS * sqrt(ALPHA_LIMIT * M / (2 * ISM_FLOW * ISM_V)), "au")},
        "coacceleration": {
            "planet_mass_fraction": PLANET_FRACTION,
            "planet_extra_N": {name: value(M * PLANET_FRACTION * a, "N")
                               for name, a in (("Alpha", ALPHA_LIMIT), ("pole", POLE_LIMIT), ("R", R_CASE))},
            "planet_ideal_photon_power_share_L_at_R": value(M * PLANET_FRACTION * R_CASE * C / L, ""),
            "oort_saddle_AU": {name: value(sqrt(MU / a), "au")
                               for name, a in (("S", S), ("R", R_CASE), ("gentle", OORT_SCREEN))},
        },
        "starshot": {"peak_transmitted_W": 200e9, "stored_GWh": 63,
                     "cruise_year": value(DISTANCE / (0.2 * C), "yr"),
                     "peak_fraction_L": value(Q(200, "GW") / L, "")},
        "ship": {"assumed_mass_kg": value(ship_mass, "kg"), "assumed_speed_c": beta,
                 "kinetic_J": value(ship_energy, "J"),
                 "accel_and_unrecovered_brake_energy_J": value(2 * ship_energy, "J"),
                 "cruise_year": value(DISTANCE / ship_speed, "yr"),
                 "ideal_reflector_incident_J": value(
                     (ship_energy + gamma * ship_mass * ship_speed * C) / 2, "J"),
                 "kinetic_average_over_crossing_W": value(ship_energy / (DISTANCE / ship_speed), "W")},
        "earth": {"radius_ratio": earth_radius_ratio, "orbital_energy_J": value(earth_energy, "J"),
                  "mean_power_W": value(earth_energy / Q(6.3, "Gyr"), "W"),
                  "ideal_energy_only_s_at_eps_0.1": value(earth_energy / (0.1 * L), "s"),
                  "ideal_energy_only_s_at_eps_1": value(earth_energy / L, "s")},
        "comparison": comparisons(fusion_results),
    }
    return data


def render(data):
    lines = [
        "# Recomputed bounds",
        "",
        "Times are ideal straight-line kinematics, accelerate-only / accelerate+brake in Myr,",
        "at fixed acceleration from the beginning. Neither steering feasibility nor source duration is implied.",
        "Fixed reference rows repeat their amplitudes. Last rows give inventory, pulse, energy or cruise figures independent of the column’s available swarm power.",
        "",
        "| Engine or reference | Governing acceleration | ε=0.1 (m/s²) | 4.37 ly (Myr) | ε=1 (m/s²) | 4.37 ly (Myr) | Simulation constraint |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    for row in data["comparison"]:
        cells = [row["engine"], row["formula"]]
        for key in ("0.1", "1.0"):
            case = row[key]
            cells += [f'{case["a_m_s2"]:.3g}',
                      f'{case["accelerate_Myr"]:.3g} / {case["accelerate_brake_Myr"]:.3g}']
        cells.append(row["issues"])
        lines.append("| " + " | ".join(cells) + " |")
    starshot = data["starshot"]
    ship = data["ship"]
    earth = data["earth"]
    fixed_cases = [
        ("Finite body ejection", "Δv ≤ m u/M retained", "Inventory limited",
         "See coast estimates in JSON", "Planetary scattering; comet loss"),
        ("Starshot sail", "Photon reflection; modeled pulse",
         f'{starshot["peak_transmitted_W"] / 1e9:g} GW peak',
         f'{starshot["cruise_year"]:.2f} yr flyby / —', "None of the stellar-engine constraints"),
        ("Generation ship illustration", "E ≥ (γ−1)mc² for acceleration",
         f'{ship["kinetic_J"]:.3g} J', f'{ship["cruise_year"]:g} yr cruise / —',
         "None of the stellar-engine constraints"),
        ("Raise Earth’s orbit", "GM☉m⊕(1/r₀−1/r₁)/2",
         f'{earth["orbital_energy_J"]:.3g} J', "—", "Planetary flyby and resonance risks"),
    ]
    for engine, formula, scale, time, issues in fixed_cases:
        lines.append("| " + " | ".join([engine, formula, scale, time, scale, time, issues]) + " |")
    lines.extend(["", "## Inventory and budgets", "",
                  "The figures below use the units printed with each entry."])
    for name, entry in data["swarm"].items():
        lines.extend(["", f'- {name} β = {entry["beta"]:.3g}. Masses in kg for ε = 0.01, 0.1, 1.'])
        for radius, masses in entry["mass_kg_by_radius_AU"].items():
            formatted = ", ".join(f"{mass:.3g}" for mass in masses)
            lines.append(f"  - {radius} AU — {formatted}")
    for name, entry in data["fusion"].items():
        speeds = ", ".join(f"{v:.4g}" for v in entry["delta_v_km_s"])
        lines.extend(["", f'- {name} Δv in km/s for 0.1%, 1%, 10% feed — {speeds}.'])
        for f in (0.1, 1.0):
            times = ", ".join(f"{t:.3g}" for t in entry[f"lift_time_Myr_eps_{f}"])
            lines.append(f"  - Ideal lift time at ε={f:g} in Myr — {times}")
    for name, entry in data["ejection"].items():
        lines.append(f'- {name} — recoil {entry["retained_recoil_m_s"]:.3g} m/s at '
                     f'{entry["assumed_terminal_km_s"]:.3g} km/s terminal speed.')
    lines.extend(["", "See BOUNDS.md for assumptions and sources. Full numerical details are in bounds.json."])
    return "\n".join(lines) + "\n"


def verify(data):
    rows = {row["engine"]: row for row in data["comparison"]}
    assert abs(rows["Cold solar ejecta"]["1.0"]["a_m_s2"] / 3.11678e-10 - 1) < 1e-5
    assert abs(rows["One-sided photon beam"]["1.0"]["a_m_s2"] / 6.42e-13 - 1) < 0.001
    assert rows["Selected-cap photon ceiling"]["1.0"] == rows["One-sided photon beam"]["1.0"]
    assert abs(data["fusion"]["H_to_He"]["mass_defect"] - 0.0071) < 0.00003
    assert abs(data["lift"]["Caplan Eq. 7"]["eta_at_eps_1"] - 1) < 1e-12
    for row in rows.values():
        for f in ("0.1", "1.0"):
            case = row[f]
            time = Q(case["accelerate_brake_Myr"], "Myr")
            distance = Q(case["a_m_s2"], ACC) * time**2 / 4
            assert abs(value(distance / DISTANCE, "") - 1) < 1e-12


def main():
    data = calculate()
    verify(data)
    target = Path(__file__).resolve().parent / "out"
    target.mkdir(exist_ok=True)
    (target / "bounds.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    (target / "bounds.md").write_text(render(data))


if __name__ == "__main__":
    main()
