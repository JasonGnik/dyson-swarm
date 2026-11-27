# V11 fix round

V11 records its original zero-recovery run. The subsequent v3 requirement was 99.9% usable panel recovery. The v5 candidate budgets skin losses separately. [Inventory review](../review1127/FILM.md) · [Current case](../review1127/ENG.md)

## 1. Alpha Centauri mission rim

At 0.1 mrad slope and pointing RMS the 35.102712° slotted local re-trace gives 6.50116 × 10¹⁶ N, 3.26953 × 10⁻¹⁴ m/s² and 1.7012–1.7413 g/m². The 4.37 ly equal-leg clock is 71.2667 Myr. This is fixed displacement relative to an unforced Sun. Rendezvous and cap reversal engineering are UNVERIFIED. The mirror calculation regenerates the mission trace and the planet calculation reads it directly. [Mission trace](../calcs/out/alpha_cap_trace.json) · [Planet calculation](../calcs/out/04_planets.json)

## 2. Slotted slope trade

All four settings pass the static local-model screen at 0.1 mrad pointing RMS. The provisional all-up dry ceiling is 1.42564 g/m², using the configured 2% headroom below ideal bare-sun support. Added ballast must grade the total to the local equilibrium loading. Hardware mass, active control, glint under commanded vane motion and long-term redistribution remain UNVERIFIED.

| Slope RMS (mrad) | Thrust (10¹⁷ N) | Peak (K) | Supported range (g/m²) | Earth direct gain | Direct-only block |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0.1 | 2.82154 | 382.31 | 2.271–2.667 | 1.44334 | 30.716% |
| 0.3 | 2.92931 | 380.29 | 2.225–2.611 | 1.41552 | 29.355% |
| 1 | 3.35819 | 371.01 | 2.044–2.365 | 1.31146 | 23.749% |
| 2 | 3.86526 | 357.67 | 1.832–2.041 | 1.19445 | 16.280% |

Adopted 2 mrad, the highest thrust of the screened settings. The original 0.1 mrad polar trajectory gave 0.00747, 0.74685 and 74.685 ly at 1, 10 and 100 Myr. Both mission-rim load profiles are retained in the Alpha trace. [Slope trade](../sim/out/statite_cap_v3.json)

The adopted polar acceleration is 1.9439 × 10⁻¹³ m/s². Fixed-mass polar displacements at 1, 10 and 100 Myr are 0.010231, 1.0231 and 102.31 ly. The adopted 35.103° trace gives 1.12007 × 10¹⁷ N with a 1.5912–1.6142 g/m² ring grade.

## 3. Earth bolometric budget

At 2 mrad the equatorial 1 AU observer receives 1.194455 bare Suns directly, 0.009361 from outer faces and 0.022743 from inner faces. Diffuse inner rays that cross the cap again transmit through the homogenized slots. The L1 shade covers the solar disk, leaving the extended IR load. Its required block is 18.9676%, area 4.95265 × 10¹³ m² and mass 2.08011 × 10¹¹ kg. The 0.1 mrad control gives 0.040671 bare Suns of IR and a 33.5342% block, reproducing the review. At 0.3 and 1 mrad the bolometric blocks are 32.1685% and 26.5217%. Shade operation, spectral and climate equivalence remain UNVERIFIED. [Bolometric ledger](../calcs/out/01_mirrors.json)

## 4. Deployment

The 11-stage schedule distributes new panels across all 64 rings, trims insertion mass with removable ballast and adds ballast to occupied slots as support rises. At zero, half and full slot occupancy the local total loadings are 1.454705, 1.6156–1.7077 and 1.8318–2.0414 g/m². With the 1.42564 g/m² all-up dry ceiling, all sampled fills support the dry hardware in both redistribution limits, with separately trimmed ballast. No sampled fill lacks static support. **BLOCKING OPEN** for actual deployment. The all-up dry panel, ballast delivery, unloading rate and recovery after illumination loss remain UNVERIFIED. The factory dates describe stock and checkout. [Per-ring loading and ballast schedule](../sim/out/statite_cap_v3.json)

