# Mercury freight terminal • 27 November 2026

The first factory can afford to send about **168 tonnes a year** when Earth supplies its precision parts and all four shipment ages are in service. One freight service block with an independent standby meets that demand on paper. The earlier, much larger regional economy would need **four active blocks at first and five at its peak per full district**, plus a standby. Cooling, electricity, positive orbital custody and continuing replacement funding all have to be purchased. Qualified surface-to-orbit capacity is **zero**. The table below specifies conventional surface-terminal equipment. The accelerator, instantaneous supply and orbital service remain unpriced.

All facility numbers are project **ASSUMPTIONS** or calculations from them. “Block” means a separately metered freight service with power, heat rejection, handling and an orbital handoff. Its rating is a requirement on the service provider. Actual accelerator counts per block are unknown. Separate stocks of flight hardware are recorded in the [service ledger](../out/blk1_service.json) and the [purchasing table](../out/blk1_terminal_parts.csv).

## Where the freight goes

Four packed customer racks total 2,877.635 kg. The separate dry transfer stage adds 880.210 kg and cruise magnesium adds 2,701.399 kg. Gross departure is **6,459.244 kg per first attempt**. An orbit-matched parking handoff is followed by the R3 low-thrust transfer and a metered checkout at 0.65 AU. The R3 expected acceptance is 0.96 × 0.95 = 0.912. Additional stowage for stage and propellant, packaged-load dynamics and collision-free arrival remain open. Manifest the extra articles separately with positive carrier custody. One consignment may require several carrier movements.

The given 4.25 km/s Mercury escape scale costs 9.031 MJ/kg ideally and leaves zero planet-relative speed at infinity. Using JPL's solar gravity and Mercury semimajor axis, vis-viva for a circular coplanar 0.38709927-to-0.65 AU ellipse gives 5.725 km/s heliocentric departure increment, 5.024 km/s velocity matching at the outer end and 68.20 days on the ellipse. Mercury eccentricity, polar site geometry and the destination plane preclude treating this as a dated flight. The selected ledger separately buys surface-to-parking service at 45 MJ/kg and models a 13 km/s integrated electric-transfer allowance with a 3.25-year dispatch-to-load lag. Only the latter enters the customer calendar. [JPL elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html) · [JPL constants](https://ssd.jpl.nasa.gov/astro_par.html) · [MERC service](../../mercury/out/mercury.json)

## Surface hardware allocation

Dimensions are bounding boxes in metres. Counts are for **one** service block. Multiply by two for the first site and by six for the peak regional site. Each part repeats a district support article on a newly charged terminal purchase. The industrial district keeps its original cooling allocation. Local shares credit bulk structures and conductors. Purchased parts arrive from Earth. Allocations for motor operation, ancillary control and cooling must fit the common 25 MW bus purchase.

| Assembly | Count | Dimensions, m | Material and source | Each / block, t | Duty or required service |
|---|---:|---|---|---:|---|
| One-sided cooling panel | 400 | 10 × 10 × 0.12 | Local Al channels/ceramic face, bought seals and fluids | 0.40 / 160 | 40,000 m² installed, 32,000 m² active after four group outages |
| Pump and shade station | 80 | 6 × 4 × 3 folded | Local Al baffle and ceramic feet, Earth pumps | 1 / 80 | Four per 2,000 m² group. At 330 K sink each active group rejects 897 kW. Hydraulic drops and pump input await a flow test. |
| Bus isolation skid | 4 | 3 × 2 × 2 | Local Al/ceramic, Earth switches | 1 / 4 | Four-way load share requires 6.25 MW per feed. Rating and fault-interruption test open. |
| Receiving/inspection bay | 2 | 24 × 12 × 6 | Local frame, ceramic footing and glass, purchased fittings | 6 / 12 | Two segregated receiving and release positions |
| Handling and measurement cart | 4 | 5 × 3 × 2 | Local frame/rails, Earth drives and metrology | 2 / 8 | Verify rail loads with the heaviest packaged article |
| Return/spares store | 2 | 12 × 8 × 5 | Local racks/footings, Earth seals | 3 / 6 | Clean outgoing goods and segregated returns |
| Trench and connectors | 4 | 50 × 1 × 1 | Local conductors and ceramic ducts, Earth controls | 1.5 / 6 | Independent feeds and isolation points |
| **Identified** | | | **45.84 t Earth per block** | **276 per block** | **25 MW at productive-hour load** |

Six blocks account for 1,656 t of the old 10,000 t port envelope. The **8,344 t residual is an allowance**, with no weighed accelerator, orbital berth, seasonal survival system or storage equipment BOM. First site sizing retains the entire residual and installs two utility blocks, totaling **8,896 t** of capital charged, including **2,816.64 t Earth**. The 1,104 t deferred is exclusively identified utility hardware. Ballistic cargo release has no accepted Mercury design. The design record contains no stage count, guideway length, capacitor/flywheel sizing, transient input rating or measured wear life for the accelerator.

## Power and heat trade

