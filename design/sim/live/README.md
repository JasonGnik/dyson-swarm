# Moving the Solar System

Open **Solar System** to watch the engine move the Sun. The planets follow because they feel its gravity. Leave the clock at **1 year / s** to see the planets orbit, then choose **5 Myr / s** to see the system cross interstellar space. The arrow shows which way the engine pushes. Halfway to Alpha Centauri it turns around to brake, while the Sun and planets keep traveling toward the destination. Switch off **Follow the moving system** to watch them move away from the launch point. [Open the local exhibit](http://127.0.0.1:8175/web/sim/)

Open **Dyson swarm** and drag to look above and below the Sun. The cyan crosses collect sunlight for their own computers. They orbit on both sides of the solar equator. The gold squares are mirrors held over the north pole by sunlight. Their collective gravitational pull, together with the change in solar radiation recoil, produces the engine thrust. The engine draws zero electrical power from the collectors. Click either kind of spacecraft to inspect its forces and hardware.

The public exhibit assumes each mirror meets its 1,329.59 kg dry-mass allowance. **Fresh** and **Aged** change the mirror optics and restart the experiments. The full-cap and narrow travel-cap profiles each use their own v5 optical solution. Only the compliant tile is selectable. Tested: the as-drawn 2,077 kg tile is too heavy for sunlight to hold and falls sunward; only the compliant design is shown. [Tile mass budget](../../engine/exhibit/exports/budget.md)

## Start locally

From the repository root, start a loopback server and open the exhibit link above. All simulation data and graphics libraries load from the repository. The flight map uses Canvas 2D. The two hardware views use WebGL2. Reduced-motion visitors start paused.

```sh
python3 -m http.server 8175 --bind 127.0.0.1
```

## Read the flight instruments

| Instrument | What it measures |
|---|---|
| Engine thrust and Sun acceleration | Signed axial force and its direct acceleration on the Sun, F/M☉. Negative values identify the braking leg. The smaller system-drift figure uses F divided by the mass of the Sun and all eight planetary systems. Planetary gravity also moves the Sun around their common centre of mass. |
| Distance traveled and speed | Engine-driven displacement and speed of that centre of mass relative to its initially comoving, unforced trajectory. The distance appears in km, AU and light-years. It excludes the distance each body travels around its own orbit. |
| Sun’s path and push arrow | The trail follows the projected Sun, including its reflex motion around the centre of mass. The arrow follows the projected thrust axis and reverses during ideal braking. |
| Alpha Centauri | A bearing indicator at the edge of the map and the three-dimensional distance remaining to a fixed benchmark. The travel cap aims along the project’s Alpha Centauri direction. The full cap pushes along solar north, so its distance to the star increases. |
| Scales | Orbital radii are logarithmically compressed. The interstellar translation uses its own scale, which widens on long continuous pushes. The Sun, planets and arrow are enlarged. The star indicator shows direction, with distance printed beside it. |

### Two mission profiles

| From rest | v5, Sun alone | Live Sun + planets |
|---|---:|---:|
| Full 75° cap, fresh, distance after 10 Myr | 1.187006 ly | 1.185415 ly |
| Full 75° cap, aged, distance after 10 Myr | 1.157170 ly | 1.155619 ly |
| 34.25° travel cap, fresh, time to 4.37 ly | 46.605324 Myr | 46.636582 Myr |
| 34.25° travel cap, aged, time to 4.37 ly | 47.213832 Myr | 47.245497 Myr |

The live system receives the same external force as v5. Its acceleration is 0.99865997 times the Sun-only value because of planetary inertia. Both travel profiles reverse at 2.185 ly and reach 4.37 ly at rest. Whole-cap continuous push runs for up to 100 Myr. **Mission time** seeks from launch using the hybrid model. Opening **Displacement over the mission** shows the profile and the current position. The benchmark assumes an immediate change in thrust direction, a fixed destination, and no Galactic potential or relative stellar motion. [v5 mission trace](../../engine/exhibit/exports/mission_trace.json) · [Project thrust axes](../../engine/cap_v5/calcs/planet_screen.py)

### What the worker integrates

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

The suite runs the production JavaScript kernels under Node, checks selected trajectories independently with REBOUND/IAS15 or SciPy, and opens the production page and worker in local Chromium. It refreshes all five screenshots. Set `PLAYWRIGHT_MODULE` and `CHROME_BIN` if Playwright Core or Chrome are installed elsewhere. [Test record](TESTS.md) · [Screenshots](screens/)
