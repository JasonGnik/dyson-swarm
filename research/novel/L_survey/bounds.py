"""Reproduce the survey's Newtonian surface-ejection bound and sensitivity."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import minimize_scalar

# IAU 2015 Resolution B3 / Prsa et al. (2016), Table 1.
MU = 1.3271244e20  # nominal solar mass parameter, m^3/s^2
RADIUS = 6.957e8  # nominal solar radius, m
LUMINOSITY = 3.828e26  # nominal solar luminosity, W
G = 6.67430e-11  # 2022 CODATA, https://physics.nist.gov/cgi-bin/cuu/Value?bg
AU = 149597870700  # IAU 2012 Resolution B2, m
# Project scenario inputs, ../../speedup/out/speedup.md, first table.
ENGINE_TIERS = {
    "Corrected He baseline": 2.302e-11,
    "Fastest plausible": 1.181e-10,
    "Stretch": 1.586e-9,
    "Model ceiling": 3.175e-8,
}
MASS = MU / G
ESCAPE = np.sqrt(2 * MU / RADIUS)
CEILING = LUMINOSITY / (MASS * ESCAPE)


def ratio(x):
    """Acceleration divided by the ideal optimum, x = terminal speed / escape speed."""
    return 2 * x / (1 + x**2)


def main():
    out = Path(__file__).resolve().parent / "out"
    out.mkdir(exist_ok=True)
    optimum = minimize_scalar(lambda x: -ratio(x), bounds=(0, 20), method="bounded",
                              options={"xatol": 1e-12})
    assert optimum.success and abs(optimum.x - 1) < 1e-7
    assert abs(-optimum.fun - 1) < 1e-14

    # Check the bound for mixtures of jet speeds and directions.
    rng = np.random.default_rng(2026)
    speed = rng.uniform(0, 4, (500, 10))
    axial_projection = rng.uniform(-1, 1, speed.shape)
    flow = rng.random(speed.shape)
    mixture_ratio = (2 * np.abs(np.sum(flow * speed * axial_projection, axis=1))
                     / np.sum(flow * (1 + speed**2), axis=1))
    assert np.all(mixture_ratio <= 1)

    rows = []
    # Capture fraction and trial exhaust ratios are scenario assumptions.
    for efficiency in (0.1, 1.0):
        for x in (0.25, 0.5, 1.0, 2.0, 4.0):
            power = efficiency * LUMINOSITY
            speed = x * ESCAPE
            flow = 2 * power / (ESCAPE**2 + speed**2)
            acceleration = flow * speed / MASS
            assert np.isclose(acceleration, efficiency * CEILING * ratio(x), rtol=1e-14)
            rows.append(dict(efficiency=efficiency, speed_ratio=x, terminal_m_s=speed,
                             flow_kg_s=flow, acceleration_m_s2=acceleration))

    result = dict(escape_m_s=ESCAPE, full_luminosity_ceiling_m_s2=CEILING,
                  numeric_optimum_speed_ratio=optimum.x, numeric_optimum_ratio=-optimum.fun,
                  tested_mixtures=len(mixture_ratio), max_sampled_mixture_ratio=max(mixture_ratio),
                  cases=rows)
    result["balance_radius_au"] = {
        tier: np.sqrt(MU / acceleration) / AU
        for tier, acceleration in ENGINE_TIERS.items()
    }
    (out / "bounds.json").write_text(json.dumps(result, indent=2) + "\n")
    lines = ["# Ideal solar surface-ejection cases", "",
             "| ε | u/v_esc | u (km/s) | kg/s escaping | a (m/s²) |",
             "|---:|---:|---:|---:|---:|"]
    for row in rows:
        lines.append("| {efficiency:g} | {speed_ratio:g} | ".format(**row)
                     + f"{row['terminal_m_s']/1000:.3f} | {row['flow_kg_s']:.5e} | "
                     + f"{row['acceleration_m_s2']:.5e} |")
    lines.extend(["", "## Sun–thrust force balance", "",
                  "| Project tier | a (m/s²) | sqrt(GM/a) (au) |",
                  "|---|---:|---:|"])
    for tier, radius in result["balance_radius_au"].items():
        lines.append(f"| {tier} | {ENGINE_TIERS[tier]:.3e} | {radius:,.0f} |")
    (out / "bounds.md").write_text("\n".join(lines) + "\n")

    x = np.linspace(0, 5, 401)
    fig, ax = plt.subplots(figsize=(6.8, 3.7), layout="constrained")
    ax.plot(x, ratio(x), color="#126974", linewidth=2.5)
    ax.scatter([1], [1], color="#b64628", zorder=3)
    ax.set(xlabel="Terminal exhaust speed / surface escape speed",
           ylabel="Acceleration / ideal maximum", ylim=(0, 1.1), xlim=(0, 5))
    ax.grid(alpha=0.2)
    fig.savefig(out / "bounds.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
