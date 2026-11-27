"""Reproduce the stellar-engine survey with Pint quantities."""
import json
from math import cos, log, pi, sin
from pathlib import Path

from pint import UnitRegistry

u = UnitRegistry()
Q = u.Quantity
# IAU 2015 B3 Table 1; IAU 2012 B2; CGPM SI; CODATA 2022.
L = Q(3.828e26, "W")
R = Q(6.957e8, "m")
GM = Q(1.3271244e20, "m**3/s**2")
G = Q(6.67430e-11, "m**3/kg/s**2")
M = GM / G
earth_mass = Q(3.986004e14, "m**3/s**2") / G
c = Q(299792458, "m/s")
au = Q(149597870700, "m")
year = Q(365.25 * 86400, "s")
myr = 1e6 * year
escape = (2 * GM / R)**0.5
photon = L / (M * c)
accel_unit = "m/s**2"

rows = []


def add(name, source, stated, acceleration=None, note="", *, status=None, **details):
    value = None if acceleration is None else acceleration.to(accel_unit).magnitude
    rows.append(dict(
        architecture=name, source=source, stated=stated,
        status=status or ("as stated, not recomputed" if value is None else "recomputed"),
        acceleration_m_s2=value, note=note, diagnostics=details,
    ))


def number(quantity, unit):
    return quantity.to(unit).magnitude


def cap_accel(angle):
    return photon * sin(angle)**2 / 4


add("Shkadov spherical screen (30° example)", "Shkadov 1987 Eq. 2 and Fig. 3 setup",
    "6.5e-13 quoted by Bădescu–Cathcart chapter §3.4.1; match to this angle unverified",
    cap_accel(pi / 6), "IAU solar values. Original uses a spherical screen with specular reflection.")
add("Shkadov spherical screen (hemisphere comparison)", "Shkadov Eq. 2; Bădescu–Cathcart JBIS §5.1",
    "Hemisphere used in the authors’ comparison", cap_accel(pi / 2))
add("Shkadov parabolic suggestion (30°)", "Shkadov 1987 text following Eq. 2",
    "Paper states twice the spherical thrust", 2 * cap_accel(pi / 6),
    "Literal scaling of the paper’s claim for its 30° example.")
system_mass = Q(1.989e30 + 2.7e27, "kg")  # Chapter §3.4.2
bc_a = L / (2 * c * system_mass)
add("Bădescu–Cathcart A (hemisphere)", "JBIS 2000 Eq. 34; 2006 chapter Eq. 41",
    "Chapter quotes 1.3e-12", bc_a, "IAU luminosity and chapter Sun + planet masses.")
thermal_factor = 1 - (300 / 5760)**4  # Chapter §§3.4.2 and 5
add("Bădescu–Cathcart C (hemisphere)", "JBIS 2000 Eq. 40; 2006 chapter Eq. 42",
    "Chapter finds virtually same thrust as A", thermal_factor * bc_a,
    "Chapter's quoted temperature ratio and unit inner emissivity.",
    thermal_factor=thermal_factor)
add("Bădescu B and 2026 heat/PV update", "2006 chapter §2; Bădescu 2026 §§2–3",
    "Power generation", 0 * photon, "Zero directed thrust by spherical symmetry.",
    status="derived from symmetry")
add("Bădescu–Cathcart Acta Galactic A/C", "Acta Astronautica 58:119–129 (2006), abstract",
    "Acceleration inputs UNVERIFIED for journal version",
    note="See same authors’ independently recomputed chapter equations.")
add("Caplan parabolic", "Caplan §2 Eq. 1", "~4e-13", (2 / 3) * photon,
    "Ideal reflectivity, published coefficient.")
add("Svoronos–Caplan parabolic correction", "2021 Comments, abstract",
    "Prefactor 3/4 times reflectivity", 0.75 * photon, "Ideal reflectivity.")
add("McInnes ring-supported disc", "McInnes 2026 §§6.2, 7.1 and Appendix A",
    "Loose source bound L/(3Mc)", photon / 3,
    "Plane-mirror integral gives (1−3^(-3/2))L/(3Mc) at the stability boundary. The disc intercepts (1−1/√3)/2 of sunlight. Planet illumination remains open.")
add("Laser photon recoil / Shkadov hybrid", "Huang Eq. 3 as momentum scale; survey variant",
    "No verified design figure", photon, "Per full Sun of perfectly directed light; shared photon budget.",
    status="derived ideal bound")
add("Caplan natural He wind", "Caplan §3.2", "Order 1e-16",
    Q(1e11, "g/s") * (0.004 * c) / M)
wind = Q(1e12, "g/s")
wind_gamma = 1 + (L / (wind * c**2)).to("").magnitude
add("Caplan electromagnetic wind acceleration", "Caplan §3.2 pp. 18–19 (manuscript)",
    "~7e-13", wind * c * (wind_gamma**2 - 1)**0.5 / M,
    "Full luminosity into kinetic energy of the stated nascent wind throughput.",
    gamma=wind_gamma)
