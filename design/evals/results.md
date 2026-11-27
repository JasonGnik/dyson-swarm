# Stellar-engine v3 evaluation

87 PASS / 0 FAIL / 8 WARN / 18 KNOWN_LIMIT

| Status | Check | Evidence |
| --- | --- | --- |
| PASS | Input / calcs/out/01_mirrors.json | Loaded snapshot. |
| PASS | Input / calcs/out/02_engine.json | Loaded snapshot. |
| PASS | Input / calcs/out/03_cases.json | Loaded snapshot. |
| PASS | Input / calcs/out/04_planets.json | Loaded snapshot. |
| PASS | Input / calcs/out/05_logistics.json | Loaded snapshot. |
| PASS | Input / calcs/out/06_energy.json | Loaded snapshot. |
| PASS | Input / calcs/out/07_build.json | Loaded snapshot. |
| PASS | Input / sim/out/mission_profile.json | Loaded snapshot. |
| PASS | Input / sim/out/statite_cap_v3.json | Loaded snapshot. |
| PASS | Input / sim/out/station_fault.json | Loaded snapshot. |
| PASS | Input / sim/out/traffic_lanes.json | Loaded snapshot. |
| PASS | Input / sim/out/light_delivery.json | Loaded snapshot. |
| PASS | Input / sim/out/hotspot_lift.json | Loaded snapshot. |
| PASS | Input / sim/out/mirror_dynamics.json | Loaded snapshot. |
| PASS | Input / v3/out/lift_compare.json | Loaded snapshot. |
| PASS | Input / engine/station/out/station_mass_budget.json | Loaded snapshot. |
| PASS | November review / Film retirement grid | Reconstructed first stock, finished turnover and virgin ore for 12 recovery/life combinations. [film_life.json](../engine/film_life/out/film_life.json) |
| PASS | November review / Energy, mass, force and Earth heat | Four polar/mission and age combinations close escaping light, ring mass, thrust/solar mass, lateral force and direct-disk plus infrared balances. [cap_v5.json](../engine/cap_v5/out/cap_v5.json) |
| PASS | November review / Mission time and units | Separate narrow-rim acceleration gives the recorded fixed-distance push/brake clocks. [cap_v5.json](../engine/cap_v5/out/cap_v5.json) |
| PASS | November review / Service accounting | Retirement, resurfacing, carriage processing, ore losses and four-tile borne load cross-foot. [cap_v5.json](../engine/cap_v5/out/cap_v5.json) |
| PASS | November review / Selection and flight status | Selected model is conditional. Flight qualification remains open. [cap_v5.json](../engine/cap_v5/out/cap_v5.json) |
| PASS | November review / Material data provenance | FILM identifies the wind, spectrum, exposure and erosion datasets. [film_life.json](../engine/film_life/out/film_life.json) |
| KNOWN_LIMIT | November review / aged optical surface qualification | The material exposure and collection tests needed for fifty-year structures and usable surface recovery remain outstanding. [film_life.json](../engine/film_life/out/film_life.json) |
| PASS | Statite / independent geometry, thrust, acceleration and temperature | 3.8653e+17 N at 0.688 AU, peak 357.67 K, area-weighted film 1.9342 g / m ** 2 over 64 rings. |
| WARN | Statite / flight hover loading | Graded film provides static radial balance at 1.832–2.041 g/m². Dynamic trim and flight control remain unverified. |
| WARN | Earth / brightening and L1 shade sizing | Independently integrated IR 0.032104 bare Suns. Design gain 1.194 requires 18.968% blocking, 4.953e+13 m ** 2 and 2.08e+11 kg. Integrated net 0.99999988 at the saved shade area, within ±0.10%. Area extrapolation, spectral and climate equivalence remain UNVERIFIED. |
| PASS | Statite / constrained slope trade | Separate 32-ring Sobol runs reproduce the four candidate scores and the selected feasible maximum. |
| KNOWN_LIMIT | Statite / commissioning support | BLOCKING OPEN: static support assumes the dry ceiling includes film, structure, vanes and controls. Hardware mass, ballast transfer, force transients and unloading after loss of recycled light are UNVERIFIED. |
| PASS | Build / ten-Myr virgin ore budget | Conditional on the UNVERIFIED 99.9% recovery, cap stock plus 10 Myr replacements consume 0.505 Mercury masses against a budget of one. |
| PASS | Engine / RF energy and supply bounds | At the saved r3 RF power, the ideal ceiling is 0 N. |
| KNOWN_LIMIT | Engine / RF deposition geometry | Saved relay experiment gives 0 kW / m ** 2 peak versus 146.8 kW / m ** 2 required. Open-column supply is unqualified. |
| PASS | Cases / C ideal comparator | Ideal work bound 2.007e+15 kg / s and fuel cutoff 3.744 Ma. |
| PASS | Planets / continuous step and ramp 30% margin caps | 1 Myr S uses 0.513% of 3.788e-11 m / s ** 2. 10 Myr S uses 0.563% of 3.456e-11 m / s ** 2. 100 Myr S uses 1.114% of 1.746e-11 m / s ** 2. Recommended ramp also clears the 30% margin. |
| PASS | Planets / Alpha Cen clock and orbital screen | benchmark 54.29 Ma at 30.911% of orbital limit. present_distance 54.13 Ma at 30.895% of orbital limit. Fixed-direction push and brake relative to an unforced Sun. |
| PASS | Planets / retention and Oort reference | Required 50 AU lies inside the 43665 au closed lobe. |
| PASS | Logistics / launch, mass and transfer | Mass, two-leg transfer, driver and seed launch ledgers close. Finished cap and shade total 7.886e+19 kg. |
| PASS | Energy / production, replacement and payback | Cap production uses 7.988e+27 J. At 50 a replacement needs 5.062e+18 W. |
| PASS | Build / factory growth and replacement schedule | Unconstrained factory growth and rolling replacement schedules agree. |
| PASS | Rubric / DESIGN.md case naming | Design narrative identifies the v3 statite and RF cases. |
| WARN | CAD / concept exports and renders | Legacy STEP exports exist. V3 hardware alignment is under separate CAD review. |
| PASS | Reproducibility / clean run_all.py with current DS-10 inputs | Clean run reproduced all eight calculation JSONs at r3. |
| PASS | Reproducibility / saved calculation at its recorded relay revision | Clean run reproduced all eight calculation JSONs at r3. |
| PASS | Build / tight ore commissioning feasibility | Conditional on meeting the unverified 50-yr durability requirement, the tight ore floor is 26.3 yr and commissioning takes 92.86 yr. |
| PASS | Build / relaxed ore commissioning feasibility | Conditional on meeting the unverified 50-yr durability requirement, the relaxed ore floor is 8.8 yr and commissioning takes 77.99 yr. |
| PASS | Units / mirrors | Quantity records parse. Independent equations check dimensions of audited fields. |
| PASS | Units / engine | Quantity records parse. Independent equations check dimensions of audited fields. |
| PASS | Units / cases | Quantity records parse. Independent equations check dimensions of audited fields. |
| PASS | Units / planets | Quantity records parse. Independent equations check dimensions of audited fields. |
| PASS | Units / logistics | Quantity records parse. Independent equations check dimensions of audited fields. |
| PASS | Units / energy | Quantity records parse. Independent equations check dimensions of audited fields. |
| PASS | Units / build | Quantity records parse. Independent equations check dimensions of audited fields. |
| PASS | Interface / mirrors.statite.thrust | Identical source and downstream records. |
| PASS | Interface / mirrors.statite.radius | Identical source and downstream records. |
| PASS | Interface / mirrors.statite.mass | Identical source and downstream records. |
| PASS | Interface / mirrors.earth_sunshade.mass | Identical source and downstream records. |
| PASS | Interface / engine.energy_limited | Identical source and downstream records. |
| PASS | Interface / engine.supply_limited | Identical source and downstream records. |
| PASS | Interface / engine.published_ceiling.thrust | Identical source and downstream records. |
| PASS | Interface / cases.cases.S.polar_screen | Identical source and downstream records. |
| PASS | Literature / angel_blocking | 0.018 dimensionless within source bounds. Angel baseline attenuation. https://doi.org/10.1073/pnas.0608163103 |
| PASS | Literature / angel_area | 4.7e+12 m^2 within source bounds. Baseline total screen area at reported precision. https://doi.org/10.1073/pnas.0608163103 |
| PASS | Literature / angel_distance | 1.85e+09 m within source bounds. Baseline distance from Earth at reported precision. https://doi.org/10.1073/pnas.0608163103 |
| PASS | Literature / angel_flyer | 4.2 g/m^2 within source bounds. Complete flyer loading at reported precision. https://doi.org/10.1073/pnas.0608163103 |
| PASS | Literature / angel_flyer_diameter | 0.6 m within source bounds. Specific optical screen example. https://doi.org/10.1073/pnas.0608163103 |
| PASS | Literature / badescu_cathcart | Source context. Eq. 34 gives the ideal cap force proportional to one minus cosine of rim angle. The v3 rim trade borrows the shape and normalizes it to the local ray-traced thrust. https://www.dynamical-systems.org/zwicky/stellarengines.pdf |
| PASS | Literature / earth_radius | 6.37101e+06 m within source bounds. JPL mean Earth radius and reported uncertainty. https://ssd.jpl.nasa.gov/planets/phys_par.html |
| PASS | Literature / alpha_cen_distance | 1.3319 parsec within source bounds. Akeson et al. present-distance parallax estimate and reported uncertainty. https://arxiv.org/pdf/2104.10086 |
| PASS | Literature / jpl_pv | 2.253 kg/m^2 within source bounds. Table 3-3 flexible roll-out array. Areal power divided by specific power gives the mass benchmark. https://science.nasa.gov/wp-content/uploads/2023/09/Solar_Power_Tech_Report_FINAL.pdf |
| PASS | Literature / parker | Source context. Transonic solar wind theory. https://svs.gsfc.nasa.gov/vis/a010000/a013000/a013008/PDF_of_Parkers_1958_paper_on_solar_winds.pdf |
| PASS | Literature / cranmer_saar | Source context. Open corona mass loss and conductive losses. https://arxiv.org/html/1108.4369 |
| PASS | Literature / hahn_savin | Source context. Measured Alfvén-wave dissipation in a polar coronal hole. https://arxiv.org/abs/1302.5403 |
| PASS | Literature / fleishman | Source context. Free-free and gyroresonance radio transfer. The v3 engineered deposition efficiency remains a screening estimate. https://arxiv.org/html/2104.07655 |
| WARN | Literature / caplan_comparator | UNVERIFIED. Caplan §3.1 gives a characteristic thermal speed. The project assumes directed conversion and an all-stream normalization. https://www.sciencedirect.com/science/article/pii/S0094576519312457 |
| PASS | Literature / iau_luminosity | 3.828e+26 W within source bounds. IAU nominal solar luminosity, Table 1. https://arxiv.org/html/1605.09788 |
| PASS | Literature / iau_radius | 6.957e+08 m within source bounds. IAU nominal solar radius, Table 1. https://arxiv.org/html/1605.09788 |
| PASS | Literature / iau_gm | 1.32712e+20 m^3/s^2 within source bounds. IAU nominal solar mass parameter, Table 1. https://arxiv.org/html/1605.09788 |
| PASS | Literature / mercury_escape | 4.25 km/s within source bounds. JPL Mercury escape speed at reported precision. https://ssd.jpl.nasa.gov/planets/phys_par.html |
| KNOWN_LIMIT | Model limit / RF station fault transfer | The modular fault screen uses v2 R and R0 operating points. Closure criterion. Qualify the RF operating points with interlock, common-loss, inlet and reserve models. |
| KNOWN_LIMIT | Model limit / Distributed heat export | The historical station ledger assumes full heat export to independently supported radiators. The photon-only mission assigns zero station power. Closure criterion. Close transport and radiator support power, mass and reliability budgets. |
| KNOWN_LIMIT | Model limit / Alpha Cen trajectory | The fixed-direction clock omits target motion, Galactic dynamics and cap reversal. Closure criterion. Solve the moving-target trajectory with a qualified reversal schedule. |
| KNOWN_LIMIT | Model limit / Production and logistics | Processing, recovery and replication are scenario assumptions. Polar placement and shade production energy remain open. Closure criterion. Close industrial throughput, availability and placement with measured or qualified mass and energy inputs. |
| KNOWN_LIMIT | Model limit / film durability 50 yr unverified | Commissioning assumes the graded film provides 50 years of service at the operating radius. Closure criterion. Qualify the film and its optical and mechanical performance over the required exposure. |
| KNOWN_LIMIT | Sim / retired R delivery | Retired case R. Broad return delivers 0.958× design power to the Sun. Flat-facet patch aiming delivers 0.577× anywhere on the Sun. |
| KNOWN_LIMIT | Sim / retired R concentration | Retired case R. Passive added flux ceiling 7.867e+07 W/m². The compact spot would require 24.4× that ceiling. |
| KNOWN_LIMIT | Sim / retired R lift | Retired case R. Photospheric lift efficiency 3.12e-08 to 5.9e-06 versus 0.5 assumed. |
| PASS | Sim / primary S has no lift dependency | S thrust comes from photon momentum. Gross lift and mass loss are both zero. |
| PASS | Sim / archived lifting mirror orbit | Retired mirror model cross-check agrees with archived SRP beta 0.24246. |
| PASS | Sim / archived modular station credible faults | R 11/11 survived. R0 11/11 survived. Screened at 1 ms trip latency and 20% return reserve. |
| PASS | Sim / organised traffic lanes | Zero nominal crossings. Worst tile bound 10^-26.751 per element-year versus &lt;0.001. Random control 378. |
| PASS | Sim / statite return, thrust and re-trace | Closed-cap trace returns 55.334%. Opening the 5° experimental hole costs 1.077% of thrust. |
| WARN | Sim / N-body S polar comparison | 3,000,000 yr. Neptune N-body/secular 0.9663×, max ratio deviation 777.863%, Earth \|Δe\| 1.452e-06. The comparison misses the orbital reserve or the v2 agreement benchmark. |
| WARN | Sim / S outer-cloud consequence | Unbound fraction unverified, q&lt;1 AU shower 100×. C_oort polar step, 3 Myr thrust + 2 Myr coast. Interpolated in log acceleration. S is below the sampled positive-acceleration grid for unbound_fraction. |
| PASS | Sim / S 30 and 50 AU retention | 30 and 50 AU samples stay bound with minimum binding margin 0.39981. |
| WARN | Sim / Earth brightening and shade residual | Nominal residual 0.000% passes ±0.10%. Snapshot agrees with the design gain ledger. Shade deployment and modulation remain open. |
| PASS | Sim / commissioning film-life cross-check | Simulation agrees with the manufacturing thresholds (tight 26.3 a, relaxed 8.768 a). Feasibility is scored under Build. |
| PASS | Sim / analytic validation suite | 99 passed in 39.05s |
| PASS | Sim / S polar 1 Myr | Neptune sets the binding metric. Eccentricity uses 0.352% of its limit, maximum tilt 0.00041353°, allowed fraction 70%. |
| PASS | Sim / S polar 10 Myr | Neptune sets the binding metric. Eccentricity uses 0.352% of its limit, maximum tilt 0.00045793°, allowed fraction 70%. |
| PASS | Sim / S polar 100 Myr | Neptune sets the binding metric. Eccentricity uses 0.373% of its limit, maximum tilt 0.00048993°, allowed fraction 70%. |
| PASS | Sim / S_alpha_cen | Neptune sets the binding metric. Eccentricity uses 5.007% of its limit, maximum tilt 0.0001605°, allowed fraction 70%. |
| PASS | Sim / R_RF_polar | Mercury sets the binding metric. Eccentricity uses 0.000% of its limit, maximum tilt 0°, allowed fraction 70%. |

