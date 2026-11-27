# Stellar engine calculation

Distances are straight-line displacements. Trip columns give elapsed time, peak speed and solar mass consumed. Braking ends at rest.

| Tier | Grade | Initial a (m/s²) | × baseline | ly at 1 / 10 Myr | 4.37 ly, accelerate only | 4.37 ly, accelerate and brake |
|---|---|---:|---:|---:|---|---|
| Baseline | D | 2.302e-11 | 1 | 1.21 / 121 | 1.9 Myr, 1.38 km/s, 0.00115 M☉ | 2.69 Myr, 0.975 km/s, 0.00162 M☉ |
| Fastest plausible | D | 1.181e-10 | 5.13 | 6.21 / 618 | 0.839 Myr, 3.12 km/s, 0.000667 M☉ | 1.19 Myr, 2.21 km/s, 0.000943 M☉ |
| Stretch | E | 1.586e-09 | 68.9 | 83.3 / 8.15e+03 | 0.229 Myr, 11.4 km/s, 0.000728 M☉ | 0.324 Myr, 8.09 km/s, 0.00103 M☉ |
| Fastest physically allowed in the model | E | 3.175e-08 | 1.38e+03 | 1.63e+03 / 9.07e+04 (10 Myr includes coasting) | 0.0512 Myr, 51.2 km/s, 0.00163 M☉ | 0.0724 Myr, 36.2 km/s, 0.0023 M☉ |

Caplan Eq. 7 at 10% gives 1.21e-10 m/s² with all lifted gas escaping. If no fusion reactor ever works, the grade-C polar outflow gives 0.135× baseline thrust.

He nozzle efficiency to both jets versus baseline thrust¹ — 5% → 2.29×, 10% → 3.24×, 25% → 5.13×, 50% → 7.25×.

¹ The selected grade-D case uses 25% combined efficiency and 10% capture. The stretch burns hydrogen as well and retains solar lifting. The model maximum recycles fusion power into lift and is capped at one solar luminosity of lift work. The 0.1 M☉ budget ends the long burn. A stricter polar eccentricity screen would cap the 4.37 ly braking case near 1.28e-08 m/s².

## Earth eccentricity screens

Pass means Δe < 0.01. The intermediate verdict meets Δe < 0.05 only. The g₃ envelope is a linear one-mode sensitivity calculation.

| Tier and burn | Myr | Polar Δe | Alpha Cen Δe, no precession | Alpha Cen Δe, g₃ envelope |
|---|---:|---:|---:|---:|
| Baseline, 1 Myr | 1 | 1.12e-05 (pass) | 0.0269 (0.05 only) | 0.00064 (pass) |
| Baseline, 10 Myr | 10 | 0.0011 (pass) | 0.263 (fail) | 0.000644 (pass) |
| Baseline, accelerate only | 1.9 | 4.03e-05 (pass) | 0.0511 (fail) | 0.000641 (pass) |
| Baseline, accelerate and brake | 2.69 | 2.01e-05 (pass) | 0.0362 (0.05 only) | 0.00128 (pass) |
| Fastest plausible, 1 Myr | 1 | 0.000293 (pass) | 0.138 (fail) | 0.00328 (pass) |
| Fastest plausible, 10 Myr | 10 | 0.0167 (0.05 only) | 0.753 (fail) | 0.00331 (pass) |
| Fastest plausible, accelerate only | 0.839 | 0.000206 (pass) | 0.116 (fail) | 0.00328 (pass) |
| Fastest plausible, accelerate and brake | 1.19 | 0.000103 (pass) | 0.0818 (fail) | 0.00657 (pass) |
| Stretch, 1 Myr | 1 | 0.0167 (0.05 only) | 0.753 (fail) | 0.0442 (0.05 only) |
| Stretch, 10 Myr | 10 | 0.0167 (0.05 only) | 0.753 (fail) | 0.0455 (0.05 only) |
| Stretch, accelerate only | 0.229 | 0.0027 (pass) | 0.404 (fail) | 0.0441 (0.05 only) |
| Stretch, accelerate and brake | 0.324 | 0.00137 (pass) | 0.293 (fail) | 0.0882 (fail) |
| Fastest physically allowed in the model, 1 Myr | 1 | 0.0167 (0.05 only) | 0.753 (fail) | 0.91 (fail) |
| Fastest physically allowed in the model, 10 Myr | 3.74 | 0.0167 (0.05 only) | 0.753 (fail) | 0.98 (fail) |
| Fastest physically allowed in the model, accelerate only | 0.0512 | 0.0167 (0.05 only) | 0.753 (fail) | 0.884 (fail) |
| Fastest physically allowed in the model, accelerate and brake | 0.0724 | 0.0167 (0.05 only) | 0.753 (fail) | 1.77 (fail) |

