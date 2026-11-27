# Lunar seed, Mercury bulk production and asteroid supplies

Stage 0 uses a Starship lunar cargo mission under SpaceX's advertised up-to-100 t design target with orbital refilling. The published upper payload gives 1 flight for the bare seed. At the illustrative 75000.0 kg usable payload the seed takes 2 landed flights. Packaging, offload, power, spares and refilling still need a flight manifest. Regolith electrolysis can supply aluminum and silicon feedstock. A lunar mass driver launches kits to transfer vehicles. Stage 1 uses SEP for non-sail cargo and solar sails for compatible kits. Stage 2 uses Mercury surface escape followed by solar sailing to the working swarm. Asteroids are candidate sources of selected metals and volatile consumables.

| Quantity | Value | Unit | Script |
|---|---:|---|---|
| Lunar driver kinetic / electrical | 2.83 / 3.54 | MJ/kg | 05_logistics |
| Earth–Mercury Hohmann Δv / coast | 17.14 / 105 | km/s / day | 05_logistics |
| Seed SEP propellant / sail spiral proxy | 79.1 / 264 | t / day | 05_logistics |
| Mercury driver kinetic / electrical | 9.03 / 11.3 | MJ/kg | 05_logistics |
| Mercury–swarm Hohmann Δv / sail spiral proxy | 0.778 / 4.22 | km/s / day | 05_logistics |
| Asteroid campaign / station-inclusive allocation | 1e8 / 8.14e19 | kg | 05_logistics |

The circular heliocentric result resolves the research's approximate 16.5 km/s estimate. SEP propellant assumes 3,000 s specific impulse and excludes tanks, refilling, thrust time, escape geometry and Mercury capture or landing. Sail estimates assume circular SRP-adjusted endpoints and 20% tangential use of characteristic acceleration. Trajectory, feathering, plane change and local patching are UNVERIFIED. The short Mercury leg is a timescale estimate. At Mercury’s mean radius, the circular SRP state starts 6.206 km/s slower than the circular gravity reference. Surface escape alone supplies zero hyperbolic excess. Integrate the handoff from the launch state across Mercury release epochs and orbital inclinations. Factory-scale electrolysis, mass drivers and asteroid specialty supply are UNVERIFIED. The far-future station allowance alone would require industrial-scale asteroid extraction.

[Outputs](../calcs/out/05_logistics.json) · [SpaceX lunar cargo target](https://new.spacex.com/humanspaceflight/moon) · [NASA ISAM and lunar simulant processing](https://ntrs.nasa.gov/citations/20250008988) · [Armstrong and Sandberg §4](https://doi.org/10.1016/j.actaastro.2013.04.002)
