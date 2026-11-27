# Building the first district from landed equipment

A 10 t machining workshop can measure parts, press coupons and service tools. It has no bulk refinery or complete power field. In this design it helps accept a **separately delivered** factory. A 100 t productive cell starts in **2093**, ten such cells in **2149**, and a 100,000 t district in **2245**, conditional on annual Earth freight rising from 10 to 100 to 1,000 t. Without that transport expansion and the assumed local metal yields, the sequence stops. Both SPX scenarios manifest only 110 t of Earth cargo to Mercury in total.

All dates, rates, assembly assignments, process yields and local-content figures are **engineering ASSUMPTIONS or calculations from project inputs**. Each acceptance gate is conditional. A completed block becomes productive the following annual interval. No site has accepted a factory.

## What arrives and what it earns

| Gate | Imported cargo | Work and acceptance |
|---|---|---|
| 2057, LOG first 10 t workshop | 2.45 t mill, 1.95 t coupon press, 1.60 t stock, 0.58 t metrology, 0.81 t robots, 0.68 t enclosure, 0.54 t cabinet, 0.62 t spares, 0.77 t chiller | Survey/unload, gauge standard coupons and prove recovery from darkness. Counts as 10 t auxiliary. It earns zero industrial copy mass. |
| 2061, 2069, 2075 | Three separate 10 t lots. Reassign the last three pilot slots to the industrial seed. First carries the survival/handling/solar boot rack, the next two bring excavation, controls and milling. | Record serial numbers and cold-start power. The boot rack remains auxiliary. Reassignment requires aligned landing sites and rack fit. |
| Every two years 2077–2089 | Seven additional, unmanifested 10 t lots complete refinery vessels, chemistry, sheet and tube tooling, utilities, assembly, service and inspection. | Newly purchased Mercury landings are required. The earlier 2045–2075 ten-flight factory option uses overlapping slots and contributes zero extra cargo here. |
| 2090–2092 commissioning, gate at start of 2093 | Of 110 t landed overall, 90 t is installed productive hardware. Local casting finishes the remaining 10 t of the cell. | Move 280,000 kg civil fill, process 220,994 kg feed and budget 2.315 million MJ (0.643 GWh). At least 2,947 productive hours are needed, against 8,720 h over three years at the later district duty. Meter the actual cold restart, metal yield, dimensional acceptance and power. |

The 100 t founder has **10% local as-built mass**. Its prospective early copy has **73.626% local finished mass**. At 10 t the workshop is entirely landed. The elapsed 36 years from workshop to founder corresponds to 10.84 years per mass doubling between endpoints and is dominated by deliveries. No self-replication rate can be measured from that interval. The 85° N landing study and 89° N industrial ridge require a co-site survey or surface haul. The shipment masses and dates presume cargo can be delivered to the working location. [Landed sequence](../../logistics/out/blk1_seed_lots.csv) · [Parent startup recipe](../out/mercury_r2.json)

## Factory generations

Closure below measures locally finished material in the **increment being built**, excluding continuing wear and imported freight packaging. The second Earth number in each row is continuing overhaul plus tool kits during that growth stage. Energy is local surface process energy including routine overhaul. A partly finished cell consumes material, energy and freight but earns zero throughput. No orbital export is required during bootstrap.

| Opening → accepted installed plant | Local production and qualification | End year | Equivalent doubling, yr | Local build share | Earth capital + maintenance, t | Surface GWh | Feed processed, t |
|---|---|---:|---:|---:|---:|---:|---:|
| 100 t → 1 kt | Nine more early cells. Cast frames, draw glass and conductors, excavate/cast/machine test stock. Earth supplies all active PV strips, spindle assemblies, optical heads and controls. | 2149 | 16.86 | 73.626% | 237.37 + 260.97 | 94.48 | 20,763 |
| 1 → 10 kt | Add 80 early cells and 10 support groups. Add vacuum refining, grinding, dimensional inspection, bus isolation and heat rejection. Pass a duplicate assembly using locally made mechanical surfaces. | 2199 | 15.05 | 74.406% | 2,303.42 + 2,527.15 | 953.33 | 209,506 |
| 10 → 100 kt | Add 810 mature cells and 90 support groups. Machine housings for ten previously imported SKUs. Install sealed working elements after dimensional and contamination checks. | 2245 | 13.85 | 75.574% | 21,983.14 + 22,752.55 | 9,293.44 | 2,042,343 |
| Separate first port budget, 8,896 t | Dedicate two conventional terminal utility blocks. Reserve the full unresolved transport balance; flight acceptance remains a separate gate. | 2258 | — | 68.338% assumed | 2,816.64 + 10,104.51 | 1,971.94 | 433,358 |

