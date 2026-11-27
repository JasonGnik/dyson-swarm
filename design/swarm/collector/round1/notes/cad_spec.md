# Collector CAD specification

Model one deployed 100 × 100 m collector at 0.94 AU. The Sun sees a continuous rectangle of cell blankets, reflective radiator tiles and narrow force-control strips. From the rear, the defining features are fifty 5 m terminal apertures, an open load-bearing grid, eight xenon vessels and serviceable power and coolant modules. The installed wet mass is 69,774 kg. The unallocated 12,583 kg dry-growth reserve has no physical solid.

## Datums and placement

Use metres, origin at the planform centre, +Z toward the Sun, +X across the long bay dimension and +Y along the ten-card strips. Place the common front surface at z = 0. The 100 m square occupies −50 ≤ x,y ≤ +50. CAD dimensions are design targets. Box dimensions on allocated avionics are external envelopes. Keep their tabulated engineering mass even if a simple solid bounding box would give a different weight. Use the explicit layer thickness for film volume and instance repeated parts. [Machine-readable parts and mass](../out/element.json)

1. Tile five columns of 20 m by ten rows of 10 m. In each local bay take u = 0…20 m and v = 0…10 m. Put the PV in u = 0…11, radiator in u = 11…19 and trim in u = 19…20. Mirror u on opposite members of each pair of rows so moments balance over the deck. Pair indices (i,j) with (4−i,9−j) by 180° rotation about the hub. Folded seams are included in card pitch.
2. Eleven PV strips per bay run along v. Each strip is 1 × 10 m and contains ten 1 × 1 m cards. Each card has a 10 × 10 raster at 100 mm pitch with 96 mm square cells. Leave the remaining 4 mm pitch for the rounded edge, silicone gap, flex links and articulation. Use a texture or instance proxy beyond the detail view. Dimension the representative 550,000-cell total.
3. Eight radiator strips per bay run along v. Each contains ten 1 m tiles. The front second-surface reflector is about 65 µm including bond and silver. Behind it, two Al skins each 0.4 mm form the paired walls of twenty channels at 50 mm pitch, 4 mm bore. The channel relief is a few millimetres deep. Model the two 16 mm OD headers at opposing tile edges, dry couplings beneath the deck and a rear high-emittance coating. Keep hydraulic row paths separate from the structural rail. One duty and one standby pump sit at the manifold foot. Include the accumulator, cold strap, gas bottle and separator in the same service rack.
4. The load grid has eleven lines in each direction, 10 m between nodes, 220 spans. Each span has four 80 mm OD CFRP corner chords on a 1.2 m square, ten diagonal battens and twelve ties. Reference the upper and lower chord centrelines near z = −0.16 and −1.36 m. Stagger joints and share node fittings between adjacent spans. Place rail shoes along strip edges, with a 25 mm slot at one end. End rollers and tensioners sit below the active face. Primary lattice members mount behind the optical deck.
5. Mount the centre of each packaged terminal behind the radiator at (u,v) = (15,5) in local coordinates. Its neutral aperture faces −Z, nominal package centroid z = −4.5 m. Two 6 m saddles span stiff nodes and carry the yoke; model the open strut connection in the saddle envelope. During articulation the full 5.4 × 5.4 × 2.2 m box fits inside a 7.95 m diameter swept sphere. The 8 m wide radiator leaves little lateral margin if treated as a fully swept envelope. Real allowable angles require a collision check against neighbors, the rear service deck and the actual yoke. The scheduled power port has a clear rear field only. Supplier parts fit inside the package and the complete mass is 277 kg per port.
6. Mount the control hub near (0,0,−2.4 m) below the truss plane. Use separable trays for the 112 battery modules in four racks of 28 on the central rear grid beneath PV. A 7 × 4, single-layer rack with modules 0.6 × 0.4 m and 0.05 m service gaps needs approximately 4.55 × 1.8 m. Set rack centres near (±4,±2.5,−2.2 m) and shift locally to clear the terminal sweep. Place all eight 1.212 m OD xenon vessels in two opposed four-tank rows on the central grid under PV. Use ≥1.35 m centre spacing, insulated saddles and service clearance to the hub. Complete pipe routing and a dynamic interference check before freezing placement.
7. Cluster a gimbaled thruster triad at each of four perimeter corner nodes. Keep heads and gimbal sweep inboard in plan, facing clear space beyond the rim. PPU and feed regulators sit behind the joint. Arrange four wheels in a pyramid in the hub, orient independent star trackers into different clear anti-solar directions, distribute the eight sun heads across quadrants, and place the four data crosslinks so neighboring ring slots can be observed. Draw the four service grapples at the rear hub perimeter. Keep two isolated warm-loop feeds available to two 80 m² radiator groups.
8. Use a conservative 10 m total swept depth for COL dynamics. The structure remains within the 100 × 100 m projected square in its neutral attitude. ARCH allows a larger depth in its collision envelope. Tank, rack and strut coordinates are integration datums subject to CAD clearance verification.

