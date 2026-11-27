# What the stellar-engine simulations found

The v3 results below are the earlier comparison. The final pre-review snapshot had 81 PASS / 0 FAIL / 8 WARN / 17 KNOWN_LIMIT. [Current engineering case](../review1127/ENG.md) · [Reviewed gallery](../cad/v4/README.md)

## v3 results

**The photon cap supplies all credited thrust.** The simulations follow the light leaving the Sun, the force on the mirrors and the response of the planets. Separate simulations test a station and traffic lanes for a possible future active engine. R and R0 are retired. The earlier tests that led to their retirement appear below. [Case ledger](../calcs/out/03_cases.json) · [Engineering design](../DESIGN.md)

### Statite cap and slope trade

The `statite_cap` v3 run traces the finite solar disk through a slotted 75° cap at 0.688 AU. It follows reflected rays that return to the Sun and rays that escape. It also counts heat radiated from both faces of the film. The table uses local reradiation at the solar surface and 0.1 mrad pointing RMS. Each row changes the spread in the surface slope. [Saved trade](out/statite_cap_v3.json) · [Method and assumptions](notes_statite_cap.md)

| Slope RMS (mrad) | Northward thrust (10¹⁷ N) | Hottest panel (K) | Direct light at Earth (bare Suns) | Disk blocking to balance direct light and cap IR |
| ---: | ---: | ---: | ---: | ---: |
| 0.1 | 2.82154 | 382.31 | 1.44334 | 33.5342% |
| 0.3 | 2.92931 | 380.29 | 1.41552 | 32.1685% |
| 1 | 3.35819 | 371.01 | 1.31146 | 26.5217% |
| **2** | **3.86526** | **357.67** | **1.19445** | **18.9676%** |

At 2 mrad, 55.33% of reflected light hits the Sun again. More of the rest passes the limb heading south. That raises northward recoil and reduces the heat returned to the cap. The highest-thrust setting tested supports 1.83–2.04 g/m² of total panel mass, graded by ring. Under uniform redistribution the same optics would support 1.7321–1.7358 g/m². Ballast must track the illumination. The commissioning model finds static balance at all 11 sampled fills with an all-up dry ceiling of 1.42564 g/m². Hardware mass, loss of light and recovery in flight remain **BLOCKING OPEN**. [Trace and ballast schedule](out/statite_cap_v3.json) · [Operating point](../v3/V11_STATUS.md)

### Station faults and traffic lanes

**Station fault simulation.** The `station_fault` test pairs each primary jet with a return jet. If either fails, the local interlock shuts the pair off. Loss of the shared feed shuts both banks off. With 10 active pairs, two spare return modules, 20% return reserve and a 1 ms effective cutoff, all 11 listed cases survived in each archived dry station model. One entry is nominal. Another repeats the single-pair loss at this module count. The simulation prescribes how the station recovers. Adding inlet momentum and the full hardware mass changes the result. The later loaded station fails its one-hour restart. Separate radiator platforms remove the attached radiator load but still need local support and reliable heat transfer. [Fault results](out/station_fault.json) · [Fault scope](notes_station_fault.md) · [Loaded station](../engine/station/REPORT.md)

**Traffic lane simulation.** Imagine a set of circular tracks, each at a different distance from the Sun. Even two tilted tracks cannot cross if their radii differ. The `traffic_lanes` run gives each occupied radius one plane and holds equal-spaced tiles in phase. The two bands cover 0.23–0.30 and 0.48–0.68 AU. For 1 km tiles on 1.6 km centers it finds zero nominal crossings and 10.231% expected unique interception of point-source sunlight. The tracking calculation assumes 5 m error per coordinate and a bound on drift between samples. A tile turned edge-on for one day at 0.4 AU can stray more than a million kilometres in radius. That outage falls outside the safe envelope. These are orbital lanes for active-engine research. The statite cap has its own fixed slots. [Lane geometry and outage](out/traffic_lanes.json) · [Tracking assumptions](notes_traffic_lanes.md)

### Mission profile and all eight planets

The `mission_profile` calculation asks how large a commanded acceleration the planets could tolerate. It compares orbits with and without a push. It varies direction, timing, ramps and the rates at which planetary orbits turn. It reserves 30% of the project limits on eccentricity and tilt. Its recommended polar profile has a 1 Myr window, 100 kyr ramps and a ceiling of 3.785 × 10⁻¹¹ m/s². The hardware supplies only 1.944 × 10⁻¹³ m/s². The separate polar displacement figures assume continuous cap thrust. [Profile search](out/mission_profile.json) · [Command shapes](notes_mission_profile.md) · [Hardware trajectory](../calcs/out/03_cases.json)

