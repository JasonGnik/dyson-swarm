# Lunar pilot CAD handoff

Model one 100,000 kg seed block at full size. It is a group of open-air machines, vacuum process vessels, shaded radiators and low-Sun tracking panels. The clean semiconductor canopy encloses a few machines. The three galleries are unpressurized sheds. Scale readability with sectional cuts and callouts; keep the physical dimensions in the model.

All dimensions are proposed engineering envelopes in **metres**, all masses **kilograms** under Earth or lunar gravity. Masses include voids, joints and allocated integrated components. A hull-shaped bounding box filled with solid metal gives the wrong mass. Use local +x east, +y north, +z up, origin at the power junction. Coordinates are for layout and collision checks. They do not specify a surveyed lunar site. The assembly-level cuts below subdivide existing mass. [Machine-readable parts and roll-up](../out/parts.json) · [Tabular component source](../calcs/parts.tsv)

[Reference plan](../out/layout.png) · [MRE section](../out/plant_section.png)

## Base layout and views

| Object to place | Reference geometry and placement | CAD callouts |
|---|---|---|
| PV sectors | Place the 80 mast axes at the ordered coordinates in `out/field.json`, eight strings of ten. Mast axis about 6 m high, active rectangle 5 m horizontal × 3 m vertical, center at z=6 m. Four shoes per tower. Flat reference envelope roughly 380 × 135 m. | Draw one matched sun azimuth for all wings and shadows, the eight feeders, service loops and 1 kV junction at (0,0). Small cold-sky radiator faces have a different finish from blue-black PV. |
| Power and storage | 14 × 9 m equipment court centered at (0,0); two banks of six racks with 1.5 m between opposing service faces. Four converter racks at the south edge, disconnect accessible from the aisle. | Show pack doors, rack isolation, heat exchanger coupling and fault-separated feeders. |
| Dirty and hot works | 26 × 15 m process apron centered at (−18,−108); dirty end to west. Prep hopper and three screws feed glass and MRE separately. Set two MRE vessel axes 3 m apart; keep 1.2 m access around removable cartridges. Hoods lead to the gas skid, a screened bulkhead separates oxygen service and metal taps. | Ore bin → sieve → weigh feeder; separate sample tray, hot alloy pot, slag pot, closed oxygen line. The ground plane is not the processing vacuum boundary. |
| Clean works | 18 × 12 m court centered at (16,−108); 6 × 4 × 3 m clean canopy, external transfer locks on opposite short ends. Adjacent assay/freeze gallery and test racks. Three gallery units total across works, one each for hot service, assay and machine tools. | Layout the long dimension of the 3.8 m deposition skid along the canopy. Show dirty-side peeling of a cover, enclosed deposition and outgoing test coupon. |
| Thermal fields | Cold banks centered at (13,−133), 26 tiles as two rows of 13 at ~3 m pitch. Warm field centered at (−27,−136), 18 tiles in two rows of 9. Modules 2.5 × 4 m; 1 m edge clearance between rows; fixed shade/baffle on each. | 260 m² cold and 180 m² warm active area. Color supply/return separately; reserve space for lift-out and hose isolation. Actual baffle performance needs a solar/terrain view-factor analysis. |
| Service/crane yard | 16 × 12 m around (−42,−91); install the six-metre gantry, two spare sheds and the landed 40 m² paved work apron. Dusty rovers park at outer edge. | Show grapple/socket, captive bolt access, tow points and opening clearances. |
| Freight acceptance | 18 × 12 m at (41,−104), upstream of any future transport provider. Six covered stock bays, twelve lidded stillages, weighing cart and inspection berth. | Show ordinary surface freight being weighed, seal ID, mass reading and transfer boundary. Detail below. |
| Gas store | Two spheres in an open 7 × 4 m enclosure at (−18,−85), physically separated from hot casting, with independent isolation/vent direction subject to site review. | Do not thumbnail as liquid propellant tanks. Annotate 54 kg usable gas inventory combined. |
| Earthworks | Surveyed landing patch reference 1 km from the works, separate from the initial mine (reference 650 m in the other sector). Landing civil concept is 30 m across × 0.20 m compacted regolith. First landing on approved native surface. Separate route to tailings and outdoor civil stock. | Draw as off-sheet insets at true dimensions. The 1 km placeholder needs a plume/scatter assessment; the pad is produced after initial offload. |
| Communications | One terminal in the power court, one on the clean side of works; up to eight local mesh nodes at equipment, mine and landing area. | Show relay sky sightline and fiber path. Earth/relay visibility depends on terrain. |

