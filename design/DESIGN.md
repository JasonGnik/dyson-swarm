# Jason King’s stellar engine · engineering reference

**November 27 decision. Case S v5 is the conditional engineering reference.** Opposed mirror facets on the solar rotation axis give 4.484 × 10¹⁷ N fresh and 4.372 × 10¹⁷ N aged. The two models leave 87.9% and 80.7% meridional steering reserve. Across the sampled Earth positions they need 0.85–3.45% direct-disk attenuation to match incident power. The 34.25° mission rim gives 46.61–47.21 Myr across a fixed 4.37 ly with ideal braking. The full stock is 5.987 × 10¹⁹ kg. Fifty-year structural life, five-year surface renewal, 99.9% panel recovery and 99.99% skin recovery are assumptions. At the assumed environmental loss the ten-million-year bill is 0.736 Mercury masses of ore. Deployment, service under load, surface loss and climate response remain open. [Engineering release](review1127/ENG.md) · [Service evidence](review1127/FILM.md)

Current engine evaluation covers 113 checks, with 87 PASS, 0 FAIL, 8 WARN and 18 KNOWN_LIMIT. [Current results](evals/results.md) · [Changes and open tests](review1127/INT.md)

## V3 neutral-vane comparison

**Verdict. Case S, the photon statite cap, is the primary and only credited engine.** A slotted mirror cap on the ecliptic north side of the Sun sends more light south. The escaping light carries momentum. The Sun and cap recoil north together. The model gives **3.865 × 10¹⁷ N** of thrust and **1.944 × 10⁻¹³ m/s²** of acceleration. R and R0 are retired. R_RF is a research experiment with zero credited thrust. C is an ideal comparator. [Case ledger](calcs/out/03_cases.json) · [Plain-language account](EXPLAINED.md)

## V3 cap and Earth shade

| Design quantity | Adopted value | What it means |
| --- | --- | --- |
| Geometry | 75° north polar rim at 0.688 AU | Radial panels face the Sun. The axis is closed. Equatorial planets can see the solar disk. |
| Segments | 1 km squares on 1.1 km centers, 82.64% fill | About 4.077 × 10¹⁶ panels cover 4.077 × 10²² m². |
| Optics | 2 mrad slope RMS per axis, 0.1 mrad pointing RMS per axis | With local solar reradiation, 55.33% of reflected light hits the Sun again. Some light misses the limb and escapes south. |
| All-up supported hardware and ballast | 1.83–2.04 g/m² all-up, mean 1.934 g/m² | Each ring needs a different mass per area to hover. The equilibrium cap mass is 7.886 × 10¹⁹ kg. |
| Heat | 357.7 K peak, 400 K limit | The trace includes infrared exchange between panels. |
| Earth before shading | 1.194× bare sunlight directly, plus 0.032105 bare Suns in cap infrared | The total is 1.22656 times the bare Sun’s irradiance at the equatorial Earth observer. |
| Earth L1 shade | Block 18.97% of the brightened solar disk | The bolometric design requires 4.953 × 10¹³ m² of shade with mass 2.080 × 10¹¹ kg. |

Sunlight pushes each panel outward. Gravity pulls it inward. Matching radial forces permits static support. Heat arriving from adjacent panels also pushes sideways. Holding the slot requires trim and disturbance recovery. The adopted slope gave the most thrust of the four settings tested. More light escaped south, the film ran cooler, and Earth needed less shade. The shade attenuates the solar disk. Heat from both faces of the extended cap still reaches Earth. Matching total incident power leaves the spectrum, climate response and shade control open. [Cap and shade ledger](calcs/out/01_mirrors.json) · [Slope trade](sim/out/statite_cap_v3.json) · [V11 results](v3/V11_STATUS.md)

![Photon paths, recoil, Earth sightline and L1 shade. The illustrated jet opening is optional.](engine/diagrams/out/01_photon_cap.png)

## How far the push goes

| Continuous polar push | 1 Myr | 10 Myr | 100 Myr |
| --- | ---: | ---: | ---: |
| Displacement from the Sun’s unforced path | 0.0102 ly | 1.023 ly | 102.3 ly |