## Render views and callouts

| View | Direction and content | Dimensioned callouts |
|---|---|---|
| Hero | Oblique front with a rear inset | 100 × 100 m outline, 5 × 10 bays, 5,500 m² PV, 4,000 m² cool panels, 500 m² trim |
| Exploded bay | One complete 20 × 10 m bay lifted in Z | Cell strips, latched truss, sliding shoes, header pair, port saddle, two pumps, terminal envelope |
| Blanket cutaway | Offset section through cell and neighboring interconnect | 50 µm coverglass, 15 µm bond, front grid, oxide window, 10 µm total III–V including buffer, Ni handle, carrier and rear emissive layer |
| Radiator detail | Section perpendicular to channel and isometric at header corner | Two 0.4 mm skins, 4 mm channel, 50 mm pitch, front optical finish, rear coating, close-off fittings and drain route |
| Terminal cutaway | Rear service view with supplier envelopes ghosted | 5 m aperture, sealed head, filled cold plate, quick connects, 5.4 × 5.4 × 2.2 m external package, 277 kg, 26 kW full-load thermal port |
| Hub cutaway | Rear cutaway looking toward the Sun | 5 mm equivalent vault, triple computer lanes, four-wheel pyramid, one 4 kWh module from a rack, shielded clock and data trunks |
| Propulsion detail | Corner triad and separate centreline tank section | Three 0.4 m heads, gimbals and PPUs, regulator, 1.18 m vessel ID, 2 mm liner, 14 mm composite overwrap |
| Deployment detail | Three adjacent grid spans during orbital fit-out | Docked hub, closed and open latch, folded blanket with glass islands flat, dry radiator cassette, foil tensioner and floating rail end |

## Installed parts schedule

Counts are for one complete element. A line item may be a compound layer, an inseparable filled tube or a supplier assembly. Material fractions decompose each line exactly once in the mass ledger. Thin grid and rear-coating thicknesses are equivalent areas where stated. The coatings and cells can be drawn in an exploded, magnified Z scale for clarity. In the following table the unit and extended weights are in kilograms. Totals use unrounded values.

### PV

| Part | Material | Size or formed geometry | Count | kg each | kg total |
|---|---|---|---:|---:|---:|
| Window and antireflection layer | oxide equivalent | 0.096 × 0.096 m × 0.15 µm | 550,000 | 4.1472e-06 | 2.28096 |
| Top junction | GaInP | 0.096 × 0.096 m × 1.2 µm | 550,000 | 4.97664e-05 | 27.3715 |
| Middle junction | GaAs | 0.096 × 0.096 m × 3 µm | 550,000 | 0.000147087 | 80.898 |
| Bottom junction | InGaAs | 0.096 × 0.096 m × 3.5 µm | 550,000 | 0.000177408 | 97.5744 |
| Graded buffer and tunnel interconnects | III–V equivalent | 0.096 × 0.096 m × 2.3 µm | 550,000 | 0.000112343 | 61.7887 |
| Rear contact and foil handle | Ni | 0.096 × 0.096 m × 9.2 µm | 550,000 | 0.000754606 | 415.033 |
| Front collection grid equivalent | Ag | 0.096 × 0.096 m × 0.3 µm | 550,000 | 2.90028e-05 | 15.9515 |
| Segmented coverglass | fused silica | 0.096 × 0.096 m × 50 µm | 550,000 | 0.00101376 | 557.568 |
| Glass adhesive | silicone | 0.096 × 0.096 m × 15 µm | 550,000 | 0.000152064 | 83.6352 |
| Rear carrier sheet | polyimide | 1 × 1 m × 50 µm | 5,500 | 0.071 | 390.5 |
| Structural bond | silicone | 1 × 1 m × 20 µm | 5,500 | 0.022 | 121 |
| Rear high-emittance coating | alumina-filled ceramic equivalent | 1 × 1 m × 12 µm | 5,500 | 0.0324 | 178.2 |
| Serpentine cell links | Ag-plated Cu | 12 × 2 × 0.08 mm | 1,100,000 | 1.7088e-05 | 18.7968 |

