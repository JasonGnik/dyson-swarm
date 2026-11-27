# The power-collecting Dyson swarm: technical summary (swarm v3, Nov 27, 2026)

Status: concept design after three design → evaluation → adversarial-review → redesign rounds, run with parallel Codex agents (gpt-6.2-astra, high reasoning). Every number below comes from the subsystem JSON files linked in each section. **Qualified today** means hardware, power or cargo that exists or has been accepted. **Reference** means the Phase-A engineering design under its stated, sourced assumptions. The two columns are never mixed. Plain-language version: [SWARM_EXPLAINED.md](SWARM_EXPLAINED.md).

The integrated suite covers 257 checks, with 139 PASS, 0 FAIL, 101 WARN and 17 KNOWN_LIMIT. The one-page account and full review identify which results depend on unbuilt hardware. [Jason’s summary](../review1127/SUMMARY_FOR_JASON.md) · [Current evaluation](evals/results.md)

## 0 · Role of the swarm in the stellar-engine program

Case S uses sunlight directly. Its propulsion demand on the swarm is **0 W**. The v3 ecliptic-north neutral-vane trace gives 3.865 × 10¹⁷ N. The v5 protected, trimmed solar-north candidate gives 4.484 × 10¹⁷ N fresh and 4.372 × 10¹⁷ N aged. The proposed 177 kW antenna is a separate experiment with no installed source. [Decision and operating points](../review1127/ENG.md)

The swarm therefore has three jobs:
1. **Civilization power.** Electricity for compute, the Moon and Mercury factories, and, later, laser sails.
2. **Building and sustaining the cap.** In v3 the all-up supported mass is 7.886 × 10¹⁹ kg. Stock with reserve is 8.301 × 10¹⁹ kg, or 0.02515% of Mercury. First-fill ore is ten times that mass at the assumed 10% yield. A 50 yr life gives 5.261 × 10¹⁰ kg/s finished turnover and 1.056–5.329 × 10¹⁸ W under assumed reprocessing costs. That requires at least 6.08–30.7 trillion generators at 173.78 kW peak bus before duty and delivery losses. A separate five-year retirement stress multiplies turnover by ten. The v5 service ledger charges recoating and environmental losses separately. [V3 reconciliation](out/cap_build.json) · [V5 service](../review1127/ENG.md)
3. **Staying clear of the cap shell.** Swarm lanes avoid 0.688 AU over the north cap. The cap-off industrial trial runs at 0.65 AU. Cap-on bands are 0.82–0.94 AU, with 0.87–0.94 and 1.08–1.32 AU in the 10% end state.

## 1 · Collector element ([collector/notes/design.md](collector/notes/design.md))

Conversion trades covered thin-film PV, concentrator plus multijunction PV, solar-thermal Brayton/TPV, and solar-pumped laser. The orbit trade covered 0.1–1.5 AU, and aperture sizes from 25 m to 100 m were compared.

Round 1 failed. The design was a 100 m, 69.8 t, 6.98 kg/m² laser-beaming element at 0.94 AU. Mercury's ledger put 42.1 GWh into each accepted kit, while the element could emit at most 30.7 GWh over its life ([review-SYS.md](evals/review-SYS.md)). Round 2 dropped on-board beaming in favour of **local wired use**. Round 3 removed xenon, which would have needed 3,629× Earth's atmospheric inventory at 10⁻⁶ L☉.

| | Near-Earth pilot (Earth-built, III–V) | Industrial generator (Mercury-built Si), current grade | Industrial, localized reference |
|---|---|---|---|
| Orbit | 550 km dawn–dusk | 0.65 AU (cap-off lanes) | 0.65 AU |
| PV | 625 m², 4 wings | 625 m², 4 wings, 52.1 m span (62.0 m with vanes) | same |
| Mass | 899 kg wet (35 kg Xe) | **961 kg wet** (60 kg Mg, 0 Xe) | 1,369 kg (64 kg Mg) |
| Power | 213.89 kW gross, 207.41 kW bus | 174 kW max bus, **100 kW to attached compute** | 100 kW |
| Earth-sourced mass | all | 598 kg | **47.6 kg (96.5% Mercury-made)** |
| Life | 20 yr with service | 20 yr | 20 yr |
| Control | Xe EP | 8 × (3 × 3 m) photon vanes (81.4% of time samples entirely photonic) + 2 solid-Mg thrusters (258 m/s vs 221 m/s budget) | same |
| Energy return | 5.14× over 20 yr, 2.49 yr payback (shared launch) | — | all-local: 14.3 GWh out vs 9.45 GWh in, 9.1 yr payback |

