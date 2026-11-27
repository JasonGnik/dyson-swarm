# A generator and its first customer

<!-- COL industrial R3 -->

## Industrial reference at 0.65 AU · Round 3

Sunlight does most routine steering on this generator. Eight independently tilted mirrors push it sideways and change its outward solar-pressure force. During close planetary encounters the required push can exceed the mirrors' authority, so two electrically powered heads consume solid magnesium. The industrial module carries **zero xenon**, including the electron source. The Earth pilot retains its Round 2 configuration. The industrial specification and comparisons in this section supersede the Round 2 industrial figures below. [Generator interchange](../out/industrial_generator.json) · [Control and energy ledger](../out/industrial_control.json) · [Local and purchased parts](../out/industrial_localization.json)

The standard industrial generator is **961.12 kg**, including 60 kg of Mg. Its generator plus compute host and mass reserve require control authority for 2427.8 kg. The solar cells still intercept 1.846 MW and the computer receives 100 kW in clear reference operation. The additional mirrors receive 164.0 kW at 45°. Their nominal reflected and absorbed powers are 134.5 and 29.5 kW. That sunlight contributes no generator watts or reduction in the quoted swarm population.

### Steering authority and the case for two actuators

The historical maximum **96.77 m/s over 20 years** is a scalar integral of ideal three-dimensional cancellation. It came from the project's independent four-planet evaluation. The new run integrates Mercury, Venus, the Earth–Moon barycentre and Jupiter with IAS15 for 100 years. It projects tidal acceleration and Poynting–Robertson drag onto the radial, along-track and orbit-normal directions at a prescribed 8° inclined slot. The circular speed includes the nominal outward force of both PV and vanes. Daily samples give 96.74 m/s for the largest integral across 81 overlapping hardware lives. The degraded-case residual changes by -0.001 m/s on changing from 180 to 365 samples per year. Additional epoch, full solar system, optical aging, mutual gravity and collision verification are open. [Historical evaluation](../../evals/results.md) · [JPL orbit elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html) · [JPL gravitational parameters](https://ssd.jpl.nasa.gov/astro_par.html)

For a vane normal **n** directed outward at cosine μ to the solar ray **s**, the grey-sheet force is (S/c) A μ [(1−ρ)**s** + (2ρμ−κ(1−ρ))**n**]. The non-reflected fraction is absorbed. Unequal back/front emissivities 0.72/0.10 give κ = (2/3)(εback−εfront)/(εback+εfront) for diffuse thermal reradiation. At 45° the assigned equilibrium is 306 K. Opposing arms have equal mirror states to cancel body torque. The controller blends face-on, edge-on and four transverse states in a convex force envelope. Decreasing radial force below its nominal outward bias supplies the *relative* inward correction. A photon sail cannot pull toward the Sun in an inertial frame. Nominal signed radial increments are +0.826/−0.512 mN and each signed transverse maximum is 0.414 mN. These extrema cannot all be achieved simultaneously.


|Same carried assembly|Reflectance|Live area/time|20 yr residual Mg Δv, m/s|Samples controlled entirely by light|Peak Mg demand, mN|
|---|---|---|---|---|---|
|nominal|0.82|1.0|52.30|81.4%|7.00|
|trim_time_reserved|0.82|0.8|54.01|78.0%|6.99|
|one_pair_parked_and_trim|0.65|0.6|68.73|35.1%|6.99|
|persistent_10pct_shadow|0.65|0.6|199.24|0.0%|6.31|
|phase_90_deg|0.65|0.6|67.21|35.5%|5.99|
|phase_180_deg|0.65|0.6|67.20|34.7%|6.03|


|Ideal vane planform, m²|20 yr residual, m/s|All-photon sample fraction|
|---|---|---|
|0|96.73|0.0%|
|32|66.50|54.2%|
|72|52.30|81.4%|
|128|43.60|89.4%|
|288|29.29|93.3%|
|512|15.71|95.7%|

The area sweep holds mass fixed to isolate optical authority. The 72 m² set has 40.23 kg of actual hardware. Removing it saves that installed mass. A pure Mg design consumes more propellant and operates hot heads through many more orbits. The hybrid preserves propellantless authority independently of customer attitude and can coast between rare corrections. The 128 m² alternative still saturates at conjunction. The selected hybrid is a trade for operational independence, plume exposure and reduced routine consumption. An optimized Mg-only article could have lower first-fill mass.

