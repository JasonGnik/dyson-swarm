"""Cold stellar exhaust bounds, MIST evolutionary screens and observables."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import tarfile
import tempfile
from urllib.request import urlopen

import astropy.constants as const
import astropy.units as unit
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.integrate import quad

OUT = Path(__file__).resolve().parent / "out"
MIST = ("https://mist.science/data/tarballs_v1.2/"
        "MIST_v1.2_feh_p0.00_afe_p0.0_vvcrit0.0_EEPS.txz")
MS, RS, LS = const.M_sun.value, const.R_sun.value, const.L_sun.value
G, C, AU = const.G.value, const.c.value, const.au.value
YR = unit.yr.to(unit.s)
PC = unit.pc.to(unit.m)
UAS = unit.rad.to(unit.uas)
ANG = YR**2 / PC * UAS
BASELINE = 2016 - 1991.25  # Brandt §6 and catalog reference epochs
GAIA = 20 * np.sqrt(60) * 20 / (34 / 12)  # Halbwachs + Lindegren, see RESULT
HG = 3 * np.hypot(37, 27)  # Kervella §3.1 benchmark, independent norm errors
RV = 10 / 10  # illustrative 10 cm/s accumulated over ten years
GALACTIC = 2.32e-10  # Gaia EDR3 acceleration paper, abstract
WIND = 2.1e-14 * MS / YR  # Pitjeva et al. 2020 Universe §3
BUDGET = 0.01  # scenario, fraction of starting mass
HORIZON = 10e9  # scenario, years
EXHAUST_CAP = .03 * C  # lifetime scenario
SOLAR_AGE = 4.55e9  # Sackmann et al. 1993, present model at 4.55 Gyr


def escape(mass, radius):
    return np.sqrt(2 * G * mass / radius)


def observe(a):
    return dict(a=a, uas_per_yr2_at_1pc=a * ANG,
                epoch_delta_mu_uas_per_yr_at_1pc=a * ANG * BASELINE,
                pma_uas_per_yr_at_1pc=a * ANG * BASELINE / 2,
                rv_cm_per_s_per_yr=a * YR * 100,
                gaia_pc=a * ANG / GAIA,
                hg_pc=a * ANG * BASELINE / (2 * HG))


def validate(w):
    # Independent scalar search in launch speed and outer search in power split.
    def efficiency(u):
        return u / (0.5 * w**2 + 0.5 * u**2)
    opt = minimize_scalar(lambda x: -w * efficiency(x * w),
                          bounds=(0, 40), method="bounded")
    assert abs(opt.x - 1) < 2e-6 and abs(opt.fun + 1) < 1e-11
    # At fixed escaping mass and force the minimum power is b*q+F^2/(2q).
    # Use units P=w=1; sample force fraction, both inverse branches.
    root_errors = []
    for f in np.linspace(0.05, 0.99, 25):
        lower = f**2 / (1 + np.sqrt(1 - f**2))
        upper = 1 + np.sqrt(1 - f**2)
        equation = lambda q: np.sqrt(2*q - q*q) - f
        root_errors.append(abs(brentq(equation, 0, 1) - lower))
        root_errors.append(abs(brentq(equation, 1, 2) - upper))
    fraction = np.linspace(0, 1, 1001)
    mixed = fraction * (-opt.fun) + (1 - fraction) * w / C
    assert mixed.argmax() == len(fraction) - 1
    # Independent sampled design-matrix fit (1, t, t²/2, t³/6).
    t = np.linspace(-0.5, 0.5, 2001)
    design = np.array([t**0, t, t*t/2, t**3/6]).T
    covariance = np.linalg.inv(design.T @ design)
    ratio = np.sqrt(covariance[2, 2] * (t @ t))
    assert abs(ratio / np.sqrt(60) - 1) < 1e-3
    assert max(root_errors) < 1e-10
    return dict(opt_u_over_escape=opt.x, relative_thrust_error=abs(opt.fun+1),
                max_inverse_mass_absolute_error=max(root_errors),
                cadence_accel_to_pm_ratio_times_span=ratio)


def read_tracks(archive):
    with tarfile.open(archive, mode="r|xz") as grid:
        for member in grid:
            if not member.name.endswith(".track.eep"):
                continue
            content = grid.extractfile(member).read().decode().splitlines()
            eeps = next(line for line in content if line.startswith("# EEPs:"))
            first, zams, *_ = map(int, eeps.split()[2:])
            assert (first, zams) == (1, 202)
            columns = next(line[1:].split() for line in content if "star_age" in line)
            fields = ("star_age", "star_mass", "star_mdot", "log_L", "log_R", "log_Teff")
            initial = int(Path(member.name).name.split("M")[0]) / 100
            data = np.loadtxt(content, usecols=[columns.index(k) for k in fields])
            yield initial, data[201:454]


def budget_screen(data, elapsed_years, horizon_years, refinement=1):
    """Optimize a prescribed-track mass jet via a separable concave program."""
    t, mass, _, log_l, log_r, _ = data.T
    t = t - t[0]
    end = min(t[-1], elapsed_years + horizon_years)
    if end <= elapsed_years:
        return None
    # Midpoint time quadrature on each native model interval.
    edges = np.unique(np.r_[elapsed_years, t[(t > elapsed_years) & (t < end)], end])
    if refinement > 1:
        substeps = np.arange(refinement) / refinement
        edges = np.r_[(edges[:-1, None] + np.diff(edges)[:, None]*substeps).ravel(), end]
    mids = (edges[1:] + edges[:-1]) / 2
    dt = np.diff(edges) * YR
    m = np.interp(mids, t, mass) * MS
    w = escape(m, 10**np.interp(mids, t, log_r) * RS)
    p = 10**np.interp(mids, t, log_l) * LS
    budget = BUDGET * np.interp(elapsed_years, t, mass) * MS
    assert min(m) > budget
    q_star = p / w**2

    assert np.max(w) < EXHAUST_CAP
    knee = 2 * w**2 / (w**2 + EXHAUST_CAP**2)

    def optimize(weight, photons):
        # Each bin's force is the lower of the speed and power ceilings.
        normalization = np.max(weight * w)
        scale = weight * w / normalization
        linear_slope = EXHAUST_CAP - photons * (w**2 + EXHAUST_CAP**2) / (2*C)
        linear_cutoff = weight * linear_slope / normalization

        def fraction(multiplier):
            hyp = np.hypot(scale, multiplier)
            powered = scale**2 / (hyp * (hyp + multiplier))
            return np.where(multiplier < linear_cutoff, np.maximum(knee, powered), 0)

        if dt @ q_star <= budget:
            y = np.ones_like(dt)
        else:
            lam = brentq(lambda lam: (dt @ (q_star * fraction(lam))) / budget - 1,
                         0, linear_cutoff.max(), xtol=1e-13)
            # Fill only the required part of a marginal linear time bin.
            y = fraction(lam + 2e-13)
            missing = budget - dt @ (q_star * y)
            if missing > 1e-8 * budget:
                idx = np.argmin(abs(linear_cutoff - lam))
                y[idx] += missing / (dt[idx] * q_star[idx])
                assert y[idx] <= knee[idx] * (1 + 1e-8)
        loss = q_star * y * dt
        assert loss.sum() <= budget * (1 + 1e-8)
        thrust = np.minimum(EXHAUST_CAP * q_star * y,
                            p / w * np.sqrt(y * (2 - y)))
        spare_power = np.maximum(p - loss/dt * (w**2 + EXHAUST_CAP**2)/2, 0)
        return thrust + photons * spare_power/C, loss

    time_weight = (end - mids) * YR
    results = dict(duration_yr=float(end - elapsed_years))
    for key, factor, conversion in (("dv_km_s", np.ones_like(dt), 1000),
                                    ("dx_pc", time_weight, PC)):
        results[key] = {}
        for photons, name in ((False, "mass_jet"), (True, "mass_plus_photon")):
            thrust, loss = optimize(factor / m, photons)
            m_mid = m - np.cumsum(loss) + loss / 2
            lower = (dt @ (factor * thrust / m_mid)) / conversion
            thrust_upper, _ = optimize(factor / (m - budget), photons)
            upper = (dt @ (factor * thrust_upper / (m - budget))) / conversion
            assert lower <= upper * (1 + 1e-9)
            results[key].update({f"achievable_{name}": lower, f"{name}_upper": upper})
    return results


def track_result(initial, data):
    age, mass, mdot, log_l, log_r, log_teff = data.T
    m, p = mass * MS, 10**log_l * LS
    w = escape(m, 10**log_r * RS)
    a = p / (m*w)
    peak = int(np.argmax(a))
    complete = len(data) == 253
    return dict(initial_msun=initial, complete=complete, track_span_yr=age[-1]-age[0],
                zams_lsun=10**log_l[0], zams_rsun=10**log_r[0],
                zams_teff_K=10**log_teff[0], zams_vesc_km_s=w[0]/1000,
                zams_flow_msun_per_yr=p[0]/w[0]**2*YR/MS,
                zams_wind_msun_per_yr=abs(mdot[0]),
                zams=observe(a[0]), peak=observe(a[peak]),
                peak_teff_K=10**log_teff[peak],
                horizon=budget_screen(data, 0, HORIZON),
                lifetime=budget_screen(data, 0, np.inf) if complete else None)


def fusion(w, p, q, defect, efficiency=1.0):
    # q is feed depletion, and ash mass is reduced by the complete burn.
    ash_fraction = 1 - defect
    k = p/q + efficiency * defect * C**2 - w*w/2
    assert k >= 0
    u = np.sqrt(2*k/ash_fraction)
    # Special-relativistic momentum per feed kg; binding still Newtonian.
    relativistic = ash_fraction * C * np.sqrt((1+k/(ash_fraction*C**2))**2 - 1)
    return dict(eta_nuclear=defect, utilization=efficiency, feed_kg_s=q,
                u_km_s=u/1000, effective_km_s=ash_fraction*u/1000,
                relativistic_effective_km_s=relativistic/1000,
                residual_photon_upper_m_s2=(1-efficiency)*defect*q*C/MS,
                signal=observe(q*ash_fraction*u/MS))


def make_outputs(grid, solar, tiers, fusions):
    with (OUT / "tables.md").open("w") as f:
        print("# Generated benchmark tables\n\n"
              "Full capture, cold mass jet. Angular columns at 1 pc; divide by distance in pc.\n", file=f)
        print("| Case | a (m/s²) | µas/yr² | Epoch Δµ (µas/yr) | Gaia−HG (µas/yr) | RV (cm/s/yr) | Gaia pc | HG pc |", file=f)
        print("|---|---:|---:|---:|---:|---:|---:|---:|", file=f)
        rows = [(f"MIST {m:g} M☉ ZAMS", min(grid, key=lambda s: abs(s["initial_msun"]-m))["zams"])
                for m in (0.1, 0.2, 0.5, 0.7, 1, 1.3, 2, 5, 18, 55, 60, 120, 300)]
        rows += [("Nominal Sun", solar["signal"])] + list(tiers.items())
        for name, row in rows:
            print("| " + name + " | " + " | ".join(f"{v:.4g}" for v in row.values()) + " |", file=f)
        print("\n| Initial M☉ | ZAMS T (K) | L/L☉ | R/R☉ | peak a (m/s²) | MS span (Gyr) | 10 Gyr or TAMS Δv (km/s) | 10 Gyr or TAMS Δx (pc) | Full MS Δx (pc) |", file=f)
        print("|---:|---:|---:|---:|---:|---:|---:|---:|---:|", file=f)
        for m in (0.1, 0.2, 0.5, 0.7, 1, 1.3, 2, 5, 18, 55, 60, 120, 300):
            s = min(grid, key=lambda s: abs(s["initial_msun"]-m))
            dx = lambda screen: screen["dx_pc"]["achievable_mass_jet"]
            full = f"{dx(s['lifetime']):.4g}" if s["lifetime"] else "censored"
            print(f"| {s['initial_msun']:g} | {s['zams_teff_K']:.0f} | {s['zams_lsun']:.4g} | "
                  f"{s['zams_rsun']:.4g} | {s['peak']['a']:.4g} | {s['track_span_yr']/1e9:.4g} | "
                  f"{s['horizon']['dv_km_s']['achievable_mass_jet']:.4g} | {dx(s['horizon']):.4g} | {full} |", file=f)
        print("\n| Solar fusion feed | Mass defect | Effective exhaust (km/s) | a (m/s²) | "
              "RV (cm/s/yr) | Gaia pc | HG pc |", file=f)
        print("|---|---:|---:|---:|---:|---:|---:|", file=f)
        for name, case in fusions.items():
            signal = case["signal"]
            values = (case["eta_nuclear"], case["effective_km_s"], signal["a"],
                      signal["rv_cm_per_s_per_yr"], signal["gaia_pc"], signal["hg_pc"])
            print("| " + name + " | " + " | ".join(f"{v:.4g}" for v in values) + " |", file=f)
        print("\n| Case | Cold limit at adopted capture (m/s²) | a / cold limit |", file=f)
        print("|---|---:|---:|", file=f)
        for name, row in tiers.items():
            if name.startswith("Binary spider"):
                print(f"| {name} | Different source regime | — |", file=f)
                continue
            capture = 0.1 if name in ("Caplan Eq. 7 at 10%", "Corrected baseline",
                                      "Fastest plausible", "Stretch", "Project model ceiling") else 1
            limit = solar["signal"]["a"] * capture
            print(f"| {name} | {limit:.4g} | {row['a']/limit:.4g} |", file=f)

    mass = [s["initial_msun"] for s in grid]
    zams = np.array([s["zams"]["a"] for s in grid])
    peak = [s["peak"]["a"] for s in grid]
    photon = zams * np.array([s["zams_vesc_km_s"]*1000/C for s in grid])
    fig, ax = plt.subplots(figsize=(8.2, 4.9), layout="constrained")
    ax.loglog(mass, zams, label="Cold mass jet, ZAMS")
    ax.loglog(mass, peak, label="Cold mass jet, peak sampled MS")
    ax.loglog(mass, photon, "--", label="Photon rocket, ZAMS")
    ax.axhline(GALACTIC, c="0.4", ls=":", label="Sun’s Galactic acceleration")
    ax.set(xlabel="Initial mass (solar masses)", ylabel="Acceleration (m/s²)",
           title="MIST v1.2, solar metallicity, full luminosity")
    ax.grid(alpha=.2, which="both")
    ax.legend()
    fig.savefig(OUT / "mass_bound.png", dpi=165)
    plt.close(fig)

    d = np.geomspace(1e-5, 1000, 200)
    fig, ax = plt.subplots(figsize=(8.4, 5.2), layout="constrained")
    ax.loglog(d, d*GAIA/ANG, c="tab:blue", label="Gaia DR3 NSS proxy (S/N 20)")
    ax.loglog(d, d*HG*2/(ANG*BASELINE), c="tab:orange", label="Hipparcos–Gaia PM anomaly (3σ)")
    ax.axhline(RV/(YR*100), c="tab:green", label="RV 10 cm/s in 10 yr (scenario)")
    ax.hlines(2.60e-4, d[0], 200, color="tab:purple", linestyles=":",
              label="Huang et al. DR3 sample, near-full reach")
    maxima = max(peak)
    for name, a, color in [("Nominal Sun, cold", solar["signal"]["a"], "0.30"),
                           ("Highest MIST cold", maxima, "0.45"),
                           ("Project fusion ceiling", tiers["Project model ceiling"]["a"], "tab:red"),
                           ("Star Tug optimistic (via Vidal)", tiers["Star Tug high (via Vidal)"]["a"], "tab:brown")]:
        ax.axhline(a, ls="--", c=color, label=name)
    ax.set(xlabel="Distance (pc)", ylabel="Physical acceleration (m/s²)",
           ylim=(1e-11, 5e-2), title="Favorable projection and reference precision")
    ax.grid(alpha=.2, which="both")
    ax.legend(fontsize=8, loc="upper left")
    fig.savefig(OUT / "detectability.png", dpi=165)
    plt.close(fig)


def main(archive):
    OUT.mkdir(exist_ok=True)
    tracks = list(read_tracks(archive))
    grid = [track_result(initial, data) for initial, data in sorted(tracks)]
    w = escape(MS, RS)
    q = LS / w**2
    solar = dict(signal=observe(LS/(MS*w)), escape_m_s=w, photon_a=LS/(MS*C),
                 flow_kg_s=q, flow_msun_per_yr=q*YR/MS, wind_ratio=q/WIND,
                 wind_recoil_a=WIND*w/MS, exhaust_power_W=LS/2,
                 half_ceiling_matter_min_flow_kg_s=q*.25/(1+np.sqrt(.75)),
                 half_ceiling_with_photons_min_flow_kg_s=(
                     q*(.5-w/C)**2/(1+np.sqrt(1-(.5-w/C)**2))),
                 hydrogen_particles_cm3_at_1au=q/(4*np.pi*AU**2*w*const.m_p.value)/1e6,
                 cold_ceiling_companion_mjup_at_100au=LS/(MS*w)*(100*AU)**2/const.GM_jup.value,
                 perspective_rv_cm_s_yr_at_10pc_30km_s=(30e3)**2/(10*PC)*YR*100,
                 radial_galactic_tide_at_10pc=GALACTIC*10/8100,
                 momentum_rate_N=LS/w, crossing_au_days=AU/w/86400,
                 remaining_screen=budget_screen(dict(tracks)[1.0], SOLAR_AGE, np.inf))
    # Wang et al. AME2020 mass_1.mas20; Asplund et al. 2021 photospheric X,Y.
    hydrogen, helium, carbon, oxygen = 1.007825031898, 4.00260325413, 12., 15.99491461926
    he_c = 1 - carbon/(3*helium)
    he_o = 1 - oxygen/(4*helium)
    h_he = 1 - helium/(4*hydrogen)
    h_o = 1 - oxygen/(16*hydrogen)
    defects = dict(pure_He_to_C=he_c, pure_He_to_O=he_o,
                   pure_H_to_He=h_he, pure_H_to_O=h_o,
                   solar_mix_He_only_to_C=.2423*he_c,
                   solar_mix_H_to_He=.7438*h_he,
                   solar_mix_H_He_to_O=.7438*h_o+.2423*he_o)
    fusions = {key: fusion(w, LS, 2*q, eta) for key, eta in defects.items()}
    fusions["solar_mix_H_He_to_O_25pct"] = fusion(w, LS, 2*q,
                                                  defects["solar_mix_H_He_to_O"], .25)
    # Compare the four project designs using the equations in SPEEDUP §§1–4.
    # The beta endpoints are from AME2020/NUBASE2020 as tabulated in that model.
    capture = .1
    he_feed = .25
    efficiency = .25
    u_caplan = .004*C
    b = w*w/2
    gross_lift = LS/b
    u_return = he_feed*u_caplan/(1-he_feed)
    return_cost = (1-he_feed)*u_return**2/2
    baseline = he_feed*capture*LS*u_caplan/((b+return_cost)*MS)
    ash = he_feed*(1-he_c)
    returned = 1-he_feed
    h = efficiency*he_feed*he_c
    total = ash+returned+h
    pair_momentum = C*np.sqrt(h*(2*(ash+returned)+h)
                              *(total**2-(ash-returned)**2))/(2*total)
    fastest = capture*gross_lift*pair_momentum/MS

    electron_mev = const.m_e.value*C*C / const.e.si.value / 1e6
    endpoints = (5.144364-2.312798-2*electron_mev,
                 2.8556-.1014381-2*electron_mev)

    def neutrino_mean(endpoint):
        def density(neutrino):
            positron = endpoint - neutrino
            return neutrino**2*(positron + electron_mev)*np.sqrt(
                positron*(positron + 2*electron_mev))
        return quad(lambda e: e*density(e), 0, endpoint)[0] / quad(density, 0, endpoint)[0]

    losses = .7438*sum(map(neutrino_mean, endpoints))*1e6*const.e.si.value / (
        4*hydrogen*const.u.value*C*C)
    gross_defect = .7438*(h_he + (1-h_he)*he_c) + .2423*he_c
    net_defect = gross_defect - losses
    project_ash = 1 - gross_defect
    stretch_k = efficiency*net_defect
    ceiling_k = net_defect-(1-capture)*b/C**2
    stretch = capture*gross_lift*C*np.sqrt(stretch_k*(stretch_k+2*project_ash))/MS
    ceiling = gross_lift*C*np.sqrt(ceiling_k*(ceiling_k+2*project_ash))/MS
    caplan = gross_lift*u_caplan/MS
    for actual, reference in zip((baseline, fastest, stretch, ceiling),
                                 (2.302e-11, 1.181e-10, 1.586e-9, 3.175e-8)):
        assert np.isclose(actual, reference, rtol=.001, atol=0)
    # Values taken from cited models; full capture is the optimistic comparison
    # whenever a design-specific luminosity fraction is unspecified.
    tiers = {name: observe(a) for name, a in {
        "Shkadov Eq. 2 at 90° (via 2006 article)": LS/(4*MS*C),
        "Shkadov 1987 (reported in chapter)": 6.5e-13,
        "Badescu & Cathcart 2000/06 law at 90°": LS/(2*MS*C),
        "Badescu & Cathcart 2006 article at 30°": LS*(1-np.cos(np.pi/6))/(2*MS*C),
        "Badescu & Cathcart 2006 chapter, prose A/C": 1.3e-12,
        "Caplan passive parabolic (§2)": (2/3)*LS/(MS*C),
        "Caplan Eq. 7": caplan,
        "Caplan Eq. 7 at 10%": capture*caplan,
        "Fogg scenario (Vidal Table 1)": 6e-11,
        "Binary spider (Vidal Table 1, low)": 3.3e-12,
        "Binary spider (Vidal Table 1, high)": 1e-9,
        "Star Tug low (via Vidal)": 7.2e-9,
        "Star Tug high (via Vidal)": 2.3e-6,
        "Corrected baseline": baseline,
        "Fastest plausible": fastest,
        "Stretch": stretch,
        "Project model ceiling": ceiling,
    }.items()}
    validation = validate(w)
    # Exact frozen-star early-burn benchmark, checked by independent quadrature.
    burn = BUDGET*MS/q
    total = 1e9*YR
    dv = -w*np.log1p(-BUDGET)
    dx = w*((MS/q - burn)*np.log1p(-BUDGET) + burn) + dv*(total-burn)
    numeric = quad(lambda t: (total-t)*q*w/(MS-q*t), 0, burn)[0]
    assert np.isclose(dx, numeric, rtol=1e-12)
    validation["frozen_displacement_relative_error"] = abs(dx/numeric-1)
    # Retain the same 1 Gyr free-space benchmark with a fusion-powered burn.
    fusion_example = fusions["solar_mix_H_He_to_O_25pct"]
    fusion_burn = BUDGET*MS / fusion_example["feed_kg_s"]
    fusion_speed = fusion_example["effective_km_s"] * 1000
    fusion_dv = -fusion_speed*np.log1p(-BUDGET)
    fusion_dx = quad(lambda t: (total-t)*fusion_example["feed_kg_s"]*fusion_speed
                     / (MS-fusion_example["feed_kg_s"]*t), 0, fusion_burn)[0]
    refined = budget_screen(dict(tracks)[1.0], SOLAR_AGE, np.inf, refinement=8)
    errors = {f"{key}_{mode}": abs(solar["remaining_screen"][key][mode]/value-1)
              for key, quantity in refined.items() if key != "duration_yr"
              for mode, value in quantity.items()}
    assert max(errors.values()) < 0.003
    validation["solar_remaining_lifetime_refinement_relative_errors"] = errors
    with archive.open("rb") as f:
        sha = hashlib.file_digest(f, "sha256").hexdigest()
    report = dict(grid_source=MIST, grid_sha256=sha,
                  constants=dict(G=G, c=C, AU=AU, M_sun=MS, R_sun=RS, L_sun=LS, yr=YR, pc=PC),
                  thresholds=dict(gaia_uas_per_yr2=GAIA, hg_pma_uas_per_yr=HG,
                                  rv_cm_per_s_per_yr=RV, epoch_baseline_yr=BASELINE),
                  solar=solar, fusions=fusions, engine_tiers=tiers,
                  validation=validation, grid=grid, horizon_yr=HORIZON, budget=BUDGET,
                  exhaust_cap_m_s=EXHAUST_CAP,
                  frozen_solar_example=dict(burn_yr=burn/YR, dv_km_s=dv/1000, dx_pc=dx/PC),
                  frozen_fusion_example=dict(burn_yr=fusion_burn/YR,
                                             dv_km_s=fusion_dv/1000, dx_pc=fusion_dx/PC))
    (OUT / "results.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
    make_outputs(grid, solar, tiers, fusions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mist-archive", type=Path, help="Use the official cached MIST .txz")
    args = parser.parse_args()
    if args.mist_archive:
        main(args.mist_archive)
    else:
        with tempfile.TemporaryDirectory(prefix="stellar-engine-") as temp:
            archive = Path(temp) / "mist.txz"
            with urlopen(MIST, timeout=90) as response, archive.open("wb") as output:
                shutil.copyfileobj(response, output)
            main(archive)
