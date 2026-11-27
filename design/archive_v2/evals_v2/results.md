# Stellar-engine evaluation

135 PASS / 5 FAIL / 7 WARN / 17 KNOWN_LIMIT

| Status | Check | Evidence |
| --- | --- | --- |
| PASS | Input / calcs/out/01_mirrors.json | Loaded snapshot |
| PASS | Input / calcs/out/02_engine.json | Loaded snapshot |
| PASS | Input / calcs/out/03_cases.json | Loaded snapshot |
| PASS | Input / calcs/out/04_planets.json | Loaded snapshot |
| PASS | Input / calcs/out/05_logistics.json | Loaded snapshot |
| PASS | Input / calcs/out/06_energy.json | Loaded snapshot |
| PASS | Input / calcs/out/07_build.json | Loaded snapshot |
| PASS | Input / cad/mirror_cad.json | Loaded snapshot |
| PASS | Input / cad/engine_station_cad.json | Loaded snapshot |
| PASS | Mirrors / lifting orbit and sail acceleration | Within tolerance (2e-07 relative unless specified) |
| PASS | Mirrors / orbit sensitivity 2 g/m² | Within tolerance (2e-07 relative unless specified) |
| PASS | Mirrors / orbit sensitivity 6 g/m² | Within tolerance (2e-07 relative unless specified) |
| PASS | Mirrors / orbit sensitivity 10 g/m² | Within tolerance (2e-07 relative unless specified) |
| PASS | Mirrors / lifting orbit classification | Explicit orbit classification agrees with beta below unity and the circular period |
| PASS | Mirrors / lifting material limit | Within tolerance (2e-07 relative unless specified) |
| PASS | Mirrors / flux, optics and thermal equilibrium | Within tolerance (2e-07 relative unless specified) |
| PASS | Engine / R fusion, hover, solar and heat budgets | Within tolerance (2e-07 relative unless specified) |
| PASS | Engine / R0 fusion, hover, solar and heat budgets | Within tolerance (2e-07 relative unless specified) |
| PASS | Engine / R ideal fusion, hover, solar and heat budgets | Within tolerance (2e-07 relative unless specified) |
| PASS | Engine / R0 ideal fusion, hover, solar and heat budgets | Within tolerance (2e-07 relative unless specified) |
| PASS | Engine / C corrected fusion, hover, solar and heat budgets | Within tolerance (2e-07 relative unless specified) |
| PASS | Engine / lift efficiency 0.1 budgets | Within tolerance (2e-07 relative unless specified) |
| PASS | Engine / lift efficiency 0.5 budgets | Within tolerance (2e-07 relative unless specified) |
| PASS | Engine / lift efficiency 1.0 budgets | Within tolerance (2e-07 relative unless specified) |
| PASS | Engine / shared inputs and published ceiling | Within tolerance (2e-07 relative unless specified) |
| PASS | Cases / S aperture, mass and thrust | Within tolerance (2e-07 relative unless specified) |
| PASS | Cases / S fuel and kinematics | Within tolerance (2e-07 relative unless specified) |
| PASS | Cases / R aperture, mass and thrust | Within tolerance (2e-07 relative unless specified) |
| PASS | Cases / R fuel and kinematics | Within tolerance (2e-07 relative unless specified) |
| PASS | Cases / R0 aperture, mass and thrust | Within tolerance (2e-07 relative unless specified) |
| PASS | Cases / R0 fuel and kinematics | Within tolerance (2e-07 relative unless specified) |
| PASS | Cases / C aperture, mass and thrust | Within tolerance (2e-07 relative unless specified) |
| PASS | Cases / C fuel and kinematics | Within tolerance (2e-07 relative unless specified) |
| PASS | Cases / C_corrected aperture, mass and thrust | Within tolerance (2e-07 relative unless specified) |
| PASS | Cases / C_corrected fuel and kinematics | Within tolerance (2e-07 relative unless specified) |
| PASS | Cases / R ideal aperture, mass and thrust | Within tolerance (2e-07 relative unless specified) |
| PASS | Cases / R ideal fuel and kinematics | Within tolerance (2e-07 relative unless specified) |
| PASS | Cases / R0 ideal aperture, mass and thrust | Within tolerance (2e-07 relative unless specified) |
| PASS | Cases / R0 ideal fuel and kinematics | Within tolerance (2e-07 relative unless specified) |
| PASS | Cases / model and passive comparisons | Within tolerance (2e-07 relative unless specified) |
| PASS | Planets / illumination and gravity | Within tolerance (2e-07 relative unless specified) |
| PASS | Planets / Earth eccentricity and direction constraint | Within tolerance (2e-07 relative unless specified) |
| PASS | Planets / required retention and outer Oort loss | R retains sampled required orbits through 50 AU; first tested loss at 5000 AU |
| PASS | Logistics / Moon escape and launch energy | Within tolerance (2e-07 relative unless specified) |
| PASS | Logistics / Mercury escape and launch energy | Within tolerance (2e-07 relative unless specified) |
| PASS | Logistics / Earth–Mercury Hohmann and sail | Within tolerance (2e-07 relative unless specified) |
| PASS | Logistics / Mercury–swarm Hohmann and sail | Within tolerance (2e-07 relative unless specified) |
| PASS | Logistics / Starship landed flights | Starship landed payload counts use the modeled refilled payload allowance |
| PASS | Payback / reflected lifetime balance | Within tolerance (2e-07 relative unless specified) |
| PASS | Payback / hotspot lifetime balance | Within tolerance (2e-07 relative unless specified) |
| PASS | Payback / factory lifetime balance | Within tolerance (2e-07 relative unless specified) |
| PASS | Payback / manufacturing and launch inputs | Build inputs reconcile with params.yaml and Mercury launch energy |
| PASS | Build / doubling time labeled speculative | Within tolerance (2e-07 relative unless specified) |
| PASS | Build / baseline mass-ratio schedule | Within tolerance (2e-07 relative unless specified) |
| PASS | Build / 1 yr mass-ratio schedule | Within tolerance (2e-07 relative unless specified) |
| PASS | Build / 2 yr mass-ratio schedule | Within tolerance (2e-07 relative unless specified) |
| PASS | Build / 5 yr mass-ratio schedule | Within tolerance (2e-07 relative unless specified) |
| PASS | Build / configured sensitivity coverage | Build schedule coverage matches the configured sensitivities |
| PASS | Units / mirrors | Parsed 46 tagged quantities. CAD numeric fields carry units in their keys |
| PASS | Units / engine | Parsed 256 tagged quantities. CAD numeric fields carry units in their keys |
| PASS | Units / cases | Parsed 185 tagged quantities. CAD numeric fields carry units in their keys |
| PASS | Units / planets | Parsed 362 tagged quantities. CAD numeric fields carry units in their keys |
| PASS | Units / logistics | Parsed 30 tagged quantities. CAD numeric fields carry units in their keys |
| PASS | Units / energy | Parsed 25 tagged quantities. CAD numeric fields carry units in their keys |
| PASS | Units / build | Parsed 308 tagged quantities. CAD numeric fields carry units in their keys |
| PASS | Units / mirror_cad | Parsed 0 tagged quantities. CAD numeric fields carry units in their keys |
| PASS | Units / station_cad | Parsed 0 tagged quantities. CAD numeric fields carry units in their keys |
| PASS | Interface / lifting_mirror.radius_AU | Within tolerance (2e-07 relative unless specified) |
| PASS | Interface / lifting_mirror.areal_density_g_m2 | Within tolerance (2e-07 relative unless specified) |
| PASS | Interface / lifting_mirror.side_m | Within tolerance (2e-07 relative unless specified) |
| PASS | Interface / lifting_mirror.electronics_W | Within tolerance (2e-07 relative unless specified) |
| PASS | Interface / engine.radius_AU | Within tolerance (2e-07 relative unless specified) |
| PASS | Interface / engine.realistic_capture | Within tolerance (2e-07 relative unless specified) |
| PASS | Interface / engine.radiator_K | Within tolerance (2e-07 relative unless specified) |
| PASS | Interface / engine.radiator_emissivity | Within tolerance (2e-07 relative unless specified) |
| PASS | Interface / engine.radiator_faces | Within tolerance (2e-07 relative unless specified) |
| PASS | Interface / industry.seed_kg | Within tolerance (2e-07 relative unless specified) |
| PASS | Interface / industry.lunar_payload_kg | Within tolerance (2e-07 relative unless specified) |
| PASS | Interface / industry.specific_throughput_per_yr | Within tolerance (2e-07 relative unless specified) |
| PASS | Interface / industry.factory_mass_closure | Within tolerance (2e-07 relative unless specified) |
| PASS | Interface / CAD dimensions and shared physics | Within tolerance (2e-07 relative unless specified) |
| PASS | Interface / baseline literals calcs/01_mirrors.py | No candidate hard-coded baseline literals found |
| PASS | Interface / baseline literals calcs/02_engine.py | No candidate hard-coded baseline literals found |
| PASS | Interface / baseline literals calcs/03_cases.py | No candidate hard-coded baseline literals found |
| PASS | Interface / baseline literals calcs/04_planets.py | No candidate hard-coded baseline literals found |
| PASS | Interface / baseline literals calcs/05_logistics.py | No candidate hard-coded baseline literals found |
| PASS | Interface / baseline literals calcs/06_energy.py | No candidate hard-coded baseline literals found |
| PASS | Interface / baseline literals calcs/07_build.py | No candidate hard-coded baseline literals found |
| PASS | Interface / baseline literals calcs/common.py | No candidate hard-coded baseline literals found |
| PASS | Interface / baseline literals calcs/run_all.py | No candidate hard-coded baseline literals found |
| PASS | Interface / baseline literals cad/cad_common.py | No candidate hard-coded baseline literals found |
| PASS | Interface / baseline literals cad/engine_station.py | No candidate hard-coded baseline literals found |
| PASS | Interface / baseline literals cad/mirror.py | No candidate hard-coded baseline literals found |
| PASS | Literature / solar_luminosity | 3.828e+26 W against [3.82799e+26, 3.82801e+26]. IAU nominal luminosity. https://arxiv.org/abs/1605.09788 |
| PASS | Literature / solar_mass | 1.98841e+30 kg against [1.988e+30, 1.989e+30]. NASA mass comparator for GM/G. https://nssdc.gsfc.nasa.gov/planetary/factsheet/sunfact.html |
| PASS | Literature / solar_radius | 6.957e+08 m against [6.95699e+08, 6.95701e+08]. IAU nominal solar photospheric radius. https://arxiv.org/abs/1605.09788 |
| PASS | Literature / solar_gm | 1.327124e+20 m^3/s^2 against [1.32712e+20, 1.32712e+20]. IAU nominal solar mass parameter. https://arxiv.org/abs/1605.09788 |
| PASS | Literature / solar_escape | 617.6747 km/s against [617.6, 617.8]. 617.7 km/s derived from nominal GM and R. https://arxiv.org/abs/1605.09788 |
| PASS | Literature / caplan_passive | 4.281087e-13 m/s^2 against [3.2e-13, 5e-13]. Caplan Eq. 2 order-of-magnitude claim, about 4e-13. https://archive.org/details/42308 |
| PASS | Literature / caplan_max_acceleration | 1.2102e-09 m/s^2 against [8e-10, 1.25e-09]. Caplan Eq. 7 all-stream ideal bound, about 1e-9. https://archive.org/details/42308 |
| PASS | Literature / caplan_max_lift | 2.006699e+18 g/s against [3.33e+17, 3e+18]. Caplan reports order 1e18 g/s. Factor-three band allows the explicit L/(GM/R) estimate. https://archive.org/details/42308 |
| PASS | Literature / caplan_return_speed | Reference context only. Quoted H-return speed as a fraction of c, used as a negative control. https://archive.org/details/42308 |
| PASS | Literature / shkadov_quoted | Reference context only. Historical quote in Badescu and Cathcart after Eq. 34. The original sin² formula cannot reproduce it with nominal solar inputs. https://www.dynamical-systems.org/zwicky/stellarengines.pdf |
| PASS | Literature / statite_loading | 1.531298 g/m^2 against [1.52, 1.55]. About 1.53 g/m² for a perfect isolated reflector, derived from Eq. 1. https://archive.org/details/42308 |
| PASS | Literature / mercury_escape | 4.25 km/s against [4.24, 4.26]. 4.25 from GM and mean radius. NASA fact sheet rounds directly to 4.3. https://nssdc.gsfc.nasa.gov/planetary/factsheet/mercuryfact.html |
| PASS | Literature / moon_escape | 2.38 km/s against [2.37, 2.39]. 2.38 km/s at the lunar surface. https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html |
| PASS | Literature / moon_mean_radius | Reference context only. Mean radius for independent lunar escape recomputation. https://nssdc.gsfc.nasa.gov/planetary/factsheet/moonfact.html |
| PASS | Literature / starship_payload | 100 metric_ton against [100, 100]. SpaceX advertises up to 100 metric tonnes landed on the Moon with orbital refilling. This is an advertised maximum with delivered performance unverified. https://new.spacex.com/humanspaceflight/moon |
| PASS | Literature / triple_alpha | 7.274748 MeV against [7.274, 7.276]. 7.275 MeV from the tabulated neutral He-4 and C-12 atomic mass difference. https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ascii=html |
| PASS | Literature / solar_wind | Reference context only. Rounded natural solar wind scale from solar-cycle estimates. Used only to compare against induced gross lift. https://arxiv.org/abs/2002.10460 |
| WARN | Literature / helium_fraction | 0.25 dimensionless against [0.2369, 0.2477]. Asplund et al. preferred photospheric Y = 0.2423 ± 0.0054 and protosolar Y = 0.2725. The alternative diffusion correction gives 0.2550. The 0.25 design feed is a composition scenario, with metals assigned to the return stream. https://arxiv.org/abs/2105.01661 |
| PASS | Literature / speedup_fallback | 2.302345e-11 m/s^2 against [2.25e-11, 2.35e-11]. Read-only speed-up corrected baseline 2.30e-11 with ideal lift and delivery. ../research/speedup/SPEEDUP.md |
| PASS | Literature / speedup_fastest_plausible | 1.180984e-10 m/s^2 against [1.15e-10, 1.21e-10]. Read-only speed-up He nozzle tier 1.18e-10 with ideal lift and delivery. ../research/speedup/SPEEDUP.md |
| WARN | Literature / historical Shkadov and natural wind context | Quoted Shkadov acceleration 6.5e-13 m / s ** 2 exceeds the original formula's maximum 1.605e-13 m / s ** 2. Case R demands 3.84e+04 times the upper natural-wind reference rate |
| KNOWN_LIMIT | Model limit / solar lifting | UNVERIFIED. The binding-energy budget omits plasma hydrodynamics, radiative losses and induced mass-flow response. Retirement criterion: Validate a coupled heating and outflow model against solar observations or experiments and demonstrate the assumed delivered-to-lift efficiency. |
| KNOWN_LIMIT | Model limit / magnetic collection and return | UNVERIFIED. The collector, separator and return beam assume stationary feed and complete momentum transfer with no quantified plasma or beam losses. Retirement criterion: Close a coupled electromagnetic and plasma momentum budget including capture, residual feed momentum, beam spreading and return impact. |
| KNOWN_LIMIT | Model limit / fusion and heat rejection | UNVERIFIED. Triple-alpha Q is a reaction energy. Ignition, confinement, throughput, directed jet conversion and full radiator layout remain open. Retirement criterion: Demonstrate a validated ignition, conversion and heat-transport model with a massed radiator design and sufficient view factor. |
| KNOWN_LIMIT | Model limit / statite optics and control | UNVERIFIED. The recycled-light cap closes a radial, point-source force and heat screen. Finite-disk reflection, thermal exchange, lateral control and formation dynamics remain open. Retirement criterion: Show simultaneous cap thrust, segment force balance and thermal stability in a finite-Sun optical and dynamics model. |
| KNOWN_LIMIT | Model limit / stellar and Galactic evolution | UNVERIFIED. Equilibrium mass scalings and a secular Earth screen omit accessible helium, luminosity and irradiance evolution, planetary coupling and the Galactic potential. Retirement criterion: Integrate evolving luminosity, accessible helium, thrust direction and planetary dynamics in an explicit Galactic potential. |
| KNOWN_LIMIT | Model limit / factory replication and imports | UNVERIFIED. The supply and checkout sensitivity still uses fixed replication rates, local closure, mirror-rate station mass equivalents and independent replication capacity. Retirement criterion: Demonstrate representative closed material and energy flows, replication schedules and quantified import capacity. |
| KNOWN_LIMIT | Model limit / industrial scale and seed delivery | UNVERIFIED. Lunar landed payload is a target. Per-kg energy return leaves startup and peak receiver power, heat disposal, launch rate and supply logistics open. Retirement criterion: Demonstrate the cargo architecture and close the scalable plant, transport, replacement and thermal budgets together. |
| KNOWN_LIMIT | Model limit / published all-stream bound | Case C is an independent fixed-speed all-stream comparator normalized to Caplan’s lift scale. It has no closed station momentum, plasma or energy budget. Retirement criterion: Supply an independently closed engine with a defensible all-stream momentum and energy architecture at that thrust. |
| KNOWN_LIMIT | Model limit / distributed heat rejection | UNVERIFIED. Radiator mass is independently supported. The attached-radiator R version has no operating point at the stated assumptions even at zero primary momentum. Heat transport, support and view factors remain open. Retirement criterion: Demonstrate a coupled heat-transport, optical and orbital layout with sufficient unobstructed radiating area. |
| KNOWN_LIMIT | Model limit / earth eccentricity | The fixed-axis Stark screen assumes adiabatic mass loss. The one-mode g3 envelope is an illustrative precession sensitivity. Retirement criterion: Validate directional burn envelopes against converged planetary integrations with multi-mode apsidal and nodal evolution. |
| KNOWN_LIMIT | Model limit / lifting mirror flight configuration | The all-film mass allowance leaves no support or control mass. Finite solar disk, figure errors and aging can reduce hotspot flux. Retirement criterion: Qualify a massed flight laminate and deployment and trace the aged mirror figure and pointing errors to delivered hotspot flux. |
| KNOWN_LIMIT | Model limit / beam and shutdown dynamics | The hover solve assumes complete return-beam interception, ignores stream and deposition transients and uses a response-time target. Retirement criterion: Validate transient force, energy and momentum closure across the Sun, station and streams with beam pointing, solar deposition, feed loss, restart and safe shutdown. |
| KNOWN_LIMIT | Model limit / planetary illumination | A geometric corridor screens direct shading. Inclined orbits, glints, radiator infrared and plume exposure remain open. Retirement criterion: Run a joint time-resolved exposure model against peak and integrated per-planet limits. |
| KNOWN_LIMIT | Model limit / outer system retention | Circular perpendicular test particles screen binding. Real populations span orbital elements and face Galactic tides and stellar encounters. Retirement criterion: Compare forced and unforced ensembles with tides, encounters, planetary perturbations and multiple thrust histories. |
| KNOWN_LIMIT | Model limit / transfer handoff and pilot | Circular reference legs omit the surface-to-sail handoff and provide no local trajectory, launch-load qualification or landed pilot manifest. Retirement criterion: Close end-to-end Mercury and lunar trajectories and traffic, then demonstrate a separately manifested regolith-simulant and mirror-deployment pilot. |
| KNOWN_LIMIT | Model limit / R0 conversion and ash ledger | Solar return uses unit conversion to jet kinetic power, and the fallback exhaust solver uses helium-feed rest mass for partially burned exhaust. Retirement criterion: Model solar return conversion and fit measured performance. Close a common relativistic rest-mass and energy ledger with ash, unburned feed, radiation and shutdown. |
| KNOWN_LIMIT | Model limit / physics sim screening | Screening fidelity uses flat facets, fixed solar mass, one planetary epoch and a lift model without MHD. Retirement criterion: Validate flight-like mirror figures and pointing, quantify lift with radiation MHD, and converge the trajectory envelopes across multiple initial epochs with evolving solar mass. |
| PASS | Rubric / notes/01_mirrors.md | All seven evidence signals present |
| PASS | Rubric / notes/02_engine.md | All seven evidence signals present |
| PASS | Rubric / notes/03_cases.md | All seven evidence signals present |
| PASS | Rubric / notes/04_planets.md | All seven evidence signals present |
| PASS | Rubric / notes/05_logistics.md | All seven evidence signals present |
| PASS | Rubric / notes/06_energy.md | All seven evidence signals present |
| PASS | Rubric / notes/07_build.md | All seven evidence signals present |
| PASS | Rubric / notes/cad.md | All seven evidence signals present |
| PASS | Rubric / DESIGN.md / 01 · Mirrors and statites | All seven evidence signals present |
| PASS | Rubric / DESIGN.md / 02 · Active engine and hover | All seven evidence signals present |
| PASS | Rubric / DESIGN.md / 03 · Thrust and trajectories | All seven evidence signals present |
| PASS | Rubric / DESIGN.md / 04 · Planet illumination and orbital response | All seven evidence signals present |
| PASS | Rubric / DESIGN.md / 05 · Staged industry and logistics | All seven evidence signals present |
| PASS | Rubric / DESIGN.md / 06 · Energy balance | All seven evidence signals present |
| PASS | Rubric / DESIGN.md / 07 · Factory growth and replacement | All seven evidence signals present |
| PASS | CAD / saved mirror | STEP and render present. STL has 996 watertight triangles with consistent winding |
| PASS | CAD / saved engine_station | STEP and render present. STL has 2278 watertight triangles with consistent winding |
| PASS | CAD / rebuilt mirror | STEP and render present. STL has 996 watertight triangles with consistent winding |
| PASS | CAD / rebuilt engine_station | STEP and render present. STL has 2278 watertight triangles with consistent winding |
| PASS | Reproducibility / clean run_all.py | Clean run_all.py reproduced 7 calculation JSONs and both CAD JSONs |
| WARN | Sim / light delivery vs optics assumption | Design optics product 0.765, 2.928e+25 W delivered to the Sun. Ray trace: broad radial return puts 0.958× design watts anywhere on the Sun; patch-aimed flat facets 0.577× (the rest misses the limb or is shadowed). Delivery onto the Sun is roughly as assumed only if the light is spread over a hemisphere. |
| FAIL | Sim / hotspot concentration (radiance bound) | Passive optics using sunlight cannot add more than 7.87e+07 W/m² (radiance/etendue bound), so full Case R power needs a cap of at least 0.48 R_sun; a 0.1 R_sun hotspot would need 24.4× the bound. Flat-facet ray trace puts 0.00363× design watts into a 0.1 R_sun patch. The design's concentrated hotspot is not achievable. |
| FAIL | Sim / lift efficiency | Quiet-Sun-prescription thermal lift efficiency up to 5.9e-06 (1.18e-05× the 0.5 assumed); even 100% deposition at quiet-Sun base densities gives at most 0.00241. Reaching 0.5 needs &gt;50% deposition and a base density 1.69e+03× quiet Sun. Screening model, not radiation-MHD. |
| PASS | Sim / mirror orbit | Beta 0.2424555214 and period 106.16573 d. Sim/design ratios 1.000000000 and 1.000000000. |
| WARN | Sim / swarm close-approach rate | 378 close passes per mirror-year within 1.414 km (378× the rate threshold). |
| FAIL | Sim / station hover under jet-power cap | R: balanced solar acceleration sim/design 1.000000000; with return-jet power capped at the nominal (throttle margin 1.00×) a 1 h return outage hits the Sun after 6 min and a 10 s outage after 1.83 h; lateral offset recovers in 11.5 d. R0: balanced solar acceleration sim/design 1.000000000; with return-jet power capped at the nominal (throttle margin 1.00×) a 1 h return outage hits the Sun after 13 min and a 10 s outage after 8.25 h; lateral offset recovers in 11.5 d. The dry station has no control margin: it needs spare return-jet power. |
| WARN | Sim / station operating points (radiators, feed) | Attached radiators: no operating point (needs 2.82× available jet power); radiators must be separately supported. Thermal-lift feed from S1/S5 is 0.42× the minimum needed just to hold up the dry station. |
| WARN | Sim / Earth eccentricity N-body vs analytic screen | Peak scalar \|Δe\| 0.000249919 (0.025× the 0.01 limit). Sim/screen 5.81× against 4.30028e-05. The screen underestimates the response. |
| PASS | Sim / all-planet eccentricity, R polar 1 Myr step | Secular Neptune max \|Δe_vec\| 0.00815316 (0.8153× the 0.01 limit). Full 1 Myr N-body Neptune 0.00791271 (0.7913× limit, 0.9705× secular). |
| FAIL | Sim / all-planet eccentricity, R polar accelerate+brake 1 Myr | Secular Neptune max \|Δe_vec\| 0.0104772 (1.048× the 0.01 limit). |
| FAIL | Sim / all-planet eccentricity, R toward Alpha Cen | Secular Neptune max \|Δe_vec\| 0.202865 (20.29× the 0.01 limit). The design's primary thrust direction is polar. The Alpha Cen trip exceeds the orbital limit. |
| WARN | Sim / Oort shower consequence | Case R polar model consequence for 3 Myr thrust plus 2 Myr coast. 76.00% operationally unbound and 4,600× tide-only passages inside 1 AU. Acceleration is 2,259× the 2e-14 m/s² threshold. |
| PASS | Sim / analytic validation suite | 64 passed in 52.13s |
