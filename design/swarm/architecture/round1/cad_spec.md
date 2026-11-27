# Assembly views and power-flow plate

The hero image shows the sparse pilot ring at the COL reference radius (see numerical table) outside Venus, the allowable 0.82–0.94 AU collector belt and the 0.688 AU north mirror cap. The full belt is a possible occupancy envelope. A single seed does not populate the envelope in the industrial model. Provide a second panel with the material and service limits visible. Use separate layers for S alone and a conditional active station.

## Hero and plan views

Use heliocentric right-handed ecliptic coordinates in AU, +Z north. Draw Sun at the origin, radius 0.0046505 AU. Set orthographic camera at (2.8, −4.3, 2.0) AU looking at (0,0,0.06) AU. Use a 2.6 AU-wide field. Keep the radial scale linear. In the main view use the true Sun radius or a labeled ×4 solar-radius marker. Give Earth (1,0,0) a ×150 radius marker and the Moon a ×150 radius marker in a separate Earth inset with true Earth–Moon spacing. Use Mercury’s orbital ellipse and Venus’s orbital exclusion ring. Planet positions in the diagram are illustrative epochs. Use sparse CAD points for planets, cap and lane samples to avoid suggesting a solid Dyson shell.

| Object to instance | Dimensions, material and multiplicity | Rendering instruction |
|---|---|---|
| Orbit lanes | Mathematical paths, zero material or mass. Radial pitch 200 m. Period 2π√[r³/GM(1−β)] for the commanded circle. | Draw 12 sample orbit paths, first and last at the occupied band edges, ascending nodes spanning a full turn and inclinations 0–12°. Their tube width is a screen-space stroke. Label omitted ring and slot counts from the table. |
| Collector | A 100 × 100 m square with 25 m maximum allocated depth. Import every named BOM component, unit mass, count, material and dimensions from COL. [Collector BOM](../../collector/out/element.json) | Instance only about 24 symbols in the hero at ×2 million in linear size. Use the individual engineering model in a separate local 1:1 orthographic detail. Distinguish PV blanket, radiator area, 50 service bays, transmitters, hub, avionics and thrusters. |
| Slotted S cap | Radial normals, 0.688 AU sphere from pole to 75° colatitude. Aluminized polymer optical film as the v3 CAD material proxy, 1 km square panels on 1.1 km pitch. Static loading varies from about 2.27 to 2.67 kg per 1,000 m², or 2.27–2.67 tonnes per 1 km square. Procurement film at 3.162 tonnes per panel fails hover. [V3 trace](../../../sim/out/statite_cap_v3.json) · [V3 mirror component BOM](../../../cad/v3/exports/mirror_v3_bom.json) | Keep macro cap physical radius. Draw 16 sample meridians and 8 latitude strips, optical fill 0.8264 using stippling. Show local tangent facet detail at 1:1 with 100 m gaps. Draw a ghosted 5° hole only in the active-jet overlay. |
| Active engine station | Optional user point at (0,0,0.4) AU. Dimensions and masses depend on flow and receiver option. [Station engineering ledger](../../../engine/station/out/station_mass_budget.json) | Render a schematic point with a labeled 0.005 AU display radius. Show escaping primary plume and solar-return arrow in the active overlay. Label the opposite sign of solar acceleration for a northbound exhaust. Omit station from the pure-S layer. |
| Incoming logistics | Earth → Moon → Mercury surface → orbiting assembly/checkout → an unused collector slot. No permanent cable. [Freight stage, manifests and vehicles](../../logistics/out/logistics.json) | Dashed arrows between symbolic locations. Show no route through the north cap. Label 7° transfer reference and distinguish freight from power. |
| User sites | Mercury and Moon industrial loads and Earth gateway use the BEAM receiver and gateway BOMs. The seed surface facilities and independent PV use their own BOMs. [Beam equipment](../../beaming/out/beaming.json) · [Mercury](../../mercury/out/mercury.json) · [Moon](../../moon/out/moon.json) | Draw optical links to receivers with a fine amber stroke, RF last hop in blue, surface/local electrical bus in gray. Show a nearby compute load. Place the Earth gateway in space. Use no targeting footprint or physical link width in the AU overview. |
| Service node | One separate 10 kW local user block in an 80 m diameter bounding sphere. Receiver, host and buyer-provided load masses are itemized below. | Show at ×2 million only as a symbol, with duty state. When depicting the dense scheduled case use each hundredth radial lane for service bodies. |

## Exploded and cutaway plates