The existing PV cants can change radial force by changing incidence between 14° and 38°. Coordinating their tilt yields only one transverse axis with fixed body roll. At 5% specular reflection the fixed-roll wing retains 60.8 m/s of residual over 20 years. Allowing unrestricted body roll reduces that to 55.8 m/s. At a fully specular 14% the unlimited-roll bound is 41.4 m/s. The hybrid does not require that unmeasured solar-cell BRDF or unrestricted roll of a docked user. A 4 m² reflectivity patch array with assumed Δρ = 0.15 has a radial force upper bound of 6.4 µN and at most 1.68 m/s over 20 years. These patches and skew wheels trim attitude. Moving the 20 kg battery by 0.6 m translates the combined centre of mass by only 4.9 mm. A mass translator changes external torque but supplies zero net external force. IKAROS demonstrated reflectivity-controlled attitude, and NASA studied moving-mass trim for solar sails. [JAXA flight result](https://www.jaxa.jp/press/2010/07/20100723_ikaros_e.html) · [NASA Solar Cruiser control study](https://ntrs.nasa.gov/api/citations/20230001111/downloads/Attitude%20Control%20Approach%20for%20Solar%20Cruiser%2C%20a%20Large%2C%20Deep%20Space%20Solar%20Sail%20Mission%20-%20Revised.pdf)

A 50 mm pressure-centre error gives about 0.38 mN m. Differential tip commands can produce 2.28 mN m transverse torque and 0.47 mN m about the radial axis in their respective modes. The degraded allocation parks a failed vane plus the diametrically opposite partner, reserves 20% of the remaining optical authority for pointing, and uses 0.65 reflectance. Keep the 3.09 N m s projected wheel storage. Check dynamic desaturation against the measured CoP, drive backlash and vane stroke life. A 30 min change interval corresponds to 350,640 commands in 20 years.

A twelve-day test around the largest sampled conjunction interpolates the daily tides, integrates local Hill motion at 30 s and centres Mg pulses in 90 min control intervals. The initial error is (10, −12, 6) m. Peak error reaches 19.9 m, with 192 hot pulses, 21.2% duty and 2.877 m/s spent. This tests assumed actuator authority with perfect navigation. Cold-start lag, thrust-vector mismatch, flex and neighbors require a coupled verification. A persistent 10% shadow costs 199.2 m/s for keeping alone. The full mission reserve then fails. The selected regime is sparse, cap-off, with an externally agreed departure corridor.

### Magnesium, other local propellants and depots

Two 1.2 kW pods have a design combined useful thrust of 31.8 mN after the 0.65 vector factor. Opposed pods on the ±z axis use equal outward plume angles for transverse corrections and differential loading for signed radial correction. Stagger radial and transverse burns to respect gimbal/plume clearance. At 1,800 s effective Isp, 18% wall-to-jet efficiency and 90% usable inventory, the standard article carries 258.1 m/s. The design books 35 m/s for acquisition, 100 m/s for retirement and 1.25 times the largest degraded-case station demand, totalling 220.9 m/s. The heavier local variant carries 229.5 against 224.7 m/s. These reserves assume sunlit maneuvering, healthy feed and a qualified disposal orbit. There is no dark EP capacity. The four small batteries support 180 W of safing for 6.58 h at design EOL.

Hopkins measured 2,000–2,700 s on a magnesium Hall anode, and about 23% anode efficiency in the reported comparison. These are laboratory measurements. The reference buys solid metal, two heaters/feed mechanisms and gas-free electron emitters. Heater and neutralizer power are inside the wall efficiency. No xenon cathode, purge gas or hidden start cartridge is allowed in the balance. Filament cathodes have laboratory precedent for a different Hall propellant. A gas-free Mg start, restart cycle count, erosion and neutralizer lifetime at this power have **not been demonstrated**. Measure full-pod thrust, power, startup time and deposition on witness cells and optics before flight. The Al-only alternative avoids the gas-feed risk but adds electrode erosion and droplet contamination. The S discharge experiment does not establish an installed thruster Isp. A laboratory sodium ion source establishes ion generation; a durable neutralized sodium spacecraft thruster remains unverified. The common-budget numbers below are engineering sensitivities for all four. [Mg Hall measurements](https://digitalcommons.mtu.edu/etds/903/) · [Filament-cathode experiment](https://electricrocket.org/IEPC/IEPC1995-33.pdf) · [NASA metal plasma tests](https://ntrs.nasa.gov/api/citations/20240003624/downloads/Frankovich%20JANNAF%20Paper.pdf?attachment=true) · [Elemental sulfur discharge](https://electricrocket.org/2019/185.pdf) · [Na ion-source experiment](https://pubs.acs.org/doi/pdf/10.1021/jp512276e)


|Propellant system|Assumed Isp, s|Wall efficiency|Common-budget fill, kg|Thrust electricity, MWh|
|---|---|---|---|---|
|Mg Hall|1800|0.18|51.44|11.24|
|Al cathodic arc|800|0.1|114.37|8.99|
|S pulsed discharge|550|0.08|164.74|7.73|
|Na ion|1800|0.2|51.44|10.11|

The fuel masses are sized for the same grown spacecraft and delivered impulse, excluding spare capacity. Keep elemental sulfur chemically isolated and cycle-test discharge residues. A sodium system needs a compatible sealed feed, neutralizer and demonstrated start after thermal cycling. Magnesium has direct Hall performance evidence and Mercury surface Mg abundance evidence, although flight-grade extraction has no accepted yield. [MESSENGER geochemistry](https://www.sciencedirect.com/science/article/abs/pii/S0012821X15000448)

A mass-driver-fed depot shifts the freight burden upstream. One 20 kg optional refill with a 3 kg canister, 90% receipt and 98% handling yield costs 26.08 kg before carrier costs. The ideal circular Mercury-to-0.65 AU transfer still needs 10.76 km/s. Even a 10 kg one-way carrier adds 30.27 kg of transfer propellant and 7.28 MWh on that optimistic boundary. MDRIVE publishes 17.76 million gross kg/yr of conditional surface capacity and 0 t of qualified delivery. Its 45 MJ/kg surface allowance adds 0.83 MWh to the one-way example. Shared bulk vehicles can amortize the carrier. A single refill per generator per 20 years would still require 1.037e+13 final handoffs annually at the requested scale. No accepted surface-launch, capture and depot service exists. Price a regional depot only as a repair contingency. [MDRIVE freight ledger](../../massdriver/out/massdriver.json) · [LOG freight and handoffs](../../logistics/out/logistics.json)

The worst degraded central replay budgets 3.50 MWh of Mg thrust electricity for keeping. Including assumed hot standby and vane motors raises the 20-year steering electricity to 40.77 MWh. Paying 2.4 kW for a full burn still delivers 100.0 kW at the compute rails in clear reference sunlight. Each pod rejects up to 984 W. Two separately sealed titanium–water pipes run along each radiator petal. At four, three and two operating petals the peak cases reach 336.2, 362.4, 407.9 K. Two-petal loss exceeds the assumed 400 K limit; inhibit full power. The pipes are separate from the dry compute leaves and cannot transfer coolant between branches. NASA tested titanium–water pipes near this scale. Transport of 170 W per pipe, repeated freeze/thaw and the actual installed contact resistance require testing. [NASA titanium–water pipe tests](https://ntrs.nasa.gov/api/citations/20100029633/downloads/20100029633.pdf?attachment=true)

### Two procurement columns and the cost of reaching 95%

R2 required 597.05 kg of Earth goods in a 902.35 kg generator on MERC's grade rules. The new standard needs **597.63 kg purchased**, or 62.18%, if only the permitted Al/glass products can be locally supplied. Qualifying just the Mg billets cuts purchases by 60 kg. The distinct local-production column weighs **1368.67 kg**. It calls for **96.52% Mercury-made**, with **47.58 kg** of purchased components and 20.85 kg of margin against 5%. The absolute purchased mass also drops by 550.1 kg; the heavier aluminum hardware and its launch penalty are charged. The compute host, transfer vehicle, factory capital and worn tools have separate ledgers. The qualified Mercury fraction today is zero.

1. Separate and assay Mg, remove impurities and cast meterable billets. Recover silicon, purify and grow cell stock, protect the junction, deposit contacts and qualify hot I–V curves on the same cover and pitch. Solar-grade material and working cells made from lunar simulant demonstrate relevant unit operations. They do not establish yield on Mercury. [Blue Alchemist ground experiment](https://www.blueorigin.com/news/blue-alchemist-powers-our-lunar-future)
2. Replace the PI carrier and epoxy field with segmented glass, sparse frit pads and metal flexures. Replace carbon booms with thicker Al stock, route aluminum conductors at comparable resistance and replace the generator's costly graphite laminate with 3 mm bonded Al. The latter adds 260 kg alone. Verify folding, differential expansion, dielectric integrity, heat spreading and foil optics. The longerons' reference thermal expansion is about 92 mm over 25 m and 160 K at an assumed 23 ppm/K; use a 120 mm take-up through 2:1 reeving.
3. Build ceramic hybrid substrates, Al heat spreaders/conductors and FeSi magnetic cores locally. Buy precision die, capacitors, memory, sensors, optical assemblies, refractory emitters, sealed battery modules, specialized bearings and pressure-pipe components. The entire 20 kg battery remains purchased. The design allocates 4.6 kg of purchased inserts to twenty MPPT stages and 1.3 kg to 80,000 bypass packages. Validate sample bills, leakage, fracture, motor torque, creepage, reliability and actual supplier yields.
4. Inspect rejected components and book replacement shipments independently. The installed 20-year reference has an additional 66.46 kg of scheduled replacement imports per generator on the inherited exchange intervals. Actual process-reagent and capital wear imports remain unknown. At 82% shop yield the local stock takes 28.01 t of common ore per generator, limited by Al. The allocated treatment, reduction, fabrication and imported hardware proxy is 95.07 MWh per attempted article before freight, rejects at acceptance and unpriced cleanroom operations. [Line-item localization and failed-process cases](../out/industrial_localization.json)

At 2.0736e+14 generators, filling the old design required 7.257e+15 kg of Xe. The new industrial first fill uses zero. The local-production reference instead requires 1.327e+16 kg of Mg and 9.866e+15 kg of first-fill Earth goods if every reference supplier is Earth-based. A 95% local flight article alone does not establish a growing, self-sufficient industrial system. The dated commissioning rate remains zero. [NASA xenon inventory study](https://ntrs.nasa.gov/api/citations/20150023080/downloads/20150023080.pdf) · [R2 program BOM](../../bom/BOM.md)

Reproduce the industrial variant with `../.venv-dyson/bin/python -B collector/calcs/r3_industrial.py` from the swarm root. The following Round 2 sections preserve the Earth pilot and its original comparison cases.

<!-- end COL industrial R3 -->

Four replaceable solar wings supply a computer attached to the same spacecraft. Power travels through a four-metre cable to converters at the roots of two radiator leaves. The computer packages sit directly on those leaves. This gives the electricity a customer, the waste heat a path to space and the spacecraft a way to keep working after a tile fails. The strongest first mission in the route comparison is an Earth-built pilot in a 550 km dawn–dusk orbit. A Mercury-made silicon version uses the same interfaces in a sparse heliocentric lane. Neither vehicle has a flight order. A separate wireless service article can power a shaded instrument across a two-metre gap. Firm deliveries to the engine, Earth, the Moon and Mercury are zero.

## Product and energy boundary

The generator interchange ends at the protected 1 kV source bus. Its mass includes xenon, batteries, structure and the source converters and their radiators. The compute host adds both ends of its feeder, rack converters and their heat sinks, low-voltage distribution, processors, memory and the two radiating leaves. The customer meter is downstream of point-of-load regulation. A watt there counts as useful electrical input and subsequently counts as one watt of heat. Data throughput, useful operations per joule and applications remain unspecified. Dispatch clips to a 100 kW customer. Unused solar conversion capacity remains thermal load on the blanket. The named point of operation, full-power availability at the generator bus and mission-average delivered electricity have separate fields. The 18% planning reserve is a freight and cost allowance. Composition extends the weighed design rows only. [Generator](../out/element.json) · [Host](../out/hosts.json) · [Part definitions and material fractions](../out/assembly_details.json)

The pilot uses purchased thin-film III–V. The industrial branch uses a proposed locally processed thin silicon cell and silica cover. The latter assumes the Mercury plant can refine the silicon, form junctions, laminate without shorts and meet electrical yield. For a factory that already has its own source, the generator-only wing can attach at a standard bus. BEAM owns the 100 m cable product and the external conversion equipment for a separated installation. MERC owns the independent strip-caster preheater and its process duty. Their power and costs appear in their own designs. Adding either the 100 m truss or a second host to the co-located element would count equipment twice. [Industrial generator](../out/industrial_generator.json) · [BEAM interface](../../beaming/out/transmitter_spec.json) · [Factory loads and freight](../../mercury/out/mercury.json)

## Solar conversion and heat

Schön and colleagues reported 30.2% under AM0 and 132 g/m² for a supported epitaxial lift-off cell. At 1,361 W/m² those values imply about 3.1 kW/kg of cell at the test condition. A separate irradiated generation measured 25.4%. MicroLink reported a sub-400 g/m² module in conference proceedings. The present drawing uses 60 mm square cells, 62.5 mm pitch, 50 µm cover, a 25 µm carrier, interconnects and bypass packages. Scaling the experimental cell, bonding the blanket and manufacturing 160,000 cells per unit are design assumptions. The flight generator has its own lower power-to-mass ratio. [Schön et al.](https://onlinelibrary.wiley.com/doi/full/10.1002/pip.3542) · [NASA SPRAT 28, p. 47](https://www1.grc.nasa.gov/wp-content/uploads/SPRAT-28-Abstract-Booklet-1.pdf)

The silicon comparison uses Sharp's 17.4% AM0 beginning-of-life efficiency with an assumed 60 µm locally grown wafer. Hot relative efficiency slopes per kelvin are −0.0036 for silicon, −0.0023 for III–V, −0.0029 for CIGS and −0.0020 for the perovskite exposure coupon. These are proxies. AZUR's voltage and current coefficients belong to a particular triple junction. The Delft CIGS flight experiment measured about 10.3% at 25 °C under its specified irradiance. Applying that value at AM0 is an extrapolation. The perovskite mass record was made under terrestrial illumination. A coupon earns no production credit at any thickness or attitude in this design. [Sharp silicon CIC](https://global.sharp/solar/en/space-qualified/pdf/datasheet_Si-CIC.pdf) · [AZUR triple junction](https://www.azurspace.com/media/uploads/file_links/file/bdb_00010893-01-00_3g30-advanced_6x12_LrDRZvU.pdf) · [Delfi-C3 flight experiment](https://ris.utwente.nl/ws/portalfiles/portal/426480822/Performance_of_the_first_flight_experiment_with_dedicated_space_CIGS_cells_onboard_the_Delfi-C3_nanosatellite.pdf) · [Kaltenbrunner et al.](https://www.jku.at/fileadmin/gruppen/166/Publikationen/Publikationen2015/2015-021.pdf)

The concentrated, thermal and optical alternatives each pay for their receiver and cold sink. The model charges cavity emission against absorbed sunlight before applying internal conversion efficiency. Concentration, thermal throughput, machine specific mass, receiver capture and operating temperatures in the trades are assumptions. Dedicated 4× CPV, closed Brayton, thermionic and TPV would have to survive hot focal-plane faults and deploy their additional condensers. NASA's stretched-lens work demonstrates the optical architecture. The laboratory TPV result above 40% used a hot emitter. A solar-pumped laser experiment reached 4.5% solar-to-optical conversion. Its receiver still needs to capture light, convert it to electricity and reject heat. [NASA stretched lens array](https://ntrs.nasa.gov/archive/nasa/casi.ntrs.nasa.gov/20030000587.pdf) · [NASA closed Brayton study](https://ntrs.nasa.gov/api/citations/19990019398/downloads/19990019398.pdf) · [MIT TPV experiment](https://dspace.mit.edu/entities/publication/4e378c0f-4536-4fd7-bf81-bc80af8b5b44) · [Solar laser experiment](https://www.mdpi.com/1996-1073/15/14/5292) · [Conversion trade](../out/conversion_trade.json)

Caltech's functional tile weighed 4.5 kg/m². The quoted 0.8 kg/m² and 230 W/kg apply to its PV collector subassembly. Another prototype structure weighed 1.5 kg/m². The lab demonstrated a link over approximately 0.5 m, and the later orbital mission demonstrated wireless transfer. At 625 m² the three mass boundaries correspond to 2,813, 500 and 938 kg, respectively, before the flight bus and matched customer. With assumed efficiencies of 50% DC-to-RF, 50% capture, 60% rectification and 95% final conversion, a 100 kW customer requires 702 kW of source DC. A sandwich also puts RF conversion waste against the solar cell and obstructs part of the rear emitter. No credited industrial Earth or engine delivery follows from these experiments. [Caltech converter tile](https://chic.caltech.edu/publication/ultralight-energy-converter-tile-for-the-space-solar-power-initiative/) · [Earlier prototype structure](https://chic.caltech.edu/wp-content/uploads/2018/01/Gdoutos-et-al-2018.pdf) · [Caltech orbital results](https://www.caltech.edu/about/news/space-solar-power-project-ends-first-in-space-mission-with-successes-and-lessons)

## Heat paths, light fields and failures

The PV stack is opaque. Of the incident solar power 0.86 is absorbed and 0.14 reflected. Mixed secondary light is conservatively thermalized with 0.845 absorptance. No electricity is credited from it. Each PV face has assumed emissivity 0.845 and sky factors of 0.94 and 0.90. The source open-circuit screen omits the cooling contribution of the compute leaves. Normal control feathers the wings to keep that screen at least 1 K below the loaded qualification limit. The finite-area thermal solve then couples the PV and customer via net grey-body exchange proportional to the difference in fourth powers of temperature. The historical belt and the pilot have separate geometries. Coatings darken and emission changes in the joint stress case. All external fins, frame/harness and equipment shields have an additional surface ledger with reflected, emitted and absorbed secondary power. These are lumped factors, with mutual geometry and local shadowing still requiring a CAD ray trace. The presumed fin/wing view gives a conservative extra heat load on ancillary fins. Its exact reciprocal contribution remains unresolved. [Thermal and fault cases](../out/verification.json)

Each 1 m² customer plate conducts heat from 64 sites. The sheet model spreads each package load from 16 to 62.5 mm equivalent radius through 1.2 mm Al at 160 W/(m K). The local package/TIM adds 0.85 K/W. Front and rear sky view factors of 0.91 and 0.87, edge incidence from 2° misalignment plus the solar half-angle, and two-sided secondary flux set net rejection. Each 1 kV converter has its own dry fin. Thermal contact radii of 0.13/0.14 m and conservative rectangular spreading corrections are included in the MPPT/endpoint clamp. The graphite laminate assumes 600 W/(m K) effective in-plane conductivity with mechanical clamping. Loss of inter-ply contact could materially reduce output. Panasonic's graphite sheet data are material references only. No deployed fluid, pipe, common manifold, drain bottle or replacement coolant appears in this article. The R1 same-end header spread of 24.4 kPa versus 0.098 kPa channel drop invalidates its plate result. Individual fitting curves were never measured. A hot-plate test under vacuum at full source and one isolated tile is outstanding for the new hardware. [Graphite material data](https://industrial.panasonic.com/cdbs/www-data/pdf/AYA0000/AYA0000COL24.pdf) · [R1 review](../../evals/review-COL.md)

At a normal 0.65 AU attitude and the geometric 44.3° tilt at 0.55 AU, incident flux per physical metre is the same. Curtailment for a finite customer adds heat. The temperature controller backs off both attitudes further. A jammed inner wing can pass its open-circuit limit before a 35 s spring response completes. Wheel authority over the initial impulse does not cure its temperature. Give the failed wing an isolation latch, stop crediting its power and retreat to a servicing orbit. Dense-slot survival is unproved. The adversarial eight-shell analysis reruns the ARCH Monte Carlo for both legacy surface mixtures and two candidate wing reflectances. Fixed radial opacity makes sample counts comparable. Diffuse secondary flux is allocated to *both* faces on every square metre. ARCH's separate directional cap calculation supplies 96 phases at each available radius. A populated belt has no qualified collision-free launch, maintenance and disposal cadence. [Photon replays](../out/belt_fields.json) · [Circular orbit and cap sweeps](../out/orbit_trade.json) · [ARCH illumination](../../architecture/out/photon_transport.json)

## Power, structure and avionics

Each removable 1.25 × 5 m cassette has 20 × 80 diced cells. A bypass die bridges every two cells. One fuse and blocking device terminate each full string. Cell count per string is 80 for III–V, 320 for silicon, 200 for CIGS and 160 for the coupon. Warm voltage depends on the cell and temperature. Each five-cassette station has an isolated MPPT stage feeding a regulated 1 kV trunk. Limit the input stage to 22 kW and require wide-input hot/cold IV tests before use. Two 3.5 m, 8 mm² local conductors per cassette and two 26.5 m, 30 mm² high-voltage conductors per wing set the hot-resistance losses. Diced-cell isolation, creepage kept inside potted termination housings, insulation monitoring, control of chassis potential, independent rail opening and string current limiting address charging. The prototype must pass a plasma-chamber arc test at maximum open voltage, partial shade and vacuum contamination. A 2 mF endpoint energy store is allocated inside the converter cassettes. It carries 1 kJ at 1 kV. Bleeders and interlocks keep mating connectors inaccessible until verified below 50 V. An open or short on one isolated string sacrifices at most that string plus upstream clearing energy. A common MPPT trip loses five cassettes. [NASA charging handbook](https://standards.nasa.gov/sites/default/files/standards/NASA/B/0/2022-06-07-NASA-HDBK-4002B-Approved.pdf)

The 100 kW rack requires high current on the two tapped 48 V leaves. The calculation integrates the square of decreasing trunk current along a uniformly loaded branch, giving one third of full-current loss. The CBE includes four 420 mm² aluminum conductors and 156 pairs of protected copper tile leads. Check actual load imbalance and local contacts at the hottest tap. A lost user load opens the local switch, sends every MPPT to open-circuit, then feathers if necessary. The four independently fused batteries feed dual 48 V converters. Their 3 m branches reach the four thrust processors around the hub. Tanks, regulators and 2.6 m capillaries are on that same hub. The nominal 480 W service allocation covers an assumed 75 W flight/data, 50 W comms, 95 W thermal/actuation and 260 W orbit-control/recharge duty on average. Sustained full-thrust or storm loads shed compute first. The survival allocation is 180 W plus one 550 W thrust head. [Routed parts](./cad_spec.md) · [Dark hold and timeline](../out/verification.json)

Twin deployable booms carry each lightly tensioned blanket. Split transverse battens keep fold lines straight. Tension take-up isolates thermal expansion from the brittle cover slips. Slender-beam and membrane modes are first screens. The continuum model omits latch compliance, flexible cables, local wrinkling and sunlit/eclipsed thermal curvature. Keep nominal wing slew below 0.005 rad/s, stop on asymmetric latch load and identify modes in flight before using closed-loop gains. The fail-feather spring has its own release. NASA's ROSA experiment measured on-orbit deployment dynamics. This design uses different spans and sections. [NASA ROSA flight dynamics](https://ntrs.nasa.gov/archive/nasa/casi.ntrs.nasa.gov/20190000446.pdf)

Three independently resettable computers compare states and use ECC and current-limited power branches. Two trackers, redundant IMU/clock packages and eight sun heads provide independent reacquisition. Redundant crosslink terminals carry store-and-forward commands, acknowledgements and relative range. A lost ephemeris or failed clock inhibits service transfers. Clock synchronization is required for telemetry, ranging and collision alerts. There is no distributed coherent transmitter in the pilot. Board and radiation shielding are embedded in the component housings. Radiation transport, total-dose margin, latchup and worst single-event interruptions require testing. IKAROS demonstrated reflectance control. Here small patches trim solar torque, and wheels handle transients. Independent xenon heads unload accumulated momentum. The solar pressure/gravity ratio is much less than unity. This vehicle orbits. There is no statite lift and no useful photon thrust credited from rack electricity. [Rad-hard processor reference](https://download.gaisler.com/products/gr740/doc/Product%20Brief_GR740_20241209.pdf) · [JPL optical communications](https://www.jpl.nasa.gov/missions/deep-space-optical-communications-dsoc/) · [JAXA reflectivity control](https://www.jaxa.jp/press/2010/07/20100723_ikaros_e.html) · [NASA xenon thruster endurance reference](https://ntrs.nasa.gov/citations/20140016766)

## Life, servicing and freight

Dust is an engineering sensitivity. The 1 AU cumulative flux above 1 µg is taken as 1.488 impacts/m²/yr on one randomly oriented side; r⁻¹·⁸ is assumed. Three paired direction populations apportion radial, forward and inclined flux at 30/55/15%. The direction model projects both faces and normalizes to the tumbling reference. A two-cell group opens with assumed probability 0.08 per hit on its pitch area. The retained MPPT output maximizes voltage times the binomial probability that a string keeps enough intact groups to deliver at that voltage. This debits correlated loss of a bypass group and string mismatch. A shower or delamination spreading between adjacent groups is outside the independent-hit model. A unit-fatal probability of 1 and an early blanket exchange are separate sensitivities. The 1 m² customer tiles use their own fatal probability, 0.0008 per hit, and a two-year inspection cadence. Their replacements carry electronics, handling fixtures and transport. A debris environment and atomic oxygen erosion model for the actual inclined Earth orbit remain open. ECSS's interplanetary reference alone cannot qualify it. [ECSS space environment](https://ecss.nl/wp-content/uploads/2019/03/ECSS-E-ST-10-04C_Rev.1-DIR1%2831January2019%29.pdf) · [NASA MEM](https://fireballs.ndc.nasa.gov/mem/guide/)

Radiation retention decays as exp(−0.009 t/r²) for deployed years, with a separate assumed 0.003 per year in stow. No annealing or proton-storm recovery credit. The Moon/Mercury route stress retains R1's 7.23 years before checkout. Batteries, actuators and electronics use separate calendar replacement dates, rounded early to whole years and charged again on subsequent visits. For life beyond 20 years a frame/bus remanufacturing shipment is charged. Keep gas bottles thermally conditioned, batteries isolated at storage charge and covers dry on the carrier. Before launch require qualification of stowed cells, bonds, valves and battery through the transfer plus installed service interval. Perform staged latch and insulation checks with one isolated wing before admitting full load. At retirement demate compute and cassette carriers, keep attitude and communications powered, lower perigee under a reserved impulse budget and recover or dispose of the materials. Re-entry risk, collision avoidance, conjunction information and refill availability remain open.

The service ledger applies the peer's *accepted* initial build/transport electricity per installed kilogram to a grown spacecraft and separately itemized shipping racks. The 550/800 km branches add 8/16% launch-equivalent cargo for orbit access, an assumption. Purchased precision parts also incur an assumed extra 700 kWh/kg. Service visits include spares, protective packaging, a 28 kg handling allocation, transit and acceptance. Failed tiles add a separate two-year replacement ledger. The ranking charges xenon resupply and thrust electricity as well as upstream acquisition. The 550 km comparison uses the peer's seasonal eclipse fraction and ram area, then assigns 94% rack availability and charges visit outages. The 400/800 km comparators reuse the more adverse reference duty. Earth thermal inputs include terrestrial IR and thermalized albedo; the representative case sums 190 W/m² on PV and 140 W/m² on user faces. Direct and hot-bound sensitivity are separate. A flight profile needs the actual seasonal view of Earth, shielding, orbit-raising energy and storm drag. [NASA Earth radiation reference](https://ntrs.nasa.gov/api/citations/19710023628/downloads/19710023628.pdf) · [ARCH dawn–dusk sample](../../architecture/out/dawn_dusk.json) · [Accepted route comparison](../out/selection.json)

The return is marginal electricity at an existing customer per accepted, serviced unit. The industrial founder and its imports have a separate boundary. MERC's charged seed campaign cannot be repaid by allocating one customer twice. Zero accepted freight gives zero commissioned production growth. The 3/10/100 t per year ceilings are externally supplied flows. Even at a sustained ceiling, retirements ultimately consume the replacement rate. MERC's separate parent/daughter factory ledger is included for comparison. A demonstrated positive plant-wide return, funded recurring flights and second-generation production are still required for self-powered expansion. The conventional 400 km comparison and alternate branches should be rerun against any revised manifest. [MERC production cohorts](../../mercury/out/mercury.json) · [LOG receipts](../../logistics/out/logistics.json)

## Wireless customer and residual program risk

The optional transmitter host powers a shaded, electrically isolated service-pallet instrument through a diffuse red optical port. A 2 W LED board and flat diffuser illuminate the opposing 0.40 × 0.20 m receiver. A two-dimensional Lambertian view integral, vignetting, active-cell fill, low-light PV efficiency, harvester loss and 30 µW housekeeping are charged. Eight silicon pieces form two four-cell strings. A local capacitor carries a 250 µW logger. At 2 m the modeled margin is small. The 3 m test fails. Check the harvester's cold-start voltage under the actual low irradiance, then repeat with the emitter dark to exclude background sunlight. A terrestrial harvester specifies 0.6 V typical at cold start. Device qualification and the shared mechanical service fixture remain open. [Wireless BOM and budget](../out/wireless_host.json) · [TI harvester datasheet](https://www.ti.com/lit/ds/symlink/bq25504.pdf)

The optional service port demonstrates an application for co-manifested detached hardware. Long-range remote user power remains an unmet program requirement. BEAM publishes remote-head and receiver budgets, with zero qualified external receiver output. Installing that equipment would require a different source/receiver, heat rejection, trajectory and accepted mission. The R1 emitter's maximum 30.68 GWh over five years was below its 42.14 GWh accepted cost even before receiver losses. The archived 31.81 t separate host could already supply a 10 kW user from its own PV in the outer-edge clear case. [BEAM route and matched-customer trades](../../beaming/out/beaming.json) · [R1 collector](../round1/notes/design.md) · [System evaluation](../../evals/results.md)

## Reproduction and evidence boundary

Run from the swarm directory with `../.venv-dyson/bin/python -B collector/calcs/r2_model.py`. Append `--frozen` to reuse the recorded peer files. The run publishes the route, thermal, conversion, field, inventory, verification and CAD tables. The thermal kernel uses SI scalars and the shared Pint definitions for astronomical constants and time. Absolute dimensions and proposed mechanics are design assumptions unless a primary source is named. Yearly productive duty, serviceable graphite-to-case contact, dust damage probability, shipping shock and field replacement are unverified. The low-dose, invoice and asset-acceptance cases should stay distinct from the modeled positive energy return.

<!-- r2 calculated tables -->

## Calculated flight and mission ledgers

|Flight boundary|Quantity|
|---|---|
|Generator wet / including growth|899.21 / 1061.07 kg|
|Blanket / whole generator|0.370 / 1.439 kg/m²|
|Physical area / intercepted / gross / available bus|625 m² / 850.7 / 213.9 / 207.4 kW|
|Actual cell / source bus / compute rails|113.33 / 110.23 / 100.00 kW|
|Generator gross W/kg / whole installed load W/kg|237.87 / 50.11|
|Host / whole wet / grown whole|1096.36 / 1995.57 / 2354.77 kg|
|Launch racks / grown dispatch mass|309.45 / 2664.23 kg|
|PV loaded / open, compute plate / junction, endpoint case|337.7 / 350.5, 312.7 / 332.5, 346.9 K|
|Industrial silicon bus at 0.65 AU|173.8 kW at 23.5° control cant|
|SRC-to-rail electrical / PV / radiator residuals|-1.5e-11 / 3.8e-11 / 1.5e-11 W|

The SYS trial target allowed 938 kg *including* growth. The flight inventory alone passes 938 kg. Including reserve exceeds it by 123.1 kg. The 322 kW source target also exceeds the near-Earth pilot output. The named load sets the chosen operating point.

|Subsystem|Flight kg|kg/m²|
|---|---|---|
|PV cassette|231.36|0.370|
|flight services|167.56|0.268|
|generator PMAD|287.21|0.460|
|repair|14.58|0.023|
|structure|198.50|0.318|

### Rank at a common 100 kW customer

Rows show the best ranked exchange policy for each route/technology. Commissioned kW in the import denominator is conditional clear-sun nameplate. The last column gives the arithmetic kW/yr ceiling if 10 t of imports are externally supplied each year and all 20-year service costs are booked. Zero commissioned kW/yr is the current result for every row.

|Route|Cell|AU|Delivered GWh|Accepted input GWh|Net GWh|First positive from build, yr|Import kg/kW|Conditional kW/yr|
|---|---|---|---|---|---|---|---|---|
|Near-Earth wired compute, Earth manufacture; 550 km dawn-dusk with refill|III-V|1.0|15.63|3.04|12.59|2.49|29.97|189.5|
|Near-Earth wired compute, Earth manufacture; 550 km dawn-dusk with refill|Si|1.0|14.43|3.15|11.29|2.48|30.22|176.6|
|Near-Earth wired compute, Earth manufacture; 800 km transfer with refill|III-V|1.0|9.93|3.20|6.73|3.89|32.19|179.2|
|Near-Earth wired compute, Earth manufacture; 800 km transfer with refill|Si|1.0|9.16|3.30|5.86|3.93|32.46|167.6|
|Near-Earth wired compute, Earth manufacture; 550 km dawn-dusk with refill|CIGS|1.0|8.71|3.09|5.62|3.84|48.33|110.9|
|Near-Earth wired compute, Earth manufacture|III-V|1.0|9.93|6.03|3.90|5.13|27.75|104.8|
|Near-Earth wired compute, Earth manufacture|Si|1.0|9.16|6.13|3.04|5.25|27.98|100.4|
|Near-Earth wired compute, Earth manufacture; 800 km transfer with refill|CIGS|1.0|5.53|3.24|2.29|6.36|51.91|105.2|
|Near-Earth wired compute, Earth manufacture|CIGS|1.0|5.53|6.07|-0.54|—|44.75|62.0|
|Mercury parking orbit, purified local LOX|III-V|0.387|3.23|14.71|-11.49|—|22.22|229.7|
|Mercury parking orbit, purified local LOX|Si|0.387|2.40|14.67|-12.27|—|21.44|233.9|
|Mercury parking orbit, purified local LOX|CIGS|0.387|1.56|14.44|-12.88|—|22.49|221.0|
|Mercury parking orbit, cryogenic cargo|III-V|0.387|3.23|20.68|-17.46|—|67.24|80.2|
|Mercury parking orbit, cryogenic cargo|Si|0.387|2.40|20.64|-18.24|—|66.52|80.6|
|Mercury parking orbit, cryogenic cargo|CIGS|0.387|1.56|20.30|-18.74|—|69.09|76.6|
|Inner lane via parking and one-way SEP|III-V|0.65|14.29|47.52|-33.23|—|153.26|33.6|
|Inner lane via parking and one-way SEP|Si|0.65|14.06|47.50|-33.45|—|152.66|33.7|
|Inner lane via parking and one-way SEP|III-V|0.55|14.29|48.77|-34.48|—|153.26|32.7|
|Inner lane via parking and one-way SEP|Si|0.55|13.15|48.75|-35.59|—|152.66|32.8|
|Inner lane via parking and one-way SEP|CIGS|0.65|9.83|46.74|-36.91|—|159.02|31.8|
|Inner lane via parking and one-way SEP|CIGS|0.55|8.88|47.98|-39.10|—|159.02|31.0|


|Service years|Delivered GWh|All shared-route inputs GWh|Net GWh|EROI|Net with one additional dedicated launch GWh|Net if visits require separate flights GWh|
|---|---|---|---|---|---|---|
|5|3.91|1.66|2.25|2.35|-0.41|-5.72|
|10|7.81|2.32|5.49|3.36|2.83|-13.10|
|20|15.63|3.04|12.59|5.14|9.93|-19.27|
|25|19.53|4.52|15.01|4.32|12.36|-27.47|

The dedicated-launch stress adds 2.655 GWh to the full shared-route ledger. It pays back 5.93 years from build. Beyond 4.74 extra full-launch equivalents the twenty-year return changes sign. LOG's independent two-stack Earth-built 2054 inner-lane case supplies 33.31 GWh against 10.04 GWh at a different two-host boundary. Accepted flight freight is 0 kg. Mercury-surface origin and Earth origin must retain separate dates, costs and induction energy. [Launch and seed sensitivities](../out/route_ledger.json)

### Conversion, orbit, structure and fault results

|Converter at 0.65 AU, age 10|Packaged PV kg/m²|Generator kg|Hot V/string|Load kW|Eligible|
|---|---|---|---|---|---|
|Si|0.375|902.4|93.7|100.0|True|
|III-V|0.370|899.2|139.1|100.0|True|
|CIGS|0.261|830.7|73.3|67.7|True|
|perovskite|0.258|829.2|125.9|100.0|False|


|Source|Gross kW|Extra condenser m²|Source + condenser kg (excludes shared equipment)|
|---|---|---|---|
|4x concentrator / III-V|309.3|618.1|3,416.9|
|closed Brayton|393.3|218.6|3,780.8|
|thermionic|191.4|351.0|3,178.1|
|TPV|547.2|1,162.0|6,735.9|


|Equivalent side, m|Generator kg|EO20 rack kW across units|Standalone continuous-boom mode, Hz|
|---|---|---|---|
|10|296.9|22.8|0.681623|
|20|641.1|90.9|0.170406|
|25|899.2|100.0|0.109060|
|100|14,387.3|1,600.0|0.006816|
|1000|1,438,733.1|160,000.0|0.000068|
|10000|143,873,310.3|16,000,000.0|0.000001|

At 100 m and above the table sums replaceable 25 m units. The extrapolated monolithic mode falls with span squared before adding joint compliance. A voltage/radiator redesign would be required for a single 100 m to 10 km article. A 0.1 kg/m² installed generator would allow only 62.5 kg, below the active semiconductor plus part of the cover alone.

|Recovered historical or new optical mixture|Albedo|Eight-shell average / minimum wired kW|Joint stress average / minimum wired kW|Own R1 aperture mean / min, kW|
|---|---|---|---|---|
|v1_11_8|0.453|93.9 / 85.3|79.4 / 71.6|314.2 / 94.0|
|v1_9_10|0.5325|93.9 / 84.4|79.3 / 70.8|459.7 / 225.7|
|wired_Si|0.14|94.2 / 88.5|79.4 / 74.9|—|
|wired_aged|0.17|94.1 / 88.2|79.5 / 74.6|—|

640,000 scattering histories per mixture leave appreciable shot noise in individual thin shells. R1 9/10 beats R1 11/8 on fleet mean again. The two new albedos bracket an uncertain optical boundary. Detailed cap phases and inlet fluxes are in the JSON tables.

|Fault screen|Eligible kW|PV / open K|Junction K|Endpoint K|
|---|---|---|---|---|
|opening one tile|100.0|337.7 / 350.5|333.0|346.9|
|combined aging and Earth hot boundary|61.7|373.5 / 380.8|339.2|350.0|
|1.65x cap + aged + 15% sky loss|70.4|405.0 / 412.0|339.2|350.0|
|fresh loss of entire inner load, jam normal|0.0|456.4 / 457.7|217.4|227.4|

At 0.55 AU the radial solar force bound is 0.0107 N, β = 0.000232 at grown mass. A single asymmetric cant produces 0.0041 N m transverse torque; the independent axial asymmetry bound is 0.0115 N m. This consumes at most 0.54 N m s over 35 s against 3.09 available. A jam defeats the thermal response in 16.7 s. The reference twin-boom first mode is 0.109 Hz; membrane fundamental 0.192 Hz. Thermal take-up is 56 mm within the 80 mm stroke. Center-hub full EP draws 11.55 A and drops 0.38 V. Dark hold is 6.13 h. ARCH's sampled total power-and-attitude loss crosses the trial slot boundary at 4.13 h. A complete power loss defeats even an adequately sized battery. Only a separately powered body or neighbor evacuation could clear that fault. No rescue is booked.
