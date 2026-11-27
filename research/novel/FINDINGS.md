# Novel results from the stellar-engine study (Nov 26, 2026)

Scope: three problems picked from a 13-candidate survey ([L_survey/CANDIDATES.md](L_survey/CANDIDATES.md)), each solved with reproducible code and then attacked by an independent read-only Codex referee. All three referees returned **"holds with fixes"**. None found a blocking error in the calculations. The fixes are about scoping the claims, and they are applied below. Numbers come from the run outputs cited in each section. Times are America/Chicago (CST).

Novelty labels: **NEW** (searched, nothing found), **LIKELY NEW**, **PARTLY KNOWN**, **KNOWN**. Search logs: each folder's `prior_art.md` plus the query lists in the referee reports (`runs/rev*-last.md`).

## Ranking

| Rank | Result | Novelty | Rigor | Wow |
|---:|---|---|---|---|
| 1 | Neptune, not Earth, limits how hard a stellar engine can push. Every corrected engine tier fails when aimed at Alpha Cen. | LIKELY NEW (8-planet application) | High: secular model plus REBOUND at 0.2% | High |
| 2 | Even the slowest corrected engine strips about 61% of the modeled Oort cloud and sets off a first-passage comet shower. Delivery peaks near 1e-11 m/s². | LIKELY NEW for stellar engines; the mechanism is KNOWN | Medium: matched-control Monte Carlo, but the cloud is not replenished | Very high |
| 3 | A sunlight-powered engine around a Sun-like star is invisible to Gaia at any stellar distance. Radial velocity is the best channel, and an acceleration/mass-loss/luminosity veto test follows. | Bound PARTLY KNOWN; veto test LIKELY NEW | High (analytic, referee reproduced it to 1e-7) | Medium |
| (prior) | Caplan 2019 return-jet momentum shortfall (7.5%) | PARTLY KNOWN (Svoronos 2020) | High | Medium |

## 1. Outer planets set the speed limit ([B_planets/RESULT.md](B_planets/RESULT.md))

**Setup.** In the Sun's frame, every planet feels a uniform force −a. This is the Stark problem. Orbit-averaged, the vectors j±e rotate in opposite directions about the thrust axis at rate (3/2)a/v_orb. We coupled this forcing to 8-planet Laplace–Lagrange secular theory. Elements came from JPL; the frequency matrices were checked against La2004-derived values. We validated against REBOUND WHFast N-body runs.

**What is known.** The fixed-axis "Δv invariant" is KNOWN (Namouni 2005, arXiv:astro-ph/0503593; Namouni & Guzzo 2007, arXiv:0705.3219): an isolated planet's secular state depends only on the Sun's accumulated Δv. For Earth on a circular orbit, e reaches 0.01 after 198.6 m/s of in-plane Δv, or 270 m/s toward Alpha Cen. The braking echo for collinear thrust on an isolated planet is also KNOWN. Two-planet coupled Stark secular forcing has been treated before (Namouni & Zhou 2006).

**What is new (LIKELY NEW):**
- **Neptune is the weak link.** Over the full direction × duration grid, Neptune sets the strict limit in 956 of 1,000 cells and Uranus sets the other 44. The forcing scales as 1/v_orb, and Neptune's apsidal frequency is the slowest (g8 ≈ 0.634″/yr).
- **Limits.** For a 1 Myr accelerate-and-brake burn, keeping every planet within |Δe|<0.01 allows at most **2.3×10⁻¹² m/s² toward Alpha Cen** and **4.5×10⁻¹¹ m/s² toward the ecliptic pole**. The slowest corrected Caplan-class engine (2.3×10⁻¹¹ m/s²) is **10× over the Alpha Cen limit**.
- **The 4.37 ly trip.** At baseline acceleration aimed at the pole, the system passes (max Δe 0.0065). Aimed at Alpha Cen, Neptune's Δe reaches **0.191**, while Earth's is only 0.004. An Earth-only screen, including this project's earlier one, passes this trip, but it really fails. Faster tiers aimed at Alpha Cen drive Uranus and Neptune to Δe > 0.6–1.5 and tilts up to tens of degrees. This is formal secular output; values near or above 1 only flag that the orbits break down.
- **Braking does not fully undo the damage.** Once mutual planetary precession is included, an accelerate-then-brake trip with zero net Δv leaves a residual at first order in thrust.
- **Optimized steering.** A constrained schedule reaches 4.37 ly toward Alpha Cen in **6.52 Myr** with all planets kept within 0.01, versus 11.18 Myr for the best straight throttled profile (1.71× faster). Referee caveat: this is a *two-model feasible* schedule. Lowering g8 alone by 0.5% pushes Neptune to 0.01003, so the margin is thin. Command shaping for multimode systems is a KNOWN control technique (Singer & Seering; Singh & Heppler). Only the orbital application is new.

