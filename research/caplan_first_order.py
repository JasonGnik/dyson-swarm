"""First-order Caplan (2019) / Shkadov stellar-engine numbers, recomputed with pint.

Run:  ../design/.venv-dyson/bin/python caplan_first_order.py
Writes research/out/caplan_first_order.json and .md next to this script.

Source equations (Caplan 2019, Acta Astronautica 165:96-104, doi:10.1016/j.actaastro.2019.08.027,
preprint text: archive.org/details/42308):
  passive (Shkadov-like) sail:   a ~ (1/2 + 1/6) * eps * L / (c M)          (Sec. 2)
  active jet:                    a = mdot_exhaust * <v> / M                  (Sec. 3)
  max lift rate:                 mdot_max = eps * L / (G M / R)              (Sec. 3.2, fn 9)
  combined:                      a = 3.0e-7 eps (<v>/c) (M/Msun)^2.3 m/s^2    (Eq. 7)
Kinematics are straight-line, constant acceleration (d = a t^2 / 2, dv = a t). That ignores the
Sun's galactic orbit, which a real trajectory must include (Caplan also quotes deflections this way).
"""
import json, math, pathlib, sys  # Use math.pi for geometric factors.
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "design" / "calcs"))
from common import ureg, Q_, P  # noqa: E402  (same pint registry + params.yaml as the design calcs)

C = P["constants"]
L = Q_(C["L_sun_W"], "W")
GM = Q_(C["GM_sun_m3_s2"], "m^3/s^2")
c = Q_(C["c_m_s"], "m/s")
AU = Q_(C["AU_m"], "m")
M_sun = (GM / Q_(6.67430e-11, "m^3/kg/s^2")).to("kg")  # Derive mass from the configured GM and CODATA G.
R_sun = Q_(6.957e8, "m")            # IAU 2015 nominal solar radius
S_1AU = (L / (4 * math.pi * AU**2)).to("W/m^2")
yr = Q_(1, "year")
pc = Q_(3.0857e16, "m"); ly = Q_(9.4607e15, "m")
TIMES = {"1 Myr": Q_(1e6, "yr"), "10 Myr": Q_(1e7, "yr"), "1 Gyr": Q_(1e9, "yr")}

# Our collector (design/params.yaml + design/calcs/out/02_collector.json, phase2 @ 0.55 AU, EOL)
sigma_col = Q_(P["baseline"]["collector_areal_density_kg_m2"], "kg/m^2")
r_col = P["baseline"]["orbit_radius_AU"] * AU
S_col = (L / (4 * math.pi * r_col**2)).to("W/m^2")
col_out = json.loads((HERE.parent / "design/calcs/out/02_collector.json").read_text())["phases"]["phase2"]
col_bus = Q_(col_out["hybrid_eol_scenario"]["bus_dc"]["value"], "W")
col_area = Q_(col_out["area"]["value"], "m^2")
eta_design = (col_bus / (col_area * S_col)).to("").m      # aperture -> bus DC, aged, at 0.55 AU
sigma_mirror = Q_(P["mercury_power"]["reflector_selected_g_m2"], "g/m^2").to("kg/m^2")
eta_mirror = P["mercury_power"]["reflector_reflectivity"] * P["mercury_power"]["reflector_optical_intercept"]
COLLECTORS = {
    "design PV collector (0.29 kg/m2, aged %.1f%% aperture-to-DC)" % (100 * eta_design): (sigma_col, eta_design),
    "design PV collector at 20% reference cell efficiency": (sigma_col, P["baseline"]["collector_conversion_eff"]),
    "thin mirror beaming sunlight onto the Sun (6 g/m2, %.0f%% delivered)" % (100 * eta_mirror): (sigma_mirror, eta_mirror),
}
BODIES = {"Mercury": Q_(3.3011e23, "kg"), "Moon": Q_(7.342e22, "kg"),
          "Main asteroid belt (Pitjeva & Pitjev 2018, 4.0e-4 M_earth)": Q_(4.0e-4 * 5.9722e24, "kg")}

