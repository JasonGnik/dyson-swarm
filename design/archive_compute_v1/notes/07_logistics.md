# 07 · Logistics and transfers

## Iteration 2 baseline

- Stage the 100 t Mercury seed via 42 Earth launches and two 500 kW tugs. The 10.95-year thrust integral assumes continuous power and circular coplanar endpoints. Real arrival and finite-thrust landing remain unverified.
- Launch 100 kg packets toward 0.55 AU. At aphelion the 725 t pilot needs 37.6 MJ/kg gross, 3.76 GJ per shot, 0.54 MW average over 2 years and at least 41 t of one-way endpoint propellant before tug mass. At 1% inventory, replacement alone asks for 1.96 × 10¹² kg/s gross and 7.39 × 10¹⁹ W of launch power, about 67 billion times the selected orbital link ceiling. The legacy growth peak asks for 3.44 × 10¹⁰ shots/s, or about 2.1 × 10¹² tracks at an assumed shot per track per minute. Launcher, buffers, return fleet and site costs are unpriced. Earth launch proxies span $40–6,490 per net kg with a 50% LEO-to-insertion mass fraction. [Transport outputs](../calcs/out/07_logistics.json), [NASA mass-driver study](https://ntrs.nasa.gov/citations/19790024059), [ESA BepiColombo trajectory](https://www.esa.int/articles/about-us/directorates/science/bepicolombo/journey-to-mercury)

## Archived subsystem study

> The following baseline proposals, numerical tables and interface assumptions are superseded. The original trade rationale and citations are retained for reference.

**Design choice.** Carry the seed in modular solar-electric propulsion (SEP) tugs with separate chemical landers. Treat the fleet count as a sizing case pending a low-thrust trajectory and a lander design. On Mercury, launch compact, acceleration-tolerant feedstock and assemble collectors in orbit. Use sail propulsion after deployment if the collector can expose a reflective surface under thrust.

| Case | Value | Unit | Script |
|---|---:|---|---|
| Circular Earth–Mercury Hohmann | 105.5 flight / 56.75 Earth C3 / 9.61 arrival v∞ / 7.55 capture + 3.12 descent | d / km²/s² / km/s / km/s | 07_logistics.py |
| Minimum total Δv on the 2028 Lambert grid, departing April 4 TDB | 84 flight / 92.29 Earth C3 / 10.90 arrival v∞ / 8.75 capture + 3.12 descent | d / km²/s² / km/s / km/s | same |
| Direct Starship, best Lambert point | 40,449 propellant required for 100 t seed / 1,600 tank capacity | t / t | same |
| Staged SEP, two parallel 50 t deliveries | 12 cargo + 30 tanker launches / 10.95 years thrusting at 500 kW per tug | launches / yr | same |
| Phase 1 collector-only delivery in 10 yr | 5.59 million mass / 0.0177 flow / one 100 kg shot every 94.1 min | kg / kg/s / min | same |
| Mercury escape at 100–1,000 g | 4.25 muzzle / 9.21–0.921 track / 9.03 kinetic and 11.29 electrical / 0.200 mean draw | km/s / km / MJ/kg / MW | same |
| Circular 0.39 AU transfer from Mercury’s actual apsides | 4.77–5.06 muzzle / 2.09–2.91 circularization | km/s | same |
| Circular Mercury to 1 AU | 10.51 muzzle / 7.53 circularization / 8.03 average launcher draw for Phase 1 sized at 1 AU | km/s / km/s / MW | same |
| Sail at 0.01 kg/m², perfect reflection | 0.908 at 1 AU / 5.97 at 0.39 AU / 249 outward spiral / 502 for 30° lag / 46 for 7° plane change | mm/s² / mm/s² / d / d / d | same |

**Near-term physics and engineering.** Izzo/Lamberthub uses Astropy’s offline ephemerides over one 116-day departure window. The patched conics assume aligned impulsive burns from 300 km Earth parking and via 200 km Mercury parking. hapsira/poliastro do not install in this Python 3.13 environment. Direct Starship delivery has no finite cargo/tanker count in this model. SpaceX advertises 100+ t to LEO and 1,600 t tank capacity. Dry mass (120 t), Isp (375 s), net tanker transfer (80 t), and burn allowance (0.5 km/s per powered stage) are scenario assumptions. SEP has flight heritage. The campaign assumes orbital assembly, expendable injection ships, constant power, circular coplanar heliocentric endpoints and near-zero arrival v∞. Mercury’s eccentricity, plane matching, thermal control, long-duration propellant storage, thruster life, and finite-burn landing margins need mission design. [Izzo](https://arxiv.org/abs/1403.2705), [Astropy](https://docs.astropy.org/en/stable/coordinates/solarsystem.html), [Mercury fact sheet](https://nssdc.gsfc.nasa.gov/planetary/factsheet/mercuryfact.html), [SpaceX prospectus](https://content.spacex.com/cms-assets/FINAL_Documents%20and%20Updates/SpaceX%20-%20EU%20Prospectus%20%28Approved%20by%20Bafin%29%20-%20June%205%2C%202026.pdf), [SpaceX vehicle page, tank figure indexed but direct curl unverified](https://new.spacex.com/vehicles/starship), [Dawn ion propulsion](https://ntrs.nasa.gov/citations/20090028789).

**Far-future systems.** The launcher assumes 80% efficiency and no carrier overhead. An escape shot draws 1.13 GJ, so pulse storage matters even at 0.20 MW average. The 0.089 km/s circular-to-circular baseline departure is a reference case. Mercury’s eccentric orbit and the 5.82 km/s impulsive cost of a separate 7° plane change drive the real guidance problem. Sail times are secular estimates from circular orbits with maximum transverse thrust and a 1% raised drift orbit for phasing. The short mean-radius spiral is outside the reliable orbit-averaging regime. Prove sail deployment, reflectance/absorptance, attitude control and Mercury encounter avoidance before counting on self-delivery. [O’Neill’s NASA mass-driver study](https://ntrs.nasa.gov/citations/19790024059), [NASA Solar Cruiser attitude-control study](https://ntrs.nasa.gov/citations/20210000631), [Armstrong and Sandberg](https://pdf.stafforini.com/armstrong-2013-eternity-six-hours.pdf).

**Interfaces.** 01/09 get the seed transport schedule and fleet sizing. 04 supplies downstream efficiency for the Phase 1 mass and flow, currently sized at unity after collector conversion. 02/03 supply packaged load limits, optical properties and temperature envelope. 05/06 supply net packet fraction, production-rate profile, launch power and orbital assembly plan. 08 supplies orbital planes, phasing and encounter constraints. No baseline change proposed.

Reproduce from `calcs/` with `../.venv-dyson/bin/python 07_logistics.py`. See [JSON](../calcs/out/07_logistics.json) and [porkchop](../calcs/out/07_porkchop.png).
