# Power at the customer meter · Round 2

Put the first compute rack on the same structure as its solar wings. A short electrical connection can serve the whole 100 kW customer. A separate 100 m feeder makes sense when the rack needs physical separation. Across even 1 km, a small wireless link needs hundreds of square metres of receiving equipment to run a modest instrument. For Earth, the Moon and Mercury, local generation wins the cases tested. The passive stellar engine needs no external propulsion supply. No remote customer has accepted hardware or contracted for power.

## Decision and accounting boundary

The Round 1 Mercury campaign spent 42.142 GWh per collector for at most 30.681 GWh of lifetime **emission**. The shortfall was already 11.461 GWh before reception. R2 removes all 50 optical heads, redesigns the generator and buys electricity at the electronics input, the assay drawer or the caster preheater. COL owns the four wings, internal power management and the selected four-metre compute-host interface. ARCH prices a separate interchangeable rack with its own radiator. BEAM owns only an independently ordered feeder or wireless service. Keep COL’s optional compute assembly and ARCH’s rack as alternative hosts. Each local factory owns its power plant. The passive cap retains its own control power.

A uniform 100, 300 or 604 kWh/kg factory-plus-transport sensitivity compares otherwise unlike links on the same meter. These are **assumptions**, not a propulsion or ISRU process model. A literal recreation of the failed campaign is more informative than assigning the same freight price to every orbit. MERC’s dated campaign and LOG’s accepted receipts take precedence for commissioning and growth. The numerical tables below give both boundaries. A first payback can precede a negative end-of-life return. None of the time-to-return calculations imply replication. [Collector](../../collector/out/element.json) · [Rack and cold side](../../architecture/out/service_host.json) · [Campaign](../../mercury/out/mercury.json) · [Transport](../../logistics/out/logistics.json)

The living BEAM interface hashes the upstream fields used in the calculation. The verification file separately records complete peer file hashes at the audit instant. This avoids both missing a customer change and triggering a new numerical revision when a peer only echoes a BEAM hash.

All performance, manufacturing yield, replacement, price, heat-transfer and site allowances here are **UNVERIFIED design assumptions** unless explicitly identified as a measurement. Published masses are engineering inventories. Solar irradiation and diffraction calculations use the shared physical constants. The two interfaces, verification JSON, marked tables at the end of both notes and the network graphic are regenerated from the subsystem inputs with the project interpreter.

```sh
../.venv-dyson/bin/python -B beaming/calcs/network.py
../.venv-dyson/bin/python -B beaming/calcs/tables.py
../.venv-dyson/bin/python -B beaming/calcs/verify_r2.py
```

## Electrical delivery and faults

The base product connects the user to a regulated DC bus on the generator. The optional feeder spans fifty two-metre triangular truss bays. Two isolated aluminium conductors carry 1 kV line-to-line. With hot resistivity 4.2 × 10⁻⁸ Ω m, the pair contributes 0.0700 Ω over 100 m and joints contribute 0.0006 Ω. The receiving converter has an assumed 98% efficiency. For source power P the cable current is P/V, so distributed heating falls quadratically at part load. The host retains power above the feed rating. Parallel 50 kW cassettes allow one of eight to be isolated at the 350 A limit. Losing a pole removes the entire feeder. The local integrated rack avoids that single series component.

