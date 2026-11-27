# MD2 · Civil export service on the Moon and Mercury

Mercury needs a smaller first terminal and a larger regional one than the previous review indicated. At the first site, **144 t of utility equipment** can serve the fixed 222.681 t/year freight demand in the 350 K cooling case, even with one branch and one additional cooling group offline. At regional scale, buying whole maintenance stages raises peak demand from **22,205 to 29,989 t per district-year** for the same customer cohorts. The Moon still offers 500 t/year and expects 450 t/year at the depot. Both bodies have **zero qualified exports**. The first-site Mercury planning total falls from **8,896 to 8,488 t**. Of that total, **8,286.875 t remains an allowance** even after assigning four exterior cart aprons to the civil account. The review establishes utility and freight requirements. It leaves the active accelerator and its delivery service unsized. [Machine-readable result](../swarm/massdriver/accelerator/system/out/accelerator_system.json) · [Overview plate](../cad/v4/massdriver/system/mercury_service_overview.png)

## CONFIRMED

**Lunar freight and power.** Ten campuses each offer 50 t/year. At the project’s 90% receipt assumption that is 450 t/year of glass at the L2-vicinity depot. Delivering 500 t/year at the same yield would require 555.556 t/year tendered. The 2.50 km/s reference case budgets **767.895 MWh/year** at the surface. Of this, 434.028 MWh goes to the offered glass, 65.104 MWh to the assumed 15% additional moving mass, and 268.763 MWh to conversion losses. The grid allocation averages 87.66 kW over 8,760 h or **255.97 kW** over 3,000 working hours. Depot handling adds 31.020 MWh/year after rendezvous. Both figures exclude a qualified capture and orbit-matching service. The **65% grid-to-moving-mass conversion** is an owner assumption with no measured site efficiency. [Lunar factory account](../swarm/moon/out/industrial.json) · [Owner conversion assumption](../swarm/massdriver/params.yaml)

