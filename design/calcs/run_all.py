"""Regenerate the v3 calculation JSONs and report mission and inventory limits."""

import os
from pathlib import Path
import subprocess
import sys

from common import read_output

ROOT = Path(__file__).resolve().parents[1]
CALCS = ROOT / "calcs"
SCRIPTS = (
    "01_mirrors.py", "02_engine.py", "03_cases.py", "04_planets.py",
    "05_logistics.py", "06_energy.py", "07_build.py",
)


def main():
    env = dict(os.environ, MPLCONFIGDIR="/tmp/dyson-v3-calcs-mpl",
               PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    for name in SCRIPTS:
        print(f"Running calcs/{name}", flush=True)
        subprocess.run([sys.executable, "-B", str(CALCS / name)], cwd=CALCS, env=env, check=True)

    s = read_output("03_cases")["cases"]["S"]
    shade = read_output("01_mirrors")["earth_sunshade"]
    rf = read_output("02_engine")
    build = read_output("07_build")
    tight = build["commissioning_sensitivity"]["tight_ore"]
    relaxed = build["commissioning_sensitivity"]["relaxed_ore"]
    commissioning = " / ".join(f"{row['commissioned'].m:.2f} yr" if row["feasible"] else "infeasible"
                                 for row in (tight, relaxed))
    hole = s["engine_hole_trade"]
    distances = " / ".join(f"{row['displacement'].m:.5g}" for row in s["trajectory_Myr"].values())
    print(f"S at {s['radius'].m:g} AU returns {100*s['return_probability']:.2f}%, gains "
          f"{s['recycling_gain']:.5f}× and peaks at {s['peak_temperature'].m:.2f} K. "
          f"Thrust {s['thrust'].m:.6g} N, acceleration {s['acceleration'].m:.5g} m/s².")
    print(f"S displacement at 1 / 10 / 100 Myr is {distances} ly. Baseline hole "
          f"{s['axial_hole_half_angle_deg']}°. A {hole['half_angle_deg']}° hole costs "
          f"{100*hole['thrust_loss_fraction']:.3f}% of thrust.")
    print(f"Graded film averages {s['areal_density'].m:.5f} g/m² over {s['element_count']:.6g} panels. "
          f"Cap mass {s['mass'].m:.6g} kg, unconstrained first pass {build['baseline']['S_cap']['first_pass'].m:.2f} yr.")
    print(f"Earth direct gain {shade['earth_gain_local_design']:.5f}× plus cap IR "
          f"{sum(shade['earth_cap_ir_over_bare'].values()):.5f}× bare solar flux. L1 shade blocks "
          f"{100*shade['blocking_fraction']:.3f}% with {shade['area'].m:.5g} m² and {shade['mass'].m:.5g} kg.")
    print(f"Film life requirement {build['assumed_lifetime'].m:g} yr (UNVERIFIED). Tight / relaxed floors "
          f"{tight['minimum_lifetime_at_output_cap'].m:.2f} / {relaxed['minimum_lifetime_at_output_cap'].m:.2f} yr, "
          f"conditional stock and checkout {commissioning}.")
    print(build["deployment_status"])
    ledger = build["replacement_inventory"]
    print(f"At {build['assumed_lifetime'].m:g} yr, the first stock and 10 Myr of replacements "
          f"require at least {ledger['minimum_recycle_at_required_life']:.6%} usable recovery "
          "to fit one Mercury mass of virgin ore.")
    print(f"R_RF research only. {rf['design_target_RF_power'].m:.4g} W dedicated, "
          f"{rf['ideal_peak_irradiance'].to('kW/m^2').m:.1f} kW/m² peak, "
          f"{rf['energy_limited']['acceleration'].m:.3g} m/s² ideal ceiling "
          f"({rf['energy_limited']['fraction_of_S']:.3g}× S), zero qualified thrust.")


if __name__ == "__main__":
    main()