### PMAD

| Part | Material | Size or formed geometry | Count | kg each | kg total |
|---|---|---|---:|---:|---:|
| String protection package | Si diode + Cu tab | 15 × 12 × 3 mm, bypass per 10 cells; blocking per 50 | 66,000 | 0.0018 | 118.8 |
| Card pair of low voltage leads | insulated Cu | 2 × 1.5 m; 4 mm² Cu per leg | 5,500 | 0.1344 | 739.2 |
| PV row collector and return | insulated Al | 2 × 16 m per 10-card strip, metal 15 × 2 mm; 10 m tapped and 6 m feeder | 550 | 3.04941 | 1677.18 |
| String combiner harness | Cu and polyimide | 1 m card edge, 25 × 6 mm header + potted fuses | 5,500 | 0.06 | 330 |
| MPPT module | potted SiC switches, winding, housing | 0.4 × 0.3 × 0.16 m; two 25 kW modules per bay | 100 | 7 | 700 |
| Switchgear and isolated hotel converter | electronics assembly | 0.38 × 0.22 × 0.15 m | 50 | 3.4 | 170 |
| 300 V feeder including insulation | Al ribbon, polyimide | 2 × 6 m; 14 × 3 mm metal, 0.5 mm jacket | 50 | 1.62 | 81 |
| Housekeeping / propulsion distribution spines | insulated Al | 8 × 52 m, 50 mm² conductor per lead | 8 | 8.56098 | 68.4878 |
| Battery module | LiFePO4 pack | 0.6 × 0.4 × 0.24 m, 4 kWh nameplate | 112 | 40 | 4480 |

### thermal

| Part | Material | Size or formed geometry | Count | kg each | kg total |
|---|---|---|---:|---:|---:|
| Rad strip skins | welded Al alloy | 1 × 1 m tile, two 0.40 mm skins; developed area factor 1.10 | 4,000 | 2.376 | 9504 |
| Radiator front optical finish | silvered silica laminate | 1 × 1 m; 50 µm silica, 0.12 µm Ag, 15 µm adhesive | 4,000 | 0.127759 | 511.036 |
| Radiator rear ceramic finish | alumina equivalent | 1 × 1 m × 20 µm | 4,000 | 0.054 | 216 |
| Channel working fluid | liquid ammonia | 20 channels × 1 m per tile, ID 4 mm | 4,000 | 0.150796 | 603.186 |
| Paired row header and working fluid | Al tube + ammonia | 2 × 1 m OD 16 mm, ID 13 mm per tile | 4,000 | 0.528259 | 2113.04 |
| Tile isolation fittings | Al and steel | 4 × OD 25 × 40 mm body per tile | 16,000 | 0.026 | 416 |
| Bay pump cartridges | canned motor and impeller | 0.25 × 0.16 × 0.16 m; duty / standby | 100 | 3.6 | 360 |
| Bay manifold trunk and liquid | Al + ammonia | two 10 m tubes, 45 mm OD, 40 mm ID | 50 | 33.1045 | 1655.23 |
| Drainback accumulator | Al alloy diaphragm vessel | sphere OD 0.563 m, 8 mm wall; 4 MPa design | 50 | 23.3157 | 1165.79 |
| Drain sweep gas and separator kit | Al-lined pressure vessel, N2, steel and membrane | 0.18 m OD × 0.55 m, 15 MPa gas bottle; 0.15 m OD coalescer and dry coupling | 50 | 8.2 | 410 |
| Drain heat trace and bay temperature string | Ni alloy and polyimide | 12 m × 12 mm flexible strip, 8 resistance thermometers | 50 | 0.8 | 40 |
| External PMAD cold strap and valves | Al Cu and steel | 0.5 × 0.3 × 0.03 m plate, 0.4 m bypass block | 50 | 5 | 250 |
| Hub thermal bus and insulation | Al, ammonia and film | 4 × 50 m lines OD 22 mm, saddles, isolation and MLI | 1 | 90 | 90 |
| Hub battery cold plates and trim heaters | Al and harness | 0.6 × 0.4 × 0.018 m hollow plate | 112 | 2.4 | 268.8 |

