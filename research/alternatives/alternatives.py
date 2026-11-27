"""Rebuild the comparison from the included worker data and unit-checked equations."""
import json
from pathlib import Path
from math import acos, cos, degrees, log10, pi, radians, sin, sqrt
from os import environ
from tempfile import TemporaryDirectory

from pint import UnitRegistry

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
u = UnitRegistry()
A = u.m / u.s**2
L = 3.828e26 * u.W
GM = 1.3271244e20 * u.m**3 / u.s**2
M = GM / (6.67430e-11 * u.m**3 / u.kg / u.s**2)
c = 299792458 * u.m / u.s
b = GM / (6.957e8 * u.m)
w = (2 * b)**0.5
T = 1e6 * 365.25 * 86400 * u.s
LY = c * T / 1e6
D = 4.37 * LY
AU = 149597870700 * u.m
DISC_RIM_COSINE = 1 / sqrt(3)
DISC_COEFFICIENT = (1 - DISC_RIM_COSINE**3) / 3
EPS = 0.1
P = EPS * L
COLD = (L / (M * w)).to(A).magnitude
PHOTON = (L / (M * c)).to(A).magnitude
ALPHA, POLE, OORT = 2.3e-12, 4.5e-11, 2e-14
LIKELY = "LIKELY NEW (configuration)"
LIT, VAR = "PROPOSED IN LITERATURE", "VARIANT"


def read(path):
    return json.loads((ROOT / path).read_text())


def march(a, burn=None):
    """One-way burn then coast, with symmetric split of finite impulse for braking."""
    if a is None:
        return None
    acceleration = a * A
    data = {}
    for horizon in (1, 10):
        push = min(horizon, burn) if burn is not None else horizon
        dv = acceleration * push * T
        dx = dv * (horizon - push / 2) * T
        data[str(horizon)] = {'dv_km_s': dv.to('km/s').magnitude,
                              'distance_ly': (dx / LY).to('').magnitude}
    travel = (2 * (D / acceleration)**0.5 / T).to('').magnitude if a else None
    if travel is not None and burn is not None and travel > burn:
        # Spend half the allowed burn accelerating and half braking.
        peak = acceleration * burn * T / 2
        travel = (D / peak / T).to('').magnitude + burn / 2
    data['brake_Myr'] = travel
    return data


def fmt(value):
    return '—' if value is None else f'{value:.3g}'


def add(key, name, label, source, mechanism, power, formula, values=None, *,
        basis="Fixed source case", lift="Pass: no solar gas lift",
        hover="Pass: no opposed-jet hover", regime="cold", eps=EPS,
        burn=None, scope="solar", grade=None, caveat=""):
    low, mid, high = values if values is not None else (None,) * 3
    numeric = mid is not None
    assert not numeric or 0 <= low <= mid <= high
    applicable = scope in {"solar", "trim"}

    def screen(v, lim):
        return "pass" if v <= lim else "exceeds"

    def bound(v):
        if not numeric or not applicable:
            return "—"
        if regime == "cold":
            return "pass" if v <= eps * COLD * (1 + 1e-9) else "exceeds"
        if regime == "photon":
            limit = PHOTON * (2 - eps) * eps
            return "photon pass" if v <= limit * (1 + 1e-9) else "photon exceeds"
        if regime == "mixed":
            return "shared cold+photon ledger pass" if v <= (
                eps / 2 * COLD + (2 - eps / 2) * eps / 2 * PHOTON) else "exceeds"
        return regime

    cases = {}
    for tag, v in zip(("low", "central", "high"), (low, mid, high)):
        checks = [screen(v, ALPHA), screen(v, POLE), screen(v, OORT)] if numeric and applicable else ["—"] * 3
        if scope == "trim" and numeric:
            checks[:2] = ["ideal matched; unverified"] * 2
        cases[tag] = dict(a_m_s2=v, kinematics=march(v, burn) if applicable or scope == "external" else None,
                          alpha=checks[0], pole=checks[1], oort=checks[2], bound=bound(v),
                          ratio_to_cold_reference=v / (eps * COLD) if numeric and applicable else None)
    rows.append(dict(id=key, architecture=name, label=label, source=source,
                     mechanism=mechanism, power=power, formula=formula,
                     assumptions=basis, lift=lift, hover=hover, scope=scope,
                     sunlight_fraction_for_bound=eps, max_active_burn_Myr=burn,
                     caveat=caveat, grade=grade, cases=cases))


def fixed(a):
    return (a,) * 3


def value(q):
    return q.to(A).magnitude


def wind(power, q, v):
    beta = (v / c).to('').magnitude
    root = sqrt(1 - beta**2)
    kinetic = power + q * c**2 * beta**2 / (root * (1 + root))
    return (2 * q * kinetic + (kinetic / c)**2)**0.5 / M


