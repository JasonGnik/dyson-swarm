# Live simulation test record

## Visual realism V1

**All 24 tests passed in 97.40 seconds on 28 November 2026.** This includes every original numerical and browser assertion. Both browser replays completed with zero console, page, HTTP or off-site request errors. The separate fixed-high capture pass verified all six final plates. [V1 screenshots and scores](VISUAL_REVIEW.md)

The suite exercises the same physics worker, the numerical oracles, the legacy interaction replay and a new visual replay. The latter uses the public camera controls and checks a rendered canvas for luminance variation. This caught a black HDR frame that produced no console error. A finite-radiance guard on CAD fragments keeps isolated invalid lighting samples out of the bloom pyramid. [Visual replay](tests/visual.cjs) · [Physics assertions](tests/test_physics.py) · [Run D assertions](tests/test_active.py)

| Browser check | Evidence |
|---|---|
| Installed geometry | The collector and tile enter their near instance batches. The polar relay loads in the plume view. The receiver and shepherd each enter a near batch when inspected from their instrument panels. |
| Screen-space detail | Zooming out in the collector shot takes the same worker index through near, mid and point representations. The replay checks its individual blend weights and verifies that distant instances coexist with the near craft. |
| Camera and star field | All five presets pass through the live UI, their camera transitions settle and the canvases contain visible content. Eight planet maps and 8,920 magnitude-limited catalog entries are present. |
| Quality | Scripted 40 ms frame intervals exercise the production controller through high, medium and low. Low disables the composer. The separate live benchmark below measures actual frame intervals. |
| Trip and controls | The original replay still checks the two engine clocks, mission seek, reversal, zero terminal speed, picking, force map, linked CAD inspections and narrow-screen layout. Its physics assertions retain their release tolerances. |
| Offline and capture scope | The replay rejects off-site requests, failed HTTP responses, console errors and page exceptions. The legacy CAD screenshot is now written to the simulator’s own screenshot directory. |

The prepared meshes retain these source triangle counts in the near view. The middle column shows the per-material clustered geometry used at distance. Figures count render triangles per article. Physical part quantities belong to the source BOM.

| Article | Near triangles | Mid triangles |
|---|---:|---:|
| Collector with computer | 207,204 | 194 |
| Kilometre mirror tile | 99,128 | 144 |
| Polar relay | 9,132 | 664 |
| Planetary receiver | 9,184 | 580 |
| Comet shepherd | 8,970 | 89 |

The three flight control assemblies come from the separate scenes in `active_control.glb`. The inspected design releases and their website copies matched byte for byte. Source CAD validation and the simulation’s numerical checks have separate purposes. [Collector release](../../swarm/satellite/v2/out/GATE_PHASE2.md) · [Mirror release](../../engine/exhibit/exports/GATE_PHASE3.md) · [Run D gate](../../engine/caplan/exports/gate_D.json)

### Frame timing and transfer

Chromium 156.0.8078.47 used ANGLE SwiftShader on the CPU at a 1440 × 900 CSS viewport. The benchmark let the simulation run with automatic quality, waited for each camera transition, warmed 48 animation frames, then measured the following 48 requestAnimationFrame intervals. Each view reached the low setting, with a 0.8 render pixel ratio and direct ACES output. Draw calls and triangles describe the last sampled frame. This machine has no GPU, so the 60 fps laptop target remains unverified.

| Running view | Median ms | p95 ms | Median fps | Draw calls | Triangles |
|---|---:|---:|---:|---:|---:|
| Solar system | 50.0 | 100.0 | 20.0 | 51 | 89,530 |
| Polar plume | 50.1 | 100.1 | 20.0 | 32 | 60,282 |
| Swarm close-up | 216.7 | 266.6 | 4.6 | 51 | 341,712 |
| Mirror cap | 149.9 | 266.6 | 6.7 | 19 | 241,872 |
| Planets traveling | 33.4 | 50.1 | 29.9 | 15 | 18,206 |

The opening transferred **2,603,642 bytes (2.60 MB)** of unique local response bodies. Visiting all five cameras and both Run D article inspections brought the total to **8,948,909 bytes (8.95 MB)**, including the opening. The five prepared GLBs occupy 6,342,920 bytes. The browser test enforces the 25 MB tour budget. The six photography plates use fixed high quality and a paused epoch so that exposure and framing can be compared across runs.