### structure

| Part | Material | Size or formed geometry | Count | kg each | kg total |
|---|---|---|---:|---:|---:|
| Grid truss chords | CFRP | 10 m × OD 80 mm × wall 1.8 mm | 880 | 6.85426 | 6031.75 |
| Grid truss diagonal battens | CFRP | 2.33238 m × OD 35 mm × wall 1 mm | 2,200 | 0.386153 | 849.538 |
| Grid truss transverse ties | CFRP | 1.2 m × OD 35 mm × wall 1 mm | 2,640 | 0.198674 | 524.5 |
| Grid couplers and latch bolts | Al alloy and Ti | 0.15 × 0.14 × 0.12 m socket | 1,760 | 0.68 | 1196.8 |
| Bay side rails and trays | Al extrusions | 2 × 10 m, 45 × 35 mm U, 1 mm wall | 950 | 6.21 | 5899.5 |
| Blanket edge tensioners | Ti and steel | 0.18 m adjuster × OD 35 mm, four per 1 × 10 m strip | 2,200 | 0.22 | 484 |
| Roller deployment mandrel | Al hollow | 1.05 m × OD 100 mm, 1 mm wall + end bearings | 550 | 1.35 | 742.5 |
| Terminal / panel saddle | Al alloy | 6 × 0.15 × 0.15 m, 2 mm hollow plus lugs | 100 | 22 | 2200 |

### transmitter

| Part | Material | Size or formed geometry | Count | kg each | kg total |
|---|---|---|---:|---:|---:|
| Terminal primary reflector assembly | coated SiC sandwich | disc D5.0 x 0.08 (SI) | 50 | 80 | 4000 |
| Terminal backplane sectors | CFRP and Al honeycomb | 60 degree sector R2.6 x 0.18 (SI) | 300 | 7 | 2100 |
| Terminal terminal support yoke | Al alloy box sections | 5.4 x 0.35 x 0.25 hollow (SI) | 100 | 8 | 800 |
| Terminal sealed conversion head | rare-earth glass silica and Al enclosure | 0.8 x 0.6 x 0.45 (SI) | 50 | 82 | 4100 |
| Terminal DC isolation and instrumentation box | SiC electronics Al and Cu | 0.5 x 0.4 x 0.25 (SI) | 50 | 12 | 600 |
| Terminal liquid cold plate | Al with working fluid | 0.8 x 0.6 x 0.06 (SI) | 50 | 12 | 600 |
| Terminal quick disconnect line set | steel and coolant | 2.2 long x 0.035 OD (SI) | 100 | 2.5 | 250 |
| Terminal instrument enclosure and passive cover | Al and silica | 0.45 x 0.3 x 0.2 (SI) | 50 | 6 | 300 |
| Terminal light baffle sectors | blackened Al foil and ribs | 60 degree sector R2.65 x 0.45 (SI) | 300 | 2 | 600 |
| Terminal power and data loom | Cu polyimide | 2.2 x 0.05 x 0.03 (SI) | 100 | 2 | 200 |
| Terminal mounting feet | Ti alloy | 0.16 x 0.14 x 0.10 (SI) | 200 | 1.5 | 300 |

### ADCS

| Part | Material | Size or formed geometry | Count | kg each | kg total |
|---|---|---|---:|---:|---:|
| Force trim strips | Al on polyimide with electrode laminate | 1 × 1 m × 0.15 mm composite | 500 | 0.22 | 110 |
| Trim hinge and driver | Al Ti + electronics | 1 × 0.08 × 0.06 m rail | 500 | 1.2 | 600 |
| Reaction wheel incl drive | Fe rotor and Al case | OD 0.52 × 0.22 m; rotor 14 kg at mean R 0.20 m | 4 | 24 | 96 |

