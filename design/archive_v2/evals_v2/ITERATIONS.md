# Stellar-engine v2 evaluation loop

The compute-purpose v1 log is preserved in [archive_compute_v1/evals/ITERATIONS.md](../archive_compute_v1/evals/ITERATIONS.md).

| Step | PASS / FAIL / WARN / KNOWN_LIMIT | Reviewer blocking count | What changed |
| --- | --- | --- | --- |
| 0 · Initial suite (C) | 123 / 3 / 1 / 8 | — | Failed checks covered the lifting mirror temperature limit, factory doubling-time assumption label, and CAD deployment or commissioning timing. |
| fix1 | 126 / 0 / 1 / 8 | — | Set a provisional 473.15 K mirror limit with 45.84 K of margin at 0.4 AU. Labeled doubling time speculative and documented CAD deployment and commissioning timing as unresolved. |
| Speed-up integration (fast) | 133 / 0 / 1 / 10 | — | Integrated the fusion-powered helium magnetic-nozzle Case R as the fastest plausible candidate and R0 as the fallback. Added Earth eccentricity and thrust-direction checks. |
| [Review 1](review-v2-1.md) | 133 / 0 / 1 / 10 (incoming) | 2 | Flagged loosely bound body retention, including the Oort cloud, and inconsistent Case S hover and light recycling. Reported 12 MAJOR findings. |
| fix2 | 132 / 0 / 2 / 16 | — | Added retention analysis. The mission requires retention through 50 AU and plans for outer Oort losses. Recomputed Case S hardware with a consistent recycled-light balance at 0.559 AU and 2.18 g/m². Documented unresolved major findings as known limits. |
| [Review 2](review-v2-2.md) | 132 / 0 / 2 / 16 (incoming) | 0 | Reported nine remaining MAJOR findings and one MINOR finding on lunar cargo attribution in the research summary. |
| [Final eval](results.md) | 132 / 0 / 2 / 16 | — | Confirmed the post-fix2 totals. Warnings cover the assumed helium feed fraction and the historical Shkadov acceleration discrepancy and solar-wind comparison. |

The [Codex run directory](../runs/v2/) records A (parameters, calculations and notes), B (CAD), D (design and simulation documents), C (evaluation suite), fix1, fast, rev1, fix2 and rev2. Rev1 and rev2 were read-only Codex reviewer sessions. See the [status checkpoints](../runs/v2/STATUS.md) for run order.

## Remaining MAJOR findings and retirement criteria

1. **Mission-length material supply.** Model collection and recycling of retired mirrors over the full burn, with element-specific losses, factory and radiator attrition, and a virgin-feed inventory that covers makeup demand.
2. **Photospheric lift and capture.** Produce a radiance-conserving hotspot flux map and couple it to an outflow and magnetic capture model that predicts mass flux, composition and incident momentum at the separator.
3. **End-to-end momentum, energy and hover.** Reconcile local and asymptotic thrust in a common control volume including gravity, photon momentum, beam losses, return impact, energy deposition and solar reradiation. Verify hover control under transient disturbances.
4. **Fusion throughput and heat rejection.** Substantiate burn fraction, confinement, recirculating power and directed conversion. Validate a massed heat-transfer and independently supported radiator layout with view factors, stability and reaction forces. Budget realistic R0 return-jet efficiency.
5. **Flight mirror thermal and orbital behavior.** Qualify a massed laminate and actuator design, aged optical properties, deployment and lifetime. Propagate attitude, figure and orbital errors into hotspot delivery and planetary exposure from shadows, glints, infrared and plume, including cap formation control.
6. **Galactic trajectory, planetary response and residual thrust.** Save and test thrust and solar mass histories across startup, cutoff and coast. Run paired forced and unforced Galactic and planetary integrations, compare scalar and vector eccentricity, and test retention across orbital phases and elements. Validate accessible helium and irradiance with an evolving stellar model.
7. **Factory power and heat through commissioning.** Close time-dependent startup, receiver, power allocation and heat budgets, including separate replication and station costs. Couple manufacturing power and aperture availability to hotspot delivery.
8. **Replication and imports.** Supply a timed, element- and subsystem-level import manifest and demonstrate repeatable replication with measured throughput, failure rates and factory replacement.
9. **Lunar seed and Mercury transfer.** Give the lunar simulant and deployment pilot a manifest and measurable acceptance criteria. Solve local escape, solar electric propulsion and sail handoff from actual release states, with Mercury’s orbit, launch loads, parking and traffic throughput.

The [second review](review-v2-2.md) gives the evidence for each finding. The [known limits register](known_limits.yaml) tracks the engineering work that remains.

## Sim iteration (Nov 26, 2026, step 3)
Added 12 `Sim /` checks reading design/sim/out (see design/sim/SIM_EXPLAINED.md). Result: 135 PASS / 5 FAIL / 7 WARN / 17 KNOWN_LIMIT. The five FAILs are genuine sim findings against the design assumptions (hotspot concentration, lift efficiency, station throttle margin, R polar accelerate+brake on all planets, R toward Alpha Cen). Thresholds were not relaxed and params were not changed.
