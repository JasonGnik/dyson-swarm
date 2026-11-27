# Stellar-engine evaluation rubric

| Status | Meaning |
| --- | --- |
| PASS | The value, constraint, evidence signal or artifact satisfies the check. |
| FAIL | A required claim, constraint, field, evidence signal or artifact failed verification. Any failure makes the command exit nonzero. |
| WARN | A historical estimate, broad engineering comparator or candidate hard-coded literal merits review. |
| KNOWN_LIMIT | An explicitly scoped modeling gap documented with a reason and a retirement criterion. |

## Numerical acceptance

- Compare magnitudes in compatible Pint units at a relative tolerance of `2e-7`. An expected zero requires zero. Physical upper bounds receive the same relative allowance.
- Compare direct interfaces at `1e-12` relative. Independently derived planetary escape speeds allow 0.3% rounding. Reject a claimed hover return speed within 1% of Caplan’s quoted value. Literature intervals are inclusive and have per-row severity.
- Independently integrate each active trajectory through the earlier of its horizon and the smaller exhaust cap. The displacement integral includes the coast and uses a straight line that ignores the Galactic potential. Passive kinematics use constant acceleration.
- Test lift and jet energy closure and station recoil for R, C_corrected and each lifting-efficiency sensitivity. Treat C as an explicitly unclosed published comparison. The energy-payback screen compares each lifetime credit to the full per-kg mirror build energy.
- Parse every tagged numeric quantity. CAD scalars with units encoded in their keys are checked at their mapped interfaces. The AST literal scan searches executable code for distinctive parameter values and parameter-shaped assignments. Review warnings and complex expressions manually.
- Rebuild in an empty scratch tree and compare parsed JSONs exactly. Require a valid STEP header, a valid PNG header and watertight, consistently wound STL triangles for each model. CAD timestamps and tessellation bytes can vary.

## Documentation evidence

Each numbered DESIGN.md subsystem and each mapped note must contain all seven evidence signals. Automated matching checks evidence presence. The human reviewer checks its adequacy and traceability.

| Signal | Evidence |
| --- | --- |
| WHAT | Hardware, system role or modeled process. |
| HOW BIG | Physical scale, mass, geometry or scope. |
| HOW MUCH | Energy, force, cost, throughput or another numerical performance budget. |
| HOW LONG | Duration, lifetime, orbit, response interval or explicit timing gap. |
| WHAT COULD BREAK | A concrete limitation, dependency or failure mode. |
| Sources | A linked external technical source alongside internal calculation traceability where applicable. |
| Assumptions | An explicit model assumption, idealization or unverified input. |

## Physics simulation screening

The Sim checks read the six production snapshots mapped in `keys.yaml` and run the analytic pytest suite. Missing snapshots fail the affected checks. Light delivery fails below 0.5× design watts, warns from 0.5× to below 1×, and passes at or above 1×. Photospheric lift fails below half the design efficiency. Nominal mirror beta, period and hover acceleration use a relative tolerance of 10⁻⁶. Hover also requires recovery from the one-hour outage. Swarm rates over one close pass per mirror-year and attached-radiator return requirements are warnings.

The R polar Earth scalar excursion must stay below 0.01, and a ratio over two times the analytic screen triggers a warning. The polar step checks the secular eight-planet maximum and the full-burn N-body Neptune cross-check against 0.01. The polar accelerate–brake and Alpha Cen screens also use 0.01. The Oort shower is recorded as a consequence warning.
