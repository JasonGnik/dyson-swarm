Rebuilt the stellar-engine baseline in [params.yaml](/workspace/dyson-swarm/design/params.yaml), [DESIGN.md](/workspace/dyson-swarm/design/DESIGN.md), and seven calculation and note pairs. `run_all.py` passed and reproduced all seven JSON files byte-for-byte. The optional mirror and station CAD scripts were absent.

| Case | Thrust | Initial acceleration | Fuel cutoff | Displacement at 10 Myr |
|---|---:|---:|---:|---:|
| S · Shkadov cap | 4.73 × 10¹⁷ N | 2.38 × 10⁻¹³ m/s² | No propellant | 0.384 pc |
| R · Caplan with H return | 2.33 × 10¹⁹ N | 1.17 × 10⁻¹¹ m/s² | 325 Myr | 18.9 pc |
| C · Published Eq. 7 bound | 2.41 × 10²¹ N | 1.21 × 10⁻⁹ m/s² | 3.14 Myr | 1,086 pc |
| C · H-return correction | 6.09 × 10²⁰ N | 3.06 × 10⁻¹⁰ m/s² | 12.4 Myr | 508 pc |

Displacements are straight-line estimates that ignore the Galactic potential. [Full case table](/workspace/dyson-swarm/design/calcs/out/03_cases.json)

- **Case R** lifts 7.77 × 10¹³ kg/s, ejects 1.94 × 10¹³ kg/s, and returns hydrogen at 537 km/s. The model burns 3.94% of lifted helium and requires 2.16 × 10²⁰ kg of station radiators. Lift efficiency remains the top physics unknown. [Engine notes](/workspace/dyson-swarm/design/notes/02_engine.md)
- **Mirror energy** is positive at 101 MJ/kg to build and 335,000 MJ/kg returned to factories at the assumed small-fleet beam share. The film radiates directly. At Case R scale, surface beam power for replacements alone would equal 408 times Mercury’s natural intercepted sunlight. [Energy notes](/workspace/dyson-swarm/design/notes/06_energy.md)
- **Build time** is about 66, 67, and 71 years for S, R, and C mirrors with replacement. The Case R station adds a separate 71-year mass-equivalent estimate. These figures assume a speculative 1.386-year factory doubling time and 99% local mass closure. Power, heat disposal, and import capacity remain open. [Build notes](/workspace/dyson-swarm/design/notes/07_build.md)