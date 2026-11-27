# Earth lighting and eccentricity

An opaque equatorial mirror band with R’s aperture spans about 5.74° on either side of the ecliptic and blocks the model coplanar Earth’s direct sunlight. Random apertures tuned to R’s capture block 10% on average. A polar cap and inclined mirror families can reserve sightlines. Pointing, finite-disk illumination and the area and mass cost of the exclusion corridor remain unresolved.

With thrust along the ecliptic pole, Earth’s averaged Stark eccentricity is $e_0|\cos\phi|$. The phase integrates $3a/(2na_{\rm orb})$ over the burn as the orbit expands. The in-plane secular slope is the same coefficient. Tilt projects that slope by $|\cos\beta|$. The finite-phase bound accounts for the unknown initial apsidal orientation, with a short-period allowance. The single-mode precession sensitivity uses the $g_3$ step envelope and retains the finite-eccentricity result for polar thrust.

| Baseline R direction | 1 Myr Δe without precession | Verdict |
| --- | ---: | --- |
| Polar | 0.0000430 | Pass |
| Ecliptic plane | 0.0717 | Fail |
| Alpha Centauri tilt | 0.0528 | Fail |

The mission requires Δe < 0.01. Both nonpolar sensitivities pass at 1 Myr under the one-mode assumption. Baseline R passes at 10 Myr and fails at 100 Myr when polar. Ideal R passes at 1 Myr and fails at 10 Myr when polar. C fails during the mission burn. The output reports duration-dependent acceleration limits. Long-term coupled planetary evolution and radiation from the cooling field remain unverified.

**Retention requirement.** Planets and Kuiper belt within the 50 AU baseline screen. Outer Oort cloud beyond the modeled retention boundary is declared lost for mission planning. Gentler histories require separate verification.

The initial saddle is $r_s=\sqrt{GM/a}$ at nominal full power. The circular orbit’s closed zero-velocity lobe opens at $r_s/4$ for a frozen nominal acceleration. This is a sufficient trapping screen inside that radius and loss becomes possible outside it. The last contiguous bound and first lost samples bracket the first observed loss for this finite history, with no interpolation or universal orbital boundary implied.

| Case | Initial saddle (AU) | Initial closed-lobe radius (AU) | Last contiguous bound sample (AU) | First lost sample (AU) |
| --- | ---: | ---: | ---: | ---: |
| R | 11457.573309955267 | 2864.393327488817 | 2000 | 5000 |
| R0 | 24349.592490467567 | 6087.398122616892 | 10000 | 20000 |
| S | 162436.5666334522 | 40609.14165836305 | 100000 | Outside sample range |
| C | 2213.613851967989 | 553.4034629919972 | 50 | 2000 |
| Gentler R | 36232.02811781302 | 9058.007029453254 | 10000 | 20000 |

The integrations start at nominal solar mass on circular orbits perpendicular to thrust at 30, 50, 2000, 5000, 10000, 20000, 50000, 100000 AU. A linear 0.0009999999999999998 Myr ramp is included in the 0.9999999999999998 Myr burn, followed by 0.24999999999999994 Myr of unpowered coast. The gravity and acceleration evolve with solar mass. Post-coast speed below local escape speed defines bound. In primary R the 100000 AU particle reaches 246224.01117253976 AU with speed 1.4222339455744533 km/s versus escape speed 0.08487442261001645 km/s. Gentler R uses 4.517264498962832e-12 m/s², a 0.009999999999999997 Myr ramp and a 9.999999999999998 Myr powered interval at the same modeled integrated duty. The retention screen omits Galactic tides, encounters, planetary interactions and initially eccentric or inclined orbits. The displacement projections use their own unramped histories. [Retention output](../calcs/out/04_planets.json)

[Planet output](../calcs/out/04_planets.json) · [Speed-up study §5](../../research/speedup/SPEEDUP.md) · [Stark dynamics](https://arxiv.org/abs/0705.3219) · [Laskar et al.](https://www.whoi.edu/fileserver.do?id=135324&p=148709&pt=2)
