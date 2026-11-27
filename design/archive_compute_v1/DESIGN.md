# Dyson swarm engineering design

Phase 1 sizes **1 TW of time-averaged useful electrical power** for co-located compute in Earth-trailing orbits. Later phases target **1% and 99% interception** near 0.55 AU. Mercury starts with a surface-powered seed and uses locally built orbiting solar arrays to beam power back to industry. Neither Mercury coverage target has an operational date.

![Deployed 50 m collector envelope](cad/collector_render.png)

**Plain-English version:** [EXPLAINED.md](EXPLAINED.md) · **Next phase (physics sim scope):** [NEXT_PHASE.md](NEXT_PHASE.md) · **Evals:** [evals/results.md](evals/results.md) (259 PASS / 0 FAIL / 2 WARN / 7 KNOWN_LIMIT), [loop log](evals/ITERATIONS.md)

**Verdict:** Phase 1 (1 TW at 1 AU, Earth-built) closes physically but needs ~58,500 heavy launches/yr. The Mercury-built phases (1%, 99%) do **not** close under any modeled assumptions. The four measured blockers are a subcritical power bootstrap, lane/keep-out capacity (~141× short), replacement launch power, and radiator mass (~236 Mercury mantles for the reflector case).

## Key numbers

| Quantity | Value | Source |
|---|---:|---|
| Phase 1 useful power / collector DC | 1.000 / 1.031 TW | calcs/04, calcs/09 |
| Collector | 50 m square, 725 kg, 0.29 kg/m², 176 kW aged at 1 AU | calcs/02 |
| Phase 1 fleet | 6.48 million collectors, 16,210 km² aperture | calcs/01 |
| Phase 1 radiators | ~1,070 km², 5.35 × 10⁹ kg at 330 K | calcs/03 |
| Phase 1 payload / launches | 1.17 × 10¹⁰ kg / ~234,000 at 50 t; ≥58,500 per yr | calcs/09 |
| Phase 1 startup energy / payback at rated output | 12.9 EJ / 149 days | calcs/09 |
| Phase 1 initial cost (sensitivity) | $1.8–209 trillion | calcs/09 |
| Collector SRP force at 1 AU | 0.019 N (≈0.44% of solar gravity) | calcs/02, review-3 |
| Mercury seed / launches / SEP cruise | 100 t / 42 / ~11 yr | calcs/07 |
| Mercury bootstrap rack loop | 379 MJ/kg returned vs 401 MJ/kg to build: subcritical | calcs/09 |
| Mercury escape | 4.25 km/s, 9.03 MJ/kg | calcs/05 |

## 01 Mission architecture

