# Power-collecting swarm and stellar-engine interface

Build the first collectors on the same orbit as the freight tug’s destination, outside Venus and inside Earth. Place a nearby user in a separate slot so a small collector can supply useful electricity as soon as the receiver flies. The Moon and Mercury factories still need their own power. A much larger equatorial belt could operate outside the Shkadov mirror and leave its direct sunlight and reflected return path clear. The Mercury factory model runs out of imported parts and replacement capacity far short of this belt. Active stellar propulsion also runs out of accessible solar gas. The design therefore carries a sparse power service and photon thrust as its engineering baseline. The dense belt and active engines are conditional sizing cases.

## Flight layout

The reference north axis is the ecliptic pole. Use one circular plane per radius, with centers at the midpoint of each 200 m radial interval. Keep the entire 100 m square collector and its appendages inside a 100 × 100 × 25 m moving box (architecture interface assumption). Draw epoch and ascending node independently for each collector ring. A paired service ring uses its source plane and phase offset. For ring-plane inclination draw independent uniform U in [0,1], set sin(i) = sin(12°)√(1−U²), and use prograde motion. Ring-average orbital phase and this inclination law give uniform sin(latitude) between ±sin(12°). One can see this by projecting a random unit sphere onto an equatorial coordinate and scaling that coordinate by sin(12°). Freeze each draw and its slot index for that ring. All slots follow the same corrected mean motion there. Early shipments reserve widely separated slots on the freight destination ring. Round a destination on a band edge inward to the nearest slot center.