**Validation.** In an 80 kyr REBOUND run at 3.2×10⁻¹¹ m/s², Neptune's peak Δe was 0.007991 (N-body) versus 0.008008 (secular). In 4 kyr stress runs, the eight planets agreed within 3.1%. The referee independently reproduced all headline numbers (table in `runs/revB-last.md`).

**Limits.** The secular model is linear in mutual perturbations and has no resonances. It uses one initial epoch and fixed solar mass, and has no Galactic or moving-target dynamics. N-body coverage reaches only about 4% of Neptune's slow-mode period, so multi-Myr N-body checks are still owed.

## 2. A stellar engine empties the Oort cloud and sets off a comet shower ([C_oort/RESULT.md](C_oort/RESULT.md))

**Setup.** Monte Carlo Oort cloud (Vokrouhlický et al. 2019 distribution) with a vertical Galactic tide (ρ0 = 0.1 M☉/pc³) and a uniform engine force. The integrator is REBOUND-derived, with backward importance sampling for rare perihelion passages. The burn runs 3 Myr followed by 2 Myr of coast, and we count first passages inside 15 AU that reach q<5 AU or q<1 AU.

**Findings (LIKELY NEW for a solar stellar engine):**
- At 10⁴ AU, the baseline engine (2.3×10⁻¹¹ m/s²) pushes **2,710×** harder than the Galactic tide. The Stark saddle sits at 16,057 AU, and orbits can escape from about 6,650 AU (Namouni & Guzzo criterion, KNOWN).
- After 5 Myr, **about 61% of the modeled cloud is unbound**. That figure is a finite-horizon diagnostic. Braking at equal Δv reduces it to about 44%.
- **First-passage shower.** About 7,100 per million comets reach q<5 AU and about 1,400 per million reach q<1 AU. That is thousands of times the matched tide-only control: 6,700× with a 32 AU initial cut, 2,400× with a 15 AU cut. Referee caveat: the control cloud is not replenished and starts depleted, so this ratio holds only for this initialized reservoir. It is **not** an enhancement over today's real comet flux.
- **Non-monotonic response.** Inward delivery peaks broadly near 10⁻¹¹ m/s². Stronger engines eject comets instead of delivering them. The "sweet spot" mechanism is KNOWN for natal kicks (Stone, Metzger & Loeb 2015, arXiv:1404.3213). Its application to sustained solar thrust is new.
- **Threshold.** In this experiment, about 2×10⁻¹⁴ m/s² is the highest tested acceleration that keeps the 5 Myr mean flux below 2× the control in both directions and both cuts. That is three orders of magnitude below the planet-safe limit, so **comets, not planets, would bind first if their loss counts**. It is a sampled bracket, not a safety guarantee: one 0.5 Myr bin still spikes to about 8.8×.
- **Hazard scale.** The added impact rate is about +0.027 first-pass impacts per Myr by km-class comets. It rests on a stated inventory (Vokrouhlický) and Weissman's per-passage collision probability, so treat it as illustrative; with Cao et al.'s 25× larger inventory it would be larger.
- **Trail.** Stripped comets form a wake about 6.9 pc behind the Sun along the thrust axis. This is a LIKELY NEW technosignature idea, and its detectability is UNVERIFIED.
- **Kuiper belt.** Giant-planet precession protects it. In ring-model screening, the minimum perihelion of a 45 AU orbit under baseline Alpha Cen thrust is about 35.5 AU.

