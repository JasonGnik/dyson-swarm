# Round 3 architecture drawing and power-flow handoff

Draw two populated equatorial bands around a closed northern photon cap. The dense image is a conditional reference design, with a dated sparse Mercury industrial sequence in an inset. The interplanetary electricity service has zero installed transmitters. [Authoritative geometry and powers](../out/dense_reference.json) · [Interface option](../out/engine_interface.json)

## Hero view and scales

In the physical model set 1 AU = 1 model unit and keep the v3 cap at 0.688 AU, colatitudes 0–75°, 82.64% occupied. Draw 0.87–0.94 and 1.08–1.32 AU bands extending ±12° from the cap's equatorial plane. Use 12 representative traces per band. Their thickness is symbolic. The Earth–Moon system is at 1 AU in the gap and Mercury's industrial source assets are at 0.65 AU in a separate historical layer. The solar radius is 0.0046505 AU. Show a 5° axial outline through the closed cap as a reserved volume. Draw a dashed optical research connection from the 0.65 AU lane to the southern 6 R☉ article and a separate thin historic northern proposal. Use distinct legend entries for installed wired routes, optical tests and surface freight. Keep Moon/Mercury/Earth remote beaming links dashed and annotate 0 W. Two alternative panels should carry the v3 and V11 metrics below.

| Cap finish | First photospheric share ± 1σ | Generator/load pairs | Installed Mercury masses | Along-track pitch m | Δ north thrust, N ± 1σ | Earth SW / IR over bare Sun |
|---|---|---|---|---|---|---|
| Requested interface v3 | 0.1006 ± 0.0002127 | 4.931e+19 | 0.3682 | 62.63 | +7.277e+15 ± 1.683e+14 | 1.338 / 0.3655 |
| Parent V11 2 mrad | 0.1 ± 0.0002121 | 6.29e+19 | 0.4697 | 49.09 | +8.336e+15 ± 1.688e+14 | 1.079 / 0.3781 |

Use an orthographic pole-oblique hero and a meridian cutaway at equal AU scale. Solar and cap radii remain at 1×. Show the Moon orbit at 15× its separation in a separate Earth inset; do not translate that exaggeration into Earth–Sun geometry. For a 2.64 AU-wide drawing rendered at 2400 px, use a 6 px generator glyph. A 63 m vehicle then has about 1.57 × 10⁷ graphical magnification. Show no literal strings or rigid structures between free-flying rings. Show solar and beam paths on different layers.

## Exploded and cutaway views

Explode the bands along the cap axis for the count view, with a scale-break mark and their true radii repeated. Ring labels are 654,490,684 and 2,243,968,060. A true-scale local inset uses metres, with 16 m between orbit radii, 62.63 m along track for v3 and 49.09 m for V11. Place x cross-track, y along-track and z toward the Sun. Show a full-swept outline at loss of attitude. Use the true 28 m along-track rack extent and the ±6 m nominal control envelope.

Instance COL's single localized generator and compute host per occupied position. Its four 6.25 × 25 m Si wings total 625 m². Show two 13 × 6 m processor leaves edge-on to the Sun, eight 3 m square Al vane foils on tip rails at x = ±29.5 m and y = ±3.2/±9.8 m, and two Mg propulsion pods at z = ±5 m. Draw one 1.6 × 1.4 × 0.95 m hub, four 3.40 × 1.70 × 1.70 m shipping rack envelopes per regional localized pair in the delivery inset, and inset the 4 m electrical host feeder. Label 1,368.67 kg generator plus 1,096.36 kg host. Link the per-SKU count, material, mass and dimensions in the exploded drawing BOM. Layer ornaments and lane boundaries carry zero material mass. [COL generator parts and localized bill](../../collector/out/industrial_generator.json) · [COL exact part placement](../../collector/notes/cad_spec.md) · [Reference shipping](../../mercury/out/mercury.json)

