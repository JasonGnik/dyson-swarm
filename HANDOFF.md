# Jason King’s stellar engine · November 27 handoff

**November 27 decision. Case S v5 is the conditional engineering reference.** Opposed mirror facets on the solar rotation axis give 4.484 × 10¹⁷ N fresh and 4.372 × 10¹⁷ N aged. The two models leave 87.9% and 80.7% meridional steering reserve. Across the sampled Earth positions they need 0.85–3.45% direct-disk attenuation to match incident power. The 34.25° mission rim gives 46.61–47.21 Myr across a fixed 4.37 ly with ideal braking. The full stock is 5.987 × 10¹⁹ kg. Fifty-year structural life, five-year surface renewal, 99.9% panel recovery and 99.99% skin recovery are assumptions. At the assumed environmental loss the ten-million-year bill is 0.736 Mercury masses of ore. Deployment, service under load, surface loss and climate response remain open. [Engineering decision](design/review1127/ENG.md) · [Integrated review](design/CODEX_REVIEW_2026-11-27.md) · [Current gallery](design/cad/v4/README.md)

The reviewed suites record 87 PASS / 0 FAIL / 8 WARN / 18 KNOWN_LIMIT for the engine and 139 / 0 / 101 / 17 for the swarm. [Review for Jason](design/review1127/SUMMARY_FOR_JASON.md) · [Integration report](design/review1127/INT.md)

## Historical v3 neutral-vane reference

**Case S is the only engine credited with moving the Sun.** Its slotted north-ecliptic-pole cap uses sunlight directly. The selected design has a 75° rim, a radius of 0.688 AU and 2 mrad RMS surface slope. It gives 3.865 × 10¹⁷ N and 1.944 × 10⁻¹³ m/s². DS-10’s firm propulsion demand is **0 W**. R and R0 are retired. R_RF is research only. C is an ideal comparator with an open power budget. [Design reference](design/DESIGN.md) · [Case ledger](design/calcs/out/03_cases.json) · [Engine–swarm interface v3](design/v3_STATUS.md)

## Reproduced v3 results