## 3. Speed limit and technosignatures ([A_speedlimit/RESULT.md](A_speedlimit/RESULT.md))

- **Bound (PARTLY KNOWN).** With power εL from the star and cold gas lifted from the photosphere, a ≤ εL/(M·v_esc). The optimum terminal exhaust speed equals the surface escape speed. For the Sun this gives 3.12×10⁻¹⁰ ε m/s² at about 1.0×10¹⁵ ε kg/s and 618 km/s, which is 485× the photon-rocket limit. Two precedents cover this: the energy budget follows from Owocki & Gayley's photon-tiring inequality, and this project's SPEEDUP §4 had already found the optimum. Only fusion of the lifted gas beats it (Caplan Eq. 7 exceeds it by 3.9×).
- **Detectability (LIKELY NEW as a quantitative statement).** At the ceiling, a solar-twin engine falls below an idealized Gaia DR3 acceleration threshold (about 1,094 µas/yr²) beyond **0.0019 pc**, and below the Hipparcos–Gaia benchmark beyond 0.19 pc. Both are far closer than any real star, so Gaia cannot see it. The best channel is extreme-precision RV, at about **9.8 cm/s per decade**. Fusion-boosted tiers give 5–100 cm/s per year. Huang et al. 2026 (arXiv:2608.16060) already searched Gaia DR3 for stellar-engine accelerations, so the *search concept* is KNOWN.
- **Veto test (LIKELY NEW).** A measured acceleration, together with the available power, implies a minimum escaping mass flux, which can be checked against observation. Example: half the solar ceiling needs at least 1.34×10¹⁴ kg/s, about 10⁵× the solar wind. A wind upper limit below that rules out cold-feed engines. Referee fixes: L must be the power available *before* interception, not the emergent luminosity, and the outflow limit must cover all exhaust phases.
- **MIST sweep (LIKELY NEW, numerical).** The highest instantaneous ceiling is about 1.3×10⁻⁵ m/s² for about 55 M☉ stars. Over a full lifetime, 0.1 M☉ stars go farthest in free space.

## What would make this publishable

1. **Result 1 (strongest):** multi-Myr N-body runs of the optimized and fixed-direction trips (REBOUND WHFast with all eight planets, at real accelerations, about 10⁸ steps). Also: robustness over secular-frequency uncertainty (optimize against a g8 ±2% ensemble), several initial epochs, and resonance checks for Neptune and Pluto. Then a 4-page note for RNAAS, MNRAS Letters, or JBIS/Acta Astronautica.
2. **Result 2:** a replenished, steady-state cloud (stellar encounters, Jupiter–Saturn barrier with moving planets) so the enhancement compares with *today's* observed flux. Also a common normalization for impacts. Without these, publish only as a section of the result-1 paper.
3. **Result 3:** apply the veto to an actual target, such as the Huang et al. candidates or a nearby solar twin with EPRV slope and wind limits. Otherwise it is a short technical comment.
Before any external post, credit Namouni (Stark/secular), Namouni & Zhou, Stone et al., Svoronos (the Caplan jet), and Huang et al. (Gaia search).

## Reproduce

`venv/bin/python` in each folder: `B_planets/study.py`, `B_planets/validate.py`; `C_oort/reproduce.py`; `A_speedlimit/speedlimit.py`. Codex logs: `runs/{L,A,B,C}.jsonl` (solvers) and `runs/rev{A,B,C}.jsonl` (referees). Prompts are in `runs/prompt-*.txt`.