These are straight-line displacements at constant solar mass and sustained cap thrust. For the **Alpha Centauri fixed-displacement benchmark**, the design narrows the rim to 35.103° to preserve planetary sightlines on the tilted axis. Its own ray trace gives 1.120 × 10¹⁷ N. Equal push and brake legs cover 4.37 ly in **54.3 Myr**, ending at rest relative to an unforced Sun. The model reverses thrust instantly. A rendezvous needs a moving target, Galactic dynamics, a physical cap reversal and a retuned shade. [Polar displacements](calcs/out/03_cases.json) · [Mission-rim trace](calcs/out/alpha_cap_trace.json) · [Push and brake calculation](calcs/out/04_planets.json)

**All eight planets pass the thrust-only screen.** Neptune’s change in orbital eccentricity sets the closest approach to the limit in each polar run and in the sampled brake pair. It uses 0.373% of the eccentricity limit at 100 Myr and 5.007% on the brake pair. The allowed fraction is 70%. A separate conservative bound that includes coast gives 30.91% on the brake pair, set by Mars. The sampled Kuiper belt orbits at 30 and 50 AU stay bound. For the distant Oort cloud, the separate comet experiment suggests about 100× as many passages inside 1 AU as its tide-only control. The fraction ejected is unknown. [Thrust-only screens and minor bodies](sim/out/v3_checks.json) · [Conservative mission bound](calcs/out/04_planets.json)

## Engine design loop