**Mercury freight and power.** A founding shipment weighs 6.459 t. A full set of founding, age-8, age-10 and age-16 consignments tenders **12.371 t**. Eighteen such sets require 222.681 t/year. The surface service buys 45 MJ/kg by owner assumption. From Mercury’s surface at rest to a circular orbit at 200 km, the ideal change in cargo energy is 4.858 MJ/kg using the difference in specific mechanical energies. With only the parked cargo exporting net energy, 40.142 MJ/kg remains as surface heat. The resulting 10.80% is a whole-service accounting ratio. It incorporates the assumed electricity purchase and gives no component conversion efficiency. Rotation, plane changes and carrier energy crossing the accounting boundary require separate treatment. [MD manifest](../swarm/massdriver/accelerator/out/integer_manifest.csv) · [MD service inputs](../swarm/massdriver/accelerator/params.yaml) · [JPL constants](https://ssd.jpl.nasa.gov/astro_par.html) · [JPL radii](https://ssd.jpl.nasa.gov/planets/phys_par.html)

**Historical comparison.** In NASA SP-428, Arnold and colleagues estimated **3,130 t** for a lunar system processing 650,000 metric t/year at 49% operating time. They counted kinetic-power equipment and used an approximate structural allowance. Their **96.4%** is a calculated electrical-to-kinetic efficiency. In the same volume, the lunar supply-base study lists **250 t** for its driver installation, **60 t** separately for trim stations, and **130 t** separately for solar-array mirrors. The table gives **800 t** for the lunar surface base, with initial power for 30,000 t/year and installation capacity for 600,000 t/year. The two published mass totals cover different equipment. The initial 30,000 t/year alone is 60 times the proposed lunar tender. Neither study provides a Mercury mass estimator or an as-built efficiency for either body. The MD2 144 t figure covers civil utilities only. Adding a historical driver total to it would double-count some services and leave others unpriced. [SP-428, printed pp. 124–125, PDF pp. 136–137](https://ntrs.nasa.gov/api/citations/19790024054/downloads/19790024054.pdf#page=136) · [SP-428, tables 2–3, printed pp. 212–213, PDF pp. 224–225](https://ntrs.nasa.gov/api/citations/19790024054/downloads/19790024054.pdf#page=224)

## CHANGED

### Lunar heat rejection

The lunar factory reported conversion loss without assigning it a dedicated radiator. If its 268.763 MWh/year dissipates over 3,000 operating hours, the thermal service is **89.59 kW**. If the ancillary moving energy also returns locally as heat, it becomes **111.29 kW**. The second partition adds no regeneration credit. Assuming a uniform 350 K emitting face, project dusty emissivity 0.78 and one-sided exchange with an effective 250 K sink, the two values need **182.5 or 226.7 m²** of effective emitting area. At a 300 K sink they require **293.3 or 364.3 m²**. Equal face and sink temperatures give zero net rejection. These are *effective* areas before fin losses, shading geometry, dust progression or downtime. The 350 K face is an MD2 design assumption. A measured effective incident flux is essential before sharing a panel with the existing factory. [Lunar thermal inputs](../swarm/moon/params.yaml) · [Six signed heat cases](../swarm/massdriver/accelerator/system/out/accelerator_system.json)

### Mercury first-site iterations

The first-site screen holds the MD four-visit demand and 2,615.949 productive hours fixed. A full utility branch outage coincides with loss of 20% of the groups in the surviving branch, rounded **up** to the next whole group. Each group contains 20 one-sided 100 m² heat rejection panels and four pump/shade stations. The redesign keeps all the non-cooling BLK1 equipment in each branch. The MD panel model supplies signed heat at each sink temperature. I subtract panel pumping from useful rejection and add its electricity to the grid. The heat and power numbers assume dispatch can be spread through the productive window. [Owner utility inventory](../swarm/massdriver/out/blk1_terminal_parts.csv) · [MD fin and pump model](../swarm/massdriver/accelerator/out/radiator_design.csv)

| Two-branch site | Utility mass | Available panels under both outages | Capacity at 330 K | Capacity at 350 K | Decision at 222.681 t/year |
|---|---:|---:|---:|---:|---|
| MD, 20 groups per branch | 552 t | 320 | 3,031.3 t/yr | 1,971.9 t/yr | Excess installed cooling at first site |
| Trial, 2 groups per branch | 120 t | 20 | 189.5 t/yr | 123.2 t/yr | Misses both demand cases |
| Selected, 3 groups per branch | **144 t** | **40** | **378.9 t/yr** | **246.5 t/yr** | **Passes both** |

At 350 K the fixed demand requires **37 live panels, 3,700 m²**, out of 4,000 m² available and 12,000 m² installed. The whole site's service heat is 0.949 MW while working, before incremental panel pumping. The work-window bus draw including pumping is **1.065 MW**, or **0.318 MW** averaged over 8,766 h. At 330 K, 24 live panels suffice. At 400 K the MD panel gains 21.27 kW from its surroundings, and all three sites have zero dispatch capacity. The surviving branch carries the original 25 MW bus allowance. An annual or work-window average cannot establish instantaneous demand. [Calculated thermal and outage cases](../swarm/massdriver/accelerator/system/out/accelerator_system.json)

| Selected first-site equipment | Count | Mass | Imported mass, conditional |
|---|---:|---:|---:|
| Shielded radiator panel | 120 | 48 t | 9.530–21.525 t |
| Pump and shade station | 24 | 24 t | 7.200 t |
| Bus isolation and power equipment | 8 | 8 t | 2.960 t |
| Receiving and inspection bay | 4 | 24 t | 1.680 t |
| Handling and metrology cart | 8 | 16 t | 3.680 t |
| Return-goods and spares store | 4 | 12 t | 1.320 t |
| Utility trench and connectors | 8 | 12 t | 2.040 t |
| **Total** | | **144 t** | **28.410–40.405 t** |

Imported mass spans **19.73–28.06%** of the identified utilities. Conditional local fabrication accounts for **103.595–115.590 t**. The range follows MD’s unresolved panel stock and fluid purchases. Other unit masses and sourcing fractions are project allocations. Extending those fractions to the entire site has no component basis. [Site BOM](../cad/v4/massdriver/system/mercury_service_site_bom.json)

### Mercury capital and import budget

The four exterior cart aprons occupy a 12 × 6 m standing area apiece outside the receipt bays. Each accommodates the 5 × 3 m stationary cart envelope. Each apron uses 24 × 12 removable square tiles on a 0.5 m pitch. The assumed 4 mm joints, 80 mm thickness and 2,500 kg/m³ bulk density give **49.2032 kg per tile** and **56.682 t** for 1,152 tiles. Local oxide is a sourcing assumption. This is geometric stock weight. Subgrade preparation, bearing capacity, joints, rejects, spares and haulage require site evidence. The CAD site extent is 153.5 × 206 m and the equipment envelopes have no volumetric intersections. [Pavement assumptions](../swarm/massdriver/accelerator/system/notes/apron.json) · [Section BOM](../cad/v4/massdriver/system/apron_section_bom.json)

| First-site capital account | MD | MD2 civil concept |
|---|---:|---:|
| Itemized utilities | 552.000 t | 144.000 t |
| MD pallets and footing pads inside the allowance | 0.443 t | 0.443 t |
| Exterior cart apron tile stock inside the allowance | — | 56.682 t |
| Unassigned allowance | 8,343.557 t | **8,286.875 t** |
| **Total planning allocation** | **8,896.000 t** | **8,488.000 t** |

The identified rows total **201.125 t**, including both ground and orbital pallets. These categories exclude the lunar depot, expendable tugs and Mercury’s regional expansion blocks. Allocating the aprons inside the 8,344 t account is an MD2 proposal, conditional on the exterior pads being absent from the site civil contract. If civil works already buy the pads, the MD unresolved balance of 8,343.557 t applies. The 408 t decrease comes entirely from changing installed cooling equipment. The **8,488 t** figure remains a planning allocation with no verified upper or lower bound for the missing equipment. [Prior capital ledger](../swarm/massdriver/accelerator/out/capital_reconciliation.csv) · [MD2 account](../swarm/massdriver/accelerator/system/out/accelerator_system.json)

BLK1 reserves annual imports for overhaul at 1.5% of port import mass plus full replacement over 20 years. Applying both charges to MD’s wet-panel reclassification changes its full-site **11–12** funded service sets to **10–12**. The 144 t design funds **14** sets in both panel sourcing cases, **173.196 t tendered** and **12.768 expected new pairs/year** at the project’s 0.912 acceptance. Each set funds all four service ages. The calculation preserves BLK1's implicit 2,724.960 t import reservation for the entire non-utility account, even though its sourcing is unverified. An additional **16.04–28.04 t** of imported capital beyond that reservation exhausts the annual funding margin for the 14th set. These are buying limits under the 1,000 t/year inbound scenario. [BLK1 funding inputs](../swarm/massdriver/out/blk1_service.json) · [MD unit procurement](../swarm/massdriver/accelerator/out/procurement.json)

### Regional demand and route choice

I reconstructed each year's original tender from that year's founding cohort and the founding cohorts eight, ten and sixteen years earlier, applying the project acceptance factor. This reproduced all 6,001 annual freight records before changing a manifest. Substituting a whole maintenance stage per independent visit left the founding demand at **17,761.006 t/year** and raised peak demand per district from **22,205.471 to 29,989.072 t/year**. Network peak rose from about **16.59 to 22.40 million t/year**. This is the mass required to preserve the original demand schedule. The additional factory production, transport energy and customer deliveries have not been demonstrated. [Regional history](../swarm/mercury/out/reference_history.json) · [Dated shipment masses](../swarm/massdriver/accelerator/out/integer_manifest.csv)

At the revised peak, a district requires **374.863 GWh/year** of base surface service and **334.395 GWh/year** of surface heat rejection before incremental pumping. At 330 K, pumping adds 0.499 GWh/year and the resulting bus draw is **143.49 MW** during work or **42.82 MW** over the year. At 330 K the integer requirement rises from nine full utility blocks to **11** with one down, costing **3,036 t** of utilities per peak district. At 350 K it rises from 13 to **17**, or **4,692 t**. The regional full blocks and the modular first-site branches are two different procurements. [Regional capacity cases](../swarm/massdriver/accelerator/system/out/accelerator_system.json)

| Civil service architecture | Comparable obligation | Decision |
|---|---|---|
| Mercury parking handoff, dedicated powered tugs | 72 independent transfers, 222.681 t tender, 2.784 GWh surface and 18.626 GWh cruise electricity for 18 sets | Reference case. Each visit buys its own stage. The carrier must complete insertion and match the departing tug. |
| Mercury parking handoff, shared tugs to a common berth | The same customer demand in 33 transfers, 180.043 t tender and 2.251 GWh surface electricity before local distribution | Saves 42.638 t of tender and 0.533 GWh of surface electricity if customers share a berth. Final distribution and its energy still need a manifest. |
| Direct Mercury departure to the heliocentric customer | A direct departure still needs destination velocity matching and cargo acceptance. No complete vehicle or purchase account exists. | Keep the parking and powered-transfer reference. A direct service cannot yet support a quantitative saving. |

For the Moon, specify delivery as weighed glass accepted at the L2-vicinity depot. A matched powered carrier can tender to that receiving interface. Independent propulsion, carrier return, losses and energy remain open in either a direct-to-vicinity service or an intermediate parking-and-tug service. The existing 38.244 t depot-and-tray account buys post-rendezvous handling. Dawn provides flight precedent for solar-electric transport with xenon. The Mercury magnesium stages still require qualification. [Project route comparison](../swarm/massdriver/accelerator/out/review.json) · [NASA Dawn propulsion](https://science.nasa.gov/mission/dawn/technology/ion-propulsion/)

## ERRORS FOUND

1. MD repriced maintenance visits for the first Earth-supplied site but reused BLK1's regional peak based on fractional maintenance stages. Correcting the cohort history adds **7,783.601 t/year** at the peak district.
2. MD updated the import charge for scheduled panel replacement while omitting the corresponding change to BLK1's routine overhaul. The omission costs **0.473–1.672 t/year** of additional Earth imports in its full first-site case.
3. Installing entire cooling fields with each first-site standby branch obscured the discrete group outage. A two-group branch loses half its available panels when one group fails. The three-group branch passes at 350 K with only three live panels to spare in the fixed-demand case.
4. The first CAD checker counted GLB face primitives as separate equipment items. Reading the glTF mesh instances gives the correct **180 site envelopes, 12 tile samples and one stationary cart**. The checker also compares transformed STEP and GLB bounds, valid solids, site envelope clearances and tile mass from reimported solid volume. [Readback results](../swarm/massdriver/accelerator/system/out/verification.json)

## OPEN

- **Active accelerator sizing is incomplete.** Payload and cadence per bucket, acceleration and track length, per-shot energy, transient power, guideway and drive mass per kilometre, storage, conditioning, controls, alignment and bucket recovery remain unassigned. The active track section and flight bucket have no CAD deliverable. The available assemblies depict the civil site, apron section and parked handling cart. A complete accelerator mass, local/import fraction and qualifying throughput remain unavailable.
- **Delivery remains unqualified on both bodies.** Custody at the receiver requires arrival matching, capture, handling, rejected-lot accounting and a sustained operating window. Assess powered-carrier mass and losses separately from surface energy. The MD2 6,001-year replay holds customer demand fixed and does not recompute factory growth, supply exhaustion, power production or first-customer dates.
- **The Mercury thermal result depends on the site's effective sink.** The warm-case margin is 23.8 t/year of annual service at the fixed first-site demand. Most of that margin can disappear with unmodeled heat leakage, shared headers, pump parasitics, downtime or dust. No site heat-flux survey, time-resolved common bus simulation, pump curve, full-loop transient or common-cause reliability evidence closes those items. Lunar area also depends on whether the additional moving energy returns as local heat.
- **The apron estimate is conditional.** Qualify ceramic under the loaded cart wheel, including wheel contact, pad edges, grade settlement, repeated loads and thermal cycling. Confirm that the receipt hall procurement stops at the exterior threshold. The full residual import reservation remains the dominant financing uncertainty.

**Reproduction.** From the design directory run the following commands. They update MD2 outputs only. The plate renderer uses two CPU threads and eight Cycles samples, within the shared-machine limit.

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
.venv-dyson/bin/python swarm/massdriver/accelerator/system/calcs/service.py
.venv-dyson/bin/python cad/v4/massdriver/system/build.py
/opt/blender-dl/blender-4.2.3-linux-x64/blender -b --factory-startup -t 2 -P cad/v4/massdriver/system/render.py
.venv-dyson/bin/python cad/v4/massdriver/system/plate.py
.venv-dyson/bin/python swarm/massdriver/accelerator/system/calcs/check.py
```

The scoped checks passed 28 Mercury thermal and outage cases, six lunar flux cases, six procurement variants and three CAD readbacks. The 1920 × 1080 overview was opened and its legend revised to identify the visible handling carts. Global engine and swarm evaluation snapshots were not refreshed in this scope. [Calculator](../swarm/massdriver/accelerator/system/calcs/service.py) · [Independent checks](../swarm/massdriver/accelerator/system/calcs/check.py) · [Site STEP](../cad/v4/massdriver/system/mercury_service_site.step) · [Site GLB](../cad/v4/massdriver/system/mercury_service_site.glb) · [Plate](../cad/v4/massdriver/system/mercury_service_overview.png)

## SOURCES

- NASA Ames, *Space Resources and Space Settlements*, SP-428. The full PDF was downloaded and the two published estimates checked against printed pp. 124–125 and 212–213. PDF SHA-256 is `cfa74e3b281a303e8e79c5cf8d608c7c19089515f5b4d7883f5c305f7ac2c9a3`. [NASA volume record](https://ntrs.nasa.gov/citations/19790024054) · [Engineering chapter record](https://ntrs.nasa.gov/citations/19790024061) · [Full volume](https://ntrs.nasa.gov/api/citations/19790024054/downloads/19790024054.pdf)
- JPL Solar System Dynamics, planetary gravitational parameters and mean radii. [Astrodynamic parameters](https://ssd.jpl.nasa.gov/astro_par.html) · [Physical parameters](https://ssd.jpl.nasa.gov/planets/phys_par.html)
- NIST, CODATA Stefan–Boltzmann constant, used for the one-sided lunar radiative exchange. [NIST constant](https://physics.nist.gov/cgi-bin/cuu/Value?sigma)
- NASA, Dawn mission description of flight ion propulsion. [Dawn propulsion](https://science.nasa.gov/mission/dawn/technology/ion-propulsion/)
- The historical study figures are literature estimates. The assumed efficiencies, service prices, radiator cassette performance, productive hours, import fractions and local materials carry their project provenance in the linked inputs. MD2 apron geometry, density, uniform lunar emitting face, equipment placements and decision to split cooling groups are unverified engineering assumptions. Fourteen project inputs have SHA-256 fingerprints in the machine-readable result. [Input record](../swarm/massdriver/accelerator/system/out/accelerator_system.json)