e_lift_inf = (GM / R_sun).to("J/kg")                          # surface -> infinity (Caplan fn 9)
e_lift_04 = (GM / R_sun - GM / (0.4 * AU)).to("J/kg")         # surface -> 0.4 AU engine
v_esc = ((2 * GM / R_sun) ** 0.5).to("km/s")
He_frac = 0.25   # Caplan Sec 3.4 "a quarter of the mass ... (the initial He fraction)"; ~0.27 by mass at the surface is the modern value

def kin(a):
    out = {}
    for k, t in TIMES.items():
        t = t.to("s")
        d = (0.5 * a * t**2).to("m")
        out[k] = {"dv_km_s": (a * t).to("km/s").m, "d_pc": (d / pc).to("").m, "d_ly": (d / ly).to("").m}
    return out

def swarm(P_need):
    rows = {}
    for name, (sig, eta) in COLLECTORS.items():
        A = (P_need / (eta * S_col)).to("m^2")
        m = (A * sig).to("kg")
        shell = 4 * math.pi * r_col**2
        rows[name] = {"area_m2": A.m, "area_over_full_shell_at_0p55AU": (A / shell).to("").m,
                      "mass_kg": m.m, **{f"mass_over_{b.split(' (')[0]}": (m / mb).to("").m for b, mb in BODIES.items()}}
    return rows

results = {"inputs": {"L_W": L.m, "M_sun_kg": M_sun.m, "R_sun_m": R_sun.m,
                      "GM_sun_m3_s2": GM.m,  # Record the configured gravitational parameter. "S_1AU_W_m2": S_1AU.m,
                      "collector_orbit_AU": P["baseline"]["orbit_radius_AU"], "S_collector_W_m2": S_col.m,
                      "collector_areal_density_kg_m2": sigma_col.m, "collector_aperture_to_DC_eff_0p55AU": eta_design,
                      "lift_energy_surface_to_infinity_J_kg": e_lift_inf.m, "lift_energy_surface_to_0p4AU_J_kg": e_lift_04.m,
                      "solar_surface_escape_speed_km_s": v_esc.m, "He_mass_fraction_used": He_frac}}

# ---- Passive / Shkadov-like (Caplan Sec 2) ----
a_pass = (2 / 3 * L / (c * M_sun)).to("m/s^2")
results["passive_caplan_eps1"] = {"a_m_s2": a_pass.m, "thrust_N": (2 / 3 * L / c).to("N").m, "kinematics": kin(a_pass),
                                  "paper_says": "a ~ 4e-13 m/s^2; ~325 pc per 225 Myr orbit; 0.6 pc in 10 Myr"}
d225 = (0.5 * a_pass * Q_(225e6, "yr").to("s")**2 / pc).to("").m
results["passive_caplan_eps1"]["d_pc_225Myr"] = d225
# Statite areal density limit (perfect reflector, normal incidence): sigma = L / (2 pi c GM)
sig_statite = (L / (2 * math.pi * c * GM)).to("g/m^2")
results["statite_max_areal_density_g_m2"] = sig_statite.m
results["statite_vs_our_collector"] = (sigma_col / sig_statite).to("").m