### bus

| Part | Material | Size or formed geometry | Count | kg each | kg total |
|---|---|---|---:|---:|---:|
| Hub and pallet shell | Al ribbed plate | 3 × 3 × 1.6 m, 4 mm equivalent walls and ribs | 1 | 560 | 560 |
| Service grapple and docking ports | Ti alloy | 0.45 m OD × 0.28 m | 4 | 9 | 36 |

### avionics

| Part | Material | Size or formed geometry | Count | kg each | kg total |
|---|---|---|---:|---:|---:|
| Star tracker with baffle | optics and electronics | 0.18 × 0.18 × 0.28 m | 3 | 3 | 9 |
| Coarse sun heads | Si and Al | 45 × 45 × 25 mm | 8 | 0.12 | 0.96 |
| IMU package | ceramic PCB | 0.12 × 0.12 × 0.1 m | 2 | 1.5 | 3 |
| Lockstep flight computer | rad-tolerant PCB box | 0.30 × 0.24 × 0.12 m | 3 | 4.5 | 13.5 |
| Dose monitor and array witness | Si detectors | 0.12 × 0.10 × 0.05 m | 4 | 0.7 | 2.8 |
| Optical data crosslink terminal | optical glass Al and electronics | 0.18 m aperture × 0.38 m barrel | 4 | 8.5 | 34 |
| Backup radio and patch | Al and RF electronics | 0.30 × 0.22 × 0.08 m | 2 | 2.8 | 5.6 |
| Clock, network switch and fibre | PCB, silica fibre | 0.22 × 0.16 × 0.08 m + 220 m jacketed fibre | 2 | 3.2 | 6.4 |
| Avionics vault and MLI | Al-equivalent shielding | 0.9 × 0.65 × 0.4 m, 5 mm Al plus mounting | 1 | 38 | 38 |
| Bay instrumentation and data drop | sensor PCB and wires | 0.12 × 0.1 × 0.05 m + 18 m cable | 50 | 1.6 | 80 |

### propulsion

| Part | Material | Size or formed geometry | Count | kg each | kg total |
|---|---|---|---:|---:|---:|
| Ion thruster with neutralizer | ceramic Mo grid assembly | 0.40 m OD × 0.52 m | 12 | 15 | 180 |
| Thruster gimbals | Ti alloy | 0.50 × 0.50 × 0.19 m | 12 | 6 | 72 |
| Propulsion processing unit | electronics and magnetics | 0.55 × 0.32 × 0.18 m | 12 | 18 | 216 |
| Flow regulator and isolation | steel manifold, metal bellows | 0.27 × 0.18 × 0.12 m | 12 | 3 | 36 |
| Xenon tanks | CFRP overwrapped Al liner | sphere ID 1.18 m, 14 mm wrap, 2 mm liner + 9 kg bosses, 12 MPa | 8 | 127.545 | 1020.36 |
| Loaded xenon | Xe | 8 spherical tanks, ID 1.18 m each; inlet state to be qualified | 8 | 857.204 | 6857.63 |

**Installed total, 69,774.17 kg.** The master interface retains the exact values, compound categories and unit-mass basis for procurement. [Material and parts ledger](../out/element.json)

## Service package cutaways

The following parts fit inside each named parent. Counts and masses are per parent and are already included in the 76 installed lines above. They are design allocations for packaging and section views. The detailed material proportions in the procurement ledger are estimated at the parent level. Optical data terminals below carry ordinary communications traffic. [Nested BOM with installed counts](../out/assembly_details.json)

