Case R is now the primary helium-only magnetic-nozzle design. Fusion powers both jets. Case R0 retains the slower nozzle and pays for the hydrogen return jet from delivered sunlight. With ideal lift and lossless optical delivery, R reaches **1.181 × 10⁻¹⁰ m/s²** and R0 reaches **2.302 × 10⁻¹¹ m/s²**, reproducing the speed-up study.

| Case | Initial acceleration (m/s²) | 1 Myr displacement (ly) | 10 Myr displacement (ly) | Polar Earth Δe at 1 / 10 Myr |
|---|---:|---:|---:|---|
| S · Shkadov | 2.380 × 10⁻¹³ | 0.0125 | 1.25 | Pass / Pass |
| R · fastest plausible | 4.517 × 10⁻¹¹ | 2.38 | 237 | Pass / Pass |
| R0 · fallback | 1.000 × 10⁻¹¹ | 0.526 | 52.5 | Pass / Pass |
| C · published ceiling | 1.210 × 10⁻⁹ | 62.2 | 3,457 | Fail / Fail |

R and R0 in the table use baseline optical losses and 50% lift efficiency. At the configured 1 Myr burn, baseline R passes the polar screen with **Δe = 4.30 × 10⁻⁵**. In-plane and Alpha Centauri directions fail the strict **Δe < 0.01** threshold without the one-mode precession assumption. Ideal-lift R passes at 1 Myr and fails at 10 Myr even with polar thrust.

Baseline R produces **8.41 × 10²⁶ W** of station waste heat. The hover model assumes independently supported radiators. Heat transport and radiator layout remain unresolved. The full budgets, 100 Myr projections, and corrected C sensitivity are in [DESIGN.md](/workspace/dyson-swarm/design/DESIGN.md).

Ran `calcs/run_all.py` and `evals/run_evals.py` with the project Python. **133 PASS / 0 FAIL / 1 WARN / 10 KNOWN_LIMIT.** [Evaluation results](/workspace/dyson-swarm/design/evals/results.md)