rows = []
CAP = "Caplan 2019 §§2–3, doi:10.1016/j.actaastro.2019.08.027"
SIM = "Project simulation §§2,4–6 and HANDOFF"
OPT = "Fail: ordinary-light lift"
JET = "Fail: opposed-jet hover in project simulation"
STAT = "Conditional: radiation-supported structure; no opposed jets"
EM = "Conditional: engineered solar extraction unverified"
ORBIT = "Conditional: orbiting coupling; no opposed jets"
SUN = "Swarm sunlight"
survey = read("S_survey/out/survey.json")["rows"]
# Metadata below follows the survey row order. The original record travels with each row.
# Fixed geometry snapshots preserve the survey's source mass convention.
meta = [
    ("Spherical return", "L sin²θ/(4Mc)", "photon", 1, STAT),
    ("Spherical return", "L sin²θ/(4Mc)", "photon", 1, STAT),
    ("Parabolic reflector", "2 L sin²θ/(4Mc)", "photon", 1, STAT),
    ("Reflected and reradiated photons", "L(1−cos θ)/(2Mc)", "photon", 1, STAT),
    ("Photon recoil and heat extraction", "(1−(300/5760)^4)L/(2Mc)", "photon", 1, STAT),
    ("Symmetric power harvesting", "0 by symmetry", "photon", 1, STAT),
    ("Galactic application of Class A/C", "Journal working point unverified", "photon", 1, STAT),
    ("Parabolic reflector", "2L/(3Mc)", "photon", 1, STAT),
    ("Corrected parabolic reflector", "3L/(4Mc)", "photon", 1, STAT),
    ("Ring constrains reflector translation", "≤ L/(3Mc), loose source bound", "photon", 1, STAT),
    ("Mirror plus directed light", "≤ L/(Mc)", "photon", 1, ORBIT),
    ("Capture and fuse native He wind", "qHe v/M", "Pre-escaped feed + fusion", 1, JET),
    ("Boost naturally escaped wind", "√(2qP+(P/c)²)/M", "Pre-escaped feed; relativistic momentum ledger", 1, "Coupling open"),
    ("Optically lifted all-stream exhaust", "Lv/(Mb)", "Fusion pays terminal kinetic work", 1, "Coupling open"),
    ("He exhaust and H return", "fHe Lv/[M(b/η+ (1−fHe)vr²/2)]", "Fusion pays terminal kinetic work", 1, JET),
] + [("He exhaust and H return", "fHe Lv/[M(b/η+(1−fHe)vr²/2)]",
      "Fusion pays terminal kinetic work", 1, JET)] * 3 + [
    ("Project hardware", "See S/R/R0 below", "—", 1, "See split cases"),
    ("Hovering gravitational pull", "G mtug/r² instantaneously", "Power closure UNVERIFIED", 1, "Active hover; distinct from twin jets"),
    ("Pulsed orbital gravitational pull", "Average axial pull over duty and orbit", "Power closure UNVERIFIED", 1, ORBIT),
    ("Static gravity illustration", "G mtug/r²", "Power closure UNVERIFIED", 1, "Active hover"),
    ("Directed stellar eruptions", "Net axial ejecta momentum per time / M", "Stellar internal energy", 1, "Unspecified"),
    ("Ring-current extraction", "Requires directed exhaust qv/M", "Swarm power concept", 1, "Unspecified"),
    ("Solar lifetime extension by mass removal", "Axial momentum unspecified", "External extraction work", 1, "Unspecified"),
    ("Direct stellar mass ejection", "v ln(Mi/Mf)/Δt", "Original power source UNVERIFIED", 1, "Unspecified"),
    *[("Pulsar-driven donor ablation", "v ln(Mi/Mf)/Δt (paper convention)", "External compact companion", 1, "No Caplan station")] * 3,
    ("External gravity assist or solar exchange", "Encounter-dependent impulse", "External orbital energy", 1, "No Caplan station"),
    ("Repeated Earth–carrier–Jupiter transfers", "0 retained COM recoil", "Internal orbital exchange", 1, "No Caplan station"),
    ("Earth-only orbital impulse equivalent", "ΔE/(mEarth vEarth Δt)", "Internal orbital exchange", 1, "No Caplan station"),
    ("Gravitational pull on Earth by sail", "Earth response depends on sail mass and standoff", "Sunlight", 1, STAT),
    ("Gravity tractor on asteroid", "G mtug/r²", "Spacecraft propulsion", 1, "Active spacecraft hover"),
    ("Export Kuiper mass", "stock v/(M Δt)", "Swarm sunlight", 1, ORBIT),
    ("Optimized cold surface jet", "εL/(Mw)", "cold", 1, "Coupling open"),
    ("Harvest and migrate stars", "√(2Lt/M)/t energy-only", "Momentum closure missing", 1, "Unspecified"),
    ("Convert extracted mass to beam", "μ q c/M for photon exhaust", "Rest-mass energy", 1, "Unspecified"),
    ("Astrometric acceleration search", "No engine working point", "—", 1, "—"),
    ("Population migration and encounters", "No engine working point", "—", 1, "—"),
]
assert len(meta) == len(survey)
non_solar = {18, 21, 24, 26, 27, 28, 29, 31, 32, 33, 36, 38, 39}
for i, (record, (mechanism, formula, regime, eps, hover)) in enumerate(zip(survey, meta)):
    label = {10: VAR, 14: VAR, 15: VAR, 16: VAR, 17: VAR, 18: VAR,
             21: LIT, 25: VAR, 31: VAR, 34: VAR, 35: VAR}.get(i, LIT)
    if i in {6, 38, 39}:
        label = "LITERATURE CONTEXT"
    a = record["acceleration_m_s2"]
    grade = {2: (0.65, 0.5, 0.75), 3: (0.8, 0.5, 0.75),
             4: (0.75, 0.45, 0.7), 8: (0.9, 0.58, 0.82),
             9: (1., 0.70, 0.9)}.get(i)
    source = f"{record['source']} [survey source ledger](../S_survey/sources.md)"
    add(f"S{i+1:02}", record["architecture"], label, source, mechanism,
        SUN if regime in {"cold", "photon"} else
        "Swarm sunlight + fusion" if 13 <= i <= 17 else
        "Swarm sunlight + native wind" if i == 12 else regime, formula,
        None if a is None else fixed(a), basis=record["status"] + ". " + record["stated"],
        lift=OPT if 13 <= i <= 17 else EM if i in {19, 20, 23, 35} else
        "Unknown" if i in {18, 19, 20, 22, 24, 25, 36, 37} else "Pass: no ordinary-light lift",
        hover=hover, regime=regime, eps=eps, burn=1 if i == 34 else None,
        scope="external" if i in {26, 27, 28} else "context" if i in non_solar else "solar",
        grade=grade, caveat=record["note"])

