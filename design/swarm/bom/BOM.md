# Round 3 whole-project bill of materials

No project generator, industrial surface plant or long-distance power link has been accepted. The reference design would install a 1,368.6674 kg solar generator next to its customer. Its first capture target would take 207,355,342,914,673 of these generators. Supplying the complete first group of customers would consume at least 98.8 times the assumed shallow ore inventory on Mercury. The model with finite land and ore reaches none of the four targets. [Collector design](../collector/notes/design.md) · [Mercury factory](../mercury/notes/design.md) · [Architecture calendar](../architecture/out/capture_calendar.json)

[Complete part and scenario extensions (CSV)](out/bom.csv) · [Full-precision accounts, source fingerprints and calendar (JSON)](out/bom.json) · [Preserved Round 2 release](inputs/round2-release.zip)

The reviewed ten-campus annual product account is 2,569.273 t, including 93.083 t of accepted Fe equivalent in a separate casting stream. Estimated imports are 104.863 t of process makeup plus 449.761 t of wear and capital replacements. The depot expects 450 t of freight. [Lunar material balance](../moon/out/industrial.json)

The November review prices critical parts as Earth deliveries and includes the workshop-to-district build. It requires 63,096 t landed through the first port procurement gate. The regional R3 tables below use a separate supplier assumption. [Reviewed procurement and cadence](BLK1_precision_supply.md) · [Itemized purchases](out/blk1_purchases.csv)

## What the two columns measure

Qualified today counts project hardware accepted at its destination and service actually delivered. Reference quantities are engineering requirements, modeled shipments or conditional inventories. Zero accepted mass leaves a design requirement outstanding. An unpriced field denotes missing supplier data. Counts, kg and estimated production MJ appear at part level. Annual flows, one-time purchases, cumulative freight and installed stock have separate scenario names. Adding all scenarios would count the same hardware several times.

## Generator, pilot and customer


| Article or service | Qualified today | Reference |
| --- | --- | --- |
| Mercury current-grade configuration | 0 installed | 961.116 kg, 597.6332 kg Earth-designated |
| Mercury localized flight article | 0 installed | 1,368.6674 kg, 47.5805 kg Earth-designated |
| Flight control consumable | 0 kg commissioned | 64 kg Mg on localized article, eight tip vanes and two backup pods |
| Near-Earth pilot | 0 accepted | 899.2082 kg Earth-built, including 35 kg Xe |
| Localized generator plus compute buyer | 0 W delivered | 2,465.0306 kg installed, 100 kW customer when operating |
| Remote service to the factories, engine and Earth | 0 W | 0 W dispatched in bounded reference calendar |

The 625 m² industrial article supplies its co-located customer by cable. Additional transmitters, receiver bays and independently powered receiver buses are priced as optional articles below. Bare sunlight intercepted, electric bus output, customer work and externally beamed power each use a different meter. [Power ports](../architecture/notes/design.md) · [Beaming equipment](../beaming/notes/design.md)

| Per generator | Qualified units / production MJ | Reference treated feed kg | Reference ore treatment MJ | Reduction and purification MJ | Fabrication MJ | Precision imports MJ | Total production proxy MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Current grade | 0 / 0 | 9,085.4036 | 23,622.0493 | 41,422.2319 | 72,083.6992 | 239,053.273 | 376,181.2533 |
| Localized | 0 / 0 | 28,012.9335 | 72,833.627 | 147,720.3817 | 102,650.054 | 19,032.1946 | 342,236.2573 |

These estimates exclude precision-fab capital, freight and unqualified purification steps. The first-fill energy of regional pairs uses MERC’s separate customer cost model. Its purchased semiconductors and locally finished cells carry their own energy charges.

## Capture and production calendar


| Gross aperture target (L☉) | Qualified units / date | Reference generators | Generator kg | Installed pair kg | Known route ore / Mercury | Bounded year | Uncapped nominal year, regional / all-local |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1e-06 | 0 / none | 207,355,342,914,673 | 2.838e+17 | 5.1114e+17 | 6.4892e-05 | none | 2972 / 3493 |
| 0.001 | 0 / none | 207,355,342,914,672,640 | 2.838e+20 | 5.1114e+20 | 0.0649 | none | 3221 / 3891 |
| 0.01 | 0 / none | 2,073,553,429,146,726,400 | 2.838e+21 | 5.1114e+21 | 0.6489 | none | 3304 / 4024 |
| 0.1 | 0 / none | 20,735,534,291,467,264,000 | 2.838e+22 | 5.1114e+22 | 6.4892 | none | 3387 / 4157 |

The bounded regional peak in 2413 is 33,390,245.4714 live pair equivalents and 1.6103e-13 L☉ of first sunlight, supplying 2.721 TW mean compute power. ARCH begins with a complete funded district in 2150 by assumption. Uncapped nominal years ignore site and ore limits. The detailed calendar applies overlap, service life and availability. The CSV extends stock by integer quantities. A fractional simulation cohort is rounded up only in the separately labeled peak procurement case.

| Reference target | Qualified mass / ore | Generators / Mercury mass | Route ore / shallow planning inventory | Generator production MJ | Districts for continuous turnover¹ |
| --- | --- | --- | --- | --- | --- |
| 1e-06 | 0 / 0 | 8.5971e-07 | 98.7615 | 7.0965e+19 | 4.1343e+09 |
| 0.001 | 0 / 0 | 0.00085971 | 98,761.4809 | 7.0965e+22 | 4.1343e+12 |
| 0.01 | 0 / 0 | 0.0086 | 987,614.8086 | 7.0965e+23 | 4.1343e+13 |
| 0.1 | 0 / 0 | 0.086 | 9,876,148.0864 | 7.0965e+24 | 4.1343e+14 |

¹ Sensitivity at each district’s first operating-year accepted dispatch rate and a uniform 20-year fleet turnover. Port capital is included once per district. The capped calendar uses its own resource-constrained annual dynamics. Capture cases with loads use the regional specialty supply assumption. Gross first-fill cases represent one shipment attempt per installed pair and exclude replacement shipments and acceptance losses. MERC’s route ore screen includes first-fill acceptance losses and excludes unassayed specialty ore. [Owner growth and resource models](../mercury/out/mercury.json)

| Conditional first-fill project | Qualified kg | Reference identified kg | Mercury hardware and flows kg | Unassigned supplier kg | Full procurement kg |
| --- | --- | --- | --- | --- | --- |
| 1e-06 | 0 | 1.7941e+18 | 1.4763e+18 | 3.1785e+17 | open |
| 0.001 | 0 | 1.7941e+21 | 1.4763e+21 | 3.1785e+20 | open |
| 0.01 | 0 | 1.7941e+22 | 1.4763e+22 | 3.1785e+21 | open |
| 0.1 | 0 | 1.7941e+23 | 1.4763e+23 | 3.1785e+22 | open |

These integrated cases combine one regional transfer kit per active pair, the Mercury works and ports at the turnover sensitivity, and one Phase 3 lunar plant with its receiving depots. The first lunar campus is imported and the other nine use eligible local parts. Initial industrial delivery, unitemized lunar departure hardware, losses and the build sequence keep full procurement open. The dated R2 campaign and optional remote links have separate bills.

## Moon and Mercury industrial chain


| Industrial boundary | Qualified today | Reference |
| --- | --- | --- |
| moon pilot | 0 kg | 26,377 kg |
| mercury seed freight | 0 kg | 100,000 kg |
| moon phase 2 | 0 kg | 906,477 kg |
| moon phase 2 depot | 0 kg | 3,570 kg |
| moon phase 3 | 0 kg | 8,827,377 kg |
| moon phase 3 depot | 0 kg | 35,700 kg |
| mercury all local district | 0 kg | 3.08e+08 kg |
| mercury all local district with port | 0 kg | 3.18e+08 kg |
| mercury regional district | 0 kg | 1e+08 kg |
| mercury regional district with port | 0 kg | 1.1e+08 kg |
| regional first dispatch | 0 kg | 6,459.2439 kg |

Phase 2 budgets 1,000,000 kg. One retained pilot is included in surface mass. The resulting sites have 4.19 MW local generation. The annual reference tender is 50,000 kg, of which 45,000 kg reaches the receiving depot. Accepted freight today is zero. The external departure and orbit-matching hardware masses are unpriced. [Lunar phase inputs and product yields](../moon/out/industrial.json)

Phase 3 budgets 10,000,000 kg. One retained pilot is included in surface mass. The resulting sites have 40.94 MW local generation. The annual reference tender is 500,000 kg, of which 450,000 kg reaches the receiving depot. Accepted freight today is zero. The external departure and orbit-matching hardware masses are unpriced. [Lunar phase inputs and product yields](../moon/out/industrial.json)

Each mature Mercury district separately budgets 10,000,000 kg port capital. The first regional shipment carries 412.6043 kg of racks, 880.2099 kg of stage and 2,701.3991 kg of transfer Mg in addition to the installed pair. The owner’s joint manufacturing/transfer acceptance is 91.2%. Stage and packaging are consumed per attempt. The JSON includes recurring shipment ages and lifecycle energy from the owner. The all-local supplier case assumes even specialty works can operate on Mercury.

First-campus procurement assumes Earth supplies the industrial machinery. Mature local substitution is an alternative procurement case. The phase-three founder case imports the first campus and makes eligible parts for the next nine on the Moon. No lunar freight to Mercury has a signed launch manifest.

The separate freight audit reports 0 kg/year of qualified lunar receipts and 0 t delivered to the Mercury customer lane. Phase 3 lunar departures draw 767.9 MWh/year, and the post-rendezvous depot draws 31.02 MWh/year. The regional Mercury freight service draws 222.0 GWh/year and budgets 122.1 GWh/year of ground heat. The installed launcher mass remains unspecified. The depot and Mercury factory support hardware already appear in the part schedules. [Freight service audit](../massdriver/out/massdriver.json)

| Customer energy from dispatch | Qualified delivered / invested GWh | Reference lifetime useful GWh | Reference input GWh | Payback years |
| --- | --- | --- | --- | --- |
| all_local | 0 / 0 | 14.2909 | 9.4479 | 9.0628 |
| regional | 0 / 0 | 14.2909 | 10.0407 | 9.4972 |

## Fleet, receivers and engine supply

The inherited logistics case schedules 521 provider flight events, 2.7401e+09 kg of campaign fluids and 2.7422e+09 kg of identified procurement. The provider has supplied no unique-hull counts. The dated ledger retains the pilot hardware configuration and source fuels for which LOG calculated trajectories. [Logistics manifest](../logistics/out/logistics.json)

| Engine boundary | Qualified today | Reference |
| --- | --- | --- |
| Passive Shkadov cap | 0 kg / 0 W external | 0 kg swarm-supplied baseline |
| Withdrawn v2 Alfvén option | 0 W awarded | 2.1e+23 W basal reference, no operating year |
| v3 research article illumination | 0 W delivered | 176,978.5019 W during illumination, 28,522.8897 W time-average |
| v3 source-head lower bound | 0 kg | 4.9901e+11 kg across 706,812,510 source packages |
| v3 dedicated generator lower bound | 0 installed | 88,351,564 generators; integration unpriced |
| External engine-owner receiver | 0 procured | 27,019,095.8578 kg, external to swarm-supplied stock |

The reference link has no operational date. The mass floor excludes installation support and the receiver. The receiver is shown in a separate external case. [Engine interface and alternative demands](../architecture/out/engine_interface.json)

## Source bodies, elements and scarce materials

The next table uses the smallest capture target. The JSON supplies the same body-by-element accounts and reserve comparisons for every case. Unassigned is a supplier with no identified source body. Mixtures without an assay retain their mass under the material name. World reserves are economic benchmarks, with no allocation to this project.

| Earth element | Qualified demand kg | Reference identified kg | World reserve kg | Demand / reserve |
| --- | --- | --- | --- | --- |
| Ag | 0 | 2.4883e+11 | 6.1e+08 | 407.9121 |
| Cu | 0 | 1.2221e+15 | 9.8e+11 | 1,247.0345 |
| Li | 0 | 1.0368e+14 | 3.7e+10 | 2,802.0992 |
| Ni | 0 | 2.7443e+13 | 1.4e+11 | ≤ 196.0237 |

2026 USGS, world reserves, 610,000 metric tonnes of silver. [USGS Ag](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-silver.pdf)

2026 USGS, world reserves, 980,000 THOUSAND metric tonnes of copper. [USGS Cu](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-copper.pdf)

2026 USGS, world reserves, 37,000,000 metric tonnes of lithium. [USGS Li](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-lithium.pdf)

2026 USGS, world reserves, 66,000 metric tonnes of gold. [USGS Au](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-gold.pdf)

2026 USGS, world reserves greater than 140 million metric tonnes; quotient is an upper bound. [USGS Ni](https://pubs.usgs.gov/periodicals/mcs2026/mcs2026-nickel.pdf)

Connecting Ridge has no site-qualified mineral reserve in this design. Local products are conditional only. [Primary source](https://pubs.usgs.gov/circ/1507/cir1507.pdf)

MESSENGER surface elemental variation is measured. Ore tonnage, grade at depth and recoverability are MERC planning assumptions. [Primary source](https://science.nasa.gov/photojournal/surface-chemistry-maps/)

No target, mining contract, reserve or material shipment. OSIRIS-REx returned research samples. [Primary source](https://science.nasa.gov/blogs/osiris-rex/2024/02/15/nasa-announces-osiris-rex-bulk-sample-mass/)

| Identified element, first target (COL sourcing) | Qualified total kg | Reference total kg | Mercury kg | Earth kg |
| --- | --- | --- | --- | --- |
| Ag | 0 | 2.4883e+11 | 0 | 2.4883e+11 |
| Al | 0 | 1.874e+17 | 1.8576e+17 | 1.6437e+15 |
| C | 0 | 3.7324e+14 | 0 | 3.7324e+14 |
| Cr | 0 | 4.4907e+13 | 0 | 4.4907e+13 |
| Cu | 0 | 1.2221e+15 | 0 | 1.2221e+15 |
| Fe | 0 | 2.2618e+16 | 2.1293e+16 | 1.3251e+15 |
| H | 0 | 7.425e+12 | 0 | 7.425e+12 |
| Li | 0 | 1.0368e+14 | 0 | 1.0368e+14 |
| Mg | 0 | 1.3845e+16 | 1.3845e+16 | 0 |
| Ni | 0 | 2.7443e+13 | 0 | 2.7443e+13 |
| O | 0 | 2.2733e+16 | 2.0962e+16 | 1.7709e+15 |
| P | 0 | 5.3912e+14 | 0 | 5.3912e+14 |
| Si | 0 | 3.2648e+16 | 3.2075e+16 | 5.7377e+14 |
| Ti | 0 | 4.4789e+14 | 0 | 4.4789e+14 |
| W | 0 | 6.7515e+13 | 0 | 6.7515e+13 |

## Interface mismatches


- COL assigns precision inserts to Earth. MERC regional economics assume a non-Earth supplier with no named body or contract. The generator-only schedule follows COL. Regional installed pairs and dispatches move that same lot into unassigned. The all-local factory is a separate sourcing alternative.

- LOG retains the R2 inner-lane xenon article and its 521-flight dated campaign. Neither the Mg generator nor the industrial Moon and Mercury freight services have a replacement signed manifest. Operator flight events and unique procured hulls are separate quantities.

- The lunar surface budget includes mass margin. The freight depot is separate, and the launcher and orbit-matching equipment require independent hardware budgets. An accepted depot tonne is distinct from a tonne tendered at the surface.

- MERC milestone counts use unobscured aperture. ARCH applies shadow and cap geometry. An unconstrained date for an aperture count does not establish the first-sunlight capture date. Neither bounded branch reaches even the first milestone.

- The passive engine has zero external power demand. The withdrawn Alfvén case quotes basal power, while the test article quotes incident optical power. The external receiver, heads, generator floors and local science alternative have different procurement boundaries.

- The R2 packing standard and a localized customer shipment differ in load and rack count. MERC prices fresh packaging, transfer stage and a separate Mg cruise charge for each departure. Generator stationkeeping Mg remains aboard.

- MERC purchase codes marked P identify purchased assemblies. Their composition stays unassayed. P in a collector chemistry recipe denotes phosphorus.

- Version pin differs: mercury/out/mercury.json read an earlier moon/out/moon.json.

- Version pin differs: mercury/out/mercury.json read an earlier architecture/out/architecture.json.

The two highest aperture targets also expose floating-point rounding in the owner counts. At 0.01 and 0.1 L☉ the published counts exceed the decimal ceiling by two and 24 units respectively. The BOM retains the owner counts for procurement reconciliation.

## Scenario procurement totals

The legacy moon_reference and moon_district rows retain the earlier 100 t plant family. Current industrial phases use moon_phase_2 and moon_phase_3. mercury_grown retains the earlier contracted serial experiment. Regional and all-local district cases describe R3 industrial growth. Each row stands alone. Quantities for reference scenarios named as annual flows cover one modeled year. Earth, Moon, Mercury, asteroid and unassigned columns give reference source mass in kg. Qualified project quantities for every source and element are zero. The known energy subtotal covers priced lines only. The final column shows mass with missing energy estimates.


| Scenario | Qualified kg / MJ | Reference total kg | Earth | Moon | Mercury | asteroid | unassigned | Known reference MJ | Unpriced kg |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| one_earth_pilot | 0 / 0 | 899.2082 | 899.2082 | 0 | 0 | 0 | 0 | 345,683.2757 | 35 |
| earth_pilot_with_compute | 0 / 0 | 1,995.5714 | 1,995.5714 | 0 | 0 | 0 | 0 | 784,228.5557 | 35 |
| moon_pilot | 0 / 0 | 26,377 | 26,377 | 0 | 0 | 0 | 0 | 3,956,550 | 0 |
| moon_prospector | 0 / 0 | 14,159 | 14,159 | 0 | 0 | 0 | 0 | 2,123,850 | 0 |
| moon_reference | 0 / 0 | 100,000 | 100,000 | 0 | 0 | 0 | 0 | 15,000,000 | 0 |
| moon_year_00_flows | 0 / 0 | 700.1649 | 10.1648 | 690 | 0 | 0 | 0 | 105,024.7275 | 0 |
| moon_year_01_flows | 0 / 0 | 1,400.3297 | 20.3297 | 1,380 | 0 | 0 | 0 | 210,049.455 | 0 |
| moon_year_02_flows | 0 / 0 | 1,400.3297 | 20.3297 | 1,380 | 0 | 0 | 0 | 210,049.455 | 0 |
| moon_year_03_flows | 0 / 0 | 1,400.3297 | 20.3297 | 1,380 | 0 | 0 | 0 | 210,049.455 | 0 |
| moon_year_04_flows | 0 / 0 | 1,450.3297 | 70.3297 | 1,380 | 0 | 0 | 0 | 217,549.455 | 0 |
| moon_year_05_flows | 0 / 0 | 1,534.3297 | 154.3297 | 1,380 | 0 | 0 | 0 | 230,149.455 | 0 |
| moon_year_06_flows | 0 / 0 | 1,450.3297 | 70.3297 | 1,380 | 0 | 0 | 0 | 217,549.455 | 0 |
| moon_year_07_flows | 0 / 0 | 1,780.3297 | 400.3297 | 1,380 | 0 | 0 | 0 | 267,049.455 | 0 |
| moon_year_08_flows | 0 / 0 | 10,516.3297 | 9,136.3297 | 1,380 | 0 | 0 | 0 | 1,577,449.455 | 0 |
| moon_year_09_flows | 0 / 0 | 1,450.3297 | 70.3297 | 1,380 | 0 | 0 | 0 | 217,549.455 | 0 |
| moon_year_10_flows | 0 / 0 | 4,139.3297 | 2,759.3297 | 1,380 | 0 | 0 | 0 | 620,899.455 | 0 |
| moon_year_11_flows | 0 / 0 | 1,450.3297 | 70.3297 | 1,380 | 0 | 0 | 0 | 217,549.455 | 0 |
| moon_year_12_flows | 0 / 0 | 1,526.3297 | 146.3297 | 1,380 | 0 | 0 | 0 | 228,949.455 | 0 |
| moon_year_13_flows | 0 / 0 | 1,400.3297 | 20.3297 | 1,380 | 0 | 0 | 0 | 210,049.455 | 0 |
| moon_year_14_flows | 0 / 0 | 1,780.3297 | 400.3297 | 1,380 | 0 | 0 | 0 | 267,049.455 | 0 |
| moon_year_15_flows | 0 / 0 | 2,054.3297 | 674.3297 | 1,380 | 0 | 0 | 0 | 308,149.455 | 0 |
| moon_year_16_flows | 0 / 0 | 10,566.3297 | 9,186.3297 | 1,380 | 0 | 0 | 0 | 1,584,949.455 | 0 |
| moon_year_17_flows | 0 / 0 | 1,450.3297 | 70.3297 | 1,380 | 0 | 0 | 0 | 217,549.455 | 0 |
| moon_year_18_flows | 0 / 0 | 1,400.3297 | 20.3297 | 1,380 | 0 | 0 | 0 | 210,049.455 | 0 |
| moon_year_19_flows | 0 / 0 | 1,450.3297 | 70.3297 | 1,380 | 0 | 0 | 0 | 217,549.455 | 0 |
| moon_year_20_flows | 0 / 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| moon_lifetime_procurement | 0 / 0 | 76,678.4292 | 49,768.4292 | 26,910 | 0 | 0 | 0 | 11,501,764.3725 | 0 |
| moon_district | 0 / 0 | 800,000 | 717,977.5 | 82,022.5 | 0 | 0 | 0 | 1.2e+08 | 0 |
| mercury_seed_freight | 0 / 0 | 100,000 | 100,000 | 0 | 0 | 0 | 0 | 40,000,000 | 0 |
| mercury_commissioned_founder | 0 / 0 | 110,000 | 100,000 | 0 | 10,000 | 0 | 0 | 42,314,731.5716 | 0 |
| mercury_one_daughter | 0 / 0 | 100,000 | 24,774 | 0 | 75,226 | 0 | 0 | 26,320,222.9636 | 0 |
| mercury_grown | 0 / 0 | 410,000 | 174,322 | 0 | 235,678 | 0 | 0 | 1.2128e+08 | 0 |
| mercury_firm | 0 / 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| mercury_growth_procurement | 0 / 0 | 290,060.5 | 290,060.5 | 0 | 0 | 0 | 0 | 1.1602e+08 | 0 |
| mercury_surface_wing_output | 0 / 0 | 97,290 | 19,740 | 0 | 77,550 | 0 | 0 | 24,813,605.759 | 0 |
| mercury_oxygen_works | 0 / 0 | 2,100 | 1,600 | 0 | 500 | 0 | 0 | 840,000 | 0 |
| stand_off_feeder | 0 / 0 | 355.8076 | 49.7765 | 0 | 306.0311 | 0 | 0 | 142,323.04 | 0 |
| bay_optical_space | 0 / 0 | 763.614 | 256.6049 | 0 | 507.0091 | 0 | 0 | 305,445.6 | 0 |
| bay_rf_space | 0 / 0 | 555.614 | 121.4049 | 0 | 434.2091 | 0 | 0 | 222,245.6 | 0 |
| bay_rf_mercury | 0 / 0 | 1,691.614 | 291.8049 | 0 | 1,399.8091 | 0 | 0 | 676,645.6 | 0 |
| bay_rf_moon | 0 / 0 | 1,596.614 | 277.5549 | 1,319.0591 | 0 | 0 | 0 | 638,645.6 | 0 |
| bay_rf_earth | 0 / 0 | 3,746.614 | 3,746.614 | 0 | 0 | 0 | 0 | 1,498,645.6 | 0 |
| independent_receiver_bus | 0 / 0 | 114 | 77.7 | 0 | 36.3 | 0 | 0 | 45,600 | 0 |
| regional_source | 0 / 0 | 77 | 37.3 | 0 | 39.7 | 0 | 0 | 30,800 | 0 |
| optical_source | 0 / 0 | 706 | 523.65 | 0 | 182.35 | 0 | 0 | 282,400 | 0 |
| pallet_witness | 0 / 0 | 0.6122 | 0.6122 | 0 | 0 | 0 | 0 | 244.864 | 0 |
| optional_earth_receiver_field | 0 / 0 | 1.31e+08 | 1.31e+08 | 0 | 0 | 0 | 0 | 5.2402e+10 | 0 |
| regional_space_example | 0 / 0 | 55,638.4 | 12,177.79 | 0 | 43,460.61 | 0 | 0 | 22,255,360 | 0 |
| wireless_baseline | 0 / 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| engine_interface | 0 / 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| moon_freight_pilot | 0 / 0 | 63,800,000 | 63,800,000 | 0 | 0 | 0 | 0 | 1.6921e+08 | 0 |
| moon_freight_expansion | 0 / 0 | 79,790,000 | 79,790,000 | 0 | 0 | 0 | 0 | 2.1162e+08 | 0 |
| mercury_sortie_1 | 0 / 0 | 6.549e+08 | 6.549e+08 | 0 | 0 | 0 | 0 | 2.0638e+09 | 0 |
| mercury_sortie_2 | 0 / 0 | 6.7609e+08 | 6.7609e+08 | 0 | 0 | 0 | 0 | 2.1133e+09 | 0 |
| mercury_sortie_3 | 0 / 0 | 4.5424e+08 | 4.5424e+08 | 0 | 0 | 0 | 0 | 1.4314e+09 | 0 |
| mercury_sortie_4 | 0 / 0 | 8.1338e+08 | 8.1338e+08 | 0 | 0 | 0 | 0 | 2.5606e+09 | 0 |
| logistics_near | 0 / 0 | 2,580.3381 | 2,580.3381 | 0 | 0 | 0 | 0 | 999,034.9717 | 82.7506 |
| logistics_inner | 0 / 0 | 8,139.1305 | 8,139.1305 | 0 | 0 | 0 | 0 | 2,415,784.1834 | 2,099.67 |
| optional_mercury_export_surface | 0 / 0 | 16,800 | 16,800 | 0 | 0 | 0 | 0 | 6,720,000 | 0 |
| optional_mercury_export_orbit | 0 / 0 | 4,000 | 4,000 | 0 | 0 | 0 | 0 | 1,600,000 | 0 |
| optional_mercury_exporter | 0 / 0 | 20,314.6558 | 20,314.6558 | 0 | 0 | 0 | 0 | 1,798,329.5751 | 0 |
| optional_orbit_terminal_launcher | 0 / 0 | 9,850.1278 | 9,850.1278 | 0 | 0 | 0 | 0 | 1,104,295.2994 | 0 |
| lunar_detour | 0 / 0 | 67,676.362 | 8,960 | 58,716.362 | 0 | 0 | 0 | 5,362,266.9649 | 0 |
| campaign_fluids | 0 / 0 | 2.7401e+09 | 2.7401e+09 | 0 | 0 | 0 | 0 | 7.7113e+09 | 2,077.4207 |
| dated_program | 0 / 0 | 2.7422e+09 | 2.7422e+09 | 0 | 0 | 0 | 0 | 8.5574e+09 | 2,182.4207 |
| dated_program_full_cargo_envelope | 0 / 0 | 2.7423e+09 | 2.7423e+09 | 0 | 0 | 0 | 0 | 8.5868e+09 | 2,182.4207 |
| one_industrial_generator | 0 / 0 | 1,368.6674 | 47.5805 | 0 | 1,321.0869 | 0 | 0 | 342,236.2573 | 0 |
| one_current_grade_generator | 0 / 0 | 961.116 | 597.6332 | 0 | 363.4828 | 0 | 0 | 376,181.2533 | 0 |
| moon_phase_2 | 0 / 0 | 906,477 | 542,065 | 364,412 | 0 | 0 | 0 | 1.3597e+08 | 0 |
| moon_phase_2_all_import | 0 / 0 | 906,477 | 906,477 | 0 | 0 | 0 | 0 | 1.3597e+08 | 0 |
| moon_phase_2_depot | 0 / 0 | 3,570 | 3,570 | 0 | 0 | 0 | 0 | 535,500 | 0 |
| moon_phase_2_surface_and_depot | 0 / 0 | 910,047 | 545,635 | 364,412 | 0 | 0 | 0 | 1.3651e+08 | 0 |
| moon_phase_3 | 0 / 0 | 8,827,377 | 5,183,257 | 3,644,120 | 0 | 0 | 0 | 1.3241e+09 | 0 |
| moon_phase_3_all_import | 0 / 0 | 8,827,377 | 8,827,377 | 0 | 0 | 0 | 0 | 1.3241e+09 | 0 |
| moon_phase_3_one_imported_founder | 0 / 0 | 8,827,377 | 5,547,669 | 3,279,708 | 0 | 0 | 0 | 1.3241e+09 | 0 |
| moon_phase_3_depot | 0 / 0 | 35,700 | 35,700 | 0 | 0 | 0 | 0 | 5,355,000 | 0 |
| moon_phase_3_surface_and_depot | 0 / 0 | 8,863,077 | 5,218,957 | 3,644,120 | 0 | 0 | 0 | 1.3295e+09 | 0 |
| moon_phase_2_annual_makeup | 0 / 0 | 10,486.262 | 10,486.262 | 0 | 0 | 0 | 0 | 4,194,504.7952 | 0 |
| moon_phase_2_annual_waste | 0 / 0 | 956,702.5236 | 0 | 0 | 0 | 0 | 956,702.5236 | 0 | 956,702.5236 |
| moon_phase_2_annual_products | 0 / 0 | 256,927.314 | 0 | 246,511.4484 | 0 | 0 | 10,415.8656 | 0 | 256,927.314 |
| moon_phase_3_annual_makeup | 0 / 0 | 104,862.6199 | 104,862.6199 | 0 | 0 | 0 | 0 | 41,945,047.9523 | 0 |
| moon_phase_3_annual_waste | 0 / 0 | 9,567,025.2359 | 0 | 0 | 0 | 0 | 9,567,025.2359 | 0 | 9,567,025.2359 |
| moon_phase_3_annual_products | 0 / 0 | 2,569,273.1402 | 0 | 2,465,114.4842 | 0 | 0 | 104,158.656 | 0 | 2,569,273.1402 |
| mercury_all_local_district | 0 / 0 | 3.08e+08 | 0 | 0 | 3.08e+08 | 0 | 0 | 7.9e+10 | 0 |
| mercury_all_local_district_with_port | 0 / 0 | 3.18e+08 | 0 | 0 | 3.18e+08 | 0 | 0 | 8.15e+10 | 0 |
| mercury_regional_district | 0 / 0 | 1e+08 | 0 | 0 | 77,094,288 | 0 | 22,905,712 | 2.5e+10 | 0 |
| mercury_regional_district_with_port | 0 / 0 | 1.1e+08 | 0 | 0 | 84,094,288 | 0 | 25,905,712 | 2.75e+10 | 0 |
| regional_active_pair | 0 / 0 | 2,465.0306 | 0 | 0 | 1,930.0179 | 0 | 535.0127 | 9,619,449.1195 | 0 |
| regional_first_dispatch | 0 / 0 | 6,459.2439 | 0 | 0 | 5,442.8658 | 0 | 1,016.378 | 11,711,917.1626 | 0 |
| all_local_first_dispatch | 0 / 0 | 6,459.2439 | 0 | 0 | 6,459.2439 | 0 | 0 | 11,711,917.1626 | 0 |
| regional_replacement_dispatch_age_8 | 0 / 0 | 836.7334 | 0 | 0 | 461.6291 | 0 | 375.1043 | 6,597,314.4149 | 0 |
| regional_replacement_dispatch_age_10 | 0 / 0 | 1,201.4795 | 0 | 0 | 1,021.8862 | 0 | 179.5933 | 2,843,204.6329 | 0 |
| regional_replacement_dispatch_age_16 | 0 / 0 | 836.7334 | 0 | 0 | 461.6291 | 0 | 375.1043 | 6,597,314.4149 | 0 |
| capture_1e-06 | 0 / 0 | 2.838e+17 | 9.8661e+15 | 0 | 2.7393e+17 | 0 | 0 | 7.0965e+19 | 0 |
| capture_1e-06_with_loads | 0 / 0 | 5.1114e+17 | 0 | 0 | 4.002e+17 | 0 | 1.1094e+17 | 1.9946e+21 | 0 |
| capture_1e-06_with_surface_capacity | 0 / 0 | 9.6591e+17 | 0 | 0 | 7.4787e+17 | 0 | 2.1804e+17 | 2.1083e+21 | 0 |
| capture_1e-06_gross_first_fill | 0 / 0 | 1.3394e+18 | 0 | 0 | 1.1286e+18 | 0 | 2.1075e+17 | 2.4285e+21 | 0 |
| capture_1e-06_project_first_fill | 0 / 0 | 1.7941e+18 | 5,583,369 | 3,279,708 | 1.4763e+18 | 0 | 3.1785e+17 | 2.5422e+21 | 0 |
| capture_0.001 | 0 / 0 | 2.838e+20 | 9.8661e+18 | 0 | 2.7393e+20 | 0 | 0 | 7.0965e+22 | 0 |
| capture_0.001_with_loads | 0 / 0 | 5.1114e+20 | 0 | 0 | 4.002e+20 | 0 | 1.1094e+20 | 1.9946e+24 | 0 |
| capture_0.001_with_surface_capacity | 0 / 0 | 9.6591e+20 | 0 | 0 | 7.4787e+20 | 0 | 2.1804e+20 | 2.1083e+24 | 0 |
| capture_0.001_gross_first_fill | 0 / 0 | 1.3394e+21 | 0 | 0 | 1.1286e+21 | 0 | 2.1075e+20 | 2.4285e+24 | 0 |
| capture_0.001_project_first_fill | 0 / 0 | 1.7941e+21 | 5,583,369 | 3,279,708 | 1.4763e+21 | 0 | 3.1785e+20 | 2.5422e+24 | 0 |
| capture_0.01 | 0 / 0 | 2.838e+21 | 9.8661e+19 | 0 | 2.7393e+21 | 0 | 0 | 7.0965e+23 | 0 |
| capture_0.01_with_loads | 0 / 0 | 5.1114e+21 | 0 | 0 | 4.002e+21 | 0 | 1.1094e+21 | 1.9946e+25 | 0 |
| capture_0.01_with_surface_capacity | 0 / 0 | 9.6591e+21 | 0 | 0 | 7.4787e+21 | 0 | 2.1804e+21 | 2.1083e+25 | 0 |
| capture_0.01_gross_first_fill | 0 / 0 | 1.3394e+22 | 0 | 0 | 1.1286e+22 | 0 | 2.1075e+21 | 2.4285e+25 | 0 |
| capture_0.01_project_first_fill | 0 / 0 | 1.7941e+22 | 5,583,369 | 3,279,708 | 1.4763e+22 | 0 | 3.1785e+21 | 2.5422e+25 | 0 |
| capture_0.1 | 0 / 0 | 2.838e+22 | 9.8661e+20 | 0 | 2.7393e+22 | 0 | 0 | 7.0965e+24 | 0 |
| capture_0.1_with_loads | 0 / 0 | 5.1114e+22 | 0 | 0 | 4.002e+22 | 0 | 1.1094e+22 | 1.9946e+26 | 0 |
| capture_0.1_with_surface_capacity | 0 / 0 | 9.6591e+22 | 0 | 0 | 7.4787e+22 | 0 | 2.1804e+22 | 2.1083e+26 | 0 |
| capture_0.1_gross_first_fill | 0 / 0 | 1.3394e+23 | 0 | 0 | 1.1286e+23 | 0 | 2.1075e+22 | 2.4285e+26 | 0 |
| capture_0.1_project_first_fill | 0 / 0 | 1.7941e+23 | 5,583,369 | 3,279,708 | 1.4763e+23 | 0 | 3.1785e+22 | 2.5422e+26 | 0 |
| bounded_peak_operating_stock | 0 / 0 | 1.6448e+11 | 0 | 0 | 1.2726e+11 | 0 | 3.7216e+10 | 3.4174e+14 | 0 |
| engine_v3_receiver | 0 / 0 | 27,019,095.8578 | 0 | 0 | 0 | 0 | 27,019,095.8578 | 1.0808e+10 | 95.3394 |
| engine_v3_source_floor | 0 / 0 | 4.9901e+11 | 4.9901e+11 | 0 | 0 | 0 | 0 | 1.996e+14 | 0 |
| engine_v3_source_and_power_floor | 0 / 0 | 6.1993e+11 | 5.0321e+11 | 0 | 1.1672e+11 | 0 | 0 | 2.2984e+14 | 0 |
| engine_v3_enclosed_lab | 0 / 0 | 25,242.6695 | 19,958.3219 | 0 | 5,284.3476 | 0 | 0 | 9,276,145.0292 | 0 |
| engine_v2_withdrawn | 0 / 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| moon_phase_2_freight_system | 0 / 0 | 3,570 | 3,570 | 0 | 0 | 0 | 0 | 535,500 | 0 |
| moon_phase_3_freight_system | 0 / 0 | 35,700 | 35,700 | 0 | 0 | 0 | 0 | 5,355,000 | 0 |

## Open hardware quantities


| Boundary | Part or provider role | Qualified pieces | Reference pieces | Known unit mass kg | Reference total kg |
| --- | --- | --- | --- | --- | --- |
| moon_phase_2_freight_system | Departure service hardware | 0 | unassigned | unpriced | unpriced |
| moon_phase_2_freight_system | Orbit-matching and intercept hardware | 0 | unassigned | unpriced | unpriced |
| dated_program | lunar recipients | 0 | unassigned | 120,000 | unpriced |
| dated_program | lunar depots | 0 | unassigned | unpriced | unpriced |
| dated_program | lunar tankers | 0 | unassigned | unpriced | unpriced |
| dated_program | Mercury dry cargo flights | 0 | unassigned | unpriced | unpriced |
| dated_program | Mercury propellant flights | 0 | unassigned | unpriced | unpriced |
| dated_program | Falcon 9 near-Earth flight | 0 | unassigned | unpriced | unpriced |
| dated_program | Falcon Heavy inner-lane flight | 0 | unassigned | unpriced | unpriced |

The CSV includes these lines with a blank reference mass. Priced totals cover the identified part schedules. The complete end-to-end mass and energy remain open.

## Physical part schedules

Each schedule lists one copy of an article or one explicitly named lot. Scenario multipliers and source-specific elemental masses are provided in the CSV. Source percentages refer to piece mass. All kg and MJ are design values. COL production energy includes ore treatment, purification, fabrication and precision imports at its assumed yields. MERC’s customer service-energy model separately charges specialty goods, transport, losses and replacements. Production energy for other unmeasured hardware uses the labeled MOON or LOG mass-based trial. A blank estimate in CSV is unknown.


### earth_pilot


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collector / PV cassette | Diced active cells (ELO) | 0 / 0 | 160,000 | 0.0004752 | 76.032 | Earth 100% | 30,412.8 |
| collector / PV cassette | Segmented cover slips (glass) | 0 / 0 | 160,000 | 0.00045582 | 72.9316 | Earth 100% | 29,172.64 |
| collector / PV cassette | Blanket carrier (PI) | 0 / 0 | 100 | 0.2219 | 22.1875 | Earth 100% | 8,875 |
| collector / PV cassette | Cell bond pads (epoxy) | 0 / 0 | 160,000 | 8.28e-05 | 13.248 | Earth 100% | 5,299.2 |
| collector / PV cassette | Rear dielectric emitter (coating) | 0 / 0 | 100 | 0.1163 | 11.625 | Earth 100% | 4,650 |
| collector / PV cassette | Serpentine traces (Cu) | 0 / 0 | 320,000 | 5.5848e-05 | 17.8714 | Earth 100% | 7,148.544 |
| collector / PV cassette | Bypass dies with bonds (board) | 0 / 0 | 80,000 | 4.5e-05 | 3.6 | Earth 100% | 1,440 |
| collector / PV cassette | String blocking and fuse (board) | 0 / 0 | 2,000 | 0.0009 | 1.8 | Earth 100% | 720 |
| collector / PV cassette | Cassette strain relief and latch (Ti) | 0 / 0 | 100 | 0.095 | 9.5 | Earth 100% | 3,800 |
| collector / PV cassette | Fold hinge tapes (PI) | 0 / 0 | 800 | 0.0032 | 2.56 | Earth 100% | 1,024 |
| collector / structure | Wing longitudinal tube segments (CFRP) | 0 / 0 | 80 | 0.9973 | 79.7814 | Earth 100% | 31,912.5495 |
| collector / structure | Deployable battens (CFRP) | 0 / 0 | 24 | 0.5953 | 14.2861 | Earth 100% | 5,714.4314 |
| collector / structure | Keyed sleeve and captive pin (Ti) | 0 / 0 | 80 | 0.088 | 7.04 | Earth 100% | 2,816 |
| collector / structure | Perimeter tension cable (steel) | 0 / 0 | 8 | 1.3784 | 11.027 | Earth 100% | 4,410.7961 |
| collector / structure | Cross ties (CFRP) | 0 / 0 | 24 | 0.032 | 0.768 | Earth 100% | 307.2 |
| collector / structure | Spring takeup and load cell (board) | 0 / 0 | 16 | 0.35 | 5.6 | Earth 100% | 2,240 |
| collector / structure | Wing root gimbal and bearing (Al) | 0 / 0 | 4 | 5.5 | 22 | Earth 100% | 8,800 |
| collector / structure | Cant motor encoder and fail-feather spring (magnet) | 0 / 0 | 4 | 2.4 | 9.6 | Earth 100% | 3,840 |
| collector / structure | Deployment drums brakes and ratchets (Al) | 0 / 0 | 8 | 1.8 | 14.4 | Earth 100% | 5,760 |
| collector / structure | Hub yoke and panel frames (Al) | 0 / 0 | 1 | 34 | 34 | Earth 100% | 13,600 |
| collector / repair | Grapple sockets and mating guides (Ti) | 0 / 0 | 8 | 0.46 | 3.68 | Earth 100% | 1,472 |
| collector / repair | Cassette edge jumper plug (board) | 0 / 0 | 100 | 0.037 | 3.7 | Earth 100% | 1,480 |
| collector / repair | Tether points guide saddles fasteners (steel) | 0 / 0 | 400 | 0.018 | 7.2 | Earth 100% | 2,880 |
| collector / generator PMAD | Wing quadrant MPPT power stages (board) | 0 / 0 | 20 | 2.5 | 50 | Earth 100% | 20,000 |
| collector / generator PMAD | MPPT cold spreaders (Al) | 0 / 0 | 20 | 2.376 | 47.52 | Earth 100% | 19,008 |
| collector / generator PMAD | MPPT radiating fins (Al) | 0 / 0 | 40 | 1.89 | 75.6 | Earth 100% | 30,240 |
| collector / generator PMAD | MPPT laminated graphite spreader (graphite) | 0 / 0 | 40 | 1.6 | 64 | Earth 100% | 25,600 |
| collector / generator PMAD | Local cassette tap pair (Al) | 0 / 0 | 100 | 0.1512 | 15.12 | Earth 100% | 6,048 |
| collector / generator PMAD | Wing HV trunk pair (Al) | 0 / 0 | 4 | 4.293 | 17.172 | Earth 100% | 6,868.8 |
| collector / generator PMAD | Trunk and tap insulation (PI) | 0 / 0 | 1 | 8.5 | 8.5 | Earth 100% | 3,400 |
| collector / generator PMAD | 1 kV rail isolators and bus bars (board) | 0 / 0 | 6 | 1.55 | 9.3 | Earth 100% | 3,720 |
| collector / flight services | Flight and power supervision computer (board) | 0 / 0 | 3 | 0.95 | 2.85 | Earth 100% | 1,140 |
| collector / flight services | Star tracker and baffle (board) | 0 / 0 | 2 | 0.85 | 1.7 | Earth 100% | 680 |
| collector / flight services | Sun head (board) | 0 / 0 | 8 | 0.038 | 0.304 | Earth 100% | 121.6 |
| collector / flight services | IMU and holdover clock (board) | 0 / 0 | 2 | 0.29 | 0.58 | Earth 100% | 232 |
| collector / flight services | Crosslink transceiver with shutter (board) | 0 / 0 | 2 | 1.4 | 2.8 | Earth 100% | 1,120 |
| collector / flight services | Wheel motor and rotor (magnet) | 0 / 0 | 4 | 1.65 | 6.6 | Earth 100% | 2,640 |
| collector / flight services | Variable reflectance trim patches (PI) | 0 / 0 | 16 | 0.081 | 1.296 | Earth 100% | 518.4 |
| collector / flight services | Battery modules (LiFePO4) | 0 / 0 | 4 | 19 | 76 | Earth 100% | 30,400 |
| collector / flight services | Isolated battery boost and 48 V rails (board) | 0 / 0 | 2 | 1.8 | 3.6 | Earth 100% | 1,440 |
| collector / flight services | Electric propulsion head and processing unit (board) | 0 / 0 | 4 | 2.2 | 8.8 | Earth 100% | 3,520 |
| collector / flight services | Dual xenon bottles (Ti) | 0 / 0 | 2 | 4.6 | 9.2 | Earth 100% | 3,680 |
| collector / flight services | Tank fill usable plus trapped heel (Xe) | 0 / 0 | 2 | 17.5 | 35 | Earth 100% | unpriced |
| collector / flight services | Regulator valves filters and sensors (steel) | 0 / 0 | 2 | 0.76 | 1.52 | Earth 100% | 608 |
| collector / flight services | Tank to thruster capillaries (steel) | 0 / 0 | 4 | 0.0723 | 0.2891 | Earth 100% | 115.6347 |
| collector / flight services | 48 V battery to PPU feeder pairs (Cu) | 0 / 0 | 4 | 0.2148 | 0.8592 | Earth 100% | 343.68 |
| collector / flight services | Local harness telemetry and heater straps (cable) | 0 / 0 | 8 | 0.27 | 2.16 | Earth 100% | 864 |
| collector / flight services | Bus thermal shield and emitter (Al) | 0 / 0 | 2 | 7 | 14 | Earth 100% | 5,600 |

### compute_host


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collector / local compute host | Radiating tile faceplate (Al) | 0 / 0 | 156 | 3.24 | 505.44 | Earth 100% | 202,176 |
| collector / local compute host | Emitter finish and dielectric (coating) | 0 / 0 | 156 | 0.075 | 11.7 | Earth 100% | 4,680 |
| collector / local compute host | Tile ribs and keyed clips (Al) | 0 / 0 | 624 | 0.055 | 34.32 | Earth 100% | 13,728 |
| collector / local compute host | Solid TIM and copper spreader (Cu) | 0 / 0 | 9,984 | 0.0092 | 91.8528 | Earth 100% | 36,741.12 |
| collector / local compute host | Compute package (board) | 0 / 0 | 9,984 | 0.0048 | 47.9232 | Earth 100% | 19,169.28 |
| collector / local compute host | Card SRAM local POL and board (board) | 0 / 0 | 2,496 | 0.058 | 144.768 | Earth 100% | 57,907.2 |
| collector / local compute host | Leaf backbone segments (CFRP) | 0 / 0 | 42 | 0.7 | 29.4 | Earth 100% | 11,760 |
| collector / local compute host | Leaf root hinge and service actuator (magnet) | 0 / 0 | 4 | 2.8 | 11.2 | Earth 100% | 4,480 |
| collector / local compute host | Regulated 1 kV to 48 V converter (board) | 0 / 0 | 8 | 6.5 | 52 | Earth 100% | 20,800 |
| collector / local compute host | Converter dry radiator fins (Al) | 0 / 0 | 8 | 3.24 | 25.92 | Earth 100% | 10,368 |
| collector / local compute host | Endpoint graphite spreader (graphite) | 0 / 0 | 8 | 3.6 | 28.8 | Earth 100% | 11,520 |
| collector / local compute host | Root to endpoint conductor (Al) | 0 / 0 | 2 | 1.296 | 2.592 | Earth 100% | 1,036.8 |
| collector / local compute host | Leaf distribution trunk conductors (Al) | 0 / 0 | 4 | 15.876 | 63.504 | Earth 100% | 25,401.6 |
| collector / local compute host | Tile 48 V feeds and fuses (cable) | 0 / 0 | 156 | 0.1432 | 22.3392 | Earth 100% | 8,935.68 |
| collector / local compute host | Rack protected disconnect (board) | 0 / 0 | 2 | 4.8 | 9.6 | Earth 100% | 3,840 |
| collector / local compute host | Hub to leaf harness insulation (PI) | 0 / 0 | 4 | 0.55 | 2.2 | Earth 100% | 880 |
| collector / local compute host | Data switch and optical connector (board) | 0 / 0 | 8 | 0.45 | 3.6 | Earth 100% | 1,440 |
| collector / local compute host | Leaf shielding and service ties (Al) | 0 / 0 | 156 | 0.059 | 9.204 | Earth 100% | 3,681.6 |

### moon_pilot


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / PV field / Laminated cell wing | cells and coverglass (Si cells and coverglass) | 0 / 0 | 20 | 15 | 300 | Earth 100% | 45,000 |
| moon / PV field / Laminated cell wing | films and adhesive (polymer laminate) | 0 / 0 | 20 | 7 | 140 | Earth 100% | 21,000 |
| moon / PV field / Laminated cell wing | traces and bypasses (Al traces and diode packages) | 0 / 0 | 20 | 4 | 80 | Earth 100% | 12,000 |
| moon / PV field | Pantograph and battens (6061 aluminium and CFRP) | 0 / 0 | 20 | 35 | 700 | Earth 100% | 105,000 |
| moon / PV field | Azimuth head and elevation yoke (Ti shaft, steel bearing, motor, encoder) | 0 / 0 | 20 | 18 | 360 | Earth 100% | 54,000 |
| moon / PV field | Telescopic lattice mast (Al tube, steel pinned collars) | 0 / 0 | 20 | 48 | 960 | Earth 100% | 144,000 |
| moon / PV field | Anchor shoe blocks (glass ceramic, drilled inserts carried by mast) | 0 / 0 | 80 | 7.5 | 600 | Earth 100% | 90,000 |
| moon / Storage | Cell strings with pack monitoring (Li-ion 140 kWh allocation, Cu and Al bus) | 0 / 0 | 9 | 900 | 8,100 | Earth 100% | 1,215,000 |
| moon / Storage | Heated pack enclosure (Al double skin, insulation, disconnect) | 0 / 0 | 9 | 150 | 1,350 | Earth 100% | 202,500 |
| moon / Distribution | Feeder reel (paired insulated Al conductor and abrasion jacket) | 0 / 0 | 4 | 170 | 680 | Earth 100% | 102,000 |
| moon / Distribution | Converter and protection rack (SiC, Al coldplate, Cu/Al bars) | 0 / 0 | 2 | 370 | 740 | Earth 100% | 111,000 |
| moon / Distribution | Fiber and sensor reel (silica fiber, polymer, copper) | 0 / 0 | 2 | 68 | 136 | Earth 100% | 20,400 |
| moon / Diggers | Drums with teeth (Ti shell, hardfaced steel teeth) | 0 / 0 | 2 | 42 | 84 | Earth 100% | 12,600 |
| moon / Diggers | Arms and sealed drum drives (Al box, steel gears and motors) | 0 / 0 | 2 | 37 | 74 | Earth 100% | 11,100 |
| moon / Diggers | Chassis with power and avionics (Al, harness, Li-ion, cameras and controller) | 0 / 0 | 1 | 270 | 270 | Earth 100% | 40,500 |
| moon / Diggers | Wheel and drive (Ti mesh, steel hub and motor) | 0 / 0 | 4 | 23 | 92 | Earth 100% | 13,800 |
| moon / Haulers | Tipping body and lid (Al alloy and replaceable liners) | 0 / 0 | 1 | 135 | 135 | Earth 100% | 20,250 |
| moon / Haulers | Chassis, pack and actuators (Al frame, steel gearing and Li-ion cells) | 0 / 0 | 1 | 375 | 375 | Earth 100% | 56,250 |
| moon / Haulers | Wheel and motor (Ti mesh, Al rim, motor) | 0 / 0 | 4 | 35 | 140 | Earth 100% | 21,000 |
| moon / Prep | Screw feeder and airless transfer sleeve (stainless screw and Al housing) | 0 / 0 | 1 | 180 | 180 | Earth 100% | 27,000 |
| moon / Prep | Replaceable hopper tiles (glass ceramic) | 0 / 0 | 12 | 5 | 60 | Earth 100% | 9,000 |
| moon / Glass shop | Casting dies (steel backing and ceramic insert) | 0 / 0 | 2 | 55 | 110 | Earth 100% | 16,500 |
| moon / Glass shop | Kiln plinth blocks (glass ceramic, outside insulated jacket) | 0 / 0 | 8 | 20 | 160 | Earth 100% | 24,000 |
| moon / Gas shop / Oxygen buffer sphere | welded hemisphere (2219 Al alloy) | 0 / 0 | 2 | 54.625 | 109.25 | Earth 100% | 16,387.5 |
| moon / Gas shop / Oxygen buffer sphere | boss and doubler (pressure fittings) | 0 / 0 | 1 | 8 | 8 | Earth 100% | 1,200 |
| moon / Gas shop / Oxygen buffer sphere | clean valves and regulator (oxygen-compatible metal and seals) | 0 / 0 | 1 | 7 | 7 | Earth 100% | 1,050 |
| moon / Gas shop / Oxygen buffer sphere | relief and transducer (pressure protection and instrumentation) | 0 / 0 | 1 | 5 | 5 | Earth 100% | 750 |
| moon / Gas shop / Oxygen buffer sphere | mounting cradle (structural cradle) | 0 / 0 | 1 | 14 | 14 | Earth 100% | 2,100 |
| moon / Gas shop / Oxygen buffer sphere | tubing, harness and allowance (tube and wiring) | 0 / 0 | 1 | 6.75 | 6.75 | Earth 100% | 1,012.5 |
| moon / Machine shop | Fixture ballast blanks (encapsulated cast mixed alloy trimmed to mass) | 0 / 0 | 4 | 10 | 40 | Earth 100% | 6,000 |
| moon / Thermal / Warm radiator tile and header | radiating face and tubes (Al) | 0 / 0 | 4 | 54 | 216 | Earth 100% | 32,400 |
| moon / Thermal / Warm radiator tile and header | header and frame (header and frame) | 0 / 0 | 4 | 22 | 88 | Earth 100% | 13,200 |
| moon / Thermal / Warm radiator tile and header | coating, fittings and mounts (high-emittance coating and attachment hardware) | 0 / 0 | 4 | 14 | 56 | Earth 100% | 8,400 |
| moon / Thermal / Cold radiator tile and header | radiating face and tubes (Al) | 0 / 0 | 10 | 54 | 540 | Earth 100% | 81,000 |
| moon / Thermal / Cold radiator tile and header | header and frame (header and frame) | 0 / 0 | 10 | 22 | 220 | Earth 100% | 33,000 |
| moon / Thermal / Cold radiator tile and header | coating, fittings and mounts (high-emittance coating and attachment hardware) | 0 / 0 | 10 | 14 | 140 | Earth 100% | 21,000 |
| moon / Thermal | Shade and strut set (Al foil, glass fiber, Al) | 0 / 0 | 14 | 35 | 490 | Earth 100% | 73,500 |
| moon / Thermal | Radiator foot tiles (glass ceramic) | 0 / 0 | 56 | 7.5 | 420 | Earth 100% | 63,000 |
| moon / Civils | Service apron pavers (sintered glass ceramic) | 0 / 0 | 24 | 12.5 | 300 | Earth 100% | 45,000 |
| moon / Communications | Terminal and mast (Al dish, S/X band radio, clock, fiber gateway) | 0 / 0 | 1 | 215 | 215 | Earth 100% | 32,250 |
| moon / Communications | Local mesh node (Al enclosure, antenna, battery) | 0 / 0 | 3 | 30 | 90 | Earth 100% | 13,500 |
| moon / Freight handling | Lidded export stillage (Al honeycomb, glass cloth, padded nests) | 0 / 0 | 2 | 85 | 170 | Earth 100% | 25,500 |
| moon / Civils | Crane ground pads (glass ceramic) | 0 / 0 | 4 | 50 | 200 | Earth 100% | 30,000 |
| moon / Survey | Manipulator service crawler (Al truss, gear motors, stereo head, drawbar) | 0 / 0 | 1 | 750 | 750 | Earth 100% | 112,500 |
| moon / Survey | Core and grade package (steel drill and sampler, XRF, contamination blanks) | 0 / 0 | 1 | 320 | 320 | Earth 100% | 48,000 |
| moon / Deployment | Foldout ramp and winch (Al honeycomb, cable, powered capstan, lander sockets) | 0 / 0 | 1 | 625 | 625 | Earth 100% | 93,750 |
| moon / Deployment | Knockdown A-frame (Al tubular legs, steel winch, load cell) | 0 / 0 | 1 | 380 | 380 | Earth 100% | 57,000 |
| moon / Deployment | Black-start station (isolated 12 kWh Li-ion pack, auxiliary PV charge input, 48 V bus) | 0 / 0 | 1 | 120 | 120 | Earth 100% | 18,000 |
| moon / Prep | Sample crusher and screen (steel jaws, ceramic screen, sealed Al hopper) | 0 / 0 | 1 | 370 | 370 | Earth 100% | 55,500 |
| moon / Glass shop / Batch glass kiln and press | crucible and liner (refractory hot face and liner) | 0 / 0 | 1 | 100 | 100 | Earth 100% | 15,000 |
| moon / Glass shop / Batch glass kiln and press | insulation and heater (insulation and Mo elements) | 0 / 0 | 1 | 105 | 105 | Earth 100% | 15,750 |
| moon / Glass shop / Batch glass kiln and press | press (mechanical press) | 0 / 0 | 1 | 155 | 155 | Earth 100% | 23,250 |
| moon / Glass shop / Batch glass kiln and press | frame and transfer hardware (frame and transfer hardware) | 0 / 0 | 1 | 240 | 240 | Earth 100% | 36,000 |
| moon / Glass shop | Anneal and inspection bench (steel frame, ceramic oven, polarimeter, gauges) | 0 / 0 | 1 | 280 | 280 | Earth 100% | 42,000 |
| moon / MRE cells / Twin test cartridge and furnace | insulated liner (refractory and insulation) | 0 / 0 | 2 | 35 | 70 | Earth 100% | 10,500 |
| moon / MRE cells / Twin test cartridge and furnace | electrodes and feeds (Mo, Ir-facing and feeds) | 0 / 0 | 1 | 25 | 25 | Earth 100% | 3,750 |
| moon / MRE cells / Twin test cartridge and furnace | shields and heaters (thermal shields and Mo heater) | 0 / 0 | 1 | 70 | 70 | Earth 100% | 10,500 |
| moon / MRE cells / Twin test cartridge and furnace | hood and tap (gas hood and tap) | 0 / 0 | 1 | 45 | 45 | Earth 100% | 6,750 |
| moon / MRE cells / Twin test cartridge and furnace | cooled frame and jacket (frame and coolant jacket) | 0 / 0 | 1 | 115 | 115 | Earth 100% | 17,250 |
| moon / MRE cells | Isolated programmable supplies (SiC, laminated Cu bus and floating measurement leads) | 0 / 0 | 2 | 38 | 76 | Earth 100% | 11,400 |
| moon / Gas shop | Gas cleanup and metering skid (oxygen-clean steel trap, oil-free compressor, analyzer, valves) | 0 / 0 | 1 | 170 | 170 | Earth 100% | 25,500 |
| moon / Machine shop | Repair fixture and grinding bench (diamond cutter, steel frame, clamp and gauge blocks) | 0 / 0 | 1 | 495 | 495 | Earth 100% | 74,250 |
| moon / Assay and fab / Sealed coupon deposition bench | chamber and lock (vacuum chamber) | 0 / 0 | 1 | 155 | 155 | Earth 100% | 23,250 |
| moon / Assay and fab / Sealed coupon deposition bench | sources and masks (Si source and masks) | 0 / 0 | 1 | 105 | 105 | Earth 100% | 15,750 |
| moon / Assay and fab / Sealed coupon deposition bench | heated platen (heated substrate table) | 0 / 0 | 1 | 65 | 65 | Earth 100% | 9,750 |
| moon / Assay and fab / Sealed coupon deposition bench | pumps (dry and high-vacuum pumps) | 0 / 0 | 1 | 115 | 115 | Earth 100% | 17,250 |
| moon / Assay and fab / Sealed coupon deposition bench | handler and supports (mechanical handling and supports) | 0 / 0 | 1 | 100 | 100 | Earth 100% | 15,000 |
| moon / Assay and fab | Wired assay and inspection drawer (XRF, optical microscopy, IV, mass spectrometer, computer, cold plate) | 0 / 0 | 1 | 410 | 410 | Earth 100% | 61,500 |
| moon / Thermal | Loop pump and drainback package (metal pump, exchanger, drainback tank, glycol or silicone oil) | 0 / 0 | 2 | 165 | 330 | Earth 100% | 49,500 |
| moon / Thermal | Twin tube branch kit (Al pipe, flexible steel joints, insulation and coolant) | 0 / 0 | 4 | 65 | 260 | Earth 100% | 39,000 |
| moon / Civils | Portable service canopy (Al truss, dust shutters and foil skins) | 0 / 0 | 1 | 320 | 320 | Earth 100% | 48,000 |
| moon / Freight handling | Receipt scale and rack (Al rack, load cells, QR tag reader and clamp) | 0 / 0 | 1 | 105 | 105 | Earth 100% | 15,750 |
| moon / Maintenance | Hot cartridge and electrode pack (MgO, Mo, Ir-facing, oxygen-compatible seals) | 0 / 0 | 4 | 25 | 100 | Earth 100% | 15,000 |
| moon / Maintenance | Spares, targets and fluids lockers (drives, pump, contact parts, Si, seals, wash water and standards) | 0 / 0 | 4 | 160 | 640 | Earth 100% | 96,000 |

### moon_prospector


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / PV field / Laminated cell wing | cells and coverglass (Si cells and coverglass) | 0 / 0 | 8 | 15 | 120 | Earth 100% | 18,000 |
| moon / PV field / Laminated cell wing | films and adhesive (polymer laminate) | 0 / 0 | 8 | 7 | 56 | Earth 100% | 8,400 |
| moon / PV field / Laminated cell wing | traces and bypasses (Al traces and diode packages) | 0 / 0 | 8 | 4 | 32 | Earth 100% | 4,800 |
| moon / PV field | Pantograph and battens (6061 aluminium and CFRP) | 0 / 0 | 8 | 35 | 280 | Earth 100% | 42,000 |
| moon / PV field | Azimuth head and elevation yoke (Ti shaft, steel bearing, motor, encoder) | 0 / 0 | 8 | 18 | 144 | Earth 100% | 21,600 |
| moon / PV field | Telescopic lattice mast (Al tube, steel pinned collars) | 0 / 0 | 8 | 48 | 384 | Earth 100% | 57,600 |
| moon / PV field | Anchor shoe blocks (glass ceramic, drilled inserts carried by mast) | 0 / 0 | 32 | 7.5 | 240 | Earth 100% | 36,000 |
| moon / Storage | Cell strings with pack monitoring (Li-ion 140 kWh allocation, Cu and Al bus) | 0 / 0 | 7 | 900 | 6,300 | Earth 100% | 945,000 |
| moon / Storage | Heated pack enclosure (Al double skin, insulation, disconnect) | 0 / 0 | 7 | 150 | 1,050 | Earth 100% | 157,500 |
| moon / Distribution | Feeder reel (paired insulated Al conductor and abrasion jacket) | 0 / 0 | 2 | 170 | 340 | Earth 100% | 51,000 |
| moon / Distribution | Converter and protection rack (SiC, Al coldplate, Cu/Al bars) | 0 / 0 | 1 | 370 | 370 | Earth 100% | 55,500 |
| moon / Distribution | Fiber and sensor reel (silica fiber, polymer, copper) | 0 / 0 | 1 | 68 | 68 | Earth 100% | 10,200 |
| moon / Thermal / Cold radiator tile and header | radiating face and tubes (Al) | 0 / 0 | 8 | 54 | 432 | Earth 100% | 64,800 |
| moon / Thermal / Cold radiator tile and header | header and frame (header and frame) | 0 / 0 | 8 | 22 | 176 | Earth 100% | 26,400 |
| moon / Thermal / Cold radiator tile and header | coating, fittings and mounts (high-emittance coating and attachment hardware) | 0 / 0 | 8 | 14 | 112 | Earth 100% | 16,800 |
| moon / Thermal | Shade and strut set (Al foil, glass fiber, Al) | 0 / 0 | 8 | 35 | 280 | Earth 100% | 42,000 |
| moon / Thermal | Radiator foot tiles (glass ceramic) | 0 / 0 | 32 | 7.5 | 240 | Earth 100% | 36,000 |
| moon / Communications | Terminal and mast (Al dish, S/X band radio, clock, fiber gateway) | 0 / 0 | 1 | 215 | 215 | Earth 100% | 32,250 |
| moon / Communications | Local mesh node (Al enclosure, antenna, battery) | 0 / 0 | 2 | 30 | 60 | Earth 100% | 9,000 |
| moon / Civils | Crane ground pads (glass ceramic) | 0 / 0 | 4 | 50 | 200 | Earth 100% | 30,000 |
| moon / Survey | Manipulator service crawler (Al truss, gear motors, stereo head, drawbar) | 0 / 0 | 1 | 750 | 750 | Earth 100% | 112,500 |
| moon / Survey | Core and grade package (steel drill and sampler, XRF, contamination blanks) | 0 / 0 | 1 | 320 | 320 | Earth 100% | 48,000 |
| moon / Deployment | Foldout ramp and winch (Al honeycomb, cable, powered capstan, lander sockets) | 0 / 0 | 1 | 625 | 625 | Earth 100% | 93,750 |
| moon / Deployment | Knockdown A-frame (Al tubular legs, steel winch, load cell) | 0 / 0 | 1 | 380 | 380 | Earth 100% | 57,000 |
| moon / Deployment | Black-start station (isolated 12 kWh Li-ion pack, auxiliary PV charge input, 48 V bus) | 0 / 0 | 1 | 120 | 120 | Earth 100% | 18,000 |
| moon / Assay and fab | Wired assay and inspection drawer (XRF, optical microscopy, IV, mass spectrometer, computer, cold plate) | 0 / 0 | 1 | 410 | 410 | Earth 100% | 61,500 |
| moon / Thermal | Loop pump and drainback package (metal pump, exchanger, drainback tank, glycol or silicone oil) | 0 / 0 | 1 | 165 | 165 | Earth 100% | 24,750 |
| moon / Thermal | Twin tube branch kit (Al pipe, flexible steel joints, insulation and coolant) | 0 / 0 | 2 | 65 | 130 | Earth 100% | 19,500 |
| moon / Maintenance | Spares, targets and fluids lockers (drives, pump, contact parts, Si, seals, wash water and standards) | 0 / 0 | 1 | 160 | 160 | Earth 100% | 24,000 |

### moon_reference


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / PV field / Laminated cell wing | cells and coverglass (Si cells and coverglass) | 0 / 0 | 80 | 15 | 1,200 | Earth 100% | 180,000 |
| moon / PV field / Laminated cell wing | films and adhesive (polymer laminate) | 0 / 0 | 80 | 7 | 560 | Earth 100% | 84,000 |
| moon / PV field / Laminated cell wing | traces and bypasses (Al traces and diode packages) | 0 / 0 | 80 | 4 | 320 | Earth 100% | 48,000 |
| moon / PV field | Pantograph and battens (6061 aluminium and CFRP) | 0 / 0 | 80 | 35 | 2,800 | Earth 100% | 420,000 |
| moon / PV field | Azimuth head and elevation yoke (Ti shaft, steel bearing, motor, encoder) | 0 / 0 | 80 | 18 | 1,440 | Earth 100% | 216,000 |
| moon / PV field | Telescopic lattice mast (Al tube, steel pinned collars) | 0 / 0 | 80 | 48 | 3,840 | Earth 100% | 576,000 |
| moon / PV field | Anchor shoe blocks (glass ceramic, drilled inserts carried by mast) | 0 / 0 | 320 | 7.5 | 2,400 | Earth 100% | 360,000 |
| moon / Storage | Cell strings with pack monitoring (Li-ion 140 kWh allocation, Cu and Al bus) | 0 / 0 | 12 | 900 | 10,800 | Earth 100% | 1,620,000 |
| moon / Storage | Heated pack enclosure (Al double skin, insulation, disconnect) | 0 / 0 | 12 | 150 | 1,800 | Earth 100% | 270,000 |
| moon / Distribution | Feeder reel (paired insulated Al conductor and abrasion jacket) | 0 / 0 | 8 | 170 | 1,360 | Earth 100% | 204,000 |
| moon / Distribution | Converter and protection rack (SiC, Al coldplate, Cu/Al bars) | 0 / 0 | 4 | 370 | 1,480 | Earth 100% | 222,000 |
| moon / Distribution | Fiber and sensor reel (silica fiber, polymer, copper) | 0 / 0 | 4 | 68 | 272 | Earth 100% | 40,800 |
| moon / Diggers | Drums with teeth (Ti shell, hardfaced steel teeth) | 0 / 0 | 4 | 42 | 168 | Earth 100% | 25,200 |
| moon / Diggers | Arms and sealed drum drives (Al box, steel gears and motors) | 0 / 0 | 4 | 37 | 148 | Earth 100% | 22,200 |
| moon / Diggers | Chassis with power and avionics (Al, harness, Li-ion, cameras and controller) | 0 / 0 | 2 | 270 | 540 | Earth 100% | 81,000 |
| moon / Diggers | Wheel and drive (Ti mesh, steel hub and motor) | 0 / 0 | 8 | 23 | 184 | Earth 100% | 27,600 |
| moon / Haulers | Tipping body and lid (Al alloy and replaceable liners) | 0 / 0 | 2 | 135 | 270 | Earth 100% | 40,500 |
| moon / Haulers | Chassis, pack and actuators (Al frame, steel gearing and Li-ion cells) | 0 / 0 | 2 | 375 | 750 | Earth 100% | 112,500 |
| moon / Haulers | Wheel and motor (Ti mesh, Al rim, motor) | 0 / 0 | 8 | 35 | 280 | Earth 100% | 42,000 |
| moon / Service rovers | Mobile crane and manipulator (Al truss, steel winch, camera arm, drive pack) | 0 / 0 | 2 | 1,500 | 3,000 | Earth 100% | 450,000 |
| moon / Service rovers | Removable base counterweight (glass ceramic with through-bolt sleeve) | 0 / 0 | 8 | 100 | 800 | Earth 100% | 120,000 |
| moon / Prep | Enclosed receiving hopper and screen (steel mesh, vibrators, Al bin and gate) | 0 / 0 | 1 | 1,450 | 1,450 | Earth 100% | 217,500 |
| moon / Prep | Screw feeder and airless transfer sleeve (stainless screw and Al housing) | 0 / 0 | 3 | 180 | 540 | Earth 100% | 81,000 |
| moon / Prep | Replaceable hopper tiles (glass ceramic) | 0 / 0 | 160 | 5 | 800 | Earth 100% | 120,000 |
| moon / Glass shop | Melt and press furnace (Al frame, refractory crucible, Mo heater, press) | 0 / 0 | 1 | 2,350 | 2,350 | Earth 100% | 352,500 |
| moon / Glass shop | Annealing tunnel and conveyor (steel frame, ceramic rollers, radiant heater) | 0 / 0 | 1 | 1,280 | 1,280 | Earth 100% | 192,000 |
| moon / Glass shop | Casting dies (steel backing and ceramic insert) | 0 / 0 | 12 | 55 | 660 | Earth 100% | 99,000 |
| moon / Glass shop | Kiln plinth blocks (glass ceramic, outside insulated jacket) | 0 / 0 | 100 | 20 | 2,000 | Earth 100% | 300,000 |
| moon / MRE cells | Split vessel and flange (nickel alloy jacket, steel cradle) | 0 / 0 | 2 | 620 | 1,240 | Earth 100% | 186,000 |
| moon / MRE cells | Hot cartridge with electrode shoe (MgO/zirconia liner, Mo cathode, Ir-faced anode target) | 0 / 0 | 2 | 160 | 320 | Earth 100% | 48,000 |
| moon / MRE cells | Thermal shield and heater pack (zirconia insulation, Mo elements) | 0 / 0 | 2 | 180 | 360 | Earth 100% | 54,000 |
| moon / MRE cells | Tap, drive and oxygen hood (Mo, oxide ceramic, cooled alloy hood) | 0 / 0 | 2 | 170 | 340 | Earth 100% | 51,000 |
| moon / MRE cells | Isolated rectifier and leads (Cu bus, SiC supply, Al coldplate) | 0 / 0 | 2 | 680 | 1,360 | Earth 100% | 204,000 |
| moon / Gas shop | Filter, cooler, analyzer, oil-free compressor (stainless wetted parts, ceramic traps and valves) | 0 / 0 | 2 | 370 | 740 | Earth 100% | 111,000 |
| moon / Gas shop / Oxygen buffer sphere | welded hemisphere (2219 Al alloy) | 0 / 0 | 4 | 54.625 | 218.5 | Earth 100% | 32,775 |
| moon / Gas shop / Oxygen buffer sphere | boss and doubler (pressure fittings) | 0 / 0 | 2 | 8 | 16 | Earth 100% | 2,400 |
| moon / Gas shop / Oxygen buffer sphere | clean valves and regulator (oxygen-compatible metal and seals) | 0 / 0 | 2 | 7 | 14 | Earth 100% | 2,100 |
| moon / Gas shop / Oxygen buffer sphere | relief and transducer (pressure protection and instrumentation) | 0 / 0 | 2 | 5 | 10 | Earth 100% | 1,500 |
| moon / Gas shop / Oxygen buffer sphere | mounting cradle (structural cradle) | 0 / 0 | 2 | 14 | 28 | Earth 100% | 4,200 |
| moon / Gas shop / Oxygen buffer sphere | tubing, harness and allowance (tube and wiring) | 0 / 0 | 2 | 6.75 | 13.5 | Earth 100% | 2,025 |
| moon / Assay and fab | Dirty/clean transfer lock (316L steel, metal gates and seals) | 0 / 0 | 2 | 380 | 760 | Earth 100% | 114,000 |
| moon / Assay and fab | Directional freeze and zone trial station (quartz liners, RF heater, Al frame) | 0 / 0 | 1 | 950 | 950 | Earth 100% | 142,500 |
| moon / Assay and fab | Deposition and activation cluster (steel chamber, Si source, contact heads, handling) | 0 / 0 | 1 | 1,840 | 1,840 | Earth 100% | 276,000 |
| moon / Assay and fab | Metrology and electrical test racks (optics, residual gas analysis, mass spec and IV tester) | 0 / 0 | 2 | 465 | 930 | Earth 100% | 139,500 |
| moon / Assay and fab | Sealed clean canopy and pump set (Al honeycomb, foil barriers, dry and high vacuum pumps) | 0 / 0 | 1 | 1,240 | 1,240 | Earth 100% | 186,000 |
| moon / Assay and fab | Clean-fluid recovery skid (stainless pots, filters, water inventory) | 0 / 0 | 1 | 275 | 275 | Earth 100% | 41,250 |
| moon / Machine shop | Diamond saw, mill and fixture bed (steel, Al, diamond tooling and servos) | 0 / 0 | 1 | 2,400 | 2,400 | Earth 100% | 360,000 |
| moon / Machine shop | Bench, robot and tool changer (Al frame, steel arm, motors and tools) | 0 / 0 | 2 | 740 | 1,480 | Earth 100% | 222,000 |
| moon / Machine shop | Fixture ballast blanks (encapsulated cast mixed alloy trimmed to mass) | 0 / 0 | 80 | 10 | 800 | Earth 100% | 120,000 |
| moon / Thermal / Warm radiator tile and header | radiating face and tubes (Al) | 0 / 0 | 18 | 54 | 972 | Earth 100% | 145,800 |
| moon / Thermal / Warm radiator tile and header | header and frame (header and frame) | 0 / 0 | 18 | 22 | 396 | Earth 100% | 59,400 |
| moon / Thermal / Warm radiator tile and header | coating, fittings and mounts (high-emittance coating and attachment hardware) | 0 / 0 | 18 | 14 | 252 | Earth 100% | 37,800 |
| moon / Thermal / Cold radiator tile and header | radiating face and tubes (Al) | 0 / 0 | 26 | 54 | 1,404 | Earth 100% | 210,600 |
| moon / Thermal / Cold radiator tile and header | header and frame (header and frame) | 0 / 0 | 26 | 22 | 572 | Earth 100% | 85,800 |
| moon / Thermal / Cold radiator tile and header | coating, fittings and mounts (high-emittance coating and attachment hardware) | 0 / 0 | 26 | 14 | 364 | Earth 100% | 54,600 |
| moon / Thermal | Shade and strut set (Al foil, glass fiber, Al) | 0 / 0 | 44 | 35 | 1,540 | Earth 100% | 231,000 |
| moon / Thermal | Pump and heat exchanger rack (metal bellows, water/glycol cold or thermal oil warm) | 0 / 0 | 4 | 320 | 1,280 | Earth 100% | 192,000 |
| moon / Thermal | Hose, flow meter and isolator kits (steel braid, multilayer insulation and coolant) | 0 / 0 | 8 | 85 | 680 | Earth 100% | 102,000 |
| moon / Thermal | Radiator foot tiles (glass ceramic) | 0 / 0 | 176 | 7.5 | 1,320 | Earth 100% | 198,000 |
| moon / Civils | Service gallery shell modules (Al truss, foil panels, foldout floor) | 0 / 0 | 3 | 900 | 2,700 | Earth 100% | 405,000 |
| moon / Civils | Service apron pavers (sintered glass ceramic) | 0 / 0 | 400 | 12.5 | 5,000 | Earth 100% | 750,000 |
| moon / Civils | Survey, pad grading and compactor heads (steel, Al, sensors, actuators) | 0 / 0 | 3 | 425 | 1,275 | Earth 100% | 191,250 |
| moon / Communications | Terminal and mast (Al dish, S/X band radio, clock, fiber gateway) | 0 / 0 | 2 | 215 | 430 | Earth 100% | 64,500 |
| moon / Communications | Local mesh node (Al enclosure, antenna, battery) | 0 / 0 | 8 | 30 | 240 | Earth 100% | 36,000 |
| moon / Freight handling | Lidded export stillage (Al honeycomb, glass cloth, padded nests) | 0 / 0 | 12 | 85 | 1,020 | Earth 100% | 153,000 |
| moon / Freight handling | Scale and pallet handling cart (Al frame, load cells, electric traverse) | 0 / 0 | 1 | 730 | 730 | Earth 100% | 109,500 |
| moon / Maintenance | Replacement hot cartridges and seals (refractory, electrode faces, seals) | 0 / 0 | 12 | 170 | 2,040 | Earth 100% | 306,000 |
| moon / Maintenance | Drives and tools drawer (steel bearings, cutters, motors, lubricants) | 0 / 0 | 12 | 125 | 1,500 | Earth 100% | 225,000 |
| moon / Maintenance | Control and power line-replaceable units (Si electronics, sensors and Cu) | 0 / 0 | 10 | 85 | 850 | Earth 100% | 127,500 |
| moon / Maintenance | Start-up feed and chemicals locker (Si targets, contacts, seals, gases, wash water) | 0 / 0 | 4 | 260 | 1,040 | Earth 100% | 156,000 |
| moon / Civils | Offload gantry and winch bridge (Al trusses, steel cable, brake and drive) | 0 / 0 | 1 | 2,600 | 2,600 | Earth 100% | 390,000 |
| moon / Civils | Crane ground pads (glass ceramic) | 0 / 0 | 16 | 50 | 800 | Earth 100% | 120,000 |
| moon / Civils | Sheltered spare stores (Al truss, foil skins, insulated lockers) | 0 / 0 | 2 | 750 | 1,500 | Earth 100% | 225,000 |
| moon / Freight handling | Stock bays with replaceable liner (Al braced rib cage, lid, basalt cloth liner) | 0 / 0 | 6 | 360 | 2,160 | Earth 100% | 324,000 |
| moon / Assay and fab | Coupon electrorefining and separation bench (steel glovebox, salt retort, vacuum condenser and filters) | 0 / 0 | 1 | 1,300 | 1,300 | Earth 100% | 195,000 |
| moon / Maintenance | Spare pump, heater and coating replacements (alloys, pumps, seals, radiator repair foil) | 0 / 0 | 8 | 175 | 1,400 | Earth 100% | 210,000 |
| moon / Civils | Grading blade, cable trencher and pallet dolly (steel, Al, motor and hardfacing) | 0 / 0 | 2 | 720 | 1,440 | Earth 100% | 216,000 |
| moon / Distribution | Local cable harness and sectional isolators (Al, copper terminations, insulation, metal boxes) | 0 / 0 | 8 | 156 | 1,248 | Earth 100% | 187,200 |
| moon / Maintenance | Replacement glass dies and tool sets (steel, diamond cutters, ceramic wear inserts) | 0 / 0 | 8 | 210 | 1,680 | Earth 100% | 252,000 |
| moon / Maintenance | Backup mobile electronics and battery sled (Al case, lithium-ion, controllers) | 0 / 0 | 2 | 720 | 1,440 | Earth 100% | 216,000 |

### moon_year_00_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 10.1648 | 10.1648 | Earth 100% | 1,524.7275 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 24 | 5 | 120 | Moon 100% | 18,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 5 | 20 | 100 | Moon 100% | 15,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 2 | 10 | 20 | Moon 100% | 3,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 36 | 12.5 | 450 | Moon 100% | 67,500 |

### moon_year_01_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_02_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_03_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_04_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / Maintenance | Hot cartridge and electrode pack (MgO, Mo, Ir-facing, oxygen-compatible seals) | 0 / 0 | 2 | 25 | 50 | Earth 100% | 7,500 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_05_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / Diggers | Drums with teeth (Ti shell, hardfaced steel teeth) | 0 / 0 | 2 | 42 | 84 | Earth 100% | 12,600 |
| moon / Maintenance | Hot cartridge and electrode pack (MgO, Mo, Ir-facing, oxygen-compatible seals) | 0 / 0 | 2 | 25 | 50 | Earth 100% | 7,500 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_06_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / Maintenance | Hot cartridge and electrode pack (MgO, Mo, Ir-facing, oxygen-compatible seals) | 0 / 0 | 2 | 25 | 50 | Earth 100% | 7,500 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_07_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / Thermal | Loop pump and drainback package (metal pump, exchanger, drainback tank, glycol or silicone oil) | 0 / 0 | 2 | 165 | 330 | Earth 100% | 49,500 |
| moon / Maintenance | Hot cartridge and electrode pack (MgO, Mo, Ir-facing, oxygen-compatible seals) | 0 / 0 | 2 | 25 | 50 | Earth 100% | 7,500 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_08_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / Storage | Cell strings with pack monitoring (Li-ion 140 kWh allocation, Cu and Al bus) | 0 / 0 | 9 | 900 | 8,100 | Earth 100% | 1,215,000 |
| moon / Diggers | Arms and sealed drum drives (Al box, steel gears and motors) | 0 / 0 | 2 | 37 | 74 | Earth 100% | 11,100 |
| moon / Diggers | Wheel and drive (Ti mesh, steel hub and motor) | 0 / 0 | 4 | 23 | 92 | Earth 100% | 13,800 |
| moon / Haulers | Wheel and motor (Ti mesh, Al rim, motor) | 0 / 0 | 4 | 35 | 140 | Earth 100% | 21,000 |
| moon / Gas shop | Gas cleanup and metering skid (oxygen-clean steel trap, oil-free compressor, analyzer, valves) | 0 / 0 | 1 | 170 | 170 | Earth 100% | 25,500 |
| moon / Assay and fab / Sealed coupon deposition bench | chamber and lock (vacuum chamber) | 0 / 0 | 1 | 155 | 155 | Earth 100% | 23,250 |
| moon / Assay and fab / Sealed coupon deposition bench | sources and masks (Si source and masks) | 0 / 0 | 1 | 105 | 105 | Earth 100% | 15,750 |
| moon / Assay and fab / Sealed coupon deposition bench | heated platen (heated substrate table) | 0 / 0 | 1 | 65 | 65 | Earth 100% | 9,750 |
| moon / Assay and fab / Sealed coupon deposition bench | pumps (dry and high-vacuum pumps) | 0 / 0 | 1 | 115 | 115 | Earth 100% | 17,250 |
| moon / Assay and fab / Sealed coupon deposition bench | handler and supports (mechanical handling and supports) | 0 / 0 | 1 | 100 | 100 | Earth 100% | 15,000 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_09_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / Maintenance | Hot cartridge and electrode pack (MgO, Mo, Ir-facing, oxygen-compatible seals) | 0 / 0 | 2 | 25 | 50 | Earth 100% | 7,500 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_10_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / PV field | Azimuth head and elevation yoke (Ti shaft, steel bearing, motor, encoder) | 0 / 0 | 20 | 18 | 360 | Earth 100% | 54,000 |
| moon / Distribution | Converter and protection rack (SiC, Al coldplate, Cu/Al bars) | 0 / 0 | 2 | 370 | 740 | Earth 100% | 111,000 |
| moon / Diggers | Drums with teeth (Ti shell, hardfaced steel teeth) | 0 / 0 | 2 | 42 | 84 | Earth 100% | 12,600 |
| moon / Glass shop / Batch glass kiln and press | crucible and liner (refractory hot face and liner) | 0 / 0 | 1 | 100 | 100 | Earth 100% | 15,000 |
| moon / Glass shop / Batch glass kiln and press | insulation and heater (insulation and Mo elements) | 0 / 0 | 1 | 105 | 105 | Earth 100% | 15,750 |
| moon / Glass shop / Batch glass kiln and press | press (mechanical press) | 0 / 0 | 1 | 155 | 155 | Earth 100% | 23,250 |
| moon / Glass shop / Batch glass kiln and press | frame and transfer hardware (frame and transfer hardware) | 0 / 0 | 1 | 240 | 240 | Earth 100% | 36,000 |
| moon / Machine shop | Repair fixture and grinding bench (diamond cutter, steel frame, clamp and gauge blocks) | 0 / 0 | 1 | 495 | 495 | Earth 100% | 74,250 |
| moon / Assay and fab | Wired assay and inspection drawer (XRF, optical microscopy, IV, mass spectrometer, computer, cold plate) | 0 / 0 | 1 | 410 | 410 | Earth 100% | 61,500 |
| moon / Maintenance | Hot cartridge and electrode pack (MgO, Mo, Ir-facing, oxygen-compatible seals) | 0 / 0 | 2 | 25 | 50 | Earth 100% | 7,500 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_11_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / Maintenance | Hot cartridge and electrode pack (MgO, Mo, Ir-facing, oxygen-compatible seals) | 0 / 0 | 2 | 25 | 50 | Earth 100% | 7,500 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_12_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / MRE cells | Isolated programmable supplies (SiC, laminated Cu bus and floating measurement leads) | 0 / 0 | 2 | 38 | 76 | Earth 100% | 11,400 |
| moon / Maintenance | Hot cartridge and electrode pack (MgO, Mo, Ir-facing, oxygen-compatible seals) | 0 / 0 | 2 | 25 | 50 | Earth 100% | 7,500 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_13_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_14_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / Thermal | Loop pump and drainback package (metal pump, exchanger, drainback tank, glycol or silicone oil) | 0 / 0 | 2 | 165 | 330 | Earth 100% | 49,500 |
| moon / Maintenance | Hot cartridge and electrode pack (MgO, Mo, Ir-facing, oxygen-compatible seals) | 0 / 0 | 2 | 25 | 50 | Earth 100% | 7,500 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_15_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / PV field / Laminated cell wing | cells and coverglass (Si cells and coverglass) | 0 / 0 | 20 | 15 | 300 | Earth 100% | 45,000 |
| moon / PV field / Laminated cell wing | films and adhesive (polymer laminate) | 0 / 0 | 20 | 7 | 140 | Earth 100% | 21,000 |
| moon / PV field / Laminated cell wing | traces and bypasses (Al traces and diode packages) | 0 / 0 | 20 | 4 | 80 | Earth 100% | 12,000 |
| moon / Diggers | Drums with teeth (Ti shell, hardfaced steel teeth) | 0 / 0 | 2 | 42 | 84 | Earth 100% | 12,600 |
| moon / Maintenance | Hot cartridge and electrode pack (MgO, Mo, Ir-facing, oxygen-compatible seals) | 0 / 0 | 2 | 25 | 50 | Earth 100% | 7,500 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_16_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / Storage | Cell strings with pack monitoring (Li-ion 140 kWh allocation, Cu and Al bus) | 0 / 0 | 9 | 900 | 8,100 | Earth 100% | 1,215,000 |
| moon / Diggers | Arms and sealed drum drives (Al box, steel gears and motors) | 0 / 0 | 2 | 37 | 74 | Earth 100% | 11,100 |
| moon / Diggers | Wheel and drive (Ti mesh, steel hub and motor) | 0 / 0 | 4 | 23 | 92 | Earth 100% | 13,800 |
| moon / Haulers | Wheel and motor (Ti mesh, Al rim, motor) | 0 / 0 | 4 | 35 | 140 | Earth 100% | 21,000 |
| moon / Gas shop | Gas cleanup and metering skid (oxygen-clean steel trap, oil-free compressor, analyzer, valves) | 0 / 0 | 1 | 170 | 170 | Earth 100% | 25,500 |
| moon / Assay and fab / Sealed coupon deposition bench | chamber and lock (vacuum chamber) | 0 / 0 | 1 | 155 | 155 | Earth 100% | 23,250 |
| moon / Assay and fab / Sealed coupon deposition bench | sources and masks (Si source and masks) | 0 / 0 | 1 | 105 | 105 | Earth 100% | 15,750 |
| moon / Assay and fab / Sealed coupon deposition bench | heated platen (heated substrate table) | 0 / 0 | 1 | 65 | 65 | Earth 100% | 9,750 |
| moon / Assay and fab / Sealed coupon deposition bench | pumps (dry and high-vacuum pumps) | 0 / 0 | 1 | 115 | 115 | Earth 100% | 17,250 |
| moon / Assay and fab / Sealed coupon deposition bench | handler and supports (mechanical handling and supports) | 0 / 0 | 1 | 100 | 100 | Earth 100% | 15,000 |
| moon / Maintenance | Hot cartridge and electrode pack (MgO, Mo, Ir-facing, oxygen-compatible seals) | 0 / 0 | 2 | 25 | 50 | Earth 100% | 7,500 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_17_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / Maintenance | Hot cartridge and electrode pack (MgO, Mo, Ir-facing, oxygen-compatible seals) | 0 / 0 | 2 | 25 | 50 | Earth 100% | 7,500 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_18_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_year_19_flows


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / annual consumables | research_feed_and_wear (purchased research feed and wear) | 0 / 0 | 1 | 20.3297 | 20.3297 | Earth 100% | 3,049.455 |
| moon / Maintenance | Hot cartridge and electrode pack (MgO, Mo, Ir-facing, oxygen-compatible seals) | 0 / 0 | 2 | 25 | 50 | Earth 100% | 7,500 |
| moon / local replacement products | Replaceable hopper tiles (glass stock) | 0 / 0 | 48 | 5 | 240 | Moon 100% | 36,000 |
| moon / local replacement products | Kiln plinth blocks (glass stock) | 0 / 0 | 10 | 20 | 200 | Moon 100% | 30,000 |
| moon / local replacement products | Fixture ballast blanks (glass stock) | 0 / 0 | 4 | 10 | 40 | Moon 100% | 6,000 |
| moon / local replacement products | Service apron pavers (glass stock) | 0 / 0 | 72 | 12.5 | 900 | Moon 100% | 135,000 |

### moon_reference_daughter


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / PV field / Laminated cell wing | cells and coverglass (Si cells and coverglass) | 0 / 0 | 80 | 15 | 1,200 | Earth 100% | 180,000 |
| moon / PV field / Laminated cell wing | films and adhesive (polymer laminate) | 0 / 0 | 80 | 7 | 560 | Earth 100% | 84,000 |
| moon / PV field / Laminated cell wing | traces and bypasses (Al traces and diode packages) | 0 / 0 | 80 | 4 | 320 | Earth 100% | 48,000 |
| moon / PV field | Pantograph and battens (6061 aluminium and CFRP) | 0 / 0 | 80 | 35 | 2,800 | Earth 100% | 420,000 |
| moon / PV field | Azimuth head and elevation yoke (Ti shaft, steel bearing, motor, encoder) | 0 / 0 | 80 | 18 | 1,440 | Earth 100% | 216,000 |
| moon / PV field | Telescopic lattice mast (Al tube, steel pinned collars) | 0 / 0 | 80 | 48 | 3,840 | Earth 100% | 576,000 |
| moon / PV field | Anchor shoe blocks (glass ceramic, drilled inserts carried by mast) | 0 / 0 | 272 | 7.5 | 2,040 | Moon 100% | 306,000 |
| moon / PV field | Anchor shoe blocks (glass ceramic, drilled inserts carried by mast) | 0 / 0 | 48 | 7.5 | 360 | Earth 100% | 54,000 |
| moon / Storage | Cell strings with pack monitoring (Li-ion 140 kWh allocation, Cu and Al bus) | 0 / 0 | 12 | 900 | 10,800 | Earth 100% | 1,620,000 |
| moon / Storage | Heated pack enclosure (Al double skin, insulation, disconnect) | 0 / 0 | 12 | 150 | 1,800 | Earth 100% | 270,000 |
| moon / Distribution | Feeder reel (paired insulated Al conductor and abrasion jacket) | 0 / 0 | 8 | 170 | 1,360 | Earth 100% | 204,000 |
| moon / Distribution | Converter and protection rack (SiC, Al coldplate, Cu/Al bars) | 0 / 0 | 4 | 370 | 1,480 | Earth 100% | 222,000 |
| moon / Distribution | Fiber and sensor reel (silica fiber, polymer, copper) | 0 / 0 | 4 | 68 | 272 | Earth 100% | 40,800 |
| moon / Diggers | Drums with teeth (Ti shell, hardfaced steel teeth) | 0 / 0 | 4 | 42 | 168 | Earth 100% | 25,200 |
| moon / Diggers | Arms and sealed drum drives (Al box, steel gears and motors) | 0 / 0 | 4 | 37 | 148 | Earth 100% | 22,200 |
| moon / Diggers | Chassis with power and avionics (Al, harness, Li-ion, cameras and controller) | 0 / 0 | 2 | 270 | 540 | Earth 100% | 81,000 |
| moon / Diggers | Wheel and drive (Ti mesh, steel hub and motor) | 0 / 0 | 8 | 23 | 184 | Earth 100% | 27,600 |
| moon / Haulers | Tipping body and lid (Al alloy and replaceable liners) | 0 / 0 | 2 | 135 | 270 | Earth 100% | 40,500 |
| moon / Haulers | Chassis, pack and actuators (Al frame, steel gearing and Li-ion cells) | 0 / 0 | 2 | 375 | 750 | Earth 100% | 112,500 |
| moon / Haulers | Wheel and motor (Ti mesh, Al rim, motor) | 0 / 0 | 8 | 35 | 280 | Earth 100% | 42,000 |
| moon / Service rovers | Mobile crane and manipulator (Al truss, steel winch, camera arm, drive pack) | 0 / 0 | 2 | 1,500 | 3,000 | Earth 100% | 450,000 |
| moon / Service rovers | Removable base counterweight (glass ceramic with through-bolt sleeve) | 0 / 0 | 6 | 100 | 600 | Moon 100% | 90,000 |
| moon / Service rovers | Removable base counterweight (glass ceramic with through-bolt sleeve) | 0 / 0 | 2 | 100 | 200 | Earth 100% | 30,000 |
| moon / Prep | Enclosed receiving hopper and screen (steel mesh, vibrators, Al bin and gate) | 0 / 0 | 1 | 1,450 | 1,450 | Earth 100% | 217,500 |
| moon / Prep | Screw feeder and airless transfer sleeve (stainless screw and Al housing) | 0 / 0 | 3 | 180 | 540 | Earth 100% | 81,000 |
| moon / Prep | Replaceable hopper tiles (glass ceramic) | 0 / 0 | 136 | 5 | 680 | Moon 100% | 102,000 |
| moon / Prep | Replaceable hopper tiles (glass ceramic) | 0 / 0 | 24 | 5 | 120 | Earth 100% | 18,000 |
| moon / Glass shop | Melt and press furnace (Al frame, refractory crucible, Mo heater, press) | 0 / 0 | 1 | 2,350 | 2,350 | Earth 100% | 352,500 |
| moon / Glass shop | Annealing tunnel and conveyor (steel frame, ceramic rollers, radiant heater) | 0 / 0 | 1 | 1,280 | 1,280 | Earth 100% | 192,000 |
| moon / Glass shop | Casting dies (steel backing and ceramic insert) | 0 / 0 | 12 | 55 | 660 | Earth 100% | 99,000 |
| moon / Glass shop | Kiln plinth blocks (glass ceramic, outside insulated jacket) | 0 / 0 | 85 | 20 | 1,700 | Moon 100% | 255,000 |
| moon / Glass shop | Kiln plinth blocks (glass ceramic, outside insulated jacket) | 0 / 0 | 15 | 20 | 300 | Earth 100% | 45,000 |
| moon / MRE cells | Split vessel and flange (nickel alloy jacket, steel cradle) | 0 / 0 | 2 | 620 | 1,240 | Earth 100% | 186,000 |
| moon / MRE cells | Hot cartridge with electrode shoe (MgO/zirconia liner, Mo cathode, Ir-faced anode target) | 0 / 0 | 2 | 160 | 320 | Earth 100% | 48,000 |
| moon / MRE cells | Thermal shield and heater pack (zirconia insulation, Mo elements) | 0 / 0 | 2 | 180 | 360 | Earth 100% | 54,000 |
| moon / MRE cells | Tap, drive and oxygen hood (Mo, oxide ceramic, cooled alloy hood) | 0 / 0 | 2 | 170 | 340 | Earth 100% | 51,000 |
| moon / MRE cells | Isolated rectifier and leads (Cu bus, SiC supply, Al coldplate) | 0 / 0 | 2 | 680 | 1,360 | Earth 100% | 204,000 |
| moon / Gas shop | Filter, cooler, analyzer, oil-free compressor (stainless wetted parts, ceramic traps and valves) | 0 / 0 | 2 | 370 | 740 | Earth 100% | 111,000 |
| moon / Gas shop / Oxygen buffer sphere | welded hemisphere (2219 Al alloy) | 0 / 0 | 4 | 54.625 | 218.5 | Earth 100% | 32,775 |
| moon / Gas shop / Oxygen buffer sphere | boss and doubler (pressure fittings) | 0 / 0 | 2 | 8 | 16 | Earth 100% | 2,400 |
| moon / Gas shop / Oxygen buffer sphere | clean valves and regulator (oxygen-compatible metal and seals) | 0 / 0 | 2 | 7 | 14 | Earth 100% | 2,100 |
| moon / Gas shop / Oxygen buffer sphere | relief and transducer (pressure protection and instrumentation) | 0 / 0 | 2 | 5 | 10 | Earth 100% | 1,500 |
| moon / Gas shop / Oxygen buffer sphere | mounting cradle (structural cradle) | 0 / 0 | 2 | 14 | 28 | Earth 100% | 4,200 |
| moon / Gas shop / Oxygen buffer sphere | tubing, harness and allowance (tube and wiring) | 0 / 0 | 2 | 6.75 | 13.5 | Earth 100% | 2,025 |
| moon / Assay and fab | Dirty/clean transfer lock (316L steel, metal gates and seals) | 0 / 0 | 2 | 380 | 760 | Earth 100% | 114,000 |
| moon / Assay and fab | Directional freeze and zone trial station (quartz liners, RF heater, Al frame) | 0 / 0 | 1 | 950 | 950 | Earth 100% | 142,500 |
| moon / Assay and fab | Deposition and activation cluster (steel chamber, Si source, contact heads, handling) | 0 / 0 | 1 | 1,840 | 1,840 | Earth 100% | 276,000 |
| moon / Assay and fab | Metrology and electrical test racks (optics, residual gas analysis, mass spec and IV tester) | 0 / 0 | 2 | 465 | 930 | Earth 100% | 139,500 |
| moon / Assay and fab | Sealed clean canopy and pump set (Al honeycomb, foil barriers, dry and high vacuum pumps) | 0 / 0 | 1 | 1,240 | 1,240 | Earth 100% | 186,000 |
| moon / Assay and fab | Clean-fluid recovery skid (stainless pots, filters, water inventory) | 0 / 0 | 1 | 275 | 275 | Earth 100% | 41,250 |
| moon / Machine shop | Diamond saw, mill and fixture bed (steel, Al, diamond tooling and servos) | 0 / 0 | 1 | 2,400 | 2,400 | Earth 100% | 360,000 |
| moon / Machine shop | Bench, robot and tool changer (Al frame, steel arm, motors and tools) | 0 / 0 | 2 | 740 | 1,480 | Earth 100% | 222,000 |
| moon / Machine shop | Fixture ballast blanks (encapsulated cast mixed alloy trimmed to mass) | 0 / 0 | 68 | 10 | 680 | Moon 100% | 102,000 |
| moon / Machine shop | Fixture ballast blanks (encapsulated cast mixed alloy trimmed to mass) | 0 / 0 | 12 | 10 | 120 | Earth 100% | 18,000 |
| moon / Thermal / Warm radiator tile and header | radiating face and tubes (Al) | 0 / 0 | 18 | 54 | 972 | Earth 100% | 145,800 |
| moon / Thermal / Warm radiator tile and header | header and frame (header and frame) | 0 / 0 | 18 | 22 | 396 | Earth 100% | 59,400 |
| moon / Thermal / Warm radiator tile and header | coating, fittings and mounts (high-emittance coating and attachment hardware) | 0 / 0 | 18 | 14 | 252 | Earth 100% | 37,800 |
| moon / Thermal / Cold radiator tile and header | radiating face and tubes (Al) | 0 / 0 | 26 | 54 | 1,404 | Earth 100% | 210,600 |
| moon / Thermal / Cold radiator tile and header | header and frame (header and frame) | 0 / 0 | 26 | 22 | 572 | Earth 100% | 85,800 |
| moon / Thermal / Cold radiator tile and header | coating, fittings and mounts (high-emittance coating and attachment hardware) | 0 / 0 | 26 | 14 | 364 | Earth 100% | 54,600 |
| moon / Thermal | Shade and strut set (Al foil, glass fiber, Al) | 0 / 0 | 44 | 35 | 1,540 | Earth 100% | 231,000 |
| moon / Thermal | Pump and heat exchanger rack (metal bellows, water/glycol cold or thermal oil warm) | 0 / 0 | 4 | 320 | 1,280 | Earth 100% | 192,000 |
| moon / Thermal | Hose, flow meter and isolator kits (steel braid, multilayer insulation and coolant) | 0 / 0 | 8 | 85 | 680 | Earth 100% | 102,000 |
| moon / Thermal | Radiator foot tiles (glass ceramic) | 0 / 0 | 149 | 7.5 | 1,117.5 | Moon 100% | 167,625 |
| moon / Thermal | Radiator foot tiles (glass ceramic) | 0 / 0 | 27 | 7.5 | 202.5 | Earth 100% | 30,375 |
| moon / Civils | Service gallery shell modules (Al truss, foil panels, foldout floor) | 0 / 0 | 3 | 900 | 2,700 | Earth 100% | 405,000 |
| moon / Civils | Service apron pavers (sintered glass ceramic) | 0 / 0 | 340 | 12.5 | 4,250 | Moon 100% | 637,500 |
| moon / Civils | Service apron pavers (sintered glass ceramic) | 0 / 0 | 60 | 12.5 | 750 | Earth 100% | 112,500 |
| moon / Civils | Survey, pad grading and compactor heads (steel, Al, sensors, actuators) | 0 / 0 | 3 | 425 | 1,275 | Earth 100% | 191,250 |
| moon / Communications | Terminal and mast (Al dish, S/X band radio, clock, fiber gateway) | 0 / 0 | 2 | 215 | 430 | Earth 100% | 64,500 |
| moon / Communications | Local mesh node (Al enclosure, antenna, battery) | 0 / 0 | 8 | 30 | 240 | Earth 100% | 36,000 |
| moon / Freight handling | Lidded export stillage (Al honeycomb, glass cloth, padded nests) | 0 / 0 | 12 | 85 | 1,020 | Earth 100% | 153,000 |
| moon / Freight handling | Scale and pallet handling cart (Al frame, load cells, electric traverse) | 0 / 0 | 1 | 730 | 730 | Earth 100% | 109,500 |
| moon / Maintenance | Replacement hot cartridges and seals (refractory, electrode faces, seals) | 0 / 0 | 12 | 170 | 2,040 | Earth 100% | 306,000 |
| moon / Maintenance | Drives and tools drawer (steel bearings, cutters, motors, lubricants) | 0 / 0 | 12 | 125 | 1,500 | Earth 100% | 225,000 |
| moon / Maintenance | Control and power line-replaceable units (Si electronics, sensors and Cu) | 0 / 0 | 10 | 85 | 850 | Earth 100% | 127,500 |
| moon / Maintenance | Start-up feed and chemicals locker (Si targets, contacts, seals, gases, wash water) | 0 / 0 | 4 | 260 | 1,040 | Earth 100% | 156,000 |
| moon / Civils | Offload gantry and winch bridge (Al trusses, steel cable, brake and drive) | 0 / 0 | 1 | 2,600 | 2,600 | Earth 100% | 390,000 |
| moon / Civils | Crane ground pads (glass ceramic) | 0 / 0 | 13 | 50 | 650 | Moon 100% | 97,500 |
| moon / Civils | Crane ground pads (glass ceramic) | 0 / 0 | 3 | 50 | 150 | Earth 100% | 22,500 |
| moon / Civils | Sheltered spare stores (Al truss, foil skins, insulated lockers) | 0 / 0 | 2 | 750 | 1,500 | Earth 100% | 225,000 |
| moon / Freight handling | Stock bays with replaceable liner (Al braced rib cage, lid, basalt cloth liner) | 0 / 0 | 6 | 360 | 2,160 | Earth 100% | 324,000 |
| moon / Assay and fab | Coupon electrorefining and separation bench (steel glovebox, salt retort, vacuum condenser and filters) | 0 / 0 | 1 | 1,300 | 1,300 | Earth 100% | 195,000 |
| moon / Maintenance | Spare pump, heater and coating replacements (alloys, pumps, seals, radiator repair foil) | 0 / 0 | 8 | 175 | 1,400 | Earth 100% | 210,000 |
| moon / Civils | Grading blade, cable trencher and pallet dolly (steel, Al, motor and hardfacing) | 0 / 0 | 2 | 720 | 1,440 | Earth 100% | 216,000 |
| moon / Distribution | Local cable harness and sectional isolators (Al, copper terminations, insulation, metal boxes) | 0 / 0 | 8 | 156 | 1,248 | Earth 100% | 187,200 |
| moon / Maintenance | Replacement glass dies and tool sets (steel, diamond cutters, ceramic wear inserts) | 0 / 0 | 8 | 210 | 1,680 | Earth 100% | 252,000 |
| moon / Maintenance | Backup mobile electronics and battery sled (Al case, lithium-ion, controllers) | 0 / 0 | 2 | 720 | 1,440 | Earth 100% | 216,000 |

### mercury_boot


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mercury / arrival boot rack | phase-change storage (84 sealed 50 kg water cells with expansion volume) | 0 / 0 | 84 | 50 | 4,200 | Earth 100% | 1,680,000 |
| mercury / arrival boot rack | low-pressure can and compliant bags (Al can and bought expansion bags) | 0 / 0 | 1 | 380 | 380 | Earth 100% | 152,000 |
| mercury / arrival boot rack | multilayer shell and supports (Al foil, low-conductivity supports) | 0 / 0 | 1 | 230 | 230 | Earth 100% | 92,000 |
| mercury / arrival boot rack | battery and cold start controller (imported cells, silicone wiring, Si logic) | 0 / 0 | 1 | 340 | 340 | Earth 100% | 136,000 |
| mercury / arrival boot rack | photovoltaics and DC isolation (four hinged Si/glass wings and DC regulators) | 0 / 0 | 1 | 900 | 900 | Earth 100% | 360,000 |
| mercury / arrival boot rack | unloading winch and anchor frame (Al frame, Fe drum, bought brakes) | 0 / 0 | 1 | 1,020 | 1,020 | Earth 100% | 408,000 |
| mercury / arrival boot rack | unloading rover and leveling legs (Al chassis, Fe feet, bought motors) | 0 / 0 | 1 | 1,600 | 1,600 | Earth 100% | 640,000 |
| mercury / arrival boot rack | radio, independent bus and heaters (Si controls, Al harness, patch radio) | 0 / 0 | 1 | 380 | 380 | Earth 100% | 152,000 |
| mercury / arrival boot rack | dust cover, rail skid and restraints (Al ribs, foil and ceramic standoffs) | 0 / 0 | 1 | 950 | 950 | Earth 100% | 380,000 |

### mercury_shipped_machines


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mercury / mine / M01 Opposed-drum digger | M01-01 frame (AlMg) | 0 / 0 | 2 | 260 | 520 | Earth 100% | 208,000 |
| mercury / mine / M01 Opposed-drum digger | M01-02 two drums (FeSi) | 0 / 0 | 2 | 280 | 560 | Earth 100% | 224,000 |
| mercury / mine / M01 Opposed-drum digger | M01-03 four traction pods (proprietary purchased assembly) | 0 / 0 | 2 | 248 | 496 | Earth 100% | 198,400 |
| mercury / mine / M01 Opposed-drum digger | M01-04 hopper (AlMg) | 0 / 0 | 2 | 122 | 244 | Earth 100% | 97,600 |
| mercury / mine / M01 Opposed-drum digger | M01-05 drive controller battery (proprietary purchased assembly) | 0 / 0 | 2 | 140 | 280 | Earth 100% | 112,000 |
| mercury / mine / M02 Haul cart with covered hopper | M02-01 hopper and chassis (AlMg) | 0 / 0 | 3 | 450 | 1,350 | Earth 100% | 540,000 |
| mercury / mine / M02 Haul cart with covered hopper | M02-02 track shoes (FeSi) | 0 / 0 | 3 | 130 | 390 | Earth 100% | 156,000 |
| mercury / mine / M02 Haul cart with covered hopper | M02-03 drive and encoder (proprietary purchased assembly) | 0 / 0 | 3 | 180 | 540 | Earth 100% | 216,000 |
| mercury / mine / M03 Jaw mill and screen | M03-01 mill shell (AlMg) | 0 / 0 | 2 | 470 | 940 | Earth 100% | 376,000 |
| mercury / mine / M03 Jaw mill and screen | M03-02 replaceable jaw (Alumina) | 0 / 0 | 2 | 360 | 720 | Earth 100% | 288,000 |
| mercury / mine / M03 Jaw mill and screen | M03-03 crusher shaft (FeSi) | 0 / 0 | 2 | 290 | 580 | Earth 100% | 232,000 |
| mercury / mine / M03 Jaw mill and screen | M03-04 drive bearing and screen (proprietary purchased assembly) | 0 / 0 | 2 | 260 | 520 | Earth 100% | 208,000 |
| mercury / mine / M04 Weigh feeder and dust enclosure | M04-01 duct (AlMg) | 0 / 0 | 2 | 400 | 800 | Earth 100% | 320,000 |
| mercury / mine / M04 Weigh feeder and dust enclosure | M04-02 ceramic lining (Silica) | 0 / 0 | 2 | 100 | 200 | Earth 100% | 80,000 |
| mercury / mine / M04 Weigh feeder and dust enclosure | M04-03 load cell seals and drive (proprietary purchased assembly) | 0 / 0 | 2 | 130 | 260 | Earth 100% | 104,000 |
| mercury / refinery / M05 Sealed de-volatilizer and condenser | M05-01 retort (Magnesia) | 0 / 0 | 2 | 430 | 860 | Earth 100% | 344,000 |
| mercury / refinery / M05 Sealed de-volatilizer and condenser | M05-02 furnace casing (AlMg) | 0 / 0 | 2 | 280 | 560 | Earth 100% | 224,000 |
| mercury / refinery / M05 Sealed de-volatilizer and condenser | M05-03 trap pair (Silica) | 0 / 0 | 2 | 150 | 300 | Earth 100% | 120,000 |
| mercury / refinery / M05 Sealed de-volatilizer and condenser | M05-04 lock drive and assay manifold (proprietary purchased assembly) | 0 / 0 | 2 | 290 | 580 | Earth 100% | 232,000 |
| mercury / refinery / M06 Electrolysis vessel with replaceable liner | M06-01 hot liner (Magnesia) | 0 / 0 | 2 | 850 | 1,700 | Earth 100% | 680,000 |
| mercury / refinery / M06 Electrolysis vessel with replaceable liner | M06-02 cold shell (FeSi) | 0 / 0 | 2 | 655 | 1,310 | Earth 100% | 524,000 |
| mercury / refinery / M06 Electrolysis vessel with replaceable liner | M06-03 electrode lid and inserts (proprietary purchased assembly) | 0 / 0 | 2 | 390 | 780 | Earth 100% | 312,000 |
| mercury / refinery / M06 Electrolysis vessel with replaceable liner | M06-04 insulation box (Alumina) | 0 / 0 | 2 | 475 | 950 | Earth 100% | 380,000 |
| mercury / refinery / M06 Electrolysis vessel with replaceable liner | M06-05 two cooled taps (AlMg) | 0 / 0 | 2 | 340 | 680 | Earth 100% | 272,000 |
| mercury / refinery / M06 Electrolysis vessel with replaceable liner | M06-06 base (FeSi) | 0 / 0 | 2 | 490 | 980 | Earth 100% | 392,000 |
| mercury / refinery / M07 Hot bus and regulated supply | M07-01 bus (Al99) | 0 / 0 | 2 | 410 | 820 | Earth 100% | 328,000 |
| mercury / refinery / M07 Hot bus and regulated supply | M07-02 isolators (Alumina) | 0 / 0 | 2 | 75 | 150 | Earth 100% | 60,000 |
| mercury / refinery / M07 Hot bus and regulated supply | M07-03 rectifier module (proprietary purchased assembly) | 0 / 0 | 2 | 295 | 590 | Earth 100% | 236,000 |
| mercury / refinery / M08 Settler and casting station | M08-01 tundish (Alumina) | 0 / 0 | 2 | 390 | 780 | Earth 100% | 312,000 |
| mercury / refinery / M08 Settler and casting station | M08-02 mold and rails (FeSi) | 0 / 0 | 2 | 400 | 800 | Earth 100% | 320,000 |
| mercury / refinery / M08 Settler and casting station | M08-03 frame (AlMg) | 0 / 0 | 2 | 220 | 440 | Earth 100% | 176,000 |
| mercury / refinery / M08 Settler and casting station | M08-04 actuator and tooling (proprietary purchased assembly) | 0 / 0 | 2 | 170 | 340 | Earth 100% | 136,000 |
| mercury / refinery / M09 Zone refining and distillation bay | M09-01 trough (Silica) | 0 / 0 | 2 | 140 | 280 | Earth 100% | 112,000 |
| mercury / refinery / M09 Zone refining and distillation bay | M09-02 heater and drive (proprietary purchased assembly) | 0 / 0 | 2 | 210 | 420 | Earth 100% | 168,000 |
| mercury / refinery / M09 Zone refining and distillation bay | M09-03 enclosure (AlMg) | 0 / 0 | 2 | 270 | 540 | Earth 100% | 216,000 |
| mercury / refinery / M09 Zone refining and distillation bay | M09-04 pump and traps (proprietary purchased assembly) | 0 / 0 | 2 | 190 | 380 | Earth 100% | 152,000 |
| mercury / refinery / M09 Zone refining and distillation bay | M09-05 bed (FeSi) | 0 / 0 | 2 | 230 | 460 | Earth 100% | 184,000 |
| mercury / refinery / M10 Gas trap and oxygen manifold | M10-01 trap housings (AlMg) | 0 / 0 | 2 | 200 | 400 | Earth 100% | 160,000 |
| mercury / refinery / M10 Gas trap and oxygen manifold | M10-02 filter ceramics (Alumina) | 0 / 0 | 2 | 75 | 150 | Earth 100% | 60,000 |
| mercury / refinery / M10 Gas trap and oxygen manifold | M10-03 valve analysis and seals (proprietary purchased assembly) | 0 / 0 | 2 | 125 | 250 | Earth 100% | 100,000 |
| mercury / fab / M11 Strip caster and finishing rollers | M11-01 two hollow work rolls (FeSi) | 0 / 0 | 2 | 380 | 760 | Earth 100% | 304,000 |
| mercury / fab / M11 Strip caster and finishing rollers | M11-02 frame (AlMg) | 0 / 0 | 2 | 320 | 640 | Earth 100% | 256,000 |
| mercury / fab / M11 Strip caster and finishing rollers | M11-03 feed die (Alumina) | 0 / 0 | 2 | 180 | 360 | Earth 100% | 144,000 |
| mercury / fab / M11 Strip caster and finishing rollers | M11-04 gap gauge drive bearings (proprietary purchased assembly) | 0 / 0 | 2 | 170 | 340 | Earth 100% | 136,000 |
| mercury / fab / M12 Si layer deposition and anneal chamber | M12-01 ribbed shell and bed (AlMg) | 0 / 0 | 2 | 690 | 1,380 | Earth 100% | 552,000 |
| mercury / fab / M12 Si layer deposition and anneal chamber | M12-02 six carrier rollers (FeSi) | 0 / 0 | 2 | 156 | 312 | Earth 100% | 124,800 |
| mercury / fab / M12 Si layer deposition and anneal chamber | M12-03 platen (Silica) | 0 / 0 | 2 | 240 | 480 | Earth 100% | 192,000 |
| mercury / fab / M12 Si layer deposition and anneal chamber | M12-04 two deposition heads (proprietary purchased assembly) | 0 / 0 | 2 | 310 | 620 | Earth 100% | 248,000 |
| mercury / fab / M12 Si layer deposition and anneal chamber | M12-05 tension and inspection (proprietary purchased assembly) | 0 / 0 | 2 | 154 | 308 | Earth 100% | 123,200 |
| mercury / fab / M13 Mask aligner contact and bond station | M13-01 stage (AlMg) | 0 / 0 | 2 | 260 | 520 | Earth 100% | 208,000 |
| mercury / fab / M13 Mask aligner contact and bond station | M13-02 optical bench (Silica) | 0 / 0 | 2 | 120 | 240 | Earth 100% | 96,000 |
| mercury / fab / M13 Mask aligner contact and bond station | M13-03 aligner and masks (proprietary purchased assembly) | 0 / 0 | 2 | 240 | 480 | Earth 100% | 192,000 |
| mercury / fab / M14 Extrusion and tube seam former | M14-01 bed (AlMg) | 0 / 0 | 2 | 340 | 680 | Earth 100% | 272,000 |
| mercury / fab / M14 Extrusion and tube seam former | M14-02 tools (FeSi) | 0 / 0 | 2 | 245 | 490 | Earth 100% | 196,000 |
| mercury / fab / M14 Extrusion and tube seam former | M14-03 actuation and gauges (proprietary purchased assembly) | 0 / 0 | 2 | 175 | 350 | Earth 100% | 140,000 |
| mercury / fab / M15 Glass draw and cut line | M15-01 frame (AlMg) | 0 / 0 | 2 | 200 | 400 | Earth 100% | 160,000 |
| mercury / fab / M15 Glass draw and cut line | M15-02 hot trough (Alumina) | 0 / 0 | 2 | 150 | 300 | Earth 100% | 120,000 |
| mercury / fab / M15 Glass draw and cut line | M15-03 cutter and drive (proprietary purchased assembly) | 0 / 0 | 2 | 170 | 340 | Earth 100% | 136,000 |
| mercury / fab / M16 Filtered load-lock and pump | M16-01 pump casing (AlMg) | 0 / 0 | 2 | 115 | 230 | Earth 100% | 92,000 |
| mercury / fab / M16 Filtered load-lock and pump | M16-02 liners (Alumina) | 0 / 0 | 2 | 45 | 90 | Earth 100% | 36,000 |
| mercury / fab / M16 Filtered load-lock and pump | M16-03 pump and filters (proprietary purchased assembly) | 0 / 0 | 2 | 90 | 180 | Earth 100% | 72,000 |
| mercury / assembly / M17 Tile packaging and inspection cell | M17-01 table and enclosure (AlMg) | 0 / 0 | 2 | 330 | 660 | Earth 100% | 264,000 |
| mercury / assembly / M17 Tile packaging and inspection cell | M17-02 pick head (proprietary purchased assembly) | 0 / 0 | 2 | 105 | 210 | Earth 100% | 84,000 |
| mercury / assembly / M17 Tile packaging and inspection cell | M17-03 metrology optics (proprietary purchased assembly) | 0 / 0 | 2 | 85 | 170 | Earth 100% | 68,000 |
| mercury / assembly / M17 Tile packaging and inspection cell | M17-04 fixtures (AlMg) | 0 / 0 | 2 | 100 | 200 | Earth 100% | 80,000 |
| mercury / assembly / M17 Tile packaging and inspection cell | M17-05 controller (proprietary purchased assembly) | 0 / 0 | 2 | 60 | 120 | Earth 100% | 48,000 |
| mercury / assembly / M18 Assembly arm on gantry | M18-01 gantry (AlMg) | 0 / 0 | 2 | 480 | 960 | Earth 100% | 384,000 |
| mercury / assembly / M18 Assembly arm on gantry | M18-02 rails and joints (FeSi) | 0 / 0 | 2 | 260 | 520 | Earth 100% | 208,000 |
| mercury / assembly / M18 Assembly arm on gantry | M18-03 servos and control (proprietary purchased assembly) | 0 / 0 | 2 | 240 | 480 | Earth 100% | 192,000 |
| mercury / assembly / M19 Vacuum thermal and electrical test chamber | M19-01 vessel (AlMg) | 0 / 0 | 1 | 1,100 | 1,100 | Earth 100% | 440,000 |
| mercury / assembly / M19 Vacuum thermal and electrical test chamber | M19-02 windows (Silica) | 0 / 0 | 1 | 210 | 210 | Earth 100% | 84,000 |
| mercury / assembly / M19 Vacuum thermal and electrical test chamber | M19-03 pumps gauges and calibration (proprietary purchased assembly) | 0 / 0 | 1 | 450 | 450 | Earth 100% | 180,000 |
| mercury / assembly / M20 Folding and cassette fixture | M20-01 folding jig (AlMg) | 0 / 0 | 2 | 370 | 740 | Earth 100% | 296,000 |
| mercury / assembly / M20 Folding and cassette fixture | M20-02 pads (Alumina) | 0 / 0 | 2 | 85 | 170 | Earth 100% | 68,000 |
| mercury / assembly / M20 Folding and cassette fixture | M20-03 positioners (proprietary purchased assembly) | 0 / 0 | 2 | 125 | 250 | Earth 100% | 100,000 |
| mercury / assembly / M21 Optical checkout and leak cart | M21-01 table (AlMg) | 0 / 0 | 2 | 180 | 360 | Earth 100% | 144,000 |
| mercury / assembly / M21 Optical checkout and leak cart | M21-02 optical blocks (Silica) | 0 / 0 | 2 | 45 | 90 | Earth 100% | 36,000 |
| mercury / assembly / M21 Optical checkout and leak cart | M21-03 spectrometer and leak head (proprietary purchased assembly) | 0 / 0 | 2 | 155 | 310 | Earth 100% | 124,000 |
| mercury / power / M22 Articulated PV wing | M22-01 silicon absorber strips (Si) | 0 / 0 | 80 | 20 | 1,600 | Earth 100% | 640,000 |
| mercury / power / M22 Articulated PV wing | M22-02 front glass (Silica) | 0 / 0 | 80 | 45 | 3,600 | Earth 100% | 1,440,000 |
| mercury / power / M22 Articulated PV wing | M22-03 contact and dopant kit (proprietary purchased assembly) | 0 / 0 | 80 | 10 | 800 | Earth 100% | 320,000 |
| mercury / power / M22 Articulated PV wing | M22-04 two rib frames (AlMg) | 0 / 0 | 80 | 36 | 2,880 | Earth 100% | 1,152,000 |
| mercury / power / M22 Articulated PV wing | M22-05 gimbal drive (proprietary purchased assembly) | 0 / 0 | 80 | 18 | 1,440 | Earth 100% | 576,000 |
| mercury / power / M22 Articulated PV wing | M22-06 branch harness (Al99) | 0 / 0 | 80 | 9 | 720 | Earth 100% | 288,000 |
| mercury / power / M23 Field inverter and harness | M23-01 housing and bus (AlMg) | 0 / 0 | 8 | 120 | 960 | Earth 100% | 384,000 |
| mercury / power / M23 Field inverter and harness | M23-02 isolation ceramics (Alumina) | 0 / 0 | 8 | 35 | 280 | Earth 100% | 112,000 |
| mercury / power / M23 Field inverter and harness | M23-03 inverter and protection (proprietary purchased assembly) | 0 / 0 | 8 | 125 | 1,000 | Earth 100% | 400,000 |
| mercury / power / M24 Survival battery drawer | M24-01 drawer (AlMg) | 0 / 0 | 8 | 50 | 400 | Earth 100% | 160,000 |
| mercury / power / M24 Survival battery drawer | M24-02 cells BMS and heaters (proprietary purchased assembly) | 0 / 0 | 8 | 190 | 1,520 | Earth 100% | 608,000 |
| mercury / power / M25 Power trunks and disconnects | M25-01 conductor (Al99) | 0 / 0 | 10 | 115 | 1,150 | Earth 100% | 460,000 |
| mercury / power / M25 Power trunks and disconnects | M25-02 standoffs (Alumina) | 0 / 0 | 10 | 35 | 350 | Earth 100% | 140,000 |
| mercury / power / M25 Power trunks and disconnects | M25-03 disconnect and insulation (proprietary purchased assembly) | 0 / 0 | 10 | 30 | 300 | Earth 100% | 120,000 |
| mercury / thermal / M26 Process radiator panels | M26-01 channel skin and frame (AlMg) | 0 / 0 | 40 | 99 | 3,960 | Earth 100% | 1,584,000 |
| mercury / thermal / M26 Process radiator panels | M26-02 couplings (proprietary purchased assembly) | 0 / 0 | 40 | 15 | 600 | Earth 100% | 240,000 |
| mercury / thermal / M26 Process radiator panels | M26-03 finish (Alumina) | 0 / 0 | 40 | 4 | 160 | Earth 100% | 64,000 |
| mercury / thermal / M27 Clean-room radiator panels | M27-01 channel skin and frame (AlMg) | 0 / 0 | 20 | 148 | 2,960 | Earth 100% | 1,184,000 |
| mercury / thermal / M27 Clean-room radiator panels | M27-02 couplings (proprietary purchased assembly) | 0 / 0 | 20 | 20 | 400 | Earth 100% | 160,000 |
| mercury / thermal / M27 Clean-room radiator panels | M27-03 finish (Alumina) | 0 / 0 | 20 | 6 | 120 | Earth 100% | 48,000 |
| mercury / thermal / M28 Drainback pumps and accumulators | M28-01 pressure shell (AlMg) | 0 / 0 | 4 | 205 | 820 | Earth 100% | 328,000 |
| mercury / thermal / M28 Drainback pumps and accumulators | M28-02 mounts (FeSi) | 0 / 0 | 4 | 65 | 260 | Earth 100% | 104,000 |
| mercury / thermal / M28 Drainback pumps and accumulators | M28-03 pump seals and coolant (proprietary purchased assembly) | 0 / 0 | 4 | 150 | 600 | Earth 100% | 240,000 |
| mercury / thermal / M29 Shade baffle and piping cassettes | M29-01 baffle and pipes (AlMg) | 0 / 0 | 6 | 205 | 1,230 | Earth 100% | 492,000 |
| mercury / thermal / M29 Shade baffle and piping cassettes | M29-02 ceramic feet (Alumina) | 0 / 0 | 6 | 35 | 210 | Earth 100% | 84,000 |
| mercury / thermal / M29 Shade baffle and piping cassettes | M29-03 couplings and coating (proprietary purchased assembly) | 0 / 0 | 6 | 30 | 180 | Earth 100% | 72,000 |
| mercury / general / M30 Machine tool and additive repair bed | M30-01 bed ways and clamping (FeSi) | 0 / 0 | 2 | 780 | 1,560 | Earth 100% | 624,000 |
| mercury / general / M30 Machine tool and additive repair bed | M30-02 frame and carriage (AlMg) | 0 / 0 | 2 | 410 | 820 | Earth 100% | 328,000 |
| mercury / general / M30 Machine tool and additive repair bed | M30-03 precision spindle and control (proprietary purchased assembly) | 0 / 0 | 2 | 470 | 940 | Earth 100% | 376,000 |
| mercury / general / M31 Reference metrology and controllers | M31-01 rack (AlMg) | 0 / 0 | 2 | 180 | 360 | Earth 100% | 144,000 |
| mercury / general / M31 Reference metrology and controllers | M31-02 datum block (Silica) | 0 / 0 | 2 | 85 | 170 | Earth 100% | 68,000 |
| mercury / general / M31 Reference metrology and controllers | M31-03 clock reference computer (proprietary purchased assembly) | 0 / 0 | 2 | 335 | 670 | Earth 100% | 268,000 |
| mercury / general / M32 Utility and consumables skids | M32-01 frame (AlMg) | 0 / 0 | 3 | 330 | 990 | Earth 100% | 396,000 |
| mercury / general / M32 Utility and consumables skids | M32-02 process vessel (Silica) | 0 / 0 | 3 | 165 | 495 | Earth 100% | 198,000 |
| mercury / general / M32 Utility and consumables skids | M32-03 supplies (proprietary purchased assembly) | 0 / 0 | 3 | 165 | 495 | Earth 100% | 198,000 |
| mercury / civil / M33 Unpressurized hall shell and sunshade | M33-01 truss (AlMg) | 0 / 0 | 6 | 213.3333 | 1,280 | Earth 100% | 512,000 |
| mercury / civil / M33 Unpressurized hall shell and sunshade | M33-02 cloth panels (Silica) | 0 / 0 | 6 | 140 | 840 | Earth 100% | 336,000 |
| mercury / civil / M33 Unpressurized hall shell and sunshade | M33-03 anchors seals and foil (proprietary purchased assembly) | 0 / 0 | 6 | 90 | 540 | Earth 100% | 216,000 |
| mercury / civil / M34 Service crane and leveling rover | M34-01 boom (AlMg) | 0 / 0 | 2 | 720 | 1,440 | Earth 100% | 576,000 |
| mercury / civil / M34 Service crane and leveling rover | M34-02 joints tracks and base (FeSi) | 0 / 0 | 2 | 500 | 1,000 | Earth 100% | 400,000 |
| mercury / civil / M34 Service crane and leveling rover | M34-03 drive hoist controls (proprietary purchased assembly) | 0 / 0 | 2 | 430 | 860 | Earth 100% | 344,000 |
| mercury / civil / M35 Survey and power anchors | M35-01 mast (AlMg) | 0 / 0 | 20 | 14 | 280 | Earth 100% | 112,000 |
| mercury / civil / M35 Survey and power anchors | M35-02 foot (Alumina) | 0 / 0 | 20 | 29 | 580 | Earth 100% | 232,000 |
| mercury / civil / M35 Survey and power anchors | M35-03 survey head (proprietary purchased assembly) | 0 / 0 | 20 | 6 | 120 | Earth 100% | 48,000 |
| mercury / port / M36 Freight staging enclosure | M36-03 door rollers and seals (proprietary purchased assembly) | 0 / 0 | 2 | 230 | 460 | Earth 100% | 184,000 |
| mercury / port / M37 Handling lift and cradle | M37-03 drives brakes sensors (proprietary purchased assembly) | 0 / 0 | 2 | 440 | 880 | Earth 100% | 352,000 |
| mercury / port / M38 Weighing bay and service fixtures | M38-03 load cells and controls (proprietary purchased assembly) | 0 / 0 | 3 | 240 | 720 | Earth 100% | 288,000 |
| mercury / reserve / M39 Rotating spares fixtures and stores | M39-01 fixtures (AlMg) | 0 / 0 | 7 | 280 | 1,960 | Earth 100% | 784,000 |
| mercury / reserve / M39 Rotating spares fixtures and stores | M39-02 tool blanks (FeSi) | 0 / 0 | 7 | 140 | 980 | Earth 100% | 392,000 |
| mercury / reserve / M39 Rotating spares fixtures and stores | M39-03 initial service stores (proprietary purchased assembly) | 0 / 0 | 7 | 280 | 1,960 | Earth 100% | 784,000 |
| mercury / reserve / M40 Thermal vault liner and charging loop | M40-01 shell (AlMg) | 0 / 0 | 1 | 360 | 360 | Earth 100% | 144,000 |
| mercury / reserve / M40 Thermal vault liner and charging loop | M40-02 feet (Alumina) | 0 / 0 | 1 | 95 | 95 | Earth 100% | 38,000 |
| mercury / reserve / M40 Thermal vault liner and charging loop | M40-03 blanket isolation valves and loop (proprietary purchased assembly) | 0 / 0 | 1 | 245 | 245 | Earth 100% | 98,000 |

### mercury_deferred_stock


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mercury / civil / M33 Unpressurized hall shell and sunshade | M33-01 truss (AlMg) | 0 / 0 | 6 | 176.6667 | 1,060 | Mercury 100% | 245,361.5466 |
| mercury / port / M36 Freight staging enclosure | M36-01 frame (AlMg) | 0 / 0 | 2 | 1,100 | 2,200 | Mercury 100% | 509,240.9458 |
| mercury / port / M36 Freight staging enclosure | M36-02 deck (Alumina) | 0 / 0 | 2 | 570 | 1,140 | Mercury 100% | 263,879.3992 |
| mercury / port / M37 Handling lift and cradle | M37-01 lift frame (AlMg) | 0 / 0 | 2 | 1,060 | 2,120 | Mercury 100% | 490,723.0932 |
| mercury / port / M37 Handling lift and cradle | M37-02 hoist rails (FeSi) | 0 / 0 | 2 | 750 | 1,500 | Mercury 100% | 347,209.7357 |
| mercury / port / M38 Weighing bay and service fixtures | M38-01 frame (AlMg) | 0 / 0 | 3 | 450 | 1,350 | Mercury 100% | 312,488.7622 |
| mercury / port / M38 Weighing bay and service fixtures | M38-02 ceramic feet (Alumina) | 0 / 0 | 3 | 210 | 630 | Mercury 100% | 145,828.089 |

### mercury_daughter


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mercury / mine / M01 Opposed-drum digger | M01-01 frame (AlMg) | 0 / 0 | 2 | 260 | 520 | Mercury 100% | 113,438.4912 |
| mercury / mine / M01 Opposed-drum digger | M01-02 two drums (FeSi) | 0 / 0 | 2 | 280 | 560 | Mercury 100% | 122,164.529 |
| mercury / mine / M01 Opposed-drum digger | M01-03 four traction pods (proprietary purchased assembly) | 0 / 0 | 2 | 248 | 496 | Earth 100% | 198,400 |
| mercury / mine / M01 Opposed-drum digger | M01-04 hopper (AlMg) | 0 / 0 | 2 | 122 | 244 | Mercury 100% | 53,228.8305 |
| mercury / mine / M01 Opposed-drum digger | M01-05 drive controller battery (proprietary purchased assembly) | 0 / 0 | 2 | 140 | 280 | Earth 100% | 112,000 |
| mercury / mine / M02 Haul cart with covered hopper | M02-01 hopper and chassis (AlMg) | 0 / 0 | 3 | 450 | 1,350 | Mercury 100% | 294,503.7753 |
| mercury / mine / M02 Haul cart with covered hopper | M02-02 track shoes (FeSi) | 0 / 0 | 3 | 130 | 390 | Mercury 100% | 85,078.8684 |
| mercury / mine / M02 Haul cart with covered hopper | M02-03 drive and encoder (proprietary purchased assembly) | 0 / 0 | 3 | 180 | 540 | Earth 100% | 216,000 |
| mercury / mine / M03 Jaw mill and screen | M03-01 mill shell (AlMg) | 0 / 0 | 2 | 470 | 940 | Mercury 100% | 205,061.888 |
| mercury / mine / M03 Jaw mill and screen | M03-02 replaceable jaw (Alumina) | 0 / 0 | 2 | 360 | 720 | Mercury 100% | 157,068.6802 |
| mercury / mine / M03 Jaw mill and screen | M03-03 crusher shaft (FeSi) | 0 / 0 | 2 | 290 | 580 | Mercury 100% | 126,527.5479 |
| mercury / mine / M03 Jaw mill and screen | M03-04 drive bearing and screen (proprietary purchased assembly) | 0 / 0 | 2 | 260 | 520 | Earth 100% | 208,000 |
| mercury / mine / M04 Weigh feeder and dust enclosure | M04-01 duct (AlMg) | 0 / 0 | 2 | 400 | 800 | Mercury 100% | 174,520.7557 |
| mercury / mine / M04 Weigh feeder and dust enclosure | M04-02 ceramic lining (Silica) | 0 / 0 | 2 | 100 | 200 | Mercury 100% | 43,630.1889 |
| mercury / mine / M04 Weigh feeder and dust enclosure | M04-03 load cell seals and drive (proprietary purchased assembly) | 0 / 0 | 2 | 130 | 260 | Earth 100% | 104,000 |
| mercury / refinery / M05 Sealed de-volatilizer and condenser | M05-01 retort (Magnesia) | 0 / 0 | 2 | 430 | 860 | Mercury 100% | 187,609.8124 |
| mercury / refinery / M05 Sealed de-volatilizer and condenser | M05-02 furnace casing (AlMg) | 0 / 0 | 2 | 280 | 560 | Mercury 100% | 122,164.529 |
| mercury / refinery / M05 Sealed de-volatilizer and condenser | M05-03 trap pair (Silica) | 0 / 0 | 2 | 150 | 300 | Mercury 100% | 65,445.2834 |
| mercury / refinery / M05 Sealed de-volatilizer and condenser | M05-04 lock drive and assay manifold (proprietary purchased assembly) | 0 / 0 | 2 | 290 | 580 | Earth 100% | 232,000 |
| mercury / refinery / M06 Electrolysis vessel with replaceable liner | M06-01 hot liner (Magnesia) | 0 / 0 | 2 | 850 | 1,700 | Mercury 100% | 370,856.6059 |
| mercury / refinery / M06 Electrolysis vessel with replaceable liner | M06-02 cold shell (FeSi) | 0 / 0 | 2 | 655 | 1,310 | Mercury 100% | 285,777.7375 |
| mercury / refinery / M06 Electrolysis vessel with replaceable liner | M06-03 electrode lid and inserts (proprietary purchased assembly) | 0 / 0 | 2 | 390 | 780 | Earth 100% | 312,000 |
| mercury / refinery / M06 Electrolysis vessel with replaceable liner | M06-04 insulation box (Alumina) | 0 / 0 | 2 | 475 | 950 | Mercury 100% | 207,243.3974 |
| mercury / refinery / M06 Electrolysis vessel with replaceable liner | M06-05 two cooled taps (AlMg) | 0 / 0 | 2 | 340 | 680 | Mercury 100% | 148,342.6424 |
| mercury / refinery / M06 Electrolysis vessel with replaceable liner | M06-06 base (FeSi) | 0 / 0 | 2 | 490 | 980 | Mercury 100% | 213,787.9258 |
| mercury / refinery / M07 Hot bus and regulated supply | M07-01 bus (Al99) | 0 / 0 | 2 | 410 | 820 | Mercury 100% | 178,883.7746 |
| mercury / refinery / M07 Hot bus and regulated supply | M07-02 isolators (Alumina) | 0 / 0 | 2 | 75 | 150 | Mercury 100% | 32,722.6417 |
| mercury / refinery / M07 Hot bus and regulated supply | M07-03 rectifier module (proprietary purchased assembly) | 0 / 0 | 2 | 295 | 590 | Earth 100% | 236,000 |
| mercury / refinery / M08 Settler and casting station | M08-01 tundish (Alumina) | 0 / 0 | 2 | 390 | 780 | Mercury 100% | 170,157.7368 |
| mercury / refinery / M08 Settler and casting station | M08-02 mold and rails (FeSi) | 0 / 0 | 2 | 400 | 800 | Mercury 100% | 174,520.7557 |
| mercury / refinery / M08 Settler and casting station | M08-03 frame (AlMg) | 0 / 0 | 2 | 220 | 440 | Mercury 100% | 95,986.4157 |
| mercury / refinery / M08 Settler and casting station | M08-04 actuator and tooling (proprietary purchased assembly) | 0 / 0 | 2 | 170 | 340 | Earth 100% | 136,000 |
| mercury / refinery / M09 Zone refining and distillation bay | M09-01 trough (Silica) | 0 / 0 | 2 | 140 | 280 | Mercury 100% | 61,082.2645 |
| mercury / refinery / M09 Zone refining and distillation bay | M09-02 heater and drive (proprietary purchased assembly) | 0 / 0 | 2 | 210 | 420 | Earth 100% | 168,000 |
| mercury / refinery / M09 Zone refining and distillation bay | M09-03 enclosure (AlMg) | 0 / 0 | 2 | 270 | 540 | Mercury 100% | 117,801.5101 |
| mercury / refinery / M09 Zone refining and distillation bay | M09-04 pump and traps (proprietary purchased assembly) | 0 / 0 | 2 | 190 | 380 | Earth 100% | 152,000 |
| mercury / refinery / M09 Zone refining and distillation bay | M09-05 bed (FeSi) | 0 / 0 | 2 | 230 | 460 | Mercury 100% | 100,349.4345 |
| mercury / refinery / M10 Gas trap and oxygen manifold | M10-01 trap housings (AlMg) | 0 / 0 | 2 | 200 | 400 | Mercury 100% | 87,260.3779 |
| mercury / refinery / M10 Gas trap and oxygen manifold | M10-02 filter ceramics (Alumina) | 0 / 0 | 2 | 75 | 150 | Mercury 100% | 32,722.6417 |
| mercury / refinery / M10 Gas trap and oxygen manifold | M10-03 valve analysis and seals (proprietary purchased assembly) | 0 / 0 | 2 | 125 | 250 | Earth 100% | 100,000 |
| mercury / fab / M11 Strip caster and finishing rollers | M11-01 two hollow work rolls (FeSi) | 0 / 0 | 2 | 380 | 760 | Mercury 100% | 165,794.7179 |
| mercury / fab / M11 Strip caster and finishing rollers | M11-02 frame (AlMg) | 0 / 0 | 2 | 320 | 640 | Mercury 100% | 139,616.6046 |
| mercury / fab / M11 Strip caster and finishing rollers | M11-03 feed die (Alumina) | 0 / 0 | 2 | 180 | 360 | Mercury 100% | 78,534.3401 |
| mercury / fab / M11 Strip caster and finishing rollers | M11-04 gap gauge drive bearings (proprietary purchased assembly) | 0 / 0 | 2 | 170 | 340 | Earth 100% | 136,000 |
| mercury / fab / M12 Si layer deposition and anneal chamber | M12-01 ribbed shell and bed (AlMg) | 0 / 0 | 2 | 690 | 1,380 | Mercury 100% | 301,048.3036 |
| mercury / fab / M12 Si layer deposition and anneal chamber | M12-02 six carrier rollers (FeSi) | 0 / 0 | 2 | 156 | 312 | Mercury 100% | 68,063.0947 |
| mercury / fab / M12 Si layer deposition and anneal chamber | M12-03 platen (Silica) | 0 / 0 | 2 | 240 | 480 | Mercury 100% | 104,712.4534 |
| mercury / fab / M12 Si layer deposition and anneal chamber | M12-04 two deposition heads (proprietary purchased assembly) | 0 / 0 | 2 | 310 | 620 | Earth 100% | 248,000 |
| mercury / fab / M12 Si layer deposition and anneal chamber | M12-05 tension and inspection (proprietary purchased assembly) | 0 / 0 | 2 | 154 | 308 | Earth 100% | 123,200 |
| mercury / fab / M13 Mask aligner contact and bond station | M13-01 stage (AlMg) | 0 / 0 | 2 | 260 | 520 | Mercury 100% | 113,438.4912 |
| mercury / fab / M13 Mask aligner contact and bond station | M13-02 optical bench (Silica) | 0 / 0 | 2 | 120 | 240 | Mercury 100% | 52,356.2267 |
| mercury / fab / M13 Mask aligner contact and bond station | M13-03 aligner and masks (proprietary purchased assembly) | 0 / 0 | 2 | 240 | 480 | Earth 100% | 192,000 |
| mercury / fab / M14 Extrusion and tube seam former | M14-01 bed (AlMg) | 0 / 0 | 2 | 340 | 680 | Mercury 100% | 148,342.6424 |
| mercury / fab / M14 Extrusion and tube seam former | M14-02 tools (FeSi) | 0 / 0 | 2 | 245 | 490 | Mercury 100% | 106,893.9629 |
| mercury / fab / M14 Extrusion and tube seam former | M14-03 actuation and gauges (proprietary purchased assembly) | 0 / 0 | 2 | 175 | 350 | Earth 100% | 140,000 |
| mercury / fab / M15 Glass draw and cut line | M15-01 frame (AlMg) | 0 / 0 | 2 | 200 | 400 | Mercury 100% | 87,260.3779 |
| mercury / fab / M15 Glass draw and cut line | M15-02 hot trough (Alumina) | 0 / 0 | 2 | 150 | 300 | Mercury 100% | 65,445.2834 |
| mercury / fab / M15 Glass draw and cut line | M15-03 cutter and drive (proprietary purchased assembly) | 0 / 0 | 2 | 170 | 340 | Earth 100% | 136,000 |
| mercury / fab / M16 Filtered load-lock and pump | M16-01 pump casing (AlMg) | 0 / 0 | 2 | 115 | 230 | Mercury 100% | 50,174.7173 |
| mercury / fab / M16 Filtered load-lock and pump | M16-02 liners (Alumina) | 0 / 0 | 2 | 45 | 90 | Mercury 100% | 19,633.585 |
| mercury / fab / M16 Filtered load-lock and pump | M16-03 pump and filters (proprietary purchased assembly) | 0 / 0 | 2 | 90 | 180 | Earth 100% | 72,000 |
| mercury / assembly / M17 Tile packaging and inspection cell | M17-01 table and enclosure (AlMg) | 0 / 0 | 2 | 330 | 660 | Mercury 100% | 143,979.6235 |
| mercury / assembly / M17 Tile packaging and inspection cell | M17-02 pick head (proprietary purchased assembly) | 0 / 0 | 2 | 105 | 210 | Earth 100% | 84,000 |
| mercury / assembly / M17 Tile packaging and inspection cell | M17-03 metrology optics (proprietary purchased assembly) | 0 / 0 | 2 | 85 | 170 | Earth 100% | 68,000 |
| mercury / assembly / M17 Tile packaging and inspection cell | M17-04 fixtures (AlMg) | 0 / 0 | 2 | 100 | 200 | Mercury 100% | 43,630.1889 |
| mercury / assembly / M17 Tile packaging and inspection cell | M17-05 controller (proprietary purchased assembly) | 0 / 0 | 2 | 60 | 120 | Earth 100% | 48,000 |
| mercury / assembly / M18 Assembly arm on gantry | M18-01 gantry (AlMg) | 0 / 0 | 2 | 480 | 960 | Mercury 100% | 209,424.9069 |
| mercury / assembly / M18 Assembly arm on gantry | M18-02 rails and joints (FeSi) | 0 / 0 | 2 | 260 | 520 | Mercury 100% | 113,438.4912 |
| mercury / assembly / M18 Assembly arm on gantry | M18-03 servos and control (proprietary purchased assembly) | 0 / 0 | 2 | 240 | 480 | Earth 100% | 192,000 |
| mercury / assembly / M19 Vacuum thermal and electrical test chamber | M19-01 vessel (AlMg) | 0 / 0 | 1 | 1,100 | 1,100 | Mercury 100% | 239,966.0391 |
| mercury / assembly / M19 Vacuum thermal and electrical test chamber | M19-02 windows (Silica) | 0 / 0 | 1 | 210 | 210 | Mercury 100% | 45,811.6984 |
| mercury / assembly / M19 Vacuum thermal and electrical test chamber | M19-03 pumps gauges and calibration (proprietary purchased assembly) | 0 / 0 | 1 | 450 | 450 | Earth 100% | 180,000 |
| mercury / assembly / M20 Folding and cassette fixture | M20-01 folding jig (AlMg) | 0 / 0 | 2 | 370 | 740 | Mercury 100% | 161,431.6991 |
| mercury / assembly / M20 Folding and cassette fixture | M20-02 pads (Alumina) | 0 / 0 | 2 | 85 | 170 | Mercury 100% | 37,085.6606 |
| mercury / assembly / M20 Folding and cassette fixture | M20-03 positioners (proprietary purchased assembly) | 0 / 0 | 2 | 125 | 250 | Earth 100% | 100,000 |
| mercury / assembly / M21 Optical checkout and leak cart | M21-01 table (AlMg) | 0 / 0 | 2 | 180 | 360 | Mercury 100% | 78,534.3401 |
| mercury / assembly / M21 Optical checkout and leak cart | M21-02 optical blocks (Silica) | 0 / 0 | 2 | 45 | 90 | Mercury 100% | 19,633.585 |
| mercury / assembly / M21 Optical checkout and leak cart | M21-03 spectrometer and leak head (proprietary purchased assembly) | 0 / 0 | 2 | 155 | 310 | Earth 100% | 124,000 |
| mercury / power / M22 Articulated PV wing | M22-01 silicon absorber strips (Si) | 0 / 0 | 80 | 20 | 1,600 | Mercury 100% | 349,041.5115 |
| mercury / power / M22 Articulated PV wing | M22-02 front glass (Silica) | 0 / 0 | 80 | 45 | 3,600 | Mercury 100% | 785,343.4008 |
| mercury / power / M22 Articulated PV wing | M22-03 contact and dopant kit (proprietary purchased assembly) | 0 / 0 | 80 | 10 | 800 | Earth 100% | 320,000 |
| mercury / power / M22 Articulated PV wing | M22-04 two rib frames (AlMg) | 0 / 0 | 80 | 36 | 2,880 | Mercury 100% | 628,274.7206 |
| mercury / power / M22 Articulated PV wing | M22-05 gimbal drive (proprietary purchased assembly) | 0 / 0 | 80 | 18 | 1,440 | Earth 100% | 576,000 |
| mercury / power / M22 Articulated PV wing | M22-06 branch harness (Al99) | 0 / 0 | 80 | 9 | 720 | Mercury 100% | 157,068.6802 |
| mercury / power / M23 Field inverter and harness | M23-01 housing and bus (AlMg) | 0 / 0 | 8 | 120 | 960 | Mercury 100% | 209,424.9069 |
| mercury / power / M23 Field inverter and harness | M23-02 isolation ceramics (Alumina) | 0 / 0 | 8 | 35 | 280 | Mercury 100% | 61,082.2645 |
| mercury / power / M23 Field inverter and harness | M23-03 inverter and protection (proprietary purchased assembly) | 0 / 0 | 8 | 125 | 1,000 | Earth 100% | 400,000 |
| mercury / power / M24 Survival battery drawer | M24-01 drawer (AlMg) | 0 / 0 | 8 | 50 | 400 | Mercury 100% | 87,260.3779 |
| mercury / power / M24 Survival battery drawer | M24-02 cells BMS and heaters (proprietary purchased assembly) | 0 / 0 | 8 | 190 | 1,520 | Earth 100% | 608,000 |
| mercury / power / M25 Power trunks and disconnects | M25-01 conductor (Al99) | 0 / 0 | 10 | 115 | 1,150 | Mercury 100% | 250,873.5864 |
| mercury / power / M25 Power trunks and disconnects | M25-02 standoffs (Alumina) | 0 / 0 | 10 | 35 | 350 | Mercury 100% | 76,352.8306 |
| mercury / power / M25 Power trunks and disconnects | M25-03 disconnect and insulation (proprietary purchased assembly) | 0 / 0 | 10 | 30 | 300 | Earth 100% | 120,000 |
| mercury / thermal / M26 Process radiator panels | M26-01 channel skin and frame (AlMg) | 0 / 0 | 40 | 99 | 3,960 | Mercury 100% | 863,877.7409 |
| mercury / thermal / M26 Process radiator panels | M26-02 couplings (proprietary purchased assembly) | 0 / 0 | 40 | 15 | 600 | Earth 100% | 240,000 |
| mercury / thermal / M26 Process radiator panels | M26-03 finish (Alumina) | 0 / 0 | 40 | 4 | 160 | Mercury 100% | 34,904.1511 |
| mercury / thermal / M27 Clean-room radiator panels | M27-01 channel skin and frame (AlMg) | 0 / 0 | 20 | 148 | 2,960 | Mercury 100% | 645,726.7962 |
| mercury / thermal / M27 Clean-room radiator panels | M27-02 couplings (proprietary purchased assembly) | 0 / 0 | 20 | 20 | 400 | Earth 100% | 160,000 |
| mercury / thermal / M27 Clean-room radiator panels | M27-03 finish (Alumina) | 0 / 0 | 20 | 6 | 120 | Mercury 100% | 26,178.1134 |
| mercury / thermal / M28 Drainback pumps and accumulators | M28-01 pressure shell (AlMg) | 0 / 0 | 4 | 205 | 820 | Mercury 100% | 178,883.7746 |
| mercury / thermal / M28 Drainback pumps and accumulators | M28-02 mounts (FeSi) | 0 / 0 | 4 | 65 | 260 | Mercury 100% | 56,719.2456 |
| mercury / thermal / M28 Drainback pumps and accumulators | M28-03 pump seals and coolant (proprietary purchased assembly) | 0 / 0 | 4 | 150 | 600 | Earth 100% | 240,000 |
| mercury / thermal / M29 Shade baffle and piping cassettes | M29-01 baffle and pipes (AlMg) | 0 / 0 | 6 | 205 | 1,230 | Mercury 100% | 268,325.6619 |
| mercury / thermal / M29 Shade baffle and piping cassettes | M29-02 ceramic feet (Alumina) | 0 / 0 | 6 | 35 | 210 | Mercury 100% | 45,811.6984 |
| mercury / thermal / M29 Shade baffle and piping cassettes | M29-03 couplings and coating (proprietary purchased assembly) | 0 / 0 | 6 | 30 | 180 | Earth 100% | 72,000 |
| mercury / general / M30 Machine tool and additive repair bed | M30-01 bed ways and clamping (FeSi) | 0 / 0 | 2 | 780 | 1,560 | Mercury 100% | 340,315.4737 |
| mercury / general / M30 Machine tool and additive repair bed | M30-02 frame and carriage (AlMg) | 0 / 0 | 2 | 410 | 820 | Mercury 100% | 178,883.7746 |
| mercury / general / M30 Machine tool and additive repair bed | M30-03 precision spindle and control (proprietary purchased assembly) | 0 / 0 | 2 | 470 | 940 | Earth 100% | 376,000 |
| mercury / general / M31 Reference metrology and controllers | M31-01 rack (AlMg) | 0 / 0 | 2 | 180 | 360 | Mercury 100% | 78,534.3401 |
| mercury / general / M31 Reference metrology and controllers | M31-02 datum block (Silica) | 0 / 0 | 2 | 85 | 170 | Mercury 100% | 37,085.6606 |
| mercury / general / M31 Reference metrology and controllers | M31-03 clock reference computer (proprietary purchased assembly) | 0 / 0 | 2 | 335 | 670 | Earth 100% | 268,000 |
| mercury / general / M32 Utility and consumables skids | M32-01 frame (AlMg) | 0 / 0 | 3 | 330 | 990 | Mercury 100% | 215,969.4352 |
| mercury / general / M32 Utility and consumables skids | M32-02 process vessel (Silica) | 0 / 0 | 3 | 165 | 495 | Mercury 100% | 107,984.7176 |
| mercury / general / M32 Utility and consumables skids | M32-03 supplies (proprietary purchased assembly) | 0 / 0 | 3 | 165 | 495 | Earth 100% | 198,000 |
| mercury / civil / M33 Unpressurized hall shell and sunshade | M33-01 truss (AlMg) | 0 / 0 | 6 | 390 | 2,340 | Mercury 100% | 510,473.2105 |
| mercury / civil / M33 Unpressurized hall shell and sunshade | M33-02 cloth panels (Silica) | 0 / 0 | 6 | 140 | 840 | Mercury 100% | 183,246.7935 |
| mercury / civil / M33 Unpressurized hall shell and sunshade | M33-03 anchors seals and foil (proprietary purchased assembly) | 0 / 0 | 6 | 90 | 540 | Earth 100% | 216,000 |
| mercury / civil / M34 Service crane and leveling rover | M34-01 boom (AlMg) | 0 / 0 | 2 | 720 | 1,440 | Mercury 100% | 314,137.3603 |
| mercury / civil / M34 Service crane and leveling rover | M34-02 joints tracks and base (FeSi) | 0 / 0 | 2 | 500 | 1,000 | Mercury 100% | 218,150.9447 |
| mercury / civil / M34 Service crane and leveling rover | M34-03 drive hoist controls (proprietary purchased assembly) | 0 / 0 | 2 | 430 | 860 | Earth 100% | 344,000 |
| mercury / civil / M35 Survey and power anchors | M35-01 mast (AlMg) | 0 / 0 | 20 | 14 | 280 | Mercury 100% | 61,082.2645 |
| mercury / civil / M35 Survey and power anchors | M35-02 foot (Alumina) | 0 / 0 | 20 | 29 | 580 | Mercury 100% | 126,527.5479 |
| mercury / civil / M35 Survey and power anchors | M35-03 survey head (proprietary purchased assembly) | 0 / 0 | 20 | 6 | 120 | Earth 100% | 48,000 |
| mercury / port / M36 Freight staging enclosure | M36-01 frame (AlMg) | 0 / 0 | 2 | 1,100 | 2,200 | Mercury 100% | 479,932.0783 |
| mercury / port / M36 Freight staging enclosure | M36-02 deck (Alumina) | 0 / 0 | 2 | 570 | 1,140 | Mercury 100% | 248,692.0769 |
| mercury / port / M36 Freight staging enclosure | M36-03 door rollers and seals (proprietary purchased assembly) | 0 / 0 | 2 | 230 | 460 | Earth 100% | 184,000 |
| mercury / port / M37 Handling lift and cradle | M37-01 lift frame (AlMg) | 0 / 0 | 2 | 1,060 | 2,120 | Mercury 100% | 462,480.0027 |
| mercury / port / M37 Handling lift and cradle | M37-02 hoist rails (FeSi) | 0 / 0 | 2 | 750 | 1,500 | Mercury 100% | 327,226.417 |
| mercury / port / M37 Handling lift and cradle | M37-03 drives brakes sensors (proprietary purchased assembly) | 0 / 0 | 2 | 440 | 880 | Earth 100% | 352,000 |
| mercury / port / M38 Weighing bay and service fixtures | M38-01 frame (AlMg) | 0 / 0 | 3 | 450 | 1,350 | Mercury 100% | 294,503.7753 |
| mercury / port / M38 Weighing bay and service fixtures | M38-02 ceramic feet (Alumina) | 0 / 0 | 3 | 210 | 630 | Mercury 100% | 137,435.0951 |
| mercury / port / M38 Weighing bay and service fixtures | M38-03 load cells and controls (proprietary purchased assembly) | 0 / 0 | 3 | 240 | 720 | Earth 100% | 288,000 |
| mercury / reserve / M39 Rotating spares fixtures and stores | M39-01 fixtures (AlMg) | 0 / 0 | 7 | 280 | 1,960 | Mercury 100% | 427,575.8515 |
| mercury / reserve / M39 Rotating spares fixtures and stores | M39-02 tool blanks (FeSi) | 0 / 0 | 7 | 140 | 980 | Mercury 100% | 213,787.9258 |
| mercury / reserve / M39 Rotating spares fixtures and stores | M39-03 initial service stores (proprietary purchased assembly) | 0 / 0 | 7 | 280 | 1,960 | Earth 100% | 784,000 |
| mercury / reserve / M40 Thermal vault liner and charging loop | M40-01 shell (AlMg) | 0 / 0 | 1 | 360 | 360 | Mercury 100% | 78,534.3401 |
| mercury / reserve / M40 Thermal vault liner and charging loop | M40-02 feet (Alumina) | 0 / 0 | 1 | 95 | 95 | Mercury 100% | 20,724.3397 |
| mercury / reserve / M40 Thermal vault liner and charging loop | M40-03 blanket isolation valves and loop (proprietary purchased assembly) | 0 / 0 | 1 | 245 | 245 | Earth 100% | 98,000 |

### mercury_growth_receipts


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mercury / Opposed-drum digger | M01-03 four traction pods (purchased precision or wear kit) | 0 / 0 | 6 | 248 | 1,488 | Earth 100% | 595,200 |
| mercury / Opposed-drum digger | M01-05 drive controller battery (purchased precision or wear kit) | 0 / 0 | 6 | 140 | 840 | Earth 100% | 336,000 |
| mercury / Haul cart with covered hopper | M02-03 drive and encoder (purchased precision or wear kit) | 0 / 0 | 9 | 180 | 1,620 | Earth 100% | 648,000 |
| mercury / Jaw mill and screen | M03-04 drive bearing and screen (purchased precision or wear kit) | 0 / 0 | 6 | 260 | 1,560 | Earth 100% | 624,000 |
| mercury / Weigh feeder and dust enclosure | M04-03 load cell seals and drive (purchased precision or wear kit) | 0 / 0 | 6 | 130 | 780 | Earth 100% | 312,000 |
| mercury / Sealed de-volatilizer and condenser | M05-04 lock drive and assay manifold (purchased precision or wear kit) | 0 / 0 | 6 | 290 | 1,740 | Earth 100% | 696,000 |
| mercury / Electrolysis vessel with replaceable liner | M06-03 electrode lid and inserts (purchased precision or wear kit) | 0 / 0 | 6 | 390 | 2,340 | Earth 100% | 936,000 |
| mercury / Hot bus and regulated supply | M07-03 rectifier module (purchased precision or wear kit) | 0 / 0 | 6 | 295 | 1,770 | Earth 100% | 708,000 |
| mercury / Settler and casting station | M08-04 actuator and tooling (purchased precision or wear kit) | 0 / 0 | 6 | 170 | 1,020 | Earth 100% | 408,000 |
| mercury / Zone refining and distillation bay | M09-02 heater and drive (purchased precision or wear kit) | 0 / 0 | 6 | 210 | 1,260 | Earth 100% | 504,000 |
| mercury / Zone refining and distillation bay | M09-04 pump and traps (purchased precision or wear kit) | 0 / 0 | 6 | 190 | 1,140 | Earth 100% | 456,000 |
| mercury / Gas trap and oxygen manifold | M10-03 valve analysis and seals (purchased precision or wear kit) | 0 / 0 | 6 | 125 | 750 | Earth 100% | 300,000 |
| mercury / Strip caster and finishing rollers | M11-04 gap gauge drive bearings (purchased precision or wear kit) | 0 / 0 | 6 | 170 | 1,020 | Earth 100% | 408,000 |
| mercury / Si layer deposition and anneal chamber | M12-04 two deposition heads (purchased precision or wear kit) | 0 / 0 | 6 | 310 | 1,860 | Earth 100% | 744,000 |
| mercury / Si layer deposition and anneal chamber | M12-05 tension and inspection (purchased precision or wear kit) | 0 / 0 | 6 | 154 | 924 | Earth 100% | 369,600 |
| mercury / Mask aligner contact and bond station | M13-03 aligner and masks (purchased precision or wear kit) | 0 / 0 | 6 | 240 | 1,440 | Earth 100% | 576,000 |
| mercury / Extrusion and tube seam former | M14-03 actuation and gauges (purchased precision or wear kit) | 0 / 0 | 6 | 175 | 1,050 | Earth 100% | 420,000 |
| mercury / Glass draw and cut line | M15-03 cutter and drive (purchased precision or wear kit) | 0 / 0 | 6 | 170 | 1,020 | Earth 100% | 408,000 |
| mercury / Filtered load-lock and pump | M16-03 pump and filters (purchased precision or wear kit) | 0 / 0 | 6 | 90 | 540 | Earth 100% | 216,000 |
| mercury / Tile packaging and inspection cell | M17-02 pick head (purchased precision or wear kit) | 0 / 0 | 6 | 105 | 630 | Earth 100% | 252,000 |
| mercury / Tile packaging and inspection cell | M17-03 metrology optics (purchased precision or wear kit) | 0 / 0 | 6 | 85 | 510 | Earth 100% | 204,000 |
| mercury / Tile packaging and inspection cell | M17-05 controller (purchased precision or wear kit) | 0 / 0 | 6 | 60 | 360 | Earth 100% | 144,000 |
| mercury / Assembly arm on gantry | M18-03 servos and control (purchased precision or wear kit) | 0 / 0 | 6 | 240 | 1,440 | Earth 100% | 576,000 |
| mercury / Vacuum thermal and electrical test chamber | M19-03 pumps gauges and calibration (purchased precision or wear kit) | 0 / 0 | 3 | 450 | 1,350 | Earth 100% | 540,000 |
| mercury / Folding and cassette fixture | M20-03 positioners (purchased precision or wear kit) | 0 / 0 | 6 | 125 | 750 | Earth 100% | 300,000 |
| mercury / Optical checkout and leak cart | M21-03 spectrometer and leak head (purchased precision or wear kit) | 0 / 0 | 6 | 155 | 930 | Earth 100% | 372,000 |
| mercury / Articulated PV wing | M22-03 contact and dopant kit (purchased precision or wear kit) | 0 / 0 | 240 | 10 | 2,400 | Earth 100% | 960,000 |
| mercury / Articulated PV wing | M22-05 gimbal drive (purchased precision or wear kit) | 0 / 0 | 240 | 18 | 4,320 | Earth 100% | 1,728,000 |
| mercury / Field inverter and harness | M23-03 inverter and protection (purchased precision or wear kit) | 0 / 0 | 24 | 125 | 3,000 | Earth 100% | 1,200,000 |
| mercury / Survival battery drawer | M24-02 cells BMS and heaters (purchased precision or wear kit) | 0 / 0 | 24 | 190 | 4,560 | Earth 100% | 1,824,000 |
| mercury / Power trunks and disconnects | M25-03 disconnect and insulation (purchased precision or wear kit) | 0 / 0 | 30 | 30 | 900 | Earth 100% | 360,000 |
| mercury / Process radiator panels | M26-02 couplings (purchased precision or wear kit) | 0 / 0 | 120 | 15 | 1,800 | Earth 100% | 720,000 |
| mercury / Clean-room radiator panels | M27-02 couplings (purchased precision or wear kit) | 0 / 0 | 60 | 20 | 1,200 | Earth 100% | 480,000 |
| mercury / Drainback pumps and accumulators | M28-03 pump seals and coolant (purchased precision or wear kit) | 0 / 0 | 12 | 150 | 1,800 | Earth 100% | 720,000 |
| mercury / Shade baffle and piping cassettes | M29-03 couplings and coating (purchased precision or wear kit) | 0 / 0 | 18 | 30 | 540 | Earth 100% | 216,000 |
| mercury / Machine tool and additive repair bed | M30-03 precision spindle and control (purchased precision or wear kit) | 0 / 0 | 6 | 470 | 2,820 | Earth 100% | 1,128,000 |
| mercury / Reference metrology and controllers | M31-03 clock reference computer (purchased precision or wear kit) | 0 / 0 | 6 | 335 | 2,010 | Earth 100% | 804,000 |
| mercury / Utility and consumables skids | M32-03 supplies (purchased precision or wear kit) | 0 / 0 | 9 | 165 | 1,485 | Earth 100% | 594,000 |
| mercury / Unpressurized hall shell and sunshade | M33-03 anchors seals and foil (purchased precision or wear kit) | 0 / 0 | 18 | 90 | 1,620 | Earth 100% | 648,000 |
| mercury / Service crane and leveling rover | M34-03 drive hoist controls (purchased precision or wear kit) | 0 / 0 | 6 | 430 | 2,580 | Earth 100% | 1,032,000 |
| mercury / Survey and power anchors | M35-03 survey head (purchased precision or wear kit) | 0 / 0 | 60 | 6 | 360 | Earth 100% | 144,000 |
| mercury / Freight staging enclosure | M36-03 door rollers and seals (purchased precision or wear kit) | 0 / 0 | 6 | 230 | 1,380 | Earth 100% | 552,000 |
| mercury / Handling lift and cradle | M37-03 drives brakes sensors (purchased precision or wear kit) | 0 / 0 | 6 | 440 | 2,640 | Earth 100% | 1,056,000 |
| mercury / Weighing bay and service fixtures | M38-03 load cells and controls (purchased precision or wear kit) | 0 / 0 | 9 | 240 | 2,160 | Earth 100% | 864,000 |
| mercury / Rotating spares fixtures and stores | M39-03 initial service stores (purchased precision or wear kit) | 0 / 0 | 21 | 280 | 5,880 | Earth 100% | 2,352,000 |
| mercury / Thermal vault liner and charging loop | M40-03 blanket isolation valves and loop (purchased precision or wear kit) | 0 / 0 | 3 | 245 | 735 | Earth 100% | 294,000 |
| mercury / Opposed-drum digger | M01-W drum teeth and drive bearing (purchased precision or wear kit) | 0 / 0 | 300 | 9 | 2,700 | Earth 100% | 1,080,000 |
| mercury / Haul cart with covered hopper | M02-W cart track pin and dust seal (purchased precision or wear kit) | 0 / 0 | 430 | 9 | 3,870 | Earth 100% | 1,548,000 |
| mercury / Jaw mill and screen | M03-W jaw inserts and eccentric bearing (purchased precision or wear kit) | 0 / 0 | 300 | 9 | 2,700 | Earth 100% | 1,080,000 |
| mercury / Weigh feeder and dust enclosure | M04-W feeder belt and load-cell flexure (purchased precision or wear kit) | 0 / 0 | 300 | 9 | 2,700 | Earth 100% | 1,080,000 |
| mercury / Sealed de-volatilizer and condenser | M05-W retort hot seal and condenser filter (purchased precision or wear kit) | 0 / 0 | 400 | 14 | 5,600 | Earth 100% | 2,240,000 |
| mercury / Electrolysis vessel with replaceable liner | M06-W anode insert and liner patch (purchased precision or wear kit) | 0 / 0 | 400 | 14 | 5,600 | Earth 100% | 2,240,000 |
| mercury / Hot bus and regulated supply | M07-W bus contact and switching module (purchased precision or wear kit) | 0 / 0 | 400 | 14 | 5,600 | Earth 100% | 2,240,000 |
| mercury / Settler and casting station | M08-W tap plug and caster seal (purchased precision or wear kit) | 0 / 0 | 400 | 14 | 5,600 | Earth 100% | 2,240,000 |
| mercury / Zone refining and distillation bay | M09-W zone source and vacuum seal (purchased precision or wear kit) | 0 / 0 | 400 | 14 | 5,600 | Earth 100% | 2,240,000 |
| mercury / Gas trap and oxygen manifold | M10-W gas-trap filter and oxygen-compatible valve seat (purchased precision or wear kit) | 0 / 0 | 400 | 14 | 5,600 | Earth 100% | 2,240,000 |
| mercury / Strip caster and finishing rollers | M11-W roll bearings and gap encoder (purchased precision or wear kit) | 0 / 0 | 270 | 6 | 1,620 | Earth 100% | 648,000 |
| mercury / Si layer deposition and anneal chamber | M12-W deposition mask and feed nozzle (purchased precision or wear kit) | 0 / 0 | 270 | 6 | 1,620 | Earth 100% | 648,000 |
| mercury / Mask aligner contact and bond station | M13-W bond tool and optical fiducial (purchased precision or wear kit) | 0 / 0 | 270 | 6 | 1,620 | Earth 100% | 648,000 |
| mercury / Extrusion and tube seam former | M14-W die insert and seam wheel (purchased precision or wear kit) | 0 / 0 | 270 | 6 | 1,620 | Earth 100% | 648,000 |
| mercury / Glass draw and cut line | M15-W draw die and cutter edge (purchased precision or wear kit) | 0 / 0 | 270 | 6 | 1,620 | Earth 100% | 648,000 |
| mercury / Filtered load-lock and pump | M16-W filter cartridge and pump shaft seal (purchased precision or wear kit) | 0 / 0 | 270 | 6 | 1,620 | Earth 100% | 648,000 |
| mercury / Tile packaging and inspection cell | M17-W test socket and inspection lamp (purchased precision or wear kit) | 0 / 0 | 205 | 4 | 820 | Earth 100% | 328,000 |
| mercury / Assembly arm on gantry | M18-W robot joint bearing and encoder (purchased precision or wear kit) | 0 / 0 | 205 | 4 | 820 | Earth 100% | 328,000 |
| mercury / Vacuum thermal and electrical test chamber | M19-W chamber flange gasket and thermometry coupon (purchased precision or wear kit) | 0 / 0 | 105 | 4 | 420 | Earth 100% | 168,000 |
| mercury / Folding and cassette fixture | M20-W fold-hinge pad and fixture gauge (purchased precision or wear kit) | 0 / 0 | 205 | 4 | 820 | Earth 100% | 328,000 |
| mercury / Optical checkout and leak cart | M21-W lamp and leak-reference cartridge (purchased precision or wear kit) | 0 / 0 | 205 | 4 | 820 | Earth 100% | 328,000 |
| mercury / Articulated PV wing | M22-W PV gimbal connector and position pickup (purchased precision or wear kit) | 0 / 0 | 4,730 | 1.1 | 5,203 | Earth 100% | 2,081,200 |
| mercury / Field inverter and harness | M23-W DC switch contact and fuse (purchased precision or wear kit) | 0 / 0 | 485 | 1.1 | 533.5 | Earth 100% | 213,400 |
| mercury / Survival battery drawer | M24-W battery management board and bus fuse (purchased precision or wear kit) | 0 / 0 | 485 | 1.1 | 533.5 | Earth 100% | 213,400 |
| mercury / Power trunks and disconnects | M25-W trunk contactor and insulation sleeve (purchased precision or wear kit) | 0 / 0 | 610 | 1.1 | 671 | Earth 100% | 268,400 |
| mercury / Process radiator panels | M26-W hot manifold seal and emissivity repair film (purchased precision or wear kit) | 0 / 0 | 2,275 | 1.5 | 3,412.5 | Earth 100% | 1,365,000 |
| mercury / Clean-room radiator panels | M27-W cold-loop seal and radiator repair film (purchased precision or wear kit) | 0 / 0 | 1,150 | 1.5 | 1,725 | Earth 100% | 690,000 |
| mercury / Drainback pumps and accumulators | M28-W pump face seal and accumulator fluid (purchased precision or wear kit) | 0 / 0 | 240 | 1.5 | 360 | Earth 100% | 144,000 |
| mercury / Shade baffle and piping cassettes | M29-W reflective film and coupling seal (purchased precision or wear kit) | 0 / 0 | 365 | 1.5 | 547.5 | Earth 100% | 219,000 |
| mercury / Machine tool and additive repair bed | M30-W spindle bearing and position encoder (purchased precision or wear kit) | 0 / 0 | 170 | 8 | 1,360 | Earth 100% | 544,000 |
| mercury / Reference metrology and controllers | M31-W reference sensor and calibration target (purchased precision or wear kit) | 0 / 0 | 170 | 8 | 1,360 | Earth 100% | 544,000 |
| mercury / Utility and consumables skids | M32-W clean gas filter and regulating valve (purchased precision or wear kit) | 0 / 0 | 270 | 8 | 2,160 | Earth 100% | 864,000 |
| mercury / Unpressurized hall shell and sunshade | M33-W roof fastener and membrane patch (purchased precision or wear kit) | 0 / 0 | 310 | 1 | 310 | Earth 100% | 124,000 |
| mercury / Service crane and leveling rover | M34-W crane rope and motor brake (purchased precision or wear kit) | 0 / 0 | 110 | 1 | 110 | Earth 100% | 44,000 |
| mercury / Survey and power anchors | M35-W survey alignment pin and anchor witness (purchased precision or wear kit) | 0 / 0 | 995 | 1 | 995 | Earth 100% | 398,000 |
| mercury / Freight staging enclosure | M36-W cargo-door rollers and brush seal (purchased precision or wear kit) | 0 / 0 | 170 | 5 | 850 | Earth 100% | 340,000 |
| mercury / Handling lift and cradle | M37-W lift bearing and brake lining (purchased precision or wear kit) | 0 / 0 | 170 | 5 | 850 | Earth 100% | 340,000 |
| mercury / Weighing bay and service fixtures | M38-W calibrated load cell and checking mass (purchased precision or wear kit) | 0 / 0 | 270 | 5 | 1,350 | Earth 100% | 540,000 |
| mercury / Rotating spares fixtures and stores | M39-W tool-crib desiccant and seal (purchased precision or wear kit) | 0 / 0 | 470 | 1.5 | 705 | Earth 100% | 282,000 |
| mercury / Thermal vault liner and charging loop | M40-W vault isolation seat and thermal switch (purchased precision or wear kit) | 0 / 0 | 75 | 1.5 | 112.5 | Earth 100% | 45,000 |
| mercury / surface power wing | PV-CONTACT contact and dopant kit (purchased precision or wear kit) | 0 / 0 | 1,200 | 10 | 12,000 | Earth 100% | 4,800,000 |
| mercury / surface power wing | PV-DRIVE gimbal drive (purchased precision or wear kit) | 0 / 0 | 1,200 | 18 | 21,600 | Earth 100% | 8,640,000 |

### surface_wing


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mercury / surface preheater PV wing | silicon absorber strips (Si) | 0 / 0 | 1 | 20 | 20 | Mercury 100% | 4,363.0189 |
| mercury / surface preheater PV wing | front glass (Silica) | 0 / 0 | 1 | 45 | 45 | Mercury 100% | 9,816.7925 |
| mercury / surface preheater PV wing | contact and dopant kit (purchased precision subassembly) | 0 / 0 | 1 | 10 | 10 | Earth 100% | 4,000 |
| mercury / surface preheater PV wing | two rib frames (AlMg) | 0 / 0 | 1 | 36 | 36 | Mercury 100% | 7,853.434 |
| mercury / surface preheater PV wing | gimbal drive (purchased precision subassembly) | 0 / 0 | 1 | 18 | 18 | Earth 100% | 7,200 |
| mercury / surface preheater PV wing | branch harness (Al99) | 0 / 0 | 1 | 9 | 9 | Mercury 100% | 1,963.3585 |

### mercury_oxygen_works


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mercury / optional oxygen works | sample, transfer and assay bench (Al frame, glass sample train, purchased analyzer) | 0 / 0 | 1 | 340 | 340 | Earth 76.1905%, Mercury 23.8095% | 136,000 |
| mercury / optional oxygen works | liquefaction and vacuum plant (Al exchanger, imported cold head and pump) | 0 / 0 | 1 | 780 | 780 | Earth 76.1905%, Mercury 23.8095% | 312,000 |
| mercury / optional oxygen works | two independent LOX dewars (Al liners, multilayer insulation, supports) | 0 / 0 | 1 | 740 | 740 | Earth 76.1905%, Mercury 23.8095% | 296,000 |
| mercury / optional oxygen works | isolated service and control skid (Al piping, purchased oxygen-rated valves and electronics) | 0 / 0 | 1 | 240 | 240 | Earth 76.1905%, Mercury 23.8095% | 96,000 |

### stand_off_feeder


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| beaming / stand_off_feeder | phase conductors (Al strand) | 0 / 0 | 2 | 32.4 | 64.8 | Mercury 100% | 25,920 |
| beaming / stand_off_feeder | double insulation and braid (polyimide glass Al) | 0 / 0 | 2 | 5.5 | 11 | Earth 30%, Mercury 70% | 4,400 |
| beaming / stand_off_feeder | space truss chord (aluminum tube) | 0 / 0 | 150 | 0.662 | 99.3 | Mercury 100% | 39,720 |
| beaming / stand_off_feeder | space truss diagonal (aluminum tube) | 0 / 0 | 150 | 0.3672 | 55.08 | Mercury 100% | 22,032 |
| beaming / stand_off_feeder | triangular transverse tie (aluminum tube) | 0 / 0 | 153 | 0.1642 | 25.1226 | Mercury 100% | 10,049.04 |
| beaming / stand_off_feeder | node sleeve and captive pins (Al and Ti) | 0 / 0 | 153 | 0.095 | 14.535 | Earth 10%, Mercury 90% | 5,814 |
| beaming / stand_off_feeder | cable standoff (alumina Al) | 0 / 0 | 102 | 0.055 | 5.61 | Earth 10%, Mercury 90% | 2,244 |
| beaming / stand_off_feeder | expansion loop clamp (steel spring and Al) | 0 / 0 | 20 | 0.09 | 1.8 | Earth 20%, Mercury 80% | 720 |
| beaming / stand_off_feeder | protected bus disconnect (Cu Al ceramic) | 0 / 0 | 2 | 4.8 | 9.6 | Earth 45%, Mercury 55% | 3,840 |
| beaming / stand_off_feeder | isolated converter cassette (SiC magnetics Cu Al) | 0 / 0 | 8 | 6.5 | 52 | Earth 70%, Mercury 30% | 20,800 |
| beaming / stand_off_feeder | cold plate and adapter (Al stainless coolant) | 0 / 0 | 2 | 6.1 | 12.2 | Earth 10%, Mercury 90% | 4,880 |
| beaming / stand_off_feeder | shielded endpoint instrumentation (Si Cu Al) | 0 / 0 | 2 | 1.1 | 2.2 | Earth 75%, Mercury 25% | 880 |
| beaming / stand_off_feeder | connector and lug set (Cu Al ceramic) | 0 / 0 | 8 | 0.32 | 2.56 | Earth 20%, Mercury 80% | 1,024 |

### bay_optical_space


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| beaming / bay_optical_space | isolated DC board (Si and Al enclosure) | 0 / 0 | 100 | 0.13 | 13 | Earth 80%, Mercury 20% | 5,200 |
| beaming / bay_optical_space | bypass and disconnect (ceramic and Cu) | 0 / 0 | 200 | 0.025 | 5 | Earth 80%, Mercury 20% | 2,000 |
| beaming / bay_optical_space | DC loom and plug (Cu polyimide) | 0 / 0 | 200 | 0.055 | 11 | Earth 15%, Mercury 85% | 4,400 |
| beaming / bay_optical_space | edge frame (thin wall Al) | 0 / 0 | 400 | 0.065 | 26 | Earth 15%, Mercury 85% | 10,400 |
| beaming / bay_optical_space | temperature coupon (Pt alumina) | 0 / 0 | 200 | 0.004 | 0.8 | Earth 80%, Mercury 20% | 320 |
| beaming / bay_optical_space | rear radiator skin (coated Al) | 0 / 0 | 100 | 1.08 | 108 | Earth 15%, Mercury 85% | 43,200 |
| beaming / bay_optical_space | PV submodule (InGaAs on thinned carrier silica cover and contacts) | 0 / 0 | 1,600 | 0.14 | 224 | Earth 80%, Mercury 20% | 89,600 |
| beaming / bay_optical_space | spreader bond pad (graphite and adhesive) | 0 / 0 | 1,600 | 0.05 | 80 | Earth 15%, Mercury 85% | 32,000 |
| beaming / bay_optical_space | passive emissivity louver cassette (Al blades and bimetal hinges) | 0 / 0 | 100 | 0.65 | 65 | Earth 15%, Mercury 85% | 26,000 |
| beaming / bay_optical_space | deployable hinge and strut (Ti and CFRP) | 0 / 0 | 200 | 0.12 | 24 | Earth 15%, Mercury 85% | 9,600 |
| beaming / bay_optical_space | longitudinal rib (Al box 1 mm wall) | 0 / 0 | 11 | 7.992 | 87.912 | Earth 5%, Mercury 95% | 35,164.8 |
| beaming / bay_optical_space | cross rib (Al box 1 mm wall) | 0 / 0 | 11 | 7.992 | 87.912 | Earth 5%, Mercury 95% | 35,164.8 |
| beaming / bay_optical_space | rear diagonal tie (Al rod) | 0 / 0 | 2 | 4.32 | 8.64 | Earth 8%, Mercury 92% | 3,456 |
| beaming / bay_optical_space | bay node (Al and Ti) | 0 / 0 | 121 | 0.1 | 12.1 | Earth 20%, Mercury 80% | 4,840 |
| beaming / bay_optical_space | row string pair with jacket (Al polyimide) | 0 / 0 | 10 | 0.32 | 3.2 | Earth 25%, Mercury 75% | 1,280 |
| beaming / bay_optical_space | bay trunk pair (Al polyimide) | 0 / 0 | 1 | 2.25 | 2.25 | Earth 25%, Mercury 75% | 900 |
| beaming / bay_optical_space | isolation and metering (Cu Si ceramic) | 0 / 0 | 1 | 1.6 | 1.6 | Earth 75%, Mercury 25% | 640 |
| beaming / bay_optical_space | mechanical host foot (Ti Al) | 0 / 0 | 4 | 0.8 | 3.2 | Earth 25%, Mercury 75% | 1,280 |

### bay_rf_space


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| beaming / bay_rf_space | isolated DC board (Si and Al enclosure) | 0 / 0 | 100 | 0.13 | 13 | Earth 80%, Mercury 20% | 5,200 |
| beaming / bay_rf_space | bypass and disconnect (ceramic and Cu) | 0 / 0 | 200 | 0.025 | 5 | Earth 80%, Mercury 20% | 2,000 |
| beaming / bay_rf_space | DC loom and plug (Cu polyimide) | 0 / 0 | 200 | 0.055 | 11 | Earth 15%, Mercury 85% | 4,400 |
| beaming / bay_rf_space | edge frame (thin wall Al) | 0 / 0 | 400 | 0.065 | 26 | Earth 15%, Mercury 85% | 10,400 |
| beaming / bay_rf_space | temperature coupon (Pt alumina) | 0 / 0 | 200 | 0.004 | 0.8 | Earth 80%, Mercury 20% | 320 |
| beaming / bay_rf_space | rear radiator skin (coated Al) | 0 / 0 | 100 | 1.08 | 108 | Earth 15%, Mercury 85% | 43,200 |
| beaming / bay_rf_space | patterned receive and rectifier card (Cu on polyimide with Schottky dice) | 0 / 0 | 1,600 | 0.04 | 64 | Earth 80%, Mercury 20% | 25,600 |
| beaming / bay_rf_space | card spacer and rear screen (honeycomb and Al mesh) | 0 / 0 | 400 | 0.08 | 32 | Earth 15%, Mercury 85% | 12,800 |
| beaming / bay_rf_space | passive emissivity louver cassette (Al blades and bimetal hinges) | 0 / 0 | 100 | 0.65 | 65 | Earth 15%, Mercury 85% | 26,000 |
| beaming / bay_rf_space | deployable hinge and strut (Ti and CFRP) | 0 / 0 | 200 | 0.12 | 24 | Earth 15%, Mercury 85% | 9,600 |
| beaming / bay_rf_space | longitudinal rib (Al box 1 mm wall) | 0 / 0 | 11 | 7.992 | 87.912 | Earth 5%, Mercury 95% | 35,164.8 |
| beaming / bay_rf_space | cross rib (Al box 1 mm wall) | 0 / 0 | 11 | 7.992 | 87.912 | Earth 5%, Mercury 95% | 35,164.8 |
| beaming / bay_rf_space | rear diagonal tie (Al rod) | 0 / 0 | 2 | 4.32 | 8.64 | Earth 8%, Mercury 92% | 3,456 |
| beaming / bay_rf_space | bay node (Al and Ti) | 0 / 0 | 121 | 0.1 | 12.1 | Earth 20%, Mercury 80% | 4,840 |
| beaming / bay_rf_space | row string pair with jacket (Al polyimide) | 0 / 0 | 10 | 0.32 | 3.2 | Earth 25%, Mercury 75% | 1,280 |
| beaming / bay_rf_space | bay trunk pair (Al polyimide) | 0 / 0 | 1 | 2.25 | 2.25 | Earth 25%, Mercury 75% | 900 |
| beaming / bay_rf_space | isolation and metering (Cu Si ceramic) | 0 / 0 | 1 | 1.6 | 1.6 | Earth 75%, Mercury 25% | 640 |
| beaming / bay_rf_space | mechanical host foot (Ti Al) | 0 / 0 | 4 | 0.8 | 3.2 | Earth 25%, Mercury 75% | 1,280 |

### bay_rf_mercury


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| beaming / bay_rf_mercury | isolated DC board (Si and Al enclosure) | 0 / 0 | 100 | 0.13 | 13 | Earth 80%, Mercury 20% | 5,200 |
| beaming / bay_rf_mercury | bypass and disconnect (ceramic and Cu) | 0 / 0 | 200 | 0.025 | 5 | Earth 80%, Mercury 20% | 2,000 |
| beaming / bay_rf_mercury | DC loom and plug (Cu polyimide) | 0 / 0 | 200 | 0.055 | 11 | Earth 15%, Mercury 85% | 4,400 |
| beaming / bay_rf_mercury | edge frame (thin wall Al) | 0 / 0 | 400 | 0.065 | 26 | Earth 15%, Mercury 85% | 10,400 |
| beaming / bay_rf_mercury | temperature coupon (Pt alumina) | 0 / 0 | 200 | 0.004 | 0.8 | Earth 80%, Mercury 20% | 320 |
| beaming / bay_rf_mercury | rear radiator skin (coated Al) | 0 / 0 | 100 | 1.08 | 108 | Earth 15%, Mercury 85% | 43,200 |
| beaming / bay_rf_mercury | patterned receive and rectifier card (Cu on polyimide with Schottky dice) | 0 / 0 | 1,600 | 0.04 | 64 | Earth 80%, Mercury 20% | 25,600 |
| beaming / bay_rf_mercury | card spacer and rear screen (honeycomb and Al mesh) | 0 / 0 | 400 | 0.08 | 32 | Earth 15%, Mercury 85% | 12,800 |
| beaming / bay_rf_mercury | pedestal (alumina and Ti) | 0 / 0 | 200 | 0.7 | 140 | Earth 15%, Mercury 85% | 56,000 |
| beaming / bay_rf_mercury | ground IR skirt (Al coated glass fabric) | 0 / 0 | 100 | 0.45 | 45 | Earth 15%, Mercury 85% | 18,000 |
| beaming / bay_rf_mercury | anchoring shoe (sintered regolith) | 0 / 0 | 200 | 5.2 | 1,040 | Earth 15%, Mercury 85% | 416,000 |
| beaming / bay_rf_mercury | longitudinal rib (Al box 1 mm wall) | 0 / 0 | 11 | 7.992 | 87.912 | Earth 5%, Mercury 95% | 35,164.8 |
| beaming / bay_rf_mercury | cross rib (Al box 1 mm wall) | 0 / 0 | 11 | 7.992 | 87.912 | Earth 5%, Mercury 95% | 35,164.8 |
| beaming / bay_rf_mercury | rear diagonal tie (Al rod) | 0 / 0 | 2 | 4.32 | 8.64 | Earth 8%, Mercury 92% | 3,456 |
| beaming / bay_rf_mercury | bay node (Al and Ti) | 0 / 0 | 121 | 0.1 | 12.1 | Earth 20%, Mercury 80% | 4,840 |
| beaming / bay_rf_mercury | row string pair with jacket (Al polyimide) | 0 / 0 | 10 | 0.32 | 3.2 | Earth 25%, Mercury 75% | 1,280 |
| beaming / bay_rf_mercury | bay trunk pair (Al polyimide) | 0 / 0 | 1 | 2.25 | 2.25 | Earth 25%, Mercury 75% | 900 |
| beaming / bay_rf_mercury | isolation and metering (Cu Si ceramic) | 0 / 0 | 1 | 1.6 | 1.6 | Earth 75%, Mercury 25% | 640 |
| beaming / bay_rf_mercury | mechanical host foot (Ti Al) | 0 / 0 | 4 | 0.8 | 3.2 | Earth 25%, Mercury 75% | 1,280 |

### bay_rf_moon


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| beaming / bay_rf_moon | isolated DC board (Si and Al enclosure) | 0 / 0 | 100 | 0.13 | 13 | Earth 80%, Moon 20% | 5,200 |
| beaming / bay_rf_moon | bypass and disconnect (ceramic and Cu) | 0 / 0 | 200 | 0.025 | 5 | Earth 80%, Moon 20% | 2,000 |
| beaming / bay_rf_moon | DC loom and plug (Cu polyimide) | 0 / 0 | 200 | 0.055 | 11 | Earth 15%, Moon 85% | 4,400 |
| beaming / bay_rf_moon | edge frame (thin wall Al) | 0 / 0 | 400 | 0.065 | 26 | Earth 15%, Moon 85% | 10,400 |
| beaming / bay_rf_moon | temperature coupon (Pt alumina) | 0 / 0 | 200 | 0.004 | 0.8 | Earth 80%, Moon 20% | 320 |
| beaming / bay_rf_moon | rear radiator skin (coated Al) | 0 / 0 | 100 | 1.08 | 108 | Earth 15%, Moon 85% | 43,200 |
| beaming / bay_rf_moon | patterned receive and rectifier card (Cu on polyimide with Schottky dice) | 0 / 0 | 1,600 | 0.04 | 64 | Earth 80%, Moon 20% | 25,600 |
| beaming / bay_rf_moon | card spacer and rear screen (honeycomb and Al mesh) | 0 / 0 | 400 | 0.08 | 32 | Earth 15%, Moon 85% | 12,800 |
| beaming / bay_rf_moon | anchored leg (Al with alloy foot) | 0 / 0 | 200 | 0.45 | 90 | Earth 15%, Moon 85% | 36,000 |
| beaming / bay_rf_moon | anchor block (sintered regolith) | 0 / 0 | 200 | 5.2 | 1,040 | Earth 15%, Moon 85% | 416,000 |
| beaming / bay_rf_moon | longitudinal rib (Al box 1 mm wall) | 0 / 0 | 11 | 7.992 | 87.912 | Earth 5%, Moon 95% | 35,164.8 |
| beaming / bay_rf_moon | cross rib (Al box 1 mm wall) | 0 / 0 | 11 | 7.992 | 87.912 | Earth 5%, Moon 95% | 35,164.8 |
| beaming / bay_rf_moon | rear diagonal tie (Al rod) | 0 / 0 | 2 | 4.32 | 8.64 | Earth 8%, Moon 92% | 3,456 |
| beaming / bay_rf_moon | bay node (Al and Ti) | 0 / 0 | 121 | 0.1 | 12.1 | Earth 20%, Moon 80% | 4,840 |
| beaming / bay_rf_moon | row string pair with jacket (Al polyimide) | 0 / 0 | 10 | 0.32 | 3.2 | Earth 25%, Moon 75% | 1,280 |
| beaming / bay_rf_moon | bay trunk pair (Al polyimide) | 0 / 0 | 1 | 2.25 | 2.25 | Earth 25%, Moon 75% | 900 |
| beaming / bay_rf_moon | isolation and metering (Cu Si ceramic) | 0 / 0 | 1 | 1.6 | 1.6 | Earth 75%, Moon 25% | 640 |
| beaming / bay_rf_moon | mechanical host foot (Ti Al) | 0 / 0 | 4 | 0.8 | 3.2 | Earth 25%, Moon 75% | 1,280 |

### bay_rf_earth


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| beaming / bay_rf_earth | isolated DC board (Si and Al enclosure) | 0 / 0 | 100 | 0.13 | 13 | Earth 100% | 5,200 |
| beaming / bay_rf_earth | bypass and disconnect (ceramic and Cu) | 0 / 0 | 200 | 0.025 | 5 | Earth 100% | 2,000 |
| beaming / bay_rf_earth | DC loom and plug (Cu polyimide) | 0 / 0 | 200 | 0.055 | 11 | Earth 100% | 4,400 |
| beaming / bay_rf_earth | edge frame (thin wall Al) | 0 / 0 | 400 | 0.065 | 26 | Earth 100% | 10,400 |
| beaming / bay_rf_earth | temperature coupon (Pt alumina) | 0 / 0 | 200 | 0.004 | 0.8 | Earth 100% | 320 |
| beaming / bay_rf_earth | rear radiator skin (coated Al) | 0 / 0 | 100 | 1.08 | 108 | Earth 100% | 43,200 |
| beaming / bay_rf_earth | patterned receive and rectifier card (Cu on polyimide with Schottky dice) | 0 / 0 | 1,600 | 0.04 | 64 | Earth 100% | 25,600 |
| beaming / bay_rf_earth | card spacer and rear screen (honeycomb and Al mesh) | 0 / 0 | 400 | 0.08 | 32 | Earth 100% | 12,800 |
| beaming / bay_rf_earth | rack and ground bond (galvanized steel) | 0 / 0 | 200 | 1.15 | 230 | Earth 100% | 92,000 |
| beaming / bay_rf_earth | ballast foot (concrete) | 0 / 0 | 200 | 14.5 | 2,900 | Earth 100% | 1,160,000 |
| beaming / bay_rf_earth | weather cover (dielectric composite) | 0 / 0 | 100 | 1.5 | 150 | Earth 100% | 60,000 |
| beaming / bay_rf_earth | longitudinal rib (Al box 1 mm wall) | 0 / 0 | 11 | 7.992 | 87.912 | Earth 100% | 35,164.8 |
| beaming / bay_rf_earth | cross rib (Al box 1 mm wall) | 0 / 0 | 11 | 7.992 | 87.912 | Earth 100% | 35,164.8 |
| beaming / bay_rf_earth | rear diagonal tie (Al rod) | 0 / 0 | 2 | 4.32 | 8.64 | Earth 100% | 3,456 |
| beaming / bay_rf_earth | bay node (Al and Ti) | 0 / 0 | 121 | 0.1 | 12.1 | Earth 100% | 4,840 |
| beaming / bay_rf_earth | row string pair with jacket (Al polyimide) | 0 / 0 | 10 | 0.32 | 3.2 | Earth 100% | 1,280 |
| beaming / bay_rf_earth | bay trunk pair (Al polyimide) | 0 / 0 | 1 | 2.25 | 2.25 | Earth 100% | 900 |
| beaming / bay_rf_earth | isolation and metering (Cu Si ceramic) | 0 / 0 | 1 | 1.6 | 1.6 | Earth 100% | 640 |
| beaming / bay_rf_earth | mechanical host foot (Ti Al) | 0 / 0 | 4 | 0.8 | 3.2 | Earth 100% | 1,280 |

### independent_receiver_bus


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| beaming / independent_receiver_bus | spacecraft bus and attitude allowance (Al Ti electronics) | 0 / 0 | 1 | 68 | 68 | Earth 65%, Mercury 35% | 27,200 |
| beaming / independent_receiver_bus | hotel PV wing (III-V and Al) | 0 / 0 | 2 | 6 | 12 | Earth 60%, Mercury 40% | 4,800 |
| beaming / independent_receiver_bus | battery and switchgear (Li ion Cu Al) | 0 / 0 | 1 | 16 | 16 | Earth 80%, Mercury 20% | 6,400 |
| beaming / independent_receiver_bus | retirement propulsion wet allowance (xenon Ti electronics) | 0 / 0 | 1 | 18 | 18 | Earth 75%, Mercury 25% | 7,200 |

### regional_source


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| beaming / regional_source | stationary RF source enclosure (GaN AlN Cu and Al) | 0 / 0 | 1 | 18 | 18 | Earth 85%, Mercury 15% | 7,200 |
| beaming / regional_source | fixed passive aperture and backing (Al honeycomb and Cu mesh) | 0 / 0 | 1 | 12 | 12 | Earth 20%, Mercury 80% | 4,800 |
| beaming / regional_source | feed and thermal enclosure (Cu ceramic Al) | 0 / 0 | 1 | 7 | 7 | Earth 65%, Mercury 35% | 2,800 |
| beaming / regional_source | fixed bracket and struts (Al) | 0 / 0 | 1 | 9 | 9 | Earth 15%, Mercury 85% | 3,600 |
| beaming / regional_source | converter and protected disconnect (SiC ferrite Cu) | 0 / 0 | 1 | 7 | 7 | Earth 80%, Mercury 20% | 2,800 |
| beaming / regional_source | heat pipes and cold plate (Al ammonia) | 0 / 0 | 2 | 3 | 6 | Earth 45%, Mercury 55% | 2,400 |
| beaming / regional_source | radiator (coated Al composite) | 0 / 0 | 2 | 8 | 16 | Earth 25%, Mercury 75% | 6,400 |
| beaming / regional_source | power meter and harness (Si Cu polyimide) | 0 / 0 | 1 | 2 | 2 | Earth 70%, Mercury 30% | 800 |

### optical_source


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| beaming / optical_source | commercial 10 kW cabinet (supplier integrated) | 0 / 0 | 1 | 250 | 250 | Earth 100% | 100,000 |
| beaming / optical_source | passive optical assembly allowance (SiC glass and CFRP) | 0 / 0 | 1 | 195 | 195 | Earth 72%, Mercury 28% | 78,000 |
| beaming / optical_source | acquisition metrology and mechanisms allowance (ceramic optics electronics Al) | 0 / 0 | 1 | 58 | 58 | Earth 90%, Mercury 10% | 23,200 |
| beaming / optical_source | conversion and field services (SiC Cu Al) | 0 / 0 | 1 | 32 | 32 | Earth 75%, Mercury 25% | 12,800 |
| beaming / optical_source | coolant skid (Al stainless and fluid) | 0 / 0 | 1 | 40 | 40 | Earth 55%, Mercury 45% | 16,000 |
| beaming / optical_source | radiator modules (Al composite) | 0 / 0 | 9 | 12 | 108 | Earth 25%, Mercury 75% | 43,200 |
| beaming / optical_source | brackets and harness (Al Ti and Cu) | 0 / 0 | 1 | 23 | 23 | Earth 35%, Mercury 65% | 9,200 |

### pallet_witness


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collector / source | Wide-angle red LED package (board) | 0 / 0 | 4 | 0.00035 | 0.0014 | Earth 100% | 0.56 |
| collector / source | Insulated low voltage driver and emitter PCB (board) | 0 / 0 | 1 | 0.035 | 0.035 | Earth 100% | 14 |
| collector / source | Flat opal diffuser and retaining clip (glass) | 0 / 0 | 1 | 0.014 | 0.014 | Earth 100% | 5.6 |
| collector / source | Source extrusion and conductively bonded flange (Al) | 0 / 0 | 1 | 0.12 | 0.12 | Earth 100% | 48 |
| collector / source | Fused 5 V service pair (cable) | 0 / 0 | 1 | 0.018 | 0.018 | Earth 100% | 7.2 |
| collector / receiver | Shaded receiver Si segments (Si) | 0 / 0 | 8 | 0.0032 | 0.0258 | Earth 100% | 10.304 |
| collector / receiver | PV cover (glass) | 0 / 0 | 1 | 0.118 | 0.118 | Earth 100% | 47.2 |
| collector / receiver | Receiver tile support (Al) | 0 / 0 | 1 | 0.188 | 0.188 | Earth 100% | 75.2 |
| collector / receiver | Receiver energy harvester and storage (board) | 0 / 0 | 1 | 0.02 | 0.02 | Earth 100% | 8 |
| collector / receiver | Service pallet strain and temperature logger (board) | 0 / 0 | 1 | 0.012 | 0.012 | Earth 100% | 4.8 |
| collector / receiver | Optically black shroud (Al) | 0 / 0 | 1 | 0.042 | 0.042 | Earth 100% | 16.8 |
| collector / receiver | Nonconducting service clip and wire (PI) | 0 / 0 | 1 | 0.018 | 0.018 | Earth 100% | 7.2 |

### moon_transport_fluids_pilot


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / Earth pad | methane (methane) | 0 / 0 | 1 | 13,695,652.1739 | 13,695,652.1739 | Earth 100% | 68,478,260.8696 |
| logistics / lunar ship orbital fill | methane (methane) | 0 / 0 | 1 | 158,268.4542 | 158,268.4542 | Earth 100% | 791,342.2708 |
| logistics / depot stock, vent and transfer losses | methane (methane) | 0 / 0 | 1 | 15,644.5893 | 15,644.5893 | Earth 100% | 78,222.9466 |
| logistics / Earth pad | oxygen (oxygen) | 0 / 0 | 1 | 49,304,347.8261 | 49,304,347.8261 | Earth 100% | 98,608,695.6522 |
| logistics / lunar ship orbital fill | oxygen (oxygen) | 0 / 0 | 1 | 569,766.435 | 569,766.435 | Earth 100% | 1,139,532.8699 |
| logistics / depot stock, vent and transfer losses | oxygen (oxygen) | 0 / 0 | 1 | 56,320.5215 | 56,320.5215 | Earth 100% | 112,641.0431 |

### moon_transport_fluids_expansion


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / Earth pad | methane (methane) | 0 / 0 | 1 | 17,119,565.2174 | 17,119,565.2174 | Earth 100% | 85,597,826.087 |
| logistics / lunar ship orbital fill | methane (methane) | 0 / 0 | 1 | 205,321.2378 | 205,321.2378 | Earth 100% | 1,026,606.1891 |
| logistics / depot stock, vent and transfer losses | methane (methane) | 0 / 0 | 1 | 20,765.7187 | 20,765.7187 | Earth 100% | 103,828.5935 |
| logistics / Earth pad | oxygen (oxygen) | 0 / 0 | 1 | 61,630,434.7826 | 61,630,434.7826 | Earth 100% | 1.2326e+08 |
| logistics / lunar ship orbital fill | oxygen (oxygen) | 0 / 0 | 1 | 739,156.4562 | 739,156.4562 | Earth 100% | 1,478,312.9124 |
| logistics / depot stock, vent and transfer losses | oxygen (oxygen) | 0 / 0 | 1 | 74,756.5873 | 74,756.5873 | Earth 100% | 149,513.1746 |

### mercury_sortie_1_dry


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / sortie 1 / lander | tank_pair (Ti tank shells, supports and acquisition devices) | 0 / 0 | 8 | 530 | 4,240 | Earth 100% | 1,696,000 |
| logistics / sortie 1 / lander | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 8 | 120 | 960 | Earth 100% | 384,000 |
| logistics / sortie 1 / lander | pod_truss (Al and Ti) | 0 / 0 | 8 | 180 | 1,440 | Earth 100% | 576,000 |
| logistics / sortie 1 / lander | engine (purchased engine assembly) | 0 / 0 | 14 | 140 | 1,960 | Earth 100% | 784,000 |
| logistics / sortie 1 / lander | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 1 / lander | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 1 / storable stage 1 | tank_pair (Ti tank shells, supports and acquisition devices) | 0 / 0 | 12 | 530 | 6,360 | Earth 100% | 2,544,000 |
| logistics / sortie 1 / storable stage 1 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 12 | 120 | 1,440 | Earth 100% | 576,000 |
| logistics / sortie 1 / storable stage 1 | pod_truss (Al and Ti) | 0 / 0 | 12 | 180 | 2,160 | Earth 100% | 864,000 |
| logistics / sortie 1 / storable stage 1 | engine (purchased engine assembly) | 0 / 0 | 29 | 140 | 4,060 | Earth 100% | 1,624,000 |
| logistics / sortie 1 / storable stage 1 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 1 / storable stage 1 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 1 / storable stage 2 | tank_pair (Ti tank shells, supports and acquisition devices) | 0 / 0 | 27 | 530 | 14,310 | Earth 100% | 5,724,000 |
| logistics / sortie 1 / storable stage 2 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 27 | 120 | 3,240 | Earth 100% | 1,296,000 |
| logistics / sortie 1 / storable stage 2 | pod_truss (Al and Ti) | 0 / 0 | 27 | 180 | 4,860 | Earth 100% | 1,944,000 |
| logistics / sortie 1 / storable stage 2 | engine (purchased engine assembly) | 0 / 0 | 65 | 140 | 9,100 | Earth 100% | 3,640,000 |
| logistics / sortie 1 / storable stage 2 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 1 / storable stage 2 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 1 / storable stage 3 | tank_pair (Ti tank shells, supports and acquisition devices) | 0 / 0 | 61 | 530 | 32,330 | Earth 100% | 12,932,000 |
| logistics / sortie 1 / storable stage 3 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 61 | 120 | 7,320 | Earth 100% | 2,928,000 |
| logistics / sortie 1 / storable stage 3 | pod_truss (Al and Ti) | 0 / 0 | 61 | 180 | 10,980 | Earth 100% | 4,392,000 |
| logistics / sortie 1 / storable stage 3 | engine (purchased engine assembly) | 0 / 0 | 146 | 140 | 20,440 | Earth 100% | 8,176,000 |
| logistics / sortie 1 / storable stage 3 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 1 / storable stage 3 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 1 / hydrolox stage 4 | tank_pair (Al–Li tank shells, baffles and insulation) | 0 / 0 | 41 | 720 | 29,520 | Earth 100% | 11,808,000 |
| logistics / sortie 1 / hydrolox stage 4 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 41 | 120 | 4,920 | Earth 100% | 1,968,000 |
| logistics / sortie 1 / hydrolox stage 4 | pod_truss (CFRP and Al) | 0 / 0 | 41 | 180 | 7,380 | Earth 100% | 2,952,000 |
| logistics / sortie 1 / hydrolox stage 4 | engine (purchased engine assembly) | 0 / 0 | 72 | 520 | 37,440 | Earth 100% | 14,976,000 |
| logistics / sortie 1 / hydrolox stage 4 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 1 / hydrolox stage 4 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 1 / hydrolox stage 5 | tank_pair (Al–Li tank shells, baffles and insulation) | 0 / 0 | 60 | 720 | 43,200 | Earth 100% | 17,280,000 |
| logistics / sortie 1 / hydrolox stage 5 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 60 | 120 | 7,200 | Earth 100% | 2,880,000 |
| logistics / sortie 1 / hydrolox stage 5 | pod_truss (CFRP and Al) | 0 / 0 | 60 | 180 | 10,800 | Earth 100% | 4,320,000 |
| logistics / sortie 1 / hydrolox stage 5 | engine (purchased engine assembly) | 0 / 0 | 105 | 520 | 54,600 | Earth 100% | 21,840,000 |
| logistics / sortie 1 / hydrolox stage 5 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 1 / hydrolox stage 5 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 1 / hydrolox stage 6 | tank_pair (Al–Li tank shells, baffles and insulation) | 0 / 0 | 88 | 720 | 63,360 | Earth 100% | 25,344,000 |
| logistics / sortie 1 / hydrolox stage 6 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 88 | 120 | 10,560 | Earth 100% | 4,224,000 |
| logistics / sortie 1 / hydrolox stage 6 | pod_truss (CFRP and Al) | 0 / 0 | 88 | 180 | 15,840 | Earth 100% | 6,336,000 |
| logistics / sortie 1 / hydrolox stage 6 | engine (purchased engine assembly) | 0 / 0 | 154 | 520 | 80,080 | Earth 100% | 32,032,000 |
| logistics / sortie 1 / hydrolox stage 6 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 1 / hydrolox stage 6 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 1 support | orbital station core (station structure, berths, power and control) | 0 / 0 | 1 | 8,000 | 8,000 | Earth 100% | 3,200,000 |
| logistics / sortie 1 support | compressor and cold head (cryocooler hardware) | 0 / 0 | 189 | 22 | 4,158 | Earth 100% | 1,663,200 |
| logistics / sortie 1 support | drive and line (drive electronics and plumbing) | 0 / 0 | 189 | 11 | 2,079 | Earth 100% | 831,600 |
| logistics / sortie 1 support | folded photovoltaic patch (solar laminate and support) | 0 / 0 | 189 | 13 | 2,457 | Earth 100% | 982,800 |
| logistics / sortie 1 support | rejection surface (radiator and heat transport) | 0 / 0 | 189 | 9 | 1,701 | Earth 100% | 680,400 |

### log_workcell


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / useful_workshop | enclosed mill and fixtures (steel bed, carbide cutter, bought servo) | 0 / 0 | 1 | 2,450 | 2,450 | Earth 100% | 980,000 |
| logistics / useful_workshop | heated alloy coupon press (steel platen, graphite die and refractory) | 0 / 0 | 1 | 1,950 | 1,950 | Earth 100% | 780,000 |
| logistics / useful_workshop | stock and calibration coupons (Al, Fe, witness standards) | 0 / 0 | 8 | 200 | 1,600 | Earth 100% | 640,000 |
| logistics / useful_workshop | optical and dimensional metrology (silica optics, Invar frame) | 0 / 0 | 2 | 290 | 580 | Earth 100% | 232,000 |
| logistics / useful_workshop | process robot and interchangeable grippers (Al, steel, motors) | 0 / 0 | 2 | 405 | 810 | Earth 100% | 324,000 |
| logistics / useful_workshop | dust enclosure, foldout benches (Al frame, metal foil walls) | 0 / 0 | 1 | 680 | 680 | Earth 100% | 272,000 |
| logistics / useful_workshop | drive cabinet and converter (SiC, Cu, Al) | 0 / 0 | 2 | 270 | 540 | Earth 100% | 216,000 |
| logistics / useful_workshop | replacement cutter, spindle, controls (steel tools, bearings, electronics) | 0 / 0 | 1 | 620 | 620 | Earth 100% | 248,000 |
| logistics / useful_workshop | chiller and process heat exchanger (Al, ammonia heat pipes) | 0 / 0 | 1 | 770 | 770 | Earth 100% | 308,000 |

### log_frame


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / landed_frame_kit | dark battery drawers (LiFePO4, Al, BMS) | 0 / 0 | 32 | 200 | 6,400 | Earth 100% | 2,560,000 |
| logistics / landed_frame_kit | independent crane/winch (Al box boom, steel line and brake) | 0 / 0 | 2 | 600 | 1,200 | Earth 100% | 480,000 |
| logistics / landed_frame_kit | insulated keep-alive cabinet (Al vacuum vessel, MLI, G10 standoffs) | 0 / 0 | 1 | 650 | 650 | Earth 100% | 260,000 |
| logistics / landed_frame_kit | shipping base frame (Al truss) | 0 / 0 | 1 | 840 | 840 | Earth 100% | 336,000 |
| logistics / landed_frame_kit | restraint and transit boxes (Al/aramid) | 0 / 0 | 6 | 85 | 510 | Earth 100% | 204,000 |
| logistics / landed_frame_kit | outrigger/leveler (Ti pivot, Al honeycomb pad) | 0 / 0 | 6 | 180 | 1,080 | Earth 100% | 432,000 |
| logistics / landed_frame_kit | array and deployment (Si/glass/Al) | 0 / 0 | 4 | 150 | 600 | Earth 100% | 240,000 |
| logistics / landed_frame_kit | inverter and umbilical (SiC, Cu, Al) | 0 / 0 | 2 | 140 | 280 | Earth 100% | 112,000 |
| logistics / landed_frame_kit | deck sensors and lights (Al, silica, electronics) | 0 / 0 | 2 | 70 | 140 | Earth 100% | 56,000 |

### mercury_sortie_1_fluids


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / sortie 1 / lander | MMH (MMH) | 0 / 0 | 1 | 27,254.4896 | 27,254.4896 | Earth 100% | 1,362,724.4811 |
| logistics / sortie 1 / lander | MON-3 (MON-3) | 0 / 0 | 1 | 44,969.9079 | 44,969.9079 | Earth 100% | 2,248,495.3938 |
| logistics / sortie 1 / storable stage 1 | MMH (MMH) | 0 / 0 | 1 | 44,510.2469 | 44,510.2469 | Earth 100% | 2,225,512.3436 |
| logistics / sortie 1 / storable stage 1 | MON-3 (MON-3) | 0 / 0 | 1 | 73,441.9073 | 73,441.9073 | Earth 100% | 3,672,095.3669 |
| logistics / sortie 1 / storable stage 2 | MMH (MMH) | 0 / 0 | 1 | 101,213.9864 | 101,213.9864 | Earth 100% | 5,060,699.3175 |
| logistics / sortie 1 / storable stage 2 | MON-3 (MON-3) | 0 / 0 | 1 | 167,003.0775 | 167,003.0775 | Earth 100% | 8,350,153.8739 |
| logistics / sortie 1 / storable stage 3 | MMH (MMH) | 0 / 0 | 1 | 229,627.4376 | 229,627.4376 | Earth 100% | 11,481,371.8823 |
| logistics / sortie 1 / storable stage 3 | MON-3 (MON-3) | 0 / 0 | 1 | 378,885.2721 | 378,885.2721 | Earth 100% | 18,944,263.6058 |
| logistics / sortie 1 / hydrolox stage 4 | hydrogen (hydrogen) | 0 / 0 | 1 | 69,709.0426 | 69,709.0426 | Earth 100% | 13,941,808.5149 |
| logistics / sortie 1 / hydrolox stage 4 | oxygen (oxygen) | 0 / 0 | 1 | 418,254.2554 | 418,254.2554 | Earth 100% | 836,508.5109 |
| logistics / sortie 1 / hydrolox stage 5 | hydrogen (hydrogen) | 0 / 0 | 1 | 102,211.9121 | 102,211.9121 | Earth 100% | 20,442,382.4189 |
| logistics / sortie 1 / hydrolox stage 5 | oxygen (oxygen) | 0 / 0 | 1 | 613,271.4726 | 613,271.4726 | Earth 100% | 1,226,542.9451 |
| logistics / sortie 1 / hydrolox stage 6 | hydrogen (hydrogen) | 0 / 0 | 1 | 149,856.1794 | 149,856.1794 | Earth 100% | 29,971,235.8799 |
| logistics / sortie 1 / hydrolox stage 6 | oxygen (oxygen) | 0 / 0 | 1 | 899,137.0764 | 899,137.0764 | Earth 100% | 1,798,274.1528 |
| logistics / fluid-delivery loss | hydrogen (hydrogen) | 0 / 0 | 1 | 4,900.1594 | 4,900.1594 | Earth 100% | 980,031.8804 |
| logistics / fluid-delivery loss | oxygen (oxygen) | 0 / 0 | 1 | 29,400.9564 | 29,400.9564 | Earth 100% | 58,801.9128 |
| logistics / fluid-delivery loss | MMH (MMH) | 0 / 0 | 1 | 6,131.0583 | 6,131.0583 | Earth 100% | 306,552.9141 |
| logistics / fluid-delivery loss | MON-3 (MON-3) | 0 / 0 | 1 | 10,116.2462 | 10,116.2462 | Earth 100% | 505,812.3082 |
| logistics / Earth pad | methane (methane) | 0 / 0 | 1 | 1.4152e+08 | 1.4152e+08 | Earth 100% | 7.0761e+08 |
| logistics / Earth pad | oxygen (oxygen) | 0 / 0 | 1 | 5.0948e+08 | 5.0948e+08 | Earth 100% | 1.019e+09 |

### mercury_sortie_2_dry


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / sortie 2 / lander | tank_pair (Ti tank shells, supports and acquisition devices) | 0 / 0 | 8 | 530 | 4,240 | Earth 100% | 1,696,000 |
| logistics / sortie 2 / lander | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 8 | 120 | 960 | Earth 100% | 384,000 |
| logistics / sortie 2 / lander | pod_truss (Al and Ti) | 0 / 0 | 8 | 180 | 1,440 | Earth 100% | 576,000 |
| logistics / sortie 2 / lander | engine (purchased engine assembly) | 0 / 0 | 14 | 140 | 1,960 | Earth 100% | 784,000 |
| logistics / sortie 2 / lander | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 2 / lander | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 2 / storable stage 1 | tank_pair (Ti tank shells, supports and acquisition devices) | 0 / 0 | 9 | 530 | 4,770 | Earth 100% | 1,908,000 |
| logistics / sortie 2 / storable stage 1 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 9 | 120 | 1,080 | Earth 100% | 432,000 |
| logistics / sortie 2 / storable stage 1 | pod_truss (Al and Ti) | 0 / 0 | 9 | 180 | 1,620 | Earth 100% | 648,000 |
| logistics / sortie 2 / storable stage 1 | engine (purchased engine assembly) | 0 / 0 | 24 | 140 | 3,360 | Earth 100% | 1,344,000 |
| logistics / sortie 2 / storable stage 1 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 2 / storable stage 1 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 2 / storable stage 2 | tank_pair (Ti tank shells, supports and acquisition devices) | 0 / 0 | 16 | 530 | 8,480 | Earth 100% | 3,392,000 |
| logistics / sortie 2 / storable stage 2 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 16 | 120 | 1,920 | Earth 100% | 768,000 |
| logistics / sortie 2 / storable stage 2 | pod_truss (Al and Ti) | 0 / 0 | 16 | 180 | 2,880 | Earth 100% | 1,152,000 |
| logistics / sortie 2 / storable stage 2 | engine (purchased engine assembly) | 0 / 0 | 45 | 140 | 6,300 | Earth 100% | 2,520,000 |
| logistics / sortie 2 / storable stage 2 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 2 / storable stage 2 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 2 / storable stage 3 | tank_pair (Ti tank shells, supports and acquisition devices) | 0 / 0 | 29 | 530 | 15,370 | Earth 100% | 6,148,000 |
| logistics / sortie 2 / storable stage 3 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 29 | 120 | 3,480 | Earth 100% | 1,392,000 |
| logistics / sortie 2 / storable stage 3 | pod_truss (Al and Ti) | 0 / 0 | 29 | 180 | 5,220 | Earth 100% | 2,088,000 |
| logistics / sortie 2 / storable stage 3 | engine (purchased engine assembly) | 0 / 0 | 84 | 140 | 11,760 | Earth 100% | 4,704,000 |
| logistics / sortie 2 / storable stage 3 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 2 / storable stage 3 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 2 / hydrolox stage 4 | tank_pair (Al–Li tank shells, baffles and insulation) | 0 / 0 | 41 | 720 | 29,520 | Earth 100% | 11,808,000 |
| logistics / sortie 2 / hydrolox stage 4 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 41 | 120 | 4,920 | Earth 100% | 1,968,000 |
| logistics / sortie 2 / hydrolox stage 4 | pod_truss (CFRP and Al) | 0 / 0 | 41 | 180 | 7,380 | Earth 100% | 2,952,000 |
| logistics / sortie 2 / hydrolox stage 4 | engine (purchased engine assembly) | 0 / 0 | 50 | 520 | 26,000 | Earth 100% | 10,400,000 |
| logistics / sortie 2 / hydrolox stage 4 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 2 / hydrolox stage 4 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 2 / hydrolox stage 5 | tank_pair (Al–Li tank shells, baffles and insulation) | 0 / 0 | 73 | 720 | 52,560 | Earth 100% | 21,024,000 |
| logistics / sortie 2 / hydrolox stage 5 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 73 | 120 | 8,760 | Earth 100% | 3,504,000 |
| logistics / sortie 2 / hydrolox stage 5 | pod_truss (CFRP and Al) | 0 / 0 | 73 | 180 | 13,140 | Earth 100% | 5,256,000 |
| logistics / sortie 2 / hydrolox stage 5 | engine (purchased engine assembly) | 0 / 0 | 90 | 520 | 46,800 | Earth 100% | 18,720,000 |
| logistics / sortie 2 / hydrolox stage 5 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 2 / hydrolox stage 5 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 2 / hydrolox stage 6 | tank_pair (Al–Li tank shells, baffles and insulation) | 0 / 0 | 130 | 720 | 93,600 | Earth 100% | 37,440,000 |
| logistics / sortie 2 / hydrolox stage 6 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 130 | 120 | 15,600 | Earth 100% | 6,240,000 |
| logistics / sortie 2 / hydrolox stage 6 | pod_truss (CFRP and Al) | 0 / 0 | 130 | 180 | 23,400 | Earth 100% | 9,360,000 |
| logistics / sortie 2 / hydrolox stage 6 | engine (purchased engine assembly) | 0 / 0 | 161 | 520 | 83,720 | Earth 100% | 33,488,000 |
| logistics / sortie 2 / hydrolox stage 6 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 2 / hydrolox stage 6 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 2 support | orbital station core (station structure, berths, power and control) | 0 / 0 | 1 | 8,000 | 8,000 | Earth 100% | 3,200,000 |
| logistics / sortie 2 support | compressor and cold head (cryocooler hardware) | 0 / 0 | 244 | 22 | 5,368 | Earth 100% | 2,147,200 |
| logistics / sortie 2 support | drive and line (drive electronics and plumbing) | 0 / 0 | 244 | 11 | 2,684 | Earth 100% | 1,073,600 |
| logistics / sortie 2 support | folded photovoltaic patch (solar laminate and support) | 0 / 0 | 244 | 13 | 3,172 | Earth 100% | 1,268,800 |
| logistics / sortie 2 support | rejection surface (radiator and heat transport) | 0 / 0 | 244 | 9 | 2,196 | Earth 100% | 878,400 |

### mercury_sortie_2_fluids


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / sortie 2 / lander | MMH (MMH) | 0 / 0 | 1 | 27,254.4896 | 27,254.4896 | Earth 100% | 1,362,724.4811 |
| logistics / sortie 2 / lander | MON-3 (MON-3) | 0 / 0 | 1 | 44,969.9079 | 44,969.9079 | Earth 100% | 2,248,495.3938 |
| logistics / sortie 2 / storable stage 1 | MMH (MMH) | 0 / 0 | 1 | 30,755.3376 | 30,755.3376 | Earth 100% | 1,537,766.879 |
| logistics / sortie 2 / storable stage 1 | MON-3 (MON-3) | 0 / 0 | 1 | 50,746.307 | 50,746.307 | Earth 100% | 2,537,315.3503 |
| logistics / sortie 2 / storable stage 2 | MMH (MMH) | 0 / 0 | 1 | 58,046.3042 | 58,046.3042 | Earth 100% | 2,902,315.2111 |
| logistics / sortie 2 / storable stage 2 | MON-3 (MON-3) | 0 / 0 | 1 | 95,776.402 | 95,776.402 | Earth 100% | 4,788,820.0984 |
| logistics / sortie 2 / storable stage 3 | MMH (MMH) | 0 / 0 | 1 | 109,100.059 | 109,100.059 | Earth 100% | 5,455,002.9495 |
| logistics / sortie 2 / storable stage 3 | MON-3 (MON-3) | 0 / 0 | 1 | 180,015.0973 | 180,015.0973 | Earth 100% | 9,000,754.8666 |
| logistics / sortie 2 / hydrolox stage 4 | hydrogen (hydrogen) | 0 / 0 | 1 | 69,276.7679 | 69,276.7679 | Earth 100% | 13,855,353.5897 |
| logistics / sortie 2 / hydrolox stage 4 | oxygen (oxygen) | 0 / 0 | 1 | 415,660.6077 | 415,660.6077 | Earth 100% | 831,321.2154 |
| logistics / sortie 2 / hydrolox stage 5 | hydrogen (hydrogen) | 0 / 0 | 1 | 124,286.4736 | 124,286.4736 | Earth 100% | 24,857,294.7229 |
| logistics / sortie 2 / hydrolox stage 5 | oxygen (oxygen) | 0 / 0 | 1 | 745,718.8417 | 745,718.8417 | Earth 100% | 1,491,437.6834 |
| logistics / sortie 2 / hydrolox stage 6 | hydrogen (hydrogen) | 0 / 0 | 1 | 222,819.696 | 222,819.696 | Earth 100% | 44,563,939.1928 |
| logistics / sortie 2 / hydrolox stage 6 | oxygen (oxygen) | 0 / 0 | 1 | 1,336,918.1758 | 1,336,918.1758 | Earth 100% | 2,673,836.3516 |
| logistics / fluid-delivery loss | hydrogen (hydrogen) | 0 / 0 | 1 | 6,340.8569 | 6,340.8569 | Earth 100% | 1,268,171.3833 |
| logistics / fluid-delivery loss | oxygen (oxygen) | 0 / 0 | 1 | 38,045.1415 | 38,045.1415 | Earth 100% | 76,090.283 |
| logistics / fluid-delivery loss | MMH (MMH) | 0 / 0 | 1 | 3,428.7745 | 3,428.7745 | Earth 100% | 171,438.7237 |
| logistics / fluid-delivery loss | MON-3 (MON-3) | 0 / 0 | 1 | 5,657.4779 | 5,657.4779 | Earth 100% | 282,873.894 |
| logistics / Earth pad | methane (methane) | 0 / 0 | 1 | 1.4609e+08 | 1.4609e+08 | Earth 100% | 7.3043e+08 |
| logistics / Earth pad | oxygen (oxygen) | 0 / 0 | 1 | 5.2591e+08 | 5.2591e+08 | Earth 100% | 1.0518e+09 |

### mercury_sortie_3_dry


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / sortie 3 / lander | tank_pair (Ti tank shells, supports and acquisition devices) | 0 / 0 | 8 | 530 | 4,240 | Earth 100% | 1,696,000 |
| logistics / sortie 3 / lander | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 8 | 120 | 960 | Earth 100% | 384,000 |
| logistics / sortie 3 / lander | pod_truss (Al and Ti) | 0 / 0 | 8 | 180 | 1,440 | Earth 100% | 576,000 |
| logistics / sortie 3 / lander | engine (purchased engine assembly) | 0 / 0 | 14 | 140 | 1,960 | Earth 100% | 784,000 |
| logistics / sortie 3 / lander | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 3 / lander | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 3 / storable stage 1 | tank_pair (Ti tank shells, supports and acquisition devices) | 0 / 0 | 8 | 530 | 4,240 | Earth 100% | 1,696,000 |
| logistics / sortie 3 / storable stage 1 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 8 | 120 | 960 | Earth 100% | 384,000 |
| logistics / sortie 3 / storable stage 1 | pod_truss (Al and Ti) | 0 / 0 | 8 | 180 | 1,440 | Earth 100% | 576,000 |
| logistics / sortie 3 / storable stage 1 | engine (purchased engine assembly) | 0 / 0 | 24 | 140 | 3,360 | Earth 100% | 1,344,000 |
| logistics / sortie 3 / storable stage 1 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 3 / storable stage 1 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 3 / storable stage 2 | tank_pair (Ti tank shells, supports and acquisition devices) | 0 / 0 | 15 | 530 | 7,950 | Earth 100% | 3,180,000 |
| logistics / sortie 3 / storable stage 2 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 15 | 120 | 1,800 | Earth 100% | 720,000 |
| logistics / sortie 3 / storable stage 2 | pod_truss (Al and Ti) | 0 / 0 | 15 | 180 | 2,700 | Earth 100% | 1,080,000 |
| logistics / sortie 3 / storable stage 2 | engine (purchased engine assembly) | 0 / 0 | 43 | 140 | 6,020 | Earth 100% | 2,408,000 |
| logistics / sortie 3 / storable stage 2 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 3 / storable stage 2 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 3 / storable stage 3 | tank_pair (Ti tank shells, supports and acquisition devices) | 0 / 0 | 27 | 530 | 14,310 | Earth 100% | 5,724,000 |
| logistics / sortie 3 / storable stage 3 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 27 | 120 | 3,240 | Earth 100% | 1,296,000 |
| logistics / sortie 3 / storable stage 3 | pod_truss (Al and Ti) | 0 / 0 | 27 | 180 | 4,860 | Earth 100% | 1,944,000 |
| logistics / sortie 3 / storable stage 3 | engine (purchased engine assembly) | 0 / 0 | 80 | 140 | 11,200 | Earth 100% | 4,480,000 |
| logistics / sortie 3 / storable stage 3 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 3 / storable stage 3 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 3 / hydrolox stage 4 | tank_pair (Al–Li tank shells, baffles and insulation) | 0 / 0 | 29 | 720 | 20,880 | Earth 100% | 8,352,000 |
| logistics / sortie 3 / hydrolox stage 4 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 29 | 120 | 3,480 | Earth 100% | 1,392,000 |
| logistics / sortie 3 / hydrolox stage 4 | pod_truss (CFRP and Al) | 0 / 0 | 29 | 180 | 5,220 | Earth 100% | 2,088,000 |
| logistics / sortie 3 / hydrolox stage 4 | engine (purchased engine assembly) | 0 / 0 | 43 | 520 | 22,360 | Earth 100% | 8,944,000 |
| logistics / sortie 3 / hydrolox stage 4 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 3 / hydrolox stage 4 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 3 / hydrolox stage 5 | tank_pair (Al–Li tank shells, baffles and insulation) | 0 / 0 | 46 | 720 | 33,120 | Earth 100% | 13,248,000 |
| logistics / sortie 3 / hydrolox stage 5 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 46 | 120 | 5,520 | Earth 100% | 2,208,000 |
| logistics / sortie 3 / hydrolox stage 5 | pod_truss (CFRP and Al) | 0 / 0 | 46 | 180 | 8,280 | Earth 100% | 3,312,000 |
| logistics / sortie 3 / hydrolox stage 5 | engine (purchased engine assembly) | 0 / 0 | 68 | 520 | 35,360 | Earth 100% | 14,144,000 |
| logistics / sortie 3 / hydrolox stage 5 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 3 / hydrolox stage 5 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 3 / hydrolox stage 6 | tank_pair (Al–Li tank shells, baffles and insulation) | 0 / 0 | 73 | 720 | 52,560 | Earth 100% | 21,024,000 |
| logistics / sortie 3 / hydrolox stage 6 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 73 | 120 | 8,760 | Earth 100% | 3,504,000 |
| logistics / sortie 3 / hydrolox stage 6 | pod_truss (CFRP and Al) | 0 / 0 | 73 | 180 | 13,140 | Earth 100% | 5,256,000 |
| logistics / sortie 3 / hydrolox stage 6 | engine (purchased engine assembly) | 0 / 0 | 108 | 520 | 56,160 | Earth 100% | 22,464,000 |
| logistics / sortie 3 / hydrolox stage 6 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 3 / hydrolox stage 6 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 3 support | orbital station core (station structure, berths, power and control) | 0 / 0 | 1 | 8,000 | 8,000 | Earth 100% | 3,200,000 |
| logistics / sortie 3 support | compressor and cold head (cryocooler hardware) | 0 / 0 | 148 | 22 | 3,256 | Earth 100% | 1,302,400 |
| logistics / sortie 3 support | drive and line (drive electronics and plumbing) | 0 / 0 | 148 | 11 | 1,628 | Earth 100% | 651,200 |
| logistics / sortie 3 support | folded photovoltaic patch (solar laminate and support) | 0 / 0 | 148 | 13 | 1,924 | Earth 100% | 769,600 |
| logistics / sortie 3 support | rejection surface (radiator and heat transport) | 0 / 0 | 148 | 9 | 1,332 | Earth 100% | 532,800 |

### mercury_sortie_3_fluids


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / sortie 3 / lander | MMH (MMH) | 0 / 0 | 1 | 27,254.4896 | 27,254.4896 | Earth 100% | 1,362,724.4811 |
| logistics / sortie 3 / lander | MON-3 (MON-3) | 0 / 0 | 1 | 44,969.9079 | 44,969.9079 | Earth 100% | 2,248,495.3938 |
| logistics / sortie 3 / storable stage 1 | MMH (MMH) | 0 / 0 | 1 | 29,508.0576 | 29,508.0576 | Earth 100% | 1,475,402.8806 |
| logistics / sortie 3 / storable stage 1 | MON-3 (MON-3) | 0 / 0 | 1 | 48,688.2951 | 48,688.2951 | Earth 100% | 2,434,414.753 |
| logistics / sortie 3 / storable stage 2 | MMH (MMH) | 0 / 0 | 1 | 54,738.3784 | 54,738.3784 | Earth 100% | 2,736,918.9221 |
| logistics / sortie 3 / storable stage 2 | MON-3 (MON-3) | 0 / 0 | 1 | 90,318.3244 | 90,318.3244 | Earth 100% | 4,515,916.2214 |
| logistics / sortie 3 / storable stage 3 | MMH (MMH) | 0 / 0 | 1 | 101,230.365 | 101,230.365 | Earth 100% | 5,061,518.2499 |
| logistics / sortie 3 / storable stage 3 | MON-3 (MON-3) | 0 / 0 | 1 | 167,030.1022 | 167,030.1022 | Earth 100% | 8,351,505.1123 |
| logistics / sortie 3 / hydrolox stage 4 | hydrogen (hydrogen) | 0 / 0 | 1 | 48,891.3976 | 48,891.3976 | Earth 100% | 9,778,279.522 |
| logistics / sortie 3 / hydrolox stage 4 | oxygen (oxygen) | 0 / 0 | 1 | 293,348.3857 | 293,348.3857 | Earth 100% | 586,696.7713 |
| logistics / sortie 3 / hydrolox stage 5 | hydrogen (hydrogen) | 0 / 0 | 1 | 78,116.5991 | 78,116.5991 | Earth 100% | 15,623,319.8144 |
| logistics / sortie 3 / hydrolox stage 5 | oxygen (oxygen) | 0 / 0 | 1 | 468,699.5944 | 468,699.5944 | Earth 100% | 937,399.1889 |
| logistics / sortie 3 / hydrolox stage 6 | hydrogen (hydrogen) | 0 / 0 | 1 | 124,727.1068 | 124,727.1068 | Earth 100% | 24,945,421.3589 |
| logistics / sortie 3 / hydrolox stage 6 | oxygen (oxygen) | 0 / 0 | 1 | 748,362.6408 | 748,362.6408 | Earth 100% | 1,496,725.2815 |
| logistics / fluid-delivery loss | hydrogen (hydrogen) | 0 / 0 | 1 | 3,833.5295 | 3,833.5295 | Earth 100% | 766,705.8989 |
| logistics / fluid-delivery loss | oxygen (oxygen) | 0 / 0 | 1 | 23,001.177 | 23,001.177 | Earth 100% | 46,002.3539 |
| logistics / fluid-delivery loss | MMH (MMH) | 0 / 0 | 1 | 3,239.5628 | 3,239.5628 | Earth 100% | 161,978.1401 |
| logistics / fluid-delivery loss | MON-3 (MON-3) | 0 / 0 | 1 | 5,345.2786 | 5,345.2786 | Earth 100% | 267,263.9312 |
| logistics / Earth pad | methane (methane) | 0 / 0 | 1 | 98,152,173.913 | 98,152,173.913 | Earth 100% | 4.9076e+08 |
| logistics / Earth pad | oxygen (oxygen) | 0 / 0 | 1 | 3.5335e+08 | 3.5335e+08 | Earth 100% | 7.067e+08 |

### mercury_sortie_4_dry


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / sortie 4 / lander | tank_pair (Ti tank shells, supports and acquisition devices) | 0 / 0 | 8 | 530 | 4,240 | Earth 100% | 1,696,000 |
| logistics / sortie 4 / lander | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 8 | 120 | 960 | Earth 100% | 384,000 |
| logistics / sortie 4 / lander | pod_truss (Al and Ti) | 0 / 0 | 8 | 180 | 1,440 | Earth 100% | 576,000 |
| logistics / sortie 4 / lander | engine (purchased engine assembly) | 0 / 0 | 14 | 140 | 1,960 | Earth 100% | 784,000 |
| logistics / sortie 4 / lander | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 4 / lander | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 4 / storable stage 1 | tank_pair (Ti tank shells, supports and acquisition devices) | 0 / 0 | 14 | 530 | 7,420 | Earth 100% | 2,968,000 |
| logistics / sortie 4 / storable stage 1 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 14 | 120 | 1,680 | Earth 100% | 672,000 |
| logistics / sortie 4 / storable stage 1 | pod_truss (Al and Ti) | 0 / 0 | 14 | 180 | 2,520 | Earth 100% | 1,008,000 |
| logistics / sortie 4 / storable stage 1 | engine (purchased engine assembly) | 0 / 0 | 31 | 140 | 4,340 | Earth 100% | 1,736,000 |
| logistics / sortie 4 / storable stage 1 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 4 / storable stage 1 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 4 / storable stage 2 | tank_pair (Ti tank shells, supports and acquisition devices) | 0 / 0 | 32 | 530 | 16,960 | Earth 100% | 6,784,000 |
| logistics / sortie 4 / storable stage 2 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 32 | 120 | 3,840 | Earth 100% | 1,536,000 |
| logistics / sortie 4 / storable stage 2 | pod_truss (Al and Ti) | 0 / 0 | 32 | 180 | 5,760 | Earth 100% | 2,304,000 |
| logistics / sortie 4 / storable stage 2 | engine (purchased engine assembly) | 0 / 0 | 73 | 140 | 10,220 | Earth 100% | 4,088,000 |
| logistics / sortie 4 / storable stage 2 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 4 / storable stage 2 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 4 / storable stage 3 | tank_pair (Ti tank shells, supports and acquisition devices) | 0 / 0 | 77 | 530 | 40,810 | Earth 100% | 16,324,000 |
| logistics / sortie 4 / storable stage 3 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 77 | 120 | 9,240 | Earth 100% | 3,696,000 |
| logistics / sortie 4 / storable stage 3 | pod_truss (Al and Ti) | 0 / 0 | 77 | 180 | 13,860 | Earth 100% | 5,544,000 |
| logistics / sortie 4 / storable stage 3 | engine (purchased engine assembly) | 0 / 0 | 176 | 140 | 24,640 | Earth 100% | 9,856,000 |
| logistics / sortie 4 / storable stage 3 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 4 / storable stage 3 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 4 / hydrolox stage 4 | tank_pair (Al–Li tank shells, baffles and insulation) | 0 / 0 | 52 | 720 | 37,440 | Earth 100% | 14,976,000 |
| logistics / sortie 4 / hydrolox stage 4 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 52 | 120 | 6,240 | Earth 100% | 2,496,000 |
| logistics / sortie 4 / hydrolox stage 4 | pod_truss (CFRP and Al) | 0 / 0 | 52 | 180 | 9,360 | Earth 100% | 3,744,000 |
| logistics / sortie 4 / hydrolox stage 4 | engine (purchased engine assembly) | 0 / 0 | 88 | 520 | 45,760 | Earth 100% | 18,304,000 |
| logistics / sortie 4 / hydrolox stage 4 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 4 / hydrolox stage 4 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 4 / hydrolox stage 5 | tank_pair (Al–Li tank shells, baffles and insulation) | 0 / 0 | 76 | 720 | 54,720 | Earth 100% | 21,888,000 |
| logistics / sortie 4 / hydrolox stage 5 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 76 | 120 | 9,120 | Earth 100% | 3,648,000 |
| logistics / sortie 4 / hydrolox stage 5 | pod_truss (CFRP and Al) | 0 / 0 | 76 | 180 | 13,680 | Earth 100% | 5,472,000 |
| logistics / sortie 4 / hydrolox stage 5 | engine (purchased engine assembly) | 0 / 0 | 130 | 520 | 67,600 | Earth 100% | 27,040,000 |
| logistics / sortie 4 / hydrolox stage 5 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 4 / hydrolox stage 5 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 4 / hydrolox stage 6 | tank_pair (Al–Li tank shells, baffles and insulation) | 0 / 0 | 113 | 720 | 81,360 | Earth 100% | 32,544,000 |
| logistics / sortie 4 / hydrolox stage 6 | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 113 | 120 | 13,560 | Earth 100% | 5,424,000 |
| logistics / sortie 4 / hydrolox stage 6 | pod_truss (CFRP and Al) | 0 / 0 | 113 | 180 | 20,340 | Earth 100% | 8,136,000 |
| logistics / sortie 4 / hydrolox stage 6 | engine (purchased engine assembly) | 0 / 0 | 192 | 520 | 99,840 | Earth 100% | 39,936,000 |
| logistics / sortie 4 / hydrolox stage 6 | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / sortie 4 / hydrolox stage 6 | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / sortie 4 support | orbital station core (station structure, berths, power and control) | 0 / 0 | 1 | 8,000 | 8,000 | Earth 100% | 3,200,000 |
| logistics / sortie 4 support | compressor and cold head (cryocooler hardware) | 0 / 0 | 241 | 22 | 5,302 | Earth 100% | 2,120,800 |
| logistics / sortie 4 support | drive and line (drive electronics and plumbing) | 0 / 0 | 241 | 11 | 2,651 | Earth 100% | 1,060,400 |
| logistics / sortie 4 support | folded photovoltaic patch (solar laminate and support) | 0 / 0 | 241 | 13 | 3,133 | Earth 100% | 1,253,200 |
| logistics / sortie 4 support | rejection surface (radiator and heat transport) | 0 / 0 | 241 | 9 | 2,169 | Earth 100% | 867,600 |

### mercury_sortie_4_fluids


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / sortie 4 / lander | MMH (MMH) | 0 / 0 | 1 | 27,254.4896 | 27,254.4896 | Earth 100% | 1,362,724.4811 |
| logistics / sortie 4 / lander | MON-3 (MON-3) | 0 / 0 | 1 | 44,969.9079 | 44,969.9079 | Earth 100% | 2,248,495.3938 |
| logistics / sortie 4 / storable stage 1 | MMH (MMH) | 0 / 0 | 1 | 49,769.5938 | 49,769.5938 | Earth 100% | 2,488,479.6897 |
| logistics / sortie 4 / storable stage 1 | MON-3 (MON-3) | 0 / 0 | 1 | 82,119.8298 | 82,119.8298 | Earth 100% | 4,105,991.4881 |
| logistics / sortie 4 / storable stage 2 | MMH (MMH) | 0 / 0 | 1 | 120,128.243 | 120,128.243 | Earth 100% | 6,006,412.1522 |
| logistics / sortie 4 / storable stage 2 | MON-3 (MON-3) | 0 / 0 | 1 | 198,211.601 | 198,211.601 | Earth 100% | 9,910,580.0511 |
| logistics / sortie 4 / storable stage 3 | MMH (MMH) | 0 / 0 | 1 | 289,482.3685 | 289,482.3685 | Earth 100% | 14,474,118.4247 |
| logistics / sortie 4 / storable stage 3 | MON-3 (MON-3) | 0 / 0 | 1 | 477,645.908 | 477,645.908 | Earth 100% | 23,882,295.4008 |
| logistics / sortie 4 / hydrolox stage 4 | hydrogen (hydrogen) | 0 / 0 | 1 | 87,529.9052 | 87,529.9052 | Earth 100% | 17,505,981.0463 |
| logistics / sortie 4 / hydrolox stage 4 | oxygen (oxygen) | 0 / 0 | 1 | 525,179.4314 | 525,179.4314 | Earth 100% | 1,050,358.8628 |
| logistics / sortie 4 / hydrolox stage 5 | hydrogen (hydrogen) | 0 / 0 | 1 | 130,000.4405 | 130,000.4405 | Earth 100% | 26,000,088.1099 |
| logistics / sortie 4 / hydrolox stage 5 | oxygen (oxygen) | 0 / 0 | 1 | 780,002.6433 | 780,002.6433 | Earth 100% | 1,560,005.2866 |
| logistics / sortie 4 / hydrolox stage 6 | hydrogen (hydrogen) | 0 / 0 | 1 | 193,036.491 | 193,036.491 | Earth 100% | 38,607,298.2087 |
| logistics / sortie 4 / hydrolox stage 6 | oxygen (oxygen) | 0 / 0 | 1 | 1,158,218.9463 | 1,158,218.9463 | Earth 100% | 2,316,437.8925 |
| logistics / fluid-delivery loss | hydrogen (hydrogen) | 0 / 0 | 1 | 6,252.2869 | 6,252.2869 | Earth 100% | 1,250,457.371 |
| logistics / fluid-delivery loss | oxygen (oxygen) | 0 / 0 | 1 | 37,513.7211 | 37,513.7211 | Earth 100% | 75,027.4423 |
| logistics / fluid-delivery loss | MMH (MMH) | 0 / 0 | 1 | 7,410.6806 | 7,410.6806 | Earth 100% | 370,534.0317 |
| logistics / fluid-delivery loss | MON-3 (MON-3) | 0 / 0 | 1 | 12,227.623 | 12,227.623 | Earth 100% | 611,381.1523 |
| logistics / Earth pad | methane (methane) | 0 / 0 | 1 | 1.7576e+08 | 1.7576e+08 | Earth 100% | 8.788e+08 |
| logistics / Earth pad | oxygen (oxygen) | 0 / 0 | 1 | 6.3274e+08 | 6.3274e+08 | Earth 100% | 1.2655e+09 |

### log_near_gen


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collector / PV cassette | Diced active cells (ELO) | 0 / 0 | 160,000 | 0.0004752 | 76.032 | Earth 100% | 30,412.8 |
| collector / PV cassette | Segmented cover slips (glass) | 0 / 0 | 160,000 | 0.00045582 | 72.9316 | Earth 100% | 29,172.64 |
| collector / PV cassette | Blanket carrier (PI) | 0 / 0 | 100 | 0.2219 | 22.1875 | Earth 100% | 8,875 |
| collector / PV cassette | Cell bond pads (epoxy) | 0 / 0 | 160,000 | 8.28e-05 | 13.248 | Earth 100% | 5,299.2 |
| collector / PV cassette | Rear dielectric emitter (coating) | 0 / 0 | 100 | 0.1163 | 11.625 | Earth 100% | 4,650 |
| collector / PV cassette | Serpentine traces (Cu) | 0 / 0 | 320,000 | 5.5848e-05 | 17.8714 | Earth 100% | 7,148.544 |
| collector / PV cassette | Bypass dies with bonds (board) | 0 / 0 | 80,000 | 4.5e-05 | 3.6 | Earth 100% | 1,440 |
| collector / PV cassette | String blocking and fuse (board) | 0 / 0 | 2,000 | 0.0009 | 1.8 | Earth 100% | 720 |
| collector / PV cassette | Cassette strain relief and latch (Ti) | 0 / 0 | 100 | 0.095 | 9.5 | Earth 100% | 3,800 |
| collector / PV cassette | Fold hinge tapes (PI) | 0 / 0 | 800 | 0.0032 | 2.56 | Earth 100% | 1,024 |
| collector / structure | Wing longitudinal tube segments (CFRP) | 0 / 0 | 80 | 0.9973 | 79.7814 | Earth 100% | 31,912.5495 |
| collector / structure | Deployable battens (CFRP) | 0 / 0 | 24 | 0.5953 | 14.2861 | Earth 100% | 5,714.4314 |
| collector / structure | Keyed sleeve and captive pin (Ti) | 0 / 0 | 80 | 0.088 | 7.04 | Earth 100% | 2,816 |
| collector / structure | Perimeter tension cable (steel) | 0 / 0 | 8 | 1.3784 | 11.027 | Earth 100% | 4,410.7961 |
| collector / structure | Cross ties (CFRP) | 0 / 0 | 24 | 0.032 | 0.768 | Earth 100% | 307.2 |
| collector / structure | Spring takeup and load cell (board) | 0 / 0 | 16 | 0.35 | 5.6 | Earth 100% | 2,240 |
| collector / structure | Wing root gimbal and bearing (Al) | 0 / 0 | 4 | 5.5 | 22 | Earth 100% | 8,800 |
| collector / structure | Cant motor encoder and fail-feather spring (magnet) | 0 / 0 | 4 | 2.4 | 9.6 | Earth 100% | 3,840 |
| collector / structure | Deployment drums brakes and ratchets (Al) | 0 / 0 | 8 | 1.8 | 14.4 | Earth 100% | 5,760 |
| collector / structure | Hub yoke and panel frames (Al) | 0 / 0 | 1 | 34 | 34 | Earth 100% | 13,600 |
| collector / repair | Grapple sockets and mating guides (Ti) | 0 / 0 | 8 | 0.46 | 3.68 | Earth 100% | 1,472 |
| collector / repair | Cassette edge jumper plug (board) | 0 / 0 | 100 | 0.037 | 3.7 | Earth 100% | 1,480 |
| collector / repair | Tether points guide saddles fasteners (steel) | 0 / 0 | 400 | 0.018 | 7.2 | Earth 100% | 2,880 |
| collector / generator PMAD | Wing quadrant MPPT power stages (board) | 0 / 0 | 20 | 2.5 | 50 | Earth 100% | 20,000 |
| collector / generator PMAD | MPPT cold spreaders (Al) | 0 / 0 | 20 | 2.376 | 47.52 | Earth 100% | 19,008 |
| collector / generator PMAD | MPPT radiating fins (Al) | 0 / 0 | 40 | 1.89 | 75.6 | Earth 100% | 30,240 |
| collector / generator PMAD | MPPT laminated graphite spreader (graphite) | 0 / 0 | 40 | 1.6 | 64 | Earth 100% | 25,600 |
| collector / generator PMAD | Local cassette tap pair (Al) | 0 / 0 | 100 | 0.1512 | 15.12 | Earth 100% | 6,048 |
| collector / generator PMAD | Wing HV trunk pair (Al) | 0 / 0 | 4 | 4.293 | 17.172 | Earth 100% | 6,868.8 |
| collector / generator PMAD | Trunk and tap insulation (PI) | 0 / 0 | 1 | 8.5 | 8.5 | Earth 100% | 3,400 |
| collector / generator PMAD | 1 kV rail isolators and bus bars (board) | 0 / 0 | 6 | 1.55 | 9.3 | Earth 100% | 3,720 |
| collector / flight services | Flight and power supervision computer (board) | 0 / 0 | 3 | 0.95 | 2.85 | Earth 100% | 1,140 |
| collector / flight services | Star tracker and baffle (board) | 0 / 0 | 2 | 0.85 | 1.7 | Earth 100% | 680 |
| collector / flight services | Sun head (board) | 0 / 0 | 8 | 0.038 | 0.304 | Earth 100% | 121.6 |
| collector / flight services | IMU and holdover clock (board) | 0 / 0 | 2 | 0.29 | 0.58 | Earth 100% | 232 |
| collector / flight services | Crosslink transceiver with shutter (board) | 0 / 0 | 2 | 1.4 | 2.8 | Earth 100% | 1,120 |
| collector / flight services | Wheel motor and rotor (magnet) | 0 / 0 | 4 | 1.65 | 6.6 | Earth 100% | 2,640 |
| collector / flight services | Variable reflectance trim patches (PI) | 0 / 0 | 16 | 0.081 | 1.296 | Earth 100% | 518.4 |
| collector / flight services | Battery modules (LiFePO4) | 0 / 0 | 4 | 19 | 76 | Earth 100% | 30,400 |
| collector / flight services | Isolated battery boost and 48 V rails (board) | 0 / 0 | 2 | 1.8 | 3.6 | Earth 100% | 1,440 |
| collector / flight services | Electric propulsion head and processing unit (board) | 0 / 0 | 4 | 2.2 | 8.8 | Earth 100% | 3,520 |
| collector / flight services | Dual xenon bottles (Ti) | 0 / 0 | 2 | 4.6 | 9.2 | Earth 100% | 3,680 |
| collector / flight services | Tank fill usable plus trapped heel (Xe) | 0 / 0 | 2 | 17.5 | 35 | Earth 100% | unpriced |
| collector / flight services | Regulator valves filters and sensors (steel) | 0 / 0 | 2 | 0.76 | 1.52 | Earth 100% | 608 |
| collector / flight services | Tank to thruster capillaries (steel) | 0 / 0 | 4 | 0.0723 | 0.2891 | Earth 100% | 115.6347 |
| collector / flight services | 48 V battery to PPU feeder pairs (Cu) | 0 / 0 | 4 | 0.2148 | 0.8592 | Earth 100% | 343.68 |
| collector / flight services | Local harness telemetry and heater straps (cable) | 0 / 0 | 8 | 0.27 | 2.16 | Earth 100% | 864 |
| collector / flight services | Bus thermal shield and emitter (Al) | 0 / 0 | 2 | 7 | 14 | Earth 100% | 5,600 |

### log_host


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| architecture / ARCH_host_parts | replaceable compute card (Si packages, Cu planes, polyimide PCB) | 0 / 0 | 96 | 0.64 | 61.44 | Earth 100% | 24,576 |
| architecture / ARCH_host_parts | spot shield and vault (Al 6061) | 0 / 0 | 24 | 4.25 | 102 | Earth 100% | 40,800 |
| architecture / ARCH_host_parts | card spreader and interface (Cu vapor spreader, graphite and TIM) | 0 / 0 | 96 | 0.48 | 46.08 | Earth 100% | 18,432 |
| architecture / ARCH_host_parts | radiator face sheets (Al with white ceramic finish) | 0 / 0 | 48 | 4.32 | 207.36 | Earth 100% | 82,944 |
| architecture / ARCH_host_parts | radiator core (Al foil honeycomb, 30 kg/m³ apparent) | 0 / 0 | 24 | 2.88 | 69.12 | Earth 100% | 27,648 |
| architecture / ARCH_host_parts | radiator coated finish (white ceramic/polymer) | 0 / 0 | 24 | 0.64 | 15.36 | Earth 100% | 6,144 |
| architecture / ARCH_host_parts | radiator transport pipe (Al envelope, sintered wick, ammonia) | 0 / 0 | 192 | 0.41 | 78.72 | Earth 100% | 31,488 |
| architecture / ARCH_host_parts | isolating card converter (SiC, Cu, AlN, Al) | 0 / 0 | 24 | 0.84 | 20.16 | Earth 100% | 8,064 |
| architecture / ARCH_host_parts | bay fuse and branch harness (Cu, ceramic, polyimide) | 0 / 0 | 24 | 0.78 | 18.72 | Earth 100% | 7,488 |
| architecture / ARCH_host_parts | hinge latch and flexible jumper (Al, Ti, Cu braid) | 0 / 0 | 24 | 1.8 | 43.2 | Earth 100% | 17,280 |
| architecture / ARCH_host_parts | ladder panel deployment spines (CFRP and Al splice nodes) | 0 / 0 | 4 | 12.6 | 50.4 | Earth 100% | 20,160 |
| architecture / ARCH_host_parts | bus to rack insulating standoff (CFRP, ceramic and Al) | 0 / 0 | 2 | 4.2 | 8.4 | Earth 100% | 3,360 |
| architecture / ARCH_host_parts | root feeder and connectors (Cu, polyimide, Al) | 0 / 0 | 2 | 1.82 | 3.64 | Earth 100% | 1,456 |
| architecture / ARCH_host_parts | root breaker and metering (SiC, Cu, ceramic) | 0 / 0 | 2 | 2.7 | 5.4 | Earth 100% | 2,160 |
| architecture / ARCH_host_parts | network switch and optical data port (Si, glass, Al, Cu) | 0 / 0 | 2 | 5.2 | 10.4 | Earth 100% | 4,160 |
| architecture / ARCH_host_parts | data and timing harness (silica, polyimide, Cu) | 0 / 0 | 1 | 6.4 | 6.4 | Earth 100% | 2,560 |
| architecture / ARCH_host_parts | panel root drive and angle encoder (steel, Al, magnets, Si) | 0 / 0 | 2 | 5.4 | 10.8 | Earth 100% | 4,320 |
| architecture / ARCH_host_parts | standby restart battery (Li-ion, Al enclosure) | 0 / 0 | 2 | 6 | 12 | Earth 100% | 4,800 |

### log_pack


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collector / returnable stowage | Rack longeron (Al) | 0 / 0 | 12 | 6.2791 | 75.3494 | Earth 100% | 30,139.776 |
| collector / returnable stowage | Rack transverse tie (Al) | 0 / 0 | 30 | 1.579 | 47.3688 | Earth 100% | 18,947.52 |
| collector / returnable stowage | Pallet base honeycomb (Al) | 0 / 0 | 3 | 15.606 | 46.818 | Earth 100% | 18,727.2 |
| collector / returnable stowage | Face-supported folded cassette tray (Al) | 0 / 0 | 100 | 0.6 | 60 | Earth 100% | 24,000 |
| collector / returnable stowage | Interleaf sheets (PI) | 0 / 0 | 1,600 | 0.0166 | 26.625 | Earth 100% | 10,650 |
| collector / returnable stowage | Bumper separator for faceplates (epoxy) | 0 / 0 | 156 | 0.115 | 17.94 | Earth 100% | 7,176 |
| collector / returnable stowage | Captive dual-shear restraint pins (Ti) | 0 / 0 | 24 | 0.108 | 2.592 | Earth 100% | 1,036.8 |
| collector / returnable stowage | Base clevis and webbing anchors (Ti) | 0 / 0 | 24 | 0.48 | 11.52 | Earth 100% | 4,608 |
| collector / returnable stowage | Dry dust cover and grounding foil (PI) | 0 / 0 | 3 | 3.8 | 11.4 | Earth 100% | 4,560 |
| collector / returnable stowage | Tray clamps instrumentation and safing straps (board) | 0 / 0 | 12 | 0.82 | 9.84 | Earth 100% | 3,936 |

### log_service


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / paired_load_service | exchange manipulator and tool dock (Al, motors, steel couplers) | 0 / 0 | 1 | 70 | 70 | Earth 100% | 28,000 |
| logistics / paired_load_service | spares locker and fasteners (Al honeycomb) | 0 / 0 | 1 | 32 | 32 | Earth 100% | 12,800 |
| logistics / paired_load_service | mate spine and isolation bracket (CFRP/Al) | 0 / 0 | 1 | 42 | 42 | Earth 100% | 16,800 |
| logistics / paired_load_service | service radio and tracking (Al, silica, Si) | 0 / 0 | 2 | 9 | 18 | Earth 100% | 7,200 |

### flight_spares_near


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collector / spares / flight services | Flight and power supervision computer (board) | 0 / 0 | 3 | 0.95 | 2.85 | Earth 100% | 1,140 |
| collector / spares / flight services | IMU and holdover clock (board) | 0 / 0 | 2 | 0.29 | 0.58 | Earth 100% | 232 |
| collector / spares / flight services | Variable reflectance trim patches (PI) | 0 / 0 | 16 | 0.081 | 1.296 | Earth 100% | 518.4 |
| collector / spares / flight services | Battery modules (LiFePO4) | 0 / 0 | 4 | 19 | 76 | Earth 100% | 30,400 |
| collector / spares / flight services | Isolated battery boost and 48 V rails (board) | 0 / 0 | 2 | 1.8 | 3.6 | Earth 100% | 1,440 |
| collector / spares / flight services | Local harness telemetry and heater straps (cable) | 0 / 0 | 8 | 0.27 | 2.16 | Earth 100% | 864 |
| architecture / spares / ARCH_host_parts | replaceable compute card (Si packages, Cu planes, polyimide PCB) | 0 / 0 | 96 | 0.64 | 61.44 | Earth 100% | 24,576 |
| architecture / spares / ARCH_host_parts | network switch and optical data port (Si, glass, Al, Cu) | 0 / 0 | 2 | 5.2 | 10.4 | Earth 100% | 4,160 |
| architecture / spares / ARCH_host_parts | standby restart battery (Li-ion, Al enclosure) | 0 / 0 | 2 | 6 | 12 | Earth 100% | 4,800 |
| logistics / service spares | eclipse battery replacement (flight battery and control) | 0 / 0 | 3 | 36 | 108 | Earth 100% | 43,200 |

### near_extra_xenon


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / near flight | xenon (xenon) | 0 / 0 | 1 | 47.7506 | 47.7506 | Earth 100% | unpriced |

### flight_support_near


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / near flight | reboost head, tank shell and processor (bought propulsion kit) | 0 / 0 | 1 | 78 | 78 | Earth 100% | 31,200 |
| logistics / near flight | eclipse battery (flight battery and control) | 0 / 0 | 1 | 36 | 36 | Earth 100% | 14,400 |

### log_inner_gen


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collector / PV cassette | Diced active cells (silicon) | 0 / 0 | 160,000 | 0.00050328 | 80.5248 | Earth 100% | 32,209.92 |
| collector / PV cassette | Segmented cover slips (glass) | 0 / 0 | 160,000 | 0.00045582 | 72.9316 | Earth 100% | 29,172.64 |
| collector / PV cassette | Blanket carrier (PI) | 0 / 0 | 100 | 0.2219 | 22.1875 | Earth 100% | 8,875 |
| collector / PV cassette | Cell bond pads (epoxy) | 0 / 0 | 160,000 | 8.28e-05 | 13.248 | Earth 100% | 5,299.2 |
| collector / PV cassette | Rear dielectric emitter (coating) | 0 / 0 | 100 | 0.1163 | 11.625 | Earth 100% | 4,650 |
| collector / PV cassette | Serpentine traces (Cu) | 0 / 0 | 320,000 | 5.5848e-05 | 17.8714 | Earth 100% | 7,148.544 |
| collector / PV cassette | Bypass dies with bonds (board) | 0 / 0 | 80,000 | 4.5e-05 | 3.6 | Earth 100% | 1,440 |
| collector / PV cassette | String blocking and fuse (board) | 0 / 0 | 500 | 0.0009 | 0.45 | Earth 100% | 180 |
| collector / PV cassette | Cassette strain relief and latch (Ti) | 0 / 0 | 100 | 0.095 | 9.5 | Earth 100% | 3,800 |
| collector / PV cassette | Fold hinge tapes (PI) | 0 / 0 | 800 | 0.0032 | 2.56 | Earth 100% | 1,024 |
| collector / structure | Wing longitudinal tube segments (CFRP) | 0 / 0 | 80 | 0.9973 | 79.7814 | Earth 100% | 31,912.5495 |
| collector / structure | Deployable battens (CFRP) | 0 / 0 | 24 | 0.5953 | 14.2861 | Earth 100% | 5,714.4314 |
| collector / structure | Keyed sleeve and captive pin (Ti) | 0 / 0 | 80 | 0.088 | 7.04 | Earth 100% | 2,816 |
| collector / structure | Perimeter tension cable (steel) | 0 / 0 | 8 | 1.3784 | 11.027 | Earth 100% | 4,410.7961 |
| collector / structure | Cross ties (CFRP) | 0 / 0 | 24 | 0.032 | 0.768 | Earth 100% | 307.2 |
| collector / structure | Spring takeup and load cell (board) | 0 / 0 | 16 | 0.35 | 5.6 | Earth 100% | 2,240 |
| collector / structure | Wing root gimbal and bearing (Al) | 0 / 0 | 4 | 5.5 | 22 | Earth 100% | 8,800 |
| collector / structure | Cant motor encoder and fail-feather spring (magnet) | 0 / 0 | 4 | 2.4 | 9.6 | Earth 100% | 3,840 |
| collector / structure | Deployment drums brakes and ratchets (Al) | 0 / 0 | 8 | 1.8 | 14.4 | Earth 100% | 5,760 |
| collector / structure | Hub yoke and panel frames (Al) | 0 / 0 | 1 | 34 | 34 | Earth 100% | 13,600 |
| collector / repair | Grapple sockets and mating guides (Ti) | 0 / 0 | 8 | 0.46 | 3.68 | Earth 100% | 1,472 |
| collector / repair | Cassette edge jumper plug (board) | 0 / 0 | 100 | 0.037 | 3.7 | Earth 100% | 1,480 |
| collector / repair | Tether points guide saddles fasteners (steel) | 0 / 0 | 400 | 0.018 | 7.2 | Earth 100% | 2,880 |
| collector / generator PMAD | Wing quadrant MPPT power stages (board) | 0 / 0 | 20 | 2.5 | 50 | Earth 100% | 20,000 |
| collector / generator PMAD | MPPT cold spreaders (Al) | 0 / 0 | 20 | 2.376 | 47.52 | Earth 100% | 19,008 |
| collector / generator PMAD | MPPT radiating fins (Al) | 0 / 0 | 40 | 1.89 | 75.6 | Earth 100% | 30,240 |
| collector / generator PMAD | MPPT laminated graphite spreader (graphite) | 0 / 0 | 40 | 1.6 | 64 | Earth 100% | 25,600 |
| collector / generator PMAD | Local cassette tap pair (Al) | 0 / 0 | 100 | 0.1512 | 15.12 | Earth 100% | 6,048 |
| collector / generator PMAD | Wing HV trunk pair (Al) | 0 / 0 | 4 | 4.293 | 17.172 | Earth 100% | 6,868.8 |
| collector / generator PMAD | Trunk and tap insulation (PI) | 0 / 0 | 1 | 8.5 | 8.5 | Earth 100% | 3,400 |
| collector / generator PMAD | 1 kV rail isolators and bus bars (board) | 0 / 0 | 6 | 1.55 | 9.3 | Earth 100% | 3,720 |
| collector / flight services | Flight and power supervision computer (board) | 0 / 0 | 3 | 0.95 | 2.85 | Earth 100% | 1,140 |
| collector / flight services | Star tracker and baffle (board) | 0 / 0 | 2 | 0.85 | 1.7 | Earth 100% | 680 |
| collector / flight services | Sun head (board) | 0 / 0 | 8 | 0.038 | 0.304 | Earth 100% | 121.6 |
| collector / flight services | IMU and holdover clock (board) | 0 / 0 | 2 | 0.29 | 0.58 | Earth 100% | 232 |
| collector / flight services | Crosslink transceiver with shutter (board) | 0 / 0 | 2 | 1.4 | 2.8 | Earth 100% | 1,120 |
| collector / flight services | Wheel motor and rotor (magnet) | 0 / 0 | 4 | 1.65 | 6.6 | Earth 100% | 2,640 |
| collector / flight services | Variable reflectance trim patches (PI) | 0 / 0 | 16 | 0.081 | 1.296 | Earth 100% | 518.4 |
| collector / flight services | Battery modules (LiFePO4) | 0 / 0 | 4 | 19 | 76 | Earth 100% | 30,400 |
| collector / flight services | Isolated battery boost and 48 V rails (board) | 0 / 0 | 2 | 1.8 | 3.6 | Earth 100% | 1,440 |
| collector / flight services | Electric propulsion head and processing unit (board) | 0 / 0 | 4 | 2.2 | 8.8 | Earth 100% | 3,520 |
| collector / flight services | Dual xenon bottles (Ti) | 0 / 0 | 2 | 4.6 | 9.2 | Earth 100% | 3,680 |
| collector / flight services | Tank fill usable plus trapped heel (Xe) | 0 / 0 | 2 | 17.5 | 35 | Earth 100% | unpriced |
| collector / flight services | Regulator valves filters and sensors (steel) | 0 / 0 | 2 | 0.76 | 1.52 | Earth 100% | 608 |
| collector / flight services | Tank to thruster capillaries (steel) | 0 / 0 | 4 | 0.0723 | 0.2891 | Earth 100% | 115.6347 |
| collector / flight services | 48 V battery to PPU feeder pairs (Cu) | 0 / 0 | 4 | 0.2148 | 0.8592 | Earth 100% | 343.68 |
| collector / flight services | Local harness telemetry and heater straps (cable) | 0 / 0 | 8 | 0.27 | 2.16 | Earth 100% | 864 |
| collector / flight services | Bus thermal shield and emitter (Al) | 0 / 0 | 2 | 7 | 14 | Earth 100% | 5,600 |

### flight_spares_inner


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collector / spares / flight services | Flight and power supervision computer (board) | 0 / 0 | 3 | 0.95 | 2.85 | Earth 100% | 1,140 |
| collector / spares / flight services | IMU and holdover clock (board) | 0 / 0 | 2 | 0.29 | 0.58 | Earth 100% | 232 |
| collector / spares / flight services | Variable reflectance trim patches (PI) | 0 / 0 | 16 | 0.081 | 1.296 | Earth 100% | 518.4 |
| collector / spares / flight services | Battery modules (LiFePO4) | 0 / 0 | 4 | 19 | 76 | Earth 100% | 30,400 |
| collector / spares / flight services | Isolated battery boost and 48 V rails (board) | 0 / 0 | 2 | 1.8 | 3.6 | Earth 100% | 1,440 |
| collector / spares / flight services | Local harness telemetry and heater straps (cable) | 0 / 0 | 8 | 0.27 | 2.16 | Earth 100% | 864 |
| architecture / spares / ARCH_host_parts | replaceable compute card (Si packages, Cu planes, polyimide PCB) | 0 / 0 | 96 | 0.64 | 61.44 | Earth 100% | 24,576 |
| architecture / spares / ARCH_host_parts | network switch and optical data port (Si, glass, Al, Cu) | 0 / 0 | 2 | 5.2 | 10.4 | Earth 100% | 4,160 |
| architecture / spares / ARCH_host_parts | standby restart battery (Li-ion, Al enclosure) | 0 / 0 | 2 | 6 | 12 | Earth 100% | 4,800 |

### log_electric_pod


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / SEP_module | gridded ion assembly (Mo grids, Ti gimbal, ceramic insulators) | 0 / 0 | 15 | 14 | 210 | Earth 100% | 84,000 |
| logistics / SEP_module | power processor and isolator (SiC, Al cold plate, Cu) | 0 / 0 | 15 | 10 | 150 | Earth 100% | 60,000 |
| logistics / SEP_module | Xe pressure sphere (Ti liner/carbon overwrap) | 0 / 0 | 5 | 38 | 190 | Earth 100% | 76,000 |
| logistics / SEP_module | gas regulator and plumbing (Ti, stainless) | 0 / 0 | 2 | 12 | 24 | Earth 100% | 9,600 |
| logistics / SEP_module | pod truss and harness (Al, Cu) | 0 / 0 | 1 | 63 | 63 | Earth 100% | 25,200 |
| logistics / SEP_module | radiator leaf and loop (Al heat pipe, optical solar reflector) | 0 / 0 | 6 | 13 | 78 | Earth 100% | 31,200 |
| logistics / SEP_module | radiator root pump and hinge (Al, steel, motor) | 0 / 0 | 2 | 13 | 26 | Earth 100% | 10,400 |

### inner_extra_xenon


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / inner flight | xenon (xenon) | 0 / 0 | 1 | 1,014.835 | 1,014.835 | Earth 100% | unpriced |

### optional_mercury_export_surface


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / optional surface terminal | pad shell / leveling supports (terminal equipment, composition unpublished) | 0 / 0 | 1 | 5,200 | 5,200 | Earth 100% | 2,080,000 |
| logistics / optional surface terminal | mobile clean crane (terminal equipment, composition unpublished) | 0 / 0 | 1 | 2,400 | 2,400 | Earth 100% | 960,000 |
| logistics / optional surface terminal | two transfer skids (terminal equipment, composition unpublished) | 0 / 0 | 1 | 1,800 | 1,800 | Earth 100% | 720,000 |
| logistics / optional surface terminal | filtered oxygen conditioner (terminal equipment, composition unpublished) | 0 / 0 | 1 | 1,600 | 1,600 | Earth 100% | 640,000 |
| logistics / optional surface terminal | two hydrogen coldheads and dewar (terminal equipment, composition unpublished) | 0 / 0 | 1 | 2,400 | 2,400 | Earth 100% | 960,000 |
| logistics / optional surface terminal | sunshade, PV and converter (terminal equipment, composition unpublished) | 0 / 0 | 1 | 2,200 | 2,200 | Earth 100% | 880,000 |
| logistics / optional surface terminal | navigation transponder (terminal equipment, composition unpublished) | 0 / 0 | 1 | 400 | 400 | Earth 100% | 160,000 |
| logistics / optional surface terminal | inspection and repair goods (terminal equipment, composition unpublished) | 0 / 0 | 1 | 800 | 800 | Earth 100% | 320,000 |

### optional_mercury_export_orbit


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / optional orbit terminal | alignment and tug node (terminal equipment, composition unpublished) | 0 / 0 | 1 | 1,100 | 1,100 | Earth 100% | 440,000 |
| logistics / optional orbit terminal | two capture arms and tools (terminal equipment, composition unpublished) | 0 / 0 | 1 | 900 | 900 | Earth 100% | 360,000 |
| logistics / optional orbit terminal | pressure test cart (terminal equipment, composition unpublished) | 0 / 0 | 1 | 700 | 700 | Earth 100% | 280,000 |
| logistics / optional orbit terminal | power, link and heat sink (terminal equipment, composition unpublished) | 0 / 0 | 1 | 1,300 | 1,300 | Earth 100% | 520,000 |

### optional_mercury_exporter


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / optional_mercury_exporter | tank_pair (Al–Li tank shells, baffles and insulation) | 0 / 0 | 2 | 720 | 1,440 | Earth 100% | 576,000 |
| logistics / optional_mercury_exporter | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 2 | 120 | 240 | Earth 100% | 96,000 |
| logistics / optional_mercury_exporter | pod_truss (CFRP and Al) | 0 / 0 | 2 | 180 | 360 | Earth 100% | 144,000 |
| logistics / optional_mercury_exporter | engine (purchased engine assembly) | 0 / 0 | 1 | 520 | 520 | Earth 100% | 208,000 |
| logistics / optional_mercury_exporter | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / optional_mercury_exporter | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / optional_mercury_exporter | hydrogen (hydrogen) | 0 / 0 | 1 | 2,444.9508 | 2,444.9508 | Earth 100% | 488,990.1652 |
| logistics / optional_mercury_exporter | oxygen (oxygen) | 0 / 0 | 1 | 14,669.705 | 14,669.705 | Earth 100% | 29,339.4099 |

### optional_orbit_terminal_launcher


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / optional_orbit_terminal_launcher | tank_pair (Al–Li tank shells, baffles and insulation) | 0 / 0 | 1 | 720 | 720 | Earth 100% | 288,000 |
| logistics / optional_orbit_terminal_launcher | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 1 | 120 | 120 | Earth 100% | 48,000 |
| logistics / optional_orbit_terminal_launcher | pod_truss (CFRP and Al) | 0 / 0 | 1 | 180 | 180 | Earth 100% | 72,000 |
| logistics / optional_orbit_terminal_launcher | engine (purchased engine assembly) | 0 / 0 | 1 | 520 | 520 | Earth 100% | 208,000 |
| logistics / optional_orbit_terminal_launcher | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / optional_orbit_terminal_launcher | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / optional_orbit_terminal_launcher | hydrogen (hydrogen) | 0 / 0 | 1 | 1,095.7325 | 1,095.7325 | Earth 100% | 219,146.5089 |
| logistics / optional_orbit_terminal_launcher | oxygen (oxygen) | 0 / 0 | 1 | 6,574.3953 | 6,574.3953 | Earth 100% | 13,148.7905 |

### lunar_origin_freight_hardware


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / lunar_ascent_to_common_orbit | tank_pair (Al–Li tank shells, baffles and insulation) | 0 / 0 | 4 | 720 | 2,880 | Earth 100% | 1,152,000 |
| logistics / lunar_ascent_to_common_orbit | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 4 | 120 | 480 | Earth 100% | 192,000 |
| logistics / lunar_ascent_to_common_orbit | pod_truss (CFRP and Al) | 0 / 0 | 4 | 180 | 720 | Earth 100% | 288,000 |
| logistics / lunar_ascent_to_common_orbit | engine (purchased engine assembly) | 0 / 0 | 2 | 520 | 1,040 | Earth 100% | 416,000 |
| logistics / lunar_ascent_to_common_orbit | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / lunar_ascent_to_common_orbit | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / lunar_ascent_to_common_orbit | hydrogen (hydrogen) | 0 / 0 | 1 | 5,474.203 | 5,474.203 | Moon 100% | 1,094,840.5966 |
| logistics / lunar_ascent_to_common_orbit | oxygen (oxygen) | 0 / 0 | 1 | 32,845.2179 | 32,845.2179 | Moon 100% | 65,690.4358 |
| logistics / lunar_return_to_common_LEO | tank_pair (Al–Li tank shells, baffles and insulation) | 0 / 0 | 2 | 720 | 1,440 | Earth 100% | 576,000 |
| logistics / lunar_return_to_common_LEO | valves_and_feeds (valves, feed lines and pressurization hardware) | 0 / 0 | 2 | 120 | 240 | Earth 100% | 96,000 |
| logistics / lunar_return_to_common_LEO | pod_truss (CFRP and Al) | 0 / 0 | 2 | 180 | 360 | Earth 100% | 144,000 |
| logistics / lunar_return_to_common_LEO | engine (purchased engine assembly) | 0 / 0 | 1 | 520 | 520 | Earth 100% | 208,000 |
| logistics / lunar_return_to_common_LEO | avionics_power_and_thermal (avionics, power and thermal control) | 0 / 0 | 1 | 420 | 420 | Earth 100% | 168,000 |
| logistics / lunar_return_to_common_LEO | separation_ring (structural ring and separation fittings) | 0 / 0 | 1 | 220 | 220 | Earth 100% | 88,000 |
| logistics / lunar_return_to_common_LEO | hydrogen (hydrogen) | 0 / 0 | 1 | 2,913.8487 | 2,913.8487 | Moon 100% | 582,769.7477 |
| logistics / lunar_return_to_common_LEO | oxygen (oxygen) | 0 / 0 | 1 | 17,483.0924 | 17,483.0924 | Moon 100% | 34,966.1849 |

### lunar_unassigned_freight_capacity


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / unallocated payload budget | pilot growth allowance (unassigned cargo capacity) | 0 / 0 | 1 | 1,623 | 1,623 | Earth 100% | 649,200 |
| moon / unallocated payload budget | expansion allowance (unassigned cargo capacity) | 0 / 0 | 1 | 72,000 | 72,000 | Earth 100% | 28,800,000 |

### industrial_current_grade


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collector / PV cassette | Diced active cells (silicon) | 0 / 0 | 160,000 | 0.00050328 | 80.5248 | Earth 100% | 32,209.92 |
| collector / PV cassette | Segmented cover slips (glass) | 0 / 0 | 160,000 | 0.00045582 | 72.9316 | Mercury 100% | 27,514.2671 |
| collector / PV cassette | Blanket carrier (PI) | 0 / 0 | 100 | 0.2219 | 22.1875 | Earth 100% | 8,875 |
| collector / PV cassette | Cell bond pads (epoxy) | 0 / 0 | 160,000 | 8.28e-05 | 13.248 | Earth 100% | 5,299.2 |
| collector / PV cassette | Rear dielectric emitter (coating) | 0 / 0 | 100 | 0.1163 | 11.625 | Earth 100% | 4,650 |
| collector / PV cassette | Serpentine traces (Cu) | 0 / 0 | 320,000 | 5.5848e-05 | 17.8714 | Earth 100% | 7,148.544 |
| collector / PV cassette | Bypass dies with bonds (board) | 0 / 0 | 80,000 | 4.5e-05 | 3.6 | Earth 100% | 1,440 |
| collector / PV cassette | String blocking and fuse (board) | 0 / 0 | 500 | 0.0009 | 0.45 | Earth 100% | 180 |
| collector / PV cassette | Cassette strain relief and latch (Ti) | 0 / 0 | 100 | 0.095 | 9.5 | Earth 100% | 3,800 |
| collector / PV cassette | Fold hinge tapes (PI) | 0 / 0 | 800 | 0.0032 | 2.56 | Earth 100% | 1,024 |
| collector / structure | Wing longitudinal tube segments (CFRP) | 0 / 0 | 80 | 0.9973 | 79.7814 | Earth 100% | 31,912.5495 |
| collector / structure | Deployable battens (CFRP) | 0 / 0 | 24 | 0.5953 | 14.2861 | Earth 100% | 5,714.4314 |
| collector / structure | Keyed sleeve and captive pin (Ti) | 0 / 0 | 80 | 0.088 | 7.04 | Earth 100% | 2,816 |
| collector / structure | Perimeter tension cable (steel) | 0 / 0 | 8 | 1.3784 | 11.027 | Earth 100% | 4,410.7961 |
| collector / structure | Cross ties (CFRP) | 0 / 0 | 24 | 0.032 | 0.768 | Earth 100% | 307.2 |
| collector / structure | Spring takeup and load cell (board) | 0 / 0 | 16 | 0.35 | 5.6 | Earth 100% | 2,240 |
| collector / structure | Wing root gimbal and bearing (Al) | 0 / 0 | 4 | 5.5 | 22 | Mercury 95%, Earth 5% | 8,324.7603 |
| collector / structure | Cant motor encoder and fail-feather spring (magnet) | 0 / 0 | 4 | 2.4 | 9.6 | Earth 100% | 3,840 |
| collector / structure | Deployment drums brakes and ratchets (Al) | 0 / 0 | 8 | 1.8 | 14.4 | Mercury 80%, Earth 20% | 5,498.0497 |
| collector / structure | Hub yoke and panel frames (Al) | 0 / 0 | 1 | 34 | 34 | Mercury 96%, Earth 4% | 12,857.8074 |
| collector / repair | Grapple sockets and mating guides (Ti) | 0 / 0 | 8 | 0.46 | 3.68 | Earth 100% | 1,472 |
| collector / repair | Cassette edge jumper plug (board) | 0 / 0 | 100 | 0.037 | 3.7 | Earth 100% | 1,480 |
| collector / repair | Tether points guide saddles fasteners (steel) | 0 / 0 | 400 | 0.018 | 7.2 | Earth 100% | 2,880 |
| collector / generator PMAD | Wing quadrant MPPT power stages (board) | 0 / 0 | 20 | 2.5 | 50 | Earth 100% | 20,000 |
| collector / generator PMAD | MPPT cold spreaders (Al) | 0 / 0 | 20 | 2.376 | 47.52 | Mercury 100% | 17,927.4549 |
| collector / generator PMAD | MPPT radiating fins (Al) | 0 / 0 | 40 | 1.89 | 75.6 | Mercury 100% | 28,520.951 |
| collector / generator PMAD | MPPT laminated graphite spreader (graphite) | 0 / 0 | 40 | 1.6 | 64 | Earth 100% | 25,600 |
| collector / generator PMAD | Local cassette tap pair (Al) | 0 / 0 | 100 | 0.1512 | 15.12 | Mercury 100% | 5,704.1902 |
| collector / generator PMAD | Wing HV trunk pair (Al) | 0 / 0 | 4 | 4.293 | 17.172 | Mercury 100% | 6,478.3303 |
| collector / generator PMAD | Trunk and tap insulation (PI) | 0 / 0 | 1 | 8.5 | 8.5 | Earth 100% | 3,400 |
| collector / generator PMAD | 1 kV rail isolators and bus bars (board) | 0 / 0 | 6 | 1.55 | 9.3 | Earth 100% | 3,720 |
| collector / flight services | Flight and power supervision computer (board) | 0 / 0 | 3 | 0.95 | 2.85 | Earth 100% | 1,140 |
| collector / flight services | Star tracker and baffle (board) | 0 / 0 | 2 | 0.85 | 1.7 | Earth 100% | 680 |
| collector / flight services | Sun head (board) | 0 / 0 | 8 | 0.038 | 0.304 | Earth 100% | 121.6 |
| collector / flight services | IMU and holdover clock (board) | 0 / 0 | 2 | 0.29 | 0.58 | Earth 100% | 232 |
| collector / flight services | Crosslink transceiver with shutter (board) | 0 / 0 | 2 | 1.4 | 2.8 | Earth 100% | 1,120 |
| collector / flight services | Wheel motor and rotor (magnet) | 0 / 0 | 4 | 1.65 | 6.6 | Earth 100% | 2,640 |
| collector / flight services | Variable reflectance trim patches (PI) | 0 / 0 | 16 | 0.081 | 1.296 | Earth 100% | 518.4 |
| collector / flight services | Battery modules (LiFePO4) | 0 / 0 | 4 | 5 | 20 | Earth 100% | 8,000 |
| collector / flight services | Isolated battery boost and 48 V rails (board) | 0 / 0 | 2 | 1.8 | 3.6 | Earth 100% | 1,440 |
| collector / flight services | Local harness telemetry and heater straps (cable) | 0 / 0 | 8 | 0.27 | 2.16 | Earth 100% | 864 |
| collector / flight services | Bus thermal shield and emitter (Al) | 0 / 0 | 2 | 7 | 14 | Mercury 85%, Earth 15% | 5,329.409 |
| collector / photon control | Vane reflective foil (Al) | 0 / 0 | 8 | 0.2916 | 2.3328 | Mercury 100% | 880.0751 |
| collector / photon control | Vane rear oxide emitter and optical overcoat (film_finish) | 0 / 0 | 8 | 0.1318 | 1.0541 | Earth 100% | 421.632 |
| collector / photon control | Vane edge rails (Al) | 0 / 0 | 32 | 0.1504 | 4.8125 | Mercury 100% | 1,815.5765 |
| collector / photon control | Vane radial battens (Al) | 0 / 0 | 32 | 0.0985 | 3.152 | Mercury 100% | 1,189.1156 |
| collector / photon control | Vane outrigger and telescoping sleeve (Al) | 0 / 0 | 8 | 1.68 | 13.44 | Mercury 95%, Earth 5% | 5,085.6717 |
| collector / photon control | Vane root azimuth and elevation set (magnet) | 0 / 0 | 8 | 1.25 | 10 | Earth 100% | 4,000 |
| collector / photon control | Vane tip driver and sun-angle resolver (board) | 0 / 0 | 8 | 0.2 | 1.6 | Earth 100% | 640 |
| collector / photon control | Vane feed and telemetry loom (cable) | 0 / 0 | 8 | 0.27 | 2.16 | Earth 100% | 864 |
| collector / photon control | Vane folding latches and cleats (steel) | 0 / 0 | 8 | 0.21 | 1.68 | Earth 100% | 672 |
| collector / metal propulsion | Mg propulsion head (Hall) | 0 / 0 | 2 | 4.5 | 9 | Earth 100% | 3,600 |
| collector / metal propulsion | Dry electron emitter insert (emitter) | 0 / 0 | 8 | 0.074 | 0.592 | Earth 100% | 236.8 |
| collector / metal propulsion | Solid feed cartridge housing (cartridge) | 0 / 0 | 2 | 2.6 | 5.2 | Earth 100% | 2,080 |
| collector / metal propulsion | Magnesium feedstock (Mg) | 0 / 0 | 2 | 30 | 60 | Earth 100% | 24,000 |
| collector / metal propulsion | Heater shutter and feed drive (board) | 0 / 0 | 2 | 1.15 | 2.3 | Earth 100% | 920 |
| collector / metal propulsion | Power processor and isolation (board) | 0 / 0 | 2 | 2.8 | 5.6 | Earth 100% | 2,240 |
| collector / metal propulsion | Pod balancing gimbal (magnet) | 0 / 0 | 2 | 2.2 | 4.4 | Earth 100% | 1,760 |
| collector / metal propulsion | Axial telescoping pod mast (Al) | 0 / 0 | 2 | 4.2 | 8.4 | Mercury 95%, Earth 5% | 3,178.5448 |
| collector / metal propulsion | Propulsion HV feeder pair (Al) | 0 / 0 | 2 | 0.067 | 0.1339 | Mercury 100% | 50.5228 |
| collector / metal propulsion | Propulsion isolation jacket and shield (PI) | 0 / 0 | 2 | 0.18 | 0.36 | Earth 100% | 144 |
| collector / metal propulsion | Pod radiator petals (Al) | 0 / 0 | 8 | 3.375 | 27 | Mercury 100% | 10,186.0539 |
| collector / metal propulsion | Pod solid spreader straps (graphite) | 0 / 0 | 8 | 0.432 | 3.456 | Earth 100% | 1,382.4 |
| collector / metal propulsion | Pod radiator coating and root clamps (coating) | 0 / 0 | 8 | 0.16 | 1.28 | Earth 100% | 512 |
| collector / metal propulsion | Sealed Ti water heat pipe and wick (Ti) | 0 / 0 | 16 | 0.135 | 2.16 | Earth 100% | 864 |
| collector / metal propulsion | Water charge in heat pipes (water) | 0 / 0 | 16 | 0.02 | 0.32 | Earth 100% | 128 |

### industrial_generator


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collector / PV cassette | Diced active cells (Si plus silicon inserts) | 0 / 0 | 160,000 | 0.00050328 | 80.5248 | Mercury 99.702%, Earth 0.298% | 19,737.6856 |
| collector / PV cassette | Segmented cover slips (glass plus board inserts) | 0 / 0 | 160,000 | 0.00045582 | 72.9316 | Mercury 99.8%, Earth 0.2% | 17,865.3842 |
| collector / PV cassette | Blanket carrier (aluminosilicate plus PI inserts) | 0 / 0 | 100 | 0.5359 | 53.5937 | Mercury 99.4402%, Earth 0.5598% | 13,158.3221 |
| collector / PV cassette | Cell bond pads (glass plus epoxy inserts) | 0 / 0 | 160,000 | 9.375e-05 | 15 | Mercury 97.4667%, Earth 2.5333% | 3,728.7847 |
| collector / PV cassette | Rear dielectric emitter (oxide plus coating inserts) | 0 / 0 | 100 | 0.1163 | 11.625 | Mercury 98%, Earth 2% | 2,880.1764 |
| collector / PV cassette | Serpentine traces (Al plus board inserts) | 0 / 0 | 320,000 | 2.8305e-05 | 9.0575 | Mercury 99.8896%, Earth 0.1104% | 2,217.4682 |
| collector / PV cassette | Bypass dies with bonds (aluminosilicate plus board inserts) | 0 / 0 | 80,000 | 4.5e-05 | 3.6 | Mercury 63.8889%, Earth 36.1111% | 1,082.6953 |
| collector / PV cassette | String blocking and fuse (aluminosilicate plus board inserts) | 0 / 0 | 500 | 0.0009 | 0.45 | Mercury 60%, Earth 40% | 138.0555 |
| collector / PV cassette | Cassette strain relief and latch (iron plus steel inserts) | 0 / 0 | 100 | 0.1235 | 12.35 | Mercury 98.0769%, Earth 1.9231% | 3,058.3245 |
| collector / PV cassette | Fold hinge tapes (Al plus PI inserts) | 0 / 0 | 800 | 0.0037 | 3 | Mercury 93.3333%, Earth 6.6667% | 765.0203 |
| collector / structure | Wing longitudinal tube segments (Al plus epoxy inserts) | 0 / 0 | 80 | 1.8932 | 151.46 | Mercury 99.7893%, Earth 0.2107% | 37,104.2708 |
| collector / structure | Deployable battens (Al plus epoxy inserts) | 0 / 0 | 24 | 1.1301 | 27.1212 | Mercury 99.7893%, Earth 0.2107% | 6,644.0887 |
| collector / structure | Keyed sleeve and captive pin (iron plus steel inserts) | 0 / 0 | 80 | 0.1144 | 9.152 | Mercury 98.0769%, Earth 1.9231% | 2,266.3794 |
| collector / structure | Perimeter tension cable (iron plus steel inserts) | 0 / 0 | 8 | 1.7919 | 14.3351 | Mercury 98.0769%, Earth 1.9231% | 3,549.9068 |
| collector / structure | Cross ties (Al plus epoxy inserts) | 0 / 0 | 24 | 0.0608 | 1.458 | Mercury 99.7893%, Earth 0.2107% | 357.1771 |
| collector / structure | Spring takeup and load cell (aluminosilicate plus board inserts) | 0 / 0 | 16 | 0.35 | 5.6 | Mercury 95%, Earth 5% | 1,413.5386 |
| collector / structure | Wing root gimbal and bearing (Al plus board inserts) | 0 / 0 | 4 | 5.5 | 22 | Mercury 99.8%, Earth 0.2% | 5,389.1379 |
| collector / structure | Cant motor encoder and fail-feather spring (iron plus board inserts) | 0 / 0 | 4 | 2.76 | 11.04 | Mercury 96.087%, Earth 3.913% | 2,768.0484 |
| collector / structure | Deployment drums brakes and ratchets (Al plus board inserts) | 0 / 0 | 8 | 1.8 | 14.4 | Mercury 99.8%, Earth 0.2% | 3,527.4357 |
| collector / structure | Hub yoke and panel frames (Al plus board inserts) | 0 / 0 | 1 | 34 | 34 | Mercury 99.8%, Earth 0.2% | 8,328.6677 |
| collector / repair | Grapple sockets and mating guides (iron plus steel inserts) | 0 / 0 | 8 | 0.598 | 4.784 | Mercury 98.0769%, Earth 1.9231% | 1,184.6983 |
| collector / repair | Cassette edge jumper plug (aluminosilicate plus board inserts) | 0 / 0 | 100 | 0.037 | 3.7 | Mercury 95.1351%, Earth 4.8649% | 933.1684 |
| collector / repair | Tether points guide saddles fasteners (iron plus steel inserts) | 0 / 0 | 400 | 0.0234 | 9.36 | Mercury 98.0769%, Earth 1.9231% | 2,317.8881 |
| collector / generator PMAD | Wing quadrant MPPT power stages (aluminosilicate plus board inserts) | 0 / 0 | 20 | 2.5 | 50 | Mercury 90.8%, Earth 9.2% | 12,947.1152 |
| collector / generator PMAD | MPPT cold spreaders (Al plus board inserts) | 0 / 0 | 20 | 2.376 | 47.52 | Mercury 99.8%, Earth 0.2% | 11,640.5379 |
| collector / generator PMAD | MPPT radiating fins (Al plus board inserts) | 0 / 0 | 40 | 1.89 | 75.6 | Mercury 99.8%, Earth 0.2% | 18,519.0376 |
| collector / generator PMAD | MPPT laminated graphite spreader (Al plus epoxy inserts) | 0 / 0 | 40 | 8.1 | 324 | Mercury 99.8765%, Earth 0.1235% | 79,328.7773 |
| collector / generator PMAD | Local cassette tap pair (Al plus board inserts) | 0 / 0 | 100 | 0.1512 | 15.12 | Mercury 99.8%, Earth 0.2% | 3,703.8075 |
| collector / generator PMAD | Wing HV trunk pair (Al plus board inserts) | 0 / 0 | 4 | 4.293 | 17.172 | Mercury 99.8%, Earth 0.2% | 4,206.4671 |
| collector / generator PMAD | Trunk and tap insulation (aluminosilicate plus PI inserts) | 0 / 0 | 1 | 10.2 | 10.2 | Mercury 95.8333%, Earth 4.1667% | 2,561.4549 |
| collector / generator PMAD | 1 kV rail isolators and bus bars (aluminosilicate plus board inserts) | 0 / 0 | 6 | 1.55 | 9.3 | Mercury 90.3226%, Earth 9.6774% | 2,415.061 |
| collector / flight services | Flight and power supervision computer (aluminosilicate plus board inserts) | 0 / 0 | 3 | 0.95 | 2.85 | Mercury 29.8246%, Earth 70.1754% | 1,007.9526 |
| collector / flight services | Star tracker and baffle (aluminosilicate plus board inserts) | 0 / 0 | 2 | 0.85 | 1.7 | Mercury 52.9412%, Earth 47.0588% | 540.1851 |
| collector / flight services | Sun head (aluminosilicate plus board inserts) | 0 / 0 | 8 | 0.038 | 0.304 | Mercury 37.5%, Earth 62.5% | 103.8901 |
| collector / flight services | IMU and holdover clock (aluminosilicate plus board inserts) | 0 / 0 | 2 | 0.29 | 0.58 | Mercury 17.2414%, Earth 82.7586% | 216.465 |
| collector / flight services | Crosslink transceiver with shutter (aluminosilicate plus board inserts) | 0 / 0 | 2 | 1.4 | 2.8 | Mercury 42.8571%, Earth 57.1429% | 933.5801 |
| collector / flight services | Wheel motor and rotor (iron plus board inserts) | 0 / 0 | 4 | 1.8975 | 7.59 | Mercury 96.087%, Earth 3.913% | 1,903.0333 |
| collector / flight services | Variable reflectance trim patches (aluminosilicate plus PI inserts) | 0 / 0 | 16 | 0.0972 | 1.5552 | Mercury 16.6667%, Earth 83.3333% | 581.8133 |
| collector / flight services | Battery modules (Al plus LiFePO4 inserts) | 0 / 0 | 4 | 5 | 20 | Earth 100% | 8,000 |
| collector / flight services | Isolated battery boost and 48 V rails (aluminosilicate plus board inserts) | 0 / 0 | 2 | 1.8 | 3.6 | Mercury 80%, Earth 20% | 992.5923 |
| collector / flight services | Local harness telemetry and heater straps (aluminosilicate plus PI inserts) | 0 / 0 | 8 | 0.324 | 2.592 | Mercury 95.8333%, Earth 4.1667% | 650.9109 |
| collector / flight services | Bus thermal shield and emitter (Al plus board inserts) | 0 / 0 | 2 | 7 | 14 | Mercury 99.8%, Earth 0.2% | 3,429.4514 |
| collector / photon control | Vane reflective foil (Al plus board inserts) | 0 / 0 | 8 | 0.2916 | 2.3328 | Mercury 99.8%, Earth 0.2% | 571.4446 |
| collector / photon control | Vane rear oxide emitter and optical overcoat (film_finish plus board inserts) | 0 / 0 | 8 | 0.1318 | 1.0541 | Mercury 99.8%, Earth 0.2% | 258.2083 |
| collector / photon control | Vane edge rails (Al plus board inserts) | 0 / 0 | 32 | 0.1504 | 4.8125 | Mercury 99.8%, Earth 0.2% | 1,178.8783 |
| collector / photon control | Vane radial battens (Al plus board inserts) | 0 / 0 | 32 | 0.0985 | 3.152 | Mercury 99.8%, Earth 0.2% | 772.1088 |
| collector / photon control | Vane outrigger and telescoping sleeve (Al plus board inserts) | 0 / 0 | 8 | 1.68 | 13.44 | Mercury 99.8%, Earth 0.2% | 3,292.2734 |
| collector / photon control | Vane root azimuth and elevation set (iron plus board inserts) | 0 / 0 | 8 | 1.4375 | 11.5 | Mercury 96.087%, Earth 3.913% | 2,883.3838 |
| collector / photon control | Vane tip driver and sun-angle resolver (aluminosilicate plus board inserts) | 0 / 0 | 8 | 0.2 | 1.6 | Mercury 73.75%, Earth 26.25% | 456.6871 |
| collector / photon control | Vane feed and telemetry loom (aluminosilicate plus PI inserts) | 0 / 0 | 8 | 0.324 | 2.592 | Mercury 95.8333%, Earth 4.1667% | 650.9109 |
| collector / photon control | Vane folding latches and cleats (iron plus steel inserts) | 0 / 0 | 8 | 0.273 | 2.184 | Mercury 98.0769%, Earth 1.9231% | 540.8405 |
| collector / metal propulsion | Mg propulsion head (iron plus Hall inserts) | 0 / 0 | 2 | 4.5 | 9 | Mercury 82.2222%, Earth 17.7778% | 2,450.4109 |
| collector / metal propulsion | Dry electron emitter insert (Al plus emitter inserts) | 0 / 0 | 8 | 0.074 | 0.592 | Earth 100% | 236.8 |
| collector / metal propulsion | Solid feed cartridge housing (Al plus steel inserts) | 0 / 0 | 2 | 2.6 | 5.2 | Mercury 96.1538%, Earth 3.8462% | 1,303.2506 |
| collector / metal propulsion | Magnesium feedstock (Mg) | 0 / 0 | 2 | 32 | 64 | Mercury 100% | 15,657.6074 |
| collector / metal propulsion | Heater shutter and feed drive (aluminosilicate plus board inserts) | 0 / 0 | 2 | 1.15 | 2.3 | Mercury 84.7826%, Earth 15.2174% | 617.0677 |
| collector / metal propulsion | Power processor and isolation (aluminosilicate plus board inserts) | 0 / 0 | 2 | 2.8 | 5.6 | Mercury 75%, Earth 25% | 1,587.5305 |
| collector / metal propulsion | Pod balancing gimbal (iron plus board inserts) | 0 / 0 | 2 | 2.53 | 5.06 | Mercury 96.087%, Earth 3.913% | 1,268.6889 |
| collector / metal propulsion | Axial telescoping pod mast (Al plus board inserts) | 0 / 0 | 2 | 4.2 | 8.4 | Mercury 99.8%, Earth 0.2% | 2,057.6708 |
| collector / metal propulsion | Propulsion HV feeder pair (Al plus board inserts) | 0 / 0 | 2 | 0.067 | 0.1339 | Mercury 92.5329%, Earth 7.4671% | 34.317 |
| collector / metal propulsion | Propulsion isolation jacket and shield (aluminosilicate plus PI inserts) | 0 / 0 | 2 | 0.216 | 0.432 | Mercury 95.8333%, Earth 4.1667% | 108.4851 |
| collector / metal propulsion | Pod radiator petals (Al plus board inserts) | 0 / 0 | 8 | 3.375 | 27 | Mercury 99.8%, Earth 0.2% | 6,613.942 |
| collector / metal propulsion | Pod solid spreader straps (Al plus epoxy inserts) | 0 / 0 | 8 | 2.187 | 17.496 | Mercury 99.7142%, Earth 0.2858% | 4,288.1659 |
| collector / metal propulsion | Pod radiator coating and root clamps (oxide plus coating inserts) | 0 / 0 | 8 | 0.16 | 1.28 | Mercury 98%, Earth 2% | 317.1291 |
| collector / metal propulsion | Sealed Ti water heat pipe and wick (Al plus Ti inserts) | 0 / 0 | 16 | 0.135 | 2.16 | Earth 100% | 864 |
| collector / metal propulsion | Water charge in heat pipes (Al plus water inserts) | 0 / 0 | 16 | 0.02 | 0.32 | Earth 100% | 128 |

### regional_compute_host


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collector / local compute host | Radiating tile faceplate (Al) | 0 / 0 | 156 | 3.24 | 505.44 | Mercury 95%, unassigned 5% | 203,560.2354 |
| collector / local compute host | Emitter finish and dielectric (coating) | 0 / 0 | 156 | 0.075 | 11.7 | unassigned 100% | 35,100 |
| collector / local compute host | Tile ribs and keyed clips (Al) | 0 / 0 | 624 | 0.055 | 34.32 | Mercury 95%, unassigned 5% | 13,821.9913 |
| collector / local compute host | Solid TIM and copper spreader (Cu) | 0 / 0 | 9,984 | 0.0092 | 91.8528 | unassigned 100% | 275,558.4 |
| collector / local compute host | Compute package (board) | 0 / 0 | 9,984 | 0.0048 | 47.9232 | unassigned 100% | 1,437,696 |
| collector / local compute host | Card SRAM local POL and board (board) | 0 / 0 | 2,496 | 0.058 | 144.768 | unassigned 100% | 4,343,040 |
| collector / local compute host | Leaf backbone segments (CFRP) | 0 / 0 | 42 | 0.7 | 29.4 | unassigned 100% | 88,200 |
| collector / local compute host | Leaf root hinge and service actuator (magnet) | 0 / 0 | 4 | 2.8 | 11.2 | unassigned 100% | 33,600 |
| collector / local compute host | Regulated 1 kV to 48 V converter (board) | 0 / 0 | 8 | 6.5 | 52 | unassigned 100% | 1,560,000 |
| collector / local compute host | Converter dry radiator fins (Al) | 0 / 0 | 8 | 3.24 | 25.92 | Mercury 95%, unassigned 5% | 10,438.9864 |
| collector / local compute host | Endpoint graphite spreader (graphite) | 0 / 0 | 8 | 3.6 | 28.8 | unassigned 100% | 86,400 |
| collector / local compute host | Root to endpoint conductor (Al) | 0 / 0 | 2 | 1.296 | 2.592 | Mercury 95%, unassigned 5% | 1,043.8986 |
| collector / local compute host | Leaf distribution trunk conductors (Al) | 0 / 0 | 4 | 15.876 | 63.504 | Mercury 95%, unassigned 5% | 25,575.5168 |
| collector / local compute host | Tile 48 V feeds and fuses (cable) | 0 / 0 | 156 | 0.1432 | 22.3392 | unassigned 100% | 67,017.6 |
| collector / local compute host | Rack protected disconnect (board) | 0 / 0 | 2 | 4.8 | 9.6 | unassigned 100% | 288,000 |
| collector / local compute host | Hub to leaf harness insulation (PI) | 0 / 0 | 4 | 0.55 | 2.2 | unassigned 100% | 6,600 |
| collector / local compute host | Data switch and optical connector (board) | 0 / 0 | 8 | 0.45 | 3.6 | unassigned 100% | 108,000 |
| collector / local compute host | Leaf shielding and service ties (Al) | 0 / 0 | 156 | 0.059 | 9.204 | Mercury 95%, unassigned 5% | 3,706.8068 |

### moon_campus


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / Mine | Opposed-drum excavator (Al chassis and Ti drums; steel teeth; sealed motors) | 0 / 0 | 5 | 1,700 | 8,500 | Moon 18.8235%, Earth 81.1765% | 1,275,000 |
| moon / Mine | Covered transfer truck (Al bin and bogies; battery, wheels and contamination lid) | 0 / 0 | 5 | 2,400 | 12,000 | Moon 22.5%, Earth 77.5% | 1,800,000 |
| moon / Mine | Screen and magnetic/electrostatic sorter (steel rolls; ceramic sieves; electrode rack) | 0 / 0 | 3 | 2,600 | 7,800 | Moon 16.1538%, Earth 83.8462% | 1,170,000 |
| moon / Mine | Feed silo and weigh screw (Al cone, ceramic liner, weigh cells) | 0 / 0 | 6 | 1,250 | 7,500 | Moon 33.6%, Earth 66.4% | 1,125,000 |
| moon / MRE | Twin-row cell cartridge (MgO cup and depleted regolith shell; Mo cathode; Ir-faced anode and hood) | 0 / 0 | 224 | 190 | 42,560 | Moon 20%, Earth 80% | 6,384,000 |
| moon / MRE | Isolated eight-cell DC rack (Cu bus, SiC rectifiers, insulation monitor) | 0 / 0 | 28 | 340 | 9,520 | Moon 8.8235%, Earth 91.1765% | 1,428,000 |
| moon / MRE | Tap furnace, skimmer and sample lock (hot ceramic trough, refractory mold, steel transfer frame) | 0 / 0 | 4 | 3,100 | 12,400 | Moon 19.3548%, Earth 80.6452% | 1,860,000 |
| moon / Carbon | Sealed refractory retort bank (SiC hearth, insulation, Mo heater and jacket) | 0 / 0 | 8 | 1,500 | 12,000 | Moon 17.3333%, Earth 82.6667% | 1,800,000 |
| moon / Carbon | Methanator, condenser and electrolyzer skid (Ni catalyst, steel, membranes, water and hydrogen loop) | 0 / 0 | 2 | 2,800 | 5,600 | Moon 8.2143%, Earth 91.7857% | 840,000 |
| moon / FFC | Salt pot and cathode basket (steel jacket, ceramic liner, graphite anode, CaCl2 bath) | 0 / 0 | 2 | 1,200 | 2,400 | Moon 10%, Earth 90% | 360,000 |
| moon / FFC | Wash distiller and vacuum sinter furnace (Ti-lined wash pot, steel vacuum shell and ceramic fixtures) | 0 / 0 | 1 | 3,800 | 3,800 | Moon 10.5263%, Earth 89.4737% | 570,000 |
| moon / Alumina | Leach and filter module (glass-lined tanks, graphite exchanger, filter press) | 0 / 0 | 2 | 3,000 | 6,000 | Moon 10%, Earth 90% | 900,000 |
| moon / Alumina | Crystallizer, roaster and acid recovery (ceramic calciner, corrosion-resistant absorber, alloy frame) | 0 / 0 | 2 | 4,700 | 9,400 | Moon 11.7021%, Earth 88.2979% | 1,410,000 |
| moon / Alumina | Al salt pot, rectifier and tap (graphite cathode and anode, fluoride salts, Al ladle) | 0 / 0 | 2 | 4,200 | 8,400 | Moon 11.1905%, Earth 88.8095% | 1,260,000 |
| moon / Silicon | Feed refining and silicon-rich tap furnace (cooled hearth, lined ladles and cast molds) | 0 / 0 | 1 | 3,400 | 3,400 | Moon 19.1176%, Earth 80.8824% | 510,000 |
| moon / Silicon | Chlorosilane synthesis and separation skid (Ni alloy vacuum vessels, packing, guard beds and scrubber) | 0 / 0 | 1 | 5,300 | 5,300 | Moon 4.717%, Earth 95.283% | 795,000 |
| moon / Silicon | Siemens bell and clean rod handling (quartz liner, polished alloy, cooled conductors and shields) | 0 / 0 | 2 | 1,900 | 3,800 | Moon 5.7895%, Earth 94.2105% | 570,000 |
| moon / Glass | Glass melter, roller and anneal lehr (Mo heaters, refractory, SiC rolls and shields) | 0 / 0 | 2 | 7,200 | 14,400 | Moon 26.3889%, Earth 73.6111% | 2,160,000 |
| moon / Fab | Absorber deposition chamber (alloy chamber, source, mask, dry vacuum pumps) | 0 / 0 | 4 | 1,400 | 5,600 | Moon 7.8571%, Earth 92.1429% | 840,000 |
| moon / Fab | Lock, preheat, contact, activation and test train (steel chambers, ceramic platens, optical and electrical gauges) | 0 / 0 | 1 | 8,400 | 8,400 | Moon 9.5238%, Earth 90.4762% | 1,260,000 |
| moon / Fab | Deposition clean enclosure and utility rack (Al truss, clean skins, isolated gases and optical dust monitors) | 0 / 0 | 1 | 5,400 | 5,400 | Moon 25.9259%, Earth 74.0741% | 810,000 |
| moon / Machine | Closed machining and casting cell (Al/Fe castings, purchased spindle, diamond tools and servo drives) | 0 / 0 | 3 | 4,800 | 14,400 | Moon 31.25%, Earth 68.75% | 2,160,000 |
| moon / Machine | Analysis and proof laboratory (optical/IV, ICP-MS and GDMS rack, tensile rig, standards) | 0 / 0 | 1 | 7,800 | 7,800 | Moon 11.4103%, Earth 88.5897% | 1,170,000 |
| moon / Gas | Oxygen compressor, purifier and header (oil-free compressor, oxygen-clean steel, sensors) | 0 / 0 | 2 | 2,200 | 4,400 | Moon 9.0909%, Earth 90.9091% | 660,000 |
| moon / Gas | Industrial oxygen sphere and cradle (Al sphere, valves, regulator and feet) | 0 / 0 | 8 | 540 | 4,320 | Moon 12.963%, Earth 87.037% | 648,000 |
| moon / Power | Wing and tracker (imported Si laminate, battens, encoders and azimuth yoke) | 0 / 0 | 800 | 79 | 63,200 | Moon 22.7848%, Earth 77.2152% | 9,480,000 |
| moon / Power | Truss mast and four shoes (Al pinned lattice and cast ceramic feet) | 0 / 0 | 800 | 78 | 62,400 | Moon 70.5128%, Earth 29.4872% | 9,360,000 |
| moon / Power | Feeder, protection and MPPT station (Al pairs, SiC converter, fiber, disconnects) | 0 / 0 | 40 | 1,200 | 48,000 | Moon 34.1667%, Earth 65.8333% | 7,200,000 |
| moon / Storage | 140 kWh pack with heated box (900 kg cells/BMS, 150 kg thermal enclosure) | 0 / 0 | 78 | 1,050 | 81,900 | Moon 6.6667%, Earth 93.3333% | 12,285,000 |
| moon / Storage | Dark bus sectionalizer and auxiliary supply (SiC switchgear, isolated black-start pack and charger) | 0 / 0 | 4 | 2,250 | 9,000 | Moon 5.7778%, Earth 94.2222% | 1,350,000 |
| moon / Thermal | Warm radiator cassette (Al face, tubes, shade lip, ceramic feet and connectors) | 0 / 0 | 300 | 125 | 37,500 | Moon 60%, Earth 40% | 5,625,000 |
| moon / Thermal | Cold radiator cassette (Al face, tubes, shade lip, ceramic feet and connectors) | 0 / 0 | 220 | 125 | 27,500 | Moon 60%, Earth 40% | 4,125,000 |
| moon / Thermal | Pumped loop and drain tank (duty and standby pumps, double-wall exchanger and valves) | 0 / 0 | 8 | 2,300 | 18,400 | Moon 18.2609%, Earth 81.7391% | 2,760,000 |
| moon / Thermal | Insulated branch and valve set (Al tube, flexible steel joints, insulation and isolation pair) | 0 / 0 | 40 | 430 | 17,200 | Moon 48.8372%, Earth 51.1628% | 2,580,000 |
| moon / Mobility | Service rover and manipulators (Al chassis, six drive hubs, tools, battery and cameras) | 0 / 0 | 5 | 3,000 | 15,000 | Moon 17.6667%, Earth 82.3333% | 2,250,000 |
| moon / Mobility | Gantry and lifting rig (Al box-truss, purchased hoist/brake, casting shoes) | 0 / 0 | 3 | 6,000 | 18,000 | Moon 46.6667%, Earth 53.3333% | 2,700,000 |
| moon / Landing | Apron tile (pressed regolith glass ceramic; replaceable) | 0 / 0 | 1,280 | 37.5 | 48,000 | Moon 100% | 7,200,000 |
| moon / Landing | Edge restraint and pad approach instrument (ceramic curb; beacon, dust camera and cables) | 0 / 0 | 4 | 500 | 2,000 | Moon 60%, Earth 40% | 300,000 |
| moon / Structures | Service hall and dust partitions (Al frame, ceramic base, multilayer shutters; unpressurized) | 0 / 0 | 4 | 6,800 | 27,200 | Moon 57.3529%, Earth 42.6471% | 4,080,000 |
| moon / Structures | Equipment foundation block (glass ceramic with replaceable clamp) | 0 / 0 | 240 | 250 | 60,000 | Moon 98%, Earth 2% | 9,000,000 |
| moon / Structures | Road, bund and bay tile (glass ceramic paver and sand bed) | 0 / 0 | 1,200 | 40 | 48,000 | Moon 97.5%, Earth 2.5% | 7,200,000 |
| moon / Freight | Cargo pack and inspection bench (Al frame, two load cells, clamp and serialized labeler) | 0 / 0 | 2 | 2,300 | 4,600 | Moon 29.1304%, Earth 70.8696% | 690,000 |
| moon / Freight | Ordinary surface storage stillage (Al frame, ceramic liner, seals, lid and ordinary handling lugs) | 0 / 0 | 30 | 150 | 4,500 | Moon 49.3333%, Earth 50.6667% | 675,000 |
| moon / Control | Communications and local safety sector (radio, fiber, redundant PLC and night watchdog) | 0 / 0 | 5 | 1,200 | 6,000 | Moon 10%, Earth 90% | 900,000 |
| moon / Stores | Commissioning reagents and process fluids locker (salts, acids in separate containment, carbon, water, oil and gases) | 0 / 0 | 12 | 1,200 | 14,400 | Moon 6.6667%, Earth 93.3333% | 2,160,000 |
| moon / Stores | Replaceable tools, seals and drive spares locker (cartridges, bearings, instruments, PV and power spares) | 0 / 0 | 20 | 1,500 | 30,000 | Moon 7.3333%, Earth 92.6667% | 4,500,000 |
| moon / Power | 10 kV trunk pair, protection and standoffs (Al conductor pair, ceramic supports, insulation, disconnects and harness) | 0 / 0 | 6 | 1,100 | 6,600 | Moon 53.6364%, Earth 46.3636% | 990,000 |
| moon / Power | Campus trunk converter (SiC bridge, Al/Cu busbars, cold plate and enclosure) | 0 / 0 | 4 | 1,400 | 5,600 | Moon 17.8571%, Earth 82.1429% | 840,000 |

### moon_depot


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / Depot | Stowage and restraint rack (Al struts, fabric nests and latches) | 0 / 0 | 4 | 350 | 1,400 | Earth 100% | 210,000 |
| moon / Depot | Berth-side handling arm (Ti links, electric joints, compatible handling fixture) | 0 / 0 | 2 | 240 | 480 | Earth 100% | 72,000 |
| moon / Depot | Receiving assay and inventory drawer (scale surrogate via calibrated inertial measurement, optical inspection and ID reader) | 0 / 0 | 1 | 190 | 190 | Earth 100% | 28,500 |
| moon / Depot | Ordinary carrier docking truss (Al truss, compliant connector and low-speed fixtures) | 0 / 0 | 1 | 580 | 580 | Earth 100% | 87,000 |
| moon / Depot | Local PV and power regulation (Si cells, Al truss, converters and 30 kWh buffer) | 0 / 0 | 1 | 440 | 440 | Earth 100% | 66,000 |
| moon / Depot | Coldplate and rejection panel (Al tubes, pumped coolant and optical coating) | 0 / 0 | 2 | 85 | 170 | Earth 100% | 25,500 |
| moon / Depot | Radio and service enclosure (Al shielding, radios, interlocks and wiring) | 0 / 0 | 1 | 310 | 310 | Earth 100% | 46,500 |

### moon_campus_all_import


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / Mine | Opposed-drum excavator (Al chassis and Ti drums; steel teeth; sealed motors) | 0 / 0 | 5 | 1,700 | 8,500 | Earth 100% | 1,275,000 |
| moon / Mine | Covered transfer truck (Al bin and bogies; battery, wheels and contamination lid) | 0 / 0 | 5 | 2,400 | 12,000 | Earth 100% | 1,800,000 |
| moon / Mine | Screen and magnetic/electrostatic sorter (steel rolls; ceramic sieves; electrode rack) | 0 / 0 | 3 | 2,600 | 7,800 | Earth 100% | 1,170,000 |
| moon / Mine | Feed silo and weigh screw (Al cone, ceramic liner, weigh cells) | 0 / 0 | 6 | 1,250 | 7,500 | Earth 100% | 1,125,000 |
| moon / MRE | Twin-row cell cartridge (MgO cup and depleted regolith shell; Mo cathode; Ir-faced anode and hood) | 0 / 0 | 224 | 190 | 42,560 | Earth 100% | 6,384,000 |
| moon / MRE | Isolated eight-cell DC rack (Cu bus, SiC rectifiers, insulation monitor) | 0 / 0 | 28 | 340 | 9,520 | Earth 100% | 1,428,000 |
| moon / MRE | Tap furnace, skimmer and sample lock (hot ceramic trough, refractory mold, steel transfer frame) | 0 / 0 | 4 | 3,100 | 12,400 | Earth 100% | 1,860,000 |
| moon / Carbon | Sealed refractory retort bank (SiC hearth, insulation, Mo heater and jacket) | 0 / 0 | 8 | 1,500 | 12,000 | Earth 100% | 1,800,000 |
| moon / Carbon | Methanator, condenser and electrolyzer skid (Ni catalyst, steel, membranes, water and hydrogen loop) | 0 / 0 | 2 | 2,800 | 5,600 | Earth 100% | 840,000 |
| moon / FFC | Salt pot and cathode basket (steel jacket, ceramic liner, graphite anode, CaCl2 bath) | 0 / 0 | 2 | 1,200 | 2,400 | Earth 100% | 360,000 |
| moon / FFC | Wash distiller and vacuum sinter furnace (Ti-lined wash pot, steel vacuum shell and ceramic fixtures) | 0 / 0 | 1 | 3,800 | 3,800 | Earth 100% | 570,000 |
| moon / Alumina | Leach and filter module (glass-lined tanks, graphite exchanger, filter press) | 0 / 0 | 2 | 3,000 | 6,000 | Earth 100% | 900,000 |
| moon / Alumina | Crystallizer, roaster and acid recovery (ceramic calciner, corrosion-resistant absorber, alloy frame) | 0 / 0 | 2 | 4,700 | 9,400 | Earth 100% | 1,410,000 |
| moon / Alumina | Al salt pot, rectifier and tap (graphite cathode and anode, fluoride salts, Al ladle) | 0 / 0 | 2 | 4,200 | 8,400 | Earth 100% | 1,260,000 |
| moon / Silicon | Feed refining and silicon-rich tap furnace (cooled hearth, lined ladles and cast molds) | 0 / 0 | 1 | 3,400 | 3,400 | Earth 100% | 510,000 |
| moon / Silicon | Chlorosilane synthesis and separation skid (Ni alloy vacuum vessels, packing, guard beds and scrubber) | 0 / 0 | 1 | 5,300 | 5,300 | Earth 100% | 795,000 |
| moon / Silicon | Siemens bell and clean rod handling (quartz liner, polished alloy, cooled conductors and shields) | 0 / 0 | 2 | 1,900 | 3,800 | Earth 100% | 570,000 |
| moon / Glass | Glass melter, roller and anneal lehr (Mo heaters, refractory, SiC rolls and shields) | 0 / 0 | 2 | 7,200 | 14,400 | Earth 100% | 2,160,000 |
| moon / Fab | Absorber deposition chamber (alloy chamber, source, mask, dry vacuum pumps) | 0 / 0 | 4 | 1,400 | 5,600 | Earth 100% | 840,000 |
| moon / Fab | Lock, preheat, contact, activation and test train (steel chambers, ceramic platens, optical and electrical gauges) | 0 / 0 | 1 | 8,400 | 8,400 | Earth 100% | 1,260,000 |
| moon / Fab | Deposition clean enclosure and utility rack (Al truss, clean skins, isolated gases and optical dust monitors) | 0 / 0 | 1 | 5,400 | 5,400 | Earth 100% | 810,000 |
| moon / Machine | Closed machining and casting cell (Al/Fe castings, purchased spindle, diamond tools and servo drives) | 0 / 0 | 3 | 4,800 | 14,400 | Earth 100% | 2,160,000 |
| moon / Machine | Analysis and proof laboratory (optical/IV, ICP-MS and GDMS rack, tensile rig, standards) | 0 / 0 | 1 | 7,800 | 7,800 | Earth 100% | 1,170,000 |
| moon / Gas | Oxygen compressor, purifier and header (oil-free compressor, oxygen-clean steel, sensors) | 0 / 0 | 2 | 2,200 | 4,400 | Earth 100% | 660,000 |
| moon / Gas | Industrial oxygen sphere and cradle (Al sphere, valves, regulator and feet) | 0 / 0 | 8 | 540 | 4,320 | Earth 100% | 648,000 |
| moon / Power | Wing and tracker (imported Si laminate, battens, encoders and azimuth yoke) | 0 / 0 | 800 | 79 | 63,200 | Earth 100% | 9,480,000 |
| moon / Power | Truss mast and four shoes (Al pinned lattice and cast ceramic feet) | 0 / 0 | 800 | 78 | 62,400 | Earth 100% | 9,360,000 |
| moon / Power | Feeder, protection and MPPT station (Al pairs, SiC converter, fiber, disconnects) | 0 / 0 | 40 | 1,200 | 48,000 | Earth 100% | 7,200,000 |
| moon / Storage | 140 kWh pack with heated box (900 kg cells/BMS, 150 kg thermal enclosure) | 0 / 0 | 78 | 1,050 | 81,900 | Earth 100% | 12,285,000 |
| moon / Storage | Dark bus sectionalizer and auxiliary supply (SiC switchgear, isolated black-start pack and charger) | 0 / 0 | 4 | 2,250 | 9,000 | Earth 100% | 1,350,000 |
| moon / Thermal | Warm radiator cassette (Al face, tubes, shade lip, ceramic feet and connectors) | 0 / 0 | 300 | 125 | 37,500 | Earth 100% | 5,625,000 |
| moon / Thermal | Cold radiator cassette (Al face, tubes, shade lip, ceramic feet and connectors) | 0 / 0 | 220 | 125 | 27,500 | Earth 100% | 4,125,000 |
| moon / Thermal | Pumped loop and drain tank (duty and standby pumps, double-wall exchanger and valves) | 0 / 0 | 8 | 2,300 | 18,400 | Earth 100% | 2,760,000 |
| moon / Thermal | Insulated branch and valve set (Al tube, flexible steel joints, insulation and isolation pair) | 0 / 0 | 40 | 430 | 17,200 | Earth 100% | 2,580,000 |
| moon / Mobility | Service rover and manipulators (Al chassis, six drive hubs, tools, battery and cameras) | 0 / 0 | 5 | 3,000 | 15,000 | Earth 100% | 2,250,000 |
| moon / Mobility | Gantry and lifting rig (Al box-truss, purchased hoist/brake, casting shoes) | 0 / 0 | 3 | 6,000 | 18,000 | Earth 100% | 2,700,000 |
| moon / Landing | Apron tile (pressed regolith glass ceramic; replaceable) | 0 / 0 | 1,280 | 37.5 | 48,000 | Earth 100% | 7,200,000 |
| moon / Landing | Edge restraint and pad approach instrument (ceramic curb; beacon, dust camera and cables) | 0 / 0 | 4 | 500 | 2,000 | Earth 100% | 300,000 |
| moon / Structures | Service hall and dust partitions (Al frame, ceramic base, multilayer shutters; unpressurized) | 0 / 0 | 4 | 6,800 | 27,200 | Earth 100% | 4,080,000 |
| moon / Structures | Equipment foundation block (glass ceramic with replaceable clamp) | 0 / 0 | 240 | 250 | 60,000 | Earth 100% | 9,000,000 |
| moon / Structures | Road, bund and bay tile (glass ceramic paver and sand bed) | 0 / 0 | 1,200 | 40 | 48,000 | Earth 100% | 7,200,000 |
| moon / Freight | Cargo pack and inspection bench (Al frame, two load cells, clamp and serialized labeler) | 0 / 0 | 2 | 2,300 | 4,600 | Earth 100% | 690,000 |
| moon / Freight | Ordinary surface storage stillage (Al frame, ceramic liner, seals, lid and ordinary handling lugs) | 0 / 0 | 30 | 150 | 4,500 | Earth 100% | 675,000 |
| moon / Control | Communications and local safety sector (radio, fiber, redundant PLC and night watchdog) | 0 / 0 | 5 | 1,200 | 6,000 | Earth 100% | 900,000 |
| moon / Stores | Commissioning reagents and process fluids locker (salts, acids in separate containment, carbon, water, oil and gases) | 0 / 0 | 12 | 1,200 | 14,400 | Earth 100% | 2,160,000 |
| moon / Stores | Replaceable tools, seals and drive spares locker (cartridges, bearings, instruments, PV and power spares) | 0 / 0 | 20 | 1,500 | 30,000 | Earth 100% | 4,500,000 |
| moon / Power | 10 kV trunk pair, protection and standoffs (Al conductor pair, ceramic supports, insulation, disconnects and harness) | 0 / 0 | 6 | 1,100 | 6,600 | Earth 100% | 990,000 |
| moon / Power | Campus trunk converter (SiC bridge, Al/Cu busbars, cold plate and enclosure) | 0 / 0 | 4 | 1,400 | 5,600 | Earth 100% | 840,000 |

### moon_phase_2_annual_makeup


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / One year makeup | carbon_anodes (C) | 0 / 0 | 1 | 6,034.5432 | 6,034.5432 | Earth 100% | 2,413,817.2944 |
| moon / One year makeup | film_contacts_and_seals (film_contacts_and_seals) | 0 / 0 | 1 | 462.336 | 462.336 | Earth 100% | 184,934.4 |
| moon / One year makeup | acid_equivalent (acid_equivalent) | 0 / 0 | 1 | 1,130.2928 | 1,130.2928 | Earth 100% | 452,117.1102 |
| moon / One year makeup | carbothermal_methane (methane) | 0 / 0 | 1 | 126.44 | 126.44 | Earth 100% | 50,575.9907 |
| moon / One year makeup | CaCl2 (CaCl2) | 0 / 0 | 1 | 23.65 | 23.65 | Earth 100% | 9,460 |
| moon / One year makeup | tool_refractory_consumables (tool_refractory_consumables) | 0 / 0 | 1 | 1,204 | 1,204 | Earth 100% | 481,600 |
| moon / One year makeup | water_and_makeup_fluoride (water_and_makeup_fluoride) | 0 / 0 | 1 | 1,505 | 1,505 | Earth 100% | 602,000 |

### moon_phase_2_annual_waste


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / One year waste | glass_cull (glass_cull) | 0 / 0 | 1 | 43,344 | 43,344 | unassigned 100% | unpriced |
| moon / One year waste | MRE_residue (MRE_residue) | 0 / 0 | 1 | 319,589.76 | 319,589.76 | unassigned 100% | unpriced |
| moon / One year waste | Carbon_residue (Carbon_residue) | 0 / 0 | 1 | 224,546 | 224,546 | unassigned 100% | unpriced |
| moon / One year waste | FFC_residue (FFC_residue) | 0 / 0 | 1 | 150,148.2062 | 150,148.2062 | unassigned 100% | unpriced |
| moon / One year waste | Alumina_residue (Alumina_residue) | 0 / 0 | 1 | 182,539.945 | 182,539.945 | unassigned 100% | unpriced |
| moon / One year waste | metal_assay_trim (metal_assay_trim) | 0 / 0 | 1 | 4,956.5414 | 4,956.5414 | unassigned 100% | unpriced |
| moon / One year waste | Si_distillation_tails (Si_distillation_tails) | 0 / 0 | 1 | 737.45 | 737.45 | unassigned 100% | unpriced |
| moon / One year waste | fab_source_losses_and_rejects (fab_source_losses_and_rejects) | 0 / 0 | 1 | 4,729.0616 | 4,729.0616 | unassigned 100% | unpriced |
| moon / One year waste | oxygen_cleaning_purge (oxygen_cleaning_purge) | 0 / 0 | 1 | 2,690.656 | 2,690.656 | unassigned 100% | unpriced |
| moon / One year waste | anode_CO2 (anode_CO2) | 0 / 0 | 1 | 18,425.7634 | 18,425.7634 | unassigned 100% | unpriced |
| moon / One year waste | carbon_dust_and_anode_butts (carbon_dust_and_anode_butts) | 0 / 0 | 1 | 1,005.7572 | 1,005.7572 | unassigned 100% | unpriced |
| moon / One year waste | reagent_and_wear_purges (reagent_and_wear_purges) | 0 / 0 | 1 | 3,989.3828 | 3,989.3828 | unassigned 100% | unpriced |

### moon_phase_2_annual_products


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / One year products | cast_glass (cast_glass) | 0 / 0 | 1 | 182,400 | 182,400 | Moon 100% | unpriced |
| moon / One year products | PV_laminate (PV_laminate) | 0 / 0 | 1 | 10,415.8656 | 10,415.8656 | unassigned 100% | unpriced |
| moon / One year products | refined_6N_Si_after_fab (Si) | 0 / 0 | 1 | 1,096.584 | 1,096.584 | Moon 100% | unpriced |
| moon / One year products | mixed_FeSi_stock (mixed_FeSi_stock) | 0 / 0 | 1 | 16,972.8013 | 16,972.8013 | Moon 100% | unpriced |
| moon / One year products | Accepted cast stock (Fe equivalent) (Fe) | 0 / 0 | 1 | 9,308.3084 | 9,308.3084 | Moon 100% | unpriced |
| moon / One year products | Al_equivalent_ingot (Al) | 0 / 0 | 1 | 13,666.1484 | 13,666.1484 | Moon 100% | unpriced |
| moon / One year products | Ti_equivalent_in_sponge (Ti) | 0 / 0 | 1 | 189.132 | 189.132 | Moon 100% | unpriced |
| moon / One year products | instrument_grade_O2 (O) | 0 / 0 | 1 | 22,878.4743 | 22,878.4743 | Moon 100% | unpriced |

### moon_phase_3_annual_makeup


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / One year makeup | carbon_anodes (C) | 0 / 0 | 1 | 60,345.4324 | 60,345.4324 | Earth 100% | 24,138,172.9436 |
| moon / One year makeup | film_contacts_and_seals (film_contacts_and_seals) | 0 / 0 | 1 | 4,623.36 | 4,623.36 | Earth 100% | 1,849,344 |
| moon / One year makeup | acid_equivalent (acid_equivalent) | 0 / 0 | 1 | 11,302.9278 | 11,302.9278 | Earth 100% | 4,521,171.102 |
| moon / One year makeup | carbothermal_methane (methane) | 0 / 0 | 1 | 1,264.3998 | 1,264.3998 | Earth 100% | 505,759.9067 |
| moon / One year makeup | CaCl2 (CaCl2) | 0 / 0 | 1 | 236.5 | 236.5 | Earth 100% | 94,600 |
| moon / One year makeup | tool_refractory_consumables (tool_refractory_consumables) | 0 / 0 | 1 | 12,040 | 12,040 | Earth 100% | 4,816,000 |
| moon / One year makeup | water_and_makeup_fluoride (water_and_makeup_fluoride) | 0 / 0 | 1 | 15,050 | 15,050 | Earth 100% | 6,020,000 |

### moon_phase_3_annual_waste


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / One year waste | glass_cull (glass_cull) | 0 / 0 | 1 | 433,440 | 433,440 | unassigned 100% | unpriced |
| moon / One year waste | MRE_residue (MRE_residue) | 0 / 0 | 1 | 3,195,897.6 | 3,195,897.6 | unassigned 100% | unpriced |
| moon / One year waste | Carbon_residue (Carbon_residue) | 0 / 0 | 1 | 2,245,460 | 2,245,460 | unassigned 100% | unpriced |
| moon / One year waste | FFC_residue (FFC_residue) | 0 / 0 | 1 | 1,501,482.0625 | 1,501,482.0625 | unassigned 100% | unpriced |
| moon / One year waste | Alumina_residue (Alumina_residue) | 0 / 0 | 1 | 1,825,399.45 | 1,825,399.45 | unassigned 100% | unpriced |
| moon / One year waste | metal_assay_trim (metal_assay_trim) | 0 / 0 | 1 | 49,565.4143 | 49,565.4143 | unassigned 100% | unpriced |
| moon / One year waste | Si_distillation_tails (Si_distillation_tails) | 0 / 0 | 1 | 7,374.5 | 7,374.5 | unassigned 100% | unpriced |
| moon / One year waste | fab_source_losses_and_rejects (fab_source_losses_and_rejects) | 0 / 0 | 1 | 47,290.6157 | 47,290.6157 | unassigned 100% | unpriced |
| moon / One year waste | oxygen_cleaning_purge (oxygen_cleaning_purge) | 0 / 0 | 1 | 26,906.5597 | 26,906.5597 | unassigned 100% | unpriced |
| moon / One year waste | anode_CO2 (anode_CO2) | 0 / 0 | 1 | 184,257.6342 | 184,257.6342 | unassigned 100% | unpriced |
| moon / One year waste | carbon_dust_and_anode_butts (carbon_dust_and_anode_butts) | 0 / 0 | 1 | 10,057.5721 | 10,057.5721 | unassigned 100% | unpriced |
| moon / One year waste | reagent_and_wear_purges (reagent_and_wear_purges) | 0 / 0 | 1 | 39,893.8275 | 39,893.8275 | unassigned 100% | unpriced |

### moon_phase_3_annual_products


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| moon / One year products | cast_glass (cast_glass) | 0 / 0 | 1 | 1,824,000 | 1,824,000 | Moon 100% | unpriced |
| moon / One year products | PV_laminate (PV_laminate) | 0 / 0 | 1 | 104,158.656 | 104,158.656 | unassigned 100% | unpriced |
| moon / One year products | refined_6N_Si_after_fab (Si) | 0 / 0 | 1 | 10,965.84 | 10,965.84 | Moon 100% | unpriced |
| moon / One year products | mixed_FeSi_stock (mixed_FeSi_stock) | 0 / 0 | 1 | 169,728.0128 | 169,728.0128 | Moon 100% | unpriced |
| moon / One year products | Accepted cast stock (Fe equivalent) (Fe) | 0 / 0 | 1 | 93,083.084 | 93,083.084 | Moon 100% | unpriced |
| moon / One year products | Al_equivalent_ingot (Al) | 0 / 0 | 1 | 136,661.484 | 136,661.484 | Moon 100% | unpriced |
| moon / One year products | Ti_equivalent_in_sponge (Ti) | 0 / 0 | 1 | 1,891.3204 | 1,891.3204 | Moon 100% | unpriced |
| moon / One year products | instrument_grade_O2 (O) | 0 / 0 | 1 | 228,784.7429 | 228,784.7429 | Moon 100% | unpriced |

### mercury_all_local_district


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mercury / M01 Opposed-drum digger | M01-01 frame (AlMg) | 0 / 0 | 1,800 | 260 | 468,000 | Mercury 100% | 1.2004e+08 |
| mercury / M01 Opposed-drum digger | M01-02 two drums (FeSi) | 0 / 0 | 1,800 | 280 | 504,000 | Mercury 100% | 1.2927e+08 |
| mercury / M01 Opposed-drum digger | M01-03 four traction pods (purchased machine component) | 0 / 0 | 1,800 | 248 | 446,400 | Mercury 100% | 1.145e+08 |
| mercury / M01 Opposed-drum digger | M01-04 hopper (AlMg) | 0 / 0 | 1,800 | 122 | 219,600 | Mercury 100% | 56,325,974.026 |
| mercury / M01 Opposed-drum digger | M01-05 drive controller battery (purchased machine component) | 0 / 0 | 1,800 | 140 | 252,000 | Mercury 100% | 64,636,363.6364 |
| mercury / M02 Haul cart with covered hopper | M02-01 hopper and chassis (AlMg) | 0 / 0 | 2,700 | 450 | 1,215,000 | Mercury 100% | 3.1164e+08 |
| mercury / M02 Haul cart with covered hopper | M02-02 track shoes (FeSi) | 0 / 0 | 2,700 | 130 | 351,000 | Mercury 100% | 90,029,220.7792 |
| mercury / M02 Haul cart with covered hopper | M02-03 drive and encoder (purchased machine component) | 0 / 0 | 2,700 | 180 | 486,000 | Mercury 100% | 1.2466e+08 |
| mercury / M03 Jaw mill and screen | M03-01 mill shell (AlMg) | 0 / 0 | 1,800 | 470 | 846,000 | Mercury 100% | 2.1699e+08 |
| mercury / M03 Jaw mill and screen | M03-02 replaceable jaw (Alumina) | 0 / 0 | 1,800 | 360 | 648,000 | Mercury 100% | 1.6621e+08 |
| mercury / M03 Jaw mill and screen | M03-03 crusher shaft (FeSi) | 0 / 0 | 1,800 | 290 | 522,000 | Mercury 100% | 1.3389e+08 |
| mercury / M03 Jaw mill and screen | M03-04 drive bearing and screen (purchased machine component) | 0 / 0 | 1,800 | 260 | 468,000 | Mercury 100% | 1.2004e+08 |
| mercury / M04 Weigh feeder and dust enclosure | M04-01 duct (AlMg) | 0 / 0 | 1,800 | 400 | 720,000 | Mercury 100% | 1.8468e+08 |
| mercury / M04 Weigh feeder and dust enclosure | M04-02 ceramic lining (Silica) | 0 / 0 | 1,800 | 100 | 180,000 | Mercury 100% | 46,168,831.1688 |
| mercury / M04 Weigh feeder and dust enclosure | M04-03 load cell seals and drive (purchased machine component) | 0 / 0 | 1,800 | 130 | 234,000 | Mercury 100% | 60,019,480.5195 |
| mercury / M05 Sealed de-volatilizer and condenser | M05-01 retort (Magnesia) | 0 / 0 | 1,800 | 430 | 774,000 | Mercury 100% | 1.9853e+08 |
| mercury / M05 Sealed de-volatilizer and condenser | M05-02 furnace casing (AlMg) | 0 / 0 | 1,800 | 280 | 504,000 | Mercury 100% | 1.2927e+08 |
| mercury / M05 Sealed de-volatilizer and condenser | M05-03 trap pair (Silica) | 0 / 0 | 1,800 | 150 | 270,000 | Mercury 100% | 69,253,246.7532 |
| mercury / M05 Sealed de-volatilizer and condenser | M05-04 lock drive and assay manifold (purchased machine component) | 0 / 0 | 1,800 | 290 | 522,000 | Mercury 100% | 1.3389e+08 |
| mercury / M06 Electrolysis vessel with replaceable liner | M06-01 hot liner (Magnesia) | 0 / 0 | 1,800 | 850 | 1,530,000 | Mercury 100% | 3.9244e+08 |
| mercury / M06 Electrolysis vessel with replaceable liner | M06-02 cold shell (FeSi) | 0 / 0 | 1,800 | 655 | 1,179,000 | Mercury 100% | 3.0241e+08 |
| mercury / M06 Electrolysis vessel with replaceable liner | M06-03 electrode lid and inserts (purchased machine component) | 0 / 0 | 1,800 | 390 | 702,000 | Mercury 100% | 1.8006e+08 |
| mercury / M06 Electrolysis vessel with replaceable liner | M06-04 insulation box (Alumina) | 0 / 0 | 1,800 | 475 | 855,000 | Mercury 100% | 2.193e+08 |
| mercury / M06 Electrolysis vessel with replaceable liner | M06-05 two cooled taps (AlMg) | 0 / 0 | 1,800 | 340 | 612,000 | Mercury 100% | 1.5697e+08 |
| mercury / M06 Electrolysis vessel with replaceable liner | M06-06 base (FeSi) | 0 / 0 | 1,800 | 490 | 882,000 | Mercury 100% | 2.2623e+08 |
| mercury / M07 Hot bus and regulated supply | M07-01 bus (Al99) | 0 / 0 | 1,800 | 410 | 738,000 | Mercury 100% | 1.8929e+08 |
| mercury / M07 Hot bus and regulated supply | M07-02 isolators (Alumina) | 0 / 0 | 1,800 | 75 | 135,000 | Mercury 100% | 34,626,623.3766 |
| mercury / M07 Hot bus and regulated supply | M07-03 rectifier module (purchased machine component) | 0 / 0 | 1,800 | 295 | 531,000 | Mercury 100% | 1.362e+08 |
| mercury / M08 Settler and casting station | M08-01 tundish (Alumina) | 0 / 0 | 1,800 | 390 | 702,000 | Mercury 100% | 1.8006e+08 |
| mercury / M08 Settler and casting station | M08-02 mold and rails (FeSi) | 0 / 0 | 1,800 | 400 | 720,000 | Mercury 100% | 1.8468e+08 |
| mercury / M08 Settler and casting station | M08-03 frame (AlMg) | 0 / 0 | 1,800 | 220 | 396,000 | Mercury 100% | 1.0157e+08 |
| mercury / M08 Settler and casting station | M08-04 actuator and tooling (purchased machine component) | 0 / 0 | 1,800 | 170 | 306,000 | Mercury 100% | 78,487,012.987 |
| mercury / M09 Zone refining and distillation bay | M09-01 trough (Silica) | 0 / 0 | 1,800 | 140 | 252,000 | Mercury 100% | 64,636,363.6364 |
| mercury / M09 Zone refining and distillation bay | M09-02 heater and drive (purchased machine component) | 0 / 0 | 1,800 | 210 | 378,000 | Mercury 100% | 96,954,545.4545 |
| mercury / M09 Zone refining and distillation bay | M09-03 enclosure (AlMg) | 0 / 0 | 1,800 | 270 | 486,000 | Mercury 100% | 1.2466e+08 |
| mercury / M09 Zone refining and distillation bay | M09-04 pump and traps (purchased machine component) | 0 / 0 | 1,800 | 190 | 342,000 | Mercury 100% | 87,720,779.2208 |
| mercury / M09 Zone refining and distillation bay | M09-05 bed (FeSi) | 0 / 0 | 1,800 | 230 | 414,000 | Mercury 100% | 1.0619e+08 |
| mercury / M10 Gas trap and oxygen manifold | M10-01 trap housings (AlMg) | 0 / 0 | 1,800 | 200 | 360,000 | Mercury 100% | 92,337,662.3377 |
| mercury / M10 Gas trap and oxygen manifold | M10-02 filter ceramics (Alumina) | 0 / 0 | 1,800 | 75 | 135,000 | Mercury 100% | 34,626,623.3766 |
| mercury / M10 Gas trap and oxygen manifold | M10-03 valve analysis and seals (purchased machine component) | 0 / 0 | 1,800 | 125 | 225,000 | Mercury 100% | 57,711,038.961 |
| mercury / M11 Strip caster and finishing rollers | M11-01 two hollow work rolls (FeSi) | 0 / 0 | 1,800 | 380 | 684,000 | Mercury 100% | 1.7544e+08 |
| mercury / M11 Strip caster and finishing rollers | M11-02 frame (AlMg) | 0 / 0 | 1,800 | 320 | 576,000 | Mercury 100% | 1.4774e+08 |
| mercury / M11 Strip caster and finishing rollers | M11-03 feed die (Alumina) | 0 / 0 | 1,800 | 180 | 324,000 | Mercury 100% | 83,103,896.1039 |
| mercury / M11 Strip caster and finishing rollers | M11-04 gap gauge drive bearings (purchased machine component) | 0 / 0 | 1,800 | 170 | 306,000 | Mercury 100% | 78,487,012.987 |
| mercury / M12 Si layer deposition and anneal chamber | M12-01 ribbed shell and bed (AlMg) | 0 / 0 | 1,800 | 690 | 1,242,000 | Mercury 100% | 3.1856e+08 |
| mercury / M12 Si layer deposition and anneal chamber | M12-02 six carrier rollers (FeSi) | 0 / 0 | 1,800 | 156 | 280,800 | Mercury 100% | 72,023,376.6234 |
| mercury / M12 Si layer deposition and anneal chamber | M12-03 platen (Silica) | 0 / 0 | 1,800 | 240 | 432,000 | Mercury 100% | 1.1081e+08 |
| mercury / M12 Si layer deposition and anneal chamber | M12-04 two deposition heads (purchased machine component) | 0 / 0 | 1,800 | 310 | 558,000 | Mercury 100% | 1.4312e+08 |
| mercury / M12 Si layer deposition and anneal chamber | M12-05 tension and inspection (purchased machine component) | 0 / 0 | 1,800 | 154 | 277,200 | Mercury 100% | 71,100,000 |
| mercury / M13 Mask aligner contact and bond station | M13-01 stage (AlMg) | 0 / 0 | 1,800 | 260 | 468,000 | Mercury 100% | 1.2004e+08 |
| mercury / M13 Mask aligner contact and bond station | M13-02 optical bench (Silica) | 0 / 0 | 1,800 | 120 | 216,000 | Mercury 100% | 55,402,597.4026 |
| mercury / M13 Mask aligner contact and bond station | M13-03 aligner and masks (purchased machine component) | 0 / 0 | 1,800 | 240 | 432,000 | Mercury 100% | 1.1081e+08 |
| mercury / M14 Extrusion and tube seam former | M14-01 bed (AlMg) | 0 / 0 | 1,800 | 340 | 612,000 | Mercury 100% | 1.5697e+08 |
| mercury / M14 Extrusion and tube seam former | M14-02 tools (FeSi) | 0 / 0 | 1,800 | 245 | 441,000 | Mercury 100% | 1.1311e+08 |
| mercury / M14 Extrusion and tube seam former | M14-03 actuation and gauges (purchased machine component) | 0 / 0 | 1,800 | 175 | 315,000 | Mercury 100% | 80,795,454.5455 |
| mercury / M15 Glass draw and cut line | M15-01 frame (AlMg) | 0 / 0 | 1,800 | 200 | 360,000 | Mercury 100% | 92,337,662.3377 |
| mercury / M15 Glass draw and cut line | M15-02 hot trough (Alumina) | 0 / 0 | 1,800 | 150 | 270,000 | Mercury 100% | 69,253,246.7532 |
| mercury / M15 Glass draw and cut line | M15-03 cutter and drive (purchased machine component) | 0 / 0 | 1,800 | 170 | 306,000 | Mercury 100% | 78,487,012.987 |
| mercury / M16 Filtered load-lock and pump | M16-01 pump casing (AlMg) | 0 / 0 | 1,800 | 115 | 207,000 | Mercury 100% | 53,094,155.8442 |
| mercury / M16 Filtered load-lock and pump | M16-02 liners (Alumina) | 0 / 0 | 1,800 | 45 | 81,000 | Mercury 100% | 20,775,974.026 |
| mercury / M16 Filtered load-lock and pump | M16-03 pump and filters (purchased machine component) | 0 / 0 | 1,800 | 90 | 162,000 | Mercury 100% | 41,551,948.0519 |
| mercury / M17 Tile packaging and inspection cell | M17-01 table and enclosure (AlMg) | 0 / 0 | 1,800 | 330 | 594,000 | Mercury 100% | 1.5236e+08 |
| mercury / M17 Tile packaging and inspection cell | M17-02 pick head (purchased machine component) | 0 / 0 | 1,800 | 105 | 189,000 | Mercury 100% | 48,477,272.7273 |
| mercury / M17 Tile packaging and inspection cell | M17-03 metrology optics (purchased machine component) | 0 / 0 | 1,800 | 85 | 153,000 | Mercury 100% | 39,243,506.4935 |
| mercury / M17 Tile packaging and inspection cell | M17-04 fixtures (AlMg) | 0 / 0 | 1,800 | 100 | 180,000 | Mercury 100% | 46,168,831.1688 |
| mercury / M17 Tile packaging and inspection cell | M17-05 controller (purchased machine component) | 0 / 0 | 1,800 | 60 | 108,000 | Mercury 100% | 27,701,298.7013 |
| mercury / M18 Assembly arm on gantry | M18-01 gantry (AlMg) | 0 / 0 | 1,800 | 480 | 864,000 | Mercury 100% | 2.2161e+08 |
| mercury / M18 Assembly arm on gantry | M18-02 rails and joints (FeSi) | 0 / 0 | 1,800 | 260 | 468,000 | Mercury 100% | 1.2004e+08 |
| mercury / M18 Assembly arm on gantry | M18-03 servos and control (purchased machine component) | 0 / 0 | 1,800 | 240 | 432,000 | Mercury 100% | 1.1081e+08 |
| mercury / M19 Vacuum thermal and electrical test chamber | M19-01 vessel (AlMg) | 0 / 0 | 900 | 1,100 | 990,000 | Mercury 100% | 2.5393e+08 |
| mercury / M19 Vacuum thermal and electrical test chamber | M19-02 windows (Silica) | 0 / 0 | 900 | 210 | 189,000 | Mercury 100% | 48,477,272.7273 |
| mercury / M19 Vacuum thermal and electrical test chamber | M19-03 pumps gauges and calibration (purchased machine component) | 0 / 0 | 900 | 450 | 405,000 | Mercury 100% | 1.0388e+08 |
| mercury / M20 Folding and cassette fixture | M20-01 folding jig (AlMg) | 0 / 0 | 1,800 | 370 | 666,000 | Mercury 100% | 1.7082e+08 |
| mercury / M20 Folding and cassette fixture | M20-02 pads (Alumina) | 0 / 0 | 1,800 | 85 | 153,000 | Mercury 100% | 39,243,506.4935 |
| mercury / M20 Folding and cassette fixture | M20-03 positioners (purchased machine component) | 0 / 0 | 1,800 | 125 | 225,000 | Mercury 100% | 57,711,038.961 |
| mercury / M21 Optical checkout and leak cart | M21-01 table (AlMg) | 0 / 0 | 1,800 | 180 | 324,000 | Mercury 100% | 83,103,896.1039 |
| mercury / M21 Optical checkout and leak cart | M21-02 optical blocks (Silica) | 0 / 0 | 1,800 | 45 | 81,000 | Mercury 100% | 20,775,974.026 |
| mercury / M21 Optical checkout and leak cart | M21-03 spectrometer and leak head (purchased machine component) | 0 / 0 | 1,800 | 155 | 279,000 | Mercury 100% | 71,561,688.3117 |
| mercury / M22 Articulated PV wing | M22-01 silicon absorber strips (Si) | 0 / 0 | 72,000 | 20 | 1,440,000 | Mercury 100% | 3.6935e+08 |
| mercury / M22 Articulated PV wing | M22-02 front glass (Silica) | 0 / 0 | 72,000 | 45 | 3,240,000 | Mercury 100% | 8.3104e+08 |
| mercury / M22 Articulated PV wing | M22-03 contact and dopant kit (purchased machine component) | 0 / 0 | 72,000 | 10 | 720,000 | Mercury 100% | 1.8468e+08 |
| mercury / M22 Articulated PV wing | M22-04 two rib frames (AlMg) | 0 / 0 | 72,000 | 36 | 2,592,000 | Mercury 100% | 6.6483e+08 |
| mercury / M22 Articulated PV wing | M22-05 gimbal drive (purchased machine component) | 0 / 0 | 72,000 | 18 | 1,296,000 | Mercury 100% | 3.3242e+08 |
| mercury / M22 Articulated PV wing | M22-06 branch harness (Al99) | 0 / 0 | 72,000 | 9 | 648,000 | Mercury 100% | 1.6621e+08 |
| mercury / M23 Field inverter and harness | M23-01 housing and bus (AlMg) | 0 / 0 | 7,200 | 120 | 864,000 | Mercury 100% | 2.2161e+08 |
| mercury / M23 Field inverter and harness | M23-02 isolation ceramics (Alumina) | 0 / 0 | 7,200 | 35 | 252,000 | Mercury 100% | 64,636,363.6364 |
| mercury / M23 Field inverter and harness | M23-03 inverter and protection (purchased machine component) | 0 / 0 | 7,200 | 125 | 900,000 | Mercury 100% | 2.3084e+08 |
| mercury / M24 Survival battery drawer | M24-01 drawer (AlMg) | 0 / 0 | 7,200 | 50 | 360,000 | Mercury 100% | 92,337,662.3377 |
| mercury / M24 Survival battery drawer | M24-02 cells BMS and heaters (purchased machine component) | 0 / 0 | 7,200 | 190 | 1,368,000 | Mercury 100% | 3.5088e+08 |
| mercury / M25 Power trunks and disconnects | M25-01 conductor (Al99) | 0 / 0 | 9,000 | 115 | 1,035,000 | Mercury 100% | 2.6547e+08 |
| mercury / M25 Power trunks and disconnects | M25-02 standoffs (Alumina) | 0 / 0 | 9,000 | 35 | 315,000 | Mercury 100% | 80,795,454.5455 |
| mercury / M25 Power trunks and disconnects | M25-03 disconnect and insulation (purchased machine component) | 0 / 0 | 9,000 | 30 | 270,000 | Mercury 100% | 69,253,246.7532 |
| mercury / M26 Process radiator panels | M26-01 channel skin and frame (AlMg) | 0 / 0 | 36,000 | 99 | 3,564,000 | Mercury 100% | 9.1414e+08 |
| mercury / M26 Process radiator panels | M26-02 couplings (purchased machine component) | 0 / 0 | 36,000 | 15 | 540,000 | Mercury 100% | 1.3851e+08 |
| mercury / M26 Process radiator panels | M26-03 finish (Alumina) | 0 / 0 | 36,000 | 4 | 144,000 | Mercury 100% | 36,935,064.9351 |
| mercury / M27 Clean-room radiator panels | M27-01 channel skin and frame (AlMg) | 0 / 0 | 18,000 | 148 | 2,664,000 | Mercury 100% | 6.833e+08 |
| mercury / M27 Clean-room radiator panels | M27-02 couplings (purchased machine component) | 0 / 0 | 18,000 | 20 | 360,000 | Mercury 100% | 92,337,662.3377 |
| mercury / M27 Clean-room radiator panels | M27-03 finish (Alumina) | 0 / 0 | 18,000 | 6 | 108,000 | Mercury 100% | 27,701,298.7013 |
| mercury / M28 Drainback pumps and accumulators | M28-01 pressure shell (AlMg) | 0 / 0 | 3,600 | 205 | 738,000 | Mercury 100% | 1.8929e+08 |
| mercury / M28 Drainback pumps and accumulators | M28-02 mounts (FeSi) | 0 / 0 | 3,600 | 65 | 234,000 | Mercury 100% | 60,019,480.5195 |
| mercury / M28 Drainback pumps and accumulators | M28-03 pump seals and coolant (purchased machine component) | 0 / 0 | 3,600 | 150 | 540,000 | Mercury 100% | 1.3851e+08 |
| mercury / M29 Shade baffle and piping cassettes | M29-01 baffle and pipes (AlMg) | 0 / 0 | 5,400 | 205 | 1,107,000 | Mercury 100% | 2.8394e+08 |
| mercury / M29 Shade baffle and piping cassettes | M29-02 ceramic feet (Alumina) | 0 / 0 | 5,400 | 35 | 189,000 | Mercury 100% | 48,477,272.7273 |
| mercury / M29 Shade baffle and piping cassettes | M29-03 couplings and coating (purchased machine component) | 0 / 0 | 5,400 | 30 | 162,000 | Mercury 100% | 41,551,948.0519 |
| mercury / M30 Machine tool and additive repair bed | M30-01 bed ways and clamping (FeSi) | 0 / 0 | 1,800 | 780 | 1,404,000 | Mercury 100% | 3.6012e+08 |
| mercury / M30 Machine tool and additive repair bed | M30-02 frame and carriage (AlMg) | 0 / 0 | 1,800 | 410 | 738,000 | Mercury 100% | 1.8929e+08 |
| mercury / M30 Machine tool and additive repair bed | M30-03 precision spindle and control (purchased machine component) | 0 / 0 | 1,800 | 470 | 846,000 | Mercury 100% | 2.1699e+08 |
| mercury / M31 Reference metrology and controllers | M31-01 rack (AlMg) | 0 / 0 | 1,800 | 180 | 324,000 | Mercury 100% | 83,103,896.1039 |
| mercury / M31 Reference metrology and controllers | M31-02 datum block (Silica) | 0 / 0 | 1,800 | 85 | 153,000 | Mercury 100% | 39,243,506.4935 |
| mercury / M31 Reference metrology and controllers | M31-03 clock reference computer (purchased machine component) | 0 / 0 | 1,800 | 335 | 603,000 | Mercury 100% | 1.5467e+08 |
| mercury / M32 Utility and consumables skids | M32-01 frame (AlMg) | 0 / 0 | 2,700 | 330 | 891,000 | Mercury 100% | 2.2854e+08 |
| mercury / M32 Utility and consumables skids | M32-02 process vessel (Silica) | 0 / 0 | 2,700 | 165 | 445,500 | Mercury 100% | 1.1427e+08 |
| mercury / M32 Utility and consumables skids | M32-03 supplies (purchased machine component) | 0 / 0 | 2,700 | 165 | 445,500 | Mercury 100% | 1.1427e+08 |
| mercury / M33 Unpressurized hall shell and sunshade | M33-01 truss (AlMg) | 0 / 0 | 5,400 | 390 | 2,106,000 | Mercury 100% | 5.4018e+08 |
| mercury / M33 Unpressurized hall shell and sunshade | M33-02 cloth panels (Silica) | 0 / 0 | 5,400 | 140 | 756,000 | Mercury 100% | 1.9391e+08 |
| mercury / M33 Unpressurized hall shell and sunshade | M33-03 anchors seals and foil (purchased machine component) | 0 / 0 | 5,400 | 90 | 486,000 | Mercury 100% | 1.2466e+08 |
| mercury / M34 Service crane and leveling rover | M34-01 boom (AlMg) | 0 / 0 | 1,800 | 720 | 1,296,000 | Mercury 100% | 3.3242e+08 |
| mercury / M34 Service crane and leveling rover | M34-02 joints tracks and base (FeSi) | 0 / 0 | 1,800 | 500 | 900,000 | Mercury 100% | 2.3084e+08 |
| mercury / M34 Service crane and leveling rover | M34-03 drive hoist controls (purchased machine component) | 0 / 0 | 1,800 | 430 | 774,000 | Mercury 100% | 1.9853e+08 |
| mercury / M35 Survey and power anchors | M35-01 mast (AlMg) | 0 / 0 | 18,000 | 14 | 252,000 | Mercury 100% | 64,636,363.6364 |
| mercury / M35 Survey and power anchors | M35-02 foot (Alumina) | 0 / 0 | 18,000 | 29 | 522,000 | Mercury 100% | 1.3389e+08 |
| mercury / M35 Survey and power anchors | M35-03 survey head (purchased machine component) | 0 / 0 | 18,000 | 6 | 108,000 | Mercury 100% | 27,701,298.7013 |
| mercury / M36 Freight staging enclosure | M36-01 frame (AlMg) | 0 / 0 | 1,800 | 1,100 | 1,980,000 | Mercury 100% | 5.0786e+08 |
| mercury / M36 Freight staging enclosure | M36-02 deck (Alumina) | 0 / 0 | 1,800 | 570 | 1,026,000 | Mercury 100% | 2.6316e+08 |
| mercury / M36 Freight staging enclosure | M36-03 door rollers and seals (purchased machine component) | 0 / 0 | 1,800 | 230 | 414,000 | Mercury 100% | 1.0619e+08 |
| mercury / M37 Handling lift and cradle | M37-01 lift frame (AlMg) | 0 / 0 | 1,800 | 1,060 | 1,908,000 | Mercury 100% | 4.8939e+08 |
| mercury / M37 Handling lift and cradle | M37-02 hoist rails (FeSi) | 0 / 0 | 1,800 | 750 | 1,350,000 | Mercury 100% | 3.4627e+08 |
| mercury / M37 Handling lift and cradle | M37-03 drives brakes sensors (purchased machine component) | 0 / 0 | 1,800 | 440 | 792,000 | Mercury 100% | 2.0314e+08 |
| mercury / M38 Weighing bay and service fixtures | M38-01 frame (AlMg) | 0 / 0 | 2,700 | 450 | 1,215,000 | Mercury 100% | 3.1164e+08 |
| mercury / M38 Weighing bay and service fixtures | M38-02 ceramic feet (Alumina) | 0 / 0 | 2,700 | 210 | 567,000 | Mercury 100% | 1.4543e+08 |
| mercury / M38 Weighing bay and service fixtures | M38-03 load cells and controls (purchased machine component) | 0 / 0 | 2,700 | 240 | 648,000 | Mercury 100% | 1.6621e+08 |
| mercury / M39 Rotating spares fixtures and stores | M39-01 fixtures (AlMg) | 0 / 0 | 6,300 | 280 | 1,764,000 | Mercury 100% | 4.5245e+08 |
| mercury / M39 Rotating spares fixtures and stores | M39-02 tool blanks (FeSi) | 0 / 0 | 6,300 | 140 | 882,000 | Mercury 100% | 2.2623e+08 |
| mercury / M39 Rotating spares fixtures and stores | M39-03 initial service stores (purchased machine component) | 0 / 0 | 6,300 | 280 | 1,764,000 | Mercury 100% | 4.5245e+08 |
| mercury / M40 Thermal vault liner and charging loop | M40-01 shell (AlMg) | 0 / 0 | 900 | 360 | 324,000 | Mercury 100% | 83,103,896.1039 |
| mercury / M40 Thermal vault liner and charging loop | M40-02 feet (Alumina) | 0 / 0 | 900 | 95 | 85,500 | Mercury 100% | 21,930,194.8052 |
| mercury / M40 Thermal vault liner and charging loop | M40-03 blanket isolation valves and loop (purchased machine component) | 0 / 0 | 900 | 245 | 220,500 | Mercury 100% | 56,556,818.1818 |
| mercury / Local remanufacture and quality | precision grinder and tracer (Fe-Si base, Al ways, purchased spindle and scales) | 0 / 0 | 400 | 2,000 | 800,000 | Mercury 100% | 2.0519e+08 |
| mercury / Local remanufacture and quality | vacuum refining and sheet line (oxide lining, Al shell, imported hot face) | 0 / 0 | 400 | 3,000 | 1,200,000 | Mercury 100% | 3.0779e+08 |
| mercury / Local remanufacture and quality | anneal, contact and inspection line (ceramic deck, Al enclosure, glass, purchased instrumentation) | 0 / 0 | 200 | 4,000 | 800,000 | Mercury 100% | 2.0519e+08 |
| mercury / Local remanufacture and quality | assay benches and controls (Al frame, supplied assay heads and standards) | 0 / 0 | 400 | 500 | 200,000 | Mercury 100% | 51,298,701.2987 |
| mercury / Electrical and heat services | solar rack (Si, glass, Al and packaged drives) | 0 / 0 | 2,000 | 400 | 800,000 | Mercury 100% | 2.0519e+08 |
| mercury / Electrical and heat services | shielded cooling panel (Al channels, ceramic face, fluid and manifold) | 0 / 0 | 2,000 | 400 | 800,000 | Mercury 100% | 2.0519e+08 |
| mercury / Electrical and heat services | pump and shade station (Al baffle, ceramic feet, imported pumps) | 0 / 0 | 400 | 1,000 | 400,000 | Mercury 100% | 1.026e+08 |
| mercury / Electrical and heat services | bus isolation and power equipment (Al conductors, ceramic bushings, purchased switches) | 0 / 0 | 400 | 1,000 | 400,000 | Mercury 100% | 1.026e+08 |
| mercury / Cargo and orbital transfer support | covered receiving and inspection bay (Al frame, ceramic supports, glass isolation) | 0 / 0 | 200 | 6,000 | 1,200,000 | Mercury 100% | 3.0779e+08 |
| mercury / Cargo and orbital transfer support | cargo handling and metrology cart (Al frame, Fe rails, purchased drive and instruments) | 0 / 0 | 400 | 2,000 | 800,000 | Mercury 100% | 2.0519e+08 |
| mercury / Cargo and orbital transfer support | return-goods and critical spares store (Al racks, oxide footing, purchased seals) | 0 / 0 | 200 | 3,000 | 600,000 | Mercury 100% | 1.539e+08 |
| mercury / Cargo and orbital transfer support | utility trenches and powered connectors (Al conductors, ceramic ducts, purchased control boxes) | 0 / 0 | 400 | 1,500 | 600,000 | Mercury 100% | 1.539e+08 |
| mercury / District civil works | maintenance gantry (Al truss, Fe tooling, purchased actuators) | 0 / 0 | 200 | 3,500 | 700,000 | Mercury 100% | 1.7955e+08 |
| mercury / District civil works | structural supports and service stock (Al and oxide stock with bought fasteners) | 0 / 0 | 200 | 3,500 | 700,000 | Mercury 100% | 1.7955e+08 |
| mercury / industrial power park | 100 m² solar racks (Si/glass and Al, switched local branches) | 0 / 0 | 160,000 | 360 | 57,600,000 | Mercury 100% | 1.4774e+10 |
| mercury / industrial power park | hot radiator cassettes (Al channels, emissive ceramic, fluid) | 0 / 0 | 80,000 | 410 | 32,800,000 | Mercury 100% | 8.413e+09 |
| mercury / industrial power park | cold radiator cassettes (Al channels, emissive ceramic, fluid) | 0 / 0 | 160,000 | 410 | 65,600,000 | Mercury 100% | 1.6826e+10 |
| mercury / industrial power park | thermal shades, pump and header skids (Al foils and pipe, purchased pumps) | 0 / 0 | 8,000 | 2,200 | 17,600,000 | Mercury 100% | 4.5143e+09 |
| mercury / industrial power park | DC and service substation (Al bus, ceramic insulation, purchased devices) | 0 / 0 | 3,200 | 4,500 | 14,400,000 | Mercury 100% | 3.6935e+09 |
| mercury / specialty works | wafer and deposition tool string (SiC/quartz process chambers, Fe frames, vacuum equipment) | 0 / 0 | 20 | 180,000 | 3,600,000 | Mercury 100% | 9.2338e+08 |
| mercury / specialty works | patterning, implantation and metrology string (precision optics, isolation beds, controls) | 0 / 0 | 20 | 160,000 | 3,200,000 | Mercury 100% | 8.2078e+08 |
| mercury / specialty works | separation, water recovery and gas cleanup block (oxide beds, retorts, Al/steel tanks, seals) | 0 / 0 | 20 | 240,000 | 4,800,000 | Mercury 100% | 1.2312e+09 |
| mercury / specialty works | packaging, board assembly and die-sort line (Al/ceramic jigs and precision heads) | 0 / 0 | 20 | 140,000 | 2,800,000 | Mercury 100% | 7.1818e+08 |
| mercury / specialty works | clean enclosure, utility and chemical reclaim (Al frames, glass, pumps, recycle and abatement) | 0 / 0 | 20 | 280,000 | 5,600,000 | Mercury 100% | 1.4364e+09 |

### mercury_all_local_port


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mercury / Surface freight service | Port capital allowance (unitemized capital) | 0 / 0 | 1 | 10,000,000 | 10,000,000 | Mercury 100% | 2.5e+09 |

### mercury_regional_district


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mercury / M01 Opposed-drum digger | M01-01 frame (AlMg) | 0 / 0 | 1,800 | 260 | 468,000 | Mercury 100% | 1.17e+08 |
| mercury / M01 Opposed-drum digger | M01-02 two drums (FeSi) | 0 / 0 | 1,800 | 280 | 504,000 | Mercury 100% | 1.26e+08 |
| mercury / M01 Opposed-drum digger | M01-03 four traction pods (purchased machine component) | 0 / 0 | 1,800 | 248 | 446,400 | Mercury 32%, unassigned 68% | 1.116e+08 |
| mercury / M01 Opposed-drum digger | M01-04 hopper (AlMg) | 0 / 0 | 1,800 | 122 | 219,600 | Mercury 100% | 54,900,000 |
| mercury / M01 Opposed-drum digger | M01-05 drive controller battery (purchased machine component) | 0 / 0 | 1,800 | 140 | 252,000 | unassigned 100% | 63,000,000 |
| mercury / M02 Haul cart with covered hopper | M02-01 hopper and chassis (AlMg) | 0 / 0 | 2,700 | 450 | 1,215,000 | Mercury 100% | 3.0375e+08 |
| mercury / M02 Haul cart with covered hopper | M02-02 track shoes (FeSi) | 0 / 0 | 2,700 | 130 | 351,000 | Mercury 100% | 87,750,000 |
| mercury / M02 Haul cart with covered hopper | M02-03 drive and encoder (purchased machine component) | 0 / 0 | 2,700 | 180 | 486,000 | unassigned 100% | 1.215e+08 |
| mercury / M03 Jaw mill and screen | M03-01 mill shell (AlMg) | 0 / 0 | 1,800 | 470 | 846,000 | Mercury 100% | 2.115e+08 |
| mercury / M03 Jaw mill and screen | M03-02 replaceable jaw (Alumina) | 0 / 0 | 1,800 | 360 | 648,000 | Mercury 100% | 1.62e+08 |
| mercury / M03 Jaw mill and screen | M03-03 crusher shaft (FeSi) | 0 / 0 | 1,800 | 290 | 522,000 | Mercury 100% | 1.305e+08 |
| mercury / M03 Jaw mill and screen | M03-04 drive bearing and screen (purchased machine component) | 0 / 0 | 1,800 | 260 | 468,000 | Mercury 40%, unassigned 60% | 1.17e+08 |
| mercury / M04 Weigh feeder and dust enclosure | M04-01 duct (AlMg) | 0 / 0 | 1,800 | 400 | 720,000 | Mercury 100% | 1.8e+08 |
| mercury / M04 Weigh feeder and dust enclosure | M04-02 ceramic lining (Silica) | 0 / 0 | 1,800 | 100 | 180,000 | Mercury 100% | 45,000,000 |
| mercury / M04 Weigh feeder and dust enclosure | M04-03 load cell seals and drive (purchased machine component) | 0 / 0 | 1,800 | 130 | 234,000 | unassigned 100% | 58,500,000 |
| mercury / M05 Sealed de-volatilizer and condenser | M05-01 retort (Magnesia) | 0 / 0 | 1,800 | 430 | 774,000 | Mercury 100% | 1.935e+08 |
| mercury / M05 Sealed de-volatilizer and condenser | M05-02 furnace casing (AlMg) | 0 / 0 | 1,800 | 280 | 504,000 | Mercury 100% | 1.26e+08 |
| mercury / M05 Sealed de-volatilizer and condenser | M05-03 trap pair (Silica) | 0 / 0 | 1,800 | 150 | 270,000 | Mercury 100% | 67,500,000 |
| mercury / M05 Sealed de-volatilizer and condenser | M05-04 lock drive and assay manifold (purchased machine component) | 0 / 0 | 1,800 | 290 | 522,000 | Mercury 25%, unassigned 75% | 1.305e+08 |
| mercury / M06 Electrolysis vessel with replaceable liner | M06-01 hot liner (Magnesia) | 0 / 0 | 1,800 | 850 | 1,530,000 | Mercury 100% | 3.825e+08 |
| mercury / M06 Electrolysis vessel with replaceable liner | M06-02 cold shell (FeSi) | 0 / 0 | 1,800 | 655 | 1,179,000 | Mercury 100% | 2.9475e+08 |
| mercury / M06 Electrolysis vessel with replaceable liner | M06-03 electrode lid and inserts (purchased machine component) | 0 / 0 | 1,800 | 390 | 702,000 | Mercury 45%, unassigned 55% | 1.755e+08 |
| mercury / M06 Electrolysis vessel with replaceable liner | M06-04 insulation box (Alumina) | 0 / 0 | 1,800 | 475 | 855,000 | Mercury 100% | 2.1375e+08 |
| mercury / M06 Electrolysis vessel with replaceable liner | M06-05 two cooled taps (AlMg) | 0 / 0 | 1,800 | 340 | 612,000 | Mercury 100% | 1.53e+08 |
| mercury / M06 Electrolysis vessel with replaceable liner | M06-06 base (FeSi) | 0 / 0 | 1,800 | 490 | 882,000 | Mercury 100% | 2.205e+08 |
| mercury / M07 Hot bus and regulated supply | M07-01 bus (Al99) | 0 / 0 | 1,800 | 410 | 738,000 | Mercury 100% | 1.845e+08 |
| mercury / M07 Hot bus and regulated supply | M07-02 isolators (Alumina) | 0 / 0 | 1,800 | 75 | 135,000 | Mercury 100% | 33,750,000 |
| mercury / M07 Hot bus and regulated supply | M07-03 rectifier module (purchased machine component) | 0 / 0 | 1,800 | 295 | 531,000 | unassigned 100% | 1.3275e+08 |
| mercury / M08 Settler and casting station | M08-01 tundish (Alumina) | 0 / 0 | 1,800 | 390 | 702,000 | Mercury 100% | 1.755e+08 |
| mercury / M08 Settler and casting station | M08-02 mold and rails (FeSi) | 0 / 0 | 1,800 | 400 | 720,000 | Mercury 100% | 1.8e+08 |
| mercury / M08 Settler and casting station | M08-03 frame (AlMg) | 0 / 0 | 1,800 | 220 | 396,000 | Mercury 100% | 99,000,000 |
| mercury / M08 Settler and casting station | M08-04 actuator and tooling (purchased machine component) | 0 / 0 | 1,800 | 170 | 306,000 | Mercury 33%, unassigned 67% | 76,500,000 |
| mercury / M09 Zone refining and distillation bay | M09-01 trough (Silica) | 0 / 0 | 1,800 | 140 | 252,000 | Mercury 100% | 63,000,000 |
| mercury / M09 Zone refining and distillation bay | M09-02 heater and drive (purchased machine component) | 0 / 0 | 1,800 | 210 | 378,000 | unassigned 100% | 94,500,000 |
| mercury / M09 Zone refining and distillation bay | M09-03 enclosure (AlMg) | 0 / 0 | 1,800 | 270 | 486,000 | Mercury 100% | 1.215e+08 |
| mercury / M09 Zone refining and distillation bay | M09-04 pump and traps (purchased machine component) | 0 / 0 | 1,800 | 190 | 342,000 | Mercury 22%, unassigned 78% | 85,500,000 |
| mercury / M09 Zone refining and distillation bay | M09-05 bed (FeSi) | 0 / 0 | 1,800 | 230 | 414,000 | Mercury 100% | 1.035e+08 |
| mercury / M10 Gas trap and oxygen manifold | M10-01 trap housings (AlMg) | 0 / 0 | 1,800 | 200 | 360,000 | Mercury 100% | 90,000,000 |
| mercury / M10 Gas trap and oxygen manifold | M10-02 filter ceramics (Alumina) | 0 / 0 | 1,800 | 75 | 135,000 | Mercury 100% | 33,750,000 |
| mercury / M10 Gas trap and oxygen manifold | M10-03 valve analysis and seals (purchased machine component) | 0 / 0 | 1,800 | 125 | 225,000 | unassigned 100% | 56,250,000 |
| mercury / M11 Strip caster and finishing rollers | M11-01 two hollow work rolls (FeSi) | 0 / 0 | 1,800 | 380 | 684,000 | Mercury 100% | 1.71e+08 |
| mercury / M11 Strip caster and finishing rollers | M11-02 frame (AlMg) | 0 / 0 | 1,800 | 320 | 576,000 | Mercury 100% | 1.44e+08 |
| mercury / M11 Strip caster and finishing rollers | M11-03 feed die (Alumina) | 0 / 0 | 1,800 | 180 | 324,000 | Mercury 100% | 81,000,000 |
| mercury / M11 Strip caster and finishing rollers | M11-04 gap gauge drive bearings (purchased machine component) | 0 / 0 | 1,800 | 170 | 306,000 | Mercury 25%, unassigned 75% | 76,500,000 |
| mercury / M12 Si layer deposition and anneal chamber | M12-01 ribbed shell and bed (AlMg) | 0 / 0 | 1,800 | 690 | 1,242,000 | Mercury 100% | 3.105e+08 |
| mercury / M12 Si layer deposition and anneal chamber | M12-02 six carrier rollers (FeSi) | 0 / 0 | 1,800 | 156 | 280,800 | Mercury 100% | 70,200,000 |
| mercury / M12 Si layer deposition and anneal chamber | M12-03 platen (Silica) | 0 / 0 | 1,800 | 240 | 432,000 | Mercury 100% | 1.08e+08 |
| mercury / M12 Si layer deposition and anneal chamber | M12-04 two deposition heads (purchased machine component) | 0 / 0 | 1,800 | 310 | 558,000 | unassigned 100% | 1.395e+08 |
| mercury / M12 Si layer deposition and anneal chamber | M12-05 tension and inspection (purchased machine component) | 0 / 0 | 1,800 | 154 | 277,200 | unassigned 100% | 69,300,000 |
| mercury / M13 Mask aligner contact and bond station | M13-01 stage (AlMg) | 0 / 0 | 1,800 | 260 | 468,000 | Mercury 100% | 1.17e+08 |
| mercury / M13 Mask aligner contact and bond station | M13-02 optical bench (Silica) | 0 / 0 | 1,800 | 120 | 216,000 | Mercury 100% | 54,000,000 |
| mercury / M13 Mask aligner contact and bond station | M13-03 aligner and masks (purchased machine component) | 0 / 0 | 1,800 | 240 | 432,000 | unassigned 100% | 1.08e+08 |
| mercury / M14 Extrusion and tube seam former | M14-01 bed (AlMg) | 0 / 0 | 1,800 | 340 | 612,000 | Mercury 100% | 1.53e+08 |
| mercury / M14 Extrusion and tube seam former | M14-02 tools (FeSi) | 0 / 0 | 1,800 | 245 | 441,000 | Mercury 100% | 1.1025e+08 |
| mercury / M14 Extrusion and tube seam former | M14-03 actuation and gauges (purchased machine component) | 0 / 0 | 1,800 | 175 | 315,000 | Mercury 20%, unassigned 80% | 78,750,000 |
| mercury / M15 Glass draw and cut line | M15-01 frame (AlMg) | 0 / 0 | 1,800 | 200 | 360,000 | Mercury 100% | 90,000,000 |
| mercury / M15 Glass draw and cut line | M15-02 hot trough (Alumina) | 0 / 0 | 1,800 | 150 | 270,000 | Mercury 100% | 67,500,000 |
| mercury / M15 Glass draw and cut line | M15-03 cutter and drive (purchased machine component) | 0 / 0 | 1,800 | 170 | 306,000 | Mercury 22%, unassigned 78% | 76,500,000 |
| mercury / M16 Filtered load-lock and pump | M16-01 pump casing (AlMg) | 0 / 0 | 1,800 | 115 | 207,000 | Mercury 100% | 51,750,000 |
| mercury / M16 Filtered load-lock and pump | M16-02 liners (Alumina) | 0 / 0 | 1,800 | 45 | 81,000 | Mercury 100% | 20,250,000 |
| mercury / M16 Filtered load-lock and pump | M16-03 pump and filters (purchased machine component) | 0 / 0 | 1,800 | 90 | 162,000 | unassigned 100% | 40,500,000 |
| mercury / M17 Tile packaging and inspection cell | M17-01 table and enclosure (AlMg) | 0 / 0 | 1,800 | 330 | 594,000 | Mercury 100% | 1.485e+08 |
| mercury / M17 Tile packaging and inspection cell | M17-02 pick head (purchased machine component) | 0 / 0 | 1,800 | 105 | 189,000 | unassigned 100% | 47,250,000 |
| mercury / M17 Tile packaging and inspection cell | M17-03 metrology optics (purchased machine component) | 0 / 0 | 1,800 | 85 | 153,000 | unassigned 100% | 38,250,000 |
| mercury / M17 Tile packaging and inspection cell | M17-04 fixtures (AlMg) | 0 / 0 | 1,800 | 100 | 180,000 | Mercury 100% | 45,000,000 |
| mercury / M17 Tile packaging and inspection cell | M17-05 controller (purchased machine component) | 0 / 0 | 1,800 | 60 | 108,000 | unassigned 100% | 27,000,000 |
| mercury / M18 Assembly arm on gantry | M18-01 gantry (AlMg) | 0 / 0 | 1,800 | 480 | 864,000 | Mercury 100% | 2.16e+08 |
| mercury / M18 Assembly arm on gantry | M18-02 rails and joints (FeSi) | 0 / 0 | 1,800 | 260 | 468,000 | Mercury 100% | 1.17e+08 |
| mercury / M18 Assembly arm on gantry | M18-03 servos and control (purchased machine component) | 0 / 0 | 1,800 | 240 | 432,000 | Mercury 20%, unassigned 80% | 1.08e+08 |
| mercury / M19 Vacuum thermal and electrical test chamber | M19-01 vessel (AlMg) | 0 / 0 | 900 | 1,100 | 990,000 | Mercury 100% | 2.475e+08 |
| mercury / M19 Vacuum thermal and electrical test chamber | M19-02 windows (Silica) | 0 / 0 | 900 | 210 | 189,000 | Mercury 100% | 47,250,000 |
| mercury / M19 Vacuum thermal and electrical test chamber | M19-03 pumps gauges and calibration (purchased machine component) | 0 / 0 | 900 | 450 | 405,000 | unassigned 100% | 1.0125e+08 |
| mercury / M20 Folding and cassette fixture | M20-01 folding jig (AlMg) | 0 / 0 | 1,800 | 370 | 666,000 | Mercury 100% | 1.665e+08 |
| mercury / M20 Folding and cassette fixture | M20-02 pads (Alumina) | 0 / 0 | 1,800 | 85 | 153,000 | Mercury 100% | 38,250,000 |
| mercury / M20 Folding and cassette fixture | M20-03 positioners (purchased machine component) | 0 / 0 | 1,800 | 125 | 225,000 | unassigned 100% | 56,250,000 |
| mercury / M21 Optical checkout and leak cart | M21-01 table (AlMg) | 0 / 0 | 1,800 | 180 | 324,000 | Mercury 100% | 81,000,000 |
| mercury / M21 Optical checkout and leak cart | M21-02 optical blocks (Silica) | 0 / 0 | 1,800 | 45 | 81,000 | Mercury 100% | 20,250,000 |
| mercury / M21 Optical checkout and leak cart | M21-03 spectrometer and leak head (purchased machine component) | 0 / 0 | 1,800 | 155 | 279,000 | unassigned 100% | 69,750,000 |
| mercury / M22 Articulated PV wing | M22-01 silicon absorber strips (Si) | 0 / 0 | 72,000 | 20 | 1,440,000 | Mercury 100% | 3.6e+08 |
| mercury / M22 Articulated PV wing | M22-02 front glass (Silica) | 0 / 0 | 72,000 | 45 | 3,240,000 | Mercury 100% | 8.1e+08 |
| mercury / M22 Articulated PV wing | M22-03 contact and dopant kit (purchased machine component) | 0 / 0 | 72,000 | 10 | 720,000 | unassigned 100% | 1.8e+08 |
| mercury / M22 Articulated PV wing | M22-04 two rib frames (AlMg) | 0 / 0 | 72,000 | 36 | 2,592,000 | Mercury 100% | 6.48e+08 |
| mercury / M22 Articulated PV wing | M22-05 gimbal drive (purchased machine component) | 0 / 0 | 72,000 | 18 | 1,296,000 | unassigned 100% | 3.24e+08 |
| mercury / M22 Articulated PV wing | M22-06 branch harness (Al99) | 0 / 0 | 72,000 | 9 | 648,000 | Mercury 100% | 1.62e+08 |
| mercury / M23 Field inverter and harness | M23-01 housing and bus (AlMg) | 0 / 0 | 7,200 | 120 | 864,000 | Mercury 100% | 2.16e+08 |
| mercury / M23 Field inverter and harness | M23-02 isolation ceramics (Alumina) | 0 / 0 | 7,200 | 35 | 252,000 | Mercury 100% | 63,000,000 |
| mercury / M23 Field inverter and harness | M23-03 inverter and protection (purchased machine component) | 0 / 0 | 7,200 | 125 | 900,000 | unassigned 100% | 2.25e+08 |
| mercury / M24 Survival battery drawer | M24-01 drawer (AlMg) | 0 / 0 | 7,200 | 50 | 360,000 | Mercury 100% | 90,000,000 |
| mercury / M24 Survival battery drawer | M24-02 cells BMS and heaters (purchased machine component) | 0 / 0 | 7,200 | 190 | 1,368,000 | unassigned 100% | 3.42e+08 |
| mercury / M25 Power trunks and disconnects | M25-01 conductor (Al99) | 0 / 0 | 9,000 | 115 | 1,035,000 | Mercury 100% | 2.5875e+08 |
| mercury / M25 Power trunks and disconnects | M25-02 standoffs (Alumina) | 0 / 0 | 9,000 | 35 | 315,000 | Mercury 100% | 78,750,000 |
| mercury / M25 Power trunks and disconnects | M25-03 disconnect and insulation (purchased machine component) | 0 / 0 | 9,000 | 30 | 270,000 | unassigned 100% | 67,500,000 |
| mercury / M26 Process radiator panels | M26-01 channel skin and frame (AlMg) | 0 / 0 | 36,000 | 99 | 3,564,000 | Mercury 100% | 8.91e+08 |
| mercury / M26 Process radiator panels | M26-02 couplings (purchased machine component) | 0 / 0 | 36,000 | 15 | 540,000 | unassigned 100% | 1.35e+08 |
| mercury / M26 Process radiator panels | M26-03 finish (Alumina) | 0 / 0 | 36,000 | 4 | 144,000 | Mercury 100% | 36,000,000 |
| mercury / M27 Clean-room radiator panels | M27-01 channel skin and frame (AlMg) | 0 / 0 | 18,000 | 148 | 2,664,000 | Mercury 100% | 6.66e+08 |
| mercury / M27 Clean-room radiator panels | M27-02 couplings (purchased machine component) | 0 / 0 | 18,000 | 20 | 360,000 | unassigned 100% | 90,000,000 |
| mercury / M27 Clean-room radiator panels | M27-03 finish (Alumina) | 0 / 0 | 18,000 | 6 | 108,000 | Mercury 100% | 27,000,000 |
| mercury / M28 Drainback pumps and accumulators | M28-01 pressure shell (AlMg) | 0 / 0 | 3,600 | 205 | 738,000 | Mercury 100% | 1.845e+08 |
| mercury / M28 Drainback pumps and accumulators | M28-02 mounts (FeSi) | 0 / 0 | 3,600 | 65 | 234,000 | Mercury 100% | 58,500,000 |
| mercury / M28 Drainback pumps and accumulators | M28-03 pump seals and coolant (purchased machine component) | 0 / 0 | 3,600 | 150 | 540,000 | unassigned 100% | 1.35e+08 |
| mercury / M29 Shade baffle and piping cassettes | M29-01 baffle and pipes (AlMg) | 0 / 0 | 5,400 | 205 | 1,107,000 | Mercury 100% | 2.7675e+08 |
| mercury / M29 Shade baffle and piping cassettes | M29-02 ceramic feet (Alumina) | 0 / 0 | 5,400 | 35 | 189,000 | Mercury 100% | 47,250,000 |
| mercury / M29 Shade baffle and piping cassettes | M29-03 couplings and coating (purchased machine component) | 0 / 0 | 5,400 | 30 | 162,000 | unassigned 100% | 40,500,000 |
| mercury / M30 Machine tool and additive repair bed | M30-01 bed ways and clamping (FeSi) | 0 / 0 | 1,800 | 780 | 1,404,000 | Mercury 100% | 3.51e+08 |
| mercury / M30 Machine tool and additive repair bed | M30-02 frame and carriage (AlMg) | 0 / 0 | 1,800 | 410 | 738,000 | Mercury 100% | 1.845e+08 |
| mercury / M30 Machine tool and additive repair bed | M30-03 precision spindle and control (purchased machine component) | 0 / 0 | 1,800 | 470 | 846,000 | unassigned 100% | 2.115e+08 |
| mercury / M31 Reference metrology and controllers | M31-01 rack (AlMg) | 0 / 0 | 1,800 | 180 | 324,000 | Mercury 100% | 81,000,000 |
| mercury / M31 Reference metrology and controllers | M31-02 datum block (Silica) | 0 / 0 | 1,800 | 85 | 153,000 | Mercury 100% | 38,250,000 |
| mercury / M31 Reference metrology and controllers | M31-03 clock reference computer (purchased machine component) | 0 / 0 | 1,800 | 335 | 603,000 | unassigned 100% | 1.5075e+08 |
| mercury / M32 Utility and consumables skids | M32-01 frame (AlMg) | 0 / 0 | 2,700 | 330 | 891,000 | Mercury 100% | 2.2275e+08 |
| mercury / M32 Utility and consumables skids | M32-02 process vessel (Silica) | 0 / 0 | 2,700 | 165 | 445,500 | Mercury 100% | 1.1138e+08 |
| mercury / M32 Utility and consumables skids | M32-03 supplies (purchased machine component) | 0 / 0 | 2,700 | 165 | 445,500 | unassigned 100% | 1.1138e+08 |
| mercury / M33 Unpressurized hall shell and sunshade | M33-01 truss (AlMg) | 0 / 0 | 5,400 | 390 | 2,106,000 | Mercury 100% | 5.265e+08 |
| mercury / M33 Unpressurized hall shell and sunshade | M33-02 cloth panels (Silica) | 0 / 0 | 5,400 | 140 | 756,000 | Mercury 100% | 1.89e+08 |
| mercury / M33 Unpressurized hall shell and sunshade | M33-03 anchors seals and foil (purchased machine component) | 0 / 0 | 5,400 | 90 | 486,000 | unassigned 100% | 1.215e+08 |
| mercury / M34 Service crane and leveling rover | M34-01 boom (AlMg) | 0 / 0 | 1,800 | 720 | 1,296,000 | Mercury 100% | 3.24e+08 |
| mercury / M34 Service crane and leveling rover | M34-02 joints tracks and base (FeSi) | 0 / 0 | 1,800 | 500 | 900,000 | Mercury 100% | 2.25e+08 |
| mercury / M34 Service crane and leveling rover | M34-03 drive hoist controls (purchased machine component) | 0 / 0 | 1,800 | 430 | 774,000 | unassigned 100% | 1.935e+08 |
| mercury / M35 Survey and power anchors | M35-01 mast (AlMg) | 0 / 0 | 18,000 | 14 | 252,000 | Mercury 100% | 63,000,000 |
| mercury / M35 Survey and power anchors | M35-02 foot (Alumina) | 0 / 0 | 18,000 | 29 | 522,000 | Mercury 100% | 1.305e+08 |
| mercury / M35 Survey and power anchors | M35-03 survey head (purchased machine component) | 0 / 0 | 18,000 | 6 | 108,000 | unassigned 100% | 27,000,000 |
| mercury / M36 Freight staging enclosure | M36-01 frame (AlMg) | 0 / 0 | 1,800 | 1,100 | 1,980,000 | Mercury 100% | 4.95e+08 |
| mercury / M36 Freight staging enclosure | M36-02 deck (Alumina) | 0 / 0 | 1,800 | 570 | 1,026,000 | Mercury 100% | 2.565e+08 |
| mercury / M36 Freight staging enclosure | M36-03 door rollers and seals (purchased machine component) | 0 / 0 | 1,800 | 230 | 414,000 | unassigned 100% | 1.035e+08 |
| mercury / M37 Handling lift and cradle | M37-01 lift frame (AlMg) | 0 / 0 | 1,800 | 1,060 | 1,908,000 | Mercury 100% | 4.77e+08 |
| mercury / M37 Handling lift and cradle | M37-02 hoist rails (FeSi) | 0 / 0 | 1,800 | 750 | 1,350,000 | Mercury 100% | 3.375e+08 |
| mercury / M37 Handling lift and cradle | M37-03 drives brakes sensors (purchased machine component) | 0 / 0 | 1,800 | 440 | 792,000 | unassigned 100% | 1.98e+08 |
| mercury / M38 Weighing bay and service fixtures | M38-01 frame (AlMg) | 0 / 0 | 2,700 | 450 | 1,215,000 | Mercury 100% | 3.0375e+08 |
| mercury / M38 Weighing bay and service fixtures | M38-02 ceramic feet (Alumina) | 0 / 0 | 2,700 | 210 | 567,000 | Mercury 100% | 1.4175e+08 |
| mercury / M38 Weighing bay and service fixtures | M38-03 load cells and controls (purchased machine component) | 0 / 0 | 2,700 | 240 | 648,000 | unassigned 100% | 1.62e+08 |
| mercury / M39 Rotating spares fixtures and stores | M39-01 fixtures (AlMg) | 0 / 0 | 6,300 | 280 | 1,764,000 | Mercury 100% | 4.41e+08 |
| mercury / M39 Rotating spares fixtures and stores | M39-02 tool blanks (FeSi) | 0 / 0 | 6,300 | 140 | 882,000 | Mercury 100% | 2.205e+08 |
| mercury / M39 Rotating spares fixtures and stores | M39-03 initial service stores (purchased machine component) | 0 / 0 | 6,300 | 280 | 1,764,000 | unassigned 100% | 4.41e+08 |
| mercury / M40 Thermal vault liner and charging loop | M40-01 shell (AlMg) | 0 / 0 | 900 | 360 | 324,000 | Mercury 100% | 81,000,000 |
| mercury / M40 Thermal vault liner and charging loop | M40-02 feet (Alumina) | 0 / 0 | 900 | 95 | 85,500 | Mercury 100% | 21,375,000 |
| mercury / M40 Thermal vault liner and charging loop | M40-03 blanket isolation valves and loop (purchased machine component) | 0 / 0 | 900 | 245 | 220,500 | unassigned 100% | 55,125,000 |
| mercury / Local remanufacture and quality | precision grinder and tracer (Fe-Si base, Al ways, purchased spindle and scales) | 0 / 0 | 400 | 2,000 | 800,000 | Mercury 78%, unassigned 22% | 2e+08 |
| mercury / Local remanufacture and quality | vacuum refining and sheet line (oxide lining, Al shell, imported hot face) | 0 / 0 | 400 | 3,000 | 1,200,000 | Mercury 80%, unassigned 20% | 3e+08 |
| mercury / Local remanufacture and quality | anneal, contact and inspection line (ceramic deck, Al enclosure, glass, purchased instrumentation) | 0 / 0 | 200 | 4,000 | 800,000 | Mercury 72%, unassigned 28% | 2e+08 |
| mercury / Local remanufacture and quality | assay benches and controls (Al frame, supplied assay heads and standards) | 0 / 0 | 400 | 500 | 200,000 | Mercury 30%, unassigned 70% | 50,000,000 |
| mercury / Electrical and heat services | solar rack (Si, glass, Al and packaged drives) | 0 / 0 | 2,000 | 400 | 800,000 | Mercury 82%, unassigned 18% | 2e+08 |
| mercury / Electrical and heat services | shielded cooling panel (Al channels, ceramic face, fluid and manifold) | 0 / 0 | 2,000 | 400 | 800,000 | Mercury 90%, unassigned 10% | 2e+08 |
| mercury / Electrical and heat services | pump and shade station (Al baffle, ceramic feet, imported pumps) | 0 / 0 | 400 | 1,000 | 400,000 | Mercury 70%, unassigned 30% | 1e+08 |
| mercury / Electrical and heat services | bus isolation and power equipment (Al conductors, ceramic bushings, purchased switches) | 0 / 0 | 400 | 1,000 | 400,000 | Mercury 63%, unassigned 37% | 1e+08 |
| mercury / Cargo and orbital transfer support | covered receiving and inspection bay (Al frame, ceramic supports, glass isolation) | 0 / 0 | 200 | 6,000 | 1,200,000 | Mercury 93%, unassigned 7% | 3e+08 |
| mercury / Cargo and orbital transfer support | cargo handling and metrology cart (Al frame, Fe rails, purchased drive and instruments) | 0 / 0 | 400 | 2,000 | 800,000 | Mercury 77%, unassigned 23% | 2e+08 |
| mercury / Cargo and orbital transfer support | return-goods and critical spares store (Al racks, oxide footing, purchased seals) | 0 / 0 | 200 | 3,000 | 600,000 | Mercury 89%, unassigned 11% | 1.5e+08 |
| mercury / Cargo and orbital transfer support | utility trenches and powered connectors (Al conductors, ceramic ducts, purchased control boxes) | 0 / 0 | 400 | 1,500 | 600,000 | Mercury 83%, unassigned 17% | 1.5e+08 |
| mercury / District civil works | maintenance gantry (Al truss, Fe tooling, purchased actuators) | 0 / 0 | 200 | 3,500 | 700,000 | Mercury 85%, unassigned 15% | 1.75e+08 |
| mercury / District civil works | structural supports and service stock (Al and oxide stock with bought fasteners) | 0 / 0 | 200 | 3,500 | 700,000 | Mercury 94%, unassigned 6% | 1.75e+08 |

### mercury_regional_port


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mercury / Surface freight service | Port capital allowance (unitemized capital) | 0 / 0 | 1 | 10,000,000 | 10,000,000 | Mercury 70%, unassigned 30% | 2.5e+09 |

### regional_generator


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collector / PV cassette | Diced active cells (Si plus silicon inserts) | 0 / 0 | 160,000 | 0.00050328 | 80.5248 | Mercury 99.702%, unassigned 0.298% | 86,306.8652 |
| collector / PV cassette | Segmented cover slips (glass plus board inserts) | 0 / 0 | 160,000 | 0.00045582 | 72.9316 | Mercury 99.8%, unassigned 0.2% | 23,739.8651 |
| collector / PV cassette | Blanket carrier (aluminosilicate plus PI inserts) | 0 / 0 | 100 | 0.5359 | 53.5937 | Mercury 99.4402%, unassigned 0.5598% | 15,078.3071 |
| collector / PV cassette | Cell bond pads (glass plus epoxy inserts) | 0 / 0 | 160,000 | 9.375e-05 | 15 | Mercury 97.4667%, unassigned 2.5333% | 5,029.5152 |
| collector / PV cassette | Rear dielectric emitter (oxide plus coating inserts) | 0 / 0 | 100 | 0.1163 | 11.625 | Mercury 98%, unassigned 2% | 3,728.3688 |
| collector / PV cassette | Serpentine traces (Al plus board inserts) | 0 / 0 | 320,000 | 2.8305e-05 | 9.0575 | Mercury 99.8896%, unassigned 0.1104% | 2,706.9993 |
| collector / PV cassette | Bypass dies with bonds (aluminosilicate plus board inserts) | 0 / 0 | 80,000 | 4.5e-05 | 3.6 | Mercury 63.8889%, unassigned 36.1111% | 39,611.8936 |
| collector / PV cassette | String blocking and fuse (aluminosilicate plus board inserts) | 0 / 0 | 500 | 0.0009 | 0.45 | Mercury 60%, unassigned 40% | 5,471.831 |
| collector / PV cassette | Cassette strain relief and latch (iron plus steel inserts) | 0 / 0 | 100 | 0.1235 | 12.35 | Mercury 98.0769%, unassigned 1.9231% | 3,934.9181 |
| collector / PV cassette | Fold hinge tapes (Al plus PI inserts) | 0 / 0 | 800 | 0.0037 | 3 | Mercury 93.3333%, unassigned 6.6667% | 1,344.914 |
| collector / structure | Wing longitudinal tube segments (Al plus epoxy inserts) | 0 / 0 | 80 | 1.8932 | 151.46 | Mercury 99.7893%, unassigned 0.2107% | 41,166.9891 |
| collector / structure | Deployable battens (Al plus epoxy inserts) | 0 / 0 | 24 | 1.1301 | 27.1212 | Mercury 99.7893%, unassigned 0.2107% | 7,371.5807 |
| collector / structure | Keyed sleeve and captive pin (iron plus steel inserts) | 0 / 0 | 80 | 0.1144 | 9.152 | Mercury 98.0769%, unassigned 1.9231% | 2,915.9814 |
| collector / structure | Perimeter tension cable (iron plus steel inserts) | 0 / 0 | 8 | 1.7919 | 14.3351 | Mercury 98.0769%, unassigned 1.9231% | 4,567.4004 |
| collector / structure | Cross ties (Al plus epoxy inserts) | 0 / 0 | 24 | 0.0608 | 1.458 | Mercury 99.7893%, unassigned 0.2107% | 396.2861 |
| collector / structure | Spring takeup and load cell (aluminosilicate plus board inserts) | 0 / 0 | 16 | 0.35 | 5.6 | Mercury 95%, unassigned 5% | 9,815.3366 |
| collector / structure | Wing root gimbal and bearing (Al plus board inserts) | 0 / 0 | 4 | 5.5 | 22 | Mercury 99.8%, unassigned 0.2% | 7,161.1898 |
| collector / structure | Cant motor encoder and fail-feather spring (iron plus board inserts) | 0 / 0 | 4 | 2.76 | 11.04 | Mercury 96.087%, unassigned 3.913% | 15,782.1598 |
| collector / structure | Deployment drums brakes and ratchets (Al plus board inserts) | 0 / 0 | 8 | 1.8 | 14.4 | Mercury 99.8%, unassigned 0.2% | 4,687.3242 |
| collector / structure | Hub yoke and panel frames (Al plus board inserts) | 0 / 0 | 1 | 34 | 34 | Mercury 99.8%, unassigned 0.2% | 11,067.2934 |
| collector / repair | Grapple sockets and mating guides (iron plus steel inserts) | 0 / 0 | 8 | 0.598 | 4.784 | Mercury 98.0769%, unassigned 1.9231% | 1,524.263 |
| collector / repair | Cassette edge jumper plug (aluminosilicate plus board inserts) | 0 / 0 | 100 | 0.037 | 3.7 | Mercury 95.1351%, unassigned 4.8649% | 6,336.4633 |
| collector / repair | Tether points guide saddles fasteners (iron plus steel inserts) | 0 / 0 | 400 | 0.0234 | 9.36 | Mercury 98.0769%, unassigned 1.9231% | 2,982.2537 |
| collector / generator PMAD | Wing quadrant MPPT power stages (aluminosilicate plus board inserts) | 0 / 0 | 20 | 2.5 | 50 | Mercury 90.8%, unassigned 9.2% | 150,078.2482 |
| collector / generator PMAD | MPPT cold spreaders (Al plus board inserts) | 0 / 0 | 20 | 2.376 | 47.52 | Mercury 99.8%, unassigned 0.2% | 15,468.17 |
| collector / generator PMAD | MPPT radiating fins (Al plus board inserts) | 0 / 0 | 40 | 1.89 | 75.6 | Mercury 99.8%, unassigned 0.2% | 24,608.4523 |
| collector / generator PMAD | MPPT laminated graphite spreader (Al plus epoxy inserts) | 0 / 0 | 40 | 8.1 | 324 | Mercury 99.8765%, unassigned 0.1235% | 87,290.7736 |
| collector / generator PMAD | Local cassette tap pair (Al plus board inserts) | 0 / 0 | 100 | 0.1512 | 15.12 | Mercury 99.8%, unassigned 0.2% | 4,921.6905 |
| collector / generator PMAD | Wing HV trunk pair (Al plus board inserts) | 0 / 0 | 4 | 4.293 | 17.172 | Mercury 99.8%, unassigned 0.2% | 5,589.6342 |
| collector / generator PMAD | Trunk and tap insulation (aluminosilicate plus PI inserts) | 0 / 0 | 1 | 10.2 | 10.2 | Mercury 95.8333%, unassigned 4.1667% | 3,875.5479 |
| collector / generator PMAD | 1 kV rail isolators and bus bars (aluminosilicate plus board inserts) | 0 / 0 | 6 | 1.55 | 9.3 | Mercury 90.3226%, unassigned 9.6774% | 29,234.742 |
| collector / flight services | Flight and power supervision computer (aluminosilicate plus board inserts) | 0 / 0 | 3 | 0.95 | 2.85 | Mercury 29.8246%, unassigned 70.1754% | 60,226.1346 |
| collector / flight services | Star tracker and baffle (aluminosilicate plus board inserts) | 0 / 0 | 2 | 0.85 | 1.7 | Mercury 52.9412%, unassigned 47.0588% | 24,239.4366 |
| collector / flight services | Sun head (aluminosilicate plus board inserts) | 0 / 0 | 8 | 0.038 | 0.304 | Mercury 37.5%, unassigned 62.5% | 5,730.3286 |
| collector / flight services | IMU and holdover clock (aluminosilicate plus board inserts) | 0 / 0 | 2 | 0.29 | 0.58 | Mercury 17.2414%, unassigned 82.7586% | 14,426.6041 |
| collector / flight services | Crosslink transceiver with shutter (aluminosilicate plus board inserts) | 0 / 0 | 2 | 1.4 | 2.8 | Mercury 42.8571%, unassigned 57.1429% | 48,319.2489 |
| collector / flight services | Wheel motor and rotor (iron plus board inserts) | 0 / 0 | 4 | 1.8975 | 7.59 | Mercury 96.087%, unassigned 3.913% | 10,850.2349 |
| collector / flight services | Variable reflectance trim patches (aluminosilicate plus PI inserts) | 0 / 0 | 16 | 0.0972 | 1.5552 | Mercury 16.6667%, unassigned 83.3333% | 3,956.9578 |
| collector / flight services | Battery modules (Al plus LiFePO4 inserts) | 0 / 0 | 4 | 5 | 20 | unassigned 100% | 60,000 |
| collector / flight services | Isolated battery boost and 48 V rails (aluminosilicate plus board inserts) | 0 / 0 | 2 | 1.8 | 3.6 | Mercury 80%, unassigned 20% | 22,366.1972 |
| collector / flight services | Local harness telemetry and heater straps (aluminosilicate plus PI inserts) | 0 / 0 | 8 | 0.324 | 2.592 | Mercury 95.8333%, unassigned 4.1667% | 984.8451 |
| collector / flight services | Bus thermal shield and emitter (Al plus board inserts) | 0 / 0 | 2 | 7 | 14 | Mercury 99.8%, unassigned 0.2% | 4,557.1208 |
| collector / photon control | Vane reflective foil (Al plus board inserts) | 0 / 0 | 8 | 0.2916 | 2.3328 | Mercury 99.8%, unassigned 0.2% | 759.3465 |
| collector / photon control | Vane rear oxide emitter and optical overcoat (film_finish plus board inserts) | 0 / 0 | 8 | 0.1318 | 1.0541 | Mercury 99.8%, unassigned 0.2% | 343.1121 |
| collector / photon control | Vane edge rails (Al plus board inserts) | 0 / 0 | 32 | 0.1504 | 4.8125 | Mercury 99.8%, unassigned 0.2% | 1,566.5161 |
| collector / photon control | Vane radial battens (Al plus board inserts) | 0 / 0 | 32 | 0.0985 | 3.152 | Mercury 99.8%, unassigned 0.2% | 1,025.9929 |
| collector / photon control | Vane outrigger and telescoping sleeve (Al plus board inserts) | 0 / 0 | 8 | 1.68 | 13.44 | Mercury 99.8%, unassigned 0.2% | 4,374.836 |
| collector / photon control | Vane root azimuth and elevation set (iron plus board inserts) | 0 / 0 | 8 | 1.4375 | 11.5 | Mercury 96.087%, unassigned 3.913% | 16,439.7498 |
| collector / photon control | Vane tip driver and sun-angle resolver (aluminosilicate plus board inserts) | 0 / 0 | 8 | 0.2 | 1.6 | Mercury 73.75%, unassigned 26.25% | 12,913.928 |
| collector / photon control | Vane feed and telemetry loom (aluminosilicate plus PI inserts) | 0 / 0 | 8 | 0.324 | 2.592 | Mercury 95.8333%, unassigned 4.1667% | 984.8451 |
| collector / photon control | Vane folding latches and cleats (iron plus steel inserts) | 0 / 0 | 8 | 0.273 | 2.184 | Mercury 98.0769%, unassigned 1.9231% | 695.8592 |
| collector / metal propulsion | Mg propulsion head (iron plus Hall inserts) | 0 / 0 | 2 | 4.5 | 9 | Mercury 82.2222%, unassigned 17.7778% | 6,768.7013 |
| collector / metal propulsion | Dry electron emitter insert (Al plus emitter inserts) | 0 / 0 | 8 | 0.074 | 0.592 | unassigned 100% | 1,776 |
| collector / metal propulsion | Solid feed cartridge housing (Al plus steel inserts) | 0 / 0 | 2 | 2.6 | 5.2 | Mercury 96.1538%, unassigned 3.8462% | 1,930.2035 |
| collector / metal propulsion | Magnesium feedstock (Mg) | 0 / 0 | 2 | 32 | 64 | Mercury 100% | 17,026.6054 |
| collector / metal propulsion | Heater shutter and feed drive (aluminosilicate plus board inserts) | 0 / 0 | 2 | 1.15 | 2.3 | Mercury 84.7826%, unassigned 15.2174% | 11,018.7794 |
| collector / metal propulsion | Power processor and isolation (aluminosilicate plus board inserts) | 0 / 0 | 2 | 2.8 | 5.6 | Mercury 75%, unassigned 25% | 43,117.371 |
| collector / metal propulsion | Pod balancing gimbal (iron plus board inserts) | 0 / 0 | 2 | 2.53 | 5.06 | Mercury 96.087%, unassigned 3.913% | 7,233.4899 |
| collector / metal propulsion | Axial telescoping pod mast (Al plus board inserts) | 0 / 0 | 2 | 4.2 | 8.4 | Mercury 99.8%, unassigned 0.2% | 2,734.2725 |
| collector / metal propulsion | Propulsion HV feeder pair (Al plus board inserts) | 0 / 0 | 2 | 0.067 | 0.1339 | Mercury 92.5329%, unassigned 7.4671% | 332.9678 |
| collector / metal propulsion | Propulsion isolation jacket and shield (aluminosilicate plus PI inserts) | 0 / 0 | 2 | 0.216 | 0.432 | Mercury 95.8333%, unassigned 4.1667% | 164.1409 |
| collector / metal propulsion | Pod radiator petals (Al plus board inserts) | 0 / 0 | 8 | 3.375 | 27 | Mercury 99.8%, unassigned 0.2% | 8,788.733 |
| collector / metal propulsion | Pod solid spreader straps (Al plus epoxy inserts) | 0 / 0 | 8 | 2.187 | 17.496 | Mercury 99.7142%, unassigned 0.2858% | 4,791.3462 |
| collector / metal propulsion | Pod radiator coating and root clamps (oxide plus coating inserts) | 0 / 0 | 8 | 0.16 | 1.28 | Mercury 98%, unassigned 2% | 410.5215 |
| collector / metal propulsion | Sealed Ti water heat pipe and wick (Al plus Ti inserts) | 0 / 0 | 16 | 0.135 | 2.16 | unassigned 100% | 6,480 |
| collector / metal propulsion | Water charge in heat pipes (Al plus water inserts) | 0 / 0 | 16 | 0.02 | 0.32 | unassigned 100% | 960 |

### regional_transfer_kit


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / Mercury transfer stage | electric propulsion heads and gimbals (ceramic discharge channels, bought magnets and valves) | 0 / 0 | 1 | 95 | 95 | Mercury 50%, unassigned 50% | 166,250 |
| logistics / Mercury transfer stage | power processors and input harness (Al heat sinks, supplied power electronics) | 0 / 0 | 1 | 140 | 140 | Mercury 50%, unassigned 50% | 245,000 |
| logistics / Mercury transfer stage | cruise radiator and manifolds (Al panels, bought valves and fluid) | 0 / 0 | 1 | 150 | 150 | Mercury 50%, unassigned 50% | 262,500 |
| logistics / Mercury transfer stage | carrier frame and service avionics (Al structure, supplied sensors and controls) | 0 / 0 | 1 | 90 | 90 | Mercury 50%, unassigned 50% | 157,500 |
| logistics / Mercury transfer stage | Mg cartridge and tank tare (unassayed tank assembly) | 0 / 0 | 1 | 405.2099 | 405.2099 | Mercury 50%, unassigned 50% | 709,117.2591 |
| logistics / Mercury freight packaging | Loaded-customer payload rack (rack stock, assay unspecified) | 0 / 0 | 4 | 103.1511 | 412.6043 | Mercury 90%, unassigned 10% | 226,932.376 |
| logistics / Mercury transfer consumables | Cruise magnesium (Mg) | 0 / 0 | 1 | 2,701.3991 | 2,701.3991 | Mercury 100% | 325,168.408 |

### all_local_generator


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collector / PV cassette | Diced active cells (Si plus silicon inserts) | 0 / 0 | 160,000 | 0.00050328 | 80.5248 | Mercury 100% | 86,306.8652 |
| collector / PV cassette | Segmented cover slips (glass plus board inserts) | 0 / 0 | 160,000 | 0.00045582 | 72.9316 | Mercury 100% | 23,739.8651 |
| collector / PV cassette | Blanket carrier (aluminosilicate plus PI inserts) | 0 / 0 | 100 | 0.5359 | 53.5937 | Mercury 100% | 15,078.3071 |
| collector / PV cassette | Cell bond pads (glass plus epoxy inserts) | 0 / 0 | 160,000 | 9.375e-05 | 15 | Mercury 100% | 5,029.5152 |
| collector / PV cassette | Rear dielectric emitter (oxide plus coating inserts) | 0 / 0 | 100 | 0.1163 | 11.625 | Mercury 100% | 3,728.3688 |
| collector / PV cassette | Serpentine traces (Al plus board inserts) | 0 / 0 | 320,000 | 2.8305e-05 | 9.0575 | Mercury 100% | 2,706.9993 |
| collector / PV cassette | Bypass dies with bonds (aluminosilicate plus board inserts) | 0 / 0 | 80,000 | 4.5e-05 | 3.6 | Mercury 100% | 39,611.8936 |
| collector / PV cassette | String blocking and fuse (aluminosilicate plus board inserts) | 0 / 0 | 500 | 0.0009 | 0.45 | Mercury 100% | 5,471.831 |
| collector / PV cassette | Cassette strain relief and latch (iron plus steel inserts) | 0 / 0 | 100 | 0.1235 | 12.35 | Mercury 100% | 3,934.9181 |
| collector / PV cassette | Fold hinge tapes (Al plus PI inserts) | 0 / 0 | 800 | 0.0037 | 3 | Mercury 100% | 1,344.914 |
| collector / structure | Wing longitudinal tube segments (Al plus epoxy inserts) | 0 / 0 | 80 | 1.8932 | 151.46 | Mercury 100% | 41,166.9891 |
| collector / structure | Deployable battens (Al plus epoxy inserts) | 0 / 0 | 24 | 1.1301 | 27.1212 | Mercury 100% | 7,371.5807 |
| collector / structure | Keyed sleeve and captive pin (iron plus steel inserts) | 0 / 0 | 80 | 0.1144 | 9.152 | Mercury 100% | 2,915.9814 |
| collector / structure | Perimeter tension cable (iron plus steel inserts) | 0 / 0 | 8 | 1.7919 | 14.3351 | Mercury 100% | 4,567.4004 |
| collector / structure | Cross ties (Al plus epoxy inserts) | 0 / 0 | 24 | 0.0608 | 1.458 | Mercury 100% | 396.2861 |
| collector / structure | Spring takeup and load cell (aluminosilicate plus board inserts) | 0 / 0 | 16 | 0.35 | 5.6 | Mercury 100% | 9,815.3366 |
| collector / structure | Wing root gimbal and bearing (Al plus board inserts) | 0 / 0 | 4 | 5.5 | 22 | Mercury 100% | 7,161.1898 |
| collector / structure | Cant motor encoder and fail-feather spring (iron plus board inserts) | 0 / 0 | 4 | 2.76 | 11.04 | Mercury 100% | 15,782.1598 |
| collector / structure | Deployment drums brakes and ratchets (Al plus board inserts) | 0 / 0 | 8 | 1.8 | 14.4 | Mercury 100% | 4,687.3242 |
| collector / structure | Hub yoke and panel frames (Al plus board inserts) | 0 / 0 | 1 | 34 | 34 | Mercury 100% | 11,067.2934 |
| collector / repair | Grapple sockets and mating guides (iron plus steel inserts) | 0 / 0 | 8 | 0.598 | 4.784 | Mercury 100% | 1,524.263 |
| collector / repair | Cassette edge jumper plug (aluminosilicate plus board inserts) | 0 / 0 | 100 | 0.037 | 3.7 | Mercury 100% | 6,336.4633 |
| collector / repair | Tether points guide saddles fasteners (iron plus steel inserts) | 0 / 0 | 400 | 0.0234 | 9.36 | Mercury 100% | 2,982.2537 |
| collector / generator PMAD | Wing quadrant MPPT power stages (aluminosilicate plus board inserts) | 0 / 0 | 20 | 2.5 | 50 | Mercury 100% | 150,078.2482 |
| collector / generator PMAD | MPPT cold spreaders (Al plus board inserts) | 0 / 0 | 20 | 2.376 | 47.52 | Mercury 100% | 15,468.17 |
| collector / generator PMAD | MPPT radiating fins (Al plus board inserts) | 0 / 0 | 40 | 1.89 | 75.6 | Mercury 100% | 24,608.4523 |
| collector / generator PMAD | MPPT laminated graphite spreader (Al plus epoxy inserts) | 0 / 0 | 40 | 8.1 | 324 | Mercury 100% | 87,290.7736 |
| collector / generator PMAD | Local cassette tap pair (Al plus board inserts) | 0 / 0 | 100 | 0.1512 | 15.12 | Mercury 100% | 4,921.6905 |
| collector / generator PMAD | Wing HV trunk pair (Al plus board inserts) | 0 / 0 | 4 | 4.293 | 17.172 | Mercury 100% | 5,589.6342 |
| collector / generator PMAD | Trunk and tap insulation (aluminosilicate plus PI inserts) | 0 / 0 | 1 | 10.2 | 10.2 | Mercury 100% | 3,875.5479 |
| collector / generator PMAD | 1 kV rail isolators and bus bars (aluminosilicate plus board inserts) | 0 / 0 | 6 | 1.55 | 9.3 | Mercury 100% | 29,234.742 |
| collector / flight services | Flight and power supervision computer (aluminosilicate plus board inserts) | 0 / 0 | 3 | 0.95 | 2.85 | Mercury 100% | 60,226.1346 |
| collector / flight services | Star tracker and baffle (aluminosilicate plus board inserts) | 0 / 0 | 2 | 0.85 | 1.7 | Mercury 100% | 24,239.4366 |
| collector / flight services | Sun head (aluminosilicate plus board inserts) | 0 / 0 | 8 | 0.038 | 0.304 | Mercury 100% | 5,730.3286 |
| collector / flight services | IMU and holdover clock (aluminosilicate plus board inserts) | 0 / 0 | 2 | 0.29 | 0.58 | Mercury 100% | 14,426.6041 |
| collector / flight services | Crosslink transceiver with shutter (aluminosilicate plus board inserts) | 0 / 0 | 2 | 1.4 | 2.8 | Mercury 100% | 48,319.2489 |
| collector / flight services | Wheel motor and rotor (iron plus board inserts) | 0 / 0 | 4 | 1.8975 | 7.59 | Mercury 100% | 10,850.2349 |
| collector / flight services | Variable reflectance trim patches (aluminosilicate plus PI inserts) | 0 / 0 | 16 | 0.0972 | 1.5552 | Mercury 100% | 3,956.9578 |
| collector / flight services | Battery modules (Al plus LiFePO4 inserts) | 0 / 0 | 4 | 5 | 20 | Mercury 100% | 60,000 |
| collector / flight services | Isolated battery boost and 48 V rails (aluminosilicate plus board inserts) | 0 / 0 | 2 | 1.8 | 3.6 | Mercury 100% | 22,366.1972 |
| collector / flight services | Local harness telemetry and heater straps (aluminosilicate plus PI inserts) | 0 / 0 | 8 | 0.324 | 2.592 | Mercury 100% | 984.8451 |
| collector / flight services | Bus thermal shield and emitter (Al plus board inserts) | 0 / 0 | 2 | 7 | 14 | Mercury 100% | 4,557.1208 |
| collector / photon control | Vane reflective foil (Al plus board inserts) | 0 / 0 | 8 | 0.2916 | 2.3328 | Mercury 100% | 759.3465 |
| collector / photon control | Vane rear oxide emitter and optical overcoat (film_finish plus board inserts) | 0 / 0 | 8 | 0.1318 | 1.0541 | Mercury 100% | 343.1121 |
| collector / photon control | Vane edge rails (Al plus board inserts) | 0 / 0 | 32 | 0.1504 | 4.8125 | Mercury 100% | 1,566.5161 |
| collector / photon control | Vane radial battens (Al plus board inserts) | 0 / 0 | 32 | 0.0985 | 3.152 | Mercury 100% | 1,025.9929 |
| collector / photon control | Vane outrigger and telescoping sleeve (Al plus board inserts) | 0 / 0 | 8 | 1.68 | 13.44 | Mercury 100% | 4,374.836 |
| collector / photon control | Vane root azimuth and elevation set (iron plus board inserts) | 0 / 0 | 8 | 1.4375 | 11.5 | Mercury 100% | 16,439.7498 |
| collector / photon control | Vane tip driver and sun-angle resolver (aluminosilicate plus board inserts) | 0 / 0 | 8 | 0.2 | 1.6 | Mercury 100% | 12,913.928 |
| collector / photon control | Vane feed and telemetry loom (aluminosilicate plus PI inserts) | 0 / 0 | 8 | 0.324 | 2.592 | Mercury 100% | 984.8451 |
| collector / photon control | Vane folding latches and cleats (iron plus steel inserts) | 0 / 0 | 8 | 0.273 | 2.184 | Mercury 100% | 695.8592 |
| collector / metal propulsion | Mg propulsion head (iron plus Hall inserts) | 0 / 0 | 2 | 4.5 | 9 | Mercury 100% | 6,768.7013 |
| collector / metal propulsion | Dry electron emitter insert (Al plus emitter inserts) | 0 / 0 | 8 | 0.074 | 0.592 | Mercury 100% | 1,776 |
| collector / metal propulsion | Solid feed cartridge housing (Al plus steel inserts) | 0 / 0 | 2 | 2.6 | 5.2 | Mercury 100% | 1,930.2035 |
| collector / metal propulsion | Magnesium feedstock (Mg) | 0 / 0 | 2 | 32 | 64 | Mercury 100% | 17,026.6054 |
| collector / metal propulsion | Heater shutter and feed drive (aluminosilicate plus board inserts) | 0 / 0 | 2 | 1.15 | 2.3 | Mercury 100% | 11,018.7794 |
| collector / metal propulsion | Power processor and isolation (aluminosilicate plus board inserts) | 0 / 0 | 2 | 2.8 | 5.6 | Mercury 100% | 43,117.371 |
| collector / metal propulsion | Pod balancing gimbal (iron plus board inserts) | 0 / 0 | 2 | 2.53 | 5.06 | Mercury 100% | 7,233.4899 |
| collector / metal propulsion | Axial telescoping pod mast (Al plus board inserts) | 0 / 0 | 2 | 4.2 | 8.4 | Mercury 100% | 2,734.2725 |
| collector / metal propulsion | Propulsion HV feeder pair (Al plus board inserts) | 0 / 0 | 2 | 0.067 | 0.1339 | Mercury 100% | 332.9678 |
| collector / metal propulsion | Propulsion isolation jacket and shield (aluminosilicate plus PI inserts) | 0 / 0 | 2 | 0.216 | 0.432 | Mercury 100% | 164.1409 |
| collector / metal propulsion | Pod radiator petals (Al plus board inserts) | 0 / 0 | 8 | 3.375 | 27 | Mercury 100% | 8,788.733 |
| collector / metal propulsion | Pod solid spreader straps (Al plus epoxy inserts) | 0 / 0 | 8 | 2.187 | 17.496 | Mercury 100% | 4,791.3462 |
| collector / metal propulsion | Pod radiator coating and root clamps (oxide plus coating inserts) | 0 / 0 | 8 | 0.16 | 1.28 | Mercury 100% | 410.5215 |
| collector / metal propulsion | Sealed Ti water heat pipe and wick (Al plus Ti inserts) | 0 / 0 | 16 | 0.135 | 2.16 | Mercury 100% | 6,480 |
| collector / metal propulsion | Water charge in heat pipes (Al plus water inserts) | 0 / 0 | 16 | 0.02 | 0.32 | Mercury 100% | 960 |

### all_local_compute_host


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collector / local compute host | Radiating tile faceplate (Al) | 0 / 0 | 156 | 3.24 | 505.44 | Mercury 100% | 203,560.2354 |
| collector / local compute host | Emitter finish and dielectric (coating) | 0 / 0 | 156 | 0.075 | 11.7 | Mercury 100% | 35,100 |
| collector / local compute host | Tile ribs and keyed clips (Al) | 0 / 0 | 624 | 0.055 | 34.32 | Mercury 100% | 13,821.9913 |
| collector / local compute host | Solid TIM and copper spreader (Cu) | 0 / 0 | 9,984 | 0.0092 | 91.8528 | Mercury 100% | 275,558.4 |
| collector / local compute host | Compute package (board) | 0 / 0 | 9,984 | 0.0048 | 47.9232 | Mercury 100% | 1,437,696 |
| collector / local compute host | Card SRAM local POL and board (board) | 0 / 0 | 2,496 | 0.058 | 144.768 | Mercury 100% | 4,343,040 |
| collector / local compute host | Leaf backbone segments (CFRP) | 0 / 0 | 42 | 0.7 | 29.4 | Mercury 100% | 88,200 |
| collector / local compute host | Leaf root hinge and service actuator (magnet) | 0 / 0 | 4 | 2.8 | 11.2 | Mercury 100% | 33,600 |
| collector / local compute host | Regulated 1 kV to 48 V converter (board) | 0 / 0 | 8 | 6.5 | 52 | Mercury 100% | 1,560,000 |
| collector / local compute host | Converter dry radiator fins (Al) | 0 / 0 | 8 | 3.24 | 25.92 | Mercury 100% | 10,438.9864 |
| collector / local compute host | Endpoint graphite spreader (graphite) | 0 / 0 | 8 | 3.6 | 28.8 | Mercury 100% | 86,400 |
| collector / local compute host | Root to endpoint conductor (Al) | 0 / 0 | 2 | 1.296 | 2.592 | Mercury 100% | 1,043.8986 |
| collector / local compute host | Leaf distribution trunk conductors (Al) | 0 / 0 | 4 | 15.876 | 63.504 | Mercury 100% | 25,575.5168 |
| collector / local compute host | Tile 48 V feeds and fuses (cable) | 0 / 0 | 156 | 0.1432 | 22.3392 | Mercury 100% | 67,017.6 |
| collector / local compute host | Rack protected disconnect (board) | 0 / 0 | 2 | 4.8 | 9.6 | Mercury 100% | 288,000 |
| collector / local compute host | Hub to leaf harness insulation (PI) | 0 / 0 | 4 | 0.55 | 2.2 | Mercury 100% | 6,600 |
| collector / local compute host | Data switch and optical connector (board) | 0 / 0 | 8 | 0.45 | 3.6 | Mercury 100% | 108,000 |
| collector / local compute host | Leaf shielding and service ties (Al) | 0 / 0 | 156 | 0.059 | 9.204 | Mercury 100% | 3,706.8068 |

### all_local_transfer_kit


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistics / Mercury transfer stage | electric propulsion heads and gimbals (ceramic discharge channels, bought magnets and valves) | 0 / 0 | 1 | 95 | 95 | Mercury 100% | 166,250 |
| logistics / Mercury transfer stage | power processors and input harness (Al heat sinks, supplied power electronics) | 0 / 0 | 1 | 140 | 140 | Mercury 100% | 245,000 |
| logistics / Mercury transfer stage | cruise radiator and manifolds (Al panels, bought valves and fluid) | 0 / 0 | 1 | 150 | 150 | Mercury 100% | 262,500 |
| logistics / Mercury transfer stage | carrier frame and service avionics (Al structure, supplied sensors and controls) | 0 / 0 | 1 | 90 | 90 | Mercury 100% | 157,500 |
| logistics / Mercury transfer stage | Mg cartridge and tank tare (unassayed tank assembly) | 0 / 0 | 1 | 405.2099 | 405.2099 | Mercury 100% | 709,117.2591 |
| logistics / Mercury freight packaging | Loaded-customer payload rack (rack stock, assay unspecified) | 0 / 0 | 4 | 103.1511 | 412.6043 | Mercury 100% | 226,932.376 |
| logistics / Mercury transfer consumables | Cruise magnesium (Mg) | 0 / 0 | 1 | 2,701.3991 | 2,701.3991 | Mercury 100% | 325,168.408 |

### regional_replacement_dispatch_age_8


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collector / flight services | Flight and power supervision computer (aluminosilicate plus board inserts) | 0 / 0 | 3 | 0.95 | 2.85 | Mercury 29.8246%, unassigned 70.1754% | 60,226.1346 |
| collector / flight services | IMU and holdover clock (aluminosilicate plus board inserts) | 0 / 0 | 2 | 0.29 | 0.58 | Mercury 17.2414%, unassigned 82.7586% | 14,426.6041 |
| collector / flight services | Variable reflectance trim patches (aluminosilicate plus PI inserts) | 0 / 0 | 16 | 0.0972 | 1.5552 | Mercury 16.6667%, unassigned 83.3333% | 3,956.9578 |
| collector / flight services | Battery modules (Al plus LiFePO4 inserts) | 0 / 0 | 4 | 5 | 20 | unassigned 100% | 60,000 |
| collector / flight services | Isolated battery boost and 48 V rails (aluminosilicate plus board inserts) | 0 / 0 | 2 | 1.8 | 3.6 | Mercury 80%, unassigned 20% | 22,366.1972 |
| collector / flight services | Local harness telemetry and heater straps (aluminosilicate plus PI inserts) | 0 / 0 | 8 | 0.324 | 2.592 | Mercury 95.8333%, unassigned 4.1667% | 984.8451 |
| collector / local compute host | Solid TIM and copper spreader (Cu) | 0 / 0 | 9,984 | 0.0092 | 91.8528 | unassigned 100% | 275,558.4 |
| collector / local compute host | Compute package (board) | 0 / 0 | 9,984 | 0.0048 | 47.9232 | unassigned 100% | 1,437,696 |
| collector / local compute host | Card SRAM local POL and board (board) | 0 / 0 | 2,496 | 0.058 | 144.768 | unassigned 100% | 4,343,040 |
| collector / local compute host | Data switch and optical connector (board) | 0 / 0 | 8 | 0.45 | 3.6 | unassigned 100% | 108,000 |
| logistics / Mercury transfer stage | electric propulsion heads and gimbals (ceramic discharge channels, bought magnets and valves) | 0 / 0 | 1 | 12.3063 | 12.3063 | Mercury 50%, unassigned 50% | 21,536.1017 |
| logistics / Mercury transfer stage | power processors and input harness (Al heat sinks, supplied power electronics) | 0 / 0 | 1 | 18.1357 | 18.1357 | Mercury 50%, unassigned 50% | 31,737.4131 |
| logistics / Mercury transfer stage | cruise radiator and manifolds (Al panels, bought valves and fluid) | 0 / 0 | 1 | 19.4311 | 19.4311 | Mercury 50%, unassigned 50% | 34,004.3712 |
| logistics / Mercury transfer stage | carrier frame and service avionics (Al structure, supplied sensors and controls) | 0 / 0 | 1 | 11.6586 | 11.6586 | Mercury 50%, unassigned 50% | 20,402.6227 |
| logistics / Mercury transfer stage | Mg cartridge and tank tare (unassayed tank assembly) | 0 / 0 | 1 | 52.4911 | 52.4911 | Mercury 50%, unassigned 50% | 91,859.377 |
| logistics / Mercury freight packaging | Loaded-customer payload rack (rack stock, assay unspecified) | 0 / 0 | 1 | 53.449 | 53.449 | Mercury 90%, unassigned 10% | 29,396.9247 |
| logistics / Mercury transfer consumables | Cruise magnesium (Mg) | 0 / 0 | 1 | 349.9405 | 349.9405 | Mercury 100% | 42,122.4657 |

### regional_replacement_dispatch_age_10


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collector / PV cassette | Diced active cells (Si plus silicon inserts) | 0 / 0 | 160,000 | 0.00050328 | 80.5248 | Mercury 99.702%, unassigned 0.298% | 86,306.8652 |
| collector / PV cassette | Segmented cover slips (glass plus board inserts) | 0 / 0 | 160,000 | 0.00045582 | 72.9316 | Mercury 99.8%, unassigned 0.2% | 23,739.8651 |
| collector / PV cassette | Blanket carrier (aluminosilicate plus PI inserts) | 0 / 0 | 100 | 0.5359 | 53.5937 | Mercury 99.4402%, unassigned 0.5598% | 15,078.3071 |
| collector / PV cassette | Cell bond pads (glass plus epoxy inserts) | 0 / 0 | 160,000 | 9.375e-05 | 15 | Mercury 97.4667%, unassigned 2.5333% | 5,029.5152 |
| collector / PV cassette | Rear dielectric emitter (oxide plus coating inserts) | 0 / 0 | 100 | 0.1163 | 11.625 | Mercury 98%, unassigned 2% | 3,728.3688 |
| collector / PV cassette | Serpentine traces (Al plus board inserts) | 0 / 0 | 320,000 | 2.8305e-05 | 9.0575 | Mercury 99.8896%, unassigned 0.1104% | 2,706.9993 |
| collector / PV cassette | Bypass dies with bonds (aluminosilicate plus board inserts) | 0 / 0 | 80,000 | 4.5e-05 | 3.6 | Mercury 63.8889%, unassigned 36.1111% | 39,611.8936 |
| collector / PV cassette | String blocking and fuse (aluminosilicate plus board inserts) | 0 / 0 | 500 | 0.0009 | 0.45 | Mercury 60%, unassigned 40% | 5,471.831 |
| collector / PV cassette | Cassette strain relief and latch (iron plus steel inserts) | 0 / 0 | 100 | 0.1235 | 12.35 | Mercury 98.0769%, unassigned 1.9231% | 3,934.9181 |
| collector / PV cassette | Fold hinge tapes (Al plus PI inserts) | 0 / 0 | 800 | 0.0037 | 3 | Mercury 93.3333%, unassigned 6.6667% | 1,344.914 |
| collector / structure | Cant motor encoder and fail-feather spring (iron plus board inserts) | 0 / 0 | 4 | 2.76 | 11.04 | Mercury 96.087%, unassigned 3.913% | 15,782.1598 |
| collector / generator PMAD | Wing quadrant MPPT power stages (aluminosilicate plus board inserts) | 0 / 0 | 20 | 2.5 | 50 | Mercury 90.8%, unassigned 9.2% | 150,078.2482 |
| collector / generator PMAD | 1 kV rail isolators and bus bars (aluminosilicate plus board inserts) | 0 / 0 | 6 | 1.55 | 9.3 | Mercury 90.3226%, unassigned 9.6774% | 29,234.742 |
| collector / flight services | Star tracker and baffle (aluminosilicate plus board inserts) | 0 / 0 | 2 | 0.85 | 1.7 | Mercury 52.9412%, unassigned 47.0588% | 24,239.4366 |
| collector / flight services | Sun head (aluminosilicate plus board inserts) | 0 / 0 | 8 | 0.038 | 0.304 | Mercury 37.5%, unassigned 62.5% | 5,730.3286 |
| collector / flight services | Crosslink transceiver with shutter (aluminosilicate plus board inserts) | 0 / 0 | 2 | 1.4 | 2.8 | Mercury 42.8571%, unassigned 57.1429% | 48,319.2489 |
| collector / flight services | Wheel motor and rotor (iron plus board inserts) | 0 / 0 | 4 | 1.8975 | 7.59 | Mercury 96.087%, unassigned 3.913% | 10,850.2349 |
| collector / photon control | Vane root azimuth and elevation set (iron plus board inserts) | 0 / 0 | 8 | 1.4375 | 11.5 | Mercury 96.087%, unassigned 3.913% | 16,439.7498 |
| collector / photon control | Vane tip driver and sun-angle resolver (aluminosilicate plus board inserts) | 0 / 0 | 8 | 0.2 | 1.6 | Mercury 73.75%, unassigned 26.25% | 12,913.928 |
| collector / metal propulsion | Mg propulsion head (iron plus Hall inserts) | 0 / 0 | 2 | 4.5 | 9 | Mercury 82.2222%, unassigned 17.7778% | 6,768.7013 |
| collector / metal propulsion | Dry electron emitter insert (Al plus emitter inserts) | 0 / 0 | 8 | 0.074 | 0.592 | unassigned 100% | 1,776 |
| collector / metal propulsion | Solid feed cartridge housing (Al plus steel inserts) | 0 / 0 | 2 | 2.6 | 5.2 | Mercury 96.1538%, unassigned 3.8462% | 1,930.2035 |
| collector / metal propulsion | Heater shutter and feed drive (aluminosilicate plus board inserts) | 0 / 0 | 2 | 1.15 | 2.3 | Mercury 84.7826%, unassigned 15.2174% | 11,018.7794 |
| collector / metal propulsion | Power processor and isolation (aluminosilicate plus board inserts) | 0 / 0 | 2 | 2.8 | 5.6 | Mercury 75%, unassigned 25% | 43,117.371 |
| collector / metal propulsion | Pod balancing gimbal (iron plus board inserts) | 0 / 0 | 2 | 2.53 | 5.06 | Mercury 96.087%, unassigned 3.913% | 7,233.4899 |
| collector / local compute host | Leaf root hinge and service actuator (magnet) | 0 / 0 | 4 | 2.8 | 11.2 | unassigned 100% | 33,600 |
| collector / local compute host | Regulated 1 kV to 48 V converter (board) | 0 / 0 | 8 | 6.5 | 52 | unassigned 100% | 1,560,000 |
| collector / local compute host | Rack protected disconnect (board) | 0 / 0 | 2 | 4.8 | 9.6 | unassigned 100% | 288,000 |
| logistics / Mercury transfer stage | electric propulsion heads and gimbals (ceramic discharge channels, bought magnets and valves) | 0 / 0 | 1 | 17.6709 | 17.6709 | Mercury 50%, unassigned 50% | 30,924.0475 |
| logistics / Mercury transfer stage | power processors and input harness (Al heat sinks, supplied power electronics) | 0 / 0 | 1 | 26.0413 | 26.0413 | Mercury 50%, unassigned 50% | 45,572.2806 |
| logistics / Mercury transfer stage | cruise radiator and manifolds (Al panels, bought valves and fluid) | 0 / 0 | 1 | 27.9014 | 27.9014 | Mercury 50%, unassigned 50% | 48,827.4435 |
| logistics / Mercury transfer stage | carrier frame and service avionics (Al structure, supplied sensors and controls) | 0 / 0 | 1 | 16.7408 | 16.7408 | Mercury 50%, unassigned 50% | 29,296.4661 |
| logistics / Mercury transfer stage | Mg cartridge and tank tare (unassayed tank assembly) | 0 / 0 | 1 | 75.3728 | 75.3728 | Mercury 50%, unassigned 50% | 131,902.411 |
| logistics / Mercury freight packaging | Loaded-customer payload rack (rack stock, assay unspecified) | 0 / 0 | 1 | 76.7482 | 76.7482 | Mercury 90%, unassigned 10% | 42,211.5343 |
| logistics / Mercury transfer consumables | Cruise magnesium (Mg) | 0 / 0 | 1 | 502.4854 | 502.4854 | Mercury 100% | 60,484.3507 |

### regional_replacement_dispatch_age_16


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| collector / flight services | Flight and power supervision computer (aluminosilicate plus board inserts) | 0 / 0 | 3 | 0.95 | 2.85 | Mercury 29.8246%, unassigned 70.1754% | 60,226.1346 |
| collector / flight services | IMU and holdover clock (aluminosilicate plus board inserts) | 0 / 0 | 2 | 0.29 | 0.58 | Mercury 17.2414%, unassigned 82.7586% | 14,426.6041 |
| collector / flight services | Variable reflectance trim patches (aluminosilicate plus PI inserts) | 0 / 0 | 16 | 0.0972 | 1.5552 | Mercury 16.6667%, unassigned 83.3333% | 3,956.9578 |
| collector / flight services | Battery modules (Al plus LiFePO4 inserts) | 0 / 0 | 4 | 5 | 20 | unassigned 100% | 60,000 |
| collector / flight services | Isolated battery boost and 48 V rails (aluminosilicate plus board inserts) | 0 / 0 | 2 | 1.8 | 3.6 | Mercury 80%, unassigned 20% | 22,366.1972 |
| collector / flight services | Local harness telemetry and heater straps (aluminosilicate plus PI inserts) | 0 / 0 | 8 | 0.324 | 2.592 | Mercury 95.8333%, unassigned 4.1667% | 984.8451 |
| collector / local compute host | Solid TIM and copper spreader (Cu) | 0 / 0 | 9,984 | 0.0092 | 91.8528 | unassigned 100% | 275,558.4 |
| collector / local compute host | Compute package (board) | 0 / 0 | 9,984 | 0.0048 | 47.9232 | unassigned 100% | 1,437,696 |
| collector / local compute host | Card SRAM local POL and board (board) | 0 / 0 | 2,496 | 0.058 | 144.768 | unassigned 100% | 4,343,040 |
| collector / local compute host | Data switch and optical connector (board) | 0 / 0 | 8 | 0.45 | 3.6 | unassigned 100% | 108,000 |
| logistics / Mercury transfer stage | electric propulsion heads and gimbals (ceramic discharge channels, bought magnets and valves) | 0 / 0 | 1 | 12.3063 | 12.3063 | Mercury 50%, unassigned 50% | 21,536.1017 |
| logistics / Mercury transfer stage | power processors and input harness (Al heat sinks, supplied power electronics) | 0 / 0 | 1 | 18.1357 | 18.1357 | Mercury 50%, unassigned 50% | 31,737.4131 |
| logistics / Mercury transfer stage | cruise radiator and manifolds (Al panels, bought valves and fluid) | 0 / 0 | 1 | 19.4311 | 19.4311 | Mercury 50%, unassigned 50% | 34,004.3712 |
| logistics / Mercury transfer stage | carrier frame and service avionics (Al structure, supplied sensors and controls) | 0 / 0 | 1 | 11.6586 | 11.6586 | Mercury 50%, unassigned 50% | 20,402.6227 |
| logistics / Mercury transfer stage | Mg cartridge and tank tare (unassayed tank assembly) | 0 / 0 | 1 | 52.4911 | 52.4911 | Mercury 50%, unassigned 50% | 91,859.377 |
| logistics / Mercury freight packaging | Loaded-customer payload rack (rack stock, assay unspecified) | 0 / 0 | 1 | 53.449 | 53.449 | Mercury 90%, unassigned 10% | 29,396.9247 |
| logistics / Mercury transfer consumables | Cruise magnesium (Mg) | 0 / 0 | 1 | 349.9405 | 349.9405 | Mercury 100% | 42,122.4657 |

### v3_owner_receiver


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| architecture / Engine-owner science receiver | tungsten spine (W) | 0 / 0 | 1 | 3,860,000 | 3,860,000 | unassigned 100% | 1.544e+09 |
| architecture / Engine-owner science receiver | tungsten spokes (W) | 0 / 0 | 1 | 277,920 | 277,920 | unassigned 100% | 1.1117e+08 |
| architecture / Engine-owner science receiver | molybdenum collectors (Mo) | 0 / 0 | 1 | 287,369.3476 | 287,369.3476 | unassigned 100% | 1.1495e+08 |
| architecture / Engine-owner science receiver | shield and baffles (unassayed assembly) | 0 / 0 | 1 | 5,365,098.3737 | 5,365,098.3737 | unassigned 100% | 2.146e+09 |
| architecture / Engine-owner science receiver | receiver and coldplate (unassayed assembly) | 0 / 0 | 1 | 64.3558 | 64.3558 | unassigned 100% | 25,742.3276 |
| architecture / Engine-owner science receiver | radiator pipes and pumps (unassayed assembly) | 0 / 0 | 1 | 2,500.5084 | 2,500.5084 | unassigned 100% | 1,000,203.3752 |
| architecture / Engine-owner science receiver | cathodes feed and isolators (unassayed assembly) | 0 / 0 | 1 | 1,152 | 1,152 | unassigned 100% | 460,800 |
| architecture / Engine-owner science receiver | switchgear and control (unassayed assembly) | 0 / 0 | 1 | 1,150.6025 | 1,150.6025 | unassigned 100% | 460,240.9884 |
| architecture / Engine-owner science receiver | bias energy buffer (unassayed assembly) | 0 / 0 | 1 | 3,402.5961 | 3,402.5961 | unassigned 100% | 1,361,038.4245 |
| architecture / Engine-owner science receiver | off window battery (unassayed assembly) | 0 / 0 | 1 | 342.7343 | 342.7343 | unassigned 100% | 137,093.7096 |
| architecture / Engine-owner science receiver | truss and insulators (unassayed assembly) | 0 / 0 | 1 | 17,220,000 | 17,220,000 | unassigned 100% | 6.888e+09 |
| architecture / Engine-owner science receiver | xenon one year (Xe) | 0 / 0 | 1 | 95.3394 | 95.3394 | unassigned 100% | unpriced |

### v3_source_head


| Subsystem / assembly | Part and material | Qualified pieces / kg | Reference pieces | kg each | Total kg | Source by mass | Production MJ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| beaming / Laboratory optical source | commercial 10 kW cabinet (supplier integrated) | 0 / 0 | 1 | 250 | 250 | Earth 100% | 100,000 |
| beaming / Laboratory optical source | passive optical assembly allowance (SiC glass and CFRP) | 0 / 0 | 1 | 195 | 195 | Earth 100% | 78,000 |
| beaming / Laboratory optical source | acquisition metrology and mechanisms allowance (ceramic optics electronics Al) | 0 / 0 | 1 | 58 | 58 | Earth 100% | 23,200 |
| beaming / Laboratory optical source | conversion and field services (SiC Cu Al) | 0 / 0 | 1 | 32 | 32 | Earth 100% | 12,800 |
| beaming / Laboratory optical source | coolant skid (Al stainless and fluid) | 0 / 0 | 1 | 40 | 40 | Earth 100% | 16,000 |
| beaming / Laboratory optical source | radiator modules (Al composite) | 0 / 0 | 9 | 12 | 108 | Earth 100% | 43,200 |
| beaming / Laboratory optical source | brackets and harness (Al Ti and Cu) | 0 / 0 | 1 | 23 | 23 | Earth 100% | 9,200 |

Build and independently check from the swarm root with the design interpreter using `-B bom/calcs/bom.py` and `-B bom/calcs/verify.py`. Each owner JSON and design-note fingerprint is recorded for the final build.