The comparison counts momentum that escapes the Solar System. A gas engine must lift gas out of the Sun’s gravity, leave it moving, and send it in the right direction. For northward recoil the exhaust must escape south. The cap yields **3.3 × 10⁻⁹ N per first-pass sunlight watt intercepted by its active film**. Each active trial below names the point where it counts power. Delivered watts already exclude upstream losses. [Power comparison and assumptions](evals/results.md#engine-loop) · [Diagram guide](engine/diagrams/README.md)

| Mechanism tried | Modeled efficiency or push per watt | Why it earns zero mission thrust |
| --- | --- | --- |
| Passive photospheric heating | 3.12 × 10⁻⁸ to 5.90 × 10⁻⁶ of delivered light goes to binding work. The saved thermal case has zero terminal speed and zero credited escaping push. | The Sun fills a finite angle in each mirror. Its reflected image cannot supply the required spot brightness. Most heat leaves as radiation. [Thermal sweep](sim/out/hotspot_lift.json) · [Lift comparison](v3/out/lift_compare.json) |
| Laser heating | At the reference power, low and central escape efficiencies are zero. The favorable trial reaches 0.394%. The favorable grid maximum is 0.5359% and 8.47 × 10⁻⁹ N/W of incident laser power. | The positive branch needs an imposed hot, compressed layer. Quiet-start atmosphere runs found no sustained extra escape. Even the grid maximum gives only 2.12 × 10⁻⁹ N/W of intercepted sunlight at the upper trial delivery efficiency. [Laser study](engine/lift_laser/REPORT.md) · [Atmosphere runs](engine/atmos/REPORT.md) |
| Radio free-free heating | The early 200 MHz slab gives 11% delivered-to-lift efficiency centrally. At 0.914 GHz a conditional solution gives 28.16% and 4.16 × 10⁻⁷ N/W delivered. At 3 GHz and 30 MW/m² the quiet start gives 3.79% and 4.95 × 10⁻⁸ N/W delivered. The hot start reaches 25.84%. | The slab runs out of gas. The 0.914 GHz layer needs 238× its assumed depth. Neither 3 GHz grid resolves the layer that feeds the wind. The runs use a prescribed gas reservoir. [Early comparison](v3/out/lift_compare.json) · [Radio study](engine/lift_em/REPORT.md) · [Atmosphere runs](engine/atmos/REPORT.md) |
| Cyclotron heating and magnetic rings | The tested external resonant modes give zero additional lift at the required depth. The local ion or wave launcher has a central efficiency ceiling of 0.00276 per receiver watt. The pulsed ring gives at most 0.00358 in the favorable magnetic-cycle estimate. | The external waves turn back. The local launcher runs short of ions. A static field can redirect existing wind. A moving ring must pay to reset the hardware each cycle. [Magnetic trials](engine/lift_em/REPORT.md) |
| Ideal Alfvén driving | An imposed outward wave at the coronal base gives 0.843 W of extra escape work and 1.37 µN of push per added basal wave watt. | This is the best wind response tested. It starts with the wave already in place. The wind model misses the observed low-coronal damping profile. [Wave study](engine/alfven/REPORT.md) |
| R3a Alfvén antenna | The favorable single-pass model turns 53.1 kW electrical into 0.070 W outward at the base. Bus-to-base efficiency is 1.32 × 10⁻⁶. The result is 5.14 × 10⁻¹⁴ to 1.28 × 10⁻¹³ N/W of intercepted sunlight. | Most of the local wave power fails to return in the useful band. Even this estimate assumes no turbulent damping and the ideal wind response. The available open flux also limits scale. [Actuator study](engine/alfven_antenna/REPORT.md) |
| Catch station or direct escape | For the same already-unbound stream arriving at 100 km/s, direct escape gives 7.459 × 10¹⁶ N. Catching it gives 2.706 × 10¹⁴ N. With ideal upstream lift the rates are 3.85 × 10⁻⁷ and 1.40 × 10⁻⁹ N/W delivered, respectively. | Letting that stream go gives **275.6×** the push. The catcher sends most of the mass back. The loaded station fails the one-hour restart. Both options require a directed feed. [Station study](engine/station/REPORT.md) · [Mass and momentum budget](engine/station/out/station_mass_budget.json) |
| Orbiting tug ring | With complete capture the ring gives 0.155 µN/W delivered for lift and propulsion together. The matched light-frame hover case gives 0.138 µN/W. | A shut-down tug can coast. In operation, the accelerator heads and power processors alone need 255× the mass the chosen orbit can support. A polar stream also misses the low-latitude intake. [Tug study](engine/tug/REPORT.md) · [Tug ledger](engine/tug/out/ledger.json) |

**Case S wins because the same ray trace accounts for intercepted sunlight and net escaping momentum, with no gas supply or remote power link.** Some modeled winds give more push per delivered watt. None has a demonstrated path from collected sunlight to sustained, directed extra escape. The next research path is **GHz free-free heating of an open south-polar flux tube**. Resolve the layer that replenishes the gas. Let the gas escape. Compare its signed momentum far from the Sun with a matched, unpowered tube at an irradiance the hardware can deliver. [V10 decision](v3/runs/V10-last.md) · [Atmosphere study](engine/atmos/REPORT.md)

![Where the energy goes when an engine tries to lift gas](engine/diagrams/out/02_lifting_gas.png)

![Power delivery, wind and alternative gas paths in the active research cases](engine/diagrams/out/03_active_lift_flow.png)

![Power boundaries and shutdown paths of the station and tug options](engine/diagrams/out/04_station_and_tugs.png)

![Push per intercepted sunlight watt, including the engineered wave actuator](engine/diagrams/out/05_push_per_joule.png)

![Engine loop verdict and conditional performance of the active trials](engine/diagrams/out/06_loop_verdict.png)

## DS-10 power interface v3

**Firm propulsion demand and installed remote supply are both 0 W.** S uses sunlight directly. The earlier request to size a wave-powered thrust upgrade was withdrawn. The optical, coronal RF and station-bus ports have zero firm load. DS-10 has no station hover feed, tug service or propulsion-scale RF allocation. Keep traffic clear of the cap shell. Its baseline axial opening is 0°. A future active configuration may reserve a 5° opening. At the adopted slope that costs 1.077% of thrust. [Interface decision](v3_STATUS.md) · [Power ports](engine/alfven_antenna/out/engine_interface.json) · [Hole re-trace](calcs/out/01_mirrors.json)

The sole optional request is an antenna test article at 6 solar radii. It would receive 177 kW of optical power during southern passes, about 28.5 kW orbit-average. The beam would approach the shaded receiver off the Sun line and outside the 5° axial corridor. The interface specifies a 4–100 MW/m² solar exposure band for near-Sun receiver designs. This experiment has no committed beam service. [Antenna interface](engine/alfven_antenna/out/engine_interface.json) · [Interface v3](v3_STATUS.md)

## What the station and traffic simulations solved

For a **future active engine only**, the dry station simulation at 0.4 AU survived all 11 listed cases at both archived R and R0 operating points. It pairs each primary channel with its return channel. A local interlock trips both within 1 ms. Ten active pairs and two spare return modules give 20% return reserve. Shared feed or bus loss puts both jets off and the station coasts. The suite includes nominal operation and overlapping faults. The later loaded station cannot recover from the one-hour outage with that control law. [Fault histories](sim/out/station_fault.json) · [Loaded restart](engine/station/REPORT.md)

Attaching the radiator mass to the old R station needs 2.82× the available jet power even with its primary jet off. The station study moves the warm and hot radiators to separate, locally supported platforms. Each platform needs a heat path and a force to hold its position. Their combined heat transport, support and fault response still need a working demonstration. [Hover simulation](sim/out/station_dynamics.json) · [Radiator design](engine/station/REPORT.md)

The traffic simulation places one orbital plane at each occupied radius. The bands span 0.23–0.30 and 0.48–0.68 AU. Phase-locked 1 km tiles on a 1.6 km pitch give zero nominal crossings and 10.231% expected unique interception of point-source light. The screen assumes active slot control. A day edge-on can leave a tile more than a million kilometres from its assigned radius. The deployed 5 km research antenna needs its own clearance study. [Traffic geometry and outages](sim/out/traffic_lanes.json) · [Fault-envelope review](v3/runs/V10-last.md)

## Deployment, materials and remaining limits

| Review item | What the design establishes | What remains open |
| --- | --- | --- |
| B1 · Deployment **BLOCKING OPEN** | Bare sunlight supports 1.4547 g/m². The 11-stage infill model assumes complete dry panels at or below 1.42564 g/m². It adds removable ballast as recycled light grows. Every sampled stage has static support. | Weigh film, vanes, structure and controls together. Demonstrate ballast transfer, transient control and unloading when recycled light disappears. |
| B2 · Earth spectrum | Direct sunlight plus infrared from both cap faces sets the 18.97% shade requirement. | Trace the shade through its orbit, including self-shadow, pressure and spectral transmission. Establish the climate response to the changed spectrum. |
| B3 · Film life and recovery | **50 yr whole-panel service life and 99.9% usable retired-stock recovery are UNVERIFIED REQUIREMENTS.** The minimum recovery to fit one Mercury mass in 10 Myr is 99.8017% at that life. At the required 99.9%, initial stock plus replacements cost 0.505 Mercury masses of ore in the first 10 Myr. Zero recovery costs 502.9. | Qualify optical and mechanical life. Measure how much retired material can be collected and remade into usable panels, and charge the energy and losses. |
| M2 · Planet dynamics | The thrust-only screen passes. | Integrate the distributed cap’s own gravity on the planets. Bound the difference between forced and free orbits and test epoch and timestep sensitivity. |
| M4 · Comparator C | The saved ideal comparator spends the Sun’s luminosity on lifting gas. | Charge terminal jet energy as well as binding work on the same power ledger. Compare signed escaping momentum at the same collecting area and duty cycle. |
| M5 · Fault envelopes | The dry station survives the modeled trips. The prescribed tile orbits clear one another. | Test loaded hardware, independent and shared failures, beam decay, inlet momentum and containment after slot control fails. |

The factory model carries 8.301 × 10¹⁹ kg of stock including reserve. At the required film life it turns over 5.261 × 10¹⁰ kg/s. Tight and relaxed ore scenarios reach stock and checkout in 92.86 and 77.99 yr. The logistics model ends at a circular parking orbit. Cap production costs 7.988 × 10²⁷ J under the inherited processing assumptions. Polar placement, shade production energy and flight commissioning remain open. [Deployment schedule](sim/out/statite_cap_v3.json) · [Logistics](calcs/out/05_logistics.json) · [Energy](calcs/out/06_energy.json) · [Stock and ore](calcs/out/07_build.json) · [Review](v3/runs/V10-last.md)

## CAD handoff

The reviewed v4 gallery shows the v3 neutral-vane cap, its Earth shade, the Moon manufacturing campus and the separate research station. The serviceable v5 panel is still a design candidate. The old lifting architecture is archived under `cad/v3/`. [Release guide and readbacks](cad/v4/README.md)

![Reviewed engine and industrial hardware atlas, v3 optics](cad/v4/renders/overview_sheet.png)

The pre-review v3 snapshot has 106 checks, 81 PASS / 0 FAIL / 8 WARN / 17 KNOWN_LIMIT. See the [review baseline](review1127/baseline/engine_results.md), [current evaluation](evals/results.md) and [v4 gallery](cad/v4/README.md).