The compute host adds 1,096 kg and 156 m² of radiator tiles, bringing the pair to 2,057 kg. The parts schedule has 66–76 lines ([cad_spec.md](collector/notes/cad_spec.md), [industrial_generator.json](collector/out/industrial_generator.json), [industrial_localization.json](collector/out/industrial_localization.json)). Open items:
- Flight calorimetry
- Long-life radiation and impact testing
- Mg neutralizer and plume deposition
- A wing jammed facing the Sun at 0.55 AU reaches 447 K in 17 s, before the 35 s feather response

## 2 · Power beaming network ([beaming/notes/design.md](beaming/notes/design.md))

Long-distance beaming loses to local use.
- **Laser terminal:** a 5 m, 1064 nm terminal needs a 170 km receiver at 1 AU for 85% capture. It uses 40 kW DC to emit 14 kW, and weighs 277 kg (about 20 kg per emitted kW).
- **Earth delivery:** 1 MW of firm delivery would need about 105 GW of collector DC, a 329 km optical receiver in space and a 23.3 km ground rectenna.
- **Regional RF:** delivers 235 W per kW launched at 1 km. At 10 and 100 km, every tested receiving field consumes more power than it delivers.
- **200 MHz coronal delivery:** at the v3 central flux, delivering 10²⁵ W would need 702× the whole deposition-shell area.

Selected: a 4 m wired feeder from generator to load, with a 100 m feeder (200.3 kW, 355.8 kg) as an option for customers that need physical separation. Firm remote delivery is **0 W**. The CAD covers the transmitter, tiles, receivers and feeder.

## 3 · Swarm architecture ([architecture/notes/design.md](architecture/notes/design.md))

| Item | Details |
|---|---|
| Lanes | Sparse phase-locked rings. 0.65 AU for the cap-off trial; exterior 0.82–0.94 AU band with the cap on |
| Traffic and debris | A one-day power/attitude loss drifts a vehicle 35 km from its slot. Dense occupancy is unqualified; the R1 debris model needed fragments to clear in about 4 days. |
| Station-keeping | Worst 20-yr interval: 96.8 of 100 m/s |
| Conditional regional growth | Studied terminal at 17,761 t/year gives 26.416 million pairs and 2.153 TW in 2410. The expanded 40,000 t/year case gives 33.390 million and 2.721 TW in 2413. A 350 K outage at 11,764 t/yr gives 17.496 million and 1.426 TW in 2410 on the same old cohort assumptions. All three require an installed district and suppliers. |
| 10% capture layout | Current R3 optics require 6.290 × 10¹⁹ pairs and 46.97% of Mercury’s mass in installed hardware. Qualified dense population is zero. |
| Earth in the dense R3 case | 1.026× direct disk, 1.079× shortwave and 0.378× longwave. Total incident is 1.458×. The illustrative absorbed-energy ratio is 1.620×. |

[architecture.json](architecture/out/architecture.json), [capture_calendar.json](architecture/out/capture_calendar.json)

## 4 · Moon base and factory ([moon/notes/design.md](moon/notes/design.md))

