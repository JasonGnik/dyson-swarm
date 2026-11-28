# Live simulation test record

All 11 pytest cases passed in 26.37 seconds on 28 November 2026. The suite runs the production JavaScript physics module under Node and the delivered page under headless Chromium. REBOUND 5.2.3, REBOUNDx 5.1.0 and SciPy 1.18.1 were available in the existing design environment. The local browser used Chromium 156.0.8078.47 with SwiftShader. [Reproduction commands](README.md#reproduce-the-inputs-and-tests)

## Physics

| Check | Observed result |
|---|---|
| Input ledger | Regenerated all 69 fields and their provenance from the source files. The result matched the checked-in manifest. All 64 rings were present. |
| Vacuum Kepler orbit | Four years at eccentricity 0.23, sampled every six hours. Peak relative energy error 6.04 × 10⁻⁶, peak relative angular-momentum error 6.77 × 10⁻¹⁵. |
| Independent integration | Final orbit position differed from REBOUND IAS15 by 0.00038530 AU. Halving the step gave 0.00009632 AU, a factor of four reduction consistent with second order. |
| Compliant hover | All 2,212 samples remained supported for 60 days. The maximum change in radius across the entire cap was 3.013 m fresh and 2.937 m aged. The Sun accelerated during the test. |
| Overweight fall | Using the aged CAD design, the rim tile reached 0.64389796 AU at day 20. Its position differed by 24.3 km from IAS15 with REBOUNDx radiation pressure derived independently from the export. All samples reached the physical photosphere by day 80. |
| Collector free flight | Installed wet β was 0.000161874. Position at day 60 differed from the IAS15 force reference by 0.00001743 AU. Doubling projected area doubled β. |
| Force and control limits | Specular, diffuse, absorbing and grazing-incidence force checks passed. Increasing fold reduced available lift. A 1,360 kg aged case produced partial ring failure. A low-mass case saturated the 120 kg ballast allowance and accelerated outward. |
| Recoil during failure | Sustained thrust fell to zero at release. The local Sun accelerated under debris gravity and received the arriving momentum. After all impacts its velocity was 1.83927 × 10⁻⁵ m/s, within 0.048% of an independent radial infall and perfectly inelastic accretion calculation. |

The IAS15 runs use separate force code. The CAD drop uses REBOUNDx in its negligible-v/c limit so that both solvers describe radiation pressure without Poynting–Robertson drag. The quoted trajectory differences measure solver and reduced-optics agreement on these arcs. Individual tile-slot navigation requires finer tolerances and additional forces. [Physics tests](tests/test_physics.py) · [Executable JS probe](tests/probe.mjs)

| Supported-cap result | Fresh | Aged |
|---|---:|---:|
| Summed axial thrust | 4.48441429 × 10¹⁷ N | 4.37169483 × 10¹⁷ N |
| Sun acceleration | 2.25527662 × 10⁻¹³ m/s² | 2.19858838 × 10⁻¹³ m/s² |
| Full 75° cap at 10 Myr | 1.187006 ly | 1.157170 ly |
| 34.25° travel cap to 4.37 ly with ideal braking | 46.605324 Myr | 47.213832 Myr |

Both thrust and acceleration agree with the release within 0.001%. Both travel cases reach exactly half the target displacement at reversal and stop at the target with zero relative velocity. The mission calculation uses a Julian year and a light-year of c times that year. [Reference mission trace](../../engine/exhibit/exports/mission_trace.json)

## Browser

Chromium opened the static page on a temporary loopback server, loaded the vendored three.js modules, ran the real worker, and sampled its read-only `window.swarmDebug.snapshot()` hook. The test picked a foil on the canvas, inspected a collector and its station-keeping ledger, followed the CAD link targets, exercised pause and both optical conditions, and checked complete and partial hover loss. It played the secular clock with a failed engine, restored the local epoch, scrubbed to 10 Myr, and checked braking at the mission endpoint. The mobile viewport had no horizontal overflow. The run recorded **zero console errors, uncaught page errors, failed HTTP status checks or external HTTP requests**. [Browser test](tests/browser.cjs)

| Software-rendered measurement | Frames / samples | Median | 95th percentile |
|---|---:|---:|---:|
| Desktop animation frame interval, 1440 × 1000, 1× | 60 | 16.7 ms | 16.8 ms |
| Desktop worker integration, 1× | 40 | 0.8 ms | 1.1 ms |
| Desktop animation frame interval, five days/s | 45 | 66.7 ms | 133.3 ms |
| Mobile viewport frame interval, 390 × 844, five days/s | 40 | 116.5 ms | 116.7 ms |

These are foreground frame intervals including browser scheduling and software graphics. At 1× the worker still advances the state every update. The renderer reuses its image while every position changes by under 10⁻⁶ AU per coordinate from its last upload. The five-days/s samples exercise visible motion and fresh WebGL draws. The worker measurement covers integration and the force sum. Physical laptop and phone performance remains unmeasured.

## Captures

| File | State |
|---|---|
| [overview.png](screens/overview.png) | Full system, fresh compliant cap and individual collectors |
| [engine_hover.png](screens/engine_hover.png) | Aged compliant cap with β mapped onto each sample |
| [engine_fail.png](screens/engine_fail.png) | Aged CAD cap falling inside its release rings after about 40 days |
| [drift.png](screens/drift.png) | Narrow travel cap in its braking leg, with displacement and velocity |
| [mobile.png](screens/mobile.png) | Full-page capture at a 390 px viewport width |