for key, a, basis, grade in (
    ("S", 2.2475e-13, "0.559 AU project hardware", (.85, .52, .77)),
    ("R", 4.5173e-11, "Retired 50% optical lift; fusion-assisted H return", None),
    ("R0", 1.0002e-11, "Retired 50% optical lift; sunlight-powered H return", None),
):
    add(key, f"Project Case {key}", VAR, SIM, "Project photon cap" if key == "S" else "Balanced H/He jets",
        SUN if key == "S" else "Sunlight + fusion", "a from project simulations", fixed(a),
        basis=basis, lift="Pass: photons only" if key == "S" else OPT, hover=STAT if key == "S" else JET,
        regime="photon" if key == "S" else "Extra fusion energy; cold premise differs",
        eps=1 if key == "S" else EPS, grade=grade)

return_work = 0.75 * (0.004 * c / 3)**2 / 2
optical = (3e-8, sqrt(3e-8 * 6e-6), 6e-6)
add("DERATED", "Caplan balanced He pusher, 10% screen", VAR, CAP + "; " + SIM,
    "Sunward H and outbound fusion jet", "Sunlight + fusion",
    "0.25 εL (0.004c)/[M(b/ηlift + H jet work)]",
    tuple(value(0.25 * P * (0.004*c) / (M * (b/e + return_work))) for e in optical),
    basis="ηlift = 3e−8 / geometric midpoint / 6e−6; ideal H accelerator",
    lift=OPT, hover=JET, regime="Extra fusion energy; cold premise differs")