The southern test article sits at 0.02790 AU. Use a separate 6 R☉ inset with 1 R☉ per scale bar and an additional metre-scale cutaway. Draw the 20 km spine, two 3 km contact radii, refractory shield, off-Sun 16.09 m² active receiver, 416.75 m² radiator, cold side and its incoming optical port. One BEAM budget coupon shows the 250 kg 0.430 × 0.808 × 0.900 m laser cabinet, 195 kg 5.4 × 5.4 × 2.2 m passive assembly, 58 kg metrology, 32 kg conversion, 40 kg coolant skid, nine 2 × 2 m panels totaling 108 kg, and 23 kg brackets/harness. Use the exact component materials and envelopes in the linked BOM. Source hardware totals 706 kg per optional package, zero per selected compute pair. [Optical package dimensions](../out/engine_interface.json) · [Complete R3a article hardware](../../../engine/alfven_antenna/REPORT.md)

## Sankey source data

This panel represents the first unique PV sunlight in the 10% v3 scenario. Use watts internally. Widths at each split sum to the upstream width. The receiver optics, vanes, cap IR and recurrent scattered light have separate boundaries. The regulator and rack calculations include secondary heating. Only the first primary share is allocated to the plotted useful power.

| Edge | Online W |
|---|---|
| photospheric_first_W | 3.852e+25 |
| reflected_SW_W | 5.393e+24 |
| absorbed_W | 3.313e+25 |
| PV_heat_and_curtailment_W | 2.893e+25 |
| dispatched_cell_W | 4.201e+24 |
| generation_distribution_loss_W | 1.147e+23 |
| regulated_bus_W | 4.086e+24 |
| hotel_feeder_conversion_W | 3.61e+23 |
| compute_online_W | 3.725e+24 |
| beams_W | 0 |
| orbital_factories_W | 0 |
| engine_W | 0 |
| Earth_W | 0 |
| compute_final_heat_W | 3.725e+24 |

Split sunlight into reflected and absorbed. Split absorbed into PV heat/curtailment and cell electricity, then split each electrical boundary into losses and its downstream meter. Return compute power to heat as a final serial edge. Zero-width remote allocations get text labels. A buyer-duty and aging sensitivity applies the sparse MERC lifetime factor 0.8151 to online useful watts, yielding 3.036e+24 W at compute. Additional curtailment moves to waste heat. This simple dispatch transfer does not qualify dense service. Show the physically bounded peak in a separate panel with 2.721e+12 W at the compute meter, local factory generation drawn from its own source, and zero remote beams. [Machine-readable edges](../out/dense_reference.json) · [Dated operating points](../out/capture_calendar.json)

---

# Swarm architecture drawing package, Round 2

The primary rendering follows electricity from a replaceable wing through a short cable to an attached compute tile. Place the vehicle in Earth orbit and give a second, heliocentric view to the industrial lane and photon cap. Depict the selected, dated alternative and rejected optical pilot as separate configurations. A line between Earth and Mercury in the primary view denotes cargo movement only.

## Hero, system scale and customers

Use the Sun as the origin, ecliptic north +Z, distances in AU. Show a linear 2.6 AU field with an orthographic camera at (2.8, −4.3, 2.0) AU looking at (0, 0, 0.06). Put the Sun at its true 0.00465 AU radius, or label the optional ×4 enlargement. Display Mercury and Earth as ×150 radius markers; lunar orbit goes in the Earth inset. Draw empty reserved rings at 0.54–0.56, 0.64–0.66 and 0.82–0.94 AU in thin gray. A single deployed pair should be a labeled point or a ×2 million display glyph. Never thicken a reserved orbit until it looks like a populated torus. Show 8° sample rings and the 12° envelope, phase origin, ascending node, protected five-degree north cone, and the 0.688 AU cap's 75° rim. Color the actual occupied population according to the chosen year and scenario in the JSON. Keep dates attached to cargo serials. Use dashed connectors for the terrestrial-origin freight to Mercury and optional onward ring insertion. Show independent local-power symbols at both surface factories, and a 0 W label at each external engine, Earth-grid and surface-power port. Wireless research appears on its own overlay.