**Base hero** — low oblique from above the service yard toward the ridge, with a plan inset for the remote pad and mine. Label the 80 towers, 12 battery racks, dirty/clean split, gas receiver and paired thermal fields. Show one excavator and an open stillage for scale. **Exploded process view** — lift off one cell hood, shell, thermal pack, crucible and frame on the z-axis. Keep the rectifier and the second live cell at their real spacing. **Freight detail** — cut across the receiving/inspection berth, with a closed and open ordinary stillage and the external power-meter boundary. The plant deliverable specifies the surface terminal and annual service interface. Operational acceleration stages, projectile carriers and aiming hardware are excluded.

## Processing plant and vehicle sections

| Parent line item | Parts to expose, material and count | Section dimensions and mass per one parent |
|---|---|---|
| 620 kg MRE vessel / flange | Cooled alloy jacket, flanged lid ring, structural cradle | Ø1.25 × 1.55 overall. Jacket plus penetrations 290 kg; ring and access plate 145 kg; four-legged cradle 185 kg. Thirty-millimetre visual flange envelope, actual joint proof TBD. |
| 160 kg MRE hot cartridge | Sectioned refractory/cathode assembly, removable electrode support | Ø0.72 × 0.85 cartridge. Stepped refractory sleeve 105 kg, molybdenum cathode shoe and stalk 23 kg, Ir-faced anode/support allocation 12 kg, ceramic spacers 20 kg. Working bath Ø0.36 × 0.28; about 77 kg operating feed excluded from seed. |
| 180 kg heater pack | Split oxide insulation, Mo heater cage, suspension | Ø1.05 × 1.10, ~0.12 m effective insulation thickness; 116, 36 and 28 kg respectively. Assume 0.22 W/(m K) effective conductivity, 2 m² jacket and 1,500 K effective difference. Conductive loss about 5.5 kW per cell before openings; 13.2 kW per-cell thermal allocation includes melt/feed work. |
| 170 kg tap and hood | 1 hood and baffled collar, 1 heated outlet, 1 actuator group | Hood Ø0.65 × 0.32, 68 kg; 0.42 m ceramic/Mo outlet, 42 kg; frame and isolated drive 60 kg. Include a downward removable slag tray; keep the gas pickup above the bath. |
| 680 kg MRE rectifier | Rack, switch bridges, coldplate, leads | 1.6 × 0.9 × 1.5; 110 kg rack, 165 kg bridge/controls, 125 kg plate and insulation, 280 kg laminated conductors and terminals. Two independent 4 kA allocations; working current ~3.17 kA per cell. |
| 2,350 kg glass furnace and press | Melt can, insulation, hot zone, ram, frame and handling | 3.6 × 2.3 × 2.5 overall. Removable Ø0.6 × 0.75 vessel/refractory 380 kg, heater and insulation 310 kg, actuator and platens 720 kg, frame and handling 940 kg. Anneal tunnel and dies are separate line items. |
| 950 kg trial purification | Freeze/zone carriage, susceptors/crucibles, controlled thermal and vacuum head | 2.4 × 1.2 × 1.8 overall; 440 kg carriage, 150 kg replaceable hot fixtures, 360 kg head/power and sensors. Target manipulable Ø0.06 × 0.35 m test bars. Lot tails remain with batch. |
| 1,840 kg deposition cluster | Enclosed deposition body, source modules, platen, mask handler, vacuum manifold | 3.8 × 2.1 × 2.4; chamber and doors 760 kg, source/activation heads 340 kg, heater and platen 240 kg, transfer/mask stage 220 kg, manifold/cabling 280 kg. One 0.50 × 0.50 m coupon carrier at a time; 2.4 attempted coupons/h. Pumps/canopy are a separate line. |
| 1,040 kg digger fleet | For each 520 kg machine use one chassis, two arms, two opposed drums and four independently driven wheels | 2.2 × 1.55 × 0.52 chassis. Whole machine approximately 3.4 × 1.8 × 1.3 with arms lowered. Chassis allocation 270 kg (100 frame, 72 battery, 48 controls/cameras, 50 wiring and dust covers). Arm, drum and wheel masses below. |
| 650 kg hauler | One tipping body, one chassis, four wheel drives | Body 1.5 × 1.15 × 0.55; include removable 180 kg payload as a separate assembly. Loaded case has 830 kg inertial mass; surface static weight about 1.35 kN at 1.62 m/s². |
| Estimating feedstock | Regolith, glasses and trial films | Draw an example 0.50 × 0.50 × 0.00050 m glass substrate (0.3125 kg) with 10 µm Si (5.83 g) and other retained layers/seals (15 g). Exaggerate film thickness only in labeled detail inset. |