1. Frame a 700 m wide local along-track section true to scale. Show three collector centers at 200 m center chord, neighboring radial lane 200 m away, bounding boxes, 28.2 m single-body excursion and the local radial, velocity and normal axes. An opposite-node clearance inset uses the actual radial distance. Do not apply independent panel magnification to this inset.
2. In the service-node exploded view put the 53 m square tile array in the radial–orbit-normal plane and point its receiver normal along-track. Let the backing chords extend behind the tiles along-track by up to 1.5 m. Use the four rows of callouts for receiving face, backing, lateral solar shade and relay/thermal connections. Draw the 55 × 8 m solar shade sunward at radial offset −27 m with its 55 m side parallel to orbit normal. Embed the hotel PV on its sunward side. Show the paired collector 200 m inboard and 120 m behind along-track. Label the oblique local feed and the separate forward terminal on the service truss, including its 5.4 × 5.4 × 2.2 m swept package allocation and 277 kg installed mass. It uses the local DC bus up to 10 kW. Mount the hub close to array center, the battery and pump close to the hub and the auxiliary radiator wings outside the receiver’s rear view. Verify the furthest vertex remains <40 m from station center. Deployment dynamics and swept-volume clearance are unverified.
3. Show one 1 m² receiver tile in section and label its active face, contacts, conversion board, rear radiator, louver and hinge as listed in the BOM. The tile rear radiator serves the receiver. The separate 64 m² auxiliary radiator serves the user and bus. Individual thicknesses below are physical. Apply ×10,000 thickness only to a separate schematic film stack, label the magnification and dimension with actual thickness.
4. In the RF research inset draw only two power ports, the optical gateway DC bus and the 200 MHz incident-power boundary at the coronal shell. Label central conversion efficiency and available versus required power. No surface heating map is implied.

## Sankey specification

Use two panels with independent log annotation or linear widths. Panel A shows one pilot collector and one 10 kW local customer at 80% duty if both are installed. Panel B uses the dense service-slot case. Label the 99:1 collector/user slot rule and the signed cap recoil next to it. Use a separate small inset for the four long-distance service branches, which are invisible beside compute on one linear scale. Solar flux comes into the collector’s physical footprint. EOL gross DC, allocated local load and headroom, active emitter DC, first-hop light, received light, receiver heat and net user DC have distinct labels. Show unused DC capability as curtailed generation returning to panel heat. Receiver IR, spill and RF conversion heat exit their own nodes. Delivered compute electricity becomes heat upon use. The energy budget uses steady-state averages. Render engine-lift arrows as unfunded research demand. Use the current numbers below.

<!-- numerical results -->

### Population and component callouts

The scheduled plate shows 3.6751e+17 collector instances and 3.7122e+15 service slots. Each collector weighs 69,774.2 kg. Each architecture service node weighs 31,810.2 kg including a 15,640.5 kg receiver. The receive face uses 2,809 one-square-metre tiles. At 0.94 AU its independent hotel PV has 55.5 kW bare-Sun EOL allowance. The user plus auxiliary heat load is 32.7 kW against 39.9 kW radiant capacity at 310 K, two clear faces and a 200 K equivalent sink. Radiator orientation, electronics junction margins and eclipse response require test. The tile rear face retains its own BEAM heat budget.