The Earth inset shows the selected 550 km dawn–dusk orbit and the terrestrial shadow for two solstices, with orbit normal, sunlight, atmospheric ram and disposal-to-120 km-perigee directions. Preserve true radius and altitude in the close-up. Place the LOG near-Earth article on its separately specified orbit. Draw the shade in a third scene viewed along the Earth–Sun axis, 1.85 million km ahead of Earth with physical disk radius and off-axis cap IR as dimensioned in the table. The shade consists of distinct 0.60 m equivalent optical flyers from the parent study, each with 0.28274 m² area, 1.188 g mass at 4.2 g/m². Do not render a load-bearing solid screen. The graded cap uses 1 km panels on a 1.1 km pitch. Use eight ring-color bands to display the 64 graded loading bins. Include a procurement-film failed-hover inset and separate 5° cap-hole option. All geometry represents scale or allocation; no qualified continuous screen exists. [Selected orbit](../out/dawn_dusk.json) · [Dated assets](../out/architecture.json) · [Cap and shade](../out/photon_transport.json)

## Exploded flight article and cargo handoff

Use COL origin and deployed frame for mechanical geometry. Instance every installed generator and user line from the assembly table below. Each register line carries count, real dimensions, material code, line mass and material recipe. Use three 3.4 × 1.7 × 1.7 m outer shipping rack envelopes from the COL packing sheet. Label manifest rack numbers and show folded dimensions as given by COL. Add a section along each mechanical restraint and the isolating service connector. In the deployed view show four 6.25 × 25 m wings, the series strings and bypass groups, wing thermal spring release, MPPT cassettes and fins, hub avionics, the short 1 kV root, two 48 V distribution trunks and the two 78-tile customer leaves. Use one color per electrical voltage rail, separate from heat flow. Call out the pressure/working state of the two xenon vessels, tank valves, wheel axes and thrust gimbals. Actual numbers and masses come from the selected variant. The 25 m equivalent square is an area descriptor. Use the true deployed span in the close-up.

In the factory logistics plate, show the generator and rack as distinct serials joined in one payload before power commissioning. Label arrival, checkout and retirement. Draw the optional 100 m BEAM feeder only for the separately priced standoff use case. For the LOG 192 m² service-rack alternative, instance ARCH's 24 heat-pipe bays in two banks. Each bank uses twelve 2 × 4 m panels, arranged as two tiles across and six four-metre stations along, on paired 24 m spines. Offset the bank root away from the wing hinge sweep. Show the 3 m feeder and insulating standoffs, and verify that extremities remain within the 60 m allocated flight radius. Keep its 156 m² dry-rack alternative on a different sheet. The old 53 m optical receiver is an archived comparison. [Alternative rack and per-part masses](../out/service_host.json) · [Generator geometry](../../collector/notes/cad_spec.md) · [Cargo geometry](../../logistics/notes/cad_spec.md)

## Cutaway and detail

1. Section one active 1 m² compute tile at true 1.2 mm faceplate thickness with 64 packages. Explode the 20 × 20 × 3 mm silicon package, copper/TIM spreader, perforated local power board, ribs, keyed clips and front/rear emitting surfaces. Label the plate and junction temperatures from the selected COL operating point, dry conduction path and separate converter fin.
2. Show one generator cassette, diced active cells, cover slips, bond pads, dielectric, serpentine traces, bypass diode and insulation. Detail actual sheet gauges; any enlarged layer uses a separate ×1,000 vertical scale. Include nominal canted wings, quarter-wing jam, spring-feather and failed normal/open position. Label heat inputs from photosphere, cap IR and nearby warm equipment on their actual faces.
3. Show a true-scale 4.5 km formation slice with three nominal centers 2 km apart, 60 m allocation spheres and 940 m half-slot excursion limit. Overlay the faulted trajectory from the time-domain experiment. Add a radial/along-track axis triad and indicate the orbital distance separately. Fragment symbols represent an assumed count and residence time. Clearance does not imply collision recovery.
4. Show solar-lane planes and Mercury transfer arcs cutting through the lower-latitude equatorial gap of the cap. Depict the active station and Alfvén platform as optional energy-boundary symbols in the north, outside the axial corridor. Draw no active link from the wired pilot to them.