## Freight and electrical interface section

Cut the service wall at y = −104 m. Put the 2.7 × 1.8 × 1.2 m weighing cart under one 1.4 × 1.1 × 1.1 m stillage. Open its lid through 95° as an illustrative CAD pose; retain 1.3 m head clearance. Separate the 85 kg empty stillage into a 46 kg aluminum honeycomb body, 14 kg lid and latches, 15 kg glass-fabric nest and 10 kg traceability grippers/mounts. This is warehouse hardware and returns to the plant. Any flight packaging belongs to the transport service. Behind the inspection bay, arrange 6 stock bays around a 2.0 m cart aisle. Place the ordinary 1.4 × 0.8 × 1.7 m converter rack in the central power court and show its metering boundary on this inset. The assumed upstream freight electricity is 5.529 MJ per kg cargo, or 21.0 kW annual mean at 120 t/yr. Installed peak external power and transit equipment remain unqualified.

## Seed equipment schedule

Each count below is the number in one landed seed. All rows are additive. An import in the last column means the replacement line is procured externally. Local glass/alloy rows are also landed for the first seed, then conditionally substituted in later copies.

| Assembly and part | Count | Dimensions (m) | Material and construction | kg each | kg total | Copy supply |
|---|---:|---|---|---:|---:|---|
| PV field · Laminated cell wing | 80 | 5 x 3 x 0.013 folded ribs excluded | Si cells, coverglass, polyimide, Al traces | 26 | 2080 | import |
| PV field · Pantograph and battens | 80 | 5 x 3 deployed; 0.07 deep | 6061 aluminium and CFRP | 35 | 2800 | import |
| PV field · Azimuth head and elevation yoke | 80 | 0.45 x 0.40 x 0.36 | Ti shaft, steel bearing, motor, encoder | 18 | 1440 | import |
| PV field · Telescopic lattice mast | 80 | 6 high x 0.40 basal width | Al tube, steel pinned collars | 48 | 3840 | import |
| PV field · Anchor shoe blocks | 320 | 0.30 x 0.25 x 0.040 each | glass ceramic, drilled inserts carried by mast | 7.5 | 2400 | glass |
| Storage · Cell strings with pack monitoring | 12 | 1.60 x 0.88 x 0.82 | Li-ion 140 kWh allocation, Cu and Al bus | 900 | 10800 | import |
| Storage · Heated pack enclosure | 12 | 1.8 x 1.0 x 1.0 | Al double skin, insulation, disconnect | 150 | 1800 | import |
| Distribution · Feeder reel | 8 | 0.9 diameter x 0.55; 250 m deployed | paired insulated Al conductor and abrasion jacket | 170 | 1360 | import |
| Distribution · Converter and protection rack | 4 | 1.4 x 0.8 x 1.7 | SiC, Al coldplate, Cu/Al bars | 370 | 1480 | import |
| Distribution · Fiber and sensor reel | 4 | 0.65 diameter x 0.4; 400 m deployed | silica fiber, polymer, copper | 68 | 272 | import |
| Diggers · Drums with teeth | 4 | 0.66 diameter x 0.64 each | Ti shell, hardfaced steel teeth | 42 | 168 | import |
| Diggers · Arms and sealed drum drives | 4 | 0.85 x 0.2 x 0.24 | Al box, steel gears and motors | 37 | 148 | import |
| Diggers · Chassis with power and avionics | 2 | 2.2 x 1.55 x 0.52 | Al, harness, Li-ion, cameras and controller | 270 | 540 | import |
| Diggers · Wheel and drive | 8 | 0.55 diameter x 0.22 | Ti mesh, steel hub and motor | 23 | 184 | import |
| Haulers · Tipping body and lid | 2 | 1.5 x 1.15 x 0.55 | Al alloy and replaceable liners | 135 | 270 | import |
| Haulers · Chassis, pack and actuators | 2 | 2.7 x 1.8 x 0.65 | Al frame, steel gearing and Li-ion cells | 375 | 750 | import |
| Haulers · Wheel and motor | 8 | 0.68 diameter x 0.26 | Ti mesh, Al rim, motor | 35 | 280 | import |
| Service rovers · Mobile crane and manipulator | 2 | 3.2 x 2.1 x 1.7; 4 m reach | Al truss, steel winch, camera arm, drive pack | 1500 | 3000 | import |
| Service rovers · Removable base counterweight | 8 | 0.46 x 0.40 x 0.22 | glass ceramic with through-bolt sleeve | 100 | 800 | glass |
| Prep · Enclosed receiving hopper and screen | 1 | 3 x 2 x 2.8 | steel mesh, vibrators, Al bin and gate | 1450 | 1450 | import |
| Prep · Screw feeder and airless transfer sleeve | 3 | 2.2 long x 0.35 diameter | stainless screw and Al housing | 180 | 540 | import |
| Prep · Replaceable hopper tiles | 160 | 0.40 x 0.25 x 0.020 | glass ceramic | 5 | 800 | glass |
| Glass shop · Melt and press furnace | 1 | 3.6 x 2.3 x 2.5 | Al frame, refractory crucible, Mo heater, press | 2350 | 2350 | import |
| Glass shop · Annealing tunnel and conveyor | 1 | 4.2 x 1.4 x 1.7 | steel frame, ceramic rollers, radiant heater | 1280 | 1280 | import |
| Glass shop · Casting dies | 12 | 0.65 x 0.55 x 0.15 | steel backing and ceramic insert | 55 | 660 | import |
| Glass shop · Kiln plinth blocks | 100 | 0.40 x 0.25 x 0.08 | glass ceramic, outside insulated jacket | 20 | 2000 | glass |
| MRE cells · Split vessel and flange | 2 | 1.25 outside diameter x 1.55 high | nickel alloy jacket, steel cradle | 620 | 1240 | import |
| MRE cells · Hot cartridge with electrode shoe | 2 | 0.72 outside diameter x 0.85; bath 0.36 bore x 0.28 deep | MgO/zirconia liner, Mo cathode, Ir-faced anode target | 160 | 320 | import |
| MRE cells · Thermal shield and heater pack | 2 | 1.05 diameter x 1.1 | zirconia insulation, Mo elements | 180 | 360 | import |
| MRE cells · Tap, drive and oxygen hood | 2 | 1.35 x 0.75 x 0.85 | Mo, oxide ceramic, cooled alloy hood | 170 | 340 | import |
| MRE cells · Isolated rectifier and leads | 2 | 1.6 x 0.9 x 1.5 | Cu bus, SiC supply, Al coldplate | 680 | 1360 | import |
| Gas shop · Filter, cooler, analyzer, oil-free compressor | 2 | 1.6 x 0.85 x 1.4 | stainless wetted parts, ceramic traps and valves | 370 | 740 | import |
| Gas shop · Oxygen buffer sphere | 2 | 1.65 outside diameter; 1.60 internal | oxygen-clean Al alloy, valve, mounts | 150 | 300 | import |
| Assay and fab · Dirty/clean transfer lock | 2 | 1.5 x 1.1 x 1.3 | 316L steel, metal gates and seals | 380 | 760 | import |
| Assay and fab · Directional freeze and zone trial station | 1 | 2.4 x 1.2 x 1.8 | quartz liners, RF heater, Al frame | 950 | 950 | import |
| Assay and fab · Deposition and activation cluster | 1 | 3.8 x 2.1 x 2.4 | steel chamber, Si source, contact heads, handling | 1840 | 1840 | import |
| Assay and fab · Metrology and electrical test racks | 2 | 1.2 x 0.85 x 1.8 | optics, residual gas analysis, mass spec and IV tester | 465 | 930 | import |
| Assay and fab · Sealed clean canopy and pump set | 1 | 6 x 4 x 3 | Al honeycomb, foil barriers, dry and high vacuum pumps | 1240 | 1240 | import |
| Assay and fab · Clean-fluid recovery skid | 1 | 1.2 x 0.8 x 1.4 | stainless pots, filters, water inventory | 275 | 275 | import |
| Machine shop · Diamond saw, mill and fixture bed | 1 | 3.4 x 2 x 2.1 | steel, Al, diamond tooling and servos | 2400 | 2400 | import |
| Machine shop · Bench, robot and tool changer | 2 | 2.2 x 1.6 x 1.8 | Al frame, steel arm, motors and tools | 740 | 1480 | import |
| Machine shop · Fixture ballast blanks | 80 | 0.23 x 0.20 x 0.06 | encapsulated cast mixed alloy trimmed to mass | 10 | 800 | alloy |
| Thermal · Warm radiator tile and header | 18 | 2.5 x 4 x 0.08 one active face | Al faces and tube, high-emittance coating | 90 | 1620 | import |
| Thermal · Cold radiator tile and header | 26 | 2.5 x 4 x 0.08 one active face | Al faces and tube, high-emittance coating | 90 | 2340 | import |
| Thermal · Shade and strut set | 44 | 4.4 x 2.8 x 0.4 | Al foil, glass fiber, Al | 35 | 1540 | import |
| Thermal · Pump and heat exchanger rack | 4 | 1.6 x 0.8 x 1.3 | metal bellows, water/glycol cold or thermal oil warm | 320 | 1280 | import |
| Thermal · Hose, flow meter and isolator kits | 8 | 70 m deployed x 0.07 jacket | steel braid, multilayer insulation and coolant | 85 | 680 | import |
| Thermal · Radiator foot tiles | 176 | 0.3 x 0.25 x 0.04 | glass ceramic | 7.5 | 1320 | glass |
| Civils · Service gallery shell modules | 3 | 6 x 3 x 3 deployed | Al truss, foil panels, foldout floor | 900 | 2700 | import |
| Civils · Service apron pavers | 400 | 0.4 x 0.25 x 0.05 | sintered glass ceramic | 12.5 | 5000 | glass |
| Civils · Survey, pad grading and compactor heads | 3 | 1.6 x 1.15 x 0.8 | steel, Al, sensors, actuators | 425 | 1275 | import |
| Communications · Terminal and mast | 2 | 1.2 dish diameter; 4 mast height | Al dish, S/X band radio, clock, fiber gateway | 215 | 430 | import |
| Communications · Local mesh node | 8 | 0.4 x 0.32 x 0.45 | Al enclosure, antenna, battery | 30 | 240 | import |
| Freight handling · Lidded export stillage | 12 | 1.4 x 1.1 x 1.1 | Al honeycomb, glass cloth, padded nests | 85 | 1020 | import |
| Freight handling · Scale and pallet handling cart | 1 | 2.7 x 1.8 x 1.2 | Al frame, load cells, electric traverse | 730 | 730 | import |
| Maintenance · Replacement hot cartridges and seals | 12 | 0.76 diameter x 0.9 crated | refractory, electrode faces, seals | 170 | 2040 | import |
| Maintenance · Drives and tools drawer | 12 | 1.2 x 0.8 x 0.7 packed | steel bearings, cutters, motors, lubricants | 125 | 1500 | import |
| Maintenance · Control and power line-replaceable units | 10 | 0.8 x 0.6 x 0.55 packed | Si electronics, sensors and Cu | 85 | 850 | import |
| Maintenance · Start-up feed and chemicals locker | 4 | 1.0 x 0.8 x 1.2 packed | Si targets, contacts, seals, gases, wash water | 260 | 1040 | import |
| Civils · Offload gantry and winch bridge | 1 | 6 x 5 x 5; 3 t payload at lunar gravity target | Al trusses, steel cable, brake and drive | 2600 | 2600 | import |
| Civils · Crane ground pads | 16 | 0.50 x 0.40 x 0.10 | glass ceramic | 50 | 800 | glass |
| Civils · Sheltered spare stores | 2 | 4 x 2.5 x 2.4 | Al truss, foil skins, insulated lockers | 750 | 1500 | import |
| Freight handling · Stock bays with replaceable liner | 6 | 2.5 x 2 x 1.8; 5 t contents per bay | Al braced rib cage, lid, basalt cloth liner | 360 | 2160 | import |
| Assay and fab · Coupon electrorefining and separation bench | 1 | 2.5 x 1.6 x 2.0 | steel glovebox, salt retort, vacuum condenser and filters | 1300 | 1300 | import |
| Maintenance · Spare pump, heater and coating replacements | 8 | 1.2 x 0.8 x 0.8 packed | alloys, pumps, seals, radiator repair foil | 175 | 1400 | import |
| Civils · Grading blade, cable trencher and pallet dolly | 2 | 2.4 x 1.7 x 1 folded | steel, Al, motor and hardfacing | 720 | 1440 | import |
| Distribution · Local cable harness and sectional isolators | 8 | 100 m deployed x 0.06 jacket | Al, copper terminations, insulation, metal boxes | 156 | 1248 | import |
| Maintenance · Replacement glass dies and tool sets | 8 | 1.0 x 0.8 x 0.7 packed | steel, diamond cutters, ceramic wear inserts | 210 | 1680 | import |
| Maintenance · Backup mobile electronics and battery sled | 2 | 1.6 x 0.9 x 0.6 | Al case, lithium-ion, controllers | 720 | 1440 | import |

The 69 lines sum to 100,000 kg. Feed, later civil earthworks and proposed transport infrastructure have separate accounting. Supplier-level fastener, PCB and process-tool fabrication drawings await procurement.
