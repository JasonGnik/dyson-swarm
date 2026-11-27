# What SpaceX’s launch plan changes for the Moon and Mercury

Taking SpaceX’s targets seriously moves the 28 t Moon pilot forward to **2029** in the ambitious case and **2032** in the cautious case. It also brings forward a working 10 t Mercury workshop, at the price of a much larger orbital assembly campaign on the earliest available route. Neither achievement supplies the specialized equipment needed to expand a 100 t factory into an industrial district. With that equipment explicitly purchased and the port built, the first Mercury-made generator powering its own compute host arrives in **2292 or 2454**. If nobody supplies those parts, neither date holds. These are conditional design schedules as of 27 November 2026. Neither flight bookings nor Mercury industrial suppliers have been secured. [Dated evidence ledger](sources.md) · [Annual accounts and manifests](../out/schedules.json)

## Comparable milestones

| Milestone | Previous project reference | A · ambitious | B · cautious |
|---|---:|---:|---:|
| 28 t uncrewed lunar pilot on site | 2033 | **2029** | **2032** |
| First Earth-built demonstration satellite powering a co-located load, near Earth | 2040 central, LOG | 2030 | 2033 |
| First 906.477 t lunar campus including retained pilot hardware | Undated | 2031 | 2035 |
| Ten-campus 8,827.377 t lunar works installed | Undated design point | **2051** | **2055** |
| Independent 10 t Mercury workshop, earliest checkout among sampled feasible bookings | 2057 / 124 launches | **2036 / 334** | **2044 / 255** |
| Separate 100 t seed commissioned | 2073 assumed by MERC; alternative LOG manifest put final hardware on site in 2075 | 2053 / 2,527 additional launches | 2070 / 1,782 additional launches |
| First accepted 100 t daughter, excluding founder | 2078 conditional | **2059** | **2084** |
| Regional district plus its separate freight port, 100,000 + 10,000 t | 2150 assumed | **2287** | **2449** |
| First Mercury-made generator and compute host operating at 0.65 AU | 2155 conditional | **2292** | **2454** |
| Peak operating Mercury-made pairs in this one-district, 20-cohort order | Earlier multi-district program had a different scope | 18,260 in 2311 | 18,260 in 2473 |
| 10⁻⁶, 10⁻³, 10⁻² or 0.1 of solar luminosity intercepted | No bounded crossing in the previous industrial reference | None | None |

The early near-Earth mission uses an Earth-built article, with its own spacecraft-readiness assumption and one dedicated flight. LOG also studied an Earth-built inner-lane demonstrator with central arrival in 2056. Neither mission is evidence of Mercury production. The district date here is the first date on which the specified industrial design can start dispatch. A small imported prototype could precede it, subject to a separate qualified export and transfer service. [Old swarm overview](../../SWARM.md) · [Previous Logistics plan](../../logistics/notes/design.md) · [MERC district assumptions](../../mercury/notes/design.md)

## Flight opportunities and prices

The February interview supports a 10,000-flight/year objective. The October investor call gives an intermediate target of weekly then twice-weekly flights in 2027. SpaceX’s Louisiana plan targets thousands per year there after a first flight in 2029. **ASSUMPTION** for A: 52 completed flights in 2027, 250 in 2028, 1,500 in 2029 and 10,000 in 2030. The intermediate knots and the date of sustained full rate are model choices. Four is the observed 2026 count **through the cutoff**. Four to 10,000 is a 2,500-fold ramp. At a 30 h turnaround and perfect utilization, 10,000 launches need at least 35 ships; pads, boosters and weather add requirements. [SpaceX evidence and interviews](sources.md)

B stretches each ramp interval from 2026 by 2×. The commercial crew 2014→2017 promise and 2014→2020 result motivate that factor. Falcon Heavy’s Cape debut took longer than its early target; Flight 14 met its public half-year target. B is a delayed-success scenario, with **10,000 flights/year still assumed by 2034**. A separate run holds the fleet to 100/year. At the assumed project shares, the latter can launch the Earth demo but cannot support a lunar pilot or a Mercury workshop under the modeled campaign rules. These cases have no assigned probabilities. [Calibration evidence](sources.md)

