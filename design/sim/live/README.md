# Moving the Solar System

Open the local exhibit at `/web/sim/`. Next and Back, the left and right arrow keys, and the six chapter buttons move through collection, power delivery, exhaust, recoil, planet orbits and comet steering. The journey card opens a free camera. Drag to orbit, scroll or pinch to zoom, or choose a chapter to fly there with the free camera. Open **For engineers** for the hardware inspector, live forces, collected-power ledger and further reading.

From the repository root, serve the site on loopback.

```sh
python3 -m http.server --bind 127.0.0.1 8000
```

[Open locally](http://127.0.0.1:8000/web/sim/)

## Where the collected sunlight goes

The denominator is the **3.011307192453204 × 10²⁶ W of sunlight collected at full thrust** in the active design. The generator checks that the three customer loads sum to this value. Each load includes the energy lost while converting and delivering its share.

| Use | Collected power (W) | Share |
|---|---:|---:|
| Polar beam system | 2.4410914557794994 × 10²⁶ | 81.06% |
| Planet control | 5.6614320293580985 × 10²⁵ | 18.80% |
| Comet shepherds | 4.072533737894763 × 10²³ | 0.14% |
| Separate computing and other unassigned uses | 0 | 0% |

The polar lasers emit **1.78981 × 10²⁶ W**, or **59.44%** of all collected sunlight, after the assumed 78% conversion to electricity and 94% conversion to coherent light. The assumed 97% optical delivery brings **1.73611 × 10²⁶ W**, or **57.65%**, to the polar patch. The 5% installed reserve sits above the operating budget. The design assigns no separate general-purpose computing load. It gives no split for the electronics embedded in each customer's hardware. [Active design, sections active.escape and active.swarm](../../engine/caplan/exports/caplan_design.json)

The live profile supplies the departure force, exhaust axis, dispatch history and upper bound of 2.20774 × 10²⁶ W emitted by all beam services combined. The swarm requirements export supplies the reference collector aperture and documents an earlier outflow case with a different power budget. The generator takes all three full-thrust customer allocations from the active design. [Live profile](../../engine/caplan/exports/sim_params.json) · [Swarm requirements](../../engine/caplan/exports/swarm_requirements.json) · [Generated field provenance](../../../web/sim/data/parameters.json)

## What moves

The worker starts at the J2000 elements and directly integrates to the end of the 20-year departure ramp before showing the first frame. At that point the Sun is already expelling gas toward solar north. The modeled system moves toward solar south. The guide runs at two simulated days per real second with no public clock controls. Navigation and opening the drawer preserve the worker state. The integrator limits each direct substep to one day. The Sun and all eight planets interact gravitationally. A second reference system supplies targets for the bounded feedback law. The active model uses optical momentum exchange for the rocky planets and powered jets for the giants to provide shared acceleration and orbital corrections. [Worker](../../../web/sim/worker.mjs) · [Active integrator and control law](../../../web/sim/outflow.mjs)

The model travels **4.37 light-years in 1.19 million years, including braking**, along the solar axis. The drive changes poles when braking. The exhibit depicts departure. The existing long-trip hybrid and the historical engine kernels remain available to the numerical regression suite. [Mission export](../../engine/caplan/exports/sim_params.json) · [Physics tests](tests/)

## Reading the pictures

- The bright collector and the relay, receiver and shepherd close-ups use the released hardware meshes. The surrounding swarm samples whole-Sun coverage. The sample panels move along inclined circular lanes at the reference shell’s orbital frequency. The eight-degree equatorial band stays clear of active collection. Orbital lines and enlarged hardware illustrate placement and collecting area. [Hardware preparation](prepare_hardware.mjs)
- Infrared beams appear blue for visibility. They converge on a heated patch at the pole. Gas leaves the patch and carries momentum away. The color, particle pace, brightness, arrow lengths and enlarged hot spot help the eye follow the action.
- The recoil close-up magnifies the change in the integrated travel distance since the camera arrived. The dotted ruler provides a fixed reference while the camera gradually follows the Sun.
- Planet directions, distances and orbit curves follow the worker. Display radii use a logarithmic distance scale. The blue arrows point from each planet toward the Sun and show solar gravity. The nearby hardware stands for the powered planet-control equipment.
- The comet close-up illustrates how a local shepherd changes a path. The two traces show an uncorrected direction and an exaggerated deflection. The scene uses representative bodies. The nine-body integration covers the Sun and planets.
- The design assumes future laser, plasma and planet-control technology. Solar exposure, force transfer to planets, the actual comet inventory and coverage, and stellar and climate response remain open. [Engineering gate](../../engine/caplan/exports/gate_D.json)

## Reproduce the ledger, checks and images

```sh
design/.venv-dyson/bin/python -B design/sim/live/generate.py
PYTHONDONTWRITEBYTECODE=1 design/.venv-dyson/bin/python -B -m pytest -q -p no:cacheprovider design/sim/live/tests
PYTHONDONTWRITEBYTECODE=1 design/.venv-dyson/bin/python -B design/sim/live/tests/test_browser.py
```

The last command opens a single Chromium instance on loopback and records the seven desktop plates at 1920 × 1080 and the phone plate at 412 × 844. Set `CHROME_BIN` and `PLAYWRIGHT_MODULE` for alternate local installations. [Test record](TESTS.md) · [Scene-by-scene visual review](STORY_REVIEW.md) · [Screenshots](screens/)