## Two power-flow plates

The first Sankey uses actual watts at the reference daylight operating point. Show incident photospheric power, reflected solar power, secondary radiance, net PV heat, extracted DC, each distribution loss, generator-local electrical load, 100 kW of useful processor power and the heat subsequently dissipated in the rack. Pair the source and receiver sides of the internal IR exchange, without counting them as new external power. Explicitly label available maximum-point DC and unextracted capability. Open-circuit capability goes back to panel heat. There is no independent optical host, heater or separately counted 100 m cable in this assembly. The second plate uses cumulative GWh over five, ten and twenty years, material/launch inputs in a separate inlet, repair and refill at their dated years, and rail energy only at the outlet. Give firm service zero a visible label. Solar exposure at Earth is an irradiance ratio and belongs on the cap plate rather than the electrical flow.

<!-- R2 numerical results -->

### Instance, material and mass register

Label 1995.57 kg installed and 309.45 kg of separate packing. Use 97.59° inclination in the 550 km inset. For the case with 0.3 SW albedo and 80% exclusion, draw an equivalent shade radius of 6171.2 km and label 5.025e+11 kg.

| Assembly | Component | Material | Dimensions/unit | Count | Each kg | Line kg |
|---|---|---|---|---|---|---|
| Generator | Diced active cells | ELO | 60 × 60 mm; Si 60 µm; supported ELO 20 µm nominal at 132 g/m²; CIGS/perovskite deposited stack 2.5/3 µm nominal | 160000 | 0.0004752 | 76.032 |
| Generator | Segmented cover slips | glass | 61 × 61 × 0.050 mm | 160000 | 0.00045582 | 72.932 |
| Generator | Blanket carrier | PI | 1.25 × 5 m × 25 µm | 100 | 0.22188 | 22.188 |
| Generator | Cell bond pads | epoxy | 60 × 60 × 0.020 mm | 160000 | 8.28e-05 | 13.248 |
| Generator | Rear dielectric emitter | coating | 1.25 × 5 m × 12 µm | 100 | 0.11625 | 11.625 |
| Generator | Serpentine traces | Cu | 65 × 1.6 × 0.06 mm; two per cell | 320000 | 5.5848e-05 | 17.871 |
| Generator | Bypass dies with bonds | board | 4 × 4 × 1 mm; one per two cells | 80000 | 4.5e-05 | 3.6 |
| Generator | String blocking and fuse | board | 18 × 8 × 3 mm; one per string | 2000 | 0.0009 | 1.8 |
| Generator | Cassette strain relief and latch | Ti | two 120 × 20 × 3 mm perforated rails and cleats | 100 | 0.095 | 9.5 |
| Generator | Fold hinge tapes | PI | 0.015 × 1.25 m × 0.12 mm; eight per cassette | 800 | 0.0032 | 2.56 |
| Generator | Wing longitudinal tube segments | CFRP | 2.5 m × 100 mm OD × 0.8 mm wall; twin per wing | 80 | 0.99727 | 79.781 |
| Generator | Deployable battens | CFRP | 6.25 m × 35 mm OD × 0.55 mm; two 3.125 m nested halves | 24 | 0.59525 | 14.286 |
| Generator | Keyed sleeve and captive pin | Ti | 130 × Ø102 × 0.7 mm split perforated sleeve | 80 | 0.088 | 7.04 |
| Generator | Perimeter tension cable | steel | 3 mm diameter × 25 m | 8 | 1.3784 | 11.027 |
| Generator | Cross ties | CFRP | 2 mm diameter × 6.25 m | 24 | 0.032 | 0.768 |
| Generator | Spring takeup and load cell | board | 120 × 70 × 55 mm with 80 mm stroke | 16 | 0.35 | 5.6 |
| Generator | Wing root gimbal and bearing | Al | 0.50 m dia × 0.18 m machined ring | 4 | 5.5 | 22 |
| Generator | Cant motor encoder and fail-feather spring | magnet | 0.18 × 0.14 × 0.12 m | 4 | 2.4 | 9.6 |
| Generator | Deployment drums brakes and ratchets | Al | Ø0.24 × 0.32 m | 8 | 1.8 | 14.4 |
| Generator | Hub yoke and panel frames | Al | 1.6 × 1.4 × 0.95 m six 2 mm ribbed faces, lightened | 1 | 34 | 34 |
| Generator | Grapple sockets and mating guides | Ti | Ø0.08 × 0.14 m hollow 4 mm wall | 8 | 0.46 | 3.68 |
| Generator | Cassette edge jumper plug | board | 45 × 25 × 12 mm double break | 100 | 0.037 | 3.7 |
| Generator | Tether points guide saddles fasteners | steel | Ø12 × 45 mm equivalent per station | 400 | 0.018 | 7.2 |
| Generator | Wing quadrant MPPT power stages | board | 0.32 × 0.20 × 0.055 m; 5 per wing; up to 22 kW each | 20 | 2.5 | 50 |
| Generator | MPPT cold spreaders | Al | 0.55 × 0.40 × 0.004 m per power stage | 20 | 2.376 | 47.52 |
| Generator | MPPT radiating fins | Al | 2 × 0.5 m × 0.7 mm folded pairs; edge-on | 40 | 1.89 | 75.6 |
| Generator | MPPT laminated graphite spreader | graphite | eight 0.10 mm sheets over 2 × 0.5 m fin, central clamped pad | 40 | 1.6 | 64 |
| Generator | Local cassette tap pair | Al | two 8 mm² × 3.5 m conductors per cassette | 100 | 0.1512 | 15.12 |
| Generator | Wing HV trunk pair | Al | two 30 mm² × 26.5 m up to full quadrant current | 4 | 4.293 | 17.172 |
| Generator | Trunk and tap insulation | PI | 1200 V double wall, equivalent 0.8 mm radial plus saddles | 1 | 8.5 | 8.5 |
| Generator | 1 kV rail isolators and bus bars | board | 0.20 × 0.16 × 0.09 m | 6 | 1.55 | 9.3 |
| Generator | Flight and power supervision computer | board | 0.19 × 0.13 × 0.055 m redundant isolated lanes | 3 | 0.95 | 2.85 |
| Generator | Star tracker and baffle | board | Ø95 × 170 mm | 2 | 0.85 | 1.7 |
| Generator | Sun head | board | 38 × 24 × 15 mm | 8 | 0.038 | 0.304 |
| Generator | IMU and holdover clock | board | 80 × 70 × 40 mm | 2 | 0.29 | 0.58 |
| Generator | Crosslink transceiver with shutter | board | 0.14 m aperture × 0.24 m body | 2 | 1.4 | 2.8 |
| Generator | Wheel motor and rotor | magnet | Ø180 × 85 mm skew tetrahedron | 4 | 1.65 | 6.6 |
| Generator | Variable reflectance trim patches | PI | 0.50 × 0.50 × 0.00022 m | 16 | 0.081 | 1.296 |
| Generator | Battery modules | LiFePO4 | 0.31 × 0.21 × 0.18 m, four independently fused trays | 4 | 19 | 76 |
| Generator | Isolated battery boost and 48 V rails | board | 0.24 × 0.17 × 0.08 m, two 1.2 kW lanes | 2 | 1.8 | 3.6 |
| Generator | Electric propulsion head and processing unit | board | Ø0.14 × 0.25 m; power processing 0.20 × 0.15 × 0.09 m | 4 | 2.2 | 8.8 |
| Generator | Dual xenon bottles | Ti | Ø0.34 m spherical each, 2.4 mm equivalent wall plus bosses | 2 | 4.6 | 9.2 |
| Generator | Tank fill usable plus trapped heel | Xe | two 20.6 litre cavities at 17.5 kg each | 2 | 17.5 | 35 |
| Generator | Regulator valves filters and sensors | steel | 0.16 × 0.10 × 0.08 m | 2 | 0.76 | 1.52 |
| Generator | Tank to thruster capillaries | steel | 2.6 m × 3.2 mm OD × 0.4 mm wall; four dedicated lines | 4 | 0.072272 | 0.28909 |
| Generator | 48 V battery to PPU feeder pairs | Cu | 3 m each way × 4 mm² per pole | 4 | 0.2148 | 0.8592 |
| Generator | Local harness telemetry and heater straps | cable | eight 2.5 m looms with 6 mm jacket and bus-bond clips | 8 | 0.27 | 2.16 |
| Generator | Bus thermal shield and emitter | Al | two 1.4 × 1.6 × 0.001 m plates, stand-offs & MLI | 2 | 7 | 14 |
| User | Radiating tile faceplate | Al | 1 × 1 × 0.0012 m, 78 tiles per side leaf | 156 | 3.24 | 505.44 |
| User | Emitter finish and dielectric | coating | two 1 m² faces × 25 µm equivalent | 156 | 0.075 | 11.7 |
| User | Tile ribs and keyed clips | Al | 1 m long × 20 mm tall × 0.8 mm; four per tile | 624 | 0.055 | 34.32 |
| User | Solid TIM and copper spreader | Cu | 32 × 32 × 1 mm copper with interface film | 9984 | 0.0092 | 91.853 |
| User | Compute package | board | 20 × 20 × 3 mm, 8 × 8 packages per tile | 9984 | 0.0048 | 47.923 |
| User | Card SRAM local POL and board | board | 0.245 × 0.245 m × 1.1 mm populated, open grid 65% cutout | 2496 | 0.058 | 144.77 |
| User | Leaf backbone segments | CFRP | 2 m × 70 mm OD × 1 mm wall | 42 | 0.7 | 29.4 |
| User | Leaf root hinge and service actuator | magnet | 0.32 × 0.19 × 0.14 m | 4 | 2.8 | 11.2 |
| User | Regulated 1 kV to 48 V converter | board | 0.40 × 0.28 × 0.11 m; 8 half-loaded conversion cassettes | 8 | 6.5 | 52 |
| User | Converter dry radiator fins | Al | one 1 × 1 m × 1.2 mm fin per converter, isolated solid plate | 8 | 3.24 | 25.92 |
| User | Endpoint graphite spreader | graphite | eighteen 0.10 mm plies × 1 × 1 m, clamped and edge-sealed | 8 | 3.6 | 28.8 |
| User | Root to endpoint conductor | Al | two 120 mm² × 4 m, 1 kV | 2 | 1.296 | 2.592 |
| User | Leaf distribution trunk conductors | Al | 2 poles × 2 leaves × 14 m, 420 mm² at 48 V | 4 | 15.876 | 63.504 |
| User | Tile 48 V feeds and fuses | cable | 2 poles × 1.3 m, 4 mm² Cu; mass includes jacket | 156 | 0.1432 | 22.339 |
| User | Rack protected disconnect | board | 0.35 × 0.25 × 0.18 m; interlocked | 2 | 4.8 | 9.6 |
| User | Hub to leaf harness insulation | PI | 14 m × 4 sleeves, 1 mm nominal wall | 4 | 0.55 | 2.2 |
| User | Data switch and optical connector | board | 0.16 × 0.10 × 0.06 m | 8 | 0.45 | 3.6 |
| User | Leaf shielding and service ties | Al | 156 edge bumpers 1 m × 0.03 m × 0.7 mm | 156 | 0.059 | 9.204 |
| Packing only | Rack longeron | Al | 3.40 m × 60 mm square × 3 mm wall | 12 | 6.2791 | 75.349 |
| Packing only | Rack transverse tie | Al | 1.70 m × 45 mm square × 2 mm wall | 30 | 1.579 | 47.369 |
| Packing only | Pallet base honeycomb | Al | 3.40 × 1.70 × 0.045 m, bonded 2.7 kg/m² | 3 | 15.606 | 46.818 |
| Packing only | Face-supported folded cassette tray | Al | 0.65 × 0.65 × 0.055 m, 0.35 mm skins plus nesting posts | 100 | 0.6 | 60 |
| Packing only | Interleaf sheets | PI | 0.625 × 0.625 × 0.03 mm; 16 per cassette | 1600 | 0.016641 | 26.625 |
| Packing only | Bumper separator for faceplates | epoxy | 1 × 1 m × 2 mm grid sheet, 5% filled | 156 | 0.115 | 17.94 |
| Packing only | Captive dual-shear restraint pins | Ti | Ø20 mm × 70 mm including head and keeper | 24 | 0.108 | 2.592 |
| Packing only | Base clevis and webbing anchors | Ti | 0.12 × 0.08 × 0.05 m pocketed | 24 | 0.48 | 11.52 |
| Packing only | Dry dust cover and grounding foil | PI | 3.4 × 1.7 × 1.7 m cover net 26 m², 0.1 mm | 3 | 3.8 | 11.4 |
| Packing only | Tray clamps instrumentation and safing straps | board | 0.18 × 0.09 × 0.04 m equivalent fastening cluster | 12 | 0.82 | 9.84 |

