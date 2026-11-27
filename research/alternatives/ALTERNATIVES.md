# Alternatives to the Caplan stellar engine

**Keep the Dyson swarm as the power infrastructure. Use the ring-supported reflector as a passive research reference.** The study found no qualified eight-planet Alpha Centauri engine. A directional photon emitter is an independent low-thrust recoil experiment. Electromagnetic extraction and planetary trim are separate research questions.

[Unified survey and new-design table](out/alternatives.md) · [Machine-readable results](out/alternatives.json) · [Acceleration figure](out/ranking.png) · [Source and assumptions ledger](sources.md)

## Foundation

A Dyson swarm collects sunlight using independent structures in orbit. To accelerate the system, something must leave carrying momentum. Internal forces cancel, including gravity assists between the planets. A gravity tug transmits force to the Sun while its exhaust carries momentum away. [Dyson 1960](https://doi.org/10.1126/science.131.3414.1667) · [Star Tug abstract](https://www.sciencedirect.com/science/article/pii/S0094576520304239)

For symmetric collection and perfectly directed emission, the photon acceleration is εL/(Mc), where ε is the captured fraction. Selecting the most favorable incoming rays gives a ceiling of (2−ε)εL/(Mc) in the ideal cap model. All escaping photon momentum is bounded by L/c for fixed total luminosity and no extra energy source, giving **6.42 × 10⁻¹³ m/s²**. [Photon accounting](P_bounds/BOUNDS.md)

For cold photospheric gas, escape costs b = GM/R per kg and w = √(2b) = **618 km/s**. An exhaust with terminal speed v and mass flow q needs P ≥ q(b+v²/2) and gives at most F = qv. The identity b+v²/2−wv = (v−w)²/2 gives the sunlight-only bound **a ≤ εL/(Mw) = 3.12 × 10⁻¹⁰ ε m/s²**, maximized at v=w. Fusion adds energy. Wind has already escaped. Orbital feed is less tightly bound, and ambient drag uses external relative motion. These cases have different ledgers. The JSON includes ratios to the cold reference where applicable. [Bounds and cases](P_bounds/BOUNDS.md) · [Generated diagnostics](out/alternatives.json)

## Simulation gates

- **Lift.** Ordinary mirrors add at most ~1.25 extra Suns locally, or 7.9 × 10⁷ W/m². Quiet-Sun lift efficiency is 3 × 10⁻⁸ to 6 × 10⁻⁶ versus the assumed 0.5. Even the counterfactual all-corona case gives ≤0.0024. The derated balanced He pusher at 10% interception yields 9.08 × 10⁻¹⁹ to 1.82 × 10⁻¹⁶ m/s² before actual transport and station losses, using Caplan’s own jet speed. [Simulation §§1–2](../../design/sim/SIM_EXPLAINED.md) · [DERATED row](out/alternatives.md)
- **Hover.** The as-printed H jet supplies 7.5% of balancing momentum in the light-station limit. Balance takes ~400 km/s. The baseline dry station has a 10.4-day instability e-fold. Unprotected return-jet loss causes impact in about six minutes. Matched shutdown with extra return reserve passes a separate conditional fault model. Orbiting tugs remove the opposed-jet failure mode and introduce orbit, feed and coordination risks. [Return-jet derivation](../caplan_jet_error.md) · [Simulation §4](../../design/sim/SIM_EXPLAINED.md) · [Fault model](../../design/sim/notes_station_fault.md)
- **Neptune.** For the 1 Myr accelerate/brake profile and all eight planets within absolute eccentricity change 0.01, the comparison screens are **2.3 × 10⁻¹² m/s²** toward Alpha Centauri and **4.5 × 10⁻¹¹ m/s²** toward the ecliptic pole. The polar reference is rounded, and R narrowly fails the actual polar brake run. Using the Alpha amplitude indefinitely gives a formal 8.49 Myr braking comparison. A longer straight study constrained by both eccentricity and inclination takes 11.18 Myr. The optimized 6.52 Myr example uses shifting directions and peak thrust ~1.18 × 10⁻¹⁰ m/s². Its margin is thin and it exceeds the passive research-reference thrust. [Simulation §5](../../design/sim/SIM_EXPLAINED.md) · [Planet optimization](../novel/B_planets/RESULT.md)
- **Oort cloud.** The largest tested gentle differential acceleration was **2 × 10⁻¹⁴ m/s²**. Stronger histories in the project runs showed stripping and comet injection. All three balanced leaders exceed it. Even a fixed push at that gentle reference takes ~91 Myr for the braking comparison. The screen depends on the actual history. [Simulation §6](../../design/sim/SIM_EXPLAINED.md) · [Screen calculations](out/alternatives.json)

## Survey

| Architecture | Provenance and outcome |
|---|---|
| Shkadov spherical mirror | PROPOSED IN LITERATURE, Eq. 2. Ideal hemisphere gives 1.61 × 10⁻¹³ m/s². |
| Bădescu–Cathcart A and C | PROPOSED IN LITERATURE, chapter §§3.4–5. Hemispheric cases give ~3.21 × 10⁻¹³ m/s². Symmetric Class B supplies power and zero thrust. |
| Caplan parabola | PROPOSED IN LITERATURE, Caplan §2 and Svoronos–Caplan erratum. Original 4.28 × 10⁻¹³, corrected 4.82 × 10⁻¹³ m/s² at ideal reflectivity. |
| McInnes ring and reflector | PROPOSED IN LITERATURE, §§6.2, 7.1 and Appendix A. Loose source bound 2.14 × 10⁻¹³ m/s². The exact limiting flat-disc geometry gives 1.73 × 10⁻¹³ m/s² and bounds translational stability in a rigid idealization. |
| Project S, R and R0 | VARIANTS of Shkadov and Caplan at 2.25 × 10⁻¹³, 4.52 × 10⁻¹¹ and 1.00 × 10⁻¹¹ m/s². R and R0 inherit unsupported optical lift. |
| Caplan all-stream Eq. 7 and Fig. 3 | PROPOSED IN LITERATURE. Eq. 7 gives 1.21 × 10⁻⁹ m/s² with full ideal lift and separate exhaust energy. Fig. 3 returns H. A VARIANT balancing H and including its power gives 2.30 × 10⁻¹⁰ m/s² with perfect lift and simplified station balance. |
| Wind and powered wind | PROPOSED IN LITERATURE, Caplan §3.2. Native helium fusion case gives 6.03 × 10⁻¹⁷ m/s². Ideal full-power wind acceleration gives 7.78 × 10⁻¹³ before coupling. |
| Star Tug and gravity tractor | PROPOSED IN LITERATURE, Svoronos and Lu–Love. Gravitational transfer is sound physics. Sustainable stellar thrust UNVERIFIED from Star Tug preview. The tractor’s numerical case applies to an asteroid. |
| Triggered recoil, ring-current lift and lifetime extension | PROPOSED IN LITERATURE, historical Zwicky, Criswell, Matloff and Lazarus Stars. Quantified sustained directed solar recoil unavailable. Knill’s related example is fiction. |
| Fogg, Vidal spider and external encounters | VARIANT reconstruction for Fogg, original inputs UNVERIFIED. PROPOSED IN LITERATURE for spider and encounter examples. The spider uses a compact companion. External encounters give geometry-dependent impulses. |
| Stellar harvesting, conversion, migration and searches | PROPOSED IN LITERATURE or LITERATURE CONTEXT. Hooper leaves momentum export open. Lingam–Loeb give speed envelopes. Hansen–Zuckerman and Huang study migration opportunities or detectability. |

[Shkadov excerpt](https://www.collegesidekick.com/study-docs/7296640) · [Bădescu–Cathcart chapter](https://doi.org/10.1007/1-4020-4604-9_12) · [Caplan](https://doi.org/10.1016/j.actaastro.2019.08.027) · [Erratum source locator](S_survey/sources.md) · [McInnes](https://eprints.gla.ac.uk/376769/2/376769.pdf) · [Full survey](S_survey/SURVEY.md)

The unified table includes the earlier Speedup envelopes for helium and hydrogen fusion, recycled power, cold outflow, antimatter-to-photon conversion and Jupiter export. They receive no ranking credit for ideal reactor closure or for spending a planet the mission requires us to retain. [Prior model and assumptions](../speedup/SPEEDUP.md)

## New designs and variants

| Concept | Provenance and consequence |
|---|---|
| Inductive extraction and displaced gravity tugs | VARIANTS of Criswell-style extraction and Star Tug/displaced orbits. At 10% capture and 1–30% assumed net efficiency, the orbiting ring models 2.49 × 10⁻¹³ to 7.47 × 10⁻¹² m/s² with an assumed 80% delivery factor. These are feed-power scenarios. The local and escaping recoil ledgers differ. Shutdown reaches a bound orbit with periapsis ~9.80 solar radii in the prescribed point-tug integration. Fuel routing and collective dynamics remain open. |
| Planet photon trim | LIKELY NEW (ours) as eight-planet tracking, with a published Earth-sail antecedent. Matching planet and solar acceleration cancels direct differential forcing. At R, independent emission uses 9.40% of solar luminosity in directed light. Ideal retroreflection halves the planet-channel optical power and adds source reaction to the solar thrust requirement. Combined interception is 87.6% versus 67.9% before delivery losses, or 109.5% versus 84.9% with illustrative 80% delivery. Tracking faults, mass changes and unassisted comets remain. |
| Waves, particle beams and microwaves | LIKELY NEW (ours) for artificial Alfvén-wave injection as a directed drive. Microwave lifting is a VARIANT with novelty UNVERIFIED, and collisional heating is a VARIANT of beam-driven stellar propulsion. The underlying deposition mechanisms have primary precedents. The directed escape fractions at scale are unverified. |
| Wind, light and hybrids | VARIANTS of Caplan, Shkadov and photon engines. A wind/light hybrid bypasses lift and shares one power budget. A mirror/EM hybrid preserves a passive fallback with separately allocated light. |
| Kuiper, comets and ambient medium | VARIANTS for Kuiper-belt export and interstellar brake. LIKELY NEW (ours) specifically for recycling engine-stripped comets into additional stellar recoil. Stocks run out or the available flow dictates direction. The comet case has a stipulated stock. |
| Fusion feedback | VARIANT of Caplan. The high case depends on recovered fusion power exceeding lift and nozzle costs and assumes a throughput cap. Reactor and feed closure remain open. |

[Equations, efficiency evidence and orbit verification](N_new/NEW_DESIGNS.md) · [Efficiency source ledger](N_new/sources.md)

## Reflector illumination and trajectory

For a point Sun and specular plane mirror with rim half-angle θ, dL = (L/2)sinφ dφ and axial recoil is the integral of 2cosφ dL/c from 0 to θ. This gives (1−cos³θ)L/(3c), while intercepted power is (1−cosθ)L/2. At the translational stability boundary cosθ = 1/√3, the disc intercepts **21.1% of luminosity** and its force is **0.269 L/c**. The paper’s **L/(3c)** remains a loose upper bound. The boundary itself has no positive stability margin. [McInnes §§6.2, 7.1 and Appendix A](https://eprints.gla.ac.uk/376769/2/376769.pdf)

With the disc inside Earth’s orbit and its axis on the current Alpha Centauri line, the point-Sun, circular-orbit model puts Earth in the direct shadow for **21.3% of each orbit**. The ideal mirror sends intercepted sunlight into the opposite cone, where illumination also changes. A derating of thrust alone supplies no illumination remedy. Require a quantified replacement-light and reflected-flux plan, attitude and flexure control, and a reversal schedule before either DISC or the parabola qualifies. [Geometry and output](out/alternatives.json) · [Caplan §2.4](https://archive.org/details/42308)

The central DISC case is **1.30 × 10⁻¹³ m/s²** and crosses 4.37 ly with braking in **35.8 Myr** (31.0–43.8 Myr with the assumed 50–100% multipliers). One-way displacement at 1 Myr is **0.00682 ly**. The benchmark peaks at **73 m/s**, versus **81 m/s** under the original loose ceiling. Alpha Cen AB’s observed radial velocity is −22.332 km/s. Changing the Sun’s speed by that magnitude at the revised central acceleration would take **5.46 Gyr** at constant acceleration, versus **4.41 Gyr** using the old thrust. Galactic dynamics and target motion govern any actual rendezvous. [Kervella et al. Table 2](https://arxiv.org/pdf/1611.03495) · [Kinematics](out/alternatives.json)

The first-order isolated Neptune estimate 3a∥t/(2v) gives **0.0149** at the revised midcourse, above 0.01. In a separate run of the existing eight-planet linear secular model, precession reduces peak Neptune |Δe vector| to **0.000941 nominal and 0.000960 alternate**, both under 0.01 for that same fixed-direction accelerate/brake duration. The calculation uses the project direction (−42.59°), a sign flip halfway through, 20,001 time samples including both endpoints and midpoint, and matched unforced controls. Doubling the sample count from 10,001 changed the peaks by less than 10⁻⁹. This tests the benchmark history in the secular model. A moving target, achievable steering and reversal, neglected nonlinear effects, and comet retention still require a mission run. [Accelerated Kepler problem](https://arxiv.org/pdf/0705.3219) · [Project secular model](../novel/B_planets/study.py) · [Simulation settings](../../design/params.yaml)

## Research ranking and sensitivity

The speed component is max(0, 1 + log₁₀(min(a_central, a_Alpha)/a_Alpha)/3). Confidence, engineering ease and fault tolerance are judgment scores from zero to one. McInnes’s rigid geometry earns translational support credit. Mission ranking is empty. The scores compare research references, with separate trajectory, lighting and comet gates. RING, EM, TRIM, the deposition concepts and the EM hybrid keep their quantitative scenarios and lose scored operating-point credit until their feed or escaping-recoil assumptions are established.

Configurable designs use 10% captured sunlight, and fixed geometries retain their stated apertures. Positive N ranges use geometric acceleration midpoints as a comparison convention. Their zero-thrust failure case remains possible. [Scores and mission gates](out/alternatives.md)

| Profile | Speed / confidence / engineering / fault weights | Top three research references |
|---|---|---|
| Balanced | 0.35 / 0.30 / 0.20 / 0.15 | Corrected parabola 0.7798, DISC 0.7793, project S 0.7067 |
| Speed first | 0.75 / 0.10 / 0.10 / 0.05 | Corrected parabola 0.769, Bădescu–Cathcart Class A 0.704, Class C 0.691 |
| Fault first | 0.15 / 0.20 / 0.25 / 0.40 | DISC 0.823, corrected parabola 0.769, project S 0.707 |

DISC overtakes the parabola at **75.7%** of its exact limiting force under these grades. At equal 10% idealized aperture the balanced grades favor DISC **0.754** versus **0.710** using its 75% multiplier. Under the former speed-first grades, RING needed **2.76%** end-to-end efficiency to beat the ideal parabola. At 1%, it scored **0.659** versus **0.769**. The optimistic WIND case overtakes a cold-drive scenario below **0.53%** end-to-end efficiency, which underscores the importance of measuring useful escaped recoil. If comet retention is mandatory, all three balanced leaders exceed the gentle reference at their nominal thrust. A hypothetical cap at that reference equalizes speed credit and gives **91.1 Myr** for the fixed-distance comparison. Achieving that history and retaining the cloud require separate checks. [Ranking sensitivity](out/alternatives.json)

## Recommendations and verdicts

1. **Study DISC as a model of passive stability and a directional laser as a low-thrust recoil experiment.** Preserve planetary illumination in the model and verify recoil transfer, radiator geometry, and reversal. The parabola’s ideal fixed-distance result is 18.6 Myr and project S’s is 27.2 Myr.
2. **Measure the active drive before sizing a fleet.** The delivered RING sensitivity changes the central formal crossing from 9.87 to **11.0 Myr**. Measure escaped axial impulse per incident joule, then demonstrate mass loading, nozzle/inlet recoil, angular-momentum recovery, and multi-module faults. TRIM is the most defensible potentially new configuration as a relative-dynamics result. It needs a viable solar drive and leaves unassisted comets exposed. [New-design ledgers](N_new/NEW_DESIGNS.md)
3. **Moving Earth’s orbit serves an Earth-specific goal.** The published 6,000-year flyby cadence is for a 10¹⁹ kg carrier raising Earth’s solar orbit. Closed flybys yield zero net system recoil. Exporting Earth from a circular 1 AU orbit needs **2.65 × 10³³ J** of orbital energy just to escape the Sun. [Korycansky et al. abstract and §2](https://arxiv.org/pdf/astro-ph/0102126) · [Derived energy](out/alternatives.json)
4. **Sails and ships are faster for sending payloads.** Parkin’s PROPOSED IN LITERATURE 3.6 g sail gives **21.85 years** of cruise to a flyby. Heller and Hippke’s published design models approximately **95 years** to Alpha Cen A/B with light-pressure and gravity braking at an extreme sail mass-to-area ratio. The VARIANT ship example at 0.01c gives **437 years** of cruise for 10⁹ kg. It has **4.49 × 10²¹ J** of kinetic energy and needs at least **4.52 × 10²³ J** intercepted by an ideal reflecting sail during launch, **100.5×** its kinetic energy. Braking and real beam delivery are additional requirements. [Parkin Table 2](https://arxiv.org/pdf/1805.01306) · [Heller and Hippke abstract](https://arxiv.org/abs/1701.08803) · [Ship ledger](P_bounds/BOUNDS.md)

## Open questions and reproduction

- Does the simplest stable reflector model survive segment flexure, replacement, pointing changes and faults while preserving planetary sunlight?
- Can extraction deliver repeatable axial momentum at useful scale, and can gravity tugs close the feed and exhaust ledger without destabilizing traffic?
- Can a moving-target trajectory satisfy planetary, illumination, solar evolution and comet constraints through acceleration and braking?

From this directory run:

```sh
/workspace/dyson-swarm/research/novel/venv/bin/python alternatives.py
```

To reproduce the separate benchmark-history check without writing into the model’s directory, run:

```sh
PYTHONDONTWRITEBYTECODE=1 MPLCONFIGDIR="$PWD/out" OPENBLAS_NUM_THREADS=1 \
  ../novel/venv/bin/python - <<'PYTHON'
import json
import sys
import numpy as np

sys.path.insert(0, "../novel/B_planets")
import study as ll

with open("out/alternatives.json") as file:
    rows = json.load(file)["comparison_rows"]
case = next(row for row in rows if row["id"] == "DISC")["cases"]["central"]
duration = case["kinematics"]["brake_Myr"]
times = np.linspace(0, duration, 20001)
edges = [0, duration / 2, duration]
commands = case["a_m_s2"] * np.outer([1, -1], ll.direction(-42.59)) / ll.UNIT
for system, modes in ((ll.FREE, ll.FREE_MODES), (ll.ALTERNATE, ll.ALT_MODES)):
    delta = ll.pieces(times, edges, commands, system) - ll.free(times, modes)
    print(abs(delta[:, :8]).max())
PYTHON
```

The synthesis script imports no worker code and uses the checked-in worker JSON as source data. It writes the unified table, ranking figure and JSON using Pint for new calculations. The straight-line fixed-target comparison uses Δv=at, d=at²/2 and t_brake=2√(D/a). Finite-stock cases coast once their budget is consumed and split impulse between acceleration and braking. Constant-rate multi-Myr estimates are formal comparisons, especially for Caplan Eq. 7, whose initial mass-loss rate is ~3.18% of the Sun per Myr. The reported kinematics omit Galactic gravity and target motion. [Calculation details](out/alternatives.json) · [Source-access gaps](sources.md)

## Review response

- **R blockers 1–2.** Applied the flat-disc integral, separated capture from recoil, quantified the Earth shadow, and gated the reflectors on illumination, attitude and reversal. Recomputed the fixed-distance kinematics and ran the resulting history in the secular model. The source’s L/(3c) is retained as a loose bound because the exact integral at the stability boundary gives 0.269 L/c. Mission qualification requires a moving-target history.
- **R blocker 3 and RN blockers 1–2.** Retained numerical point-tug shutdown credit and removed integrated speed and fault credit. The local nozzle recoil, escaping plume, co-rotating torque, feed timescale and EM mass/power/field requirements are now explicit. Feed delivery remains unverified and the loss factor is illustrative.
- **RN blocker 3 and R TRIM major.** Added independent-emitter and ideal retroreflection budgets through final photon escape, plus the common 20% delivery loss, the history-specific residual allowance, the solar mass-loss effect and the unassisted Oort screen.
- **Deposition and wind major items.** AW, RF and BEAM are conditional deposition experiments, with useful mechanical power, open-field resonance and escaping recoil called out. WIND’s zero-net-inlet assumption and Hall-thruster analogy limits are explicit. Ion trim from rest at Jupiter’s cloud tops fails escape at the illustrative exhaust speed. [Actuator and wind details](N_new/NEW_DESIGNS.md)
- **Inventory major items.** OORT’s high run has a 73,900 AU force-balance saddle. The 2,340 AU figure in RN is inconsistent with √(GM/a) at the modeled OORT thrust. The cited population and belt-mass papers do not provide capture rates. Both inventories retain their separate finite-impulse crossing estimates and require demonstrated recoil transfer.
- **Other major items and numerical differences.** Documented fusion closure and throughput assumptions, shared-aperture and coupling constraints, and the cost of redundancy. At 3% lift the specified fusion ledger gives **5.26 × 10⁻¹² m/s²**, versus **5.39 × 10⁻¹²** in RN. The generator uses its original mass-defect-adjusted ash share, 0.67 nozzle efficiency and retained mass. Added Earth escape work, sail beam energy and the published stopped-sail comparison. RF attribution is corrected to Wang et al. and exact open-flux implementation novelty remains UNVERIFIED. [R](runs/R-last.md) · [RN](runs/RN-last.md)