- **Site.** Shackleton–de Gerlache connecting ridge, uncrewed.
- **Phase 1 (central 2033).** A 28 t landed-budget pilot with one digger, one hauler and one service crawler, 102 kW of PV and nine 140 kWh battery racks. It survived two 168 h blackouts in the simulation.
- **Phase 2 (reference).** 906 t, 4.19 MW.
- **Phase 3 (reference).** 8,827 t, 40.9 MW across ten campuses, processing 12,040 t/yr of regolith feed. Annual output: 229 t of O₂, 137 t of Al, 93 t of Fe, 1.9 t of Ti and 11 t of 6N Si. It fabricates 40,320 m²/yr of cells, equal to 4.4 MW/yr, and ships 500 t/yr toward a depot at Earth–Moon L2 (450 t/yr expected at the depot, zero qualified).
- **Annual inbound mass.** 104.863 t/yr of process makeup plus 449.761 t/yr of wear and capital replacement total 554.624 t/yr. The difference from expected depot receipts is 104.624 t/yr. Accepted cast-stock iron contributes 93.083 t/yr to the 2,569.273 t/yr factory product total.
- **Replication.** Closure is weak: an R2 daughter is about 12–14% locally made.
- **Elon's "~1 PW/yr from a lunar mass driver".** With the localized generator it would take 7.6 × 10¹² kg/yr of generators and about 1.5 TW of departure electricity. That is **16.9 million times** the Phase 3 freight.

## 5 · Mercury base and self-replicating factory ([mercury/notes/design.md](mercury/notes/design.md))

- **Seed and pilot.** A 100 t seed whose 10 t boot rack survives 146.5 days at doubled heat leak. A 100 t daughter is 75.2 t locally made, plus 24.8 t purchased and 1,387 t of ore. Conditional doubling takes 4.1 / 5.2 / 13.3 yr. The granddaughter test passes in simulation: daughter 2078, granddaughter 2083.
- **Reference district.** The R3 calendar assumes a purchased 100,000 t district and 10,000 t port in 2150. The 2057 workshop manifest establishes no district or 2155 first customer. A separate 100 t cargo can arrive by September 2075 in the alternate manifest, pending checkout. BLK1 models staged Earth purchases through a 2245 district and a possible first meter in 2263. [Freight and supply](../review1127/BLK1.md)
- **Energy crossover.** Earth-freighted growth is energy-negative. Seed and support transport cost 403 GWh, against 3.2 GWh of power metered on the surface. Local growth stays energy-positive only with doubling times longer than 19.9 yr (regional) or 30.3 yr (all local); the reference uses 25 and 40 yr.
- **Unlimited-growth milestones.** 10⁻⁶ / 10⁻³ / 10⁻² / 0.1 L☉ arrive in 2972 / 3221 / 3304 / 3387 (regional) and 3493 / 3891 / 4024 / 4157 (all local). The first fill at 10⁻⁶ L☉ needs 2.07 × 10¹⁴ generators, which is 98.8× the assumed shallow ore inventory. Mining therefore has to expand beyond the shallow districts.

## 6 · Export terminals

The lunar factory offers 500 t/yr and expects 450 t/yr at the depot. Trays reduce usable storage from 30 to 26 t. A four-visit Mercury service set needs whole transfer stages. For 18 sets the annual tender rises from 168.015 to 222.681 t. MD2 sizes 144 t of first-site utilities and allocates 8,488 t in total, including 8,286.875 t still unassigned. With 1,000 t/yr inbound, MD2 funds 14 complete service sets, or 12.768 expected new pairs/year. Utilities at a 350 K sink can handle 246.5 t in the studied outage. Regional peak demand is 29,989 t per district-year. Both bodies have zero qualified exports. [MD cargo and depot](../review1127/MD.md) · [MD2 civil service](../review1127/MD2.md)

## 7 · Logistics Earth → Moon → Mercury ([logistics/notes/design.md](logistics/notes/design.md))

- **What America must build first.** Starship with orbital refilling, HLS, the Artemis base, Fission Surface Power, ISRU pilots and LunaNet. Status and dates are cited in the logistics design note.
- **First near-Earth collector.** 2035 / 2040 / 2048 (optimistic / central / pessimistic). The 750 km pilot nets 2.43 GWh over 10 years.
- **Mercury workshop.** The first 10 t workshop needs 3,836 t staged in Earth orbit and 124 launches for 10 t landed (June 2057, central). The route is direct Earth departure with a Venus assist.
- **Finite campaign.** 521 launches deliver 100 t to the Moon and four 10 t Mercury workcells. Those do not commission the 100 t factory: the 100 t seed alone takes 2,314 launches.

## 8 · Bill of materials ([bom/BOM.md](bom/BOM.md), [bom.csv](bom/out/bom.csv))

The BOM covers 121 scenarios, 98 part schedules and 9,819 rows, giving mass, source body, element and production energy for each line.