The `v3_checks` run applies the actual S acceleration. The eccentricity column measures how far the orbit’s shape and orientation move from the unforced orbit, as a fraction of the 0.01 limit. The screen allows 0.70 of that limit and 0.70° of tilt. Neptune sets the binding eccentricity result in every row. [Current planet checks](out/v3_checks.json)

| S thrust history | Fraction of eccentricity limit | Largest tilt | All eight planets |
| --- | ---: | ---: | --- |
| Polar, 1 Myr | 0.003522 | 0.000414° | PASS |
| Polar, 10 Myr | 0.003522 | 0.000458° | PASS |
| Polar, 100 Myr | 0.003726 | 0.000490° | PASS |
| Alpha Cen benchmark, 54.3 Myr push and brake | 0.05007 | 0.0001605° | PASS |

The tilted benchmark uses a separate 35.103° rim trace and an instantaneous reversal. It covers 4.37 ly relative to the unforced Sun. A separate bound covering frequency uncertainty and coast gives 0.3091 of the limit, set by Mars. Both tests pass. Reorienting the cap and reaching a moving star remain unsolved. [Mission-rim optics](../calcs/out/alpha_cap_trace.json) · [Conservative brake-pair bound](../calcs/out/04_planets.json)

- In the direct 3 Myr gravity integration, Neptune’s eccentricity change is 0.966× the secular-model result. Mercury’s is 8.78×. The direct Earth scalar change is 1.452 × 10⁻⁶. The planets still need a run that includes the distributed cap’s gravity. [Direct comparison](out/v3_checks.json)
- Sampled objects at 30 and 50 AU stay bound through 100 Myr. For a separate 3 Myr push and 2 Myr coast, the Oort-cloud interpolation gives about 100× the control rate of passages inside 1 AU. The run lies below the grid for the unbound fraction. Earth impacts are a separate question. [Belt and cloud checks](out/v3_checks.json) · [Experiment design](notes_v3_checks.md)
- Earth receives 1.19445 bare Suns directly and 0.032105 in cap infrared. Blocking 18.97% of the direct disk balances the model’s total. Spectrum and shade operation remain open. The film-throughput check gives minimum lives of 26.3 yr under the tight ore cap and 8.77 yr under the relaxed cap. The build ledger separately requires 50 yr life and 99.9% net recovery. Both requirements await qualification. [Irradiance and throughput](out/v3_checks.json) · [Inventory](../calcs/out/07_build.json)

The saved suite reports **99 passing simulation tests**. An intermediate v3 evaluation recorded 80 PASS / 0 FAIL / 9 WARN / 17 KNOWN_LIMIT. The final pre-review snapshot recorded 81 / 0 / 8 / 17. [Saved evaluation](../evals/results.md)

## Earlier tests of the retired v2 engine

The following runs tested the earlier plan to focus mirrors on solar gas, catch it and power two jets. Their case numbers and failure times refer to the archived hardware. [Archived inputs](../archive_v2/params.yaml)

### 1. Light delivery: the light gets there, but it can't be focused

Picture standing on the Sun and looking up at a mirror 0.4 AU away. The mirror shows you a reflection of the Sun. That reflection can be at most as bright as the Sun itself. A mirror can't make light brighter than its source. (This is the "brightness theorem", also called étendue.) Even if the whole sky above you were filled with mirrors, you'd get at most about one extra Sun's worth of light per square metre.

- **Spreading the light works.** If each mirror simply sends the light back to the patch of Sun beneath it, the ray trace puts 0.96× the design's assumed watts onto the Sun. The 85% × 90% optics guess is roughly right.
- **Concentrating it doesn't.** The design wants a hotspot. The most extra flux passive mirrors can add is 7.9×10⁷ W/m², about 1.25 Suns. So the full Case R power has to land on a cap with a projected radius of at least 0.479 solar radii. A 0.1 R☉ hotspot would need 24× more than physics allows. The ray trace with flat 1 km mirrors puts only 0.36% of the design power into a 0.1 R☉ spot. When all mirrors aim at one point, about 40% of the light misses the Sun completely.
- Plot: [out/light_flux_map.png](out/light_flux_map.png)

### 2. Lift efficiency: the 50% assumption breaks

Heating the Sun's surface mostly just makes it glow a little brighter. The energy goes straight back out as light instead of lifting gas. At the most the mirrors can deliver, a patch goes from 5,772 K to about 6,900 K at most. That is nowhere near enough to boil gas off a star whose escape speed is 618 km/s.

