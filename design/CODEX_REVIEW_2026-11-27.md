# Codex review round, 2026-11-27

Orchestration log. All design, calc, CAD and doc work in this round is done by Codex CLI (gpt-6.2-astra, reasoning high). The orchestrator only writes briefs and this checkpoint list. Agent reports: review1127/<TAG>.md. Fine-grained checkpoints: review1127/CHECKPOINTS.md.

Baseline before this round: engine evals 81 PASS / 0 FAIL / 8 WARN / 17 KNOWN_LIMIT; swarm evals 115 PASS / 1 FAIL / 80 WARN / 14 KNOWN_LIMIT. Snapshots in review1127/baseline/.

## Orchestration checkpoints (America/Chicago)
- 08:05 Codex test run OK (CODEX_OK).
- 08:10 Phase 1 launched: AUD (audit + engine recheck), SWX (swarm recheck), CAD1 (antenna/shade/station redo + STEP fix), CAD2 (system view, cap, overview, Moon CAD), BLK1 (blockers 1-3 + mass driver), BLK2 (blockers 4-5), FILM (film life), SPX (SpaceX-plan baseline schedules, added per Jason t17u).
- Phase 2 (pending): INT applies fixes, extends round-3 evals, reruns evals, writes the CHANGED/KEPT section below.
- 08:56 Phase 1 COMPLETE: all 8 Codex runs finished cleanly (reports review1127/{AUD,SWX,CAD1,CAD2,BLK1,BLK2,FILM,SPX}.md; final messages review1127/runs/*-last.md). Orchestrator was interrupted ~08:45 and resumed; no duplicate runs.
- 09:00 Phase 2 launched: AMB (SpaceX-scale fast path: resolve the 110 t vs 63 kt Mercury freight gap), MD (Mercury accelerator + lunar coil-gun hardware specs and CAD), ENG (engine: IR side-pressure controller fix and opposed-facet cap variant; doc corrections from AUD). INT (fixes, eval extension, eval reruns, final CHANGED/KEPT section) runs after these.
- 09:24 Phase 2 running (AMB, MD, ENG alive, no errors). INT brief ready at review1127/runs/p-INT.txt; launch when all three finish.
- 09:46 Orchestrator resumed after 2nd interruption; Phase 2 still alive. Started nohup watcher review1127/runs/chain.sh (pid 1056238) that launches INT after Phase 2 and logs here.
- 10:11 MD finished (review1127/MD.md).
- 10:12 MD left the accelerator unitemized (declined detailed launcher operating settings). Launched MD2 for concept-level SP-428-style system sizing. Watcher restarted to wait on AMB, ENG, MD2 before INT.
- 10:22 Phase 2 COMPLETE (AMB, MD, MD2, ENG finished; final messages in review1127/runs/*-last.md). Watcher launched INT.

## What Codex confirmed

Case S can produce recoil using only escaping sunlight and infrared radiation. The v3 reproduction gives 3.865 × 10¹⁷ N over the north ecliptic pole. The cap covers 4.077 × 10²² m² at 0.688 AU. Its 7.886 × 10¹⁹ kg is the mass supported in service, including structure, controls and ballast. The illustrated fixed foil and tapes account for 3.588 × 10¹⁹ kg. At an equatorial Earth, 1.19445 units of direct sunlight plus 0.03210 units of heat require blocking 18.97% of the disk to restore total incident flux. [Independent reproduction](review1127/AUD.md)

The sparse four-wing generator weighs 961.116 kg. Its projected operating area gives 179.92 kW gross and 173.78 kW at the bus. It can power a 100 kW computer under the modeled clear conditions. The host adds about 1,096 kg. The Moon’s ten campuses plus the retained pilot weigh 8,827.377 t. All operating customers, industrial receipts and dense-swarm admissions remain at zero today. Engineering numbers below are model results under the source reports’ assumptions. [Collector audit](review1127/SWX.md) · [Moon readback](review1127/CAD2.md)

## What Codex changed (old -> new)

| Boundary | Previous result | Reviewed result and reason |
|---|---|---|
| Engine operating point | V3 neutral vanes, 3.865 × 10¹⁷ N | Inter-panel heat pushes sideways. Trimming the original surface gives 4.005 × 10¹⁷ N. The ±1° protected v5 candidate, with half the vanes reserved for the second axis, gives 4.484 fresh and 4.372 aged in the same units. The fresh gain is 16.0% against neutral v3 and about 12.0% against trimmed v3. [Engines compared](review1127/ENG.md) |
| Shade and mission | 18.97% at the v3 equator. Ideal 54.30 Myr at a separate 35.103° rim | V5 equatorial settings are 1.536% fresh and 1.996% aged. The sampled solar-spin-axis envelope is 0.854–3.450%. Mercury glint clearance narrows the mission rim to 34.25°. The fixed 4.37 ly push/brake clock is 46.61–47.21 Myr. Reversal and rendezvous remain open. [Optics and dynamics](review1127/ENG.md) |
| Planet screen | Neptune controlled the thrust-only calculation | Including distributed cap gravity, Mercury uses 13.69% of the eccentricity allowance after 100 Myr of solar-spin-axis operation and the peak plane change is 0.0826°. This is a sampled linear secular model. [Gravity study](engine/cap_v5/out/distributed_gravity.json) |
| Factory turnover | 502.93 Mercury masses of ore misread as finished panels, giving an apparent five-year life | V3 stock including reserve is 8.301 × 10¹⁹ kg. At 50 yr, turnover is 5.261 × 10¹⁰ kg/s. At 10% ore yield, zero recovery costs 502.931 Mercury masses of ore in 10 Myr. At 99.9% usable recovery it costs 0.50544. An imposed five-year life at that same recovery costs 5.0318. [Corrected producer](swarm/calcs/cap_build.py) |
| Lunar product and import ledgers | 2,476.190 t/yr accepted product. One import stream was omitted in the public comparison | Counting the separate cast Fe stream adds 93.083 t/yr. The ten-campus product total is 2,569.273 t/yr. Process makeup of 104.863 t/yr and replacements of 449.761 t/yr total **554.624 t/yr**, versus 450 t/yr expected at the depot. [Parts bill](swarm/bom/BOM.md) |
| Industrial generator | The origin labels left roughly 58 kg missing. Clear steering duty was used with aged surfaces | The standard bill assigns 597.633 kg to Earth and 363.483 kg to Mercury. The 96 V candidate delivers 96.42 kW in the aged, full-burn, late-cassette stress. Holding the original slot requires 558.71 m/s with worn vanes versus 258.08 m/s available. A retuned slot gives 220.90 m/s before transfer. [Recomputed cases](swarm/out/review_operating_cases.json) |
| Regional calendar | 33.390 million pairs and 2.722 TW in 2413 at an expanded 40,000 t/yr port | With the studied 17,761 t/yr limit, the same cohorts reach 26.416 million and 2.153 TW in 2410. A 350 K outage case gives 17.496 million and 1.426 TW. These power estimates use lifetime-average rail watts per live pair. All three presume the initial district and the older fractional maintenance cargo. [Independent replay](swarm/out/review_operating_cases.json) |
| Dense-swarm light at Earth | “1.6× sunlight” | The R3 dense case gives 1.026× direct disk, 1.079× total shortwave and 0.378× longwave. Total incident power is 1.458×. Weighting shortwave absorption at 0.70 and longwave at 1 gives 1.620× absorbed relative to the corresponding bare reference. No v5 dense fleet has been retraced. [Traffic and radiation](review1127/BLK2.md) |

## Blocker status (1-5 + film life + mass driver)

| Item | What the review establishes | What prevents operation |
|---|---|---|
| 1 · Growth versus export | Whole tugs and later maintenance visits raise peak demand from 22,205 to 29,989 t per district-year at fixed regional cohorts. At a 330 K sink the peak would need 11 full utility blocks with one down. | Sites, cooling, expansion power and arrival matching are unqualified. The larger freight bill has no newly funded regional growth calendar. [MD2](review1127/MD2.md) |
| 2 · Workshop to district | BLK1 pays for incremental commissioning. At 10, then 100, then 1,000 t/yr inbound it reaches a 100 kt district in 2245 and a first possible meter in 2263. | Some 63,096 t must land through first-port procurement. The original workshop-only manifest earns no district date. [BLK1](review1127/BLK1.md) |
| 3 · Precision parts | BLK1 names candidate Earth suppliers and assigns mass by family. Its Earth-freight case consumes 446.9 GWh net per customer life under its freight price. | Supply contracts and delivery capacity are open. No lunar or Mercury chip source earns a production rate. [Supplier ledger](swarm/bom/BLK1_precision_supply.md) |
| 4 · Remote power | Six towers, a 1 km cable and four battery packs can serve the lunar 8 kW assay for 3,000 h/yr in the combined simulated fault. | The cable needs a site test. Long Mercury nights still require hibernation or a firm source. Commissioned remote power is 0 W. [BLK2](review1127/BLK2.md) |
| 5 · Dense traffic and light | At 500 km spacing, 512 sampled three-day outages stayed within the lane. Slow recovery spent up to 4.824 m/s of 4.830 m/s available reserve. | Seven-day outages escaped in 73.2% of the faster-controller trials. Debris, lane transitions, Mars illumination and Earth’s spectral response keep the dense population at zero. [Traffic study](swarm/traffic/README.md) |
| Film and deployment | At 50 yr per structure and 5 yr per surface refresh, the v5 budget is 0.736 Mercury masses of ore over 10 Myr at 99.9% panel and 99.99% skin recovery. At 99.9% skin recovery it becomes 1.066. | Net loss must stay below 0.01792 nm Al-equivalent/yr. The 100 kg carriage exceeds single-tile allowance. A four-tile load share has 15.16 kg static margin for a 110 kg service load. No test establishes life, recovery, dynamic control or those load paths. [FILM](review1127/FILM.md) · [ENG](review1127/ENG.md) |
| Mass driver and receiving depot | Lunar net storage falls from 30 to 26 t after tray tare. The Mercury first-site civil plan falls from 8,896 to 8,488 t with 144 t of utilities. Under the inbound budget, 14 whole four-visit sets fund 12.768 expected new pairs/yr and 173.196 t/yr tender. | 8,286.875 t of first-site capital is unassigned. Active accelerator, arrival acceptance and the end-to-end service remain open. Qualified exports are zero on both bodies. [MD](review1127/MD.md) · [MD2](review1127/MD2.md) |

## SpaceX-plan schedules (ambitious-plan / ambitious-engineered / cautious vs old) and what sets the pace

Years below are conditional crossings in AMB’s funded-within-scenario accounts. “Open” means the model gives no date. The old Earth demo was a single article. AMB counts a fleet only after ten pairs reach service.

| Milestone | Old | Ambitious plan | Ambitious engineered | Cautious |
|---|---|---:|---:|---:|
| Lunar pilot landed / ten-campus plant installed | 2033 / open | 2029 / 2035 | 2034 / 2047 | 2041 / 2067 |
| Ten Earth-built / ten lunar-built operating pairs | Single Earth demo 2040 / open | 2029 / 2036 | 2032 / 2045 | 2039 / 2057 |
| Calendar-average customer rails reach 1 GW | Open | 2033 | 2041 | 2059 |
| Calendar-average customer rails reach 1 TW | Separate inherited-district scenario | 2048 | Open | Open |
| Full selected Mercury seed landed | Separate 100 t founder assumed 2073 | 100 kt in 2051 | 34 kt in 2073 | 1 kt in 2069 |
| Mercury district / port / first operating pair | 2150 assumed / assumed / 2155 | 2054 / 2055 / 2060 | 2083 / 2085 / 2090 | Open / open / open |
| Peak rail service through 2500 | Different program scope | 1.514 TW | 46.59 GW | 17.80 GW |

Earth production lines set the first-GW pace. Upper-plan launch cadence and qualified chip supply set the first-TW pace. In AMB’s sensitivity, halving cadence limits the upper plan to 0.768 TW. The engineered Mercury case buys 37,882 Mercury-bound Earth launches and lands 68,493 t through commissioning the first port. That calendar uses MD’s 8,896 t port and its service rating. MD2 changes both capacity and mass. Scaling the capital number alone cannot update the date. No AMB case reaches 1 PW, 10⁻⁶, 10⁻³ or 10% solar capture, or cap construction by 2500. [AMB schedules and sensitivities](review1127/AMB.md)

SPX priced a different program. Its ambitious/cautious 10 t workshop opportunities are 2036/2044 and its first Mercury-built pairs are 2292/2454. It manifests 110 t from Earth and assumes further regional receipts. BLK1 instead charges Earth for those deliveries. The fast AMB case imports complete factory trains while a separate Earth fleet is already operating. [SPX](review1127/SPX.md) · [BLK1](review1127/BLK1.md)

## Eval counts before/after

| Suite | Checks | PASS | FAIL | WARN | KNOWN_LIMIT |
|---|---:|---:|---:|---:|---:|
| Engine before | 106 | 81 | 0 | 8 | 17 |
| Engine after | 113 | 87 | 0 | 8 | 18 |
| Swarm before | 210 | 115 | 1 | 80 | 14 |
| Swarm after | 257 | 139 | 0 | 101 | 17 |

The engine adds six passing balances, provenance and selection checks and one material qualification limit. The first clean replay found that the updated mirror description had a stale copy in the case ledger. Regenerating the case ledger restored agreement with both clean runs. [Baseline](review1127/baseline/engine_results.md) · [Final engine rows](evals/results.md)

The swarm adds 47 rows net. Counting by subsystem and check name, 48 names are new and one retired. The 48 comprise 24 PASS, 21 WARN and three KNOWN_LIMIT. The retired FAIL required the collector itself to transmit a beam. BLK2 assigns the remote lunar assay to a separate wired system. Its replacement check requires a zero-output beam port, 3,000 shift hours under the combined fault and zero claimed commissioned watts together. Among retained checks, the logistics source-access replay now passes and the collector control replay warns because of two changed parameter fingerprints. Its numerical fields agree. New warnings cover unmapped units, citation coverage and missing fresh producer replays. No swarm execution errors occurred and the final 395-file input snapshot was stable. The separate swarm harness tests passed 18/18. [Baseline](review1127/baseline/swarm_results.md) · [Final swarm rows](swarm/evals/results.md)

## Best renders

- Reviewed cap and factory atlas. The mirror panels and Earth shade in this plate use v3 optics. [Overview](/workspace/dyson-swarm/design/cad/v4/renders/overview_sheet.png)
- Earth’s direct sunlight and extended infrared budget in the v3 comparison. [System view](/workspace/dyson-swarm/design/cad/v4/renders/system_view.png)
- Lunar electrolysis cell and installed electrodes, including the usable melt volume. [Process section](/workspace/dyson-swarm/design/cad/v4/moon/renders/process.png)
- Revised first-site cooling and receiving equipment. [Mercury civil terminal](/workspace/dyson-swarm/design/cad/v4/massdriver/system/mercury_service_overview.png)

## Primary sources the design relies on

| Primary work opened in integration | What it supplies |
|---|---|
| [Dyson’s paper and reply](https://fennetic.net/mirrors/www.islandone.org/LEOBiblio/SETI1.HTM) | Intercepted starlight, waste heat and independently orbiting objects. |
| [Shkadov’s 1987 paper](https://www.collegesidekick.com/study-docs/7296640) | A stationary reflective screen breaks the symmetry of outgoing solar momentum. |
| [IAU Resolution B3](https://arxiv.org/abs/1510.07674) | Nominal solar luminosity, radius and gravitational parameter. |
| [JPL astrodynamic parameters](https://ssd.jpl.nasa.gov/astro_par.html) | Units and gravitational parameters for the force and orbit calculations. |
| [JPL planetary elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html) | Starting orbit geometry for the clearance and secular screens. |
| [Angel’s L1 study](https://doi.org/10.1073/pnas.0608163103) | Distributed small flyers and displaced shade orbits. |
| [Sánchez and McInnes](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0136648) | Shade configuration, radiation pressure and geographic illumination. |
| [Caplan’s author manuscript](https://sites.google.com/view/m-caplan-stellar-engines/startseite) | Active-engine and passive-engine comparisons. |
| [Svoronos and Caplan](https://www.researchgate.net/publication/347410000_Comments_on_Stellar_engines_Design_considerations_for_maximizing_acceleration) | Corrected coefficient in the ideal passive parabolic-reflector comparator. |
| [Sznajder et al.](https://elib.dlr.de/142372/) | Proton exposures that damaged the specular surfaces of metallized films. |
| [Sharp silicon space-cell data](https://global.sharp/solar/en/space-qualified/pdf/datasheet_Si-CIC.pdf) | Beginning-of-life cell performance and irradiation comparisons. |
| [Ignatiev’s NIAC final study](https://www.niac.usra.edu/files/studies/final_report/433Ignatiev.pdf) | Concept for manufacturing silicon solar cells from lunar materials. |
| [NASA Kennedy vacuum experiment](https://www.nasa.gov/centers-and-facilities/kennedy/nasa-kennedy-breathes-life-into-moon-soil-testing/) | Ground test of oxygen production from regolith simulant. |
| [Blue Origin’s Blue Alchemist](https://www.blueorigin.com/news/blue-alchemist-powers-our-lunar-future) | Experimental production of solar-cell materials from simulant. |
| [NASA Ames summer study](https://ntrs.nasa.gov/citations/19790024054) | Historical civil lunar-export and space-industry concepts. |
| [Kessler and Cour-Palais](https://doi.org/10.1029/JA083iA06p02637) | Fragment production and collision feedback as populations increase. |
| [Musk’s interview](https://www.dwarkesh.com/p/elon-musk) | Company ambitions for orbital compute and lunar industry used as scenario inputs. |
| [NASA HLS selection](https://www.nasa.gov/news-release/as-artemis-moves-forward-nasa-picks-spacex-to-land-next-americans-on-moon/) | Evidence of a funded lunar landing program. The project’s freight cadence remains an assumption. |

## Hand-made work redone

| Incoming work | What Codex checked or rebuilt | Remaining boundary |
|---|---|---|
| Executor’s research, flyer and context plates | CAD1 regenerated seven plates. The original station had 36 invalid solids out of 570. The repaired station reopens with 626 of 626 valid solids. INT reopened every main v4 STEP, including 2,661 antenna solids, 94 shade solids and 1,118 panel solids. | Solid validity and rendering do not establish loads or flight performance. [CAD1](review1127/CAD1.md) · [Current export inventory](cad/v4/README.md) |
| Cap sector, system view, overview composition and lunar release | CAD2 rebuilt the sector, Earth energy view and overview. Eight lunar model sets were reopened. The cartridge now holds 32.019 kg after subtracting electrodes. | The six earlier panel plates are retained. Exact correspondence to the last panel script was never established. [CAD2](review1127/CAD2.md) |
| Cap-sustainment script and swarm synthesis | INT replaced the ore-derived lifetime with dated inventory and explicit retirement scenarios. The rebuilt BOM independently balances feed against products, rejects and quarantine. SWX operating points now have regressions against the circuit and orbit solvers. | Lifetime, recycling, actual flight duty and a qualified factory power supply remain open. [Operating ledger](swarm/out/review_operating_cases.json) |
| Executor’s eval reruns and handoff | INT extended both normal suites, repeated the zero-firm-service checks and corrected the stale downstream case record exposed by clean replay. | Warnings and model limits are retained in the snapshots. |
| Non-Codex walkthrough | INT supplied replacement Page copy, with separate illumination measures, factory origins, current schedules and a fixed-distance clock. | The live Page is under orchestrator control. [Replacement text](review1127/page_corrections.md) |
| Archived research prose and earlier releases | AUD reconstructed the provenance and rechecked the passive and jet comparisons. The corrected claims appear in the replacement Page. | Some early synthesis authorship remains uncertain. Research files outside the integration write scope retain their historical text. [Full audit table](review1127/AUD.md) |
- 10:42 INT finished (review1127/runs/INT-last.md).
- 10:42 Orchestrator verified: INT exited cleanly; both eval suites were rerun at 10:39 (engine 87/0/8/18, swarm 139/0/101/17). Round complete. Page edits from review1127/page_corrections.md are left for the parent.