Material keys resolve to exclusive fractions in collector/out/assembly_details.json. The alternative ARCH rack is separately itemized in service_host.json.

### Daylight source and heat flows

| Edge or thermal port | W at COL reference condition |
|---|---|
| max_MPP_gross_W | 2.1389e+05 |
| max_MPP_bus_W | 2.0741e+05 |
| dispatched_gross_W | 1.1333e+05 |
| bus_W | 1.1023e+05 |
| root_loss_W | 40.952 |
| endpoint_loss_W | 2194.1 |
| leaf_loss_W | 2801.1 |
| POL_loss_W | 4712 |
| tap_loss_W | 156.09 |
| MPPT_loss_W | 2716.1 |
| gen_trunk_loss_W | 226.31 |
| rail_W | 1e+05 |
| eligible_load_W | 1e+05 |
| PV_direct_incident_W | 8.5073e+05 |
| PV_direct_reflected_W | 1.191e+05 |
| PV_secondary_incident_W | 1.1875e+05 |
| PV_secondary_reflected_W | 18406 |
| PV_emitted_W | 7.1638e+05 |
| PV_transmitted_W | 0 |
| rack_net_electrical_heat_W | 1.0751e+05 |
| rack_external_absorbed_W | 21926 |
| rack_emitted_W | 1.2944e+05 |
| rack_direct_incident_W | 8397.4 |
| rack_direct_reflected_W | 7515.7 |
| rack_secondary_incident_W | 21840 |
| rack_secondary_reflected_W | 3057.6 |
| PV_to_rack_net_IR_W | 2261.7 |

Use dispatched gross, then the bus, then rails for line widths. Label unextracted maximum-point capability separately. The 480 W local service branch comes off the bus. Internal PV/rack infrared crosses the two boundaries once in each direction. Compute subsequently releases its rail energy as heat. Remote power branches have zero width.

### Cumulative useful energy and inputs

| Years | Useful GWh | Input GWh | Net GWh | Return ratio | Build to positive yr | Net including extra full launch GWh |
|---|---|---|---|---|---|---|
| 5 | 3.9112 | 1.6631 | 2.2481 | 2.3517 | 2.4852 | -0.40689 |
| 10 | 7.8137 | 2.3242 | 5.4895 | 3.3618 | 2.4852 | 2.8345 |
| 20 | 15.632 | 3.0435 | 12.588 | 5.1361 | 2.4852 | 9.9333 |