lift_flow = L / (GM / R)
jet = 0.004 * c
add("Caplan Eq. 7 all-exhaust", "Caplan §3.2 Eq. 7 and n. 9",
    "Order 1e-9", lift_flow * jet / M,
    "One Sun pays ideal lift only; separate fusion energy drives exhaust.",
    lifted_kg_s=number(lift_flow, "kg/s"))
feed = Q(1e12, "kg/s")
he_fraction = 0.25  # Caplan §§3.2–3.3 / project return-jet analysis
return_speed = he_fraction / (1 - he_fraction) * jet
specific_return_work = (1 - he_fraction) * return_speed**2 / 2
specific_lift_work = GM / R
closed_flow = L / (specific_lift_work + specific_return_work)
add("Caplan Fig. 3 with balanced H return (ideal)", "Caplan Fig. 3 §§3.2–3.3; survey closure",
    "Paper gives ~1e-4 c return", he_fraction * closed_flow * jet / M,
    "One Sun pays ideal lift and return kinetic power; gravity and intake neglected in jet balance.",
    balance_speed_km_s=number(return_speed, "km/s"),
    quoted_thrust_fraction=(0.0001 * c / return_speed).to("").magnitude,
    return_W_at_paper_example_flow=number(feed * specific_return_work, "W"),
    full_lift_return_power_fraction=(specific_return_work / specific_lift_work).to("").magnitude)
for efficiency in (3e-8, 6e-6, 0.0024):
    flow = L / (specific_lift_work / efficiency + specific_return_work)
    add(f"Caplan Fig. 3 with simulated lift efficiency {efficiency:g}", "Simulation §2; survey closure",
        "Quiet-Sun brackets and extreme all-corona ceiling", he_fraction * flow * jet / M,
        "Full luminosity available before lift losses, so gross upper screen.")
add("Project Shkadov S / R / R0", "HANDOFF and design case outputs",
    "2.2475e-13 / 4.5173e-11 / 1.0002e-11", note="Project benchmarks entered as given.")
add("Star Tug (published range)", "Svoronos 2020 abstract/preview; Vidal Table 1",
    "7.2e-9–2.3e-6 (secondary, UNVERIFIED against full primary)",
    note="Missing case inputs; no verified mapping from preview to endpoints.")
add("Star Tug orbital pulsing", "Svoronos 2020 introduction preview", "No checked mean thrust",
    note="Requires phase duty, radial impulse and orbit reset.")
tug_mass = Q(1e23, "kg")
tug_distance = 0.4 * au
add("Svoronos introduction gravity check", "Svoronos 2020 introduction preview",
    "Nearly twice the pull for 1e-9 m/s²", G * tug_mass / tug_distance**2,
    "Illustrative static pull, not a powered Star Tug operating point.",
    status="recomputed static pull")
add("Zwicky / Knill externally triggered stellar recoil", "Bădescu–Cathcart chapter §2; Knill original essay",
    "Primary working point UNVERIFIED", note="Zwicky historical concept and Knill fictional scenario.")
add("Criswell and ring-current star lifting", "Criswell 1985 bibliography; Bădescu–Cathcart §2",
    "Primary thrust inputs UNVERIFIED", note="Extraction alone leaves axial momentum unspecified.")
add("Matloff and Lazarus Stars", "Matloff §§2–3; Scoggins & Kipping §§2–3",
    "Stellar mass removal / lifetime", note="Axial momentum unspecified.",
    solar_binding_J_per_kg=number(specific_lift_work, "J/kg"))
duration = 10.7 * myr
evaporation = 3e-9 * M / year  # Vidal §3.1 and Table 1, attributing rate to Fogg
fogg_dv = escape * log((M / (M - evaporation * duration)).to("").magnitude)
add("Fogg (Vidal’s reconstruction)", "Vidal Table 1; Fogg primary UNVERIFIED",
    "6e-11 and 20 km/s in Vidal", fogg_dv / duration,
    "Assumes solar escape speed as terminal directed speed, matching Vidal’s convention.",
    delta_v_km_s=number(fogg_dv, "km/s"))
spider_mass = 2.14 * M
spider_radius = Q(1e9, "m")
spider_escape = (2 * G * spider_mass / spider_radius)**0.5
for name, duty, speed, stated in (
    ("continuous", 1, spider_escape, "3.4e-11"),
    ("10% duty", 0.1, spider_escape, "3.3e-12"),
    ("10% duty, relativistic exhaust", 0.1, 0.75 * c, "1e-9"),
):
    remaining = spider_mass - duty * evaporation * duration
    dv = speed * log((spider_mass / remaining).to("").magnitude)
    add(f"Vidal spider ({name})", "Vidal §3.1 Eqs. 1–2 and Table 1", stated,
        dv / duration,
        "Paper velocity convention; low-speed row needs finite terminal speed. Upper row uses paper’s mass convention.",
        delta_v_km_s=number(dv, "km/s"),
        escape_km_s=number(spider_escape, "km/s"),
        lost_solar_masses=(duty * evaporation * duration / M).to("").magnitude)
