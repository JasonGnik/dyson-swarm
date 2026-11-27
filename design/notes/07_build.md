# Build and film lifetime

**Design requirement — 50 years of service per static statite film (ASSUMPTION/UNVERIFIED).** The statites occupy fixed slots with no nominal orbital crossings, and peak film temperature in the re-trace is 382.31 K. This supports specifying a different qualification target from the v2 orbiting mirror's five-year life. Optical return, thermal properties and total segment loading must stay within the hover and control budget throughout service. Fifty-year space film durability remains **UNVERIFIED**. [Re-trace](../sim/out/statite_cap_v3.json) · [Build inputs](../params.yaml)

At 95% availability, the graded cap needs 1.05905 × 10²⁰ kg of deployed inventory. Tight ore supply yields 1.00 × 10¹¹ kg/s of finished product. Relaxed supply yields 3.00 × 10¹¹ kg/s. Dividing inventory by the finished output ceiling gives minimum lives of **33.56 and 11.19 years**. The earlier 43.00 and 14.33 years used the heavier cap mass. The 50-year requirement clears that earlier tight floor by 7.00 years and the revised tight floor by **16.44 years (49.0%)**. Tight-ore commissioning therefore closes in this production model if the film achieves the requirement. [Earlier film-life check](../sim/notes_v3_checks.md#brightening-and-film-throughput) · [Revised factory ledger](../calcs/out/07_build.json)

| Film life (yr) | Tight ore commissioning | Relaxed ore commissioning |
| ---: | ---: | ---: |
| 5 | Infeasible | Infeasible |
| 15 | Infeasible | 80.55 yr |
| 50 | 100.11 yr | 80.41 yr |
| 100 | 100.11 yr | 80.41 yr |

Times run from seed deployment through checkout. Production first supplies the shade's film-mass equivalent, then builds the cap inventory. The model counts panels produced in the most recent service-life window and allows five years for checkout while replacement continues. With no ore or import throughput ceilings, the cap alone takes 69.09 years for its first pass. At 50 years of film life the tight-ore case reaches the shade mass equivalent in 30.06 years and the working cap inventory in 95.11 years. Factory replication, recovery and deployment allowances are **UNVERIFIED**. [Commissioning schedules](../calcs/out/07_build.json)