# ---- Active / Caplan thruster (Sec 3) ----
def active(mdot_lift, v_frac, exhaust_frac, label, paper_says=""):
    mdot_lift = mdot_lift.to("kg/s")
    v = (v_frac * c).to("m/s")
    mdot_ex = exhaust_frac * mdot_lift
    F = (mdot_ex * v).to("N")
    a = (F / M_sun).to("m/s^2")
    # Use the same surface-to-infinity energy as Caplan fn 9 and mdot_max.
    P_lift = (mdot_lift * e_lift_inf).to("W")
    # Jet-only balance is a lower bound. Static hover also needs to offset gravity
    # and any net momentum transferred by incoming feed.
    mdot_h = (1 - exhaust_frac) * mdot_lift
    has_return = exhaust_frac < 1
    # Use null for inapplicable return-jet fields so the output is valid JSON.
    v_ret = (F / mdot_h).to("km/s") if has_return else None
    P_ret = (F**2 / (2 * mdot_h)).to("W") if has_return else None
    P_ret_caplan = (0.5 * mdot_h * (1e-4 * c)**2).to("W") if has_return else None
    mom_caplan = ((mdot_h * 1e-4 * c) / F).to("").m if has_return else None
    P_tot = P_lift + (P_ret if has_return else Q_(0, "W"))
    mass_lifted = {k: (mdot_lift * t / M_sun).to("").m for k, t in TIMES.items()}
    # Returned H can be lifted again. Only escaping exhaust consumes the stellar mass budget.
    mass_lost = {k: exhaust_frac * fraction for k, fraction in mass_lifted.items()}
    budget = He_frac if has_return else 1.0
    feasible = {
        k: ("IMPOSSIBLE at this rate (exceeds available exhaust mass)" if loss >= budget else
            "exceeds Caplan's 0.1 Msun budget" if loss > 0.1 else "within mass budget")
        for k, loss in mass_lost.items()
    }
    return {"label": label, "mdot_lift_kg_s": mdot_lift.m, "exhaust_speed_frac_c": v_frac, "exhaust_mass_fraction": exhaust_frac,
            "thrust_N": F.m, "a_m_s2": a.m, "kinematics": kin(a),
            "P_lift_W": P_lift.m, "P_lift_over_L": (P_lift / L).to("").m,
            "counterjet_speed_needed_km_s": v_ret.m if has_return else None,
            "counterjet_power_min_W": P_ret.m if has_return else None,
            "counterjet_power_over_L": (P_ret / L).to("").m if has_return else None,
            "caplan_counterjet_1e-4c_power_W": P_ret_caplan.m if has_return else None, "caplan_counterjet_momentum_over_needed": mom_caplan,
            "P_total_over_L": (P_tot / L).to("").m, "solar_mass_fraction_used": mass_lost, "solar_mass_fraction_lifted": mass_lifted,
            "mass_loss_Msun_yr": (mdot_ex * yr / M_sun).to("").m, "feasibility": feasible,
            "swarm_for_total_power": swarm(P_tot), "paper_says": paper_says}

mdot_max = (L / (GM / R_sun)).to("kg/s")
results["active"] = [
    active(Q_(1e15, "g/s"), 0.004, 1.0, "Caplan 'match passive' 1e15 g/s, all exhaust at 0.004c (Eq.7 convention)",
           "needs ~1e23 W (1e-3 L) to lift 1e15 g/s"),
    active(Q_(1e15, "g/s"), 0.004, He_frac, "1e15 g/s lifted, only He (25%) in 0.004c jet, H returned",
           "secondary H jet at ~1e-4 c needs only ~1e-6 L"),
    active(mdot_max, 0.004, 1.0, "Caplan maximum: eps=1, mdot = L/(GM/R), all exhaust at 0.004c",
           "~1e18 g/s, a ~1e-9 m/s^2, ~10 pc in 1 Myr, dv ~200 km/s in 5 Myr, 1e-8 Msun/yr"),
    active(mdot_max, 0.004, He_frac, "eps=1 lift, He-only jet at 0.004c, H counter-jet balanced", ""),
    active(0.1 * mdot_max, 0.004, 1.0, "Badescu limit eps=0.1 (Caplan Sec 3.2): a ~1e-10", "~1e-10 m/s^2"),
    active(mdot_max, 0.001, 1.0, "eps=1, cooler burn 0.1 GK (0.001c, 12C)", ""),
]
results["mdot_max_kg_s"] = mdot_max.m
# Derive the Eq. 7 coefficient independently from the solar inputs.
results["eq7_coefficient_m_s2"] = (mdot_max * c / M_sun).to("m/s^2").m
results["eq7_check_a_eps1_v0p004c"] = results["eq7_coefficient_m_s2"] * 0.004
# rocket-equation dv cap if 25% of the Sun is ejected at 0.004c (Caplan says ~0.001c = 340 km/s from "a quarter")
results["rocket_dv_quarter_mass_0p004c_km_s"] = (0.004 * c * math.log(1 / 0.75)).to("km/s").m
results["rocket_dv_half_mass_0p004c_km_s"] = (0.004 * c * math.log(2)).to("km/s").m
results["time_to_200km_s_at_max_Myr"] = (Q_(200, "km/s") / Q_(results["active"][2]["a_m_s2"], "m/s^2")).to("Myr").m