Final stock is 90 early cells, 810 mature cells and 100 support groups, each 100 t. The 10 t workshop and 10 t boot rack remain outside this 100 kt stock; their long-term operation after commissioning earns no production credit. The plant and port stages need **62,985.75 t landed after the founder**. Adding the founder sequence gives **63,095.75 t**. These figures are net usable goods at Mercury. They exclude interplanetary carriers, propellant, rejected inbound lots and equivalent Earth launch mass. Build-stage surface activity after the founder totals 12,313.19 GWh. Scaling the old cheapest LOG freight price of 190.52 GWh per landed tonne to the whole program would alone exceed 12 million GWh; that extrapolation illustrates transport sensitivity, with no economy of scale credited. [Annual work ledger](../out/blk1_growth.csv) · [Resource and contract cases](../out/blk1_bootstrap.json)

![Accepted Mercury factory mass under staged and fixed Earth delivery caps. Fixed-cap curves end at the first maintenance shortfall.](../out/blk1_growth.png)

## Dispatch rule and resource balance

The parent 100 t R2 cell recipe recovers 75,226 kg local finished material from 1,387,385 kg common feed. It uses 16.411 million MJ on the proposed process. The growth ledger charges the larger mature-plant allowances of 15.261 kg ore, 2.520 kg civil movement, 250 MJ surface work and 0.040 m² web capacity per gross kg installed or overhauled. The simplifying whole-job allowances also apply to purchased stock inside an installed assembly. This conservatively reserves local processing capacity. Civil fill and material rejected in processing earn zero installed mass. Sample return, yield and current stability on site remain essential.

Per operating cell the mature-year budgets are 46.506 t of dry work, 494.124 t combined excavation/handling, 377.859 t refining, 13,951.7 m² of web and 5.755 million MJ. Early and intermediate cohorts receive 60% and 80% of these budgets while learning and waiting for support. Reserve 1.5% of installed capital annually for general overhaul at the matching purchased share. Separately reserve **454.46 kg per productive cell per year** for the full purchased R2 wear-kit schedule, calculated from installed counts, kit masses and productive hours divided by service lives. The earlier stages carry the full wear allowance despite reduced productivity. The port has an additional retirement allowance once operating. Long-term whole-factory obsolescence beyond these allowances is open.

After maintenance, spend the minimum of the five resource ceilings and incoming component budget on sequential work orders. Only accepted cells contribute to next year's capacities. All incoming goods are assumed to pass inspection and arrive before work starts. Lots carry up to 10 t net; unused space has no resale credit. Mature-stage annual deliveries can require **100 successful 10 t landings**. The annual table gives the required receipts; send orders at least two years earlier for kits with that modeled lead, reserve lots by shelf life, and verify the resulting flight manifest before converting any gate to a date. A failed critical bearing or metrology kit prevents commissioning even when aggregate tonnes pass. The calculation assumes correct SKU mix and forecastable lots, without a stochastic shelf-life or failure distribution.

| Iteration or stress | Result |
|---|---|
| Old imposed complete district at 2150 | Omits all intermediate installations and purchased parts. |
| Remove inbound bottleneck with up to 10,000 t/yr per stage | 100 kt in 2147, port budget in 2148. This isolates the rate required for the old date to be plausible. |
| Fixed 10 / fixed 100 t/yr | Maintenance shortfall first occurs at 1.2 / 12.7 kt accepted stock respectively. Neither funds the district. |
| Staged 10 / 100 / 1,000 t/yr | 100 kt in 2245, port budget in 2258. Identified capital remains conditional on suppliers and landings. |
| Halve productive capacity / miss first maintenance lot | Port gate moves to 2291 / 2259. The single-year outage assumes successful safe hibernation and restart. |
| Quadruple tool-kit consumption | Only 500 t of plant accepted before the 10 t/yr contract fails maintenance in 2137. |

NASA laboratory work directly supports electrolysis of molten regolith simulant into metallic products and oxygen. Blue Origin reports silicon and photovoltaic processing with lunar simulants. Neither experiment accepts Mercury ore grade, service hours, tool-kit life or an autonomous copy. The industrial reference therefore imports finished junctions and measures melt assays, machining yield, bearing life, PV electrical performance and dark recovery before substituting a local source. [NASA molten regolith experiments](https://ntrs.nasa.gov/citations/20110008524) · [Blue Origin laboratory work](https://www.blueorigin.com/news/blue-alchemist-powers-our-lunar-future)