The R3 first operating year tenders 17,761.006 t. Multiplying by 45 MJ/kg gives 222.013 GWh. At an assumed 55% surface heat partition, the terminal rejects 122.107 GWh. Over a 10% shortened operating window of 2,615.949 h this requires **84.869 MW bus and 46.678 MW cooling**. Meter surface electrical input, heat and outgoing power/energy at the custody boundary. The remaining 45% is an unresolved export/other-energy allocation. District energy already runs to its published annual limit in the first growth year. Stagger work or supply the missing power if dispatch and process demand coincide.

The block capacity is the lesser of usable bus and heat-equivalent electrical power, times productive hours divided by specific energy. The one-sided radiator uses ε = 0.88, face 380 K, effective incident-radiation temperature below and 20% group outages. An entire separate block is also offline under the single-block failure case. Capacities include these two concurrent losses. Recheck the combined factory and terminal dispatch against actual illumination, baffle view factors and seasonal restart power before assigning capacity.

| Effective sink / heat share | Net W/m² | Bus available per block, MW | Gross t/block/year | Five working blocks, t/year |
|---|---:|---:|---:|---:|
| 270 K / 55% | 775.3 | 25.00 | 5,232 | 26,159 |
| 330 K / 55% | 448.7 | 25.00 | 5,232 | 26,159 |
| 350 K / 55% | 291.7 | 16.97 | 3,551 | 17,757 |
| 400 K / 55% | −237.0 | 0 | 0 | 0 |
| 330 K / all bus energy to ground heat, conservative stress | 448.7 | 14.36 | 3,005 | 15,024 |

At the first site's actual funded-case throughput, one block works about 3.2% of its annual capacity. An 18-attempt founding batch uses 1.453 GWh at the surface. The stationary mix of 72 consignments/year uses 2.100 GWh. At the reference bus draw the latter needs about 84 h/year. Cycles of a particular carrier, bearing or switch cannot be inferred from consignment count. Funding a complete port inventory every 20 years consumes **140.832 t/year of Earth parts** in addition to routine maintenance. This deliberately gives no salvage credit. A continuously busy block could see 52,319 productive hours and 104,638 t over that interval. Qualify dust ingress, thermal-cycle leakage, alignment drift, electrical insulation and vibration with measured operating hours, interventions and rejected shipments.

## Expansion against annual demand

Iteration 1 tested the old 40,000 t/yr yard nameplate against the actual annual R3 cargo, including service parts. The district requirement peaks at **22,205.47 t/yr**, above its startup load. Iteration 2 reserved six service blocks everywhere. Iteration 3 starts the Earth-supplied site with two and opens additional service only against a funded increase in demand. For the separate regional-growth counterfactual, take the ceiling of gross demand per district divided by 5,231.897 t/yr and add one local spare. Round the number of districts up to whole sites. Place expansion orders three years before use (ASSUMPTION); pre-existing orders are necessary to cover the first year. No expansion order in this trace is funded. The fractional R3 district is a workload equivalent. Integer site rounding creates temporary additional capital needs.

| Year if regional growth resumes after the new port gate | Gross t/year | Blocks across network, including local standbys |
|---|---:|---:|
| 2259 | 17,761 | 5 |
| 2283 | 35,778 | 10 |
| 2308 | 71,472 | 20 |
| 2358 | 285,862 | 80 |
| 2514, peak demand | 16,587,487 | 4,482 |

All 6,001 bounded regional years fit the 330 K capacity with at most six blocks per site under these assumptions. The annual order table covers startup, saturation and the next 26 calendar entries. At 350 K five operating blocks miss even the first R3 year by about 4 t. A site above that limit meters and holds lots upstream. At the first Earth-supplied site's 168 t/year, expanding the original regional calendar would require additional inbound precision freight, transit capacity and discrete site funding. [Annual fleet and lead-time table](../out/blk1_scaling.csv)

## Comparison with demonstrators

| Evidence opened in this review | Transferable evidence | Mercury qualification still required |
|---|---|---|
| O’Neill and Kolm, MD2 | Instrumented laboratory moving articles and a working experimental drive | Populated multi-metre PV/compute assemblies, capture and receiving acceptance |
| Ames SP-428, engineering chapter | Lunar mass optimization treated heating, guidance and payload handling | A site-specific civil estimate and full-life Mercury vendor quotation |
| Kolm and Mongeau, IEEE | Contactless and contact systems have different wear and electrical limitations | Availability, parts consumption and heat measurements on the selected service |
| US Navy, EMALS/AAG | Reported 10,000 aircraft launches and recoveries in shipboard operation | Applicable lifetime distribution for Mercury cargo service and its different loads |

The historical experiments establish what their authors tested. None supplies Mercury payload survival, bus-to-orbit efficiency, carrier recovery or capacity under partial cooling outages. [O’Neill and Kolm](https://ntrs.nasa.gov/citations/19790069292) · [SP-428](https://ntrs.nasa.gov/citations/19790024054) · [Engineering chapter](https://ntrs.nasa.gov/citations/19790024061) · [IEEE paper](https://ntrs.nasa.gov/citations/19840049221) · [NAVAIR milestone](https://www.navair.navy.mil/news/EMALS-and-AAG-reach-10000-aircraft-launches-and-recoveries/Tue-07052022-1019)