| Annual fleet and project inputs | A | B |
|---|---:|---:|
| Fleet 2026 YTD / 2027 / 2028 / 2029 / 2030 | 4 / 52 / 250 / 1,500 / 10,000 | 4 / 14 / 52 / 114 / 250 |
| 2032 / 2034 fleet, flights/year | 10,000 / 10,000 | 1,500 / 10,000 |
| LEO cargo planning capacity | 100 t from 2027, 200 t from 2030 | 100 t from 2028 |
| Share reserved for Moon / Mercury | 2.5% / 4% | 2.5% / 4% |
| Independent service limits, Moon / Mercury launches per year | 240 / 360 | 110 / 110 |
| Lunar cargo service ready / Mercury orbital assembly ready | 2029 / 2034 | 2032 / 2040 |
| Full-load LEO cost proxy used to bill each whole flight | $100/kg | $1,400/kg |
| Launch-only cost per kg received on Moon, weighted over campaign | $2,127 | $29,654 |
| Launch-only cost per kg received on Mercury from Earth, weighted over campaign | $520,182 | $2,592,545 |

Shares, port ceilings, program readiness and early payload availability are **ASSUMPTIONS**. A allows one year after NASA’s 2028 crew target to qualify industrial cargo offload. B allows four. The independent Mercury assembly program starts in 2034/2040, allowing five/eight further years for stages, storage and robotic integration. The earliest landing years depend directly on these dates. The shares reserve most of the fleet for revenue and other internal projects. The ceilings represent dedicated pads, integration and receiving berths; they require new infrastructure. The annual cap applies to successful project bookings. Launches used for vehicle development and unrelated customers are outside this bill. The model assumes successful cargo campaigns, no launch failures, and rectangular missions within mass and packing allowances. Multi-pad operations, boil-off control and crane checkout remain unqualified. See the tanker and delay stresses below.

A bills full available flight capacity at the boundary of Musk’s mature cost target. B uses the roadshow’s Falcon Heavy $1,400/kg comparison as a deliberately higher engineering allowance. Neither value prices a Starship flight, the Mercury lander, or an empty pod occupying a payload bay. Charging full capacity on every partly filled flight makes that last cost visible. The resulting incremental **Earth launch expense proxies are $79.50 billion and $595.70 billion**. The published lunar freight offer of $100,000/kg would instead price the lunar tonnage alone at about $1.05 trillion in either case, if offered at this volume. These alternatives cannot be added together. Factory production, ship/depot development, cislunar operations, regional industry, depreciation and financing have no program price here. [SpaceX price and cost sources](sources.md)

## What actually arrives on the Moon

A one-way 6.30 km/s cargo mission with 365 s specific impulse, 120 t dry receiver, 1% vent and 0.2% trapped propellant gives a **728.035 t** fill for the 28 t pilot. The mass equation is (dry + cargo) × (R−1)/(0.99−0.002R), with R = exp(Δv/g₀Isp). This reproduces LOG independently. Each tanker offers 80% of nominal LEO tonnes; 97% enters the depot. The depot loses 0.05%/day between slots and passes 98% at the recipient interface. Every lunar sortie buys a fresh depot, all its tankers and one receiver. Launches are spaced within each year’s available slots and the model checks the 1,600 t depot capacity. Depot reuse could lower the count after storage and boil-off are demonstrated. These cargo assumptions serve a different mission from NASA’s crew HLS plan. [LOG baseline](../../logistics/calcs/campaign.py) · [OIG and current NASA plan](sources.md)

| Delivered cargo and hardware | A | B |
|---|---:|---:|
| Pilot launches, tanker + receiver + depot | 10 + 1 + 1 | 10 + 1 + 1 |
| Typical full mature cargo / fill / tankers | 100 t / 1,082.2 t / 8 | 72 t / 944.5 t / 13 |
| Total lunar tankers + receivers + depots | 887 + 116 + 116 = **1,119** | 1,919 + 149 + 149 = **2,217** |
| Cumulative Earth freight through commissioning | 10,464.58 t | 10,466.58 t |
| Of this, support, wear and process supplies | 3,538.13 t | 3,540.13 t |
| Finished glass fabricated on site for nine additional campuses | 1,902.55 t | 1,902.55 t |

