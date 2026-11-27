# Moon and Mercury freight terminals

The Moon factory could offer 500 tonnes of ceramic a year to a proposed depot near Earth–Moon L2. Its electricity budget already covers departure, but the warehouse can fill in 200 working hours if its customer stops collecting. The Mercury factory faces a different problem. A first shipment of collectors, computers, transfer equipment and propellant weighs 6.46 tonnes, and the whole district would tender 17,761 tonnes in its first year. The power and cooling it needs while working are about three times the calendar averages. The figures below tell a factory or depot owner what service it would have to purchase. Both routes have delivered zero tonnes.

## Engineering status and accounting boundaries

| Service boundary | Phase-A reference | Qualified today / evidence |
|---|---|---|
| Moon surface bus | Ten Phase 3 campuses, 3,000 productive hours each, 767.895 MWh/year reserved for departures | Zero off-surface freight. Hourly factory dispatch is a simulation. |
| Lunar receiving store | Inspected, weighed-equivalent cargo from a rendezvoused carrier, 450 t/year under the 90% receipt assumption | Zero received. Detector, containment, momentum management and orbit-matching service for an incoming free parcel are unresolved. |
| Mercury surface terminal | Annual gross mass at 45 MJ/kg to a **parking** handoff. District works allocate the bus and cooling. | Zero qualified surface-to-lane freight. The price is a procurement assumption. |
| Heliocentric customer | Self-propelled transfer stage, 0.65 AU nominal lane, powered checkout at the compute rack | A spacecraft and payload must complete rendezvous, deploy, and deliver power to earn a receipt. No orbital catcher is assumed at Mercury. |
| Accelerator and fast carrier | Candidate technology families below. Installed mass, instantaneous electrical demand, dynamic cargo limit and verified operating hours are unknown. | No integrated flight article or formal subsystem TRL assessment for either site. |

