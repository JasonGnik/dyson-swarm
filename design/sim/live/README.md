# Dyson Swarm+

Open `/web/sim/` from a static server at the repository root. The window opens on the operating solar system. Drag to orbit, scroll or pinch to zoom, and use the small target button to return to the current camera.

```sh
python3 -m http.server --bind 127.0.0.1 8000
```

[Open the local exhibit](http://127.0.0.1:8000/web/sim/)

**Start guide** follows the energy from a collector to a relay, the heated pole, escaping gas, the Sun's recoil, planetary orbits and distant comets in six steps. Next, Back and the arrow keys move the camera. Finish shows how braking works. **Field notes** explains the purpose of the highlighted connection. Its object index offers keyboard access to every inspection. The notes start collapsed on phones.

**How we get here** shows a proposed build sequence. Select a step to see its place in the system. The sequence starts with reusable launch, moves to industry on the Moon and near Mercury, expands factories and collector production, places the relay, planet and comet fleets, and ends with ignition. Factory replication, delivery and testing are construction assumptions. The mission clock begins after emplacement.

**Inspection** opens alongside the scene or as a phone sheet. Click an object, its label or its index entry. Drag the model, zoom, or choose a part label to frame a component. The collector also opens its wing cassette, computer tile and hinge. The numbers identify their source field. Escape or the close button returns to the same guide step and camera. Engineering notes in an inspection open its technical chapter.

**Engineering** contains the calculations, original research links, assumptions, full source readings, operating budgets and live forces. The seven subject chapters cover the Sun, collectors, relays, exhaust, helpers, planetary orbits and comet shepherds. The live forces page includes all eight control vectors as force magnitudes. The source ledger identifies the input behind each simulation parameter.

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

The worker starts at the J2000 elements and directly integrates to the end of the 20-year departure ramp before showing the first frame. At that point the Sun is already expelling gas toward solar north. The modeled system moves toward solar south. The simulation runs at two simulated days per real second with no public clock controls. Navigation, inspection and Engineering preserve the worker state. The integrator limits each direct substep to one day. The Sun and all eight planets interact gravitationally. A second reference system supplies targets for the bounded feedback law. The active model uses optical momentum exchange for the rocky planets and powered jets for the giants to provide shared acceleration and orbital corrections. [Worker](../../../web/sim/worker.mjs) · [Active integrator and control law](../../../web/sim/outflow.mjs)

The model travels **4.37 light-years in 1.19 million years, including braking**, along the solar axis. The drive changes poles when braking. The exhibit depicts departure. The existing long-trip hybrid and the historical engine kernels remain available to the numerical regression suite. [Mission export](../../engine/caplan/exports/sim_params.json) · [Physics tests](tests/)


## Reading the pictures

The positions, directions and orbit curves of the eight planets use the direct worker. Logarithmic display radii make both the inner and outer orbits visible. The solar axis points toward the top of the polar view. The recoil camera rolls to put the two opposing motions side by side. The dashed reference stays fixed while magnified integrated displacement moves the Sun.

The swarm samples inclined circular lanes at the reference shell's frequency. Individual sampling panels clear the equatorial exclusion band. The large reference collector and relay heads mark the power route. Cyan lines show the ordinarily invisible light, and a moving point marks its direction. Gas colors, body sizes, separations and visible speeds help distinguish the parts. The comet close-up animates one illustrative nudge alongside the path the comet would otherwise take. The numerical nine-body simulation covers the Sun and planets.

The overview draws simple 3D models, instanced panels and a baked illustrated solar surface in one WebGL pass. On selection, the viewer loads the named assemblies in the original collector and active-control GLBs with the galleries' Meshopt decoder, orbit controls and half-float HDR studio environment. Rendered labels project from the selected source nodes. Solar and planetary inspections use textured spheres. The heated pole has a separate cross-section. A startup without WebGL2 retains the chapter illustrations, text, Engineering reader and pole diagram.

The planetary maps and the grayscale activity atlas come from the released Solar System Scope textures. The solar inspection gives the activity atlas a warm color scale. The overview Sun and sky are procedural illustrations. The studio environment is Greg Zaal's Poly Haven studio, distributed with the collector gallery. The local IBM Plex Mono font includes its SIL license. [Texture source](https://www.solarsystemscope.com/textures/) · [Map preparation](prepare_sky.py) · [Illustration generation](paint_atlas.py)

## Reproduce the ledger, reader and captures

The static release runs without an installation or build. Regeneration uses the project Python environment. The Engineering compiler uses Mistune 3.1.4 at build time. It renders the original Markdown reports and resolves their local reading links into an in-app library. External paper links retain their original destinations. Secondary readings are grouped by identifier and fetched only when followed.

```sh
design/.venv-dyson/bin/python -B design/sim/live/generate.py
python3 -m pip install --no-cache-dir --target /tmp/ds-eng-deps mistune==3.1.4
PYTHONPATH=/tmp/ds-eng-deps python3 -B design/sim/live/generate_engineering.py
design/.venv-dyson/bin/python -B design/sim/live/paint_atlas.py
PYTHONDONTWRITEBYTECODE=1 design/.venv-dyson/bin/python -B -m pytest -q -p no:cacheprovider design/sim/live/tests
PYTHONDONTWRITEBYTECODE=1 design/.venv-dyson/bin/python -B design/sim/live/tests/test_browser.py --posters
```

The last command captures the running exhibit and refreshes seven scene illustrations for startup and graphics fallback. Desktop plates are 1920 × 1080. The phone evidence includes a 1920 × 1080 sheet of actual touch views and a native 412 × 844 portrait. The Clock references are 1440 × 900. The browser runs on loopback with local assets. Set `CHROME_BIN` and `PLAYWRIGHT_MODULE` to select alternate local installations. An existing independent clean checkout can be supplied with `DYSON_FRESH_CLONE`. [Test record](TESTS.md) · [Style study](STYLE_KARDASHEV.md) · [Visual review](KSTYLE_REVIEW.md) · [Screenshots](screens/)