Each pilot lands 28 t; 26.377 t counts toward installed plant. The first campus adds 880.1 t fully imported, with one calendar year for acceptance after receipt. Later campuses buy 668.706 t each and use 211.394 t of local finished glass from 245.807 t of gross glass stock. The model debits 18,000 robot-hours for assembly and 0.54 GWh per copy, against 3,000 hours and 0.60 GWh/year available per producing parent. Inventory can wait for robots; a robot cannot accumulate unused labor across years. The pilot receives a 2 t/year support allowance until handover. Each operating campus first needs 44.976 t/year of wear and replacements plus 10.486 t/year of chemical and process inputs. These values use the Moon parts and stock ledger. The published campus bus residual is under 0.001 kWh and both calculated heat peaks fit their rejection limits. The lunar program stops buying freight at full commissioning. Sustaining ten campuses beyond that requires roughly 557 t/year including pilot support. [Moon machine account](../../moon/out/industrial.json)

## What gets counted at Mercury

Mercury takes a direct Earth-origin industrial campaign. No lunar oxygen, factory output or mass-driver capacity is pledged to it. Sixteen new Earth–Mercury and Earth–Venus–Mercury options in eight sampled years from 2036 through 2052 supplement the existing 36 options. They use the project’s DE440s knots, finite burns and site screen. Independent numerical propagation in the inherited solver closes the new transfer legs to within 0.009 km. These are point-mass navigation calculations without flight qualification. Selection uses the earliest surface checkout with enough bookings, up to three years of assembly, one stack per sampled departure, disjoint launch slots and four days before departure for checkout. A mission designer could search more epochs or optimize for money instead. [Earlier windows](../out/early_windows.json) · [Original trajectory and stage records](../../logistics/out/mission_windows.json)

A 10 t net shipment includes another 11.7 t of surface handling and survival goods and the entire interplanetary stage train. The new manifest weighs dry hardware **and** counts bay volume at four paired tank assemblies per freighter. The separately delivered hydrolox and storable propellants are charged to distinct vehicles, each with 87.5% of nominal payload available and 98.5% transfer efficiency. These are fluid deliveries to assembled transfer stages. There is no direct Starship landing on Mercury in this design.

| First 10 t workshop comparison | Old central | A | B |
|---|---:|---:|---:|
| Departure → landed | Dec 2056 → June 2057 | May → Oct 2036 | May → Nov 2044 |
| Assembled stack in LEO | 3,835.6 t | 13,859.0 t | 8,693.3 t |
| Pod pairs / dry freighters | 297 / 75 | 1,044 / 261 | 659 / 165 |
| Fluid flights, hydrolox + storable | 49 combined | 66 + 7 | 78 + 12 |
| Total Earth launches | **124** | **334** | **255** |
| First campaign Earth launch-cost proxy | — | $6.68 billion | $35.70 billion |
| Same old 2056 trajectory with each fleet | 75 + 49 = 124 | **75 + 21 = 96** | **75 + 40 = 115** |

First-window cryogenic storage needs up to 1.87/1.11 MW of assumed cold-plant electrical input. Running the complete cold plant from first booking to departure would use at most 15.38/22.66 GWh. That is an engineering load to qualify. Changing from 100 to 200 t cannot double the number of empty tanks that fit in a fixed bay. Capping the first workshop at 200 launches gives **2038 with 187 launches** in A, **2046 with 145** in B. The later windows save 147 and 110 launches on the first article. Optimizing the entire eleven-stack campaign is a different objective; the machine-readable output gives the follow-on costs for both choices.

The ten additional 10 t seed packets serve a distinct job. Earth delivers 110 t total, through 2,861 or 2,037 project flights including the first workshop. The seed becomes operational the year after the last packet lands. This assumes stored modules survive until checkout, the boot equipment is commissioned in sequence, and a common surface site can be reached. The logistics solution lands near 85° N while the improved thermal case represents an 89° N ridge. Surface relocation or a new orbit and site acceptance is an **open condition** on every factory date. The 10 t test article by itself does not seed a 100 t plant. [Mercury reference and site class](../../mercury/notes/design.md)

## The industrial growth and lighting accounts

