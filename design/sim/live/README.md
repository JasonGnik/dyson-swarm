# Moving the Solar System

Jason, the simulator opens with the laser solar outflow running. Choose **Polar plume** to see the swarm illuminate the gas. As the gas leaves, the Sun recoils. Each planet gets a small push of its own. At the midpoint the engine switches poles, and the Solar System slows to a stop after **4.37 light-years in 1.190 million years**. The trip follows the solar axis. Alpha Centauri’s separate marker shows the bearing and range to the fixed star benchmark. [Open the local simulator](http://127.0.0.1:8175/web/sim/)

Select **v1 Mirror cap (47 Myr)** to compare the same travel distance. The fresh cap takes 46.64 Myr. At corresponding points in the two journeys v2 covers distance about **39 times faster**. From launch, distances at equal elapsed times follow the acceleration histories. The 39× figure compares trip-average speeds.

At **1 year / s**, the Sun and all eight planetary systems interact gravitationally. **Planet control forces** shows the magnitude of each applied force in newtons. Green arrows give their directions. **Comet shepherds** shows the planned fleet and survey inventory. The display uses the published population budget. Actual coverage, planet force transfer, radiation dose and climate response remain open. [Run D engineering gate](../../engine/caplan/exports/gate_D.json)

Use the mission slider or a rate of **1 kyr / s** or faster to see the long journey. In v2 hybrid mode, the reference planets follow Kepler ellipses and ideal trim carries the driven planets along their mass-scaled target orbits. The displayed phases are illustrative. Return to a slower rate to resume mutual gravity.

## The mirror and collector exhibits

Open **Dyson swarm** and drag to look above and below the Sun. The collectors supply their own computers and orbit on both sides of the solar equator. The kilometre foils hover over the north pole on sunlight. Their collective gravitational pull, together with the change in solar radiation recoil, produces the engine thrust. The engine draws zero electrical power from the collectors. Click either kind of spacecraft to inspect its forces and hardware.

The public exhibit assumes each mirror meets its 1,329.59 kg dry-mass allowance. **Fresh** and **Aged** change the mirror optics and restart the experiments. The full-cap and narrow travel-cap profiles each use their own v5 optical solution. Only the compliant tile is selectable. Tested: the as-drawn 2,077 kg tile is too heavy for sunlight to hold and falls sunward; only the compliant design is shown. [Tile mass budget](../../engine/exhibit/exports/budget.md)

## Start locally

From the repository root, start a loopback server and open the exhibit link above. All simulation data and graphics libraries load from the repository. Three.js renders the exhibit with WebGL2. Reduced-motion visitors start paused and camera changes take them directly to the selected view.

```sh
python3 -m http.server 8175 --bind 127.0.0.1
```

## Camera views

Use the five illustrated buttons beneath the clock. A camera change preserves the mission epoch. The swarm and mirror use the existing separate local clock. Pause to inspect a particular arrangement. The minus button beside **Flight controls** widens the projection on desktop.

| Camera | What to look for |
|---|---|
| Solar system | Saturn’s ring shadow and the day/night boundary on the giants. The camera tracks Saturn’s changing longitude. Turn off **Follow the moving system** for a wide launch-frame view of the outer orbits and accumulated drift. |
| Polar plume | The active pole, relay optics and shafts converging on the footprint. The Run D profile starts with zero flow. Move the mission slider partway into either thrust leg to see the jet at full dispatch. |
| Swarm close-up | The Sun behind an installed collector. This backlit view exposes the blanket backs, bus and transverse radiator leaves. Drag to orbit around the selected article. The next/previous controls change the article. |
| Mirror cap | The near side of a kilometre foil and successive bands of hovering mirrors. Drag to change the grazing angle or use the inspector’s CAD link for the ten-metre bay and service hardware. |
| Planets traveling | Earth and its receiver ride with the translated system. The camera looks towards the fixed Alpha Centauri benchmark. Its sky bearing and range change along the polar journey. |

The **Dyson swarm** and **Mirror thruster** tabs open wide, pickable formations. In the flight controls, **Planet control forces → Inspect Earth’s receiver** and **Comet shepherds → Inspect a shepherd** frame the other two Run D assemblies. Their placements represent the released control and population budgets. The worker supplies the planet positions and force directions. Individual relay and comet trajectories are illustrative.

### Rendering scale and quality

The local hardware positions use AU. The collector’s complete 62 m envelope and its 52.1 m PV span share the ×52 million enlargement. Tile widths use ×1.75 million and the solar diameter uses ×18. The local scale bar gives the length at the camera target’s depth. The flight camera uses logarithmic orbital spacing, individual planet enlargements and a separate scale for interstellar translation.

The near meshes retain the installed-scene triangles, materials and UV atlases from the source CAD. The mid meshes cluster vertices within each material. Instancing reuses both versions across the population. Projected screen width controls overlapping detail levels, including a soft point for a distant article. The selected visible article has priority within the near-detail budget. The high-detail collector has 207,204 triangles and the kilometre tile has 99,128. The other three articles have about 9,000 each. The cap, ring-patch, joint-detail and fusion-station releases serve their respective CAD exhibits. [Hardware preparation](prepare_hardware.mjs) · [Collector](../../../web/collector/) · [Mirror](../../../web/engine/) · [Run D](../../../web/caplan/)

The photosphere combines a luminance map with animated fine granulation, an evolving larger-scale cell pattern, limb darkening and a chromospheric rim. Streamers and loop strands extend beyond the limb. The pale continuum is graded for the Sun’s approximately 5,772 K effective temperature. The warmer limb, visible infrared paths and exhaust colours are display treatments. Jet length scales with terminal speed over the time needed to cross eight solar radii at the reference exhaust speed. The colour grade cools along each parcel’s path and includes scattered photospheric light at its footpoint. Density responds to the instantaneous escaping mass flow. The atmosphere and illumination are illustrative. [IAU nominal solar temperature](https://www.iau.org/static/resolutions/IAU2015_English.pdf)

The default renderer uses an HDR half-float buffer, bloom and ACES filmic output. Sustained slow frames reduce pixel ratio and particle count, then disable post-processing. A paused view redraws on camera motion, new state, resize or completed asset loads. Append `?quality=low` or `?quality=test` to start on the fast path. The local photography harness uses `?quality=high` to hold exposure quality fixed. [Visual test record](TESTS.md) · [Visual review](VISUAL_REVIEW.md)

### Asset credits

- Solar System Scope / INOVE supplied the eight planet maps, Earth clouds, Saturn ring opacity, solar imagery and Galactic panorama under CC BY 4.0. Local derivatives resize and recompress the maps, isolate solar luminance and median-filter the panorama beneath the resolved stars. The offline preparation script also accepts a mirror of the same texture collection. [Original textures](https://www.solarsystemscope.com/textures/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [Mirror](https://github.com/GemB1123/gemb-planet-textures) · [Preparation](prepare_sky.py)
- David Nash / Astronomy Nexus compiled HYG 4.1. The local 8,920-row extract retains apparent magnitude ≤6.5, J2000 RA in hours, declination in degrees, B−V and Hipparcos ID. Missing colour indices receive a solar-colour display default. The adapted catalog is distributed under CC BY-SA 4.0. The viewer rotates equatorial coordinates into ecliptic or local solar axes. Alpha Centauri A is HIP 71683 at 14.660765 h, −60.83398°. [HYG documentation](https://github.com/astronexus/HYG-Database/blob/main/hyg/README.md) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) · [Local extract](../../../web/sim/assets/hyg-bright.json)
- Three.js r187 and its post-processing addons are MIT licensed. The GLTFLoader uses the existing local meshoptimizer decoder. The five camera thumbnails are crops of this simulator. [Three.js license](../../../web/sim/vendor/LICENSE) · [meshoptimizer license](../../../web/collector/vendor/meshoptimizer/LICENSE.md)

## Run D physics and instruments

The generator imports `profiles.active`, the regulated Earth irradiance budget and the four open gate items. Each entry records its source file and JSON key. The worker integrates the signed, piecewise-linear acceleration to obtain velocity and displacement along the first-leg axis. The 20-year ramps cover launch, pole handover and cutoff. The velocity at cutoff is zero to floating-point precision. [Generator](generate.py) · [Source profile](../../engine/caplan/exports/sim_params.json)

The direct solver advances a driven system and an unforced twin side by side in translating axes. Both use the 36 mutual gravity pairs and the leading solar relativistic correction with reflex. The reference Sun loses mass naturally. In the driven model the Sun and giants also retain a fraction x = exp(−∫|a|dt / u), where u is the projected exhaust speed. Rocky system masses stay fixed. The target positions scale by the cube root of x, with a separate correction to the Sun’s reflex motion. The worker differentiates the targets, adds position and velocity feedback, clips the trim vector to each body’s rating and adds signed common acceleration. Gravity and the solar trim command both act on the Sun. The UI’s Sun common acceleration reports the dispatch term. [Run D worker kernel](../../../web/sim/outflow.mjs) · [SI control evaluator](../../engine/caplan/analysis/active_profile.py)

**Solar material recoil** equals the escaping kg/s times terminal speed times the axial projection. Rocky optical tugs return momentum to the Sun. Subtracting that counterimpulse gives the Sun’s common net force. Giant planets supply common force with atmospheric exhaust. The live force magnitudes also include the orbital trim. Earth’s annual irradiance envelope compares the driven orbit with its same-age twin, using inverse-square annual-mean flux, the exported stellar-response and leakage bounds, shade and supplement limits, and tracking error. The cloud readout uses the Run D inventory throughout the trip. [Engineering and climate budgets](../../engine/caplan/exports/caplan_design.json)

**Inspect solar pole** enlarges the photosphere and compresses the 0.20 AU swarm shell. Beam paths use visible cyan for infrared. Particle density varies with solar flow and the time of flight uses the terminal speed. The drawing compresses the plume length and enlarges its parcels. The overview shows the opposite push vector and the Alpha Centauri bearing. Open **Planet control forces** to see the green force vectors. The flight panel reports the distance left along the solar axis. [Hardware viewer](http://127.0.0.1:8175/web/caplan/)

## Mirror-cap flight instruments

| Instrument | What it measures |
|---|---|
| Engine thrust and Sun acceleration | Signed axial force and its direct acceleration on the Sun, F/M☉. Negative values identify the braking leg. The smaller system-drift figure uses F divided by the mass of the Sun and all eight planetary systems. Planetary gravity also moves the Sun around their common centre of mass. |
| Distance traveled and speed | Engine-driven displacement and speed of that centre of mass relative to its initially comoving, unforced trajectory. The distance appears in km, AU and light-years. It excludes the distance each body travels around its own orbit. |
| Sun’s path and push arrow | The trail follows the projected Sun, including its reflex motion around the centre of mass. The arrow follows the projected thrust axis and reverses during ideal braking. |
| Alpha Centauri | A bearing indicator at the edge of the map and the three-dimensional distance remaining to a fixed benchmark. The travel cap aims along the project’s Alpha Centauri direction. The full cap pushes along solar north, so its distance to the star increases. |
| Scales | Orbital radii are logarithmically compressed. The interstellar translation uses its own scale, which widens on long continuous pushes. The Sun, planets and arrow are enlarged. The star indicator shows direction, with distance printed beside it. |

### Two mirror-cap operating modes

| From rest | v5, Sun alone | Live Sun + planets |
|---|---:|---:|
| Full 75° cap, fresh, distance after 10 Myr | 1.187006 ly | 1.185415 ly |
| Full 75° cap, aged, distance after 10 Myr | 1.157170 ly | 1.155619 ly |
| 34.25° travel cap, fresh, time to 4.37 ly | 46.605324 Myr | 46.636582 Myr |
| 34.25° travel cap, aged, time to 4.37 ly | 47.213832 Myr | 47.245497 Myr |

The live system receives the same external force as v5. Its acceleration is 0.99865997 times the Sun-only value because of planetary inertia. Both travel profiles reverse at 2.185 ly and reach 4.37 ly at rest. Whole-cap continuous push runs for up to 100 Myr. **Mission time** seeks from launch using the hybrid model. Opening **Displacement over the mission** shows the profile and the current position. The benchmark assumes an immediate change in thrust direction, a fixed destination, and no Galactic potential or relative stellar motion. [v5 mission trace](../../engine/exhibit/exports/mission_trace.json) · [Project thrust axes](../../engine/cap_v5/calcs/planet_screen.py)

### Mirror-cap orbital dynamics

The nine massive bodies start from the J2000 ecliptic elements. Earth represents the Earth–Moon barycentre and giant-planet masses include their satellites. The generator extracts the existing project transcription of JPL Table 1 and DE440 system gravity parameters into the offline ledger. It uses the elements at the starting epoch only. [Project input](../../sim/nbody.py) · [JPL approximate elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html) · [JPL gravity parameters](https://ssd.jpl.nasa.gov/astro_par.html)

At rates through one year per second a Float64 velocity-Verlet integrator evaluates all 36 gravitational pairs, in AU and Julian days, with a maximum step of one day. The engine applies an external force to the Sun alone. Subtracting the common acceleration from all nine bodies keeps their stored coordinates near the centre of mass. The worker separately integrates the centre-of-mass translation exactly for each constant-force leg. The equivalent relative acceleration of every planet with respect to the Sun includes the full opposing engine term. Splitting the coordinates preserves orbital precision after light-years of travel. [Solar System kernel](../../../web/sim/solar.mjs)

At kyr/s and above the worker takes each planet’s current Sun-relative position and velocity, derives its instantaneous ellipse, and advances its Kepler phase analytically. Those ellipse shapes and planes stay fixed during that interval. The Sun’s reflex position is reconstructed from all eight mass-weighted positions. Returning to a slower rate resumes mutual gravity from those positions and velocities. The hybrid demonstrates transport across millions of years. It omits secular exchanges, resonances and accumulated engine perturbations to the orbital elements during that interval. Its phases are illustrative. [Worker](../../../web/sim/worker.mjs)

## The hardware views

The swarm and mirror tabs share a local clock and the 75° north cap. Switching between the flight and hardware views preserves each experiment’s epoch. Choosing a high warp in a hardware view opens the flight map. A mission or optics change starts from launch. The local tabs enlarge the solar diameter by 18, tile width by 1.75 million and collector span by 52 million. Centre distances there use a common AU scale.

**The collectors.** Each of 3,072 wet v2 craft has its own integrated Cartesian state. Sixty-four equally spaced craft start in each of 48 planes with different nodes and distinct circular radii. Launch speeds include the small reduction in effective solar gravity from photon pressure. The local worker adds direct and indirect gravity from a second copy of the nine-body solver at the hardware clock. Collector gravity has negligible effect on the massive bodies. The inspector’s propellant budget belongs to the v2 reference orbit at 0.65 AU. [v2 collector budget](../../swarm/satellite/v2/out/budget.md)

Twelve planes sample the reviewed simultaneous-operation band at 0.82–0.94 AU and 2–12° ecliptic inclination. Thirty-six planes at 1.08–1.30 AU illustrate the whole-sky expansion, reaching 84° ecliptic inclination. Choice of ascending node also keeps the planes outside the solar north polar corridor. Each radius has one plane. The smallest nominal inter-plane radial spacing exceeds the 2 km comparative traffic pitch. All launch orbits lie outside the 0.688 AU cap, clearing the paths between the photosphere and the mirrors, including the inward reflected rays. Escaping light can reach exterior collectors. The high-inclination expansion has no simultaneous-operation optical or thermal qualification. Numerical free flight does not enforce long-term traffic slots. [Concurrent operating limits](../../swarm/architecture/round2/design.md) · [Wide-inclination expansion and polar corridor](../../swarm/architecture/round1/design.md)

**The mirrors.** The local view integrates 2,212 representative particles across 64 equal-solid-angle rings. Each ring represents an equal share of the physical area. Sunlight pressure includes the released finite-disk, returned-light and thermal corrections. Ballast between 0 and 120 kg balances the radial load on each tile. The trim uses the released meridional vane command and ±5° stops. The public hover assumes ideal compensation for motion of the solar origin and planetary tides. No position spring sets a tile’s radius. The local engine diagnostic weights supported samples by real tile inventory, sums their axial gravitational pull, and adds the reviewed solar recoil correction. In the nine-body mission the corresponding released thrust is applied once to the Sun. Hardware samples carry no independent gravitational mass in that integration. [Optics and trim kernel](../../../web/sim/physics.mjs) · [Ring geometry](../../engine/exhibit/exports/rings.json) · [Optical forces](../../engine/exhibit/exports/photon_flow.json)

Tile redesign, discrete ballast handling, closed-loop attitude control, collision recovery, and high-latitude collector heat loads remain engineering questions. Model hover assumes the mass allowance can be achieved. [Physical admission gate](../../engine/exhibit/exports/GATE_PHASE3.md)

## Reproduce the inputs and tests

```sh
design/.venv-dyson/bin/python -B design/sim/live/generate.py
PYTHONDONTWRITEBYTECODE=1 design/.venv-dyson/bin/python -B -m pytest -q -s -p no:cacheprovider design/sim/live/tests
```

The suite runs the production JavaScript kernels under Node, checks selected trajectories independently with REBOUND/IAS15 or SciPy, and opens the production page and worker in local Chromium. It saves its regression captures under the live simulator’s screens directory. Set `PLAYWRIGHT_MODULE` and `CHROME_BIN` if Playwright Core or Chrome are installed elsewhere. [Test record](TESTS.md) · [Screenshots](screens/)

The photography command starts a temporary loopback server and writes the six `after_*.png` plates. All desktop plates are 1920 × 1080. The mobile plate places three actual 412 × 844 responsive captures side by side on a 1920 × 1080 sheet.

```sh
PYTHONDONTWRITEBYTECODE=1 design/.venv-dyson/bin/python -B design/sim/live/tests/test_browser.py
```