## Engine loop

| Status | Check | Evidence |
| --- | --- | --- |
| PASS | Engine loop / baseline propulsion credit | Only S supplies mission thrust. R_RF is a research experiment with zero qualified feed, thrust and acceleration. [03_cases.json](../calcs/out/03_cases.json) |
| PASS | Engine loop / DS-10 firm deliverable and photon benchmark | ARCH-r2-wired-local-v1 has 0 W firm at the optical, RF and station bus ports. Firm active thrust is zero. Delivered efficiency is undefined at zero power. S supplies 3.3e-09 N per first-pass sunlight watt intercepted by active film. [engine_interface.json](../swarm/architecture/out/engine_interface.json) |
| KNOWN_LIMIT | Engine loop / E1 laser | E1 low/central grid maxima 0.00%/0.00%. Favorable grid maximum at 2e+25 W under the imposed hot-inlet closure. η=0.5359%, 8.47e-09 N/W delivered. At 0.1–0.25 delivery, 8.47e-10–2.12e-09 N/W intercepted (0.257–0.642×, below photon break-even). [summary.json](../engine/lift_laser/out/summary.json) |
| KNOWN_LIMIT | Engine loop / atmos laser | Atmos laser, 3 full-power quiet-start trials. No sustained incremental escape detected. Efficiency and push are unmeasured. Credited η=0 and 0 N/W delivered or intercepted, below photon break-even. [step](../engine/atmos/out/step) |
| KNOWN_LIMIT | Engine loop / E2 RF | E2 0.914 GHz conditional root. η=28.16%, 4.16e-07 N/W delivered. At 0.1–0.25 delivery, 4.16e-08–1.04e-07 N/W intercepted (12.6–31.5×, above photon break-even). Required layer depth is 238× the trial. Zero credit. [results.json](../engine/lift_em/out/results.json) |
| KNOWN_LIMIT | Engine loop / atmos RF | Quiet start (144 cells, 3 GHz). η=3.788%, 4.95e-08 N/W delivered. At 0.1–0.25 delivery, 4.95e-09–1.24e-08 N/W intercepted (1.5–3.75×, above photon break-even). Resolved centres in the mass-loading front: 0. Hot start (384 cells, 3 GHz). η=25.84%, 2.87e-07 N/W delivered. At 0.1–0.25 delivery, 2.87e-08–7.17e-08 N/W intercepted (8.7–21.7×, above photon break-even). Resolved centres in the mass-loading front: 0. RF mass loading remains unconverged. Zero propulsion credit. [REPORT.md](../engine/atmos/REPORT.md) |
| WARN | Engine loop / R2d Alfvén wind | R2d incremental 1D wind response per added basal wave watt. At unit coupling and ideal projection, η=84.32%, 1.37e-06 N/W delivered. At 0.1–0.25 delivery, 1.37e-07–3.43e-07 N/W intercepted (41.6–104×, above photon break-even). Electrical coupling and collimation remain unverified. Zero mission credit. [results.json](../engine/alfven/out/results.json) |
| KNOWN_LIMIT | Engine loop / R3a antenna coupling | R3a single-pass trials, 30.0% optical receiver. No cascade, bus-to-basal coupling 1.32e-06, 1.71e-12 N/W bus. η=3.332e-05%, 5.14e-13 N/W delivered. At 0.1–0.25 delivery, 5.14e-14–1.28e-13 N/W intercepted (1.56e-05–3.89e-05×, below photon break-even). 10 Mm cascade, bus-to-basal coupling 2.79e-14, 3.62e-20 N/W bus. η=7.045e-13%, 1.09e-20 N/W delivered. At 0.1–0.25 delivery, 1.09e-21–2.71e-21 N/W intercepted (3.29e-13–8.23e-13×, below photon break-even). Wave return and actuator hardware remain unverified. [results.json](../engine/alfven_antenna/out/results.json) |
| KNOWN_LIMIT | Engine loop / E3 direct escape and hover station | E3 at 100 km/s unbound arrival. Direct escape gives 7.459e+16 N versus 2.706e+14 N caught (275.6×). With ideal upstream lift, bypass η=100%, 3.85e-07 N/W delivered. At 0.1–0.25 delivery, 3.85e-08–9.64e-08 N/W intercepted (11.7–29.2×, above photon break-even). Catcher η=0.3845%, 1.4e-09 N/W delivered. At 0.1–0.25 delivery, 1.4e-10–3.49e-10 N/W intercepted (0.0424–0.106×, below photon break-even). One-hour restart remains unqualified. [station_mass_budget.json](../engine/station/out/station_mass_budget.json) |
| KNOWN_LIMIT | Engine loop / E4 tug ring and hover comparator | E4 full-capture ring at 618 km/s. η=9.629%, 1.55e-07 N/W delivered. At 0.1–0.25 delivery, 1.55e-08–3.87e-08 N/W intercepted (4.7–11.7×, above photon break-even). Light-frame hover comparator 1.38e-07 N/W delivered. Accelerator heads and power processing units alone need 255.1× retained mass. Feed interception and supported mass prevent mission credit. [ledger.json](../engine/tug/out/ledger.json) |
| PASS | Engine loop / six diagrams | All 6 engine diagrams exist with PNG signatures and non-empty payloads. [out](../engine/diagrams/out) |
| PASS | Engine loop / module pytest suites | alfven 17 passed in 0.50s. alfven_antenna 17 passed in 0.32s. atmos 12 passed in 2.41s. diagrams 15 passed in 3.17s. film_life 1 passed in 0.80s. lift_em 18 passed in 0.30s. lift_laser 35 passed in 0.35s. station 19 passed in 0.50s. tug 26 passed in 0.48s [engine](../engine) |