new = read("N_new/out/new_designs.json")
new_low_high = new["accelerations_m_s2_by_epsilon"]["0.1"]
new_titles = [
    ("EM", "Inductive extraction and magnetic exhaust", VAR, "Criswell-style extraction; original hardware UNVERIFIED", "Open flux and electrical work", "ηP/(Mw)", None),
    ("AW", "Alfvén-wave open-flux drive", LIKELY, "Cranmer et al. §§2–3,8 as mechanism precedent", "Wave pressure accelerates plasma", "ηP/(Mw)", None),
    ("BEAM", "Particle-beam chromospheric drive", VAR, "Zwicky concept; Emslie absorption precedent", "Particle heating of open flux", "ηP/(Mw)", None),
    ("RF", "Microwave coronal drive", VAR, "Novelty UNVERIFIED; Wang et al. §2 as absorption precedent", "Resonant heating of open flux", "ηP/(Mw)", None),
    ("RING", "Displaced gravity-tug ring", VAR, "Star Tug + displaced orbits; N_new §1", "Orbiting exhaust tugs pull Sun by gravity", "dηP/(Mw); F = GM mfleet z/r³", None),
    ("WIND", "Natural wind funnel and accelerator", VAR, "Caplan §3; Cohen; Pinto Fig. 8", "Capture and redirect native wind", "√(2qK+(K/c)²)/M", (.66, .42, .77)),
    ("TRIM", "Planet photon trim plus solar mass drive", LIKELY, "N_new §2; McInnes 2002 Earth-sail antecedent", "Match Sun and all planet accelerations", "dP/(M☉w/η+Mplanets c/ηγ)", None),
    ("KBO", "Kuiper-belt mass drivers", VAR, "Pitjeva & Pitjev Eq. 3 and Table 4", "Export limited orbital stock", "√(2qK+(K/c)²)/M; q ≤ stock/t", None),
    ("OORT", "Intercept and eject stripped comets", LIKELY, "N_new §2 and inventory equations", "Recycle stripped comets as exhaust", "√(2qK+(K/c)²)/M; q ≤ stock/t", None),
    ("ISM", "Interstellar magnetic brake", VAR, "Gros §1; Bzowski et al. abstract", "Deflect incoming interstellar ions", "2ηρAU²/M", None),
    ("LASER", "Directional laser swarm", VAR, "Photon recoil; N_new component evidence", "Emit directional light from coupled modules", "ηγP/(Mc)", (.75, .46, .83)),
    ("HYBRID", "Photon and natural-wind gravity ring", VAR, "Caplan §§2–3; Class C", "Split power equally between wind and light", "ηγP/(2Mc)+Fwind(P/2)/M", (.63, .37, .78)),
    ("MIRROR", "Shkadov mirror plus electromagnetic drive", VAR, "Shkadov Eq. 2; Caplan §3", "Separate passive cap and cold mass drive", "ηm f(1−f)L/(Mc)+ηP/(2Mw)", None),
    ("FUSION", "Fusion feedback into electromagnetic lift", VAR, "Caplan §3; AME2020 ⁴He/¹²C; N_new equations", "Recycle reactor output into lift and cold nozzle", "s w min(qcap,P/D)/M if D>0; s w qcap/M otherwise", None),
    ("OPT", "Ordinary-light lift control", LIT, "Caplan §3.2; simulation §2", "Optically heat surface and export cold jet", "ηP/(Mw)", None),
]
assumptions = {
    "EM": "1–30% assumed net directed efficiency; zero possible",
    "AW": "0.1–10% assumed net, with wave-transport precedents only",
    "BEAM": "0.01–3% assumed net; stopping depth is state dependent",
    "RF": "0.01–3% assumed net; absorption precedent only",
    "RING": "1–30% directed-efficiency scenario with illustrative 80% delivery; ring uses EM feed",
    "WIND": "1–100% capture; 14.25–31.9% component-analogy sunlight conversion",
    "TRIM": "1–30% mass drive and 5–23.8% photon efficiency; independent emission, 80% delivery and exact tracking",
    "KBO": "1–100% of measured belt in 1 Myr; jet efficiency as WIND",
    "OORT": "1–100% of a reference Earth-system mass in 1 Myr; jet efficiency as WIND",
    "ISM": "100 AU radius; 10–100% momentum transfer; prescribed inflow",
    "LASER": "5–23.8% PV times laser component analogy; before transport",
    "HYBRID": "WIND and LASER assumptions; half power to each",
    "MIRROR": "1–30% net mass drive; 50–100% ideal cap thrust factor; f=ε/2",
    "FUSION": "1–30% lift and recovery; 57–67% nozzle analogy; stipulated feed cap",
    "OPT": "3e−8–6e−6 simulation lift coefficient as directed equivalent",
}
# Independently reproduce a cold endpoint and the high wind endpoint from
# the cited representative feed assumptions.
assert abs(new_low_high["RING"][0] / (0.8 * 0.01 * EPS * COLD) - 1) < 0.002
high_wind_feed = 6.9e-14 * M / (T / 1e6)
wind_high = value(wind(0.476 * 0.67 * P, high_wind_feed, 800 * u.km/u.s))
assert abs(new_low_high["WIND"][1] / wind_high - 1) < 0.002
for key, name, label, source, mech, formula, grade in new_titles:
    low, high = new_low_high[key]
    regime = {
        "WIND": "Pre-escaped feed; relativistic momentum ledger",
        "KBO": "Orbital feed; power + stock ledger",
        "OORT": "Orbital feed; power + assumed stock ledger",
        "ISM": "External flow; 2ηρAU² ledger",
        "HYBRID": "Pre-escaped feed + photon budget",
        "MIRROR": "mixed",
        "FUSION": "Extra fusion energy; cold premise differs",
        "LASER": "photon",
    }.get(key, "cold")
    caveat = {
        "TRIM": "Exact matched forcing cancels planetary differential thrust only. Oort and solar mass loss remain.",
        "OORT": "Requires seed thrust, collection and favorable inlet momentum; circular stock proxy.",
        "ISM": "Directional brake only; range and distances are formal fixed-flow equivalents.",
        "RING": "Prescribed point-tug shutdown checked by N_new; feed, local recoil, escaping plume and torque ledger unclosed.",
        "FUSION": "Self-powered regime conditional; no demonstrated fusion or lift closure.",
    }.get(key, "")
    add(key, name, label, source + " [new-design source ledger](../N_new/sources.md)", mech,
        "Relative ISM flow" if key == "ISM" else SUN + (" + fusion" if key == "FUSION" else ""),
        formula, (low, sqrt(low * high), high),
        basis="10% common capture where powered. " + assumptions[key],
        lift=OPT if key == "OPT" else EM if key in {
            "EM", "AW", "BEAM", "RF", "RING", "TRIM", "MIRROR", "FUSION"} else "Pass: no solar gas lift",
        hover=ORBIT if key not in {"OPT", "EM", "AW", "BEAM", "RF"} else
        "Conditional: anchored-field recoil assumed; no opposed jets",
        regime=regime, grade=grade, scope="trim" if key == "TRIM" else "solar",
        burn=1 if key in {"KBO", "OORT"} else None, caveat=caveat)
    rows[-1]["endpoint_grids_m_s2_by_epsilon"] = {
        eps: grid[key] for eps, grid in new["accelerations_m_s2_by_epsilon"].items()
    }