The wire thermal screen treats the two 17 mm jackets as shaded grey cylinders with 45 W/m² absorbed, emissivity 0.8 and 120 K sink. The converter rejector uses one clear radiating face, 320 K, effective emissivity 0.75. It adds 12 kg per 4 m² panel only when the host cannot accept heat. Lug contacts reject heat to the endpoint structure. At 350 A the complete joint pair dissipates 73.5 W. A 50 K joint rise allows at most 0.68 K/W for the combined thermal path. The contact allocation, converter efficiency at low load, dielectric and fault clearing times require bench measurements. The LEO variant also needs plasma and differential charging assessment. [NASA high-voltage LEO standard](https://standards.nasa.gov/standard/nasa/nasa-std-4005)

At 5 N transverse tip load and 100 m span the ideal truss tip moves 0.39 m. The estimated peak chord force is 0.58 kN against 3.97 kN Euler buckling for a pin-ended 2 m chord. Free expansion under 120 K differential is 0.276 m. Use a sliding end and slack at the customer. This is a conditional checkout case. A bonded common ground, launch restraint release, low-frequency motion, flexible-joint fatigue, deployment and repeated thermal cycles require testing. First-fill, replacement, shipping allowance and retirement are separated by part in the interface. The installed 355.8 kg excludes the optional end radiator and the host’s launch restraints. [Feeder parts](../out/transmitter_spec.json) · [Dimensioned assembly](cad_spec.md)

## Regional wireless service

The experiment compares the same 1 kW launched, 2.5 kW source bus, 3.142 m² emitting material and 100 × 100 m receiving field. A connected filled face, a docked face and a dispersed face span 2, 2.4 and 6 m. In this *surrogate*, the useful core fraction is illumination efficiency × area filling factor × exp(−phase variance). A sparse pupil can create bright repeated lobes. Actual tile coordinates would be needed to distribute the uncredited power. No science or customer credit is assigned to its sidelobes. The comparison fixes both faces during a contact and includes no moving-aim or coherent-swarm service in the baseline.

Integrate an absolute Airy irradiance over the square; its integral over the plane is the credited core fraction times launched watts. Rectify each patch at its own flux, subtract 0.05 W/m² live or 0.0005 W/m² asleep, then add net DC. The uncertainty covers complete conversion or startup failure. No receiver outside its characterized thermal range earns firm watts. For a scalar aperture of emitting area A the maximum plane irradiance obeys PA/(λL)². That bound includes a possible redistribution of the halo. Test coincident uncorrelated footprints at twice the bound, and identical coherent fields at four times the bound. A stalled scan receives the static beam continuously. Enlarging an installed field does nothing to reduce the incident peak. These controls on accounting also apply to crossing beams, load rejection and failed shutoff. At 1 km the single-source bound is 1.18 W/m², two coherent sources could reach 4.70 W/m². Only separated cells or a demonstrated aggregate envelope can be combined.

A common passive-combining sensitivity trades individual tile electronics for 85% DC pooling and 1 W per 10 m bay. At 1 km a 40 m field can recover more watts than a 100 m field with separate tile electronics. At 10–100 km there is no positive export among the tested sizes and electronics. A co-mounted 1 kW solar kit remains the reference for a remote instrument that sees sunlight. No receiver fabricated in this project has demonstrated ambient-dependent diode efficiency or startup under these irradiances. JAXA’s terrestrial 55 m trial received 320–340 W from about 1.8 kW, falling to 85–95 W in its uncorrected displaced-panel case. Brown measured 54.18% end-to-end in a short laboratory setup. Neither experiment validates this regional price or gain. [JAXA experiment](https://www.ard.jaxa.jp/eng/research/ssps/150301.html) · [Brown report](https://ntrs.nasa.gov/api/citations/19770024669/downloads/19770024669.pdf) · [5.8 GHz rectifier experiment](https://www.mdpi.com/2072-666X/16/6/611)

Klystrons and magnetrons have laboratory and high-power terrestrial heritage. RF tube supply, heat, high voltage and protection belong inside the source boundary. Solid-state GaN offers a modular heat path. Sumitomo reports 60% **power-added** efficiency at 100 W CW in the 3.7–4.2 GHz C band. The R2 40% packaged efficiency at 5.8 GHz is an assumption accounting for DC conversion, amplifier losses and passive distribution. No extra phase gain is credited to the docked configuration. A retrodirective pilot measures a past wavefront. Relative motion, nonreciprocal paths, light time and phase noise still enter the coherence budget. The spectral table gives rms path and equivalent timing for 90% coherent gain. The two tolerances express one physical error. The 1 AU one-way light time is about 499 s. A pilot cannot establish present receiver readiness across that interval. [JPL/Goldstone test](https://ntrs.nasa.gov/api/citations/19790005092/downloads/19790005092.pdf) · [Klystron study](https://ntrs.nasa.gov/citations/19770006388) · [GaN manufacturer](https://sumitomoelectric.com/rd/technical-reviews/e096)

## Separated optical customer and long-range trade

The optional case serves up to 1 kW of instruments 0.0001 AU away. The 10 kW industrial laser cabinet alone weighs 250 kg and occupies 0.430 × 0.808 × 0.900 m. Allow 706 kg all-up including its passive aperture envelope, sensors/mechanisms, power conditioning, cooling and radiator. The 20 kW cabinet is 600 kg. Neither validates a 277 kg flight terminal or R1’s beam quality. Budget an assumed 50% cabinet efficiency, 96% bus conversion and 85% optical throughput. Input is 20.83 kW, delivered to the aperture exit is 8.5 kW and 12.33 kW must leave the payload. The nine one-sided panels offer 36 m². Local coolant inventory is included in the skid. Vibration, spectrum at the cell, lifetime and eclipse restart are unqualified. A primary laser diode avoids fibre conversion stages but still needs optical conditioning and a matched receiver. JPL’s DSOC flight reference was a 22 cm, 4 W communications instrument. [Compact cabinet datasheet](https://cdn.ipgphotonics.com/4be8a158-00db-4fa5-ae1a-b01f00ee3212/IPG_YLS-U-ECO_DS_EN_LTR.pdf) · [20 kW series datasheet](https://cdn.ipgphotonics.com/607abf5d-cb13-458e-8b1f-b0b40131917f/IPG_YLS-ECO-Series_DS_EN_LTR.pdf) · [JPL DSOC](https://www.jpl.nasa.gov/press-kits/psyche/dsoc/)

The compact datasheet lists 1074 ±6 nm and a family of beam parameter products of 2–6 mm·mrad. It does not promise the best combination at 10 kW. Treating π BPP/λ as an effective width multiplier in a circular profile gives a **sensitivity**. A second moment alone cannot predict encircled energy. Even the favorable 50 m square exceeds 19 tonnes including bay structure and source. The actual heat path at the receiver and flight host add further cost. On the 17 m thermal test the solar absorber supplies heat only. A separate photovoltaic input would be local generation and must be metered separately.

For the 1 AU and multi-hop study, use the historical virtual 5 m pupil, 35% source efficiency, 95% credited core, width factor 1.30, 8.484 km absolute displacement over 1 AU. Each equal-length subhop retains the original *angular* error. For fixed hop count, all receiver widths retain the **same absolute error**. Integrate local extraction and sleep; recursively size each upstream hop for all downstream DC. The passive optical alternative assumes 4:1 local concentration, 75% throughput and a 0.10 kg/m² collector floor; the reduced cell area, optical losses and rejected light are charged. Optical field masses in this sweep omit flight buses and long trunks. The area sweep fixes the same 0.05 W/m² active draw and 0.0005 W/m² standby floor throughout. The smaller receiver is attractive only when the uncollected power has a cleared path. Retain the ≥85% constraint when spill clearance requires it. No long-range link in this trade is commissioned.

Kalyuzhnyy and colleagues measured 0.655 A/W and a maximum 41.4% on a 0.0784 cm² device at 1064 nm. Their efficient measurement regime starts around 32 kW/m². The R1 Earth receiver mean was 0.288 W/m² near 180 K. The electrical curve at 300 K and a cold startup are extrapolations; the assumed 285–315 K working range, ≥0.1 W/m² conditioned startup threshold, temperature coefficient and live/sleep budgets are unverified. At 5 W/m² environmental absorption the joint solution sleeps the whole planetary field. Warming it to 300 K costs about 4.86 TW; a 55 W/m² solar-heating case needs about 4.97 billion m² of illuminated absorber at 1 AU, plus distribution and an eclipse reserve. This option has no guaranteed electrical export. A qualification coupon needs four-wire I–V, cold start, steady live/sleep current, spectral response and temperature at the same time, at roughly 175–315 K and 0.001–300 W/m², including eclipse recovery and component spread. The modeled zero lower bound remains until those measurements exist. [1064 nm cell experiment](https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/el.2016.4308) · [Separate 809 nm photovoltaic experiment](https://onlinelibrary.wiley.com/doi/full/10.1002/pip.2814)

## Visibility, surface users and the engine

**R1 standard deck.** The emission direction must have a positive outward radial component. For an ecliptic 0.94 AU ring, Mercury and the axial station are blocked at every longitude. Earth lies inside the allowed hemisphere for 11.08% of relative longitude and then only out to 0.341 AU. Incoming light must also strike the receiving face. The 1.94 AU Earth cost was a hardware counterfactual.

**R1 displaced service host.** The first hop is 200 m radially outward and 120 m along track. The direction clears the deck by geometry, but the edge-on receiver has projected cosine 0.5145. The Fresnel number is 25,185. A smooth untruncated Gaussian propagated to an oblique trial 5 m square gives different captures for 1, 2 or 3 m incident radii. Pupil clipping alone discards 0.00037%, 4.39% or 24.94% before downstream propagation. The wide case needs an actual clipped complex field; those three fractions cannot rate the real collector’s multi-head pattern. Unknown local flux, overlap and receiver orientation leave this hop at 0 W. The forwarding face must separately admit the client, the ray must clear the Sun, cap and local body, and a surface receiver must see the gateway.

**R1 independently facing emitter.** The 6.51 × 10²² W optical fleet ceiling belongs to this separate hardware assumption. The displaced-host topology’s historical ceilings were 5.63 × 10¹⁸ W optical incident and 5.37 × 10¹⁷ W coronal RF. The current wired fleet installs zero of either transmitter. ARCH also flags a later 3 GHz atmosphere experiment whose reported one-dimensional wind still lacks a demonstrated power-to-thrust conversion. [The latest atmosphere study](../../../engine/atmos/REPORT.md) retains the passive cap as the reference. The parent v1 RF exploration uses 0.7–1.4 GHz, with a 0.914 GHz central trial. Its 10²⁰–10²¹ W research request has no source allocation or credited lift. The 200 MHz, λ ≈ 1.5 m sheet remains a versioned energy, diffraction and thermal sensitivity. At 0.05 AU the assumed sunshield equilibrates near 1,141 K and cold hardware at 320 K can absorb at most 0.077% of incident sunlight before self-heating. The full aperture and 0.05–0.7 AU thermal tables remain in the versioned output. No dedicated near-Sun station or new microwave chain is purchased. [Engine interface](../../architecture/out/engine_interface.json) · [Parent request](../../../v3_STATUS.md) · [Historical heat study](../../../v3/lift_research.md)

**Lunar and Mercury surface passes.** For a 200 km polar overflight, compute slant and projected area at every instant. Suppress the path below a 10° trial terrain mask and whenever the gateway receiving face, body, solar exclusion or statite cap blocks the first hop. Integrate the fixed overhead DC *envelope* times cos(incidence) × (overhead/slant)². This optimistic small-face law ignores further low-flux degradation. Use 35 chronological days, a 60 s step, and a separately stated 8 h/day test window for the named load. The fixed-deck sensitivity also masks negative source projection. The model assumes the last-hop transmitter has an unobscured nadir-side field of regard. The test starts with empty one-hour storage, charges at 94%, discharges at 95%, and gives no credit to leftover energy. ARCH supplies a separate 20-year visibility screen. Neither simulation constitutes a surveyed landing site, contracted schedule or independent supply. Actual factory operating cases are carried from the owners. For the Moon, 32 kW charging is a local battery limit. For Mercury no separate recharge purchase was published. [ARCH geometry](../../architecture/out/surface_contacts.json) · [Moon service](../../moon/out/moon.json) · [Mercury service](../../mercury/out/mercury.json)

**Earth.** Compare local ground PV with a single GEO link to a controlled ground parcel. The priced receiving-site screen uses 1 W/m² mean incident, 2 W/m² aggregate design ceiling, a 30% rectifier and 96% collection. Local PV at an assumed annual mean 40 W/m² needs 25,000 m² for 1 MW mean. Its illustrative price is $4.00M for the field and fixed site works plus $2.95M for 14 h of DC battery storage. Diurnal replenishment, seasonal darkness and a site-specific grid agreement would determine actual firm output. The RF site screen excludes orbital manufacture, launch, staffed operations, transmission-grid upgrades and a land contract. The 95% atmospheric transmission assumption has no site or availability guarantee. Use ITU-R P.676 and P.618 for gas, rain and elevation. Assess higher-frequency RF weather loss and optical cloud/outage against simultaneous site data. P.1622 covers the 1064 nm Earth–space path. The public whole-body reference level above 2 GHz is 10 W/m² averaged over 30 minutes under the ICNIRP 2020 conditions. Its spatial, local and time-averaging rules still apply. The design screen is for total incident field; reflected fields, crossings, traffic and adjacent spectrum require site measurements. The selected system sends no optical power to Earth. [ICNIRP 2020, tables 5–7](https://www.icnirp.org/cms/upload/publications/ICNIRPrfgdl2020.pdf) · [ITU gas model](https://www.itu.int/rec/R-REC-P.676/en) · [Earth–space propagation](https://www.itu.int/rec/R-REC-P.618/en) · [Earth–space optics](https://www.itu.int/rec/R-REC-P.1622/en) · [NASA assessment](https://ntrs.nasa.gov/citations/20230018600)

## Review disposition and evidence

| Finding | Design change and remaining qualification |
|---|---|
| B1 geometry | Versioned topologies, independent face checks, oblique near-field sensitivity, zero first-hop rating. The installed R2 generator has no remote emitter. |
| B2 local overload | Absolute launched-watt maps and phase-independent aperture bounds; open circuit, stalled footprint and coincident fields tested. Both 1 MW references exceed the 300 W/m² nominal cap. The smaller reference also fails the unrestricted single-aperture fault bound. |
| B3 cold electrical performance | Per-tile joint heat and electrical solves, startup and sleep, zero conversion bound, warm-area/eclipses. Measurements unavailable, so **0 W qualified** for all remote loads. |
| M1 area and sleep | 45 absolute-field size, hop and operating-mode cases. Preserve the displacement across size choices; report absolute spill, cell-plus-optics mass and separate capture screen. |
| M2 source hardware | Zero heads on a standard collector. Quote an actual cabinet, separately price flight hardware, power conversion and heat rejection. A 77 kg fixed regional source replaces the unsupported mesh-only cost in that service. The planetary gateway and precision optical envelope remain unqualified. |
| M3 industrial fields | 10 m bays with physical/serialized inventory, yield, spares, replacement, packaging and retirement. Surface-anchored or host-attached bays can be priced. Independent spacecraft add a priced bus but lack long-range DC extraction. Continental rigid orbital fields are rejected. |
| M4 pass energy | Simultaneous masks, slant, projection, terrain, chronological storage and meter demand. Publish separately from the owner’s multi-year geometric sensitivity. |
| M5 demand | Use assay/preheater meters with distinct process, charging and survival entries, and zero purchased service. Historical 408 kW solar nameplate and 2.016 MW Mercury generation remain outside demand. |

[Complete numerical output and peer digests](../out/beaming.json) · [CAD handoff](cad_spec.md) · [Iteration ledger](iterations.md) · [Frozen Round 1 study](round1/design.md)

<!-- R2 calculated tables -->

## Current operating points

The III-V generator at 1 AU weighs 899.21 kg and produces 213.89 kW gross or 207.41 kW at the internal bus. Its gross specific power is 237.87 W/kg. The earlier SYS reference was 322 kW. The 100 m feed table retains both loads. Wiring and cassettes weigh 355.81 kg including truss, with 49.78 kg of first-fill imported parts. Its optional rejector is priced separately.

### 100 m isolated feed

| Source kW | Meter kW | Cable heat kW | Contact W | Converter heat kW | Jacket K | Extra radiator kg |
| --- | --- | --- | --- | --- | --- | --- |
| 100 | 97.31 | 0.7 | 6 | 1.986 | 226.8 | 24 |
| 207.4 | 200.3 | 3.011 | 25.81 | 4.088 | 293.4 | 36 |
| 322 | 308.4 | 7.258 | 62.21 | 6.294 | 356.6 | 48 |
| 350 | 334.5 | 8.575 | 73.5 | 6.827 | 370.8 | 48 |

The selected customer stack uses 1,096.36 kg of COL host, including its four-metre electrical root and its own heat rejection. ARCH's dawn-dusk case leads the joint 20-year ledger. It delivers 15.660 GWh, consumes 1.364 GWh and first goes positive 1.51 years from build. Conditional commissioning requires 24.01 kg of imports per nameplate kW. Realized orbital growth is zero.

### Selected four-metre connection, owner-priced transport and operating regime

| Site | Life yr | Useful GWh | Input GWh | Net GWh | Years from build | Imported kg/conditional kW | Realized growth/y |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cap-off 0.55 | 20 | 16.46 | 26.31 | -9.849 | — | 108.3 | 0 |
| cap-off 0.65 | 20 | 16.46 | 32.93 | -16.47 | — | 133.6 | 0 |
| cap-off 0.82 | 20 | 16.46 | 42.99 | -26.53 | — | 172.1 | 0 |
| cap-off 0.88 | 20 | 16.46 | 46.15 | -29.69 | — | 184.2 | 0 |
| cap-off 0.94 | 20 | 16.46 | 49.12 | -32.66 | — | 195.6 | 0 |
| LEO | 20 | 10.12 | 1.364 | 8.752 | 2.112 | 24.01 | 0 |
| Mercury_peri | 20 | 3.499 | 14.73 | -11.23 | — | 59.21 | 0 |
| Mercury_apo | 20 | 4.504 | 14.73 | -10.22 | — | 59.21 | 0 |
| dawn-dusk | 5 | 3.92 | 0.8671 | 3.053 | 1.506 | 24.01 | 0 |
| dawn-dusk | 10 | 7.833 | 1.03 | 6.803 | 1.506 | 24.01 | 0 |
| dawn-dusk | 20 | 15.66 | 1.364 | 14.3 | 1.506 | 24.01 | 0 |

### Alternative ARCH rack, 100 kW electronics meter, common cost sensitivity

| Option | Installed kg | First-fill imported kg/kW¹ | 20 y useful GWh | 20 y input GWh | Net GWh | First positive yr² | Firm growth kW/y |
| --- | --- | --- | --- | --- | --- | --- | --- |
| integrated wired rack | 1,669 | 7.062 | 13.38 | 0.8255 | 12.55 | 0.7496 | 0 |
| near-Earth integrated rack | 1,669 | 17.52 | 10.1 | 0.8255 | 9.278 | 0.9926 | 0 |
| 100 m isolated feeder | 2,049 | 7.648 | 13.38 | 0.9787 | 12.4 | 0.9202 | 0 |
| 1 km connected RF | 2.699e+07 | 6.205e+04 | 13.38 | 1.524e+04 | -1.523e+04 | — | 0 |
| 1 km docked RF | 4.838e+07 | 1.115e+05 | 13.38 | 2.734e+04 | -2.733e+04 | — | 0 |
| 1 km free_flying RF | 2.818e+09 | 6.586e+06 | 13.38 | 1.6e+06 | -1.6e+06 | — | 0 |

¹ Denominator is conditional peak electronics kW. No unit has actually commissioned, so the corresponding measured kg/kW is undefined. In the near-Earth case all hardware is imported from Earth. The other cases use the component-level precision import fractions. ² From commissioning. Assume 5% spare mass, 0.5% annual throughput decline and component exchanges at their scheduled ages. The central hypothetical factory-plus-transport intensity is 300 kWh/kg. LEO uses the ARCH orbit duty; ring cases use 80%. Regional scaling presumes disjoint receiving cells with independent terminals and assumes their existing host supports are available. It is an optimistic cost floor. Full 5/10/20-year and intensity sweeps are in the output.

### LOG launch campaign, actual near-Earth comparator

| Route | Life yr | Load GWh | Launch + manufacture + recovery GWh | Net GWh | Positive yr from dispatch | Imported kg/average kW |
| --- | --- | --- | --- | --- | --- | --- |
| near_Earth | 5 | 2.695 | 2.927 | -0.2315 | — | 39.8 |
| near_Earth | 10 | 5.391 | 2.957 | 2.434 | 5.485 | 44.17 |
| near_Earth | 20 | 10.78 | 3.064 | 7.717 | 5.684 | 59.92 |
| near_Earth_100m | 5 | 2.695 | 2.969 | -0.2737 | — | 45.97 |
| near_Earth_100m | 10 | 5.391 | 2.999 | 2.392 | 5.563 | 50.34 |
| near_Earth_100m | 20 | 10.78 | 3.149 | 7.633 | 5.841 | 72.25 |

### ARCH meter with LOG transport-class energy sensitivity

| Site | Life yr | Load GWh | Input GWh | Net GWh |
| --- | --- | --- | --- | --- |
| LEO | 5 | 2.532 | 2.927 | -0.3948 |
| LEO | 10 | 5.06 | 2.957 | 2.103 |
| LEO | 20 | 10.12 | 3.064 | 7.052 |
| dawn-dusk | 5 | 3.92 | 2.927 | 0.9928 |
| dawn-dusk | 10 | 7.833 | 2.957 | 4.876 |
| dawn-dusk | 20 | 15.66 | 3.064 | 12.6 |

These are distinct procurement and dispatch scenarios. Dawn–dusk injection cost and inclination-specific availability remain unpriced in the combined stress. The LOG import denominator is average commissioned kW. ARCH uses nameplate kW. LOG’s dated pilot growth and the zero qualified rate are recorded separately in the JSON.

### Mission-specific freight and production, MERC campaign

| Orbit / transport | Generator kg in campaign | Imported kg/conditional kW | 20 y useful GWh | 20 y input GWh | Net GWh | First positive yr from build |
| --- | --- | --- | --- | --- | --- | --- |
| Near-Earth wired compute, Earth manufacture | 899.2 | 21.09 | 10.03 | 1.253 | 8.774 | 1.842 |
| Mercury parking orbit, cryogenic cargo | 899.2 | 54.48 | 3.433 | 13.53 | -10.1 | — |
| Mercury parking orbit, purified local LOX | 899.2 | 36.94 | 3.433 | 9.394 | -5.961 | — |
| Inner lane via parking and one-way SEP | 899.2 | 119.8 | 14.44 | 30.26 | -15.82 | — |

MERC’s own conditional founder-to-granddaughter growth is 11.2% per year in its dated scenario. BEAM books 0 commissioned kW/year and no receipt against that scenario. Positive energy in a flat transport-cost comparison cannot finance an unavailable freight path.

### Equal transmitter watts and physical receiver area at 5.8 GHz

| km | Geometry | Fill | Peak W/m² | Capture | Signed net W | Live area fraction |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | connected | 1 | 1.028 | 0.7947 | 216.6 | 0.1391 |
| 1 | docked | 0.6944 | 0.9038 | 0.4907 | 120.9 | 0.09151 |
| 1 | free_flying | 0.1111 | 0.5043 | 0.04616 | 2.089 | 0.01042 |
| 10 | connected | 1 | 0.01028 | 0.09671 | -5 | 0 |
| 10 | docked | 0.6944 | 0.009038 | 0.08277 | -5 | 0 |
| 10 | free_flying | 0.1111 | 0.005043 | 0.02985 | -5 | 0 |
| 100 | connected | 1 | 0.0001028 | 0.001028 | -5 | 0 |
| 100 | docked | 0.6944 | 9.038e-05 | 0.000903 | -5 | 0 |
| 100 | free_flying | 0.1111 | 5.043e-05 | 0.0005015 | -5 | 0 |

### Fixed RF layout challenge, including intercepted sidelobes

| km | Physical layout | Actual span m | Captured fraction | Signed net W | 201/401-grid change W |
| --- | --- | --- | --- | --- | --- |
| 1 | connected | 2 | 0.7998 | 218.8 | 3.014e-05 |
| 1 | docked | 2.414 | 0.6774 | 144.1 | 0.002615 |
| 1 | free_flying | 6 | 0.5827 | 43.13 | 0.006305 |
| 10 | connected | 2 | 0.09733 | -5 | 0 |
| 10 | docked | 2.414 | 0.08464 | -5 | 0 |
| 10 | free_flying | 6 | 0.03194 | -5 | 0 |
| 100 | connected | 2 | 0.001034 | -5 | 0 |
| 100 | docked | 2.414 | 0.0009123 | -5 | 0 |
| 100 | free_flying | 6 | 0.00058 | -5 | 0 |

The fill-factor model deliberately assigns no credit to sidelobes. An independent fixed passive mask model integrates the actual interfering lobes from four equal windows across the same field, including static phase dispersion and center-to-plane Fresnel curvature. At 1 km it recovers appreciable sidelobe power from the sparse geometry. The connected face leads both models. At longer distances the fields cannot pay even standby. The regional rack mass table uses the lower, core-only watts for sizing.

### Separated instrument meter, conditional incremental comparison

| Service | Source draw kW | Meter W | Useful GWh/20 y | Net GWh/20 y | Imported kg/kW¹ | First positive yr |
| --- | --- | --- | --- | --- | --- | --- |
| fixed regional 10 m field | 2.5 | 41.19 | 0.005511 | -0.3217 | 8,275 | — |
| fixed regional 40 m field | 2.5 | 234.8 | 0.03141 | -4.496 | 2.009e+04 | — |
| separated optical, BPP 2 | 20.83 | 1000 | 0.1338 | -9.914 | 1.047e+04 | — |
| separated optical, BPP 3.3 | 20.83 | 1000 | 0.1338 | -9.914 | 1.047e+04 | — |
| separated optical, BPP 5 | 20.83 | 830.1 | 0.1111 | -9.936 | 1.261e+04 | — |
| separated optical, BPP 6 | 20.83 | 615.5 | 0.08235 | -9.965 | 1.7e+04 | — |
| local 1 kW auxiliary solar kit | 0 | 1000 | 0.1338 | 0.1262 | 7.875 | 0.6738 |

For these instrument cases assume existing hosts, 80% duty, a 50% purchased mass share, marginal upstream generation at 150 W/kg, a 15 kg local 1 kW kit, 5% commissioning spares and two 30% refits at years 8 and 16. Local generation occupies approximately 5 m² at 200 W/m² net in sunlight. The 50 m optical receiver has 25 bays. Cabin spectral matching, packaging, heat delivery and low-flux IV can reduce every remote estimate to zero. The free-space optical case is at 14,960 km.

### One AU from source to 1 MW load, virtual warm optical receiver

| Hops | Width/hop km | Extraction | Capture | Source GW | Absolute spill GW | Tile + optics Mt |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 16.97 | live | 0.106 | 2.366 | 0.7405 | 1.603 |
| 1 | 16.97 | sleep | 0.106 | 2.269 | 0.71 | 1.603 |
| 1 | 16.97 | passive | 0.106 | 0.924 | 0.2891 | 0.4296 |
| 1 | 42.42 | live | 0.481 | 3.08 | 0.5595 | 10.02 |
| 1 | 42.42 | sleep | 0.481 | 2.22 | 0.4033 | 10.02 |
| 1 | 42.42 | passive | 0.481 | 0.8183 | 0.1487 | 2.685 |
| 1 | 169.7 | live | 0.8661 | 23.98 | 1.124 | 160.3 |
| 1 | 169.7 | sleep | 0.8661 | 2.986 | 0.14 | 160.3 |
| 1 | 169.7 | passive | 0.8661 | 1.036 | 0.04857 | 42.96 |
| 2 | 84.84 | sleep | 0.8661 | 14.03 | 0.6943 | 80.16 |
| 3 | 56.56 | sleep | 0.8661 | 85.79 | 4.346 | 53.44 |

### Hardware limits against absolute irradiance

| R1 reference | Launch per source W | Nominal peak W/m² | Single aperture bound | Coincident coherent bound | Accepted W |
| --- | --- | --- | --- | --- | --- |
| R1_compute_per_head | 9,963 | 434 | 772.1 | 3,088 | 0 |
| R1_station_RF | 1.711e+06 | 3,229 | 5,744 | 2.298e+04 | 0 |
| R1_1kW_optical | 4,944 | 215.4 | 383.2 | 1,533 | 0 |

### 17 m receiver, coupled tile temperatures and electronics

| External heat W/m² | Conversion gain | Signed output W | Coldest K | Hottest K | Live area fraction |
| --- | --- | --- | --- | --- | --- |
| 5 | 0 | -0.1445 | 177.6 | 300 | 0 |
| 5 | 0.75 | 720.4 | 177.6 | 300 | 0.1211 |
| 5 | 1 | 952.9 | 177.6 | 300 | 0.1211 |
| 45 | 0 | -0.1445 | 292.2 | 300 | 0 |
| 45 | 0.75 | 847.7 | 292.2 | 300 | 0.7128 |
| 45 | 1 | 1,134 | 292.2 | 300 | 0.7474 |
| 55 | 0 | -0.1445 | 300 | 300 | 0 |
| 55 | 0.75 | 846.8 | 300 | 300 | 0.7128 |
| 55 | 1 | 1,133 | 300 | 300 | 0.7474 |

A dark tile at 45 W/m² reaches 292.23 K. Holding 300 K needs 50.12 W/m². Under 55 W/m² total absorbed, a separate 13.27 m² absorber supplies 14.45 kW of heat over the field. The dark 1,800 s eclipse drops to 276.15 K; the ideal heat input to return to 285 K is 1.99 kWh before losses. A full 1 kW service interruption also requires 0.50 kWh at the customer. Thermal and electrical reserves are separate.

### Planetary surface contact comparison over the 35-day test

| Meter | Process W | Dark W | Horizon slant km | All masks, all-angle fraction | Mean available W | Mean served W | Storage loss kWh | Firm W |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Moon | 8000 | 1500 | 857.3 | 0.003056 | 0.5914 | 0.5914 | 0 | 0 |
| Mercury | 150000 | 2000 | 1,008 | 0.0678 | 3,391 | 3,137 | 194.4 | 0 |

### Owner workload sensitivity, 30 s steps and alternative horizon masks

| Site | Clearance deg | Coincident receiving fraction | Mean demand W | Mean served W | Battery loss kWh |
| --- | --- | --- | --- | --- | --- |
| Moon | 0 | 0.02541 | 7,266 | 1.796 | 0 |
| Moon | 10 | 0.003065 | 7,266 | 0.5931 | 0 |
| Mercury | 0 | 0.08997 | 1.214e+05 | 3,342 | 56.6 |
| Mercury | 10 | 0.0678 | 1.214e+05 | 3,324 | 56.6 |

For this second replay, MERC supplies productive hours by solar-cycle day. MOON supplies assay hours per month, divided over calendar days. The test places them early in each day and does not claim an exact observed job sequence. The lunar horizon uses the tallest sampled split-field LOLA horizon in each azimuth bin, plus the indicated minimum clearance. Mercury uses an unsurveyed angular clearance sensitivity.

Moon local generation is 102.09 kW. The assay meter is 8.00 kW, the separately listed steady process increment is 9.50 kW, site peak including recharge/ramp is 54.40 kW, and survival is 1.50 kW. Mercury's customer requests 150 kW. MERC’s 96.77 kW locally made silicon supply option yields +0.431 GWh net at five years and +0.139 GWh net at twenty years. Its first payback occurs after 2.08 years. The owners’ complete local alternatives and the factory-specific boundaries are in the JSON.

The GEO receiver needs 3.497 km² or 34,966 bays. At assumed parcel/EPC rates of $8, $30, $100 and $22 per square metre for land, civil works, hardware and wiring respectively, plus $1.5M fixed, the site costs $560.9M (0.5–2× range). The assumed chain needs at least 7.87 MW of GEO source DC and 25.26 MWh stored for 24 h loss. The selected Earth route has zero active links.

### Spectral comparison, 85% capture and ideal reference product

| Mode | Wavelength m | DC→beam | Intercept→DC | Conditional DC→DC | Ideal DₜDᵣ at 1 AU m² | 90% coherence rms path m | Equivalent time s |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S | 0.1224 | 0.7 | 0.72 | 0.4113 | 5.492e+10 | 0.006321 | 2.109e-11 |
| C | 0.05169 | 0.55 | 0.65 | 0.2917 | 2.32e+10 | 0.00267 | 8.907e-12 |
| Ka | 0.008565 | 0.42 | 0.5 | 0.1714 | 3.844e+09 | 0.0004425 | 1.476e-12 |
| W | 0.003189 | 0.3 | 0.4 | 0.09792 | 1.431e+09 | 0.0001648 | 5.496e-13 |
| IR_comparison | 1e-06 | 0.35 | 0.35 | 0.09996 | 4.488e+05 | 5.166e-08 | 1.723e-16 |
| green | 5e-07 | 0.22 | 0.3 | 0.05386 | 2.244e+05 | 2.583e-08 | 8.616e-17 |
| IR_selected | 1.064e-06 | 0.35 | 0.35 | 0.09996 | 4.776e+05 | 5.497e-08 | 1.833e-16 |

S, C, Ka and W correspond to 2.45, 5.8, 35 and 94 GHz. The Goubau parameter for circular areas is τ = √(AₜAᵣ)/(λL) = πDₜDᵣ/(4λL). The ideal uniform circular pupil gives DₜDᵣ = 3.00021 λL at 85%, τ = 2.3564. The broadened and displaced guard gives 5.33028 λL. At 5.8 GHz the ideal 100 km and 1 AU products are 15,508 m² and 2.32 × 10¹⁰ m². The JSON contains the full 0.01–1.5 AU grid. Constant-efficiency spectral comparisons exclude housekeeping, weather and measured device curves.