```sh
PYTHONDONTWRITEBYTECODE=1 design/.venv-dyson/bin/python -B design/sim/live/tests/test_browser.py --benchmark
```

## Run D release record

Run D travels **4.37 light-years in 1.190 Myr** and finishes braking at rest. The fresh mirror cap takes **46.6366 Myr**. Chromium measured **39.19×** the mean travel speed at matching mission progress. In the direct orbital comparison, removing planet control pushed Neptune beyond its 0.007 limit. The controlled replay stayed inside it. [Run the suite](README.md#reproduce-the-inputs-and-tests)

The pre-realism Run D release passed all 23 tests in 62.63 seconds on 28 November 2026. The current visual replay and numerical results appear above the historical acceptance record.

## Run D acceptance

| Check | Result |
|---|---|
| Signed dispatch and momentum | All seven event instants match the released acceleration-derived material recoil, net common solar force, projected mass flow, terminal speed and retained mass. At peak departure the Sun expels 2.6163 × 10¹⁴ kg/s. The independent test projects the exhaust along the axis, includes giant-planet jets, balances the rocky optical counterimpulse and bounds the trim of each body. |
| Control law | The production command vectors and total accelerations at a perturbed braking epoch are compared with the Run D SI evaluator and an independent gravitational pair sum. The oracle uses the nine frequencies published for the live replay. |
| Direct, control on | 24,000 years with a maximum one-day step and checkpoints every 100 years. A second run returned from hybrid for the final 180 years. All eight planets remained bound at the checkpoints. Across direct and hybrid samples, the largest Neptune eccentricity-vector difference from the same-age twin was 3.22 × 10⁻⁷. |
| Direct, control off | Same start, solver and sampling. The first sampled Neptune violation was at 21,700 years. The peak difference was 0.00848. This diagnostic is accessible only through the kernel constructor. |
| Hybrid and solar mass | The warp completed the trip in 100 equal time increments or fewer, continuing from the directly evolved reference orbits. Peak hybrid Neptune difference was 2.53 × 10⁻⁷. The final solar mass matches the Run D export. On return to direct integration, Earth moved 29.50 km in one second. |
| Earth’s annual irradiance | Regulated range 0.9979855–1.0020145 times the reference flux, within the 0.99–1.01 envelope. The calculation uses the simulated Earth and reference orbits plus the exported photometric control capacities, stellar and leakage bounds. The uncontrolled upper bound exceeds 1.01. |
| Browser and hardware | Headless Chromium exercised the default v2, the two ladder options, direct and high-warp play, plume detail, eight force readouts, mirror and swarm views, phone layout, and CAD picking and explosion. At 0.599998 Myr it showed 2.221554 ly traveled. The run recorded zero console, page, HTTP or off-site request errors. |

The hybrid assumes ideal tracking between reference Kepler phases. These checks cover the simulation and conditional irradiance budget. The independent Run D gate records the open questions about physical force transfer, radiation, comets and climate. [Active kernel tests](tests/test_active.py) · [Orbit probe](tests/active-probe.mjs) · [Browser replay](tests/browser.cjs) · [Engineering gate](../../engine/caplan/exports/gate_D.json)

| Capture | Display |
|---|---|
| [v2_solar_system.png](screens/v2_solar_system.png) | Direct integration after a mission seek, with the polar plume, planet arrows, eight live force magnitudes and destination bearing |
| [v2_warp.png](screens/v2_warp.png) | Launch frame on the braking leg at about 0.6 Myr |
| [v2_sun_plume.png](screens/v2_sun_plume.png) | Solar pole, representative swarm, infrared beam paths and gas flow |
| [ladder_v1.png](screens/ladder_v1.png) | Mirror travel cap at the same fractional journey progress |
| [caplan_viewer.png](screens/caplan_viewer.png) | A selected sector on the Run D optical relay |

## Mirror and collector regression record

The following measurements describe the original mirror-cap and swarm checks. They remain part of the combined suite.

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
