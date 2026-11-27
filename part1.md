# Dyson swarm design loop

**Recommendation.** Jason should write the circular-orbit propagator and headless Rust scorer, then call it from his existing Python agent loop. The first milestone is a reproducible win over equal-budget random search on a small swarm design problem.

## Rust stack

Latest stable crates.io versions and last default-branch commits checked **2026-11-26**. All linked repositories were unarchived. Activity labels reflect observed commits.

| Crate | Stable | Last commit / activity | Fit |
|---|---:|---|---|
| [rapier3d](https://github.com/dimforge/rapier) | 0.36.1 | 2026-10-10 · recent | Rigid-body contact and collision queries. Skip. |
| [bevy](https://github.com/bevyengine/bevy) | 0.20.1 | 2026-11-25 · recent | Optional local 3D viewer. |
| [nyx-space](https://github.com/nyx-space/nyx) | 2.6.0 | 2026-11-13 · recent | Higher-fidelity astrodynamics for later spot checks. |
| [hifitime](https://github.com/nyx-space/hifitime) | 4.3.2 | 2026-11-11 · recent | Epochs and time scales when real ephemerides enter. |
| [anise](https://github.com/nyx-space/anise) | 0.10.6 | 2026-11-25 · recent | Planetary ephemerides and frame transforms. |
| [sgp4](https://github.com/neuromorphicsystems/sgp4) | 2.4.0 | 2026-02-23 · quiet since release | Earth satellite element sets. Skip for heliocentric orbits. |
| [keplerian](https://github.com/Siderust/keplerian) | 0.5.1 | 2026-10-21 · recent | Reference for elliptical two-body propagation in v2. |

- Start with `θ(t) = θ₀ + √(μ☉/r³)t`, rotating each ring into its orbital plane. Add projected-disc shading and geometric conjunction checks. Add an integrator when testing perturbations on finalists. Collector–collector gravity and rigid-body contact dynamics can wait.

## Prior work and what’s distinctive

- Armstrong & Sandberg (2013), §4.2, model Mercury disassembly with a bootstrapping mining, processing and launch loop. Treat the decades-scale result as an assumption-dependent scenario. Wright (2020) models radiative coupling. Lacki (2025) studies debris cascades and perturbations. McInnes (2026) finds passive stability in specific idealized reflector configurations. [Armstrong & Sandberg](https://pdf.stafforini.com/armstrong-2013-eternity-six-hours.pdf), [Wright](https://arxiv.org/abs/2006.16734), [Lacki](https://arxiv.org/abs/2504.21151), [McInnes](https://eprints.gla.ac.uk/376769/2/376769.pdf)
- Two browser sims already cover GPU Kepler visualization (puri-adityakumar, last commit **2026-09-16**, recent) and numerical N-body visualization (Xaxis, **2026-02-03**, quiet). Dyson Swarm Initiative v9 already explores construction and logistics. *Dyson Sphere Program* (2021) is a factory and resource-management game reference. [GPU sim](https://github.com/puri-adityakumar/dyson-swarm-sim), [N-body sim](https://github.com/Xaxis/dyson-swarm-sim), [Initiative v9](https://www.dyson-lab.com/simulations/v9/index.html?view=simulator), [Game](https://store.steampowered.com/app/1366540/Dyson_Sphere_Program/)
- Jason’s contribution would be the versioned optimization benchmark, with an LLM proposing layouts and schedules, a deterministic verifier scoring them, and measured gains against conventional search. Research novelty is unverified.

## Scorer and evaluation

- Python runs `swarm-score --scenario <id>` with one JSON design on stdin. Each ring specifies count, collector area, radius, inclination, node, phase and deployment batches. Return one JSON result with validity, score, metric breakdown and scorer/scenario versions. Python owns the call budget and best-design log. Rust owns the scenario, units, seeds and weights.
- Compute intercepted fraction `f` from the union of Sun-centered angular footprints and report intercepted power as `f × L☉`. In the point-Sun approximation, an isolated small Sun-facing collector contributes `A/(4πr²)`. Union coverage counts each ray once. For valid designs, start with `S = 100·[0.70(f̄/f_ref) − 0.15C − 0.05D − 0.05(M/M_cap) − 0.05(T/T_cap)]`. Here `f̄` is post-build mean coverage over a fixed scenario window, averaged across scenario replicates. Set `f_ref` to the fixed unshaded upper bound from mass cap, minimum areal density and minimum radius. `C` is the fraction of replicates with at least one clearance breach, `D` the fraction where any collector deviates radially by over 1% from its nominal trajectory under modeled perturbations, `M` the total charged Mercury feedstock, and `T` the completion time. Shading already reduces coverage. Treat the weights as starting preferences.
- Reject infeasible designs before ranking. Enforce finite bounded inputs, minimum radius, material accounting with yield, cumulative manufacturing and transport capacity, and mass and time caps. Keep the agent’s sole tool to design evaluation, with a timeout and no scorer edits or scenario overrides.
- Compare evenly spaced rings, seeded random layouts and simple hill climbing at equal call budgets. Use common fixed training seeds and score frozen finalists offline with hidden phase/placement jitters, tighter time resolution, longer horizons and v3 perturbations when available. Test isolated power, exact shadow overlap, and close approaches between samples. Recheck finalists with shifted sampling and adaptive closest approach. Keep score components and report sensitivity to weights.

## Build order and limits

- **Weekend v1.** Fix count, area and mass for 24 collectors across two circular coplanar rings in 3D. Search ring radii and the split of evenly spaced collectors between rings. Use relative phase as a sampling-invariance check. Use the point-Sun model and apparent-disc union, time-average over one full synodic period (bound the radius grid and exclude nearly equal radii). Reject overlapping neighbors on each ring and enforce radial clearance between rings. Rank on coverage alone. Run a fixed fixture, seeded random search and the Python agent through the same CLI.
- **v2.** Add inclinations, clearance under insertion errors, and Mercury feedstock and batch schedules with fixed yield and throughput. Use the full score with the drift weight disabled until v3. Add elliptical orbits only if they serve a benchmark. Optionally export best validated `f̄` and scenario metadata to Kardashev Clock as modeled solar capture.
- **v3.** Recheck finalists with finite-Sun penumbra, planetary perturbations, radiation pressure and station-keeping assumptions. Use ring or population models for scale and validate them against explicit collectors on small cases.
- **Risks.** Pair checks grow quadratically. Point-Sun shadows and discrete samples can reorder winners. Analytic circular trajectories imply bounded radii by construction, so v1 gives no evidence of long-term stability. Mercury yield, transfer energy, waste heat and industrial throughput dominate feasibility. A toy score or modeled capture fraction cannot date civilization’s progress, and the LLM may lose to hill climbing.
