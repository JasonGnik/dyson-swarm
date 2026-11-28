# Live simulation test record

**All 18 tests passed** in 13.69 seconds on 28 November 2026. All eight planets stayed bound under engine thrust for 10,000 years of mutual gravity and a further 50 million years in hybrid mode. Headless Chromium played the public exhibit at 5 Myr/s, crossed the braking point, and displayed the distance independently calculated from the simulation clock. [Run the tests](README.md#reproduce-the-inputs-and-tests)

## The 0 N acceleration readout

The old display put two different measurements side by side. **Sustained engine thrust** counted only supported mirror area and its solar recoil correction. **Local Sun acceleration** also counted gravity from falling tiles. In the aged 2,077 kg test case all mirrors lose support at release, but their material still attracts the Sun. As it falls closer the pull gets stronger.

At day **41.3423**, the headless replay gives **0 N** sustained thrust and **1.357086 × 10¹⁸ N** of axial debris attraction. Dividing that pull by solar mass gives **6.824980 × 10⁻¹³ m/s²**, which rounds to the earlier readout. This reproduces the value without requiring the original screenshot’s exact timestamp. After all impacts the transient acceleration is zero and the Sun retains its accumulated impulse.

Public **Sun acceleration · engine only** now means signed engine force divided by solar mass. **System drift** gives the acceleration of the Sun and planets together. Planetary gravity is included in the nine-body dynamics and cancels in the centre-of-mass force sum. The overweight replay uses the physics constructor’s dry-mass override only under Node/pytest. The production worker always constructs the hardware with the compliant mass. [Failure test](tests/test_physics.py) · [Diagnostic replay](tests/probe.mjs)

## Solar System

| Check | Observed result and gate |
|---|---|
| Inputs | The generated offline ledger reproduced exactly, with source entries for every field, all eight J2000 element sets and system GMs, and all 64 mirror rings. Earth includes the Moon. |
| Gravity and engine coupling | An independent Python sum at launch checked the acceleration of each planet relative to the accelerating Sun, including every other planet. A 20-day forced/unforced pair displaced Mercury by about −0.30 m along the engine axis in the Sun’s frame. |
| Direct integration for 10 kyr | One-day maximum step. At 100-year checkpoints the largest fractional semimajor-axis change was 0.007031 (limit 0.01). The largest absolute eccentricity change was 0.036934 (limit 0.05). These changes include physical interplanetary perturbations. |
| Energy and momentum | Maximum fractional internal-energy change was 2.55 × 10⁻⁶ (limit 5 × 10⁻⁶). The independent diagnostic uses heliocentric kinetic energy, removes common motion, and includes pair potentials and the constant engine-force potential. The maximum norm of the residual internal momentum was 8.02 × 10⁻²² in GM-weighted AU⁴/day³ (limit 10⁻²⁰). The system’s external momentum is carried by the separately integrated drift. |
| 50 Myr hybrid and return | Starting from the evolved 10 kyr state, sampled once per Myr. Recovered fractional semimajor-axis error stayed below 1.6 × 10⁻¹⁵ and absolute eccentricity error below 1.2 × 10⁻¹⁵. Switching back to direct integration moved Earth 29.76 km in one second. This verifies transport and state continuity under the frozen-ellipse approximation. |
| Direction and braking | The travel cap covered 2.185 ly at reversal. The engine cut off at 4.37 ly with zero speed and zero remaining distance. The full cap instead pushed along solar north, increasing its separation from the fixed star. |

| Mission result | v5 fresh / aged | Coupled system fresh / aged |
|---|---:|---:|
| 75° continuous push, distance at 10 Myr (ly) | 1.187006 / 1.157170 | 1.185415 / 1.155619 |
| 34.25° travel cap, time to 4.37 ly (Myr) | 46.605324 / 47.213832 | 46.636582 / 47.245497 |

The gates compare both implementations with the released mission trace. Planetary mass multiplies the v5 acceleration by 0.99865997, and increases travel time by the inverse square root of that factor. [Solar System probe](tests/solar-probe.mjs) · [Physics assertions](tests/test_physics.py) · [v5 trace](../../engine/exhibit/exports/mission_trace.json)

## Swarm and mirror engine

| Check | Observed result |
|---|---|
| Whole-Sun geometry | All twelve 15° solar-latitude bands contained collectors at launch. Counts from south to north were 14, 87, 159, 241, 336, 698, 700, 336, 241, 159, 87, 14. The 48 distinct launch planes had distinct radii and nodes. |
| Corridor and light paths | Minimum radius 0.82 AU, outside the 0.688 AU cap. All nominal radial spacings exceeded 2 km. Maximum attainable heliographic latitude across entire launch orbits was 82.70°, clear of the 5° polar cone. Ecliptic inclinations topped out at 12° in the service belt and 84° in the expansion. This is a geometry screen, with operating limits described in the design notes. |
| Reference Kepler integrity | Four-year vacuum orbit at e = 0.23. Peak relative energy error 6.04 × 10⁻⁶ and angular-momentum error 6.77 × 10⁻¹⁵. Halving the six-hour step reduced the IAS15 endpoint discrepancy from 0.00038530 to 0.00009632 AU. |
| Compliant mirrors | All 2,212 samples retained support for 60 days even with the small solar-origin acceleration left uncompensated in the reference test. Maximum radial changes were 3.013 m fresh and 2.937 m aged. Chromium also verified operation with the public ideal trim. |
| Mirror force | Full-cap weighted thrust was 4.48441429 × 10¹⁷ N fresh and 4.37169483 × 10¹⁷ N aged. Direct engine acceleration on the Sun was 2.25527662 × 10⁻¹³ and 2.19858838 × 10⁻¹³ m/s² respectively. |
| Overweight tile | Aged CAD rim radius 0.64389796 AU after 20 days, within 24.3 km of the independent IAS15/REBOUNDx drop. All samples impacted by day 80. The residual solar velocity was 1.83927 × 10⁻⁵ m/s, within 0.05% of analytic radial infall with inelastic accretion. |
| Collector free flight | Wet light-to-gravity ratio 0.000161874. The 0.82 AU reference collector’s 60-day endpoint differed by 0.00000569 AU from IAS15 for the same reduced-gravity force. Doubling projected area doubled the ratio. |
| Optics and mass limits | Absorbing, specular, diffuse and grazing-incidence limits passed. Greater fold reduced lift. The 1,360 kg aged diagnostic produced partial support, and a low-mass diagnostic reached the 120 kg ballast stop. |

The isolated hardware references use independent force calculations. REBOUNDx applies radiation pressure in its negligible-v/c limit to match the diagnostic. The public local worker additionally splits planetary tide kicks around the collector update. Long-term lane retention and the thermal response to escaping cap light remain outside these checks. [Hardware probe](tests/probe.mjs) · [Operating regimes](../../swarm/architecture/round2/design.md)

## Browser and captures

Chromium **156.0.8078.47** loaded the checked-in page through a temporary loopback server. It recorded zero console errors, uncaught page errors, HTTP failures or external HTTP requests. The test checked the default Solar System tab, presence of eight bound planet positions, absence of public dry-mass controls, and switching between clock rates and camera frames. At the captured 29.288 Myr epoch, the braking system had traveled 3.1605 ly. The test also sought to arrival, switched to continuous push, returned to real time after a Myr-scale seek, selected a foil on the canvas, inspected a collector, checked its CAD link and reference propellant budget, and ran the aged compliant cap. The 390 px phone viewport had no horizontal overflow. [Browser test](tests/browser.cjs)

| Capture | State |
|---|---|
| [solar_system.png](screens/solar_system.png) | Eight planets in direct mutual-gravity integration, push arrow and destination bearing |
| [solar_system_warp.png](screens/solar_system_warp.png) | Hybrid braking leg in the launch frame, with trail, traveled distance and remaining range |
| [swarm_full.png](screens/swarm_full.png) | Whole-Sun collector orbits with the separate north mirror cap |
| [engine_hover.png](screens/engine_hover.png) | Aged compliant cap in balance, with a selected rim tile |
| [mobile.png](screens/mobile.png) | Default flight view and controls at phone width |
