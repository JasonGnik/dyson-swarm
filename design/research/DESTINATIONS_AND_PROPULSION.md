# Destinations and the fastest physically sound engine

28 November 2026. Scope was cut per Jason (t53u): **a realistic build that works in the sim matters most; the destination matters little.** So the star section is short. Numbers marked **[calc]** come from `calcs/breakthroughs.py` (`lifted_stock_trip`) or `calcs/destinations/` (`run2.py`: SIMBAD data → time-optimal 3D rendezvous with a fixed maximum acceleration).

## Bottom line

- **Engine to build in the sim: "v2+", a sunlight-only polar outflow scaled up.**
  - Same physics as v2: swarm lasers heat a polar patch, gas leaves at 620–900 km/s, and the engine flips to the other pole to brake.
  - Give the engine more of the Sun's light: 0.54 L of jet power instead of 0.407 L.
  - Result: **about 1.0 Myr** for 4.37 ly of displacement, using about 0.75% of the Sun's mass, at about 1.7 × 10⁻¹⁰ m/s². That is **1.4× v2's acceleration**, so planet control and comet shepherding scale by about 1.4× [calc].
  - Hard floor for any sunlight-only engine: **0.73 Myr** (all of L, ideal conversion, 1.16% M☉).
- **Fusion is the only thing that could go much faster. No known physics today lets us build it.**
  - Burning lifted solar helium or hydrogen (Caplan's route) could reach a ≈ 10⁻⁹ m/s² and about 0.4 Myr.
  - But no known method burns ordinary H or ⁴He outside a star at useful rates.
  - **The solar system's deuterium is far too little:** Jupiter and Saturn hold about 9 × 10²² kg of D. Burned completely, that is about 3 × 10³⁷ J, **≈0.6% of the energy v2 alone uses** [calc; D/H = 2.6 × 10⁻⁵ from Mahaffy et al. 1998, [Space Sci. Rev. 84:251](https://doi.org/10.1023/A:1005091806594); Saturn assumed similar].
  - ⚠️ Run C's "1.9 × 10²⁴ kg of Jovian deuterium" is **about 20× more than exists**. Treat that fusion rung as infeasible as written.
- **Destination:** if we want a real rendezvous, not just displacement, the cheapest nearby Sun-like target is **ξ Boötis (22 ly)**. It moves only 4.5 km/s relative to us. v2+ gets there in **about 3 Myr**. α Centauri is close but moving fast (32 km/s), so it takes about 20 Myr at v2's acceleration.

## 1. Stars (brief)

Data: SIMBAD `basic` table via TAP (parallax, proper motion, radial velocity), queried 2026-11-28 ([SIMBAD TAP](https://simbad.harvard.edu/simbad/sim-tap)). For α Cen, the system radial velocity (−22.3 km/s) is used. Rendezvous means matching both the star's position and its velocity, using the time-optimal thrust direction at a fixed |a| [calc]. Straight-line motion is assumed; over Myr the Galaxy bends paths a little.

**Top 5 by rendezvous time** (Myr; a = 1.18e-10 is v2, 3.1e-10 is the all-sunlight ideal, 1e-9 is the speculative fusion level):

| Star | Type | Distance | Relative speed | v2 | All-sunlight | Fusion 1e-9 | Notes |
|---|---|---:|---:|---:|---:|---:|---|
| **ξ Boötis A/B** | G7V + K5V binary | 22.0 ly | 4.5 km/s | 3.8 | 2.0 | 1.0 | Sun-like primary; slowest relative motion of any Sun-like star in range |
| χ¹ Orionis | G0V (with a close low-mass companion) | 28.3 ly | 9.7 km/s | 7.0 | 3.1 | 1.3 | Sun-like |
| Fomalhaut | A4V | 25.1 ly | 14.9 km/s | 10.0 | 4.0 | 1.5 | Short-lived A star, debris disk |
| Sirius | A1V + white dwarf | 8.6 ly | 17.6 km/s | 11.4 | 4.3 | 1.3 | Poor home: hot A star with a white-dwarf companion |
| ε Eridani | K2V | 10.5 ly | 22.1 km/s | 14.5 | 5.6 | 1.8 | Known giant planet; young, active star |
| *(α Centauri A/B)* | G2V + K1V | 4.4 ly | 32.5 km/s | ≈20 (est.) | 8.0 | 2.5 | Closest, but its speed dominates the cost |
| *(Gliese 710)* | K7V | 62 ly | 14.5 km/s | ≥3.9 (V/a) | 2.0 | — | Passes about 0.06 pc (about 10⁴ AU) from us in about 1.3 Myr ([A&A 2026](https://www.aanda.org/articles/aa/full_html/2026/06/aa59497-26/aa59497-26.html)). It comes to us but still needs 14.5 km/s of velocity matching. |

- Other stars within 20 ly come out slower: τ Ceti 24 Myr, 70 Oph 16 Myr, Barnard's 140 km/s (out of reach). The full output is in `calcs/destinations/`.
- "—" and "est." mark cases where the solver did not converge; V/a is a strict lower bound.
- Cheapest Sun-like target: **ξ Boötis**. Planet and habitability data were not checked in this pass, per the reduced scope.

## 2. Fastest way to move: options, physics and limits

Clock = braked 4.37 ly displacement in our starting frame: T = 2√(D/a), Δv = aT. Mass fraction = 1 − e^(−Δv/u). Uncorrected Earth flux ∝ M^5.5 (DESIGN.md, mass–luminosity plus orbit expansion) [calc].

| Option | a (m/s²) | Trip | Δv | Solar mass used | Power needed | Earth flux, uncorrected | Physics status |
|---|---:|---:|---:|---:|---:|---:|---|
| Shkadov mirror, ideal | 4.8e-13 | 18.6 Myr | — | 0 | (light) | ~0 | sound, slow |
| **v2 (in sim now)** | 1.17e-10 | 1.19 Myr | 4.4 km/s | 0.49% | 0.41 L jet | −2.7% (Run D corrects to ±0.2%) | sound physics; open engineering questions |
| **v2+ (recommended)** | ~1.7e-10 | **~1.0 Myr** | ~5.3 km/s | 0.75% | 0.54 L jet | ≈ −4% before correction | sound physics; v2's open questions grow about 1.4× |
| All-sunlight ideal | 3.1e-10 | 0.73 Myr | 7.2 km/s | 1.16% | 1.0 L, 100% conversion | −6.2% | theoretical floor without fusion |
| Outflow + fusion lasers, u = 900 km/s | 1e-9 | 0.41 Myr | 12.9 km/s | 1.42% | 3.4 L of fusion, 2.8e12 kg/s fused | −7.6% | fusion of solar gas unproven; no deuterium source |
| Outflow + fusion, magnetic nozzle u = 3,000 km/s | 1e-9 | 0.41 Myr | 12.9 km/s | 0.43% | 8.1 L | −2.3% | also needs an anchored nozzle (a Star-Tug-type weight problem) |
| Fusion, aggressive | 3e-9 | 0.24 Myr | 22 km/s | 0.2–0.7% | 24–78 L | −1% to −4% | far beyond any known engineering |
| Ideal H fusion of lifted gas (BREAKTHROUGHS §1) | — | ~0.073 Myr | — | 0.23% | ~2,450 L gross | — | physics limit only |

Why the other ideas don't help:
- **Higher exhaust speed (magnetic or electric acceleration of the outflow):** thrust per watt = 2/u above escape speed, so at fixed power it **reduces** thrust. It helps only when solar mass loss is the limit. For sunlight the best exhaust speed is v_esc ≈ 618 km/s; 900 km/s is 93% as good and uses 31% less mass.
- **Holding the accelerator:** anything that pushes gas after it leaves the Sun must be held to the Sun by gravity. That is Svoronos's tug problem ([Acta Astronaut. 176:306](https://doi.org/10.1016/j.actaastro.2020.07.005)). At 2 × 10²¹ N and 0.1 AU it needs about 7 × 10²¹ kg hovering [calc]. Heating the surface directly, as v2 does, avoids this.
- **Antimatter:** you must make it with sunlight first, so it gains nothing. It is energy storage only.
- **Black holes:** a Hawking-radiating hole putting out 1 L would weigh only about 1,000 kg and evaporate almost instantly (P ≈ 3.6 × 10³² / M² W). There is no grounded way to build or feed one.
- **Gravity assists from passing stars:** about 8 m/s from Gliese 710 [calc]. Negligible.
- **Caplan two-jet fusion** ([Acta Astronaut. 165:96](https://doi.org/10.1016/j.actaastro.2019.08.027)): same fusion problem, plus the station-weight problem flagged by Svoronos.

Keeping Earth habitable sets these limits:
1. **Planet carrying.** The force on each planet must scale with a (Run D: Earth 7.1 × 10¹⁴ N at 1.17e-10). At 1e-9, Earth alone needs about 6 × 10¹⁵ N, or about 0.5% of L if done with photons. The giants' own gas jets would spend about 1.4% of their mass instead of 0.49%.
2. **Comet shepherding.** Effort scales with a.
3. **Earth flux.** Mass loss dims the Sun. Swarm mirrors must make up −2.7% (v2) to −8% (fusion) of Earth's sunlight.
4. **Waste heat.** A fusion plant of several L would need radiators aimed away from the ecliptic.

v2+ keeps all four within about 1.4× of the already-modeled Run D.

## 3. Recommended sim build

1. Keep **v2** as the default; it is physically near-optimal (98%) for its power.
2. Add a **v2+ mode**: 0.54 L of jet power, about 1.7e-10 m/s², about 1.0 Myr. Scale the planet-control and comet gains by about 1.4×. It should pass the same gate checks, and it is the fastest build with sound physics that the sim can honestly show working.
3. Show the **0.73 Myr all-sunlight floor** as a dashed "physics limit" line, and the **fusion level (0.4 Myr)** as "requires undiscovered physics/engineering", not as a working design.
4. Optional: a **ξ Boötis rendezvous** preset (about 3 Myr with v2+) to show a true arrival with velocity matched.
5. Fix the Run C deuterium claim (it exceeds the inventory about 20×).

## Sources

- SIMBAD astronomical database, CDS (Wenger et al. 2000, [A&AS 143:9](https://doi.org/10.1051/aas:2000332)); TAP query 2026-11-28; raw data in `calcs/destinations/t.csv`.
- Gliese 710 encounter: [A&A 2026, aa59497-26](https://www.aanda.org/articles/aa/full_html/2026/06/aa59497-26/aa59497-26.html); [Bailer-Jones et al. 2018](https://www.aanda.org/10.1051/0004-6361/201833456).
- Jupiter D/H: Mahaffy et al. 1998, [doi:10.1023/A:1005091806594](https://doi.org/10.1023/A:1005091806594).
- Caplan 2019, [doi:10.1016/j.actaastro.2019.08.027](https://doi.org/10.1016/j.actaastro.2019.08.027); Svoronos 2020, [doi:10.1016/j.actaastro.2020.07.005](https://doi.org/10.1016/j.actaastro.2020.07.005); Lingam & Loeb 2020, [arXiv:2009.08874](https://arxiv.org/abs/2009.08874).
- Project: `PRIOR_ART.md`, `BREAKTHROUGHS.md` §1, `design/engine/caplan/DESIGN.md` (Run D).