Once the seed is complete, a separate **UNVERIFIED regional delivery service** is assumed to deliver only the tonnage drawn, up to 5,000 t/year at the Mercury surface, including the correct precision SKUs. That trial capacity is rounded up from MERC’s 4,744 t/year growing-district purchasing case. It implies an industrial supplier and transport network outside this project. Its deliveries appear in a separate annual column, with **zero Earth launch credit**. Counting them as Earth-freighted would require a new upstream manifest and would invalidate these results. The parallel BLK1 study makes that Earth-supply requirement explicit: 63,096 t landed through first-port procurement, 62,986 t above the two SPX Earth manifests. Its different manufacturing and purchasing assumptions give a first customer in 2263 if that additional freight arrives. No SPX flight reservation covers it. BLK1 also charges 20-year port renewal; SPX averages overhaul across the integrated works and places only one 20-year production order. [BLK1 comparison](../../../review1127/BLK1.md)

The first daughter buys 24.774% of its build mass, with 5.2/13.3-year target intervals from the earlier replication cases. The remaining buildout uses the regional factory’s 77.094% locally fabricable core and 70% locally fabricable port. Each year starts with the operating plant, pays 1.5% overhaul first, then adds the least of requested growth, affordable purchases, processing power, mining, refining, dry-shop and array capacity. Partial machine lots represent work in progress in this continuous approximation. It counts 200 t as the first complete daughter and 110,000 t as the district/port commissioning threshold. Installed capacity is scaled linearly with productive mass, a favorable **ASSUMPTION** for small seeds. In particular, access to metals alone does not establish that every industrial process exists at seed scale. [MERC parts and resource accounts](../../mercury/out/mercury.json)

The post-daughter assumptions are 25/40-year doubling times. Both exceed the regional fleet-flow crossover of 19.92 years in the peer energy calculation. This does **not** certify life-cycle payback for the Earth-launched seed or the supplier. During the centuries before orbital production the physical surface plant pays for its own growth from its assumed installed power. From 200 t to 110,000 t requires log₂(550) = 9.10 doublings. At the old 2150 epoch there are only **2,493 t or 628 t** installed. A date for the complete district cannot follow from SpaceX flight cadence alone. Across the entire ordered campaign, the outside supplier must deliver **86,582 t or 95,156 t**, including replacements and orbital customer kits. [MERC energy crossover](../../mercury/out/mercury.json) · [SPX annual mass account](../out/schedules.json)

A single complete district places a finite order for twenty annual production batches. Each accepted generator and host uses the **1,368.67 kg localized generator + 1,096.36 kg host**. Pre-funding and co-dispatching its initial load and its year-8, -10 and -16 kits costs 10.235 gross port tonnes, 2.134 t of outside purchases, 32,842 compute-package equivalents, 133.77 t of refinery feed and 2.205 TJ of local production/terminal electricity. This includes MERC’s acceptance factors, customer chip replacements, and consumables. Timing all the kits together is an **ASSUMPTION** about storage, cruise sharing and long-term spare survival. The service energy check covers the full set of transfers against the new generator’s available cruise energy. [MERC service-age manifests](../../mercury/out/mercury.json)

**What limits the first district?** After annual overhaul the selected contracts could support 913 complete serviced pairs/year by chip allocation, 1,735 by port throughput, 2,161 by imported specialty mass, or 2,162 by local process energy. The baseline selects **913**. The 30 million annual package quota is a hypothetical reservation on the scale of MERC’s local fab example; no Terafab allocation or demonstrated radiation-qualified package is claimed. At 17,761 t/year and 45 MJ/kg, the full port would need **222.0 GWh/year**, or **25.33 MW** calendar mean. The peer productive-hour heat load, 42.01 MW, balances against 54,187 m² at 775 W/m² under the assumed 270 K sink. A quarter of nominal process power instead yields only 400 complete pairs/year. A hotter sink, failed dark-season operation or an unqualified surface port can shut the line down. [Port and energy ledger](../../mercury/out/mercury.json)

