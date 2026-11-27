# Where the swarm can deliver power

A collector and a nearby computer can exchange power without either one filling a planetary orbit with receivers. Once the computer or factory is on the other side of the Sun, a receiver must catch a spot tens to hundreds of kilometres across. Lighting that area, keeping its electronics alive and gathering the electricity cost far more than the power a seed factory can use. Put steady loads beside their generators and connect them by cable wherever the hardware can share a structure. Reserve independent optical links for separated space users. Price a broad microwave last hop separately for each surface site. The passive Shkadov cap needs zero beamed propulsion power. Project firm capacity from the proposed remote supply network is **0 W**.

This is a feasibility design at component-envelope level. Calculated dimensions, efficiencies, counts and masses below are conditional on the stated inputs. All proposed materials, mass allocations, environmental boundaries, duty factors and device operating curves are **ASSUMPTIONS / UNVERIFIED** unless tied to a named experiment. The cold receiver, full-power optics, flat-panel beam profile, traffic clearance and spacecraft life still require evidence. Heat required to hold a cold receiver warm is reported separately. The nominal electrical result requires the assumed conversion curve to remain usable at the reported skin temperature.

## Boundaries and regeneration

Run from the swarm root with the project interpreter. The collector owns the terminal and its remote radiator. BEAM owns receiver hardware, gateway service packs and the RF aperture. A facility looking up its own BOM must count the optical receiver at the gateway and the separate rectenna at its load. Counts for alternate routes and station-scale challenges represent mutually exclusive scenarios unless a planner explicitly schedules concurrent demand.

```sh
../.venv-dyson/bin/python -B beaming/calcs/interface.py
../.venv-dyson/bin/python -B beaming/calcs/network.py
../.venv-dyson/bin/python -B beaming/calcs/tables.py
```

The second command reads live COL, ARCH, MERC, MOON and the parent v3 interface, writes the JSON atomically, and checks every route from collector DC to user DC. The tables at the end reproduce the current machine output and use matching units. The [transmitter interface](transmitter_spec.json), [network results](beaming.json), [assumptions](../../params.yaml), [CAD inventory](cad_spec.md) and [iteration record](iterations.md) carry the handoff.

## Aperture, capture and coherence