- Under a quiet-Sun heating model, lift efficiency comes out between 3×10⁻⁸ and 6×10⁻⁶. The design assumes 0.5, so this is 100,000 to 10 million times too low.
- Even if 100% of the light were dumped into the corona (it can't be, because ordinary sunlight passes through the corona), the result is ≤0.0024.
- To reach 0.5 you would need more than half the light deposited *and* gas at the base about 1,700× denser than the quiet corona. No known mechanism does that with passive mirrors.
- Caveat: this is a screening model, not a full radiation-magnetohydrodynamics simulation. It rules out the paper's 50% under ordinary solar physics. It does not prove that no clever mechanism exists.
- Plot: [out/hotspot_lift.png](out/hotspot_lift.png)

### 3. Mirror dynamics: orbits fine, traffic is heavy

- One mirror flies exactly as the design says (β = 0.2425, period 106.17 days, sim/design 1.000000000).
- A mirror turned edge-on for one day ends up 2.25 million km out of place after five years. Feathering needs active station-keeping.
- At full Case R density (about 4.5×10¹⁵ mirrors in a thin shell), each mirror passes within 1.4 km of another about 378 times a year, at about 8 km/s. Random orbits won't do; the swarm needs an organised lane structure.

### 4. Engine station: a pencil balanced on two fire hoses

Push from the jets on the 10¹⁴ kg station gives about 9×10⁵ m/s² (90,000 g). Gravity is tiny by comparison. Hover only works because two enormous jets cancel each other almost exactly.

- With perfect balance, the thrust passes to the Sun exactly as designed (sim/design 1.000000000). Hover is unstable with a 10.4-day e-folding time (analytic value matched to 2 ppm).
- The design gives the return jet no spare power. Lose that jet for 1 hour and the station hits the Sun in about 6 minutes. A 10-second hiccup is fatal within about 2 hours. A 1% primary surge is fatal in 30 minutes.
- Bolting the radiators onto the station has no solution: it needs 2.8× the available jet power. The radiators must fly separately.
- Plot: [out/station_control.png](out/station_control.png)

### 5. Planets: Neptune, not Earth, is the weak link

A full 1 Myr REBOUND run of the Sun and 8 planets, at the acceleration assumed for Case R (4.5×10⁻¹¹ m/s²) along the ecliptic pole, gives the following:

| Test | Result | Limit 0.01 |
|---|---:|---|
| Earth eccentricity change (design's own test) | 0.00025 | PASS (but 5.8× the old analytic estimate) |
| All 8 planets, 1 Myr push then coast (design mission) | Neptune 0.0082 secular / 0.0079 N-body | PASS, 18% margin |
| All 8 planets, push 0.5 Myr then brake 0.5 Myr | Neptune 0.0105 | FAIL, 5% over |
| Same push aimed at Alpha Centauri | Neptune 0.20 | FAIL, 20× over |
| "Ideal lift" R (1.18×10⁻¹⁰) polar | 2.0× limit | FAIL |

Why Neptune? It moves slowest, so a steady push bends its orbit the most, and its natural wobble is slowest to average the push out. The secular model reproduced the research worker's published limits to within 1%. It agreed with direct N-body runs to 1–15% per planet, and to 3% for Neptune over the full 1 Myr. Every planet stays bound.
Plots: [out/planets8_de.png](out/planets8_de.png) · [out/earth_orbit.gif](out/earth_orbit.gif)

### 6. Comets: the Oort cloud gets stripped and stirred

Interpolating the research worker's comet runs gives this for Case R: about 76% of the modelled Oort cloud ends up unbound. First passages inside 1 AU run about 4,600× higher than in a matched (depleted) tide-only control. Case R's acceleration is about 2,300× the largest tested "gentle" value of 2×10⁻¹⁴ m/s². This is listed as a consequence rather than a pass/fail test, and the numbers are interpolated, so treat them as order-of-magnitude.

### What the v2 tests ruled out

The orbital mechanics of the design hold up: the mirror orbits, the force balance and the planetary push along the pole (barely). The heart of the engine does not. The required hot spot exceeds the passive brightness limit. Over a wider spot, the modeled gas receives too little heat to sustain the assumed 50% lift efficiency. Case R's thrust, which is built on that 50%, is unsupported. The fix would have to be a different lifting mechanism, not better mirrors.

Files: module notes `notes_*.md`, numbers `out/*.json`, tests `tests/`, run log `runs/`, status `STATUS.md`. Rerun the tests with `.venv-dyson/bin/python sim/run_sim.py` from `design/`.