| Work completed | Result and scope |
| --- | --- |
| Cap optics and Earth heat budget | The slope trade and two-face infrared calculation are complete. Graded loading is 1.83–2.04 g/m². The cap has 7.886 × 10¹⁹ kg of supported mass and peaks at 357.7 K. Earth receives 1.194× direct sunlight plus 0.032105 bare Suns of infrared. The L1 shade must block 18.97% of the disk. [Mirror and shade ledger](design/calcs/out/01_mirrors.json) |
| Mission and planets | Continuous polar thrust gives 0.0102, 1.023 and 102.3 ly at 1, 10 and 100 Myr. The separate 35.103° trace gives 54.3 Myr for 4.37 ly of fixed displacement with braking. All eight planets pass the thrust-only screens. Neptune binds in the sampled histories. Sampled belt objects at 30 and 50 AU stay bound. [Mission calculation](design/calcs/out/04_planets.json) · [Planet checks](design/sim/out/v3_checks.json) |
| Deployment and inventory calculations | Staged infill and removable ballast give static support at all 11 sampled stages. At 50 yr film life and 99.9% net recovery, first stock and replacements consume 0.505 Mercury masses of virgin ore in 10 Myr. Both inputs are **UNVERIFIED REQUIREMENTS**. The factory dates describe stock and checkout. [Ballast schedule](design/sim/out/statite_cap_v3.json) · [Build ledger](design/calcs/out/07_build.json) |
| Active-engine loop and interface | Thermal, laser, RF, magnetic, wave, catcher and tug studies earn zero mission thrust. The interface withdrew the propulsion-scale wave request. The optional southern-pass antenna experiment would need 177 kW of incident light when active. The selected DS-10 architecture has no remote transmitter. [Loop comparison](design/evals/results.md#engine-loop) · [Test-article interface](design/engine/alfven_antenna/out/engine_interface.json) |
| Station, traffic and CAD handoff | The dry-station trip logic and nominal split-band lane geometry have simulation results. Separate radiator platforms have a preliminary mass and heat budget. The design guide embeds the six engine diagrams and four existing CAD plates. The v4 gallery and current export readbacks are in [the release guide](design/cad/v4/README.md). The exports in `cad/v3/` still represent v2-era hardware. [Simulation guide](design/sim/SIM_EXPLAINED.md) · [CAD change list](design/v3/cad_changes.md) |

Before integration the engine suite recorded 81 PASS / 0 FAIL / 8 WARN / 17 KNOWN_LIMIT across 106 checks. [Baseline snapshot](design/review1127/baseline/engine_results.md) · [Current engine evaluation](design/evals/results.md) · [Current swarm evaluation](design/swarm/evals/results.md)

## Open work in V10 priority order

1. **B1 · Demonstrate deployment. BLOCKING OPEN.** Build and weigh an all-up segment against the 1.42564 g/m² dry ceiling. Test inserting it, transferring ballast, losing recycled illumination and safely recovering its slot. Include vanes, structure and controls in the mass. [Per-ring deployment schedule](design/sim/out/statite_cap_v3.json)
2. **B2 · Close Earth’s spectrum and shade operation.** The bolometric sizing includes both cap faces. Trace the operating shade through its orbit with spectral transmission, mutual shadows and radiation pressure. Check orbital modulation and climate response. [Earth budget](design/calcs/out/01_mirrors.json)
3. **B3 · Demonstrate the replacement cycle.** Qualify the 50 yr optical and mechanical life. Measure net usable material after collection and reprocessing against the 99.9% requirement. Close the energy, throughput and loss budgets. Zero recovery would cost 502.9 Mercury masses in the first 10 Myr. [Stock and recovery scenarios](design/calcs/out/07_build.json)
4. **M1 · Engineer the reversal.** The smaller mission rim has its own trace and grade. Model how to reverse thrust and retune the shade. A rendezvous solution also needs target motion and Galactic dynamics. [Mission-rim trace](design/calcs/out/alpha_cap_trace.json) · [Fixed-displacement benchmark](design/calcs/out/04_planets.json)
5. **M2 · Extend the v5 cap-gravity screen.** Include the distributed cap field in nonlinear planet integrations and account for solar recoil once. Bound the forced-minus-free trajectory and repeat across timesteps and epochs. The direct 3 Myr run gives Neptune 0.966× the secular estimate and Mercury 8.78×. [Planet checks](design/sim/out/v3_checks.json)
6. **M4 · Test a sustained wind and close the comparison.** Resolve the gas supply layer in a measured, open south-polar flux tube under GHz free-free heating. Compare signed escaping momentum with a matched unpowered tube. Charge C and the active trials for lift, terminal speed and delivery on a common sunlight budget. [Atmosphere study](design/engine/atmos/REPORT.md) · [Review](design/v3/runs/V10-last.md)
7. **M5 · Test faults outside the modeled envelopes.** Replay distinct and shared failures in a loaded station with inlet force, beam decay and radiator support. Test slot loss and failed-element containment at the deployed aperture size. The dry-station runs and the nominal lane geometry are the starting cases. [Station faults](design/sim/out/station_fault.json) · [Lane faults](design/sim/out/traffic_lanes.json)

The signed DS-10 interface revision and the four-setting slope comparison are complete. The remaining optical uncertainties include stellar redistribution, vane glint and in-flight control. The reviewed CAD release supersedes the original change request. Use the current calculations for dimensions and mass allowances. [V10 ranked review](design/v3/runs/V10-last.md) · [V11 fixes](design/v3/V11_STATUS.md) · [CAD handoff](design/v3/cad_changes.md)

## File map

| Start here | Use it for |
| --- | --- |
| [DESIGN.md](design/DESIGN.md) · [EXPLAINED.md](design/EXPLAINED.md) | Engineering reference and plain-language account. |
| [params.yaml](design/params.yaml) · [Calculation outputs](design/calcs/out/) | Adopted inputs, polar cap, mission rim, engine cases, planets, logistics, energy and replacement inventory. |
| [Simulation guide](design/sim/SIM_EXPLAINED.md) · [Simulation directory](design/sim/) · [Saved runs](design/sim/out/) | Current v3 results, module notes, assumptions and archived v2 comparisons. |
| [Engine studies](design/engine/) · [Diagram guide](design/engine/diagrams/README.md) | Mechanism reports, actuator and station budgets, tug ledger and labeled figures. |
| [Evaluation results](design/evals/results.md) · [V10 review](design/v3/runs/V10-last.md) | Saved totals, scope of each test and unresolved review findings. |
| [v3 decision log](design/v3_STATUS.md) · [V11 fixes](design/v3/V11_STATUS.md) · [V12 checkpoints](design/v3/V12_STATUS.md) | Revision history. The last interface section and final inventory decision supersede earlier values. |
| [CAD change list](design/v3/cad_changes.md) · [Existing CAD exports and renders](design/cad/v3/README.md) | Requested hardware changes and the legacy geometry they replace. |
| [DS-10 interface](design/swarm/architecture/out/engine_interface.json) · [Project research](research/RESEARCH.md) · [Archived v2 inputs](design/archive_v2/) | Swarm-side power boundary, underlying research and historical baselines. |

Jason prefers short, plain engineering explanations and saved evidence for each figure. Ask before creating a remote repository or pushing project work.