All project rates, geometry, component allocations and efficiencies in this document are R3 reference assumptions unless explicitly attributed to a measurement. Earth technology heritage is specific to the tested environment and article. The release records ten peer file hashes and uses the shared Pint registry. [Machine ledger](../out/massdriver.json) · [MOON](../../moon/out/moon.json) · [MERC](../../mercury/out/mercury.json) · [LOG](../../logistics/out/logistics.json) · [NASA readiness definitions](https://www.nasa.gov/directorates/somd/space-communications-navigation-program/technology-readiness-levels/)

## Technology trade

| Family | Moon decision | Mercury decision | Qualified today / evidence |
|---|---|---|---|
| Coaxial driven carrier, including superconducting quench concepts | First research comparator for robust ceramics. Historical work addressed bulk lunar export. A cold moving assembly would require thermal servicing and demonstrated recovery. | Secondary comparator. A thermally conditioned carrier adds a service obligation around a warm freight yard. | O’Neill reported repeated demonstrations of MD I. SSI records MD II and III at Princeton. Snow and Kolm studied a lunar oxygen service. None reports packaged collector delivery. |
| Linear synchronous motor, reusable carrier with permanent magnets or superconducting magnets | Retain for comparison if measured cargo dynamics favor a distributed guideway. Permanent magnets remove the moving cryostat, with carrier mass and temperature limits to measure. | Preferred **research comparator** for packaged articles. Compare a permanent-magnet carrier first to avoid an active cold system on the vehicle. Open issues include dust, civil settlement, cargo vibration and recovery uptime. | JR Central reports 603 km/h on its superconducting maglev test line. A terrestrial speed record supplies no dynamic limit for an industrial collector. NASA’s MagLifter was a concept study. |
| Sliding-contact rail drive | Poor fit to a dusty, repeatedly used carrier. Contact wear introduces conductive debris near inspection benches. | Poor fit to a clean stowage line. Wear-part imports and contamination are unpriced. | Terrestrial electromagnetic launch literature. No measured contact life or cost for these sites or cargoes. |
| Conventional carrier and SEP | Reference for fragile payloads or an unavailable depot. Positive orbital custody can be established before opening the cargo. | MERC's chemical-to-parking alternate carries a water and propellant bill. Its regional trial gives −15.54 GWh lifetime net per customer. | Dawn flew xenon electric propulsion. Local propellant production, the proposed Mg stage and Mercury surface exporter still need qualification. |

Historical prototypes and the chapter numbering of NASA SP-428 describe different things. Arnold, Bowen, Kolm, O’Neill, Snow and collaborators authored the NASA study chapters. The IEEE article *Electromagnetic launchers* lists Kolm, Mongeau and Williams in the publisher metadata. The SSI program reports over 30 g on MD I, nearly 500 g on MD II and over 1,600 g on MD III. Those measurements concern the laboratory moving article. SSI separately lists projected scale-ups. The US Navy's 2022 milestone covers 10,000 aircraft launches and recoveries aboard Ford. It establishes repeated shipboard operations for EMALS and AAG. EMALS is a linear **induction** comparator. The synchronous comparator above is railway hardware. [SP-428](https://ntrs.nasa.gov/citations/19790024054) · [O’Neill’s 1977 report](https://ssi.org/reading/ssi-newsletter-archive/ssi-newsletters-june-1976/) · [SSI prototype history](https://ssi.org/reading/ssi-newsletter-archive/ssi-newsletters-1986-0102-2/) · [IEEE publication metadata](https://api.crossref.org/works/10.1109/TMAG.1980.1060806) · [Snow and Kolm](https://ntrs.nasa.gov/api/citations/19930007716/downloads/19930007716.pdf) · [JR Central, p. 13](https://global.jr-central.co.jp/en/company/ir/investor-meeting/2016/_pdf/im_2016_02.pdf) · [NASA MagLifter](https://ntrs.nasa.gov/citations/19960023619) · [NAVAIR milestone](https://www.navair.navy.mil/news/EMALS-and-AAG-reach-10000-aircraft-launches-and-recoveries/Tue-07052022-1019) · [NASA Dawn](https://science.nasa.gov/mission/dawn/technology/ion-propulsion/)

SpinLaunch reported flying and recovering partner payloads in its tenth suborbital test in 2022. This is evidence for the tested articles in a centrifugal system. A populated multi-metre glass and electronics rack needs its own test. General Atomics identifies both motor-generator storage and linear induction on EMALS. Its shipboard evidence supports distinguishing energy storage from the average charging service. [SpinLaunch flight report](https://business.thepilotnews.com/thepilotnews/article/bizwire-2022-10-3-spinlaunch-completes-milestone-flight-test-10-launching-payloads-from-nasa-airbus-us-cornell-university-outpost) · [General Atomics description](https://www.ga.com/navy-secretary-visits-general-atomics-facility)

## Moon power, custody and siting

Use Connecting Ridge at 89.4399° S and 222.8524° E as the **factory** site. The surveyed illumination used in MOON covers individual mast locations. The ten-campus solar extrapolation and freight corridor require their own survey. Record local horizons, grade breaks, buried blocks and differential settlement across the yard. Apollo 15 used penetrometry, thin-wall cores, a drill and rover observations. For the proposed surface benches, proof-load an instrumented pad through thermal cycling and dusty reinstalls before accepting an allowable pressure or tilt. The depot lies near L2 in the design scenario. Heppenheimer and Kaplan analyzed a passive receiver there. The R3 depot equipment begins downstream of an ordinary carrier rendezvous. [Moon site and industrial dispatch](../../moon/notes/design.md) · [Apollo 15 geotechnical investigation](https://ntrs.nasa.gov/citations/19720015171) · [Historical L2 study](https://ntrs.nasa.gov/citations/19770047055)

At the interview’s 2.5 km/s comparison speed, cargo kinetic energy is 3.125 MJ/kg. With 15% ancillary moving mass and assumed conversion efficiency 0.65, the surface bus allowance is 5.529 MJ/kg tendered. This speed is an accounting reference. A destination-relative orbit, arrival velocity and subsequent capture service have yet to be established. Over a Phase 3 year the ledger is:

| Annual entry | MWh | Custody |
|---|---:|---|
| Departure electricity | 767.895 | Already booked as freight service in the ten campus operating ledgers |
| Cargo kinetic energy | 434.028 | Leaves with cargo |
| Ancillary kinetic energy | 65.104 | Must be accounted for on carrier disposition |
| Conversion losses | 268.763 | MOON assigns these to the warm loop |
| Separate receiving-store electricity | 31.020 | At the orbital depot after rendezvous |

The first three output terms sum to departure input. If all ancillary kinetic energy ends up as ground heat, the ground duty rises to 333.868 MWh/year or 111.29 kW across the ten campuses during production. The additional thermal obligation is 21.70 kW while working. Recovered electricity would require a meter on the surface bus and an available electrical load. The 109.2 MWh of industrial battery nameplate serves factory survival and restart. This study draws zero incremental energy from that reserve. The freight allowance corresponds to 87.60 kW calendar mean or 255.97 kW during production. An hourly budget does not resolve instantaneous demand. [Hourly ledger and depot equipment](../../moon/out/industrial.json)

A 30 t post-rendezvous buffer and 800 t/year inspection capacity serve the assumed 450 t/year received. The inspection workload uses 56.25% of capacity. With steady arrivals during the 3,000 productive hours, a full outbound collection outage fills an initially empty warehouse in 200 working hours. In a 240-hour outage, hold 6 t of otherwise receivable freight upstream. Reserving space at manifest time includes cargo already in transit. The control case assumes known arrivals and an empty store when the outage starts. Unknown delays, occupied storage or synchronized arrival bursts reduce that protection. If receipt drops from 90% to 75%, accepted mass falls to 375 t/year at the same surface expenditure. An unaccepted lot can be held, rejected after inspection, or retained by the carrier. The model assigns zero mass to an uncontrolled release stream and leaves flight disposition unresolved. [Depot and outage calculation](../out/massdriver.json)

## Mercury mass, transfer and power

Use the dry polar ridge class at 89° N in MERC’s industrial model. LOG’s landing investigation used 85° N. Surface haul between the two is an unresolved interface. Install thermal and dust monitors on the proposed radiator terraces and survey the horizon from each bank. MERC models a 91.75-day dark interval. Close the surface freight operation in hibernation. Any continuous cold storage, control survival or restart draw requires its own dark-energy allowance. The MESSENGER polar map illustrates how sharply terrain affects temperature over short distances. [MERC site model](../../mercury/notes/design.md) · [LOG landing site](../../logistics/notes/design.md) · [Mercury polar thermal map](https://science.nasa.gov/photojournal/maximum-surface-temperature-near-the-north-pole/)

| First departure mass | kg | Boundary |
|---|---:|---|
| Localized wet generator | 1,368.67 | Includes its station-keeping inventory |
| Compute host | 1,096.36 | Customer hardware |
| Four shipping racks | 412.60 | Sum at the R3 packaging allocation |
| Packed customer subtotal | **2,877.63** | Four 3.4 × 1.7 × 1.7 m envelopes, static limit 1,100 kg gross each |
| One-way transfer stage dry | 880.21 | Includes 405.21 kg of propellant-container tare |
| Separate cruise Mg | 2,701.40 | Consumed in interplanetary transport |
| Total gross at surface handoff | **6,459.24** | Additional physical stowage interfaces needed for stage and Mg |

The aggregate four-rack static limit is 4.40 t. The complete consignment exceeds it by 2.06 t before additional fixtures. Specify separately manifested stage and propellant handling in the district work order. Repeating the 2.88 t number for the whole flight would undercount gross freight by 55.4%. The 30 g static calculation in COL is for the earlier three-rack configuration. Neither that calculation nor a generic qualification of an empty frame establishes an acceleration limit for populated racks. Run low-speed handling and thermal-vacuum tests of actual populated G1/G2 and H1/H2 racks. Record vibration response at glass edges, electrical performance after unloading, tie load distribution, witness mass and packaging rework. [COL packaging](../../collector/out/assembly_details.json) · [COL structural screen](../../collector/out/verification.json) · [MERC consignment](../../mercury/out/mercury.json)

Mercury escape at the supplied 4.25 km/s scale costs 9.031 MJ/kg ideal. At exactly the escape speed, two-body hyperbolic excess speed is zero. To see the size of the remaining mission, a Sun-only circular, coplanar transfer between 0.38709927 and 0.65 AU has endpoint speed differences of 5.73 and 5.02 km/s by vis-viva. This idealized 10.75 km/s sum excludes Mercury's eccentricity, plane changes, nonimpulsive thrust, local escape and commissioning. It supplies no flight solution from the ridge. ARCH reserves the 0.64–0.66 AU band. LOG studies an 8° lane. MERC buys parking service followed by a separate 13 km/s integrated electric transfer allowance. Do not also debit an independent surface escape burn to the 45 MJ/kg parking-service price. [JPL elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html) · [Architecture lanes](../../architecture/out/traffic.json) · [Logistics mission](../../logistics/notes/design.md)

The regional reference offers 90 kW to cruise at assumed 65% duty and charges 0.540 GWh for first-shipment propulsion. Its regional Mg case reaches customer service after a modeled 3.25 years and earns +4.25 GWh lifetime net per customer. With the high SEP allowance of 20 km/s the net falls to +2.78 GWh. With sail finishing the delay rises to 7.97 years and net falls to −0.17 GWh. These are MERC service scenarios. JAXA measured photon acceleration on IKAROS and NASA flew xenon SEP on Dawn. The proposed Mg service still requires flight evidence. Consumption of station-keeping inventory to finish a transfer would reduce the subsequent life estimate. The customer receipt requires orbit matching, debris custody, power-up, a metered test under load and a restart. [MERC full alternatives](../../mercury/out/mercury.json) · [JAXA IKAROS](https://global.jaxa.jp/press/2010/07/20100709_ikaros_e.html) · [NASA Dawn](https://science.nasa.gov/mission/dawn/technology/ion-propulsion/)

The annual terminal budget is 222.013 GWh at the surface bus. Its 55% assumed surface heat share gives 122.107 GWh/year. An energy audit against an escape-only comparator leaves 11.219 MJ/kg without a measured end use after deducting 24.750 MJ/kg of heat and 9.031 MJ/kg of cargo kinetic energy. Parking, stored energy, carried-off heat, auxiliary equipment and return flows require vendor metering to assign the actual partitions. Inferring an accelerator efficiency from that remainder would give a misleading result.

### Cooling and electrical capacity under outages

For one active face, use net heat flux εσ(Tface⁴ − Tsink⁴), with R3 values ε = 0.88 and Tface = 380 K. The effective sink represents the total incident radiation absorbed on the emitting face expressed as an equivalent infrared temperature. At the nominal 270 K sink the face rejects 775.28 W/m². Direct sunlight, hot ground, solar absorptance, view obstruction and the infrared temperature of each baffle must ultimately be measured or modeled separately. An effective sink of 330, 350 or 400 K below is a stress assumption. Each existing group provides 2,000 m² in twenty independently valved one-sided panels. The 200,000 m² district allocation has competing auxiliary loads until the owner assigns it.

| Case | Reserved groups / unavailable | Productive h | Effective sink K | Rejection MW | Required MW | Thermal ceiling, t/year |
|---|---:|---:|---:|---:|---:|---:|
| Nominal | 28 / 0 | 2,907 | 270 | 43.42 | 42.01 | 18,355 |
| Same groups, combined stress | 28 / 6 | 2,616 | 330 | 19.74 | 46.68 | 7,512 |
| Smallest passing reservation | 67 / 14 | 2,616 | 330 | 47.56 | 46.68 | 18,098 |
| Warmer site | 67 / 14 | 2,616 | 350 | 30.92 | 46.68 | 11,764 |
| Entire district reservation | 100 / 20 | 2,616 | 350 | 46.67 | 46.68 | 17,757 |
| Heat ingress | 100 / 20 | 2,616 | 400 | −37.91 | 46.68 | 0 |

The **67-group reservation** is conditional on district approval, a 330 K effective sink and 84.87 MW available through the reduced work window. At the original 76.38 MW bus capacity, losing 10% of productive hours cuts electrical throughput to 15,985 t/year even with enough cooling. Holding full throughput during the shorter window requires an additional 8.49 MW during operation. At 350 K, even the full district falls 4.25 t/year short in this particular stress case. Real uncertainty is much larger than that difference. A 400 K environment drives heat into the assumed face. Isolate the freight queue until the site regains net rejection. Mean demand of 25.33 MW is sufficient only as annual energy accounting. [Thermal sweep and constraints](../out/massdriver.json)

## Power supply, material ownership and commissioning

| Supply choice | Service supported | Evidence or outstanding dependency |
|---|---|---|
| PV with scheduled industrial load | Preferred for both annual ledgers. Charge or run services in locally available work windows. | Existing MOON hourly scheduling already includes freight. MERC’s available productive hours are a dispatch result. Incremental power availability under outage remains a district decision. |
| Batteries | Essential controls and stored factory state during darkness. | MOON already allocates heated batteries to survival. A storage provider would have to demonstrate usable capacity, delivered power, degradation and heat under the separate freight duty. |
| Flywheels | Candidate for frequent energy cycling near a bus. | Bearing service, containment and standby losses in vacuum need measurements. |
| Capacitors | Candidate for short-duration power exchange. | Energy capacity, cycle life and hot-site cooling remain procurement dependencies. Fleet EMALS operation supplies terrestrial heritage only. |

Build and maintain the **low-speed terminal** in this order. Survey grade and soil, establish power and heat metering, commission the empty yard and closed return-stillage path, then weigh and thermally cycle inert representative cargo. Commission the depot’s ordinary berth and inventory system before offering lunar cargo. On Mercury, reconcile the power and radiator reservations with the other support-group customers and test a complete one-way stage consignment before scheduling a district year. For operation, track dust deposition by loss of net W/m², isolate leaking panel branches, inspect conveyors and cart bearings at service, and quarantine suspect cargo until inspection. Recorded drift, mass discrepancies, work hours and measured replacement intervals are inputs to the next design. No annual wear rate or local fabrication yield for the accelerator has been measured.

MOON owns the yard, factory power and a proposed 35.70 t post-rendezvous warehouse. MERC owns the support groups, racks and utility panels. Its 10,000 t transport-and-berth capital and 70% local target are unallocated assumptions. The 96.52% local share applies to the generator alone. Structural Al and glass-ceramic stock do not establish conductive grade, insulation life or qualification of semiconductor devices, magnets and bearings. A new launcher hardware BOM and peak storage rating remain open. Use null for unestimated quantities so the parent BOM cannot interpret them as zero installed mass. [CAD quantities and custody](cad_spec.md) · [Mercury factory material account](../../mercury/out/mercury.json)

## What one petawatt per year would require

Musk discussed the rate of adding new space-solar capacity. For generator specific output s, annual accepted hardware is 10¹⁵ W divided by s. Gross tenders are higher by 1/0.90 at the assumed Moon receipt. The modeled lunar freight is shielding ceramic. Every row below assumes replacing that stream with fully functional equipment of the specified type.

| Hardware and power meter | W/kg delivered | Accepted kg/year | Multiples of 450 t/year | Mean departure electricity |
|---|---:|---:|---:|---:|
| COL flight generator, generator DC | 237.87 | 4.204 × 10¹² | 9.34 million | 818 GW |
| Localized Si generator, generator DC | 131.46 | 7.607 × 10¹² | 16.90 million | 1,481 GW |
| Localized generator with grown host, named load | 34.38 | 2.909 × 10¹³ | 64.64 million | 5,662 GW |

These powers cover departure only. Manufacture, capture, onward transport, assembly, lost customers and replacement hardware would increase total energy demand. [Original interview](https://www.dwarkesh.com/p/elon-musk) · [COL localized generator](../../collector/out/industrial_localization.json) · [Reproducible comparison](../out/massdriver.json)

Run from the swarm root with `../.venv-dyson/bin/python -B massdriver/calcs/model.py`. It reads the current published peers, verifies independent balances and atomically replaces the JSON after the checks pass. [Input assumptions](../params.yaml) · [Iteration record](iterations.md)