bounds = read("P_bounds/out/bounds.json")
extra = [
    (0, "Directed photon rejection", "εL/(Mc)", "photon", None),
    (1, "Select favorable incident rays", "(2−ε)εL/(Mc)", "photon", None),
    (2, "Radiation-supported mirror", "0.9 min(ε,½)L/(2Mc)", "photon", None),
    (4, "Cold surface exhaust", "εL/(Mw)", "cold", None),
    (5, "Optimized helium fusion exhaust", "εL p_eff/(Mb)", "Extra fusion energy; cold premise differs", None),
    (6, "Optimized hydrogen fusion exhaust", "εL p_eff/(Mb)", "Extra fusion energy; cold premise differs", None),
    (9, "Passive reflection of ambient ISM", "2ρAV²/M", "External flow momentum", None),
    (10, "Accelerate gathered ambient material", "q(V+p_out/kg)/M", "External feed + sunlight", None),
]
for i, mech, formula, regime, grade in extra:
    case = bounds["comparison"][i]
    add(f"P{i+1:02}", case["engine"], VAR, "P_bounds § comparison [bound source ledger](../P_bounds/sources.md)",
        mech, "Relative flow" if i == 9 else SUN + (" + fusion" if i in {5, 6} else ""),
        formula, fixed(case["0.1"]["a_m_s2"]), basis="Ideal reference; 10% of L when powered",
        lift=EM if i in {4, 5, 6} else "Pass: no solar gas lift",
        hover="Coupling open" if i != 2 else STAT, regime=regime, grade=grade,
        caveat=case["issues"])
    rows[-1]["one_sun_reference_m_s2"] = case["1.0"]["a_m_s2"]

# Selected operational photon scenario. This is an engineering sensitivity, not a
# measured efficiency for McInnes's system.
add("DISC", "Ring-supported photon research reference", VAR, "McInnes 2026 §§6.2,7.1 and Appendix A",
    "Ring stabilizes photon reflector in ideal model", "Incident sunlight on source geometry",
    "g (1−cos³θ)L/(3Mc)", tuple(g * PHOTON * DISC_COEFFICIENT for g in (.5, .75, 1)),
    basis="Plane-mirror integral at the limiting rim angle. Multipliers 0.5/0.75/1 are assumed performance sensitivities.",
    hover=STAT, regime="photon", eps=1, grade=(1, .7, .9),
    caveat="Solid reflective disc fails the unmitigated illumination check. Attitude, flexure and reversal remain open.")
next(r for r in rows if r["id"] == "S10")["grade"] = None

for key, name, source, mech, formula in (
    ("ST", "Starshot sail probe", "Parkin §5.1 [bound source ledger](../P_bounds/sources.md)", "Laser sail flyby", "c·0.2 cruise; light pressure during launch"),
    ("SHIP", "Swarm-powered ship illustration", "P_bounds payload example", "Accelerate crewed payload; separate braking", "Ekin=(γ−1)mc²"),
    ("STOCK", "Finite-body ejection (belt, inner Oort, Jupiter)", "P_bounds stock comparison", "One-shot ejecta recoil", "Δv ≤ m v/Mretained"),
):
    add(key, name, LIT if key == "ST" else VAR, source, mech,
        "Laser array" if key == "ST" else SUN, formula, scope="context", regime="—",
        caveat="Payload or impulse observable; stellar constant-acceleration calculation is inapplicable.")
    rows[-1]["other_observables"] = bounds[{"ST": "starshot", "SHIP": "ship", "STOCK": "ejection"}[key]]

speedup = read("../speedup/out/speedup.json")["cases"]
speedup_meta = [
    ("He jet + solar H return", "fHe Pv/[M(b/η+return work)]", 0.1),
    ("All lifted gas escapes at 0.004c", "Pv/(Mb)", 0.1),
    ("All lifted gas escapes at 0.004c", "Pv/(Mb)", 1.0),
    ("He jet + solar H return", "fHe Pv/[M(b/η+return work)]", 1.0),
    ("He jet + solar H return, 10% lift", "fHe Pv/[M(b/η+return work)]", 0.1),
    ("Use fusion for H return", "fHe Pv/(Mb)", 0.1),
    ("Faster He nozzle and fusion H return", "qHe p_eff/M", 0.1),
    ("Recycle He fusion power into lift", "qHe v/M with recycled power", 0.1),
    ("Expel H and He fusion ash", "q p_eff/M", 0.1),
    ("Cold polar outflow at 10% conversion", "0.1 P/(Mw)", 0.1),
    ("Ideal cold polar outflow", "P/(Mw)", 0.1),
    ("Full burn with fusion-fed lift", "q p_eff/M at throughput cap", 0.1),
    ("Full burn at reduced throughput", "q p_eff/M at reduced cap", 0.1),
    ("Spherical cap", "L/(4Mc)", 1.0),
    ("Combined corrected He jet and separate cap", "aHe+a_cap", 0.1),
    ("Direct sunlight as photons", "P/(Mc)", 0.1),
    ("Store sunlight in antimatter; emit photons", "P/(Mc) ideal average", 0.1),
    ("Accelerate native wind", "√(2qP+(P/c)²)/M", 1.0),
    ("Accelerate native wind", "√(2qP+(P/c)²)/M", 0.1),
    ("Fuse He from native wind", "qHe v/M", 0.1),
    ("Spherical cap at selected interception", "ε(1−ε)L/(Mc)", 0.1),
    ("Mine Jupiter and eject its material", "q v/M, q limited by inventory", 0.1),
]
assert len(speedup) == len(speedup_meta)
for i, ((name, case), (mechanism, formula, eps)) in enumerate(zip(speedup.items(), speedup_meta)):
    photon_case = i in {13, 15, 16, 20}
    fusion_case = i < 9 or i in {11, 12, 14, 19}
    regime = "photon" if photon_case else "cold" if i in {9, 10} else (
        "External stock; power and inventory ledger" if i == 21 else
        "Pre-escaped stock; power and momentum ledger" if i in {17, 18} else
        "Extra fusion energy; cold premise differs"
    )
    add(f"U{i+1:02}", name, VAR,
        "[Speedup §§1,4 and synthesis](../../speedup/SPEEDUP.md)",
        mechanism, "Swarm sunlight + fusion" if fusion_case else SUN,
        formula, fixed(case["a_m_s2"]),
        basis=f'Prior model. Capture {eps:.0%}; source grade {case["grade"]}.',
        regime=regime, eps=eps, burn=case["budget_burn_time_Myr"],
        lift=OPT if i in {0, 1, 2, 3, 4, 5, 6, 8, 14} else
        EM if i in {7, 9, 10, 11, 12} else "Pass: no solar gas lift",
        hover=JET if i in {0, 3, 4, 5, 6, 14, 19} else
        STAT if i in {13, 20} else "Coupling open; no verified station",
        caveat="Consuming Jupiter fails the eight-planet retention objective." if i == 21 else
        "Source initial acceleration; this table uses fixed-rate kinematics. Source also models changing solar mass.")
    if i == 21:
        for point in rows[-1]["cases"].values():
            point["alpha"] = point["pole"] = "fails: consumes Jupiter"

