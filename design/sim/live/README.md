# Swarm dynamics

The gold squares are kilometre-wide mirrors trying to hang over the Sun’s north pole. The cyan crosses are spacecraft collecting sunlight for their own computers. Watch one cyan cross pass under a gold tile. The collector has orbital velocity. The mirror starts at rest and depends on light pressure to keep it up. The mirror engine draws zero electrical power from the collectors.

Open **Mirror cap**, choose **Aged** and switch from **Compliant** to **As drawn**. Leave the clock at five days per second. The dry CAD tile weighs 2,077.09 kg. At release, sunlight supplies about 65.5% of the inward gravitational force on it. The event appears immediately. Over the following seconds the mirrors visibly drop away from the dotted release rings. The selected tile’s radius and forces follow its integrated position. At 20 simulated days the rim tile has fallen from 0.688 to 0.64390 AU. The symmetric release produces a fairly orderly collapse.

Switch back to **Compliant** to launch a new trial. The dry mass is 1,329.59 kg, the reviewed aged insertion ceiling. At the mature aged rim the tile loads about 30.6 kg of ballast. Its two forces then balance at about 17 N each. The CAD tile would need to shed 747.50 kg, or 36.0% of its dry mass, to meet the insertion ceiling. The compliant case assumes that redesign succeeds. The project’s physical admission gate remains open. [Exhibit budget](../../engine/exhibit/exports/budget.md) · [Phase 3 gate](../../engine/exhibit/exports/GATE_PHASE3.md)

## Open it locally