First dispatch is the year after district completion. Allow four annual bins for the 3.25-year Mercury-to-lane transfer and checkout. Pairs retire at age 20. The sparse, cap-off lane receives 1.8461 MW of first sunlight per local generator; divide by nominal solar luminosity for the single-element capture fraction. Electrical output at the attached customer is a separate quantity. At peak, 18,260 operating pairs intercept 33.71 GW, or **8.806 × 10⁻¹⁷** of sunlight, and carry 1.826 GW of customer nameplate loads. The earlier 10-year LEO demo contributes a mean 1.439 × 10⁻²¹ while live. JSON records both components and their sum. The model has no dense-swarm traffic solution or funding for more districts. Its comparison with 10% is an upper limit on what this finite order can buy. [IAU solar luminosity](https://www.iau.org/static/resolutions/IAU2015_English.pdf) · [Collector and service model](../../mercury/out/mercury.json)

| Example calendar year | A/B Earth → Moon, t that year | A/B Earth → Mercury, net t | A/B regional → Mercury, t | A/B live industrial pairs | A/B industrial solar fraction |
|---|---:|---:|---:|---:|---:|
| 2050 | 445.7 / 223.9 | 20 / 10 | 0 / 0 | 0 / 0 | 0 / 0 |
| 2150 | 0 / 0 | 0 / 0 | 24.6 / 4.7 | 0 / 0 | 0 / 0 |
| 2292 | 0 / 0 | 0 / 0 | 2,336.9 / 55.3 | 913 / 0 | 4.403 × 10⁻¹⁸ / 0 |
| 2311 | 0 / 0 | 0 / 0 | 0 / 76.8 | 18,260 / 0 | 8.806 × 10⁻¹⁷ / 0 |
| 2454 | 0 / 0 | 0 / 0 | 0 / 2,336.9 | 0 / 913 | 0 / 4.403 × 10⁻¹⁸ |
| 2473 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 18,260 | 0 / 8.806 × 10⁻¹⁷ |

The last operating Mercury cohort retires after 2330/2492. Later-year installed hardware is a book balance; post-program maintenance and output are unbooked. The two main annual series run from 2026 through 3000. A null sensitivity milestone means no crossing inside the sampled windows and specified contracts. It does not prohibit a new mission architecture. [Every flight, shipment and annual row](../out/schedules.json)

## Changes that alter the result

| One input changed at a time | Moon works, A / B | First Mercury-made pair, A / B | Effect on usable capacity |
|---|---:|---:|---|
| Baseline | 2051 / 2055 | 2292 / 2454 | 18,260 peak pairs each |
| Half the program’s share of fleet flights | 2051 / 2056 | 2296 / 2454 | 18,260 each; reserved project port ceilings explain the small response |
| First transfer and industrial assembly gates five years later | 2056 / 2060 | 2296 / 2460 | Discrete planetary windows change the delay |
| Half propellant offload per launch | 2051 / unreached | 2292 / unreached | B still lands one workshop; recurring lunar supply competes with construction and the seed misses enough sampled windows to stay incomplete |
| Half usable construction glass | 2054 / 2058 | 2292 / 2454 | Independent direct Mercury lane remains available |
| Zero accepted lunar glass | unreached / unreached | 2292 / 2454 | Removing the lunar dependency from Mercury preserves the destination choice |
| Import the finished glass even if local production fails | 2049 / 2364 | 2292 / 2454 | A can buy roughly two years with 1,788 t more landed freight; B’s fixed manifest near nine campuses barely exceeds annual support |
| Add one year to every Earth–Mercury trip | 2051 / 2055 | 2293 / 2455 | Transport matters much less than the elapsed industrial build |
| Double district doubling interval | 2051 / 2055 | **2520 / 2818** | Delay of 228 / 364 years |
| Reduce regional supply to 100 t/year or zero | 2051 / 2055 | **unreached / unreached** | 100 t/year cannot cover mature overhaul alone, which needs about 389 outside t/year |
| Cut chip quota to 10% / increase it 3× | unchanged | unchanged | Peaks **1,820 / 34,700** pairs in both schedules. At 3× quota the port binds |
| Halve gross port throughput | unchanged | unchanged | 17,340 peak pairs |
| Reduce process power to 25% | unchanged | 2308 / 2462 | 8,000 peak pairs |

The 2364 lunar import-only result illustrates a capacity cliff, not a date to plan against. In B, 110 slots support seven 72 t sorties of 15 launches each. That is 504 t/year versus about 501 t/year to sustain nine campuses plus the pilot. With this fixed booking policy, only a few tonnes a year remain for the last campus. A larger delivery allocation, an extra accumulated shipment across a year boundary, depot reuse or longer service lives would change that date sharply. Losing a required chip, bearing or other SKU can be worse than losing an equal tonnage of glass.

## Check against Musk’s scale

The February corporate plan’s arithmetic closes: 1 million tonnes/year × 100 kW/t = 100 GW/year. This project’s localized generator and host deliver about **40.57 kW/t nameplate** before packaging and transport. For 100 GW/year it would take one million pairs, 2.465 million t/year and **at least 12,326 fully loaded 200 t launches/year** if assembled on Earth. That is before transfer, outage, replacement hardware or production infrastructure. At 100 t per flight the lower bound is 24,651 launches/year. The target’s hardware specific power matters just as much as launch cadence. [Musk’s company statement](https://content.spacex.com/api/spacex-website/updates) · [peer article masses](../../mercury/out/mercury.json)

At 1 PW/year this particular customer design needs 10 billion new pairs and **24.65 billion tonnes per year** of generator plus host. That is about **54.8 million times** the ten-campus Moon reference’s 450 accepted t/year of cislunar freight. Even directing its full 4.39 MW/year of new laminate into space would require separate customer electronics, structure, generation in the destination orbit and thermal control. This comparison tests a specific power density and supply chain. Musk’s figure is a long-term industrial proposal without a production date for this hardware. [Interview](https://www.dwarkesh.com/p/elon-musk) · [Moon phase 3 outputs](../../moon/out/industrial.json)

## Iteration record and reproducibility

1. **Rebuild the old cases.** Recomputed the lunar 728.035 t fill and old 75 dry + 49 fluid workshop launches. The initial mass-only shortcut would have billed just ceil(3,835.6/200) = 20 launches in A. Counting volume and fluid service raised that same-window result to 96. Searching earlier windows changed the earliest A booking to October 2036 at higher cost.
2. **Close the freight manifests.** An initial pass pooled both Mercury propellant families. Manifesting separate tankers changed A/B fluid flights for the eleven packets from **612/704 to 617/712**. Total Earth launches rose from 3,976/4,247 to **3,981/4,255**. The 8,827 t surface inventory reconciles after charging local fabrication, incoming spares, reagents and the retained pilot.
3. **Close lifetime service.** Charging only initial package demand and gross yard freight would support roughly 2,740 chip-funded pairs/year at this quota before other limits. Charging 32,842 package equivalents per complete life lowers that to 913. The port, annual site-energy and 20-year retirement checks bound the advertised first-sunlight series. Separately tracking the independent Earth demo preserves its early contribution.
4. **Try the alternatives.** Seventeen one-factor cases per main schedule test failed glass acceptance, direct imports, a fleet plateau, transfer performance, launch-budgeted windows, supplier failure, power, transit, doubling time, chips and port capacity. The 200-flight ceiling trades roughly two years against 110–147 initial launches. Both the low-freight and full-freight options remain visible in the output.

The shared design interpreter runs the package from the swarm root. Existing peer files are read-only inputs. The first command reproduces the supplemental window set; the second regenerates and verifies both complete schedules.

```bash
NUMBA_CACHE_DIR=/tmp/spx1127-numba OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 ../.venv-dyson/bin/python spacex_baseline/calcs/windows.py
../.venv-dyson/bin/python spacex_baseline/calcs/schedule.py
```

The calculation checks dimensional lunar fill, payload and pod packing, launch budgets, surface inventories and energy, process heat rejection, usable ore, supplier draw, gross freight and active cohort retirement. Assertions verify zero qualified regional supply yields zero Mercury-produced pairs. The SPX calculation reads peer datasets and writes its own outputs; the pre-existing swarm-wide harness does not exercise this scenario. Data and assumptions are in [params.yaml](../params.yaml), [schedule.py](../calcs/schedule.py), [early_windows.json](../out/early_windows.json) and [schedules.json](../out/schedules.json).