| BOM item | Mass and source |
|---|---|
| Industrial generator | 961 kg current grade (363.483 kg from Mercury, 597.633 kg from Earth); localized reference 1,369 kg (47.6 kg from Earth) |
| Swarm at 10⁻⁶ / 10⁻³ / 10⁻² / 0.1 L☉ | ≥1.9 × 10¹⁷ / 10²⁰ / 10²¹ / 10²² kg installed |
| Moon Phases 2 and 3 | 906 t and 8,827 t |
| Mercury district | 100,000–308,000 t, plus 10,000 t per freight port |
| V3 all-up stock including reserve | 8.301 × 10¹⁹ kg. In-service fixed foil and tapes account for 3.588 × 10¹⁹ kg in the CAD allocation. |

Gaps: 26 hardware rows are unpriced, unresolved composition is 106.305 kg in the pilot, 107.955 kg in the standard generator and 8.291 kg in the localized generator, and the supplier of the precision imports is unnamed.

## 9 · Evaluations and reviews

The incoming R3 suite recorded 115 PASS / 1 FAIL / 80 WARN / 14 KNOWN_LIMIT. The FAIL concerned remote beaming. The current service allocation gives the satellite a wired co-located load and the lunar assay shop a separate surface cable. [Current eval](evals/results.md) · [Original review](evals/review-SYS2.md)

| Blocker | November review disposition |
|---|---|
| B1 · Export capacity | A finite port now limits dispatch. Scale-up, shared heat rejection and custody through arrival are open. |
| B2 · District origin | BLK1 and AMB price separate conditional delivery chains. No district is commissioned. |
| B3 · Precision parts | Earth-origin purchases are itemized. Throughput, contracts, delivery energy and local substitution remain open. |
| B4 · Remote power | Six lunar towers and a 1 km cable serve an 8 kW assay for 3,000 h/year in the combined fault case. Commissioned service is 0 W. There is no remote satellite beam. |
| B5 · Dense capture | No admitted dense population. At 500 km spacing the slow three-day recovery needs 4.824 m/s against 4.830 m/s remaining reserve. Earth and outer-planet illumination still need protection. |

The SWX 96 V bus and ninth cooled endpoint are test candidates. A combined aged, full-burn, late-cassette case delivers 96.42 kW. The unchanged clear-light slot costs 220.92 m/s with worn vanes. An aged panel on that slot costs 380.39 m/s with healthy vanes or 558.71 m/s with worn vanes. An aged retuned orbit costs 220.90 m/s before paying for the transition to a vacant lane. A rerun using the thermal commands gives the same four steering budgets. The 96 V candidate supplies 14.813 GWh over 20 years in the clear serviced trial, 14.635 GWh under persistent aging with the replacement cassette, and 12.981 GWh if the cassette misses its visit. These thermal ceilings assume three years of powered cruise at equivalent lane flux. Flight admission and the actual duty still control delivered energy. [Operating cases](out/review_operating_cases.json) The shared-launch pilot energy return is 5.136× (5.133× including the refined eclipse, 0.448× with dedicated service visits). [Collector and steering audit](../review1127/SWX.md)

Earth-built collectors can enter service while Mercury receives factory trains. Under AMB plan / engineered / cautious assumptions the first gigawatt reaches customer rails in 2033 / 2041 / 2059. First Mercury-built service occurs in 2060 / 2090 / open. [Calendar](../review1127/AMB.md)

## 10 · Renders and diagrams

All renders are in [renders/](renders/). Each subsystem's `cad/README.md` documents STEP/GLB exports and scale notes. Start with:
- [diagram_story.png](renders/diagram_story.png)
- [collector_hero.png](renders/collector_hero.png)
- [mercury_base_hero.png](renders/mercury_base_hero.png)
- [swarm_architecture.png](renders/swarm_architecture.png)
- [diagram_power_flow.png](renders/diagram_power_flow.png)
- [diagram_engine_options.png](renders/diagram_engine_options.png)

Detailed remaining tests and qualification criteria appear in [the blocker ledger](blockers/BLOCKERS.md), [the material audit](../review1127/SWX.md) and [the integrated review](../CODEX_REVIEW_2026-11-27.md).