| Service host part | Material | True dimensions | Count | Unit kg | Installed kg |
|---|---|---|---|---|---|
| isolated DC board | Si and Al enclosure | 0.12 x 0.08 x 0.025 | 2809 | 0.13 | 365.2 |
| bypass and disconnect | ceramic and Cu | 0.06 x 0.03 x 0.02 | 5618 | 0.025 | 140.5 |
| DC loom and plug | Cu polyimide | 1.0 x 0.012 x 0.008 | 5618 | 0.055 | 309 |
| edge frame | thin wall Al | 1 x 0.025 x 0.018 | 11236 | 0.065 | 730.3 |
| temperature coupon | Pt alumina | 0.025 x 0.015 x 0.005 | 5618 | 0.004 | 22.47 |
| rear radiator skin | coated Al | 1 x 1 x 0.0004 | 2809 | 1.08 | 3034 |
| PV submodule | InGaAs on thinned carrier silica cover and contacts | 0.25 x 0.25 x 0.0015 | 44944 | 0.14 | 6292 |
| spreader bond pad | graphite and adhesive | 0.25 x 0.25 x 0.0005 | 44944 | 0.05 | 2247 |
| passive emissivity louver cassette | Al blades and bimetal hinges | 1 x 1 x 0.025 | 2809 | 0.65 | 1826 |
| deployable hinge and strut | Ti and CFRP | 1 x 0.025 OD hollow | 5618 | 0.12 | 674.2 |
| Forward terminal primary reflector assembly | coated SiC sandwich | disc D5.0 x 0.08 | 1 | 80 | 80 |
| Forward terminal backplane sectors | CFRP and Al honeycomb | 60 degree sector R2.6 x 0.18 | 6 | 7 | 42 |
| Forward terminal terminal support yoke | Al alloy box sections | 5.4 x 0.35 x 0.25 hollow | 2 | 8 | 16 |
| Forward terminal sealed conversion head | rare-earth glass silica and Al enclosure | 0.8 x 0.6 x 0.45 | 1 | 82 | 82 |
| Forward terminal DC isolation and instrumentation box | SiC electronics Al and Cu | 0.5 x 0.4 x 0.25 | 1 | 12 | 12 |
| Forward terminal liquid cold plate | Al with working fluid | 0.8 x 0.6 x 0.06 | 1 | 12 | 12 |
| Forward terminal quick disconnect line set | steel and coolant | 2.2 long x 0.035 OD | 2 | 2.5 | 5 |
| Forward terminal instrument enclosure and passive cover | Al and silica | 0.45 x 0.3 x 0.2 | 1 | 6 | 6 |
| Forward terminal light baffle sectors | blackened Al foil and ribs | 60 degree sector R2.65 x 0.45 | 6 | 2 | 12 |
| Forward terminal power and data loom | Cu polyimide | 2.2 x 0.05 x 0.03 | 2 | 2 | 4 |
| Forward terminal mounting feet | Ti alloy | 0.16 x 0.14 x 0.10 | 4 | 1.5 | 6 |
| Hub and pallet shell | Al ribbed plate | 3 × 3 × 1.6 m, 4 mm equivalent walls and ribs | 1 | 560 | 560 |
| Service grapple and docking ports | Ti alloy | 0.45 m OD × 0.28 m | 4 | 9 | 36 |
| Reaction wheel incl drive | Fe rotor and Al case | OD 0.52 × 0.22 m; rotor 14 kg at mean R 0.20 m | 4 | 24 | 96 |
| Star tracker with baffle | optics and electronics | 0.18 × 0.18 × 0.28 m | 3 | 3 | 9 |
| Coarse sun heads | Si and Al | 45 × 45 × 25 mm | 8 | 0.12 | 0.96 |
| IMU package | ceramic PCB | 0.12 × 0.12 × 0.1 m | 2 | 1.5 | 3 |
| Lockstep flight computer | rad-tolerant PCB box | 0.30 × 0.24 × 0.12 m | 3 | 4.5 | 13.5 |
| Dose monitor and array witness | Si detectors | 0.12 × 0.10 × 0.05 m | 4 | 0.7 | 2.8 |
| Optical data crosslink terminal | optical glass Al and electronics | 0.18 m aperture × 0.38 m barrel | 4 | 8.5 | 34 |
| Backup radio and patch | Al and RF electronics | 0.30 × 0.22 × 0.08 m | 2 | 2.8 | 5.6 |
| Clock, network switch and fibre | PCB, silica fibre | 0.22 × 0.16 × 0.08 m + 220 m jacketed fibre | 2 | 3.2 | 6.4 |
| Avionics vault and MLI | Al-equivalent shielding | 0.9 × 0.65 × 0.4 m, 5 mm Al plus mounting | 1 | 38 | 38 |
| Ion thruster with neutralizer | ceramic Mo grid assembly | 0.40 m OD × 0.52 m | 12 | 15 | 180 |
| Thruster gimbals | Ti alloy | 0.50 × 0.50 × 0.19 m | 12 | 6 | 72 |
| Propulsion processing unit | electronics and magnetics | 0.55 × 0.32 × 0.18 m | 12 | 18 | 216 |
| Flow regulator and isolation | steel manifold, metal bellows | 0.27 × 0.18 × 0.12 m | 12 | 3 | 36 |
| Xenon tanks | CFRP overwrapped Al liner | sphere ID 1.18 m, 14 mm wrap, 2 mm liner + 9 kg bosses, 12 MPa | 8 | 127.5 | 1020 |
| Bay instrumentation and data drop | sensor PCB and wires | 0.12 × 0.1 × 0.05 m + 18 m cable | 50 | 1.6 | 80 |
| Loaded xenon | Xe | 8 spherical tanks, ID 1.18 m each; inlet state to be qualified | 8 | 857.2 | 6858 |
| orthogonal backing chords | Al square tube | 53 m, 120 mm square, 3 mm wall (assembled segments) | 24 | 200.9 | 4822 |
| panel hinge and node fittings | Al and Ti | 0.22 × 0.22 × 0.14 m envelope | 144 | 2 | 288 |
| deployable solar shade | aluminized polyimide | 55 × 8 m × 50 µm equivalent | 1 | 31.24 | 31.24 |
| shade perimeter booms | carbon composite | 55 m long, 80 mm OD, 2 mm wall | 2 | 43.13 | 86.26 |
| hotel PV blanket modules | covered III-V on polyimide | 2 × 5 × 0.004 m tray | 20 | 18 | 360 |
| isolated hotel power converters | SiC, Al, Cu | 0.6 × 0.5 × 0.3 m, 15 kW each | 4 | 22 | 88 |
| service power harness | Cu and polyimide | 0.035 m OD × 24 m branches | 12 | 5 | 60 |
| compute load interface drawers | Si boards on Al cold plates | 0.50 × 0.40 × 0.15 m, 1 kW electrical acceptance | 10 | 15 | 150 |
| auxiliary radiator | coated Al fluid panel | 2 × 2 × 0.03 m | 16 | 24 | 384 |
| pumped loop module | Al exchanger, steel pump, fluid | 0.8 × 0.5 × 0.4 m, duty/standby | 2 | 30 | 60 |
| transfer pipes and coolant | Al plus water equivalent | 20 m × 25 mm OD insulated | 8 | 12 | 96 |
| hotel battery | lithium-ion modules in Al | 0.50 × 0.40 × 0.26 m, 5 kWh | 4 | 50 | 200 |