- Use short wired DC buses at 1 AU. About 6.48 million collectors offer 16,210 km² of aperture and 4.70 × 10⁹ kg of collector mass. Run 1 TW of useful load from 1.031 TW of collector DC before pump allowance. Assume 95% illumination, 95% usable-bus margin and a 5-year collector life. Correlated cluster outages risk interrupting computation.
- Phase 1 hardware plus delivery costs about $1.8–209 trillion in the modeled range. Random overlap at 0.55 AU needs 1.005% nominal aperture for 1% interception and 4.605 sphere areas for the 99% proxy. Full interception has a 2.47 × 10²² kg single-layer floor and no finite random-overlap solution. [Mission outputs](calcs/out/01_mission.json), [IAU nominal solar luminosity](https://arxiv.org/abs/1605.09788)

## 02 Collector and CAD

- Use a tensioned 50 m polyimide/aluminum laminate with 30% CIGS coverage, booms and solar-pressure vanes. Carry 725 kg per unit, including 10 kg reserved for redundant sensing and safing. The aged scenario gives 176 kW at 1 AU and 367 kW at 0.55 AU over a 5-year service window.
- Collector hardware uses a $1.1–110/W electricity-capacity sensitivity anchored to terrestrial PV. The STEP and watertight STL model the deployed envelope. Deployment joints, vane construction, localized heating and patterned-film yield remain unverified. [Collector outputs](calcs/out/02_collector.json), [CIGS temperature measurements](https://epubl.ktu.edu/object/elaba:124952130/), [JAXA IKAROS experiment](https://www.jaxa.jp/press/2010/07/20100723_ikaros_e.html), [DOE PV benchmark](https://www.energy.gov/cmei/systems/quarterly-solar-industry-update)

## 03 Thermal

- Use shaded two-faced 330 K panels for a 350 K compute hot side. The assumed 10 K coolant rise and 100 kPa pressure drop give approximately 30 million kg/s of distributed coolant flow and 4.9 GW of pump draw against the bus reserve. About 1,070 km² and 5.35 × 10⁹ kg of installed panels include 25% spare capacity, plus 0.65 × 10⁹ kg of transport hardware.
- Thermal hardware costs roughly $60 billion–6 trillion at $10–1,000/kg before delivery. Verify shading, leaks and failed-loop isolation across the 5-year collector window. Isolated membranes sit near 280 K and 384 K at 1 and 0.55 AU. Dense coverage risks re-interception and thermal coupling. [Thermal outputs](calcs/out/03_thermal.json), [Wright et al. waste-heat framework](https://arxiv.org/abs/1408.1133)

## 04 Power use and transmission

- Select 97% wired delivery with optical data. The illustrative 1 Tbit/s link requires about 182,000 flight terminals and 4.54 million kg at an assumed 25 kg each. At 2 AU, light time is 16.6 min one way. Site diversity, aggregation and conjunction outages remain open. Flight terminals cost roughly $45 million–4.5 billion at the hardware proxy, plus delivery and unpriced ground facilities.
- Ground laser comparison at 0.39 AU uses 230 independent, mutually incoherent 31.2 m filled pupils per near-range 5 GW site. Each emits roughly 76 MW at 99.8 kW/m². All aim at the same 7.58 km receiver. The ideal first-null capture is 83.8%, peak incident irradiance is 1.0 kW/m² after atmosphere, and the DC chain is 14.2% efficient. The 200-site case requires 7.04 TW DC and remains conditional on optical phasing within each pupil, independent channels, pointing, clearance and availability. Near-Earth GEO microwave remains a separate 52.5% comparison. [Link outputs](calcs/out/04_power_beaming.json), [NASA DSOC flight result](https://www.jpl.nasa.gov/news/nasas-optical-comms-demo-transmits-data-over-140-million-miles/), [DOE/NASA SPS study](https://ntrs.nasa.gov/citations/19790013367)

## 05 Mercury materials

- Use MESSENGER-informed crust-first sizing for the 1,000-collector pilot and Phase 2. Assume 72% Al, 10% Si, 3% Fe and 15% specialty material in the 725 kg collectors. The modeled Phase 2 campaign uses about 9.00 × 10²¹ kg of feed. Five-year turnover compounds demand. The 99% thick-collector case needs 7.63 × 10²⁴ kg of mantle feed against 8.32 × 10²² kg available.
- Select **6 g/m² film** for the reflector research case, with equal film-support mass and converters over 1% of the aperture. Assuming 90% reflectivity, 85% optical intercept, 40% conversion and 97% wiring, 99% first-hit coverage would feed a fleet-average 74 kW/m² to converters and yield 1.12 × 10²⁶ W bus DC. The 1.77 × 10²⁶ W converter and wiring heat requires at least 6.79 × 10²² m² and 3.40 × 10²³ kg of unobstructed, two-faced 400 K radiators. For a 50-year campaign with 98% recovery the resulting mantle feed is 1.96 × 10²⁵ kg, about 236 times Mercury’s modeled mantle. Phase 3 has no feasible inventory or credited power. Film precursors and cooling geometry remain unverified. Blocked radiator sightlines would raise the required footprint. Cost is unpriced. [Sizing outputs](calcs/out/09_integration.json), [NASA sail-film comparator](https://ntrs.nasa.gov/citations/20190018062), [Wright et al. waste-heat framework](https://arxiv.org/abs/1408.1133)

## 06 Manufacturing and replication

- The landed generator in the 100 t seed supplies 0.30 MW. It powers the initial launch campaign, then retires with the original plant 20 years after first beamed power. Daughter plants rely on the orbital racks. Allow 2 years to fabricate and launch the first racks into circular, equatorial 500 km Mercury orbit and 0.25 years to deploy. The ideal insertion uses a 3.14 km/s tangential rail launch, 130 m/s apogee kick, about 53 g insertion propellant per net kg and 8.56 MJ transport energy per net kg. The seed budget also charges plant energy for rack, carrier, propellant and surface equipment. The 100 kg rail shot needs a 0.62 GJ buffer. First power near year 16 depends on an unverified landed launcher and insertion sequence. A missed apogee kick leaves the transfer orbit intersecting the surface.
- For one equatorial receiver at 20° minimum elevation, the maximum slant is 1,006 km and overhead contact duty is 10.4%. An assumed 68.8% sunlight duty, 50% transmitter and receiver conversion, and 83.8% Airy capture yield 1.50% mean bus-to-ground DC. A 1 m, 1 kW pupil gives a 2.61 m beam diameter at maximum slant. The single ring fits about 185,000 one-tonne racks at 100 m center spacing, each with about 320 m² of sun-normal aperture. Average ground DC is capped at 1.11 GW by ring inventory, beneath the 159 TW ideal projected-annulus sunlight bound. Receiver conversion heat enters the production heat ledger.
- The first 47 t of racks offer about 0.28 MW of mean beam capacity. The rack loop is subcritical. At 6.01 W/kg of mean delivered DC over five years, the 40% rack-build allocation returns 379 MJ/kg, below the 401 MJ/kg cost to build and insert replacement racks. The selected combined import and heat case and the comparison runs peak at 1.80 MW of beam capacity. At year 500 after first beamed power, they have 182 W of beam capacity and 32.9 kg of conditional outbound inventory. None reaches the 1% target of 2.48 × 10²⁰ kg. Outbound heliocentric cargo uses its own rail energy and requires independently powered endpoint tugs. The transport and factory cost is unpriced pending qualification. The separate legacy surface-only cases demand 1.70 × 10²¹ W and 1.48 × 10²⁴ W against 2.34 × 10¹⁶ W. [Bootstrap and transport outputs](calcs/out/09_integration.json), [Metzger et al. lunar bootstrapping study](https://arxiv.org/abs/1612.03238)

## 07 Logistics

- Stage the 100 t Mercury seed via 42 Earth launches and two 500 kW tugs. The 10.95-year thrust integral assumes continuous power and circular coplanar endpoints. Real arrival and finite-thrust landing remain unverified.
- Launch 100 kg packets toward 0.55 AU. At aphelion the 725 t pilot needs 37.6 MJ/kg gross, 3.76 GJ per shot, 0.54 MW average over 2 years and at least 41 t of one-way endpoint propellant before tug mass. At 1% inventory, replacement alone asks for 1.96 × 10¹² kg/s gross and 7.39 × 10¹⁹ W of launch power, about 67 billion times the selected orbital link ceiling. The legacy growth peak asks for 3.44 × 10¹⁰ shots/s, or about 2.1 × 10¹² tracks at an assumed shot per track per minute. Launcher, buffers, return fleet and site costs are unpriced. Earth launch proxies span $40–6,490 per net kg with a 50% LEO-to-insertion mass fraction. [Transport outputs](calcs/out/07_logistics.json), [NASA mass-driver study](https://ntrs.nasa.gov/citations/19790024059), [ESA BepiColombo trajectory](https://www.esa.int/articles/about-us/directorates/science/bepicolombo/journey-to-mercury)

## 08 Swarm operations

- Enforce 250 m center separation for all pairs with a 50 m position-error allowance per neighbor. Use at least a 350 m same-ring chord and 500 m radial lane pitch. A 1%-wide band fits 0.0071% nominal aperture, roughly 141 times below the nominal aperture requirement for Phase 2. Selected ray sampling uses only those available lanes. Target-count rays are an optical sensitivity with unconstrained lane pitch. A 0.55 AU collector supplies 367 kW aged DC under isolated illumination.
- At 1% interception, redundant control reserves about 3.42 × 10¹⁸ kg within collector mass and twin group relays add about 1.67 × 10¹⁶ kg. Relay and retirement-system cost is unpriced pending design. Even an assumed permanent loss rate of 1 per billion unit-years leaves 342 million uncommandable units annually. Five-year turnover retires about 6.8 × 10¹⁶ units/yr. A position error outside the allowance risks a cascade. [Operations outputs](calcs/out/08_swarm_ops.json), [Lacki collision-cascade study](https://arxiv.org/abs/2504.21151)

## 09 Integration, timeline and critical path

- Phase 1 models about 1.17 × 10¹⁰ kg of delivered hardware at 1 AU, roughly 234,000 launches at an assumed 50 t net each, and 12.9 EJ startup energy. The $1.8–209 trillion initial sensitivity combines delivery and modeled hardware. At 50,000 launches/yr, deployment takes 4.68 years against a 4-year accumulation window after commissioning reserve. The minimum model cadence is about 58,500 launches/yr. Packing, staging, stock-building and commissioning remain unverified.
- Starship's $2–3 million per-flight aspiration gives $20–30/kg at its projected 100 t LEO capability. Falcon 9's published $74 million and maximum 22.8 t give $3,250/kg at LEO. The higher case scales that price by the assumed insertion mass fraction. Hardware uses a DOE $1.1/W terrestrial PV reference up to 100 times that value and a $10–1,000/kg proxy for other hardware. Five-year collector turnover adds about $0.29–31 trillion per year for collector hardware and launch alone. Initial cost excludes program development, ground data sites and lifecycle operations. [Integration outputs](calcs/out/09_integration.json), [SpaceX Starship capacity](https://www.spacex.com/vehicles/starship/), [Reported Starship cost aspiration](https://www.space.com/space-exploration/private-spaceflight/will-2025-be-the-year-of-starship-spacex-megarocket-is-growing-up), [SpaceX Falcon 9 price](https://www.spacex.com/assets/media/Capabilities%26Services.pdf), [SpaceX maximum payload](https://new.spacex.com/vehicles/falcon-9), [DOE PV benchmark](https://www.energy.gov/cmei/systems/quarterly-solar-industry-update)

## Open problems

- Establish the compute workload and firm-service requirement. A 10-minute outage needs 600 MJ/MW before losses. Demonstrate buffering, load shedding, cross-ties and fault isolation. Size pipes, cable dissipation and cold plates on that cluster layout and measure failed-loop performance. Design aggregation and simultaneous ground optical channels.
- Close an Earth launch manifest with packed volume, kick stages, orbital insertion under radiation pressure, commissioning yield and replacement logistics. Test a deployable collector including joints, vane mass, optical coating and thermal spreading.
- Solve an ephemeris-based SEP trajectory, capture and landing. Close landed and orbital pilot manifests including initial launch power, rail construction, pulse storage and assembly. Demonstrate a packet-to-orbit round trip with carrier, propellant, survival, capture and return.
- Verify orbital rack pointing, receiver footprints, eclipses and storage over a Mercury year, then demonstrate the surface-to-orbit rail and apogee insertion. Beam power to a representative Mercury site over a visibility cycle. Demonstrate storage and thermal rejection. Move energy-intensive work to orbit or design a credible heat-export architecture before scaling. Build an elemental and part-level ledger for ores, tailings, scrap, critical consumables and landed imports. Validate refining and replacement of tools across daughter factories.
- Solve orbit and disposal corridors for injection errors, unguided failures and debris, and validate the stated keep-out allowance. Couple dense-swarm spectral optical transport, radiator view factors and protected planet/traffic sightlines.
- Demonstrate film manufacture, converter operation at concentration, precursor supply and closed-loop recovery. Develop a substantially hotter or lighter radiator architecture and solve its coupled optical and thermal geometry before crediting Phase 3. Price replacement, disposal, ground and Mercury infrastructure against actual useful energy served.

## Decisions for Jason

1. **What is the power for?** In-space AI compute (selected: wire power into compute and send data home, 97% delivery), or electricity for Earth (beamed, ~14–52% end to end, needs ground receivers)?
2. **How real should the tech be?** "Buildable in 20 years" (keep Phase 1 and the collector, demonstrate pieces) or "far-future" (assume self-replicating factories, orbital industry, ~99% closure)?
3. **What is the first real milestone?** A flight-demo scale (one 50 m collector, or a 1 MW cluster) vs the full 1 TW. That sets what to simulate next.
4. **Which Mercury blocker to attack first?** The power bootstrap (move industry to orbit), traffic density (formation flying), or radiator mass (hotter/lighter radiators).
5. **What form does this take?** A private notebook, a public repo or site, a Kardashev Clock tie-in (e.g. "power captured by the best validated design"), or an agent system where your own agent loop proposes changes and the sims and evals verify them.

## Reproduction

Run `cd calcs && ../.venv-dyson/bin/python run_all.py` and, from the design directory, `.venv-dyson/bin/python evals/run_evals.py`. Shared inputs are in [params.yaml](params.yaml). [The timeline](calcs/out/09_timeline.png) distinguishes inventory screens from operational milestones.