The static bound also covers intermediate fills under the same homogeneous infill model. Each entry of the nonnegative local optical return matrix scales with fill. Its spectral radius at final occupancy is 0.23898, so every term in the convergent recycling series is nondecreasing with fill. The per-ray outward optical momentum coefficient is positive, bounded below by 0.09997 in units of incident photon momentum. Inner-face reflected and incoming IR contributions to radial support are also nonnegative and nondecreasing. Thus each ring's lowest supported mass occurs at startup. With ballast frozen at the final local grade, a return to bare illumination would instead supply only 71.26–79.41% of required support.

## 5. Replacement inventory

Stock including reserve is 8.30108 × 10¹⁹ kg. At the UNVERIFIED 50-year required life, finished turnover is 5.26091 × 10¹⁰ kg/s. At 0%, 90% and 99% net recovery, virgin ore is 1.66022 × 10²⁵, 1.66022 × 10²⁴ and 1.66022 × 10²³ kg/Myr, or 50.2928, 5.02928 and 0.502928 Mercury masses/Myr. All three exceed the budget. Charging the first stock to the first 10 Myr leaves minimum lives of 25,209.8, 2,520.98 and 252.098 years respectively, or minimum net recovery of 99.8016644% at 50 years. The ongoing replacement-only threshold at 50 years is 99.8011644%. Zero recovery receives design credit. The cap inventory alone exceeds the allocation at that setting. [Inventory ledger](../calcs/out/07_build.json)

## 6. Verification

The v3 statite trace, seven calculation scripts and the 3 Myr WHFast plus secular/belt checks completed. Both clean calculation runs reproduced all eight calculation JSON files, including the independent mission-rim output. All 93 existing sim tests and six new tests passed. The new tests cover two-face apparent solid angle and slot transmission, gray energy closure, mission-rim thrust and loading, and rejection of a solar-only shade area. The eval integrates IR from ring illumination using a separate Cartesian midpoint quadrature and reconstructs attenuation from the saved area. It gives 0.99999988 bare Suns. The 106 evals report 79 PASS, 1 FAIL, 9 WARN and 17 KNOWN_LIMIT. The sole failure is the ten-Myr ore budget at zero credited recovery. [Eval report](../evals/results.md)

## Ten-line summary

1. At 75° rim and 0.1 mrad pointing RMS, 2 mrad slope raises thrust from 2.82154 to 3.86526 × 10¹⁷ N and lowers peak temperature from 382.31 to 357.67 K.
2. Polar acceleration is 1.9439 × 10⁻¹³ m/s². The 1, 10 and 100 Myr displacements are 0.010231, 1.0231 and 102.31 ly.
3. At the 35.103° mission rim, the 0.1 mrad control gives 71.27 Myr for 4.37 ly. The adopted trace gives 1.12007 × 10¹⁷ N, 5.63299 × 10⁻¹⁴ m/s², 1.5912–1.6142 g/m² and 54.295 Myr for that fixed displacement. Rendezvous is UNVERIFIED.
4. Earth receives 1.194455 bare Suns directly and 0.032105 in cap IR. Bolometric balance requires blocking 18.9676% of direct sunlight, versus 33.5342% at 0.1 mrad.
5. The adopted L1 shade requires 4.95265 × 10¹³ m² and 2.08011 × 10¹¹ kg. Spectral and climate equivalence are UNVERIFIED.
6. From first insertion to full occupancy, total support rises from 1.4547 to 1.8318–2.0414 g/m². All 11 stages support the assumed 1.42564 g/m² dry ceiling. Hardware and recovery remain BLOCKING OPEN.
7. Equilibrium cap mass is 7.88603 × 10¹⁹ kg, with 8.30108 × 10¹⁹ kg of availability-adjusted stock. At the UNVERIFIED 50-year life, 0%, 90% and 99% recycling consume 50.2928, 5.02928 and 0.502928 Mercury masses of virgin ore per Myr.
8. Including first stock, one Mercury mass over 10 Myr requires at least 99.8016644% recovery at 50 years, or lives of 25,209.8, 2,520.98 and 252.098 years at the three recovery levels.
9. All four S orbital histories passed the thrust-only screen. Neptune reaches 0.003726 of its eccentricity limit at 100 Myr polar and 0.05007 on the benchmark brake pair. The cap's direct gravity remains unmodeled.
10. All 99 sim tests passed. Evals returned 79 PASS, 1 FAIL, 9 WARN and 17 KNOWN_LIMIT. The credited zero-recovery inventory consumes 502.931 Mercury masses in the first 10 Myr.
