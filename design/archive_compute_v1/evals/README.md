# Dyson swarm evaluations

Run from the design directory.

```sh
.venv-dyson/bin/python evals/run_evals.py
```

The terminal table, [results.md](results.md), and [results.json](results.json) report the same checks. Any FAIL returns exit status 1. WARN is advisory. KNOWN_LIMIT records a finite violation of a listed upper bound for the exact scenario and documented ratio interval, with its numeric reason in [known_limits.yaml](known_limits.yaml). Missing required data produces a FAIL with the expected field or artifact.

| Area | What the checks do |
| --- | --- |
| Physics | Recompute solar flux, orbital periods, statite support, thermal equilibrium, radiator area, power ceilings, diffraction, pupil exitance and irradiance, ring clearance and capacity, escape and transfer speeds, launch energy, surface-only Mercury power limits, and Mercury orbital bootstrap power and heat budgets. |
| Mass and schedule | Recompute count × unit mass, elemental demand versus recoverable feed, payload boundaries and factory production with replication, imports and collector retirements. |
| Units | Parse each unit-bearing quantity recursively. Physics and interface checks convert key fields to their expected dimensions. Documented raw scalars use the units expected by the check. |
| Interfaces | Compare exported quantities with the corresponding baseline, phase or comparison setting. Scan named Python assignments for literals that match baseline values. |
| Literature | Apply the bands in [literature_bounds.yaml](literature_bounds.yaml) and use curl GET to check source reachability. Network failures are WARN. |
| Reproducibility | Run `make all` in a clean temporary copy, falling back to `calcs/run_all.py` when Makefile or make is unavailable. Compare parsed JSON exactly and require regenerated STEP, STL and render files. The build times out after 180 seconds. |
| CAD | Check artifact contents and load STL geometry through trimesh. Open seams or inconsistent winding are WARN. |
| Completeness | Score each numbered note and each configured subsystem section in DESIGN.md against [rubric.md](rubric.md). |

Physics comparisons use relative tolerance 1e-6 and absolute tolerance 1e-9 in the stated comparison unit. Interfaces use relative tolerance 1e-9. The Airy first-null comparison uses 5e-4 relative tolerance for the rounded coefficient 2.44. The check table applies the design models as stated. Use the independent review to challenge those models.

Adjust [keys.yaml](keys.yaml) when quantities move. General aliases are tried as exact paths, then as unique normalized leaf names anywhere in the selected output. Repeated leaves need explicit paths. Interface lists use explicit paths to preserve scenario context. Use ` | ` within one item for alternative paths. Equations that use scenario-specific fields name them in MISSING messages. If their meaning changes, update the equation and path together.