For wavelength λ, range L and circular projected diameters Dₜ and Dᵣ, define τ = √(Aₜ Aᵣ)/(λL) = πDₜDᵣ/(4λL). The on-axis Airy intensity of an unobscured, uniformly illuminated circular pupil encloses E(x) = 1 − J₀(x)² − J₁(x)², with x = 2τ. A Fraunhofer plane or ideal paraxial conjugate plane is assumed. A matched near-field aperture requires its own propagation validation. Arbitrary aperture tapers give different curves. Small-x expansion gives E ≈ τ², recovering the small-intercept limit. Extrapolating the small-aperture Friis power formula into saturation overstates capture. [NASA aperture parameter and collection study](https://ntrs.nasa.gov/api/citations/20090012238/downloads/20090012238.pdf?attachment=true)

The hardware screen assigns 95% of launched energy to a broadened circular core of width 1.30 times ideal, 5% to an uncredited halo, and the receiver centroid a bounded radial offset of 0.10 receiving radius. The cloud of path, structural and pointing errors has to fit **within** that offset. An independent two-axis Gaussian jitter with zero bias has radial containment 99.7% at 3.409 times its one-axis standard deviation. A fixed bias consumes part of the same allowance. For a 5 m optical pupil at 1 AU the guarded receiving disk spans about 170 km and the total angular offset limit is about 57 nanoradians. These are capture acceptance limits. The factor 1.30 is an assumed width ratio for an Airy-shaped core. A vendor M² alone does not specify encircled energy. Actual obstruction, segmented gaps, scattering, defocus and contamination need a measured encircled-energy curve.

The inscribed-disk test solves 0.95 E[x(1−0.10)/1.30] = 0.85. It requires DₜDᵣ = 5.33028 λL and τ = 4.18639. The ideal centred values are 3.00021 λL and 2.35636. An independent radial intensity integral finds 85.98% capture at the maximum trial offset. The first dark ring encloses 83.78%. Every link uses projected normal area. Off-normal surfaces have less projected area and may also lose conversion efficiency through polarization and impedance mismatch.

Many small, independent transmitters can illuminate the same **receiver**. Their average energies add. A coherent filled pupil would require controlling relative optical path as well as keeping time. For uncorrelated Gaussian path error the coherent intensity fraction is exp[−(2πσ/λ)²]. Retaining 90% requires a combined one-way path RMS of 0.05166λ. At 2.45 GHz this is 6.32 mm or 21.1 ps equivalent, at 94 GHz 0.165 mm or 0.550 ps, at 1064 nm 55 nm or 0.183 fs. Clock, motion, paths through plasma and structural deformation all spend that same error budget. A low filling fraction can make a narrow central fringe while keeping most energy in sidelobes. For example, 100 circular 5 m apertures occupying a 1 km diameter envelope have only 0.25% geometric fill. Fringe width cannot be substituted for 85%-energy diameter. No swarm-level phasing is credited. NIST measured 1 fs timing deviation over a 2 km terrestrial link. JAXA demonstrated retrodirective pilot referencing over 55 m. A reciprocal pilot reaching a moving spacecraft is already one light-time old, and the energy arrives another light-time later. Neither experiment validates phasing a distributed power swarm. [NIST time-transfer experiment](https://www.nist.gov/publications/optical-two-way-time-and-frequency-transfer-over-free-space) · [JAXA ground demonstration](https://www.ard.jaxa.jp/eng/research/ssps/150301.html)

## Hardware choices and measured performance

| Choice | Primary evidence | Design consequence |
|---|---|---|
| 2.45 GHz magnetron or klystron | Brown reports 54.18% measured DC-to-DC on a laboratory magnetron link. The separate Goldstone receiver converted 82% of intercepted RF at 30 kW DC. Its source used a klystron. | Short regional RF hop or broad Earth footprint. A 65% DC-to-launched gateway is a whole-pack assumption. Vacuum tube supplies, magnets and collector heat belong in pack mass and efficiency. [Brown/JPL measurements](https://ntrs.nasa.gov/api/citations/19770024669/downloads/19770024669.pdf) · [Goldstone equipment](https://ntrs.nasa.gov/api/citations/19810008454/downloads/19810008454.pdf) |
| 5.8 GHz solid-state GaN | JAXA transmitted about 1.8 kW and received 320–340 W over 55 m. Qorvo reports 52% **power-added** efficiency for a 5–6 GHz amplifier at saturation. | Distributed modules ease maintenance. The trial 55% launched/DC across an entire assembled aperture is optimistic. PAE excludes upstream bus and array losses. [JAXA](https://www.ard.jaxa.jp/eng/research/ssps/150301.html) · [Qorvo device](https://www.qorvo.com/about/news-events/news-releases/2020/qorvos-newest-gan-power-amplifier-offers-industry-leading-saturated-power-for-c-band-applications) |
| 35 / 94 GHz | Tan et al. measured 35 GHz rectenna elements and arrays. Matsui et al. obtained 46% on the 94 GHz rectifier alone at one test input, but 2.75% referred to incident radiation on the integrated receiving surface in another test. | Smaller diameter product with worse rain and conversion uncertainty. Table values are trial comparisons, particularly optimistic at W-band. Substituting 2.75% for 40% drops W-band conditioned DC from 9.79% to 0.67%. [35 GHz array](https://onlinelibrary.wiley.com/doi/10.1155/2016/1897283) · [94 GHz experiment](https://jaxa.repo.nii.ac.jp/record/7833/files/SA6000125007.pdf) |
| Broad-area direct diode | A 975 nm single-stripe device achieved 76% conversion at 10 °C under laboratory cooling. | Attractive for short transfers. Long-range coupling depends on radiance and the whole output pupil. A highly efficient multimode diode stack does not automatically supply the modeled core. [nLIGHT authors’ experiment](https://nlightphotonics.com/nlight-files/file/technical_papers/nLight_SHEDs_CLEO06_v2.pdf) |
| Near-IR packaged fiber source | IPG advertises greater than 50% electrical efficiency for industrial 1070 nm ECO lasers. JPL flew a 22 cm optical communications transceiver with a 4 W maximum output. | Selected 1064 nm concept uses a 35% installed DC-to-launch allowance. Space-compatible packaged mass, specific beam quality and 14 kW flight operation together remain unverified. [Industrial source](https://www.ipgphotonics.com/en-us/products/lasers/industrial-cw-fiber-lasers/high-efficiency-fiber-lasers) · [DSOC flight hardware](https://www.jpl.nasa.gov/edu/resources/teachable-moment/the-nasa-cat-video-explained/) |
| Green optical | Samanta et al. measured 9.64 W at 532 nm from 29.5 W of fundamental light. | The 0.5 µm option halves the aperture product of 1 µm in vacuum. The frequency conversion, thermal interfaces and green-cell match reduce useful watts. The 22% launch and 30% receive efficiencies are assumptions. [Green conversion experiment](https://pubmed.ncbi.nlm.nih.gov/19448821/) |
| Optical receiver | Kalyuzhnyy et al. report 41.4% at 1064 nm on 0.0784 cm² active area under uniform illumination. Their reported range above 41% corresponds to roughly 32–89 kW/m². Feng et al. report 45.7% at 10 °C and 11.504 W/cm² in a different device. | Use a thinned InGaAs family receiver with a material and temperature sensitivity. Applying the best coupon number at a fraction of a watt per square metre over a kilometre-scale face would seriously understate source power. [Sample C](https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/el.2016.4308) · [Double-junction test](https://pubmed.ncbi.nlm.nih.gov/41845640/) |

## How much electricity reaches a user

Start with COL electrical input to the terminal. Multiply by launched/DC, then separate capture and propagation losses. At each receiver solve for irradiance F such that A[F η(F)η_bus − p_idle] equals required load DC. Size the side of a contiguous, normal-facing square as the greater of the guarded diffraction diameter and the side required by its peak-flux limit. Round up to whole one-metre tiles. The square contains the capture disk. The peak/face-mean limit is 20, allowing for a nonuniform field. Where a thermally sized face exceeds the diffraction spot, operation requires power distributed across that face. A global limit on total watts alone cannot guarantee a local peak.

Optical η(F) uses a single-diode current model. Sample C supplies spectral responsivity 0.655 A/W. Assumed open-circuit voltage at 32 kW/m² is 0.78 V, ideality 1.2, shunt area resistance 100 Ω m², junction model temperature 300 K and module factor 0.90. Solve d(VI)/dV=0 for each flux and cap face efficiency at 0.35. The radio curve uses log-flux interpolation between the exposed knots in the parameter file and a separate Earth face cap of 30%. Kim et al. measured 20% rectification at −15 dBm at 2.45 GHz. This device-input observation illustrates why a low-flux whole-farm curve needs measurement. The site-to-site curves, packaging factors and temperature behavior remain assumptions. [Optical sample and responsivity](https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/el.2016.4308) · [RF low-input experiment](https://tentzeris.ece.gatech.edu/Procs14_Sangkil.pdf)

A 401 × 401 numerical receiver map checks the shortcut of evaluating η at face-mean flux. For a single shifted core the simulated peak/mean is 14.48. With independent local extraction at 0.29 W/m² mean, calculated optical efficiency is 20.9% on the resolved face and 18.2% in the homogeneous approximation. At 15 W/m² it is 27.9% and 25.2%. For a low-flux Earth RF face at 0.02 W/m² the corresponding values are 27.3% and 20.3%. Shared series strings, local saturation and mismatch could reverse this advantage. The network uses the homogeneous calculation. A measured two-dimensional transfer map under combined sunlight and beam illumination is needed for a production rating.

Solar input at the collector, PV output, transmitted energy, intercepted energy, conditioned DC and wind work each have different accounting boundaries. External solar absorption is tracked separately from beam heat at a receiver. The load must reject any useful power ultimately dissipated by its process. At full thermalization, a 1 MW compute payload at 320 K would itself require about 1,190 m² of protected two-sided radiator (ε times view of 0.72 per face, 120 K sink), in addition to transfer hardware.

## Routes, outages and the conditional engine

![Power delivery by destination, including source and endpoint power](network.png)

```mermaid
flowchart LR
  Sun --> COL[Collector DC bus]
  COL --> local[Attached compute or factory bus]
  COL --> IR[Independent 1064 nm space links]
  IR --> opt[Co-orbiting optical PV and compute]
  IR --> gate[Optical PV at destination gateway]
  gate --> rf[Regional 2.45 GHz service]
  rf --> users[Station or Moon or Mercury rectenna]
  gate --> geo[Earth-orbit broad RF service]
  geo --> ground[Earth rectenna and grid interface]
  Sun --> cap[Passive cap at 0.688 AU]
  Sun -. conditional dedicated power .-> vhf[200 MHz research platform]
  vhf -. incident RF .-> corona[Open coronal column]
```

The circular ring screen steps through 14,400 relative longitudes, finding closest approach of the **finite segment** to the Sun, rejecting a 0.02 AU exclusion radius and sizing for the longest surviving path. Mercury's eccentric orbit, actual lunar ephemeris, Sun-pointing attitude constraints and arrival-time motion would change the contacts. A local compute user is assumed to share the ring with 0.0001 AU separation. The station is on the north axis at 0.4 AU, so its range from an ecliptic collector is √(r² + 0.4²) AU. A maintenance site on the passive cap is geographically distinct from that station. The minimum cap-rim, cap-pole and far cap-rim distances are in the JSON. The ARCH survey separately samples the inclined cap-compatible belt against the cap. Use its cap-visible fraction and maximum distances for system studies. The simpler coplanar screen describes a representative source. They sample different populations. [ARCH layout and line-of-sight results](../../../architecture/out/architecture.json) · [v3 statite and lanes](../../../../params.yaml)

The station RF last hop spans a trial 1 km between a separately supported receiver/gateway and an auxiliary user. The 200 km Mercury and Moon examples represent zenith orbital passes. At geometric horizon a 200 km spacecraft is visible over at most acos[R/(R+h)]/π of a circular orbit in the overhead plane. The lunar polar ridge also has terrain masking. Link sizing at zenith cannot establish the same delivered watts at the horizon. For Earth, 35,786 km is the adopted overhead GEO distance. At other latitudes the slant range and atmospheric path grow. An Earth-orbit optical gateway must stay outside the Earth limb as seen from the source, including spill and ephemeris margin. The optical arrival geometry and the RF ground contact must coexist. There is no claimed guarantee of that configuration.

Simultaneous head and host counts assume intercepted intensities add. Rays crossing in linear vacuum continue through one another. A crossing occupied by a spacecraft, cap facet or radiator absorbs or reflects energy, and related RF carriers can add coherently over a short exposure. Clearance must include the entire beam envelope, halo, motion and relative timing. The parent 5° polar exclusion admits only dedicated station feeds. An excluded path counts as an outage. Independent daylight outages and fleet blockage cannot be represented by counting idle spares alone. The trial 80% service factor is an ARCH sensitivity. Each BEAM contact ledger reports instantaneous watts and stores a one-hour load-side outage allowance in joules separately. At 1 MW, that allowance is 3.6 GJ before storage losses. No battery mass or continuity credit has been assigned. Any millisecond matched-pair trip or restart is local to the engine. The remote power path can take minutes one-way. [Station fault study](../../../../sim/notes_station_fault.md) · [Swarm traffic study](../../../../sim/notes_traffic_lanes.md)

For the provisional engine request, the native PV-to-VHF scenario multiplies 0.25 solar-to-DC × 0.50 DC-to-RF × 0.80 in-column and yields 0.10 incident RF per intercepted solar watt. A gateway fed by independent optical beams adds optical launch, capture, PV reconversion and bus losses **before** 200 MHz generation. The factor reported in the tables is an upper-end hardware trial before housekeeping, outages and low-flux derating. The baseline has zero installed VHF hardware. The optical terminal cannot change mode into a 200 MHz radiator.

The conditional VHF study treats a circular column at 1.1 solar radii. The path is source radius minus shell radius for a radial view. Use the circular-aperture 85% products in vacuum, then test foreground absorption, refraction, mode access and the fraction of field open to the escaping wind. Stronger local RF cannot fix limited open area. At 1,934.7 W/m² the proposed 10²⁵ W incident requires 5.17 × 10²¹ m², **702 times the entire shell**, even before taking the open fraction. For a 20 Mm diameter column the central incident power is 6.08 × 10¹⁷ W. The parent 5 km first-null illustration at 0.4 AU had a 43.8 Mm diameter using the Sun-centre distance and a different capture criterion. The geometry and column diameter are both explicit in the new tables. Central incident-RF-to-lift is 0.11254, low zero, high 0.52767, with approximately 6.15 × 10⁹ kg/s as the central **full-shell** supply ceiling. No operating point at the requested scale passes this screen. [Parent RF cases](../../../../v3/out/lift_compare.json) · [Magnetized-plasma transfer](https://arxiv.org/html/2104.07655)

An inner VHF platform shortens the aperture requirement and increases solar heat as 1/r². At 0.05 AU a Sun-normal shield intercepts 544 kW/m². With trial absorptance 0.15, emissivity 0.85 and one freely radiating hot face, its equilibrium is 1,141 K. A shaded 320 K electronics radiator seeing a 120 K effective sink can reject about 420 W/m² per useful face at ε times view 0.72. Only 0.077% of incident sunlight reaching that radiator as absorbed heat would consume its entire capacity before electronics losses. A 50% DC-to-RF stage would need roughly 2,380 m² of such one-sided radiator per MW RF, plus receiver heat if optical-fed. A fixed near-Sun research platform would need shadowed conversion electronics, a hot carbon shield, thermally isolated supports and unshadowed sky view for the cold side. The Sun-facing RF aperture and its solar shield compete for the same view. The area-scaled emitter, coronal target coupling, launch mass and survival remain open. The outer dedicated-VHF option avoids an optical reconversion and eases the shield problem, while raising the needed aperture. Parker flew a carbon-composite shield with retractable, actively cooled PV. Its shadowed instrument bus does not qualify a Sun-facing kilometre-scale aperture. [NASA Parker thermal system](https://science.nasa.gov/missions/parker-solar-probe/10-things-to-know-about-parker-solar-probe/?trk=public_post_comment-text)

At the station, the 10¹⁸–10²⁰ W hotel envelope and 1.4 × 10²⁵ W transient reserve in the provisional engine request are distinct from the 1 MW service demonstration. At the adopted 300 W/m² peak and 20 peak/mean, the largest request alone would require about 1.36 × 10²⁴ m² of RF receiver face, and a comparable rear radiator area. At these scales the planar, single-distance field model breaks down completely. These area and material **lower-bound stress cases** reject extrapolation. They are excluded from network procurement and from propulsion credit. [Project engine requests](../../../../v3_STATUS.md) · [Latest engine interface](../../../architecture/out/engine_interface.json)

## Surface conditions, exposure and interference

- **Mercury.** The 250 K effective IR sink and 30 W/m² parasitic heat allowance assume a shaded or screened polar surface with a clear RF view. The support requires an IR skirt and elevated rack. A trial 25% view of 700 K terrain with 0.85 IR absorptivity adds about 2.85 kW/m² relative to a 250 K background, pushing the rated RF panel above 530 K. Sunlit equatorial service fails the thermal screen. Local PV and the Mercury worker's separately sized process loads remain the factory baseline. [NASA Mercury environment](https://science.nasa.gov/mercury/facts/) · [MERC seed and bus](../../../mercury/out/mercury.json)
- **Moon.** The 200 K effective sink and 10 W/m² external heat assume a protected site. Cavities, slopes, dust-covered radiators and low-elevation blockage require site measurements at the connecting ridge. The local seed already budgets a sunlit bus. The peak bus is a replacement-power sizing case. [MOON facility](../../../moon/out/moon.json) · [NASA lunar environment](https://science.nasa.gov/moon/facts/)
- **Earth.** At 2.45 GHz ICNIRP 2020 Table 5 gives **10 W/m²** general-public incident power density, averaged over 30 minutes and the whole body, under the stated field conditions. Local exposure, short intervals, multiple frequencies, scattering, occupational access and near-field rules have separate criteria. We assume an instantaneous **aggregate project cap of 2 W/m²** anywhere accessible and budget 20 peak/mean. Nominal reference sizing uses 1.70 W/m² peak so a change from 85% to complete interception at the same footprint remains within the 2 W/m² project cap. This is an exposure screen. A proposed site would need a field survey including reflections and existing emitters, aviation and spectrum coordination, and independent fail-off monitoring. A rain-fade recovery must respect the same cap. No direct optical surface supply is priced. The Earth case reports conditioned DC. Grid inverter loss, grid interconnection, site works and weather availability require separate budgets. [ICNIRP Tables 5–7 and summation rules](https://www.icnirp.org/cms/upload/publications/ICNIRPrfgdl2020.pdf)
- **Weather and radio astronomy.** Compare 2.45 and 5.8 GHz using the local slant path, precipitation climatology and atmospheric gases. At 35 and 94 GHz there are relative transmission windows between absorption lines; precipitation and cloud liquid water can still dominate the loss. The 95% atmosphere term in the Earth example is a clear-contact assumption. For the same RF incident watts, changing transmission from 95% to 70% raises gateway RF power by 1.36 times, and an outage breaks delivery. Near-IR and green optical links face aerosols, cloud opacity, turbulence and weather-correlated outages. Nonlinear rectifiers generate harmonics. Aircraft, satellites, emergency communications and radio telescopes can be interference-limited far below a human exposure limit. Frequency coordination, off-axis emission and harmonic masks need site and bandwidth-specific calculations. [ITU Earth–space prediction](https://www.itu.int/rec/R-REC-P.618/en) · [Gases](https://www.itu.int/rec/R-REC-P.676/en) · [Rain](https://www.itu.int/rec/R-REC-P.838/en) · [Clouds](https://www.itu.int/rec/R-REC-P.840-9-202308-I/en) · [Optical propagation](https://www.itu.int/dms_pubrec/itu-r/rec/p/R-REC-P.1814-1-202509-I%21%21PDF-E.pdf) · [Radio astronomy protection](https://www.itu.int/rec/R-REC-RA.769/en)

## Thermal and mass closure

An open-circuit tile can thermalize its full incident beam. Increasing aperture capture from the budgeted 85% to 100% at unchanged source power and spatial profile adds up to 17.65% to incident heat. Mercury's original 300 W/m² peak ceiling gave 342.8 K in this combined fault. The revised 270 W/m² peak gives 336.9 K against 340 K on the same screened site. Arbitrarily narrow hot spots still require a measured intensity map.

The steady receiver ledger treats all intercepted power outside net load DC as locally dissipated. This bounds heat conservatively when some incident light or RF reflects. For a square tile, q = εFᵥ σ(T⁴ − T_sink⁴) per radiating face. The rear skin spans the receiver area. Space units include a passive louver with rear εFᵥ from 0.012 to 0.72 and an assumed fixed front εFᵥ of 0.10. A single effective 120 K sink represents a protected sky view on both faces. Surface cases use a single effective emitting face and separate ground/sun heat terms. Earth uses a 305 K radiative environment with zero convection credit. Only 5 W/m² of external heat is budgeted there. A 0.20 solar absorptance in direct sunlight at 1 AU would add 272 W/m², exceeding the nominal purely radiative margin. A ventilated, weather-qualified rack or an RF-transparent sunshade and a fresh heat balance would be needed for daytime service. The user’s process heat must leave by its own path.

Hot and cold bounds matter separately. Fully closing the rear louvers leaves the front face radiating. Some modeled gateway tiles settle near 180 K. At 270 K both the residual front loss and the louver floor must be supplied, even in perfect shadow. The receiver JSON reports the incremental thermal input required to hold that temperature. No credit for a remote heater or an unmeasured cryogenic IV curve is included in firm capacity. Effects of sunlight, cap-reflected light, substrate contact resistance, seam hot spots, life under radiation and secondary-structure conductance remain unqualified. Nearby industrial processes could share reject heat at a suitable temperature if a heat exchanger and loop can close the transport budget.

At the terminal, 26 kW requires at least 34 m² protected two-sided radiator at 310 K for the stated view and temperature trial. This is a lower-bound cross-check on COL's complete model. The gateway allocates 31 two-sided panels of 4 m² each per 250 kW DC service pack at 320 K, including utilization reserve. A NASA prototype aluminum heat-pipe panel had 7.1 kg/m² filled mass. The trial 6 kg/m² gateway panel requires comparable manufacturing with an improved specific mass. The one-metre receiver's thin backing is a locally dissipating skin; transporting a whole facility's heat across it would require a separate system. [NASA heat-pipe panel tests](https://ntrs.nasa.gov/api/citations/19880003365/downloads/19880003365.pdf)

Every route exports simultaneous head and collector counts, received flux, square face, tile mass, back radiator area, mean/hot temperatures, gateway modules and waste heat. The dominant unpriced items at interplanetary scale are assembly, support dynamics, local metrology, distributed power collection and station keeping of enormous receiver fields. For an entire receiver to behave electrically as one facility, conductor resistance and voltage isolation must be qualified at the actual span. Purchasing enough one-metre tiles alone cannot establish an operational plant.

<!-- BEGIN CALCULATED TABLES -->

## Calculated trade and service tables

The current COL case has a 0.94 AU orbit, 50 installed heads, 1.425 MW available at the terminals and 0.4988 MW launched per element. The net-load cases use the current seed peak buses at Mercury and the Moon, and assumed 1 MW blocks at the other endpoints. Terminal counts allow equal host-head loading. Hashes in the JSON identify the exact peer inputs.

### Reference local service block for a separated compute user

A single independent head uses 14.13 kW DC and launches 4.944 kW across 0.0001 AU (about 14,960 km). A 17 × 17 m face intercepts 4.202 kW and exports 1.000 kW DC. The tile and local field hardware weigh 1,831.3 kg. The 48 V backbone draws 20.83 A with 19.11 W of conductor loss in the resolved field map within 42.27 W of total conditioning loss. This example requires an independently supplied 13.005 kW of absorbed environmental heat on the backing to stabilize the face at 300 K (2.92% of local normal solar irradiance). The receiver thermal boundary assumes that controlled sunlight or suitable external heat is actually available. It is excluded from the optical DC efficiency. Starting at 300 K and losing both heat sources for 30 minutes with the louver promptly closed gives 273.5 K for the trial 2,800 J m⁻² K⁻¹ heat capacity. Bridging the user needs at least 1.8 MJ. The receiver needs a measured part-load IV curve, spectral heat input, surge limits and actual contact availability. A generator located on the rack remains preferable for a steady sunlit load.

### Projected diameter product required for 85% vacuum capture

| Band | 0.01 AU (m²) | 0.1 AU (m²) | 1 AU (m²) | 1.5 AU (m²) | DC→beam / intercepted→DC | Conditioned DC / source DC at trial efficiencies |
| --- | --- | --- | --- | --- | --- | --- |
| S | 9.757e+08 | 9.757e+09 | 9.757e+10 | 1.464e+11 | 70% / 72% | 41.13% |
| C | 4.122e+08 | 4.122e+09 | 4.122e+10 | 6.182e+10 | 55% / 65% | 29.17% |
| Ka | 6.83e+07 | 6.83e+08 | 6.83e+09 | 1.025e+10 | 42% / 50% | 17.14% |
| W | 2.543e+07 | 2.543e+08 | 2.543e+09 | 3.815e+09 | 30% / 40% | 9.79% |
| IR_comparison | 7974 | 7.974e+04 | 7.974e+05 | 1.196e+06 | 35% / 35% | 10.00% |
| green | 3987 | 3.987e+04 | 3.987e+05 | 5.98e+05 | 22% / 30% | 5.39% |
| IR_selected | 8484 | 8.484e+04 | 8.484e+05 | 1.273e+06 | 35% / 35% | 10.00% |

Band labels S, C, Ka and W refer to 2.45, 5.8, 35 and 94 GHz. IR comparison is 1.000 µm, green is 0.500 µm and selected IR is 1.064 µm. The product has units of square metres. For two equal circular apertures take its square root to get each diameter. For the selected 5 m pupil at 1 AU, the guarded receiving diameter is 169.7 km. The right column includes 85% capture and 96% conditioning. It uses the trial efficiencies before flux and housekeeping corrections. The service ledger below includes those corrections.

### From a representative collector to each destination during contact

| Destination | Min–max heliocentric chord (AU) | Sized chord (AU) | User MW | Source MW DC | Active optical links | Active hosts | Optical receiver side (km) | Net DC/DC |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| compute | 0.0001–0.0001 | 0.0001 | 1 | 14.09 | 495 | 10 | 0.529 | 7.097% |
| station_demo | 1.022–1.022 | 1.022 | 1 | 2.905e+04 | 1,019,300 | 20,386 | 173.3 | 0.003442% |
| mercury | 0.5529–1.327 | 1.326 | 2.016 | 4.902e+04 | 1,719,820 | 34,397 | 225.1 | 0.004113% |
| moon | 0.06–1.94 | 1.94 | 0.4083 | 1.046e+05 | 3,669,794 | 73,396 | 329.1 | 0.0003904% |
| earth | 0.06–1.94 | 1.94 | 1 | 1.049e+05 | 3,681,119 | 73,623 | 329.1 | 0.0009531% |

### Last-hop hardware for the same contacts

| User | RF hop (km) | Gateway DC (MW) | RF launched (MW) | 250 kW packs | RF face at load (km side) | RF face mean (W/m²) | Gateway pack + RF aperture (t) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| station_demo | 1 | 2.632 | 1.711 | 11 | 0.312 | 14.94 | 11.71 |
| mercury | 200 | 6.992 | 4.545 | 28 | 1.305 | 2.268 | 56.83 |
| moon | 200 | 1.993 | 1.295 | 8 | 1.305 | 0.6466 | 35.87 |
| earth | 3.579e+04 | 20.54 | 13.35 | 83 | 23.34 | 0.01979 | 2836 |

### ARCH sampled inclined-belt contacts

| Destination | Clear with cap | Max sampled chord (AU) | Source at that range (MW DC) | Optical face side (km) |
| --- | --- | --- | --- | --- |
| station_demo | 79.64% | 1.095 | 3.337e+04 | 185.8 |
| mercury | 99.21% | 1.326 | 4.9e+04 | 225 |
| moon | 99.64% | 1.939 | 1.045e+05 | 329 |
| earth | 99.64% | 1.939 | 1.048e+05 | 329 |
| compute | 100.00% | 0.0001 | 14.09 | 0.529 |

### Source-location trade at the same user output

| Destination | Closest-ring contact source (MW DC) | Farthest screened ring contact (MW DC) | DC required if generated at last gateway or user (MW) |
| --- | --- | --- | --- |
| compute | 14.09 | 14.09 | 1 |
| station_demo | 2.905e+04 | 2.905e+04 | 2.632 |
| mercury | 8618 | 4.902e+04 | 6.992 |
| moon | 134.3 | 1.046e+05 | 1.993 |
| earth | 431.8 | 1.049e+05 | 20.54 |

### Reference receiver fields for 1 MW net during contact

| Receiver type | Area = rear skin (m²) | Incident / idle (MW) | Mean / peak (W/m²) | η at mean | Mean / peak skin (K) | Tile kg/m² | Installed tonnes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| optical_space | 279,841 | 4.19 / 0.014 | 15 / 300 | 25.20% | 229.8 / 270.0 | 5.568 | 1558 |
| rf_space | 97,344 | 1.45 / 0.00487 | 14.9 / 299 | 71.97% | 203.9 / 270.0 | 3.488 | 339.5 |
| rf_mercury | 109,561 | 1.47 / 0.00548 | 13.4 / 269 | 71.11% | 263.2 / 288.2 | 14.85 | 1627 |
| rf_moon | 97,344 | 1.45 / 0.00487 | 14.9 / 299 | 71.97% | 211.0 / 255.4 | 13.9 | 1353 |
| rf_earth | 44,488,900 | 3.78 / 0.089 | 0.085 / 1.7 | 30.00% | 306.2 / 306.5 | 35.4 | 1.575e+06 |

These reference fields use the flux constraint only. The route tables impose diffraction as well. Mercury and lunar mounted masses include locally cast anchor blocks; Earth masses include civil ballast. The optical and RF faces must each meet their own heat rejection limits. The one-metre tile census excludes kilometre-scale supports and export cables.

### Equal segments spanning 1 AU to deliver 1 MW

| Optical hops | Source DC (GW) | Receiver material (Mt) | All active heads | Receiver + terminal material (Mt) |
| --- | --- | --- | --- | --- |
| 1 | 27.81 | 160.3 | 695,304 | 160.5 |
| 2 | 110.8 | 80.16 | 2,944,298 | 80.98 |
| 3 | 695.8 | 112.5 | 18,706,354 | 117.6 |
| 4 | 5535 | 674.7 | 148,941,683 | 715.9 |

One hop minimizes source power in this trade. Two reduce priced material; at three and four, serial conversion and the flux required at upstream repeaters dominate. Even with zero receiver idle draw a 1 AU optical hop takes 188 MW DC for 1 MW output in the assumed low-light device model. At 0.0005, 0.005 and 0.05 W/m² idle draw the costs rise to 0.776, 3.80 and 27.8 GW. A purely passive 0.10 kg/m² intercepting disk would still weigh 2.26 billion kg before support, delivery to converters or rejection of stray solar energy. At the reference compute load, a 100 m two-wire feeder takes 1.040 MW, with 19.6 kW in conductors and contacts, 20.4 kW converter heat, and 319 kg of harness and endpoint allowance. An attached user can eliminate the wireless conversion stages. Load distance, isolation and thermal management determine where a cable is practical.

### Dedicated station interface from the engine worker

The newer E3 reference enters 1.54e+20 W of optical radiation at the station and assumes 35% face-to-bus conversion. Its published normal face area is 3.86e+15 m² with a 40,000 W/m² flux allowance. To supply the same 5.41e+19 W bus using BEAM's 15 W/m² mean qualification target would require 1.51e+19 m² and 2.27e+20 W intercepted. The difference in flux and conversion assumptions prevents exchanging receiver hardware between these two estimates. Both are engineering-scale screens. [E3 comparison in the live engine interface](../../../architecture/out/engine_interface.json)

### 200 MHz column sensitivity, axial vacuum path to the 1.1-solar-radius shell

| Source radius (AU) | Path (AU) | Solar kW/m² | Shield K | Required filled diameter (km), 2 Mm column | 20 Mm column | 200 Mm column |
| --- | --- | --- | --- | --- | --- | --- |
| 0.05 | 0.04488 | 544.5 | 1141 | 26.82 | 2.682 | 0.2682 |
| 0.1 | 0.09488 | 136.1 | 806.8 | 56.71 | 5.671 | 0.5671 |
| 0.23 | 0.2249 | 25.73 | 532 | 134.4 | 13.44 | 1.344 |
| 0.4 | 0.3949 | 8.507 | 403.4 | 236 | 23.6 | 2.36 |
| 0.688 | 0.6829 | 2.876 | 307.6 | 408.1 | 40.81 | 4.081 |
| 0.7 | 0.6949 | 2.778 | 304.9 | 415.3 | 41.53 | 4.153 |

For the current COL case the optical-fed VHF upper-end trial gives 0.370% incident RF per intercepted solar watt before gateway idle power, temperature derating and contact losses. The native-VHF trial gives 10% and requires a different spacecraft. The zero/central/high lift-work factors apply only after RF arrives at the column.
