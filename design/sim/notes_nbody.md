# S4 · Direct planetary response

**Model.** WHFast integrates the Sun and eight planetary-system masses initialized from J2000 elements. Earth denotes the Earth–Moon barycentre. Constant thrust gives each planet relative acceleration `−a` with respect to the Sun. R uses 4.52 × 10⁻¹¹ m/s² for 1 Myr. The configured polar latitude is +90° and Alpha Centauri uses −42.59°. C uses its nominal polar acceleration for 0.1 Myr. Earth’s scalar reference is the unforced control at matched integration epochs. [Design estimates](../calcs/out/04_planets.json)

**Validation.** The tests cover two-body energy conservation, the in-plane Stark slope, the circular polar limit, equal impulse, vector and tilt diagnostics, pole sign, and epoch matching. The saved 4- and 8-day production runs preserve the sampled retention flags and agree on peak Earth scalar Δe within 0.015%.

| Run | Peak Earth scalar Δe | Sim / undamped | Sim / g₃ | Sim / 0.01 |
| --- | ---: | ---: | ---: | ---: |
| R polar, 1 Myr | 0.000250 | 5.81 | 5.81 | 0.0250 |
| R Alpha Centauri, 1 Myr | 0.00528 | 0.100 | 4.21 | 0.528 |
| C polar, 0.1 Myr | 0.00371 | 12.0 | 12.0 | 0.371 |

## Review fixes

The script reads both latitudes from params. The saved long integrations and orbit figures were retained because their directions and numerical settings match. A fresh 20 kyr pair compares Neptune’s projected xy eccentricity-vector difference from the control with secular theory at identical epochs. The peaks are 0.00024518 and 0.00024569, respectively, giving a ratio of 0.9979. At the same four-day integration step, thinning from 10 yr to 100 yr missed up to 0.34% of a vector peak (Saturn), 14% of a scalar peak (Neptune), and 2.2% of a tilt peak (Neptune). [Cadence and projection plot](out/nbody_diagnostics.png)

**Verdict.** CONFIRMS the sampled R Earth criterion and WEAKENS the design’s analytic estimates as quantitative bounds. All eight planets stayed osculating-bound at the saved epochs. The model fixes solar mass, samples one initial system, and omits minor bodies, relativity, tides, and encounters. The short cadence comparison measures sampling sensitivity only over 20 kyr. Case C covers a tenth of the mission. [Output](out/nbody.json)