Constant, unreversed acceleration boundaries in m/s² for Δe = 0.01 / 0.05. A dash marks no crossing in the averaged model. Pure polar forcing has zero direct drive in the linear g₃ model. Use the undamped polar column to retain the finite-e response.

| Constant step | Myr on | Plane, no precession | Polar, no precession | Alpha Cen, no precession | Plane, g₃ | Alpha Cen, g₃ |
|---|---:|---:|---:|---:|---:|---:|
| 1 Myr | 1 | 6.29e-12 / 3.15e-11 | 7.29e-10 / — | 8.55e-12 / 4.27e-11 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Baseline, 10 Myr | 10 | 6.29e-13 / 3.15e-12 | 7.29e-11 / — | 8.55e-13 / 4.27e-12 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Baseline, accelerate only | 1.9 | 3.31e-12 / 1.66e-11 | 3.84e-10 / — | 4.5e-12 / 2.25e-11 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Baseline, accelerate and brake | 2.69 | 2.34e-12 / 1.17e-11 | 2.71e-10 / — | 3.18e-12 / 1.59e-11 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Fastest plausible, 10 Myr | 10 | 6.29e-13 / 3.15e-12 | 7.29e-11 / — | 8.55e-13 / 4.27e-12 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Fastest plausible, accelerate only | 0.839 | 7.5e-12 / 3.75e-11 | 8.69e-10 / — | 1.02e-11 / 5.1e-11 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Fastest plausible, accelerate and brake | 1.19 | 5.3e-12 / 2.65e-11 | 6.14e-10 / — | 7.2e-12 / 3.6e-11 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Stretch, 10 Myr | 10 | 6.29e-13 / 3.15e-12 | 7.29e-11 / — | 8.55e-13 / 4.27e-12 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Stretch, accelerate only | 0.229 | 2.75e-11 / 1.37e-10 | 3.18e-09 / — | 3.73e-11 / 1.87e-10 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Stretch, accelerate and brake | 0.324 | 1.94e-11 / 9.72e-11 | 2.25e-09 / — | 2.64e-11 / 1.32e-10 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Fastest physically allowed in the model, 10 Myr | 3.74 | 1.68e-12 / 8.41e-12 | 1.95e-10 / — | 2.28e-12 / 1.14e-11 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Fastest physically allowed in the model, accelerate only | 0.0512 | 1.23e-10 / 6.15e-10 | 1.42e-08 / — | 1.67e-10 / 8.35e-10 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |
| Fastest physically allowed in the model, accelerate and brake | 0.0724 | 8.69e-11 / 4.35e-10 | 1.01e-08 / — | 1.18e-10 / 5.9e-10 | 2.65e-10 / 1.32e-09 | 3.6e-10 / 1.8e-09 |

## All modeled cases

Straight-line displacement from rest relative to the unforced Sun. Galactic gravity ignored. Variable stellar mass and sunlight are used. The engine coasts after the 0.1 solar-mass cap. The unthrottled, fixed-initial-acceleration comparisons are in JSON.

P = polar planet-bound proxy passed. E = polar Δe<0.01. F = 95% direct-flux proxy. Tilted-target limits and stricter details are in JSON. Final speed in the braking column is zero.