| Parent | Internal part | Material | Envelope or section, mm | Count | kg each |
|---|---|---|---|---:|---:|
| Battery module | Prismatic cell | LiFePO4 / graphite, Al can | 130 × 55 × 165, 3.2 V × 78.1 Ah | 16 | 1.86 |
| Battery module | Fire partitions and compression blades | ceramic fibre and Al | two formed end plates and 15 interlayers in 565 × 370 cassette | 1 | 2.4 |
| Battery module | Module shell and feet | Al alloy | 600 × 400 × 240 formed shell, approximately 2.5 mm walls | 1 | 4.6 |
| Battery module | Monitoring and balance board | copper-clad PCB | 180 × 90 × 15 | 1 | 0.42 |
| Battery module | Insulated bus bar and fuse set | Cu and polyimide | 440 × 38 × 20 equivalent assembly | 1 | 1.22 |
| Battery module | Contactors and connector | Cu, steel and ceramic | 95 × 62 × 50 | 2 | 0.8 |
| MPPT module | Base and cooling interface | Al alloy | 400 × 300 × 160 hollow shell with 5 mm base | 1 | 2.55 |
| MPPT module | Switch bridge and gate driver | SiC / AlN / Cu | 85 × 65 × 12 | 2 | 0.3 |
| MPPT module | High frequency transformer and inductor tray | ferrite, Cu, polyimide | 210 × 125 × 65 | 1 | 2.1 |
| MPPT module | Input and output filter cassette | film capacitor, Al and Cu | 150 × 85 × 70 | 1 | 0.9 |
| MPPT module | Control and isolation card | populated PCB | 220 × 90 × 25 | 1 | 0.43 |
| MPPT module | Lugs, internal bus and feedthroughs | Cu and ceramic | two 170 mm laminated bars plus feedthrough pair | 1 | 0.42 |
| Bay pump cartridges | Volute and pressure can | Al alloy and stainless | 250 × 160 × 160 envelope, hollow | 1 | 1.45 |
| Bay pump cartridges | Motor stator and drive | Cu windings, steel and Si | OD 105 × 75 | 1 | 1.1 |
| Bay pump cartridges | Impeller and rotor | Al alloy and steel | OD 88 × 80 | 1 | 0.55 |
| Bay pump cartridges | Bearings, end seals, plug | SiC and steel | two OD 32 × 16 journals plus 55 × 38 plug | 1 | 0.5 |
| Lockstep flight computer | Base enclosure | Al alloy | 300 × 240 × 120, ribbed wall 2.5 mm equivalent | 1 | 1.65 |
| Lockstep flight computer | Processor, memory and watchdog card | FR-4 equivalent, Cu and Si | 215 × 160 × 22 | 1 | 0.72 |
| Lockstep flight computer | Isolated power card | ferrite, Cu and PCB | 140 × 105 × 35 | 1 | 0.61 |
| Lockstep flight computer | Independent IO and cross-lane voter | PCB, Si and connectors | 200 × 140 × 26 | 1 | 0.73 |
| Lockstep flight computer | Cold wedge, backplane, harness | Al and Cu | 240 × 55 × 35 | 1 | 0.79 |
| Star tracker with baffle | Light baffle and barrel | blackened Al alloy | OD 150 × 220, wall 1–2 mm | 1 | 0.75 |
| Star tracker with baffle | Lens train | optical glass | OD 65 × 80 envelope | 1 | 0.48 |
| Star tracker with baffle | Focal plane and processor | ceramic/Si/PCB | 85 × 80 × 28 | 1 | 0.48 |
| Star tracker with baffle | Case, mount and connector | Al and Ti | 180 × 180 × 65 hollow | 1 | 1.29 |
| Optical data crosslink terminal | Data telescope and baffle | optical glass and Al | OD 180 × 260 barrel | 1 | 2.75 |
| Optical data crosslink terminal | Gimbal and mount | Al, bearings and windings | 240 × 190 × 95 including mount flanges | 1 | 2.15 |
| Optical data crosslink terminal | Modem and time-tag board | PCB / Si | 155 × 120 × 28 | 1 | 0.75 |
| Optical data crosslink terminal | Optoelectronic transceiver | optical package and Al | 110 × 95 × 55 | 1 | 0.95 |
| Optical data crosslink terminal | Isolated power card, case and thermal strap | Al and Cu | 160 × 120 × 80 | 1 | 1.9 |
| Reaction wheel incl drive | Rotor ring | steel | OD 430, ID 355, axial 39 equivalent | 1 | 14 |
| Reaction wheel incl drive | Spindle and bearing pair | steel | OD 60 × 130 | 1 | 1.8 |
| Reaction wheel incl drive | Motor and drive | Cu and Si | OD 165 × 60 | 1 | 2.1 |
| Reaction wheel incl drive | Wheel enclosure and mounts | Al alloy | OD 520 × 220 hollow envelope | 1 | 6.1 |
| Ion thruster with neutralizer | Discharge chamber and case | Al and ceramic | OD 400 × 430 hollow | 1 | 6.9 |
| Ion thruster with neutralizer | Ion grids and insulating spacer | Mo and ceramic | OD 360 × 15 stack envelope | 1 | 2.3 |
| Ion thruster with neutralizer | Discharge cathode package | refractory metal / ceramic | OD 42 × 130 | 1 | 1.15 |
| Ion thruster with neutralizer | Neutralizer and keeper assembly | refractory metal / ceramic | OD 48 × 145 | 1 | 1.3 |
| Ion thruster with neutralizer | Magnetic circuit and harness | steel and Cu | OD 350 × 65 equivalent annulus | 1 | 3.35 |
| Propulsion processing unit | Power case and cold spreader | Al alloy | 550 × 320 × 180 hollow | 1 | 5.0 |
| Propulsion processing unit | Isolated output power train | Cu and ferrite | 240 × 200 × 105 | 1 | 5.8 |
| Propulsion processing unit | Bias, discharge and neutralizer cards | PCB, windings and Si | 240 × 155 × 55 | 2 | 2.1 |
| Propulsion processing unit | Input filter, control and connectors | Al and Cu | 270 × 95 × 95 | 1 | 3.0 |
| Flow regulator and isolation | Manifold | stainless steel | 270 × 180 × 120 valve envelope with drilled galleries | 1 | 1.45 |
| Flow regulator and isolation | Series isolation valves | steel and metal bellows | OD 33 × 80 | 2 | 0.33 |
| Flow regulator and isolation | Flow metering head | steel/ceramic | OD 43 × 95 | 1 | 0.57 |
| Flow regulator and isolation | P/T feedthrough and loom | steel and Cu | 65 × 40 × 30 | 2 | 0.16 |
| Clock, network switch and fibre | Dual-homed network card and case | Al and PCB | 220 × 160 × 80 | 1 | 1.35 |
| Clock, network switch and fibre | Ovenized oscillator and timestamp card | quartz, PCB and Al | 90 × 65 × 35 | 1 | 0.42 |
| Clock, network switch and fibre | Dual-path fibre reel and strain relief | silica and polymer | 220 m × approximately 2 mm OD clad fibre and termination | 1 | 1.43 |
| IMU package | Rate gyro and accelerometer blocks | Si, ceramic, interface electronics | 50 × 38 × 18 | 3 | 0.15 |
| IMU package | Temperature-compensated readout | populated PCB | 85 × 75 × 20 | 1 | 0.25 |
| IMU package | Alignment cube, cover and connector | Al alloy | 120 × 120 × 100 | 1 | 0.8 |
| Switchgear and isolated hotel converter | Double pole interrupters and isolation | SiC, Cu and ceramic | 115 × 75 × 26 | 2 | 0.38 |
| Switchgear and isolated hotel converter | Service converter and EMI filter | Cu and ferrite | 150 × 105 × 55 | 1 | 0.95 |
| Switchgear and isolated hotel converter | Fuse, precharge and leakage monitor card | ceramic and PCB | 140 × 80 × 35 | 1 | 0.39 |
| Switchgear and isolated hotel converter | Bonded housing and terminals | Al and Cu | 380 × 220 × 150 hollow | 1 | 1.3 |
| Drain sweep gas and separator kit | Nitrogen charge | N2 | 150 bar nominal bottle charge; size at qualified temperature | 1 | 1.64 |
| Drain sweep gas and separator kit | Gas vessel and bosses | high-strength Al alloy | OD 180 × 550 | 1 | 3.4 |
| Drain sweep gas and separator kit | Coalescer, regulator and return valves | Al alloy and stainless | OD 150 × 175 plus 120 × 80 valve block | 1 | 2.6 |
| Drain sweep gas and separator kit | Recoverable membrane and connections | polymer, metal tubing | two 0.45 m × OD 12 hoses with couplers | 1 | 0.56 |
