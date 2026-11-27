# Getting the first useful power and freight into service

Build the first generator beside an orbital computer near Earth. A dedicated launch can repay its modeled energy cost during a ten-year working life. A pair sent directly from Earth to the inner solar system can also repay its cost if they share a launch. Sending the first ten tonnes of functioning workshop machinery to Mercury is a much larger undertaking. Even the favorable Venus route takes over a hundred launches in the central case. Keeping the Moon pilot focused on products used on the Moon avoids that detour. The dates below describe design opportunities. The project has received no flight hardware, qualified surface exports or firm engine power.

## What America has to build first

| Capability | Dated evidence and the project gate |
|---|---|
| Heavy launch, cryogenic storage and ship-to-ship refilling | SpaceX records Starship Flight 15 on November 14, 2026. OIG distinguishes the Flight 3 internal transfer from sustained tanker-to-depot-to-lander operation. Demonstrate repeated offload, active storage, fluid gauging, restart and actual pad/berth occupancy with a cargo recipient. [Flight record](https://content.spacex.com/api/spacex-website/missions/starship-flight-15) · [NASA OIG, March 2026](https://oig.nasa.gov/wp-content/uploads/2026/03/final-report-ig-26-004-nasas-management-of-the-human-landing-system-contracts.pdf) |
| Artemis landers and cargo offload | Artemis II flew April 1–10, 2026. NASA's November 4 plan targets both landers for the 2027 Artemis III Earth-orbit test and a 2028 Artemis IV lunar landing. The October plan revised first-landing crew rendezvous arrangements. The industrial mission needs autonomous unloading and a measured delivered mass. [Artemis II](https://www.nasa.gov/mission/artemis-ii/) · [NASA November plan](https://www.nasa.gov/missions/artemis/nasa-shares-plans-to-accelerate-artemis-return-to-moon/) · [October lander plan](https://www.nasa.gov/missions/artemis/nasa-partners-accelerate-lander-development-for-2028-moon-missions/) |
| Base power, mobility and communications | The Base Camp concept included a cabin and two mobility systems. NASA's March 2026 Moon Base plan phases development and pauses Gateway in its current form. LCRNS develops relay and navigation services with LunaNet interoperability. NASA's November 23 LR-1 fission solicitation calls for 20 kWe, readiness by 2030 and five surface years. The Moon pilot brings its own PV. Signed relay coverage, black-start tests and autonomous fault recovery precede industrial commissioning. [Base Camp](https://www.nasa.gov/blogs/artemis/2020/10/28/lunar-living-nasas-artemis-base-camp-concept/) · [Moon Base and Gateway](https://www.nasa.gov/news-release/nasa-unveils-initiatives-to-achieve-americas-national-space-policy/) · [LCRNS](https://www.nasa.gov/goddard/esc/lcrns/) · [LR-1](https://www.nasa.gov/directorates/rtmd/nasa-seeks-partners-to-design-first-nuclear-reactor-for-the-moon/) |
| Assayed lunar products and propellant | NASA studied 1,125 kg/year of water for a pilot producing 1,000 kg/year of oxygen. Establish accessible ice grade, extraction, dust control, electrolysis, liquefaction and buyer acceptance at a weighed tank. Regolith can supply oxygen after processing. It supplies no hydrogen under the chosen process. The project books zero off-Moon product. [NASA polar pilot](https://ntrs.nasa.gov/citations/20205008294) · [NASA surface solicitation](https://www.nasa.gov/news-release/nasa-calls-for-proposals-to-accelerate-lunar-surface-technologies/) · [Moon to Mars architecture](https://ntrs.nasa.gov/citations/20250010956) |

## Why the order of work changed

Round 1's 42.1 GWh spent and 30.7 GWh lifetime emitted already failed before a customer was attached. Round 2 buys a 1 kV wired connection to an actual load. A COL generator drives one ARCH 100 kW rack through the rack's included 3 m feeder. The longer BEAM 100 m feeder is a separate priced option. Two industrial wings and two complete racks enter the inner lane together. The generators and hosts remain mechanically joined through insertion. Instrument package-rail energy after converter losses. Run an authenticated compute job, record rail power under load, test branch isolation and black restart, and accept after 24 h. Control availability, useful heat rejection and qualification still limit service. No RF or optical transmission duty, engine thrust, Earth grid sale or lunar export enters this meter. [Collector](../../collector/out/element.json) · [Industrial wing](../../collector/out/industrial_generator.json) · [Rack parts](../../architecture/out/service_host.json) · [Wired feeder](../../beaming/out/beaming.json)

Each energy comparison charges an entire launch or explicitly identifies shared allocation. Assumptions are kerosene 43 MJ/kg, methalox methane 50 MJ/kg, launcher mixture ratios 2.5 and 3.6 respectively, an operations and propellant-production factor of 1.25, plus 0.18 GWh of allocated Falcon vehicle hardware or 0.60 GWh per Starship stack. Falcon 9 gross liftoff mass bounds its propellant. Heavy takes three times the complete Falcon 9 charge. Space hardware fabrication uses 400 MJ/kg gross manifested with 100 and 1,200 MJ/kg sensitivities. Gas production and launch-vehicle manufacture lack supplier life-cycle inventories. These are sensitivity budgets, not a measured lifecycle assessment. A whole-mission loss probability of 5% gives an expected replacement factor of 1/0.95. The launched battery and all spares count; the rack does no useful computing during cruise. [Source and assumption register](sources.md) · [Machine-readable risk sweep](../out/logistics.json)

## Cargo flight and commissioning

Earth-to-Moon calculations use the sourced 1,600 t upper-stage/3,650 t booster reference and a conservative 75 t usable dry cargo capability. The 80 t tanker payload, 365 s effective Isp, 120 t receiver dry mass, six-day pad slots, 3% offload loss, 0.05% daily storage loss and 2% final transfer loss are assumptions. The model schedules the depot, each tanker, a scrub each eighth tanker attempt and the recipient. Each campaign gets a fresh depot. Separate transported LOX and methane at 3.6:1. For fill F, mass ratio R and final dry mass M, F = M(R−1)/(1−vent−R·trapped). The crew case requires 1,577.7 t with 1% vent and 0.2% trapped liquid; a full 1,600 t depot delivers at most 1,568 t per final transfer. The alternate crew method requires a top-up or second depot. No crew is assigned to the 28 t robotic pilot or to the incremental 72 t expansion. The R1 crew option was four on Orion, two on the surface for seven days. A crew flight also requires abort and return reserves and an actual NASA/provider interface. [OIG](https://oig.nasa.gov/wp-content/uploads/2026/03/final-report-ig-26-004-nasas-management-of-the-human-landing-system-contracts.pdf) · [Surface infrastructure](../../moon/out/moon.json)

The Moon makes products for a local buyer. For a like-for-like comparison, a lunar-origin test article returns to the same 400 km Earth parking orbit and joins exactly the priced Earth–Venus–Mercury stack. This conservative common handoff has a 2.95 km/s lunar ascent and 4.05 km/s return allowance. Direct departure from a lunar halo orbit without paying this round trip could improve the result. It needs a dated compatible lunar phase, departure vector and Mercury approach; no such flight is booked. Returning 10 t takes 80.31 t of processed water under the assumed 6:1 engine mixture, 94% handling yield and 9 kWh/kg of water including liquefaction. Electrolyzing enough hydrogen leaves excess oxygen. At NASA's pilot-concept water rate that one shipment consumes roughly 71 years of production. Supplemental Earth hydrogen, regolith oxygen, delivered gas and the full ice process are separate alternatives. Earth gas can travel in full tanker pods directly to parking orbit. The selected ledger spends zero on a lunar export electrolysis plant. The R1 200 kW/2 MWh allocation earns zero launch credit. [NASA polar pilot](https://ntrs.nasa.gov/citations/20205008294) · [R1 plant and sail trades](r1/design.md)

Mercury cargo flies from an assembled Earth orbit stack. We solved direct and Earth–Venus–Mercury Lambert legs using JPL DE440s heliocentric states in J2000. The flyby requires equal incoming/outgoing excess speed and a realizable turning angle at least 300 km above Venus. An independent DOP853 propagation verifies the legs. The Earth burn accelerates at 18 m/s² and the retrograde Mercury capture at 12 m/s² into 300 km circular polar parking. Backward and forward integrations match the parking state to within a metre. Three hydrolox stages separate during departure and three storable stages during capture. The impulsive flyby/planet-encounter stitch, launch-plane targeting, stage handover, planetary harmonics and covariance require multiple-shooting refinement before a flight commitment. ESA's nine-flyby BepiColombo is flight evidence; its November 21, 2026 orbit insertion supplies no flight opportunity for our payload. The published NASA Mercury Lander multiencounter trajectory is a different craft, starting state and landing site. [JPL ephemeris](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/de440s.bsp) · [ESA insertion report](https://www.esa.int/articles/about-us/directorates/operations/bepicolombo-safely-in-mercury-orbit-despite-unexpected-challenge) · [NASA Mercury Lander](https://ntrs.nasa.gov/api/citations/20205007709/downloads/MercuryLander_2020PMCS.pdf) · [Epochs, vectors and residuals](../out/mission_windows.json)

The capture plane contains the incoming asymptote and Mercury's pole. After parking, select either passage near 85° N, 0° E, wait for longitude and daylight, lower periapsis to 30 km and fly the prescribed 300 s descent. The nominal profile costs 3.335 km/s including deorbit; the load provides 3.75 km/s. The 80 m/s divert allowance covers the modeled maximum 2.5 km cross-track targeting error, small rotation terms and terminal trim. All accepted candidates pass a flat-site sunlight test; no local terrain survey, crater shadow history, landing plume qualification or covariance closes that gate. The vehicle lands about 35.64 t when it flies the nominal command. One of 14 engines can fail while the remaining 1,300 kN exceeds the modeled peak of 1,203 kN. Two separately powered cranes ship on every flight. A 6.4 t dark battery supplies 537.6 kWh usable against 479.52 kWh for 111 days at 180 W. Isolate warm controls, batteries and reference electronics; the unpowered machinery must pass cold soak. Delivered local arrays and two inverters run the first independent coupon-machining and inspection test. Earth-built packaging never appears as useful industrial freight. [Body orientation](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/pck00011.tpc) · [Manifest](../out/seed_manifest.json)

Each of the four conditional 10 t workcell receipts has a unique serial and custody history. Its mass advances from Earth stock to parking, ground hardware and checkout. The serial remains on Mercury. No portion becomes MERC factory operating stock, wear inventory, or an outbound collector. The 100 t MERC seed is a separately priced reassignment of ten future racks, beginning with MERC's own boot/power rack. It cannot simultaneously claim the LOG workshop tonnage. The 30/100/300 t sensitivity tests identify the largest set of distinct, non-overlapping assembly intervals available in our sampled opportunities. Unassigned years and unsolved windows carry zero freight. [Mercury program and boot rack](../../mercury/out/mercury.json) · [Custody and alternate seed manifests](../out/logistics.json)

## The inner lane

The 0.65 AU, 8° inclined lane has no existing orbital receiver. The shared Earth departure leaves a 400 km parking reference at C3 = 0.81 km²/s². It crosses the Earth patch on a positive-energy hyperbola. In heliocentric flight a smooth change in semimajor axis, eccentricity and plane defines a track ending at the local circular tangential velocity. Inverse dynamics produces time-dependent thrust and propellant flow. The command includes Venus, Earth and Mercury differential gravity and radiation pressure. Independent time integration checks the arrival position and velocity. A 0.15 km/s correction reserve covers insertion trim. The empty launch packing is carried throughout. The final slot phase is chosen for an unoccupied lane; one cannot use this solution to chase an arbitrary existing station. A distributed flight controller, inspection of the assembled rack and post-insertion 24 h metering precede acceptance. Ground procurement, disposal, orbit-control reserves and full uncertainty propagation are open. [Architecture lane definition](../../architecture/out/traffic.json) · [Transfer and power checks](../out/logistics.json)

We also integrated a higher-energy Earth injection and a tangent electric braking arc, and a direct half-ellipse with two small storable insertion stages. The high-C3 geometry reduces propulsion electricity; the separately charged launches can erase that saving. A 100 m feeder, a shared ferry, an empty return, the sail and an orbital assembly terminal are alternatives. A returning electric bus requires new gas, capture and a surviving power source after releasing the customer's generator. The listed return energy and time are lower bounds with no returned asset in inventory. An 80 m²-class solar sail has flight deployment heritage. A 625 m² reflective face under 1-AU sunlight offers only about 5.7 mN at perfect reflection; even a 3 t payload gains under 60 m/s per year before steering losses. A large sail requires a different deployment and life-qualification program. [NASA ACS3](https://www.nasa.gov/blogs/smallsatellites/2024/08/29/nasa-composite-booms-deploy-mission-sets-sail-in-space/) · [NEXT endurance](https://ntrs.nasa.gov/api/citations/20140008861/downloads/20140008861.pdf) · [NASA AEPS](https://www.nasa.gov/space-technology-mission-directorate/tdm/solar-electric-propulsion/)

LOG owns the proposed Mercury export port. It adds 16.8 t at the surface plus a 4.0 t terminal in orbit, its independent chemical lift, and four additional 10 t surface shipments. Those facilities require a separate campaign. Local hydrolox as a substitute for the port requires locally processed oxygen and a source of hydrogen. All of the cited MERC oxygen is unqualified for flight. The surface exporter, thermally stressed electric tug and returning ferry carry zero credited shipments. No mass-driver throughput is booked. The R1 arrangement would have processed 347.31 t for a 69.77 t collector and did not even carry the 31.81 t host. [Mercury custody and oxygen](../../mercury/out/mercury.json) · [Terminal quantities and first launch](../out/logistics.json)

The five-plate R1 radiator comb had a 0.607 clear-sky fraction. The revised legacy CAD places five splayed plates in each of two coplanar banks, all cold faces looking away from the bus. Rays into an outward hemisphere cannot hit another coplanar face, and structure lies behind its face plane. The model samples 180,000 cosine-weighted rays and adds finite solar angular radius, a one-degree pointing error, 700 K planetary radiance and one failed panel. Outside 20 Mercury radii the conservative face-on case rejects over 150 kW against 125.3 kW. In low Mercury orbit the hot-planet case has a heat deficit. Thrust is inhibited there. This legacy bus earns no dates under the revised duty constraint. The selected Earth-origin pod has a separate 36 m² two-face radiator design. [Radiation calculation](../calcs/thermal_r2.py) · [Existing revised bank geometry](../cad/geometry.py)

## Reading the release

Run `../.venv-dyson/bin/python logistics/calcs/model.py` from the swarm directory. The code uses the shared Pint registry. It reads current R2 peer interfaces at startup, verifies tank loads, finite burns, descent, sunlight, mass, power, thermal and custody balances, writes versioned projections and atomically replaces the complete ledger. A reader needing a consistent snapshot can use that one file or match the generation IDs in the projections. The source register and cached planetary-state grid are independent inputs. [Complete ledger](../out/logistics.json) · [Reproducible window search](../calcs/trajectories.py) · [Peer fingerprints and numeric limits](../out/logistics.json)

<!-- R2 NUMERICAL RELEASE -->

## Mission and energy trade at the customer

The table uses a ten-year service life. Positive return is measured from dispatch, including cruise. Imported kilograms count manifested flight hardware, packing and working fluid, scaled for replacement risk. Launch propellant is in the energy account and separate from customer freight. The workshop has a physical product and no electricity-sale payback.

| Service | Avg user kW | Lifetime GWh | Input GWh | Net GWh | Years to positive | Imported kg/avg kW |
| --- | --- | --- | --- | --- | --- | --- |
| Near Earth, 3 m rack connection | 61.5 | 5.39 | 2.96 | +2.43 | 5.48 | 44.2 |
| Near Earth, 100 m additional feeder | 61.5 | 5.39 | 3.00 | +2.39 | 5.56 | 50.3 |
| Inner pair on common departure | 190.0 | 16.66 | 9.62 | +7.04 | 8.28 | 45.1 |
| Inner pair, high-C3 terminal electric arc | 190.0 | 16.66 | 17.05 | -0.40 | beyond life | 38.8 |
| Inner pair, chemical insertion | 190.0 | 16.66 | 18.60 | -1.95 | beyond life | 124.2 |

ARCH's preferred 550 km dawn–dusk design uses COL's 1096.4 kg host, with a different spares and replenishment policy. At ten years its conditional load receives 7.83 GWh and nets 2.85 GWh even with the extra full-launch charge. First positive return is 5.92 years on that basis. It has greater useful output than the 750 km pilot and merits first choice if the high-inclination launch and refill are procured. Its additional servicing freight is outside the 521-launch LOG manifest. [Architecture service ledger](../../architecture/out/architecture.json)

Life sensitivity includes different manifested spares for each case. The 750 km near-Earth orbit assumes zero computing through the central eclipse and 95% availability in sunlight. No growth follows the last shipment. A bulk-share allocation requires a co-passenger with a signed manifest.

| Case | Service y | Useful GWh | Input GWh | Net GWh | Physical screen |
| --- | --- | --- | --- | --- | --- |
| Near Earth | 5 | 2.70 | 2.93 | -0.23 | conditional |
| Near Earth | 10 | 5.39 | 2.96 | +2.43 | conditional |
| Near Earth | 20 | 10.78 | 3.06 | +7.72 | conditional |
| Inner pair | 5 | 8.33 | 9.53 | -1.20 | conditional |
| Inner pair | 10 | 16.66 | 9.62 | +7.04 | conditional |
| Inner pair | 20 | 33.31 | 10.04 | +23.27 | fails solar_power_1AU_equivalent |

R1 cost 0.466 GWh/t for electric transfer and 4.98 kg/kg through its surface port. The factor-two goals are 0.233 GWh/t and 2.49 kg/kg. The common Earth departure gives 0.370 GWh/t and 4.51 kg/kg. Terminal electric braking gives 0.161 and 3.88. Chemical insertion gives 0.028 and 12.42. The departure boundaries differ geographically. Complete launch costs above prevent moving energy outside the comparison. None of the complete options meets both targets.

## Phases, legs and tonnage

Dates are scenario start years, in optimistic / central / pessimistic order. Direct Earth-to-lane flight can precede Mercury commissioning. Phase numbers identify work packages with independent prerequisites. All mass figures are metric tonnes.

| Phase | Start years | Launches | Deposits / landed goods | Launch energy GWh |
| --- | --- | --- | --- | --- |
| Refilling and Artemis lander validation | 2026 / 2026 / 2026 | 0 | 0 Moon, 0 Mercury, 0.000 ring | 0.0 |
| Moon process pilot and independent near-Earth compute | 2030 / 2033 / 2040 | 13 | 28 Moon, 0 Mercury, 0.000 ring | 247.5 |
| Local expansion to 100 t and optional mass-driver qualification | 2036 / 2042 / 2055 | 15 | 72 Moon, 0 Mercury, 0.000 ring | 306.2 |
| Independent Mercury workshop and seed freight qualification | 2045 / 2056 / 2068 | 492 | 0 Moon, 40 Mercury, 0.000 ring | 10043.8 |
| First inner-lane wired pair; factory growth contingent | 2045 / 2054 / 2068 | 1 | 0 Moon, 0 Mercury, 1.805 ring | 7.6 |
| Engine electrical support | open / open / open | 0 | 0 Moon, 0 Mercury, 0.000 ring | 0.0 |

The finite campaign uses 521 successful launches, 2,724,750 t of pad methalox, up to 2,196 t of gross kerolox-equivalent vehicle mass, and 10.61 TWh of launch input. It places 15,340 t of workshop stacks in Earth orbit. These program costs buy several independent products. The separate USD 74 M base Falcon 9 service, USD 100 M/t advertised lunar service, historical USD 4.3 B HLS contract potential and USD 4.1 B early SLS/Orion estimate have different scopes. A whole-program dollar estimate lacks support. [Primary cost sources](sources.md)

| Earth→Moon | Landed t | Tanker + receiver + depot | Launches/landed t | LEO fill t | Vent / trapped t | Booked days |
| --- | --- | --- | --- | --- | --- | --- |
| Pilot | 28.0 | 10 + 1 + 1 | 0.429 | 728.0 | 7.28 / 1.46 | 78 |
| Expansion | 72.0 | 13 + 1 + 1 | 0.208 | 944.5 | 9.44 / 1.89 | 96 |

| Earth departure | 10 t checkout | LEO t | Hydrolox / storable t | Hardware + fluid launches | Assembly days | GWh/accepted t incl. loss / loss share | Rebuilt landing if missed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2056-12-21 | 2057-06-07 | 3,835.6 | 2,252.4 / 1,066.9 | 75 + 49 | 424 | 274.6 / 13.7 | 2058-12-26 |
| 2060-06-14 | 2061-05-04 | 4,017.8 | 2,914.7 / 596.7 | 77 + 51 | 436 | 283.4 / 14.2 | 2064-09-11 |
| 2068-06-15 | 2069-06-08 | 2,687.6 | 1,762.1 / 563.7 | 52 + 34 | 292 | 190.5 / 9.5 | 2072-10-17 |
| 2074-10-17 | 2075-09-06 | 4,798.6 | 2,874.0 / 1,289.6 | 93 + 61 | 526 | 341.1 / 17.1 | 2079-01-24 |

| Shipment path, same 10 t | Earth launches | Special dependency |
| --- | --- | --- |
| direct Earth to Mercury ballistic | 402 | powered polar arrival |
| Earth Venus Mercury assisted, independent workshop | 124 | powered polar arrival |
| Earth cargo via high lunar orbit then common LEO departure | 131 | additional staging fees and facility qualification open |
| Earth cargo via lunar ground then common LEO departure, with locally sourced water | 146 | excluded external infrastructure; unavailable |
| lunar-origin products via common LEO departure; no Earth science cargo descent | 135 | additional staging fees and facility qualification open |

At two pads and two berths the assembly campaign schedules individual pad occupations, scrubs and two-day delivery operations. The input includes a thermal-storage power allowance for every filled hydrolox pod. Peak load, peak structural force, pressure qualification, coordinated ignition and orbital assembly are qualification gates. Realistic cost and risk may favor waiting for a lower-energy multiencounter solution.

## From the pilot to a fraction of solar luminosity

The upper dates are a mathematical inversion with unlimited factories, materials, slot availability and heat rejection. One new generator/year initially grows at ln(2)/D, with D = 3/5/10 years. For t ≥ 20 years the active count is exp(gt)·(1−exp(−20g))/g. Multiplying active units by first-pass intercepted sunlight gives the fraction below. Customer electricity and shadowed/reprocessed light receive no capture credit.

| Milestone | Optimistic / central / pessimistic | Scope |
| --- | --- | --- |
| First near-Earth collector | 2035 / 2040 / 2048 | conditional program |
| First inner wired pair | 2047 / 2056 / 2070 | conditional program |
| 1e-06 L☉ | 2184 / 2281 / 2512 | no bounded date; 1.87e+17 kg active, 9.36e+12 t/year replacement |
| 0.001 L☉ | 2214 / 2330 / 2611 | no bounded date; 1.87e+20 kg active, 9.36e+15 t/year replacement |
| 0.01 L☉ | 2224 / 2347 / 2645 | no bounded date; 1.87e+21 kg active, 9.36e+16 t/year replacement |
| 0.1 L☉ | 2234 / 2364 / 2678 | no bounded date; 1.87e+22 kg active, 9.36e+17 t/year replacement |

No scenario has a qualified first collector, a bounded date for any luminosity target, or an engine support date. The chosen program adds two inner generators once. Reaching even the smallest target requires a manufacturing and materials supply chain outside the scheduled inventory.