| Case | Grade | Initial a (m/s²) | × corrected / headline | Horizon | Distance (ly) | Time (Myr) | Final or peak km/s | Solar masses lost | Screen |
|---|---|---:|---:|---|---:|---:|---:|---:|---|
| Corrected He baseline, 10% | D | 2.302e-11 | 1 / 0.19 | 1 Myr | 1.211 | 1 | 0.726 | 0.0006053 | PEF |
| Corrected He baseline, 10% | D | 2.302e-11 | 1 / 0.19 | 10 Myr | 120.6 | 10 | 7.214 | 0.005998 | PEF |
| Corrected He baseline, 10% | D | 2.302e-11 | 1 / 0.19 | accelerate only | 4.37 | 1.9 | 1.379 | 0.001149 | PEF |
| Corrected He baseline, 10% | D | 2.302e-11 | 1 / 0.19 | accelerate and brake | 4.37 | 2.688 | 0.9747 | 0.001624 | PEF |
| Eq. 7 all exhaust, 10% | D | 1.21e-10 | 5.26 / 1 | 1 Myr | 6.354 | 1 | 3.805 | 0.003168 | PEF |
| Eq. 7 all exhaust, 10% | D | 1.21e-10 | 5.26 / 1 | 10 Myr | 622 | 10 | 36.86 | 0.03027 | P |
| Eq. 7 all exhaust, 10% | D | 1.21e-10 | 5.26 / 1 | accelerate only | 4.37 | 0.8291 | 3.157 | 0.002629 | PEF |
| Eq. 7 all exhaust, 10% | D | 1.21e-10 | 5.26 / 1 | accelerate and brake | 4.37 | 1.174 | 2.232 | 0.003716 | PEF |
| Eq. 7 all exhaust, 100% | D | 1.21e-09 | 52.6 / 10 | 1 Myr | 62.2 | 1 | 36.86 | 0.03027 | P |
| Eq. 7 all exhaust, 100% | D | 1.21e-09 | 52.6 / 10 | 10 Myr | 3457 | 10 | 126.3 | 0.1 | P, capped |
| Eq. 7 all exhaust, 100% | D | 1.21e-09 | 52.6 / 10 | accelerate only | 4.37 | 0.2628 | 9.94 | 0.008255 | PEF |
| Eq. 7 all exhaust, 100% | D | 1.21e-09 | 52.6 / 10 | accelerate and brake | 4.37 | 0.3729 | 7.026 | 0.01165 | PE |
| Corrected He, 100% | D | 2.302e-10 | 10 / 1.9 | 1 Myr | 12.06 | 1 | 7.214 | 0.005998 | PEF |
| Corrected He, 100% | D | 2.302e-10 | 10 / 1.9 | 10 Myr | 1158 | 10 | 67.93 | 0.05507 | P |
| Corrected He, 100% | D | 2.302e-10 | 10 / 1.9 | accelerate only | 4.37 | 0.6014 | 4.351 | 0.003622 | PEF |
| Corrected He, 100% | D | 2.302e-10 | 10 / 1.9 | accelerate and brake | 4.37 | 0.8518 | 3.076 | 0.005117 | PEF |
| 10% lift efficiency, corrected He | D | 2.933e-12 | 0.127 / 0.0242 | 1 Myr | 0.1544 | 1 | 0.09256 | 7.719e-05 | PEF |
| 10% lift efficiency, corrected He | D | 2.933e-12 | 0.127 / 0.0242 | 10 Myr | 15.43 | 10 | 0.9249 | 0.000771 | PEF |
| 10% lift efficiency, corrected He | D | 2.933e-12 | 0.127 / 0.0242 | accelerate only | 4.37 | 5.321 | 0.4923 | 0.0004105 | PEF |
| 10% lift efficiency, corrected He | D | 2.933e-12 | 0.127 / 0.0242 | accelerate and brake | 4.37 | 7.526 | 0.3481 | 0.0005804 | PEF |
| Fusion pays for return | D | 3.025e-11 | 1.31 / 0.25 | 1 Myr | 1.591 | 1 | 0.9539 | 0.0007952 | PEF |
| Fusion pays for return | D | 3.025e-11 | 1.31 / 0.25 | 10 Myr | 158.3 | 10 | 9.461 | 0.007859 | PEF |
| Fusion pays for return | D | 3.025e-11 | 1.31 / 0.25 | accelerate only | 4.37 | 1.657 | 1.58 | 0.001317 | PEF |
| Fusion pays for return | D | 3.025e-11 | 1.31 / 0.25 | accelerate and brake | 4.37 | 2.345 | 1.117 | 0.001862 | PEF |
| He nozzle and fusion return | D | 1.181e-10 | 5.13 / 0.976 | 1 Myr | 6.212 | 1 | 3.723 | 0.0007952 | PEF |
| He nozzle and fusion return | D | 1.181e-10 | 5.13 / 0.976 | 10 Myr | 617.8 | 10 | 36.93 | 0.007859 | PF |
| He nozzle and fusion return | D | 1.181e-10 | 5.13 / 0.976 | accelerate only | 4.37 | 0.8387 | 3.123 | 0.000667 | PEF |
| He nozzle and fusion return | D | 1.181e-10 | 5.13 / 0.976 | accelerate and brake | 4.37 | 1.186 | 2.208 | 0.0009432 | PEF |
| He feedback, 1% net recycling | E | 1.227e-10 | 5.33 / 1.01 | 1 Myr | 6.444 | 1 | 3.859 | 0.003213 | PEF |
| He feedback, 1% net recycling | E | 1.227e-10 | 5.33 / 1.01 | 10 Myr | 630.6 | 10 | 37.36 | 0.03068 | P |
| He feedback, 1% net recycling | E | 1.227e-10 | 5.33 / 1.01 | accelerate only | 4.37 | 0.8233 | 3.179 | 0.002648 | PEF |
| He feedback, 1% net recycling | E | 1.227e-10 | 5.33 / 1.01 | accelerate and brake | 4.37 | 1.166 | 2.248 | 0.003742 | PEF |
| H+He nozzle, sunlight lifts | E | 1.586e-09 | 68.9 / 13.1 | 1 Myr | 83.28 | 1 | 49.87 | 0.003168 | PF |
| H+He nozzle, sunlight lifts | E | 1.586e-09 | 68.9 / 13.1 | 10 Myr | 8152 | 10 | 483.1 | 0.03027 | P |
| H+He nozzle, sunlight lifts | E | 1.586e-09 | 68.9 / 13.1 | accelerate only | 4.37 | 0.2289 | 11.45 | 0.000728 | PEF |
| H+He nozzle, sunlight lifts | E | 1.586e-09 | 68.9 / 13.1 | accelerate and brake | 4.37 | 0.3238 | 8.093 | 0.001029 | PEF |
| No-fusion polar outflow | C | 3.117e-12 | 0.135 / 0.0258 | 1 Myr | 0.164 | 1 | 0.09834 | 0.0001592 | PEF |
| No-fusion polar outflow | C | 3.117e-12 | 0.135 / 0.0258 | 10 Myr | 16.38 | 10 | 0.9817 | 0.001588 | PEF |
| No-fusion polar outflow | C | 3.117e-12 | 0.135 / 0.0258 | accelerate only | 4.37 | 5.163 | 0.5073 | 0.000821 | PEF |
| No-fusion polar outflow | C | 3.117e-12 | 0.135 / 0.0258 | accelerate and brake | 4.37 | 7.304 | 0.3587 | 0.001161 | PEF |
| Solar outflow, ideal C-family ceiling | C* | 3.117e-11 | 1.35 / 0.258 | 1 Myr | 1.638 | 1 | 0.9817 | 0.001588 | PEF |
| Solar outflow, ideal C-family ceiling | C* | 3.117e-11 | 1.35 / 0.258 | 10 Myr | 162 | 10 | 9.652 | 0.01552 | PE |
| Solar outflow, ideal C-family ceiling | C* | 3.117e-11 | 1.35 / 0.258 | accelerate only | 4.37 | 1.634 | 1.602 | 0.002591 | PEF |
| Solar outflow, ideal C-family ceiling | C* | 3.117e-11 | 1.35 / 0.258 | accelerate and brake | 4.37 | 2.313 | 1.133 | 0.003661 | PEF |
| Fastest physical in model (polar) | E | 3.175e-08 | 1.38e+03 / 262 | 1 Myr | 1632 | 1 | 967 | 0.03027 | P |
| Fastest physical in model (polar) | E | 3.175e-08 | 1.38e+03 / 262 | 10 Myr | 9.071e+04 | 10 | 3315 | 0.1 | P, capped |
| Fastest physical in model (polar) | E | 3.175e-08 | 1.38e+03 / 262 | accelerate only | 4.37 | 0.05117 | 51.17 | 0.001625 | PF |
| Fastest physical in model (polar) | E | 3.175e-08 | 1.38e+03 / 262 | accelerate and brake | 4.37 | 0.07241 | 36.18 | 0.002298 | PF |
| Full burn, 10 KH mass-loss margin | E | 3.175e-09 | 138 / 26.2 | 1 Myr | 166.7 | 1 | 99.83 | 0.003168 | PF |
| Full burn, 10 KH mass-loss margin | E | 3.175e-09 | 138 / 26.2 | 10 Myr | 1.632e+04 | 10 | 967 | 0.03027 | P |
| Full burn, 10 KH mass-loss margin | E | 3.175e-09 | 138 / 26.2 | accelerate only | 4.37 | 0.1617 | 16.2 | 0.0005147 | PEF |
| Full burn, 10 KH mass-loss margin | E | 3.175e-09 | 138 / 26.2 | accelerate and brake | 4.37 | 0.2288 | 11.45 | 0.0007278 | PEF |
| Shkadov, hemispherical cap | B | 1.605e-13 | 0.00697 / 0.00133 | 1 Myr | 0.00845 | 1 | 0.005066 | 0 | PEF |
| Shkadov, hemispherical cap | B | 1.605e-13 | 0.00697 / 0.00133 | 10 Myr | 0.845 | 10 | 0.05066 | 0 | PEF |
| Shkadov, hemispherical cap | B | 1.605e-13 | 0.00697 / 0.00133 | accelerate only | 4.37 | 22.74 | 0.1152 | 0 | PEF |
| Shkadov, hemispherical cap | B | 1.605e-13 | 0.00697 / 0.00133 | accelerate and brake | 4.37 | 32.16 | 0.08147 | 0 | PEF |
| Corrected He plus separate Shkadov | D | 2.318e-11 | 1.01 / 0.192 | 1 Myr | 1.22 | 1 | 0.7311 | 0.0006053 | PEF |
| Corrected He plus separate Shkadov | D | 2.318e-11 | 1.01 / 0.192 | 10 Myr | 121.4 | 10 | 7.265 | 0.005998 | PEF |
| Corrected He plus separate Shkadov | D | 2.318e-11 | 1.01 / 0.192 | accelerate only | 4.37 | 1.893 | 1.383 | 0.001145 | PEF |
| Corrected He plus separate Shkadov | D | 2.318e-11 | 1.01 / 0.192 | accelerate and brake | 4.37 | 2.679 | 0.9781 | 0.001619 | PEF |
| Ideal outgoing photon beam, 10% | C | 6.422e-14 | 0.00279 / 0.000531 | 1 Myr | 0.00338 | 1 | 0.002027 | 0 | PEF |
| Ideal outgoing photon beam, 10% | C | 6.422e-14 | 0.00279 / 0.000531 | 10 Myr | 0.338 | 10 | 0.02027 | 0 | PEF |
| Ideal outgoing photon beam, 10% | C | 6.422e-14 | 0.00279 / 0.000531 | accelerate only | 4.37 | 35.96 | 0.07287 | 0 | PEF |
| Ideal outgoing photon beam, 10% | C | 6.422e-14 | 0.00279 / 0.000531 | accelerate and brake | 4.37 | 50.85 | 0.05153 | 0 | PEF |
| Antimatter photon beam, ideal solar factory | E | 6.422e-14 | 0.00279 / 0.000531 | 1 Myr | 0.00338 | 1 | 0.002027 | 0 | PEF |
| Antimatter photon beam, ideal solar factory | E | 6.422e-14 | 0.00279 / 0.000531 | 10 Myr | 0.338 | 10 | 0.02027 | 0 | PEF |
| Antimatter photon beam, ideal solar factory | E | 6.422e-14 | 0.00279 / 0.000531 | accelerate only | 4.37 | 35.96 | 0.07287 | 0 | PEF |
| Antimatter photon beam, ideal solar factory | E | 6.422e-14 | 0.00279 / 0.000531 | accelerate and brake | 4.37 | 50.85 | 0.05153 | 0 | PEF |
| Solar-wind EM, 100% | C | 7.785e-13 | 0.0338 / 0.00643 | 1 Myr | 0.04097 | 1 | 0.02457 | 1.587e-08 | PEF |
| Solar-wind EM, 100% | C | 7.785e-13 | 0.0338 / 0.00643 | 10 Myr | 4.097 | 10 | 0.2457 | 1.587e-07 | PEF |
| Solar-wind EM, 100% | C | 7.785e-13 | 0.0338 / 0.00643 | accelerate only | 4.37 | 10.33 | 0.2537 | 1.639e-07 | PEF |
| Solar-wind EM, 100% | C | 7.785e-13 | 0.0338 / 0.00643 | accelerate and brake | 4.37 | 14.61 | 0.1794 | 2.318e-07 | PEF |
| Solar-wind EM, 10% | C | 1.533e-13 | 0.00666 / 0.00127 | 1 Myr | 0.008066 | 1 | 0.004836 | 1.587e-08 | PEF |
| Solar-wind EM, 10% | C | 1.533e-13 | 0.00666 / 0.00127 | 10 Myr | 0.8066 | 10 | 0.04836 | 1.587e-07 | PEF |
| Solar-wind EM, 10% | C | 1.533e-13 | 0.00666 / 0.00127 | accelerate only | 4.37 | 23.28 | 0.1126 | 3.694e-07 | PEF |
| Solar-wind EM, 10% | C | 1.533e-13 | 0.00666 / 0.00127 | accelerate and brake | 4.37 | 32.92 | 0.0796 | 5.224e-07 | PEF |
| Natural wind helium | D | 6.031e-17 | 2.62e-06 / 4.98e-07 | 1 Myr | 3.174e-06 | 1 | 1.903e-06 | 1.587e-09 | PEF |
| Natural wind helium | D | 6.031e-17 | 2.62e-06 / 4.98e-07 | 10 Myr | 0.0003174 | 10 | 1.903e-05 | 1.587e-08 | PEF |
| Natural wind helium | D | 6.031e-17 | 2.62e-06 / 4.98e-07 | accelerate only | 4.37 | 1173 | 0.002233 | 1.862e-06 | PEF |
| Natural wind helium | D | 6.031e-17 | 2.62e-06 / 4.98e-07 | accelerate and brake | 4.37 | 1659 | 0.001579 | 2.634e-06 | PEF |
| Scaled Shkadov, 10% interception | B | 5.779e-14 | 0.00251 / 0.000478 | 1 Myr | 0.003042 | 1 | 0.001824 | 0 | PEF |
| Scaled Shkadov, 10% interception | B | 5.779e-14 | 0.00251 / 0.000478 | 10 Myr | 0.3042 | 10 | 0.01824 | 0 | PEF |
| Scaled Shkadov, 10% interception | B | 5.779e-14 | 0.00251 / 0.000478 | accelerate only | 4.37 | 37.9 | 0.06913 | 0 | PEF |
| Scaled Shkadov, 10% interception | B | 5.779e-14 | 0.00251 / 0.000478 | accelerate and brake | 4.37 | 53.6 | 0.04888 | 0 | PEF |
| Mined Jupiter, ideal 10% solar | E | 6.231e-11 | 2.71 / 0.515 | 1 Myr | 1.672 | 1 | 0.5898 | 0 | planet sacrificed, stock exhausted |
| Mined Jupiter, ideal 10% solar | E | 6.231e-11 | 2.71 / 0.515 | 10 Myr | 19.38 | 10 | 0.5898 | 0 | planet sacrificed, stock exhausted |
| Mined Jupiter, ideal 10% solar | E | 6.231e-11 | 2.71 / 0.515 | accelerate only | 4.37 | 2.371 | 0.5898 | 0 | planet sacrificed, stock exhausted |
| Mined Jupiter, ideal 10% solar | E | 6.231e-11 | 2.71 / 0.515 | accelerate and brake | 4.37 | 4.593 | 0.2949 | 0 | planet sacrificed |

