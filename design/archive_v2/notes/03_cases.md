# Cases, finite fuel and displacement

| Case | Initial acceleration (m/s²) | 1 Myr displacement (ly) | 10 Myr displacement (ly) |
| --- | ---: | ---: | ---: |
| S, hardware cap | 2.25e-13 | 0.01183 | 1.183 |
| S, ideal Eq. 34 upper bound | 2.38e-13 | 0.0125 | 1.25 |
| R, baseline | 4.52e-11 | 2.38 | 237 |
| R0, baseline | 1.00e-11 | 0.526 | 52.5 |
| C, fixed-speed all-stream comparator | 1.21e-9 | 62.2 | 3,457 |
| C corrected | 2.30e-10 | 12.1 | 1,158 |
| R, ideal delivery and lift | 1.18e-10 | 6.21 | 618 |
| R0, ideal delivery and lift | 2.30e-11 | 1.21 | 121 |

The S hardware row uses the reflected-light field that also sets hover loading and temperature. The ideal row is the perfect-recycling upper bound at the same rim. The active station budgets are conditional. C has an open station and jet budget, and fails the Earth screen. The corrected variant uses the R0 jet balance at ideal full interception. At ideal lift and delivery, R reproduces the study’s 1.314× throughput gain and 3.903× specific momentum gain relative to R0.

The integration follows changing luminosity and surface binding as solar mass falls and assumes constant return cost per kg. At the fuel cutoff the engine stops burning and coasts. The cap assumes access to the helium inventory required for the active cases. The output gives fuel budget, hardware mass, burn time, velocity and displacement. Straight-line projections ignore Galactic gravity. Long burns can violate the Earth screen before reaching the fuel cutoff.

[Case output](../calcs/out/03_cases.json) · [Earth screen](04_planets.md) · [Speed-up study](../../research/speedup/SPEEDUP.md) · [Bădescu–Cathcart](https://www.dynamical-systems.org/zwicky/stellarengines.pdf) · [Caplan](https://doi.org/10.1016/j.actaastro.2019.08.027)