From the repository root, run the following command and open **Live swarm simulation** on the exhibit entrance. The server binds to the local computer. A WebGL2 browser loads the simulation, the module worker and three.js from the repository. The checked-in parameter ledger is ready to use. [Exhibit entrance](http://127.0.0.1:8175/web/) · [Direct simulation](http://127.0.0.1:8175/web/sim/)

```sh
python3 -m http.server 8175 --bind 127.0.0.1
```

- Drag to orbit, scroll or pinch to zoom, and click a foil or collector to inspect it. The inspector also has a population selector and previous/next buttons. Its CAD link opens the detailed hardware exhibit.
- Switch on the mirror force map to colour each tile by β, its outward radiation force divided by its inward gravitational force. Move the dry areal density slider to try intermediate designs. At **1.360 g/m², aged**, some rings can still hover while others fall.
- Pause to hold the clock. Use real time, one or five days per second, or one year per second for resolved trajectories. A design or optical change starts a fresh release. Camera changes preserve the experiment. Visitors with reduced motion enabled start paused.
- Open **Stellar drift** or select a kyr/s or Myr/s rate for the long-term experiment. It has its own clock, starting from rest. Scrub the full cap to 10 Myr, or choose the separately traced travel cap to see acceleration reverse halfway. Return to System view to resume the saved local epoch.

## What the marks represent

| Population | On screen | Physical interpretation |
|---|---:|---|
| Mirror engine | 2,212 integrated bodies | All 64 equal-solid-angle ring bins, sampled at roughly every other exhibit sector. Each ring carries 1/64 of approximately 4.077 × 10¹⁶ real tile equivalents. Each representative’s weight is that ring population divided by its sample count. |
| Dyson collectors | 3,072 integrated bodies | One mark represents one 2,591.90 kg wet v2 spacecraft with 625 m² of PV. Each starts at 0.65 AU at the pressure-free circular speed. Twelve illustrative inclined lanes make the separate orbits visible. |
| Sun and Earth | One luminous disk and one orbit marker | The local view follows the Sun. Stellar displacement is measured along the thrust axis relative to an initially comoving unforced Sun. Earth follows a circular 1 AU guide tilted 7.25° relative to the solar equator. |

Centre distances use a common AU scale. Glyph widths are exaggerated by 1.75 million for tiles and 36 million for collectors. The Sun’s visible diameter is enlarged 18 times. Surface contact uses its physical radius. The Earth dot, labels, starfield and solar texture are illustrations. Dotted release circles and the short descent lines on failure connect the original formation to current positions. A collector’s station-keeping readout gives the separate v2 clear-lane planning budget. It requires 226.43 m/s of the available 272.92 m/s. Local particles fly freely. [Ring geometry](../../engine/exhibit/exports/rings.json) · [Collector operating budget](../../swarm/satellite/v2/out/budget.md)

## How the forces work

The browser uses a Float64 kick–drift–kick leapfrog in a module worker. Each sample has its own Cartesian position, velocity, effective gravity and contact state. At each kick the worker evaluates the inverse-square acceleration at that position. It subtracts the acceleration of the moving solar origin once. The maximum step is six hours. Smaller limits follow the local gravitational and crossing times during infall. The drift is bisected at first contact with the photosphere. Time rates set the requested physical interval between worker updates. Three.js receives positions in AU after integration. The Sun’s axial momentum and displacement use the two gravitational kicks from each tile, including their times within the frame. [Browser physics](../../../web/sim/physics.mjs) · [Worker](../../../web/sim/worker.mjs)

The starting photon pressure is the solar luminosity divided by 4πr²c. For one face with incidence cosine μ, specular fraction s and Lambertian diffuse fraction d, the radial multiplier per physical face area is μ[(1−s) + 2sμ² + (2/3)dμ]. Opposed folds cancel the eastward momentum. The fixed and steering fractions have separate normals, the ±1° fold, the small ring-dependent bias, and the meridional vane command. The v5 solar reflection model is specular. A generated per-ring correction supplies the difference between the point-source calculation and the released finite-disk, returned-light and two-face thermal result. The code holds those coefficients fixed during a release and scales pressure with live distance. An off-design cloud, partially failed cap or changed density would require a new optical/IR transport solve for higher fidelity. [Optical producer](../../engine/cap_v5/calcs/transport.py) · [Pressure replay](../../engine/exhibit/exports/photon_flow.json)

Radial equilibrium sets the **operating** mass from pressure × area / local gravity. Dry hardware can load between zero and 120 kg of ballast at release. The live model uses a continuous ballast allowance, an idealization of the CAD’s 1 kg slugs. The meridional trim starts at the released vane angle, cancels the small residual using a local interpolation toward the appropriate reviewed stop, and obeys the ±5° limit. The released tables retain 87.9% minimum collective steering reserve fresh and 80.7% aged. This is steady-state trim, with radial sun tracking. Servo lag, discrete mass handling, six-axis attitude motion, flexible booms and disturbance rejection still need engineering validation. The equilibrium is neutral. No position spring pins a tile to its release radius. [Reviewed operating tables](../../engine/cap_v5/out/cap_v5.json) · [Control and structural screens](../../engine/exhibit/exports/panel_screens.json)

For collectors the generator extracts an effective radial pressure coefficient from v2’s flight-budget β at the mass with growth and the projected PV area. This packages its canted wings, ancillary surfaces and vane bias. The worker applies flux × projected area × coefficient to the installed wet mass, giving β ≈ 0.000161874. Light pressure changes their orbits even though the perturbation is small at this display scale. The mirror age switch ages the mirror optics alone. [Collector flight calculation](../../swarm/satellite/v2/analysis/mechanics.py) · [v2 budget](../../swarm/satellite/v2/out/budget.json)

### Why a failed engine can still pull on the Sun

**Sustained engine thrust** sums the northward gravitational reaction of supported tiles, weighted by real tile equivalents. It includes the reviewed direct solar recoil correction in proportion to supported area. Under full hover this recovers the v5 escaping-photon momentum result. Loss of hover removes a tile from sustained thrust at release.

**Local Sun acceleration** also includes the instantaneous gravitational attraction of the falling material. That attraction can rise as the debris gets closer. At photospheric contact the model transfers the sample’s axial momentum to the Sun and retires the sample. The Sun retains the impulse it has received. The calculation holds solar mass fixed, retains axial symmetry in the reaction, and approximates impact as perfectly inelastic. Fragmentation, vaporization and the optical field inside a collapsing cap remain open. The model omits tile collisions, collector eclipses, planetary gravity and Galactic motion. The nominal cap and sparse collectors share a solar irradiance field.

### Million-year clock

Full-cap drift extends the current supported thrust with constant acceleration. For the 34.25° travel cap the program uses the separately traced ring loadings to determine the supportable share of that cap’s axial force. Partial coverage uses a linear occupancy approximation. The trajectory starts from rest. Its continuous-push branch integrates x = ½at². Its travel branch uses two equal time legs with an ideal instantaneous reversal and total duration 2√(D/a). The chart stops at the endpoint. Its new clock projects sustained operation from rest and excludes transient infall momentum. The particle worker holds its local snapshot throughout. A real reversal and interception of a moving star remain open. [Mission trace](../../engine/exhibit/exports/mission_trace.json)

## Reproduce the inputs and tests

Run the following from the repository root. The generator records each input’s source file and key, plus the formula and inputs for derived coefficients. The app uses the checked-in ledger and the collector viewer’s vendored three.js. Upstream REBOUND provides Emscripten browser examples with example-specific C entry points. I used a local JS kernel for the custom forces and offline worker. Python runs the independent REBOUND/IAS15 and REBOUNDx checks. [Generated source ledger](../../../web/sim/data/parameters.json) · [Upstream REBOUND browser example](https://rebound.hanno-rein.de/c_examples/prdrag/)

```sh
design/.venv-dyson/bin/python -B design/sim/live/generate.py
PYTHONDONTWRITEBYTECODE=1 design/.venv-dyson/bin/python -B -m pytest -q -s -p no:cacheprovider design/sim/live/tests
```

The tests use PyYAML, NumPy, SciPy, pytest, Node, Playwright Core and a local Chromium executable. Set `PLAYWRIGHT_MODULE` or `CHROME_BIN` for installations elsewhere. The physics reference uses SciPy DOP853 when Python REBOUND is unavailable. The browser test starts a temporary loopback server, runs the production page, and refreshes the five PNGs. [Measured results](TESTS.md) · [Screenshots](screens/)