At radius r, command floor[π / asin(200 m / 2r)] equally spaced slots. Different radii have at least their radial separation at every phase by the reverse triangle inequality. This proof applies across mutual nodes and includes an opposition at any orbital phase. Within one ring, clearance follows from the chord. The outer edge leaves a gap to Earth’s perihelion of about 0.043 AU. Venus stays inside 0.73 AU on the adopted elements. Transfers from Mercury still cross Venus’s radial range and the cap radius. Put cargo on registered approach trajectories, insert through empty slots and phase groups, and retire the tug before releasing the reserved adjacent slots. Individual launch windows, resonant planet evolution, resonant small bodies and the crossing of live lanes by tugs need an operational ephemeris. The published JPL elements apply to a finite epoch range. [JPL orbital elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html) · [JPL gravity parameters](https://ssd.jpl.nasa.gov/astro_par.html)

For projected opaque area A, radial pitch p and along-track pitch p, the summed bare-Sun optical depth of a band is τ = A ln(r₂/r₁)/(2p²). Integrating 2πr/p slots per ring over dr/p gives the slot count. At occupancy u on a sky fraction s, unique capture is s[1−exp(−uτ/s)]. Independent ring orientations and epochs justify the multiplicative transmission. Each individual ring is optically thin. Discrete radial endpoints enter the count, while replacing the along-track floor by its upper continuous value adds less than one slot per ring. Results are ensemble means. Repeated shadows, brightening at the photosphere, IR absorption and electrical conversion have separate entries.

| Orbit or expansion alternative | Engineering consequence |
|---|---|
| Same radius with many planes | Intersections at mutual nodes depend on arrival timing and relative plane drift. Rejected for dense service. |
| Many coplanar circular rings | Finite disks overlap in the same narrow strip of solar sky. Useful for the first few deliveries. |
| V3 split bands at 0.23–0.30 and 0.48–0.68 AU | 25,244,639 rings of 1 km mirrors at 1.6 km pitch and 90% active area gave 10.231% standalone intercept. PV, heat rejection and the north cap change this result. |
| Exterior low-inclination belt | Preserves the primary cap paths. Conservative edge temperatures and Venus/Earth exclusions set the bounds. Dedicated receiver slots give users a place in the traffic plan. |
| Standalone expansion to five bands | Adds 0.80–0.94, 1.08–1.30 and 1.78–2.05 AU to the original split bands. Up to 84° inclination admits broad sky coverage and clears the 5° polar corridor. Occupancy rows below use this separate, cap-free geometry. Inner elements require a new thermal design and outer transfers and asteroid traffic require qualification. |
| Sparse occupied slots / full density | Sparse slots have room for rendezvous and recovery. Dense geometry has no demonstrated way to contain fragment production. Use the sparse mode for commissioning. |

## Tracking and loss of control

A radial pressure setpoint modifies solar gravity by 1−β. We use modeled project optical fractions with a specular equivalent 1+ρ and the cap equatorial brightness as a mean force reference. The bound for each ring combines eight direct-minus-indirect planetary accelerations, the project’s inverse-square bound for other elements, a velocity/light correction 2βgv/c, 1% uncompensated radial SRP and a 1% residual of beam recoil. The last two percentages are design assumptions. Beam scheduling cannot guarantee equal counter-directed power at every instant. The output also gives the extra impulse for single-sided operation. Correct planned gravity, phase and optical pressure locally, propagate covariance to both immediate radial neighbors, and remove a slot from service on loss of good metrology. A vacant slot at a different semimajor axis is reachable only by a maneuver through intervening radii. It cannot contain a permanently unresponsive body.

The short REBOUND run uses eight mutually gravitating planets from JPL’s J2000 elements and GM values, four massless tracers and radial SRP. IAS15 integrates free trajectories. Separately, the code evaluates the direct and indirect perturbation on prescribed circular slots and integrates its norm by daily trapezoids. This gives the ideal cancellation impulse for the sampled phases. It excludes latency, thrust quantization and slew. Two tracers start one pitch apart. Their pairwise separation alone hides the absolute lane error. ESA demonstrated two-spacecraft autonomous formation control at 150 m for several hours. Fleet-wide meter-error tails and reliability across many years remain unmeasured. [IAS15](https://arxiv.org/abs/1409.4779) · [ESA Proba-3 flight results](https://www.esa.int/Enabling_Support/Space_Engineering_Technology/Proba-3_s_first_artificial_solar_eclipse)

At a 60 s checkpoint assume an isotropic Gaussian 1 m standard deviation per coordinate and a hard additional 2 m excursion before the next sample. The Maxwell norm tail, multiplied by the number of bodies and yearly checkpoints, bounds the probability that any body breaches its half-clearance. Independence between checkpoints and bodies is unnecessary for that union bound. Mechanical damage, common clock mistakes and correlated thrust failures fall outside the Gaussian model. The mixed-fragment screen uses λ = (N/V) A × 0.2vₖ, V = 4πs(r₂³−r₁³)/3. One destructive breakup producing K damaging fragments gives K[1−exp(−λt)] secondary hits for residence t under homogeneous mixing. The assumed K=100 and relative-speed fraction are stress inputs. Fragments may leave the belt, cluster at nodes or return repeatedly. Active admission requires a measured breakup spectrum, exposure time and removal performance. No full-density gate has passed. [Kessler and Cour-Palais, collision feedback](https://doi.org/10.1029/JA083iA06p02637)

## Photon thrust, heat and Earth

Positive thrust points north. On a surface enclosing the Sun, cap, bound collectors and users, Fz = −Σ Pescape kz/c. A beam exchanged between users cancels internally until heat, stray light or exhaust leaves. Absorbing equatorial sunlight does not remove the same percentage of northward thrust as the percentage of luminosity collected. The simulation launches equal-energy Lambertian packets from a resolved photosphere, reflects them from the slotted north cap with the v3 optical error law, and re-emits returned energy from the landing point. The gray cap absorbs 10% of incident visible light and has 0.225 emissivity on each face in IR. A packet that hits a collector either reflects or thermalizes. The reference heat pattern has equal Lambertian front and back emission. In the service layout 1% of slots carry an 80 m diameter opaque equivalent service body, reradiating isotropically. The ratio of projected sphere to disk cross section includes the ray slant factor. Envelope and angular scattering laws are assumptions.

Eight equal-log radial optical layers represent the ring population. For each first belt encounter the code saves the photon’s original escape direction and compares it with the eventual escape direction after reprocessing. This paired estimator resolves the small change against the large cap force. The reference and resolution, reflection-law and heat-direction sensitivities are in the tables. Source power uses photospheric packets that reach collectors. Reflected energy can be returned to the Sun and counted on a later outward crossing, so that optical throughput differs from first-intercept power. The integral of final escaping packet energies equals intrinsic stellar luminosity. The cap bins record incremental radial radiation force and absorbed energy per equal area. A pre-existing cap needs active trim and ring-dependent mass loading. Mirror temperature and radial balance do not establish lateral stability. Dense swarm self-gravity, solar structural response and exhaust beyond the idealized photon model remain open.

The Earth observer is a circular equatorial ring at 1 AU. Monte Carlo estimates use an annulus |sin(latitude)| < 0.015, first for direct photospheric light and then for all radial radiant flux. The latter includes cap IR and swarm heat. Neither quantity is a climate model. Nonradial off-axis radiation contributes differently to spherical planetary absorption. The direct-light shade fraction for restoring the bare solar flux is 1−1/G. A physical shade also needs a separate IR and glint budget. With sparse collectors the cap-only trace applies. At the current Mercury build scale no dense-belt shade benefit is available.

## Users, growth and material supply

The year axis starts with the seed on Mercury. A Moon or Earth launch date is a separate logistics event. We use MERC’s monthly integer commissioning, work in progress, import quotas, simultaneous plant power/heat limits, freight throughput, transfer delays and five-year collector retirement. Re-evaluate that model at the live collector BOM and LOG tug allocation. The initial ring uses the published COL radius and 7° transfer allowance. The inclined case applies 19.005° to the same tug and sends it to the midpoint. This covers the largest angle between Mercury’s nominal plane and a 12° plane over arbitrary nodes. Launch windows, gravity assists and service-vehicle return or recovery could alter the optimum. The time series assumes the contractual freight service is available. The qualified freight channel carries zero.

The first users are local compute receiver modules. For the seed table, allow one 10 kW net block per commissioned collector if a separate customer provides the receiver and computer. No user hardware is hidden in the factory’s collector count. Long-service blocks require the whole receiving face to be energized even at low incident flux. We recalculate the BEAM diffraction disk, standby load, flux-dependent conversion, cooling and final relay at the exterior band’s range. Source DC below a block’s contact requirement yields zero service. Surface power remains local in those years. For conditional operations the scheduler caps transmitter time shares at 10% for engine service, 45% for Mercury, 10% for the Moon and 5% for Earth. Released time goes to nearby compute, bounded by installed blocks. The receiving plants use installed demand, solar clearance, the cap mask, an 80% trial availability and the surface-gateway horizon bound. All straight segments avoid the protected polar cone except designated engine feeds. Epoch-averaged visible fractions omit receiver outages, oblique occultation by other collectors, terrestrial weather correlations and any routing through currently unbuilt relays.

COL exposes a rear hemisphere for export. The polar station and the inner factories lie on the blocked side of the deck. Use a paired receiver with a separately mounted BEAM forwarding terminal. In the mature case reserve every hundredth radial lane for service bodies. Match each service body to a collector at the preceding radius, 200 m farther sunward and 120 m behind along-track. Give the outer service ring exactly the source ring’s slot count, plane and angular rate. The slightly larger outer chord preserves spacing. This omits about 2π potential service slots per paired ring, less than two parts per billion of the service count. The nominal range is 233 m and the source-to-receiver ray is 31° off the outward radial direction. The 120 m transverse offset clears the projected 100 m collector shadow from the customer center. At the outermost ring put the source one pitch inboard. The first sparse user flies the same geometry. The additional radial control for corotation is approximately 3n²Δr, about 0.001 m/s per year at 0.88 AU, before differential SRP or changes in spacecraft loading. The analytic radius screen still applies. Optical transfer treats the 1% service slots as homogenized, and the paired-plane shadow correlation is a systematic uncertainty.

Keep the receiver face edge-on to sunlight. The short local beam arrives obliquely. The model charges twice BEAM’s reference source power for the same 10 kW output and charges the corresponding extra radiated energy to spill. Qualification requires a near-field irradiance and shade-occlusion map for the 50 terminal deck, including articulation at 31° and rear-view obstruction. The 15,000 km BEAM link is used only to size the reference heat/area block. Its far-field optical transfer law does not validate the 233 m contact. Either spend the receiver DC on the local user or power a 10 kW part-loaded, separately mounted 40 kW terminal that can see the distant gateway. Feed alternates by contact and duty. A favorable-simultaneous-contact screen does not establish a firm scheduled route. A 1 MW contact-class station maintenance port is included only as a demand example. The full cap powers its distributed controls locally. The electrical capacity left unassigned in the Sankey is curtailed at the panel. In open circuit this energy increases front/back heat emission. Annual firm service for each externally beamed destination remains zero. The conditional numbers require installed users, a functioning network and a verified thermal path.

## Active engine accounting

The passive Shkadov cap needs no externally delivered propulsion power. The control case uses an assumed continuous 1 W per 1 km segment for sensing and infrequent trim, with a factor-ten range either way. Local PV area is a lower bound based on a 20% conversion assumption and bare irradiance at the cap. Radio, storage, edge losses, actuator lifetime and the mass of controls are unqualified. Ring-dependent hover loadings are only a few grams per square metre. Grading the optical hardware takes precedence over assigning an unbudgeted electronics mass.

For an active engine the targets below are **absolute acceleration magnitudes** with no credit for photon thrust. Lift count assumes every induced kg/s reaches the station. Work per kg includes solar binding and 400 km/s asymptotic wind motion. Use the 200 MHz incident-to-lift efficiency once. For each target set primary escaping momentum flux F=M☉a, and solve for gross mass flow m at which the primary kinetic power plus 1.2 times the return kinetic power uses 25% of the triple-alpha fusion release. The primary ash fraction is the 25% helium feed fraction corrected for its mass defect. Return momentum is F + station weight − m × incoming speed. The relativistic kinetic power at momentum rate F and rest-mass flow q is F²/[hypot(q,F/c)+q]. This is the parent v3 independently supported radiator and fixed dry-frame case. The escaping jet determines the opposite sign of the system’s acceleration. A northbound exhaust pushes the system south. Choose axis orientation explicitly before adding S and active thrust.

The nominal fusion allocation already funds both jets and reserves 20% of return power. External steady demand is lift at its specified boundary plus a trial 10¹⁹ W hotel bus. The optional external peak adds the reserve divided by an assumed 80% drive efficiency. It takes no simultaneous credit for that reserve from fusion. Primary jet energy, return-jet kinetic energy, incident lift RF and receiver waste heat each have different physical boundaries. The RF route uses an optical receiver and a separate 50%-efficient RF stage with 80% useful incidence. The v3 10%-sunlight dedicated RF payload is a distinct technology sensitivity without an installed RF collector BOM. A 1.064 µm link can feed a receiver. Its absorbed power in tenuous coronal plasma is mechanism-dependent. No conversion from delivered photons to a photospheric jet has been established.

The v3 wind column’s low case has zero induced escape for any finite input. The central all-open supply bound assumes the whole deposition sphere contributes. Real open area and station capture can only reduce that particular estimate. Efficiencies of 25% and 50% for a Criswell-type electrical actuator are assumptions for energy accounting. No measured induced mass flow, captured fraction, return-current path or actuator duty supports those efficiencies. The later DS-7 electromagnetic study proposes 0.7–1.4 GHz as a test band and credits zero station feed. Its illustrative 10¹⁰ kg/s screen needs 9.61 × 10²¹ W incident and fails its thin-layer transport check. The 200 MHz rows below retain the requested earlier v3 assumptions. [Later DS-7 RF interface](../../../engine/lift_em/out/engine_interface.json)

Natural open-field wind studies motivate the energy balance. They do not validate induced mass supply. [Cranmer and Saar](https://arxiv.org/abs/1108.4369) · [Hahn and Savin](https://arxiv.org/abs/1302.5403) · [Caplan publication record](https://api.crossref.org/works/10.1016/j.actaastro.2019.08.027) · [Project copy of Caplan’s paper](../../../../research/papers/caplan2019.pdf)

The latest station-worker optical interface and the earlier fusion case have distinct thrust, arrival speed, receiver flux and hardware assumptions. Keep the station at 0.4 AU and +90° latitude in the scene. The passive S model has a complete cap. An operating polar jet needs an axial hole, feed corridors and a new cap trace. Removing a 5° cone takes (1−cos 5°)/(1−cos 75°) ≈ 0.51% of mirror area, weighted heavily in axial momentum. Thermal and thrust figures here apply to the unperforated S baseline. Use matched local trips in ten active pairs and two spare returns, zero propulsion energy storage and both-off coasting on feed loss. The 1 ms trip and 0.1 s sensing assumptions belong to the parent fault study. Requalification with receiver mass, feed in transit and a measured post-trip state is essential. The 4.5 × 10⁻¹¹ m/s² request additionally exceeds the parent one-Myr polar retention allowance. [V3 station faults](../../../sim/notes_station_fault.md) · [V3 planetary screen](../../../calcs/out/04_planets.json)

<!-- numerical results -->

## Numerical design point

The rated collector at 0.94 AU weighs 69.77 t wet. Its 10,000 m² gross footprint intercepts 15.405 MW of bare sunlight. At end of life it extracts 1.600 MW DC and emits 0.499 MW from 50 terminals. The complete exterior belt has 89,758,722 rings and 3.7122e+17 slots. Bare gross optical depth is 0.01707, unique count-weighted intercept 1.6390%, and shadow loss 4.00% of isolated aperture. A fully occupied all-collector belt would weigh 2.590e+22 kg before spares.

### Capacity and growth

| Population model | Band AU | Rings | Slots per ring, inner–outer | Geometric depth |
|---|---|---|---|---|
| S belt | 0.82–0.94 | 89,758,722 | 3,853,799,690–4,417,770,367 | 0.01707 |
| Standalone | 0.23–0.3 | 52,359,254 | 1,080,943,817–1,409,926,706 | 0.03321 |
| Standalone | 0.48–0.68 | 149,597,870 | 2,255,882,746–3,195,833,879 | 0.04354 |
| Standalone | 0.8–0.94 | 104,718,509 | 3,759,804,575–4,417,770,366 | 0.02016 |
| Standalone | 1.08–1.3 | 164,557,657 | 5,075,736,176–6,109,682,422 | 0.02318 |
| Standalone | 1.78–2.05 | 201,957,125 | 8,365,565,177–9,634,499,211 | 0.01765 |

Standalone capacity is 12.86% for all five bands and 7.39% for just the old two radial bands with the new pitch and an isotropic distribution. The standalone mass examples use the collector’s wet mass in every band as a unit-mass proxy. The hot inner bands cannot operate this collector as designed. The 10% and 12% rows carry no build date.

| Bare luminosity fraction | Required slot occupancy | Collector equivalents | Wet mass kg |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 1e-06 | 7.26e-06 | 2.642e+13 | 1.843e+18 |
| 0.01 | 0.07297 | 2.655e+17 | 1.853e+22 |
| 0.1 | 0.7652 | 2.785e+18 | 1.943e+23 |
| 0.12 | 0.9284 | 3.379e+18 | 2.357e+23 |
| 0.15 | 1.18 | exceeds slots | — |
| 0.25 | 2.09 | exceeds slots | — |

**Central service history**, years after Mercury seed arrival. User columns are average conditional net kW over the modeled service duty at that year-end stock. The factories’ independent generation and demand are outside delivered beam power. Seed customer hardware has a separate supply boundary.

| Year | Active units | Bare fraction | Collector DC kW | Engine kW | Mercury kW | Moon kW | Compute kW | Earth kW | Factory process + freight demand kW |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 207.8 |
| 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 75.8 |
| 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 75.8 |
| 32 | 1 | 4.024e-20 | 1600 | 0 | 0 | 0 | 8 | 0 | 75.8 |
| 37 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 75.8 |
| 50 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 75.8 |
| 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 75.8 |
| 200 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 75.8 |
| 300 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 75.8 |

| Factory and transfer case | Seed ring AU | First active year, monthly | Peak active at yearly checkpoints | Peak checkpoint fraction |
|---|---|---|---|---|
| optimistic | 0.94 | 14 | 3 | 1.207e-19 |
| central | 0.94 | 31.25 | 1 | 4.024e-20 |
| pessimistic | 0.94 | 94.08 | 1 | 4.024e-20 |
| inclined optimistic | 0.88 | 17.58 | 3 | 1.378e-19 |
| inclined central | 0.88 | 39.5 | 1 | 4.592e-20 |
| inclined pessimistic | 0.88 | 117.7 | 1 | 4.592e-20 |

The current Mercury publication used 69.77 t kits at 0.94 AU. Its first populated integer year was 32. The integrated curves rerun the industrial model with the collector shown above. The nominal and inclined releases require 21.75 and 28.84 km/s. The corresponding power-limited transfer times are 6.98 and 10.23 years before checkout.

### Motion, breakups and operating margin

| Radius AU | Planet bound m/s/yr | All budget terms m/s/yr | Additional single-sided beam m/s/yr | Dark hold thrust N |
|---|---|---|---|---|
| 0.82 | 82.34 | 84.1 | 1.413 | 0.1416 |
| 0.88 | 80.32 | 81.99 | 1.227 | 0.123 |
| 0.94 | 321.5 | 323.1 | 1.075 | 0.1078 |

The 0.88 AU, 8° REBOUND ring accumulated a maximum free radial error of 55,242 km in 731 days. The closest sampled neighbor chord was 199.06 m. Sampled ideal planetary cancellation cost 2.54–7.04 m/s/yr. At the 0.94 AU edge the fixed-slot envelope fits COL’s 400 m/s/yr impulse allocation, subject to instantaneous vector authority, correct force calibration, metrology, illuminated power and usable propellant.

At the grown start-of-life COL mass the edge envelope needs 0.843 N against 1.343 N useful projected thrust. The midpoint uses 7.02 kW equivalent continuous propulsion electricity and 0.303% initial mass per year at the COL exhaust velocity and vector efficiency.

The one-year global Gaussian bound is 10^-124.4 at 1 m coordinate sigma and 10^-12.9 at 2 m. At 5 m it becomes uninformative. The dark-force-only coast from rest reaches the uncommitted positional margin in 84.7 min at the inner edge. Tides, pre-existing velocity error and unavailable braking shorten the available response. One day of uncorrected loss gives an initial-displacement scale of 7.58 km. The mixed-fragment case gives 0.914 hits/fragment-year, reproduction 59.9 after a year, and a residence-time ceiling of 4.02 days for reproduction below one. No recovery method at that rate is qualified.

The paired service node has a separate control ledger. A perfectly reflecting 80 m projected disk at 1.65 times bare solar flux, summed adversely with the collector pressure setpoint, the radial corotation offset and the planetary envelope, requires up to 456 m/s/yr and 17.8 kW of EP. The five-year xenon charge including commissioning and disposal is 2821 kg against 6515 kg usable. This is a scalar illuminated control bound. Attitude slew, vector saturation and blackout recovery remain open.

### Optical momentum and thermal checks

| Belt case | Δ north force N | 1σ statistical N | Total north N | Earth direct / bare | Earth all-spectrum radial / bare | Peak cap bin mean K |
|---|---|---|---|---|---|---|
| reference | 4.254e+15 | 6.891e+13 | 2.864e+17 | 1.352 | 1.423 | 383.7 |
| finer | 4.217e+15 | 9.753e+13 | 2.864e+17 | 1.353 | 1.425 | 384.5 |
| diffuse | 2.977e+15 | 1.007e+14 | 2.851e+17 | 1.345 | 1.425 | 382.1 |
| inward_heat | 4.89e+15 | 9.897e+13 | 2.87e+17 | 1.36 | 1.421 | 383.5 |
| outward_heat | 3.822e+15 | 9.656e+13 | 2.86e+17 | 1.363 | 1.444 | 382.8 |
| service_slots | 4.193e+15 | 9.637e+13 | 2.863e+17 | 1.361 | 1.432 | 382.8 |

Cap-only DS-7 is 2.8215e+17 N and 1.4433 times bare sunlight at Earth. The service case changes northward thrust by **+4.193e+15 N (+1.49%)** under local balanced reradiation. Reassigning *all* scheduled first-hop light to different escaping directions changes the result by at most ±1.95e+12 N for the same emitted energy. The all-radiant Earth row has sampling uncertainty 0.009. Using the v3 control as a variance reduction, the service-belt direct irradiance is 1.341 ± 0.003 times bare (sampling only). Without a cap the full collector screen would transmit 92.1% of direct equatorial sunlight. The direct shade needed with the cap is about 25.4% with the full service geometry, versus 30.7% with the isolated cap. The service-body radial pressure on cap bins changes by +0.94% to +1.17% of cap-only loads. This uses part of the ±2% optical trim assumption. Bin means can hide peak loads.

The signed values refer to radiative recoil. The COL propulsion ledger’s continuous electrical allocation would allow an aggregate scalar exhaust reaction as large as 6.58e+17 N. Under symmetric counter-thrust its mean axial component is zero. A coherent axial exhaust imbalance of 0.64% of that scalar could reverse the small *increment*. Plume return to the Sun, exported spacecraft mass and angular emission patterns require a flight momentum ledger.

| Thermal stress radius AU | Loaded front K | Open-circuit K | TX DC MW | 413 K normal / 447 K open screen |
|---|---|---|---|---|
| 0.82 | 408.7 | 427.6 | 0.7642 | True |
| 0.88 | 393.6 | 412.9 | 1.059 | True |
| 0.94 | 380 | 399.5 | 1.298 | True |

The edge sweep combines 1.65 times bare irradiance with 10% loss of radiating view. The layer ledger additionally applies modeled non-photospheric irradiance as fully absorbed heat per square metre of exposed radiator. Collector BRDF, transient shadows, plume interception and cap pressure with damaged optics remain unverified.

### Active engine port ratings

| Target a m/s² | Lift feed kg/s | Escaping ash kg/s | Gross H return kg/s | Primary jet W | Return jet W | Core reject W | Flow / full-open bound |
|---|---|---|---|---|---|---|---|
| 1e-12 | 1.6e+12 | 3.996e+11 | 1.2e+12 | 4.946e+24 | 7.481e+23 | 1.781e+25 | 259.9 |
| 1e-11 | 1.6e+13 | 3.996e+12 | 1.2e+13 | 4.946e+25 | 7.481e+24 | 1.781e+26 | 2599 |
| 4.5e-11 | 7.198e+13 | 1.798e+13 | 5.399e+13 | 2.226e+26 | 3.366e+25 | 8.016e+26 | 1.17e+04 |

| Acceleration m/s² | Actuator | Lift incident RF / actuator DC W | Lift / L☉ | All steady delivered W | All external-peak delivered W | Installed relay path intercepted / L☉ | Relay-served collector equivalents |
|---|---|---|---|---|---|---|---|
| 1e-12 | RF_central | 3.848e+24 | 0.01005 | 3.848e+24 | 4.036e+24 | 1.691e+05 | 2.633e+24 |
| 1e-12 | RF_high | 8.208e+23 | 0.002144 | 8.208e+23 | 1.008e+24 | 3.608e+04 | 5.616e+23 |
| 1e-12 | EM_25 | 1.732e+24 | 0.004526 | 1.732e+24 | 1.919e+24 | 3.046e+04 | 4.741e+23 |
| 1e-12 | EM_50 | 8.662e+23 | 0.002263 | 8.662e+23 | 1.053e+24 | 1.523e+04 | 2.371e+23 |
| 1e-11 | RF_central | 3.848e+25 | 0.1005 | 3.848e+25 | 4.035e+25 | 1.691e+06 | 2.633e+25 |
| 1e-11 | RF_high | 8.208e+24 | 0.02144 | 8.208e+24 | 1.008e+25 | 3.608e+05 | 5.616e+24 |
| 1e-11 | EM_25 | 1.732e+25 | 0.04526 | 1.732e+25 | 1.919e+25 | 3.046e+05 | 4.741e+24 |
| 1e-11 | EM_50 | 8.662e+24 | 0.02263 | 8.662e+24 | 1.053e+25 | 1.523e+05 | 2.371e+24 |
| 4.5e-11 | RF_central | 1.732e+26 | 0.4524 | 1.732e+26 | 1.816e+26 | 7.612e+06 | 1.185e+26 |
| 4.5e-11 | RF_high | 3.694e+25 | 0.09649 | 3.694e+25 | 4.535e+25 | 1.623e+06 | 2.527e+25 |
| 4.5e-11 | EM_25 | 7.796e+25 | 0.2037 | 7.796e+25 | 8.638e+25 | 1.371e+06 | 2.133e+25 |
| 4.5e-11 | EM_50 | 3.898e+25 | 0.1018 | 3.898e+25 | 4.74e+25 | 6.853e+05 | 1.067e+25 |

The zero-efficiency RF case has no finite solution at all three accelerations. The full-open bound 6.155e+09 kg/s gives 3.847e-15 m/s² in the v3 station at perfect capture. The central RF incident powers require 270.3, 2703, 1.216e+04 entire 1.1-solar-radius shells at the assumed column flux. Even an idealized high-efficiency receiver cannot create that open area.

For a redesigned, independently steerable single-hop emitter with the same per-element export as the filled collector-only belt, the all-to-one upper envelopes are 1.553e+22 W at the station DC bus, 6.211e+21 W of useful target RF via the optical gateway and 6.509e+22 W of incident optical power assuming the same contact and capture. Net sunlight-to-target RF is 0.0678%. These are mutually exclusive allocations. The direct optical case assumes a qualified path to its target. All counts above the available slot count are replacement-power equivalents. The v3 dedicated PV-to-RF 10% chain would require 0.1005, 1.005, 4.524 times L☉ in intercepted sunlight for central RF alone.

One watt per cap segment gives 4.077e+16 W distributed controls and 17.4 cm² PV per segment before storage. S nominal external propulsion demand is zero. A separate 1.0e+19 W active-station hotel has a BEAM optical receiver heat load of 3.191e+19 W and needs 2.794e+18 m² of face at its allowed mean flux. This receiver alone weighs 1.556e+19 kg, exceeding the v3 10¹⁴ kg dry station. Peak legacy 1.4 × 10²⁵ W DC would need 5.868e+25 W incident and reject 4.468e+25 W before reuse/export. Even the lowest RF target’s externally funded return reserve exceeds the full belt’s station DC capacity.

DS-7’s separate 1.064 µm electric-station reference requests 1.538e+20 W incident continuously and 1.544e+20 W peak, with nominal receiver heat 1.003e+20 W. Its 40,000 W/m² face assumption differs from the swarm receiver. The station-worker mass-balanced row gives -1.361e-16 m/s². This request exceeds the scheduled relay field’s total optical delivery. An independently steerable collector-only technology case has enough incident optical power, subject to compatible receivers and available feed.

**Installed relay topology.** With every service node dedicating its net DC to the outward-mounted forwarding terminal, the optimistic upper envelopes are 5.629e+18 W incident optical, 1.343e+18 W station bus or 5.372e+17 W incident RF at the Sun. The last is 5.944e-08 of collected sunlight. These maxima require the receiving infrastructure, clear paths and contact assumptions. The 1e19 W planning hotel load alone exceeds this bus ceiling. Even the optimistic RF column cannot support the requested flows.


<!-- end numerical results -->

## Reproduction

From the swarm directory run the following with the project interpreter. Each script writes only to architecture. Run the orbit and photon experiments before synthesis, then regenerate the tables. The JSON keys give units, boundaries and the SHA-256 hashes of sibling publications used at synthesis. The periodic input files represent other workers’ independently changing revisions.

```bash
../.venv-dyson/bin/python -B architecture/calcs/traffic.py
../.venv-dyson/bin/python -B architecture/calcs/photon_transport.py
../.venv-dyson/bin/python -B architecture/calcs/synthesis.py
../.venv-dyson/bin/python -B architecture/calcs/report.py
```

The numerical constants come from the project’s shared Pint registry. The solar luminosity, radius and mass parameter correspond to the IAU nominal convention. Every panel efficiency, availability, lifetime, error distribution, manufactured mass and industrial rate in this study is a design assumption or a result computed from such assumptions, except where a primary source is explicitly identified. [IAU nominal constants](https://arxiv.org/abs/1510.07674) · [V3 power and mass ledger](../../../calcs/out/02_engine.json) · [Collector](../../collector/out/element.json) · [Beaming](../../beaming/out/beaming.json) · [Mercury](../../mercury/out/mercury.json)