weights = {
    "balanced": (.35, .30, .20, .15),
    "speed first": (.75, .10, .10, .05),
    "fault first": (.15, .20, .25, .40),
}
rankings = {}
for profile, weight in weights.items():
    results = []
    for row in rows:
        if row["grade"] is None:
            continue
        a = row["cases"]["central"]["a_m_s2"]
        capped = min(a, ALPHA)  # Give no ranking credit for unverified trim.
        speed = max(0, 1 + log10(capped / ALPHA) / 3)
        confidence, engineering, faults = row["grade"]
        components = (speed, confidence, engineering, faults)
        score = sum(wt * component for wt, component in zip(weight, components))
        results.append(dict(id=row["id"], score=score, capped_a_m_s2=capped,
                            components=components, brake_at_cap_Myr=march(capped)["brake_Myr"]))
    rankings[profile] = sorted(results, key=lambda item: (-item["score"], item["id"]))

# Source geometry and first-order isolated-Neptune check for the plotted
# fixed-distance history. The target direction follows design/sim/nbody.py.
alpha_ra, alpha_dec, obliquity = map(radians, (219.9021, -60.8340, 23.43928))
projection = sqrt(1 - (sin(alpha_dec)*cos(obliquity)
                       - cos(alpha_dec)*sin(alpha_ra)*sin(obliquity))**2)
disc_fraction = (1 - DISC_RIM_COSINE) / 2
earth_shadow_fraction = acos(DISC_RIM_COSINE / projection) / pi
legacy_disc_a = PHOTON / 4
disc_a = .75 * PHOTON * DISC_COEFFICIENT
disc_leg = march(disc_a)["brake_Myr"] * T / 2
neptune_speed = (GM / (30.06992276 * AU))**0.5
disc_optics = {
    "intercepted_luminosity_fraction": disc_fraction,
    "rim_half_angle_deg": degrees(acos(DISC_RIM_COSINE)),
    "earth_direct_shadow_orbit_fraction": earth_shadow_fraction,
    "exact_boundary_axial_force_in_L_over_c": DISC_COEFFICIENT,
    "legacy_benchmark_a_m_s2": legacy_disc_a,
    "legacy_benchmark_brake_Myr": march(legacy_disc_a)["brake_Myr"],
    "legacy_benchmark_peak_speed_m_s": (legacy_disc_a*A*march(legacy_disc_a)["brake_Myr"]*T/2).to("m/s").magnitude,
    "alpha_direction_projection_on_ecliptic": projection,
    "benchmark_peak_speed_m_s": (disc_a*A*disc_leg).to("m/s").magnitude,
    "radial_velocity_change_time_Gyr": (22.332*u.km/u.s/(disc_a*A)/(1000*T)).to("").magnitude,
    "isolated_neptune_midcourse_delta_e": (1.5*disc_a*A*projection*disc_leg/neptune_speed).to("").magnitude,
}

def score_at(a, grades, profile):
    speed = max(0, 1 + log10(min(a, ALPHA) / ALPHA) / 3)
    return sum(x*y for x, y in zip((speed, *grades), weights[profile]))