out = HERE / "out"; out.mkdir(exist_ok=True)
(out / "caplan_first_order.json").write_text(json.dumps(results, indent=2, allow_nan=False))  # Reject nonstandard JSON values.

# ---- human-readable summary ----
f = lambda x: f"{x:.3g}"
lines = ["# caplan_first_order.py output", "",
         f"Lift energy surface->0.4 AU {f(e_lift_04.m)} J/kg (to infinity {f(e_lift_inf.m)}); max lift rate eps=1: {f(mdot_max.m)} kg/s",
         f"Passive (Caplan eps=1): a = {f(a_pass.m)} m/s^2; thrust {f((2/3*L/c).to('N').m)} N; 225 Myr -> {f(d225)} pc",
         f"Statite max areal density (perfect mirror): {f(sig_statite.m)} g/m^2; our collector is {f(results['statite_vs_our_collector'])}x too heavy to hover",
         f"Our collector at {P['baseline']['orbit_radius_AU']} AU: {f(S_col.m)} W/m^2, aged aperture->DC {100*eta_design:.2f}%", ""]
for k, t in results["passive_caplan_eps1"]["kinematics"].items():
    lines.append(f"  passive {k}: dv {f(t['dv_km_s'])} km/s, d {f(t['d_pc'])} pc ({f(t['d_ly'])} ly)")
for r in results["active"]:
    # Display the jet-only bound where H is returned, and distinguish gross lifting from net loss.
    lines += ["", f"## {r['label']}",
              f"mdot {f(r['mdot_lift_kg_s'])} kg/s, thrust {f(r['thrust_N'])} N, a {f(r['a_m_s2'])} m/s^2",
              f"lift power {f(r['P_lift_W'])} W = {f(r['P_lift_over_L'])} L, total modeled power {f(r['P_total_over_L'])} L"]
    if r["counterjet_power_min_W"] is not None:
        lines.append(
            f"H return jet-only balance: {f(r['counterjet_speed_needed_km_s'])} km/s, "
            f"{f(r['counterjet_power_over_L'])} L. At 1e-4 c the jet delivers "
            f"{f(r['caplan_counterjet_momentum_over_needed'])} of the primary thrust."
        )
    if r["paper_says"]:
        lines.append(f"Paper says: {r['paper_says']}")
    for k, t in r["kinematics"].items():
        lines.append(f"  {k}: dv {f(t['dv_km_s'])} km/s, d {f(t['d_pc'])} pc ({f(t['d_ly'])} ly), solar masses lifted {f(r['solar_mass_fraction_lifted'][k])}, lost {f(r['solar_mass_fraction_used'][k])} [{r['feasibility'][k]}]")
    for n, s in r["swarm_for_total_power"].items():
        lines.append(f"  swarm [{n}]: area {f(s['area_m2'])} m^2 ({f(s['area_over_full_shell_at_0p55AU'])} of full 0.55 AU shell), "
                     f"mass {f(s['mass_kg'])} kg = {f(s['mass_over_Mercury'])} Mercury, {f(s['mass_over_Main asteroid belt'])} asteroid belts")
lines += ["", f"Eq.7 check a(eps=1, 0.004c) = {f(results['eq7_check_a_eps1_v0p004c'])} m/s^2",
          f"Rocket eq: eject 25% at 0.004c -> {f(results['rocket_dv_quarter_mass_0p004c_km_s'])} km/s; 50% -> {f(results['rocket_dv_half_mass_0p004c_km_s'])} km/s",
          f"Time to 200 km/s at eps=1 max: {f(results['time_to_200km_s_at_max_Myr'])} Myr"]
(out / "caplan_first_order.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