## Numerical Earth check · 500 years

| Acceleration (m/s²) and geometry | Early de/yr | Stark initial de/yr | Max e | Max error |
|---|---:|---:|---:|---:|
| 1e-06 in_plane | 0.001588 | 0.001589 | 0.7137 | 0.000112 |
| 1.5e-06 in_plane | 0.002382 | 0.002384 | 0.9292 | 0.00017 |
| 1e-06 polar | 2.676e-07 | 0 | 0.0001203 | 0.00012 |
| 1e-05 polar | 2.676e-05 | 0 | 0.001687 | 0.00169 |
| 1e-06 Alpha_Cen | 0.001169 | 0.00117 | 0.5255 | 0.000121 |
| 1e-05 Alpha_Cen | 0.01174 | 0.0117 | 0.7369 | 0.00599 |
| 1e-05 polar eccentric | -1.252e-05 | 0 | 0.01671 | 0.00163 |

The fitted early slopes scale with acceleration only in the linear secular regime. At 1e-10 m/s² the analytic circular initial rates are 0.159 per Myr in-plane, 0.117 per Myr at the Alpha Cen tilt and zero polar.

## Derived limits

- Solar escape speed 617.675 km/s. Dynamical time 0.442 h. Kelvin–Helmholtz time 31.40 Myr.
- Corrected return speed 399.723 km/s. Return power / helium fusion power 0.4100%.
- Hot-CNO mean cycle 278.28 s. Catalyst inventory at thermal cap 1.52e+18 kg.
- Alpha Centauri AB rectilinear closest approach 3.157 ly in 27,951 yr. Current ecliptic latitude -42.59°.