disc_grade = (1., .70, .90)
parabola_grade = (.90, .58, .82)
parabola_a = PHOTON * .75
parabola_balanced = score_at(parabola_a, parabola_grade, "balanced")
disc_balanced = score_at(disc_a, disc_grade, "balanced")
sensitivity = {
    "disc_score_at_confidence_0p96": score_at(disc_a, (.96, .70, .90), "balanced"),
    "disc_multiplier_needed_to_beat_ideal_parabola": (
        0.75 * 10**(3*(parabola_balanced-disc_balanced)/weights["balanced"][0])),
    "at_10pct_equal_aperture_balanced_scores": {
        "DISC": score_at(.75*(1-(1-2*EPS)**3)*PHOTON/3, disc_grade, "balanced"),
        "S09": score_at(EPS*(2-EPS)*PHOTON, parabola_grade, "balanced"),
    },
    "legacy_speed_first_scores_at_1pct_ring_efficiency": {
        "RING": score_at(.01*EPS*COLD, (.50, .37, .78), "speed first"),
        "S09": score_at(parabola_a, parabola_grade, "speed first"),
    },
    "wind_high_crosses_cold_drive_at_net_eta": new_low_high["WIND"][1] / (EPS*COLD),
    "legacy_ring_net_eta_to_beat_parabola": (
        ALPHA * 10**(3*((score_at(parabola_a, parabola_grade, "speed first")
                        - (.10*.50 + .10*.37 + .05*.78))/.75 - 1)) / (EPS*COLD)),
}

for row in rows:
    row["mission_gates"] = ["Eight-planet moving-target trajectory and reversal unverified"] if row["scope"] in {"solar", "trim"} else []
    if row["id"] in {"DISC", "S08", "S09", "S10", "S"}:
        row["mission_gates"].append("Planet illumination and reflector engineering unresolved")
    if row["id"] in {"EM", "RING", "AW", "BEAM", "RF", "TRIM", "MIRROR", "FUSION"}:
        row["mission_gates"].append("Integrated feed, energy and escaping recoil unverified")
    if row["cases"]["central"]["oort"] == "exceeds":
        row["mission_gates"].append("Nominal thrust exceeds project gentle Oort reference")

summary = {
    "common_capture_fraction": EPS, "fixed_distance_ly": 4.37,
    "cold_sunlit_surface_bound_per_eps_m_s2": COLD, "whole_photon_bound_m_s2": PHOTON,
    "screens_m_s2": dict(alpha=ALPHA, pole=POLE, oort=OORT),
    "screen_only_kinematics": {key: march(a) for key, a in
                               dict(alpha=ALPHA, pole=POLE, oort=OORT).items()},
    "comparison_rows": rows, "weights": weights, "rankings": rankings,
    "ranking_scope": "Research references only. Mission gates remain open.",
    "mission_rankings": [],
    "ranking_sensitivity": sensitivity,
    "disc_optics_and_fixed_history": disc_optics,
    "diagnostics": {
        "escape_km_s": w.to("km/s").magnitude,
        "caplan_balance_return_km_s": (0.004*c/3).to("km/s").magnitude,
        "caplan_as_printed_return_momentum_fraction": 0.0001 / (0.004/3),
        "caplan_eq7_initial_mass_fraction_per_Myr": (L*T/(b*M)).to("").magnitude,
        "ring_net_eta_at_alpha_screen": ALPHA / (EPS*COLD),
        "ring_net_eps_eta_at_pole_screen": POLE / COLD,
        "ring_study": new["diagnostics"],
        "earth_solar_escape_from_circular_1AU_J": (
            GM * (398600.435507*u.km**3/u.s**2)/(2*AU*(GM/M))).to("J").magnitude,
        "ship_beam_over_kinetic": bounds["ship"]["ideal_reflector_incident_J"]/bounds["ship"]["kinetic_J"],
    },
    "reference_payloads": {key: bounds[key] for key in ("starshot", "ship", "earth", "ejection")},
}

assert len({r["id"] for r in rows}) == len(rows)
assert 3.11e-10 < COLD < 3.13e-10 and 6.4e-13 < PHOTON < 6.5e-13
assert abs(march(ALPHA)["brake_Myr"] - 8.49) < 0.03
assert march(ALPHA, 1)["brake_Myr"] > march(ALPHA)["brake_Myr"]
assert all(0 <= item["score"] <= 1 for items in rankings.values() for item in items)
OUT.mkdir(exist_ok=True)
(OUT / "alternatives.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")

lines = [
    "# Stellar engine comparison", "",
    "Low / central / high follow the stated source basis; N scenarios use geometric acceleration midpoints, not forecasts.",
    "Fixed values appear once. Kinematics are fixed-target equivalents using initial rates. Stock rows marked with a 1 Myr budget coast after the burn and split the same impulse budget for braking.",
    "The two Neptune columns apply only to the project’s 1 Myr accelerate/brake forcing. The Oort amplitude is the largest tested gentle case for the project history.",
    "The cold bound applies to sunlight-only export of cold photospheric mass. Changed premises appear in the bound column.",
    "Vidal spider motion uses its own binary acceleration for scale; the Solar System screens do not apply.",
    "A dash denotes an unavailable or inapplicable measurement. Numerical reference rows need not be operational designs.",
    "See [inputs and citations](../sources.md).", "",
    "| ID, architecture, provenance and source | Mechanism and power | Acceleration formula | Assumptions | a (m/s²) | 1 Myr Δv (km/s) / d (ly) | 10 Myr Δv / d | 4.37 ly with braking (Myr) | Lift | Hover | Neptune Alpha | Neptune pole | Oort | Bound |",
    "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
]
for row in rows:
    cases = list(row["cases"].values())

    def across(get):
        vals = [get(case) for case in cases]
        return vals[0] if len(set(vals)) == 1 else " / ".join(vals)

    def kin(case, horizon):
        data = (case["kinematics"] or {}).get(horizon)
        return f'{fmt(data["dv_km_s"])} / {fmt(data["distance_ly"])}' if data else "—"

    def brake(case):
        return fmt((case["kinematics"] or {}).get("brake_Myr"))

    first = f'{row["id"]} {row["architecture"]} · {row["label"]} · {row["source"]}'
    duration = f' Burn budget {fmt(row["max_active_burn_Myr"])} Myr.' if row["max_active_burn_Myr"] else ""
    cells = [first, row["mechanism"] + "; " + row["power"], row["formula"],
             row["assumptions"] + duration + " " + row["caveat"],
             across(lambda case: fmt(case["a_m_s2"])),
             across(lambda case: f'({kin(case, "1")})' if case["kinematics"] else "—"),
             across(lambda case: f'({kin(case, "10")})' if case["kinematics"] else "—"),
             across(brake), row["lift"], row["hover"],
             *(across(lambda case, k=k: case[k]) for k in ("alpha", "pole", "oort", "bound"))]
    lines.append("| " + " | ".join(cell.replace("|", "∣") for cell in cells) + " |")