add("External stellar assist / solar exchange", "Vidal §4; Hills 1984; Hansen–Zuckerman; Fogg attribution",
    "Geometry-dependent impulse", note="No common encounter geometry or sustained acceleration.")
add("Korycansky Earth–Jupiter via KBO", "Korycansky et al. §2 and abstract",
    "One Earth encounter per ~6000 yr for 1e22 g carrier", 0 * photon,
    "Isolated-system COM effect only. Individual bodies exchange orbital energy and momentum.",
    status="derived from conservation")
earth_dv = Q(1e34, "erg") / (earth_mass * (GM / au)**0.5)
add("Korycansky Earth impulse equivalent", "Korycansky 2004 §2, p. 117; 2001 §2",
    "Order 1e34 erg every 6000 years", earth_dv / (6000 * year),
    "Equivalent tangential acceleration for circular Earth, averaged across discrete flybys.",
    delta_v_m_s_per_pass=number(earth_dv, "m/s"))
add("McInnes Earth sail", "McInnes 2002 abstract", "Earth-sail COM acceleration, value UNVERIFIED",
    note="Solar-system COM recoil and Earth orbit modification are different observables.")
asteroid_pull = G * Q(2e4, "kg") / Q(150, "m")**2
add("Lu–Love gravity tractor", "Lu & Love 2005, preprint p. 2",
    "About 4.2e-3 m/s/yr scaled by (100 m/d)^2",
    asteroid_pull, "Asteroid acceleration only. Stellar application is the Star Tug.",
    delta_v_m_s_per_year=number(asteroid_pull * year, "m/s"))
belt = 0.0197 * earth_mass
add("Kuiper belt as expendable reaction mass", "Pitjeva & Pitjev abstract; survey variant",
    "No published whole-Sun acceleration located", belt * escape / (myr * M),
    "Illustrative 1 Myr spending the measured inventory at solar escape speed at infinity.",
    status="derived scenario", belt_kg=number(belt, "kg"),
    total_delta_v_m_s=number(belt * escape / M, "m/s"))
add("Dyson-powered cold surface propellant", "Project A_speedlimit §1; survey use",
    "3.117e-10 times useful luminosity fraction", L / (M * escape),
    "Ideal one-luminosity lift plus neutral cold terminal kinetic energy budget.",
    status="derived ideal bound", escape_km_s=number(escape, "km/s"),
    ideal_mass_flow_kg_s=number(L / escape**2, "kg/s"))
add("Hooper star harvesting (solar example)", "Hooper Eq. 2.3",
    "~0.012c in 1 Gyr at perfect efficiency", (2 * L * 1000 * myr / M)**0.5 / (1000 * myr),
    "Energy-only mean acceleration over paper interval, conditional on a momentum-export mechanism.",
    status="recomputed kinematic equivalent")
add("Lingam–Loeb mass-energy to thrust", "Lingam & Loeb Eqs. 8–10",
    "Speed envelope, depends on mass extraction duration and conversion",
    note="No single physical acceleration; useful relation for pure photons is a = µ q c / M.")
add("Huang Gaia search", "Huang et al. Eqs. 2–3, §§IV–V",
    "2.60e-4 threshold, not a propulsion claim",
    note="No acceleration calculated for a physical design.",
    photon_equivalent_solar_luminosities=(Q(2.60e-4, accel_unit) / photon).to("").magnitude)
add("Zuckerman / Hansen migration", "Zuckerman 1985, 2022; Hansen & Zuckerman 2021",
    "Population or flight opportunity", note="No moving-star acceleration model.")

assert 6.4e-13 < number(photon, accel_unit) < 6.5e-13
assert abs((return_speed / c).to("").magnitude - 0.004 / 3) < 1e-15
assert len({row["architecture"] for row in rows}) == len(rows)
assert all(row["acceleration_m_s2"] is None or row["acceleration_m_s2"] >= 0 for row in rows)

out = Path(__file__).resolve().parent / "out"
out.mkdir(exist_ok=True)
report = {
    "nominal_solar_mass_kg": number(M, "kg"),
    "nominal_solar_escape_m_s": number(escape, "m/s"),
    "photon_limit_m_s2": number(photon, accel_unit),
    "rows": rows,
}
(out / "survey.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
lines = [
    "# Stellar-engine acceleration calculations", "",
    f"Nominal-Sun photon bound {number(photon, accel_unit):.6g} m/s²; surface escape speed "
    f"{number(escape, 'km/s'):.6g} km/s. See ../sources.md for source access and ../SURVEY.md for the design review.", "",
    "| Architecture | Source location | Stated | Calculated (m/s²) and status | Interpretation |",
    "|---|---|---|---|---|",
]
for row in rows:
    a = row["acceleration_m_s2"]
    result = row["status"] if a is None else f"{a:.6g} ({row['status']})"
    lines.append(f"| {row['architecture']} | {row['source']} | {row['stated']} | {result} | {row['note']} |")
(out / "survey.md").write_text("\n".join(lines) + "\n")
print(f"Wrote {len(rows)} survey rows to {out}")
