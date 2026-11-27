Completed the [first-principles report](/workspace/dyson-swarm/research/alternatives/P_bounds/BOUNDS.md) and the [18-row comparison](/workspace/dyson-swarm/research/alternatives/P_bounds/out/bounds.md).

- At 10% solar capture, the swarm intercepts **3.83 × 10²⁵ W**. At 0.4 AU, the project’s assumed mirror density gives **2.70 × 10¹⁹ kg** of collector hardware.
- A one-sided photon beam gives **6.42 × 10⁻¹⁴ m/s²** at 10% capture and takes **50.9 Myr** to displace 4.37 ly with braking. At full capture, the ideal braking time is **16.1 Myr**.
- Cold solar ejecta raise the 10%-capture ceiling to **3.12 × 10⁻¹¹ m/s²**. Fusion can raise it further, conditional on lifting, processing and expelling enough feed.
- Retired Case R requires **1.46 × 10²⁵ W** just to lift gas against solar gravity. That requires **50% of delivered light**, versus the simulation’s **3 × 10⁻⁸ to 6 × 10⁻⁶** efficiency. The paired-jet hover failure is a separate constraint.
- Ejecting the entire modeled Kuiper belt at the assumed escape-scale speed buys **0.394 mm/s** of recoil. Ideal passive interstellar drag over a 100 AU effective radius gives **2.82 × 10⁻¹⁶ m/s²**.
- The 1 Myr Neptune screen allows **2.32 × 10⁻¹² m/s² toward Alpha Cen** or **4.45 × 10⁻¹¹ m/s² toward the pole**. Equal acceleration of the Sun and planets cancels the direct orbital disturbance, but leaves momentum delivery and comet retention to solve.
- Smaller objectives have different scales. Starshot’s modeled sail takes **21.85 years** to cruise 4.37 ly. Raising Earth’s orbit to **1.483 AU** costs **8.63 × 10³² J** in orbital energy.

The [Pint script](/workspace/dyson-swarm/research/alternatives/P_bounds/bounds.py) passed verification and reproduced both outputs on rerun. The times are displacement benchmarks. Alpha Cen’s motion and arrival velocity require a separate trajectory calculation. The [source log](/workspace/dyson-swarm/research/alternatives/P_bounds/sources.md) records assumptions and primary-source access gaps.