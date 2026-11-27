The calculation rebuild and eval suite passed with **132 PASS / 0 FAIL / 2 WARN / 16 KNOWN_LIMIT**. [Evaluation results](/workspace/dyson-swarm/design/evals/results.md)

| Case | Initial acceleration (m/s²) | Initial saddle (AU) | Last bound / first lost sample (AU) | 1 Myr shift (ly) | 10 Myr shift (ly) |
|---|---:|---:|---:|---:|---:|
| R | 4.5173e-11 | 11,458 | 2,000 / 5,000 | 2.3770 | 237.20 |
| R0 | 1.0002e-11 | 24,350 | 10,000 / 20,000 | 0.52631 | 52.535 |
| S hardware | 2.2475e-13 | 162,437 | 100,000 / none sampled | 0.011829 | 1.1829 |
| C comparator | 1.2102e-9 | 2,214 | 50 / 2,000 | 62.195 | 3,457.41 |

**Retention.** The mission requires the planets and Kuiper belt through 50 AU to remain bound. Primary R retained both the 30 and 50 AU test orbits and lost five of the six sampled Oort-cloud radii. At one-tenth thrust over 10 Myr, R retained the 10,000 AU sample and lost the 20,000 AU sample. These are circular test-particle results. The table’s shifts come from the separate straight-line projections. [Design and retention model](/workspace/dyson-swarm/design/DESIGN.md)

**Case S.** The recycled-light hardware model balances radial photon pressure and solar gravity at **0.55916 AU**, **2.18275 g/m²**, and **400 K**, with a **75°** rim and **7.42°** of modeled sightline clearance. That solution produces **4.46888e17 N**. Ideal Bădescu–Cathcart Eq. 34 remains a separate **4.73201e17 N** upper bound. Finite-disk optical performance and active control remain open. [Mirror calculation](/workspace/dyson-swarm/design/calcs/out/01_mirrors.json) · [Bădescu–Cathcart](https://www.dynamical-systems.org/zwicky/stellarengines.pdf)

The lunar seed takes **one flight at the advertised 100 t maximum** and **two at the assumed 75 t usable allowance**. The update also quantifies the Mercury sail handoff, reports both R0 lift-efficiency denominators, and adds supply-capped commissioning scenarios. Open engineering items have explicit retirement criteria. [SpaceX lunar cargo target](https://new.spacex.com/humanspaceflight/moon) · [Known limits](/workspace/dyson-swarm/design/evals/known_limits.yaml)

**Research edit for the lead.** In `research/RESEARCH.md`, use the prefactor \(L/(4\pi c)\) for the open-hemisphere integral over solid angle. It yields \(L/(4c)\), preserving the ideal parabolic result \(3L/(4c)\). Keep that result distinct from Caplan’s published \(2L/(3c)\). [Caplan, §2](https://doi.org/10.1016/j.actaastro.2019.08.027)