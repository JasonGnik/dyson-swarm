# V3 simulation checks

Historical v3 simulation record. Current engineering results, including distributed cap gravity, are in [ENG](../review1127/ENG.md). The earlier shade and stock-lifetime sections below retain their original surface and factory assumptions.

[Machine-readable results](out/v3_checks.json) · [Planet comparison plot](out/v3_planets.png)

## V11 rerun

At 2 mrad slope RMS the polar eccentricity-vector peaks use 0.003522, 0.003522 and 0.003726 of the project limit at 1, 10 and 100 Myr. The 54.295 Myr fixed-displacement brake pair reaches 0.05007. Neptune binds in all four thrust-only screens. The matched 3 Myr WHFast ratio for Neptune is 0.966. Cap gravity remains omitted. The section tables below record historical configurations. Current bolometric sizing and replacement thresholds are in the fix-round ledger. [V11 status](../v3/V11_STATUS.md)

## Eight-planet screen

The fixed-mass Laplace–Lagrange + Stark model compares forced evolution with a matched unforced Solar System. Each polar history uses both ecliptic poles and both inherited frequency models. Each model samples 25 Lobatto points across the full ±2% range around its own g₈ frequency. The eccentricity-vector and tilt peaks include a between-sample time bound based on the curvature of the forced-minus-control signal. Earth scalar peaks use samples spaced at most 1,500 years apart. Increasing the frequency grid to 49 nodes changed the peak eccentricity ratios by at most 2.2 × 10⁻⁷. [Alternate-frequency source, Laskar et al., Table 3](https://www.aanda.org/articles/aa/pdf/2004/46/aa1335.pdf)

PASS requires both the eccentricity-vector and tilt ratios to be at most 0.70 of their respective 0.01 and 1° limits. WARN covers ratios above 0.70 through 1.00. FAIL applies above 1.00. The binding planet sets the larger normalized ratio.

| History | Peak vector ratio | Peak tilt (°) | Binding planet | Status | Earth peak scalar Δe during thrust |
| --- | ---: | ---: | --- | --- | ---: |
| S polar, 1 Myr | 0.002556 | 0.000300 | Neptune | PASS | 7.66 × 10⁻⁷ |
| S polar, 10 Myr | 0.002556 | 0.000332 | Neptune | PASS | 7.66 × 10⁻⁷ |
| S polar, 100 Myr | 0.002700 | 0.000353 | Neptune | PASS | 8.39 × 10⁻⁷ |
| S Alpha Cen, 69.256 Myr push and brake | 0.03067 | 0.000130 | Neptune | PASS | 7.94 × 10⁻⁶ |
| R_RF polar, 1 Myr thrust and 3 Myr coast | 0.01803 | 0.00295 | Neptune | PASS | 5.40 × 10⁻⁶ |

The S polar acceleration is 1.411 × 10⁻¹³ m/s². The Alpha Cen benchmark uses the reduced-rim 3.462 × 10⁻¹⁴ m/s² acceleration and two 34.628 Myr legs along the calculation's specified axis and its reversal. The trip screen ends at braking cutoff. This is the fixed-direction displacement benchmark from [04_planets.json](../calcs/out/04_planets.json).

The R_RF energy bound of 9.947 × 10⁻¹³ m/s² is below the calculation's 3.788 × 10⁻¹¹ m/s² cap, so the screen uses the full energy-bound command. The supply-bound acceleration is 3.847 × 10⁻¹⁵ m/s². The orbital screen holds solar mass fixed. [Case inputs](../calcs/out/03_cases.json)

## Direct integration

The matched Newtonian WHFast twins start from J2000 JPL elements and DE440 system GMs. The Earth entry represents the Earth–Moon barycenter. The forced twin uses the true S acceleration along the positive ecliptic pole. Both integrations keep a fixed 8-day step and save eccentricity vectors about every 100 years on the same step grid. Both models' eccentricity-vector peaks use the J2000 ecliptic xy projection and those same epochs. The direct Earth scalar comparison uses the full osculating eccentricity magnitudes. [JPL planetary elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html) · [JPL system GMs](https://ssd.jpl.nasa.gov/astro_par.html)

The 3 Myr run gave a Neptune peak ratio of **0.966×**.
Mercury had the largest ratio deviation, at **8.78×** nominal secular.
Earth’s direct peak scalar change was **1.05e-06**, below 0.01.
A 200 kyr timing run gave Neptune 1.001× nominal secular and a maximum absolute ratio deviation of 0.168 across the eight planets.
WHFast timestep convergence of the individual ratios is **UNVERIFIED**.
The full default script completed in 6 min 44 s wall time.

| Planet | WHFast peak in xy | Nominal secular peak in xy | WHFast / secular |
| --- | ---: | ---: | ---: |
| Mercury | 1.33e-05 | 1.515e-06 | 8.778 |
| Venus | 1.834e-06 | 7.65e-07 | 2.397 |
| Earth | 1.654e-06 | 7.875e-07 | 2.100 |
| Mars | 3.273e-06 | 1.01e-06 | 3.242 |
| Jupiter | 2.237e-06 | 2.018e-06 | 1.109 |
| Saturn | 3.163e-06 | 1.83e-06 | 1.728 |
| Uranus | 8.098e-06 | 8.994e-06 | 0.900 |
| Neptune | 2.426e-05 | 2.511e-05 | 0.966 |

## Oort proxy and belts

Log-acceleration interpolation gives about **60×** the depleted tide-only rate of direct passages inside 1 AU for the existing C_oort experiment. The two backward-estimator nodes are 31.3× at 1.00 × 10⁻¹³ m/s² and 71.5× at 1.61 × 10⁻¹³ m/s². The unbound fraction is null because the positive forward-escape grid starts at 5.00 × 10⁻¹³ m/s², above S. The experiment used 3 Myr of polar thrust and 2 Myr of coast. Earth impact rates and other thrust histories are **UNVERIFIED**. [C_oort model and results](../../research/novel/C_oort/RESULT.md)

All nine particles at each initial aphelion of 30 and 50 AU stayed bound during 100 Myr of continuous S thrust at fixed solar mass. The grid spans three eccentricity and inclination pairs and three anomalies per pair. The minimum binding margin, 1 − v²/v_escape², was **0.39986** at a 0.5 yr step. Halving the coarse 1 yr step changed individual minimum margins by at most 0.000268. The particles feel the Sun and inertial thrust. Planetary perturbations, tides, and encounters are outside this calculation.

## Brightening and film throughput

The mirror calculation gives 1.48037× unshaded uniform-case Earth flux and 1.632× for the local design. The design shade blocks 38.7255% and targets 1.000× net flux with a ±0.1% residual allowance. The shade extrapolation remains **UNVERIFIED**. [Mirror and shade inputs](../calcs/out/01_mirrors.json) · [Angel sunshade study](https://doi.org/10.1073/pnas.0608163103)

The minimum lifetime is the finished cap stock divided by the finished output rate. The commissioning model adjusts 1.28912 × 10²⁰ kg of cap film to 1.35697 × 10²⁰ kg at 95% availability. At equality the factory must sustain its output cap for a full lifetime to assemble the stock, and replacement then consumes that output. The bare-cap threshold gives the replacement floor for the film mass before the availability allowance. The energy calculation cross-checks cap mass through build energy and replacement power. [Logistics](../calcs/out/05_logistics.json) · [Energy](../calcs/out/06_energy.json) · [Factory model](../calcs/out/07_build.json)

| Ore scenario | Finished output (kg/s) | Bare-cap floor (yr) | Commissioning and maintenance floor (yr) |
| --- | ---: | ---: | ---: |
| Tight | 1.00 × 10¹¹ | 40.85 | **43.00** |
| Relaxed | 3.00 × 10¹¹ | 13.62 | **14.33** |

The calculation's assumed 5 yr film life falls below both floors.

## Reproduce

From the design root, run `.venv-dyson/bin/python -B sim/v3_checks.py`. The direct comparison window defaults to 3 Myr. To run the three regression tests, use `.venv-dyson/bin/python -B -m pytest -p no:cacheprovider -q sim/tests/test_v3_checks.py`.