### Sankey edge values

| Panel B flow | Average W |
|---|---|
| intercepted_photospheric_W | 9.038e+24 |
| optical_reflection_and_source_heat_W | 8.647e+24 |
| collector_bus_W | 3.913e+23 |
| local_bus_and_headroom_W | 5.699e+22 |
| available_tx_dc_W | 3.343e+23 |
| source_heat_W | 5.442e+20 |
| optical_spill_W | 1.685e+20 |
| optical_rx_heat_W | 9.483e+19 |
| rf_conversion_heat_W | 0 |
| rf_path_absorbed_or_scattered_W | 0 |
| rf_spill_W | 0 |
| final_rectenna_heat_W | 0 |
| unused_transmitter_bus_W | 3.334e+23 |
| forward_source_heat_W | 7.918e+10 |
| forward_optical_spill_W | 6.395e+09 |
| forward_optical_rx_heat_W | 3.622e+10 |
| forward_rf_conversion_heat_W | 6.536e+06 |
| forward_rf_path_absorbed_or_scattered_W | 5.322e+05 |
| forward_rf_spill_W | 1.741e+06 |
| forward_final_rectenna_heat_W | 8.284e+06 |
| net engine | 6.371e+05 |
| net Mercury | 9.898e+04 |
| net Moon | 4.749e+04 |
| net Earth | 7.971e+05 |
| net compute | 2.97e+19 |

The rear-facing collector terminal bank draws 8.3716e+20 W, emits 2.9301e+20 W and puts 1.2453e+20 W on local receivers. They export 2.9698e+19 W DC in aggregate. Dedicated forwarding terminals draw 1.2182e+11 W of that bus for the distant users. The complete energy balance residual is -2.83e-17 relative. Size the arrows with unrounded JSON values. Ground destinations include final RF conversion. Show one labeled edge for each loss and reserve.

**Panel A**, first active year, one supplied 10 kW compute block per collector.

| Edge | W |
|---|---|
| gross_sun | 1.54e+07 |
| available_cell_DC | 1.6e+06 |
| source_heat_and_reflection | 1.38e+07 |
| local_load_and_headroom | 1.748e+05 |
| used_tx_DC | 2.255e+05 |
| launched_light | 7.893e+04 |
| net_compute | 8000 |
| source_heat_W | 1.466e+05 |
| optical_spill_W | 4.538e+04 |
| optical_rx_heat_W | 2.555e+04 |
| rf_conversion_heat_W | 0 |
| rf_path_absorbed_or_scattered_W | 0 |
| rf_spill_W | 0 |
| final_rectenna_heat_W | 0 |
| unused_transmitter_bus_W | 1.2e+06 |
| forward_source_heat_W | 0 |
| forward_optical_spill_W | 0 |
| forward_optical_rx_heat_W | 0 |
| forward_rf_conversion_heat_W | 0 |
| forward_rf_path_absorbed_or_scattered_W | 0 |
| forward_rf_spill_W | 0 |
| forward_final_rectenna_heat_W | 0 |

<!-- end numerical results -->