lines.extend([
    "", "## Payload and Earth benchmarks", "",
    f'Parkin model (ST): {summary["reference_payloads"]["starshot"]["cruise_year"]:.2f} yr cruise for a flyby.',
    f'Ship illustration (SHIP): {summary["reference_payloads"]["ship"]["cruise_year"]:.0f} yr cruise; '
    f'{summary["reference_payloads"]["ship"]["kinetic_J"]:.3g} J acceleration kinetic energy; '
    f'{summary["reference_payloads"]["ship"]["ideal_reflector_incident_J"]:.3g} J intercepted beam floor.', 
    f'Korycansky orbital migration (S31): {summary["reference_payloads"]["earth"]["orbital_energy_J"]:.3g} J '
    'orbital energy in the bounds example; zero net propulsion from internal exchange.',
])
lines.extend(["", "## Mission gates", "",
              "No qualified eight-planet Alpha Centauri architecture. Critical open gates for selected candidates:",
              "", "| ID | Open gates |", "|---|---|"])
for row in rows:
    if row["id"] in {"DISC", "S09", "S", "RING", "EM", "TRIM", "LASER", "WIND"}:
        lines.append(f'| {row["id"]} | ' + ". ".join(row["mission_gates"]) + " |")
for profile, results in rankings.items():
    lines.extend(["", f"## Research comparison · {profile}", "",
                  "| Rank | ID | Score | Alpha-screened a | Four component scores |",
                  "|---:|---|---:|---:|---|"])
    for rank, item in enumerate(results, 1):
        components = ", ".join(f"{x:.2f}" for x in item["components"])
        lines.append(f'| {rank} | {item["id"]} | {item["score"]:.3f} | '
                     f'{item["capped_a_m_s2"]:.3g} | {components} |')
(OUT / "alternatives.md").write_text("\n".join(lines) + "\n")

def make_plot():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    plot_rows = [r for r in rows if r["scope"] in {"solar", "trim"} and
                 (r["cases"]["central"]["a_m_s2"] or 0) > 0]
    plot_rows.sort(key=lambda r: r["cases"]["central"]["a_m_s2"])
    fig, ax = plt.subplots(figsize=(12, 0.29 * len(plot_rows) + 2.8))
    colors = {LIT: "#26618c", VAR: "#676386", LIKELY: "#168374"}
    for i, row in enumerate(plot_rows):
        low, mid, high = [case["a_m_s2"] for case in row["cases"].values()]
        color = colors.get(row["label"], "#555555")
        ax.hlines(i, low, high, color=color, linewidth=2)
        ax.scatter(mid, i, color=color, s=16, zorder=3)
    for x, label, color in (
        (OORT, "Oort screen", "#ac6d22"), (ALPHA, "Neptune Alpha", "#b14a38"),
        (POLE, "Neptune pole", "#b14a38"), (PHOTON, "Whole photon ceiling", "#26618c"),
        (EPS * COLD, "Cold bound at 10% L", "#197452"), (COLD, "Cold bound at full L", "#197452")
    ):
        ax.axvline(x, linestyle=":" if x in {POLE, COLD} else "--", label=label, color=color, alpha=.8)
    ax.set_yticks(range(len(plot_rows)), [r["id"] + "  " + r["architecture"] for r in plot_rows], fontsize=8)
    ax.set_xscale("log")
    ax.set_xlabel("Acceleration magnitude (m/s²)")
    ax.set_title("Stellar engine comparison | model cases and physical reference lines")
    ax.grid(axis="x", alpha=.15)
    reference_legend = ax.legend(loc="lower right", fontsize=8)
    ax.add_artist(reference_legend)
    ax.legend(handles=[Line2D([], [], color=color, marker="o", label=label)
                       for label, color in colors.items()],
              loc="upper left", fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / "ranking.png", dpi=150)
    plt.close(fig)

with TemporaryDirectory(dir=OUT) as cache:
    environ["MPLCONFIGDIR"] = cache
    make_plot()
print(f"Wrote {len(rows)} comparisons and {len(rankings)} rankings to {OUT}")
