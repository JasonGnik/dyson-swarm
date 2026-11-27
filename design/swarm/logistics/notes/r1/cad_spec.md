# Vehicle geometry and build-sequence drawing

Build three separate spacecraft for each 10 t delivery. A short-burn lunar ascent stage lifts the packed factory equipment, a sunlight-powered transport bus carries it between planets, and a tank-heavy lander brakes it to rest on Mercury. The transfer bus and lander reach the staging orbit as freighter cargo. Only the factory boxes make the lunar surface detour. The three-stage exploded view shows their interfaces and the points where they separate.

## Drawing conventions

Use metres, kilograms and decimal degrees. The +Z axis runs from engine deck toward cargo. Render full-size geometry, with a separate inset for the approximately 30 m solar wings. Table dimensions bound each assembly. They include specific CAD allocations for components that have no public detailed design. Dimensions of inflated gas or liquid volumes are internal only where explicitly stated. External clearances, walls and mounting pads require independent structural and production drawings. The BOM below incorporates an 18% hardware mass allowance separately. There is no physical part representing that margin. [Parametric BOM](../out/vehicle_bom.json)

| Public vehicle envelope | Geometry for CAD | Allocation and callouts |
|---|---|---|
| Starship cargo | Reference upper stage 52 m high, 9 m diameter on 72 m × 9 m Super Heavy. 124 m paired envelope in the vehicle-page configuration. Use a sectional payload cylinder with 8 m legacy dynamic diameter. | Mark LOX/CH₄, payload compartment, engine bays, thermal protection on return-capable tanker, cargo handling interfaces. Call out 1,600/3,650 t tank capacities and 75 t assumed mission payload. Show the surface cargo configuration with landing gear and unloading lift as an adaptation. [SpaceX vehicle-page tables](https://www.spacex.com/2337.c79c2132bc6aff75.js) · [Historical payload guide](https://www.spacex.com/media/starship_users_guide_v1.pdf?trk=public_post_comment-text) |
| Tanker and depot | Same reference structural envelope. Use one tanker, one stationary depot and one receiving ship in the refilling inset. Show a scale gap before contact and a flexible interface in an enlarged view. | Draw separate oxygen and methane lines, disconnects, insulated tank bays and acquisition hardware as illustrative assemblies. Annotate 80 t assumed gross offload and 72 t net per tanker. Depot must accept at least the recipient fill divided by drain efficiency. Use two working depot tanks or multiple depot hulls if thermal and residual inventory make one tank set insufficient. |
| Crew HLS and Orion | HLS approximately 52 m tall in the cited OIG architecture, 9 m nominal hull diameter. Feature a crew docking interface high on the vehicle, cabin, elevator and deployable feet. Show the Moon approach separately from the industrial NRHO pickup. | Label a 120 t effective vehicle dry mass as a model assumption for all receiving Starship variants. Per-part vendor masses, actual tank volumes, transfer-coupling location and future HLS leg spans are proprietary or undisclosed here. Use a translucent gross hull for those regions. Model the reference SpaceX configuration's three sea-level and three vacuum engines and the reference booster's 33 engines only in the public family view. HLS-specific engine and gear internals are schematic. [SpaceX vehicle data](https://www.spacex.com/2337.c79c2132bc6aff75.js) · [NASA OIG architecture](https://oig.nasa.gov/wp-content/uploads/2026/03/final-report-ig-26-004-nasas-management-of-the-human-landing-system-contracts.pdf?emrc=6a1efbb623e05) |

## Seed transporter assembly and interfaces

- **Lunar stage.** Bare stage about 6.6 m tall including engines, with 4.0 m core frame and tanks mounted vertically in neighboring saddles. Offset the two tank centerlines by at least 2.95 m. Give the stage a 6.2 m wide tank envelope and four feet on an 8 m deployed span. Three aft 55 kN engines surround the thrust centroid. The kit rack attaches at four Ti pins via a 5.5 m transverse outrigger deck on the listed load frame. Deck and stand-offs are within the primary structure allocation. With a full mission load the stack starts at 25.22 t. Booster, rack jig and fittings remain on the lunar-orbit side after the boxes are transferred. Account for a controlled disposal opportunity in the mission reserve.
- **Interplanetary bus.** The 4.8 m spine has fore and aft rings. Mount the solar drives on two banks of six outriggers with independent yaw and feather actuation. Unfurl six 4 m wide wings side by side from each bank on two deployed transverse masts at least 26 m long, giving an approximately 70 × 28 m illuminated envelope. The masts use joined halves of the listed wing-mast assemblies. Keep spare heads electrically cold. Forty heads share thrust, eight are isolated. Use a deployable annular aft thrust frame approximately 7 m in diameter to keep the plumes clear of the radiator and wing roots. Nest fourteen OD 1.45 m Xe spheres on two seven-bottle decks around the spine. Ten 4 × 8 m radiator blades form two independently supported shadow-facing fans. Keep the high-gain antennas and horizon sensors on booms with sight lines clear of the wings. Shade the folded payload and the propellant tanks with four rigidized blanket quadrants. Long or strongly off-axis Sun angles require ray tracing, including reflected light and planetary IR.
- **Mercury lander.** Deck OD 5.6 m. Mount four fuel tanks on one level and four oxidizer tanks on a second, 2 × 2 per level. OD 2.65 m tanks in this layout require about 6.4 m transverse circular clearance. Separate fuel and oxidizer valve trays. A protective envelope of roughly 7.2 m diameter includes bumper and standoffs. Install six pump-fed throttle engines around the aft deck, pressure-regulated He at tank inlets, six deployable legs and a 9 m deployed foot circle. Helium capacity, pump inlet margin, slosh, long-term propellant compatibility, throttle transients and plume-induced regolith erosion require hot-fire and vacuum tests. Put the 10 t cargo above the deck. The landed gross model includes 6.620 t hardware and the 10 t load after expending reserves. A short arc costs less propellant and lands heavier. Transfer power and data to the landed equipment before removing boxes. Offload from above with the lander's telescoping winch and the first available factory crane, then use the ramp for low-mounted pallets.
- **Factory packing.** Allow a detachable clear rectangular hold of 5.25 × 5.25 × 12.5 m per rack. A 5.4 m outer square has a 7.64 m diagonal, inside the reference 8 m envelope. Each dry spacecraft travels in separate consignments. The complete stack would require multiple vehicle bays. The packing file gives a lower corner and oriented box dimensions in metres for each item in each rack, including flat-packed enclosures and radiator modules. It proves geometric non-overlap of the specified shipping boxes. Follow-on CAD must check restraint loads, access, center of gravity, pressure isolation, interstage flexure, tie-down clearance and robotic unloading order. The group of ten inbound racks includes the industrial worker's exact 100 t mix. [Ten rack manifests and box placements](../out/seed_manifest.json)
- **First landing.** Use the bus dishes for cruise communications, followed by the lander's two radio/navigation suites and short-arc solar supply. Retain the first lander as a powered beacon. Prioritize unpacking power, radiators, charging facilities and ground handling before industrial machinery. A loss of the first service crane requires a later lander or ground robot with independent lifting capability. An operational loader and long-duration storage for early-arriving kits are open commissioning requirements.
- **Ring tug derivative.** Carry the folded collector and fly independent power/thermal buses. Per bus add twelve 1.45 m Xe spheres (110 kg each), an extra feed manifold (260 kg), and a 150 kg Ti/Al mounting rack approximately 4.8 m diameter × 2.8 m. Add growth allowance as for the seed bus. Draw the complete tug dry mass and tank contents separately. The orbital cargo carrier allocation is 15% of assembled wet mass, plus circularization oxygen. Release the carrier in parking orbit. Only the collector enters its working slot.

## Render views

| View | Scale, orientation and callouts |
|---|---|
| Hero | Orthographic three-quarter view of bus and lander in cruise, reflective shields toward the Sun and cold radiators facing dark sky. Include a 10 m scale bar, 121.3 t wet callout, wing orientation, Ka antenna, stowed payload and illuminated/dark faces. Keep thrust and Sun directions visually distinct. |
| Exploded | Z-axis order from lunar shuttle interface to separate bus, gas tanks, power processors, radiator blades, shield, lander tanks, primary deck, factory hold and feet. A dashed branching arrow shows the ascent shuttle staying in lunar orbit and the bus separating before Mercury capture. Annotate dry mass, propellant and useful payload at each separation. |
| Cutaway | Cut an oblique plane through opposite tank levels, central spine and one engine. Label MMH, MON-3, xenon, He, and physically separate lunar hydrolox. Show contactless payload clearance, folded heat exchangers and one of the ten individual rack manifests. |
| Details | Show ion head/processor/isolation valve, wing-gimbal feathering at perihelion, a radiator cross-section, fuel/oxidizer isolation, and telescoping gear/work platform. Render a plume and wing clearance inset and a landed CoM/footprint sketch. |
| Build sequence | Six phase boxes with three distinct horizontal lanes for Earth, lunar surface/staging and Mercury/rings. Use the program flow table below for mass labels. Split Earth freight at LEO, reunite the two branches at high lunar orbit, and split accepted collector and discarded/tug mass before the ring. Put ten-year flight arcs over the year axis. Render the 0.688 AU cap and conditional engine customer outside the freight arrows. Ring delivery and firm engine service have separate labels. |

## Propellant tank and power-package details

Capacities use inner volume, 5% ullage and assumed working densities. Mercury tank inner diameter 2.60 m. Xenon sphere ID 1.40 m. Lunar capsules use hemispherical ends, cylinder ID × internal total length 3.04 × 5.10 m for hydrogen and 2.49 × 3.00 m for oxygen. Usable capacities are 1.973 t H₂, 11.444 t O₂, 30.77 t MMH, 50.01 t MON-3 and 21.02 t Xe. The assumed Xe working density of 1,100 kg/m³ requires an equation of state, operating-temperature limits, pressure-vessel proof, relief and thermal control before procurement. The cited material names identify a material class. Shell gauges, valves and pressure ratings require a certified pressure-system design.

The seed bus uses 48 isolated power processing units in four redundant feed sectors. Each 6.8 kW operating head produces about 0.225 N. Use a 300 V assumed bus for the CAD wiring schematic, about 0.95 kA for thrust plus hotel before losses, routed through two trunks and distributed protected branches. The cruise hardware mass ledger carries radiators, plumbing, cables and flight control separately. The 6 m-class lander has 48 kWh combined battery capacity. Two 12 m² wings give about 7.8 kW regulated at equivalent 1 AU sunlight under the bus assumptions. At 1.5 kW survival demand, 70% usable depth provides roughly 22 h before recharging. That budget supports short arcs. It cannot keep an unattended surface factory alive through a long polar outage without the plant's storage.

<!-- derived from checked logistics outputs -->

## Dimensioned hardware inventory

| Stage | Part | Count | Material and contents | Envelope m | Each kg | Line kg |
| --- | --- | --- | --- | --- | --- | --- |
| ascent | Load frame and rack | 1 | Al-Li truss and Ti latches supports detachable 10 t rack | 4.0 dia x 3.5 | 410 | 410 |
| ascent | Hydrogen tank | 1 | Al-Li vacuum-jacketed capsule MLI and vent mast | 3.1 dia x 5.2 | 470 | 470 |
| ascent | Oxygen tank | 1 | Al-Li insulated capsule | 2.55 dia x 3.1 | 245 | 245 |
| ascent | Hydrolox engine and gimbal | 3 | Ni alloy chamber Cu liner actuators | 0.85 dia x 1.3 | 130 | 390 |
| ascent | Manifolds coolers valves pressurant | 1 | Steel lines He COPV vacuum jacket and cryocouplers | 1.2 x 1.0 x 1.0 | 220 | 220 |
| ascent | Flight power and nav box | 1 | Al chassis Li-ion IMU lidar computer UHF | 0.85 x 0.6 x 0.55 | 140 | 140 |
| ascent | Leg and base hardpoints | 4 | Ti flexure Al tube unloaded at liftoff | 1.7 x 0.4 x 0.3 | 85 | 340 |
| ascent | Docking and disposal kit | 1 | Al guide ring valves small thrusters cabling | 1.4 dia x 0.45 | 180 | 180 |
| bus | Central spine and load rings | 1 | Al-Li isogrid CFRP struts Ti docking fittings | 4.8 dia x 6.2 | 2100 | 2100 |
| bus | Photovoltaic wing | 12 | III-V cells on polyimide with quartz cover and Al traces | 4 x 30 x 0.03 deployed | 290 | 3480 |
| bus | Wing mast reel and drive | 12 | CFRP boom Ti root bearing and two axis motor | 0.8 dia x 4.2 stowed | 95 | 1140 |
| bus | Gridded ion head and gimbal | 48 | Mo grids ceramic insulators Ti gimbal | 0.55 dia x 0.8 | 32 | 1536 |
| bus | Isolated power processor | 48 | SiC switches Al cold plate harness | 0.6 x 0.45 x 0.3 | 31 | 1488 |
| bus | Xenon tank | 14 | Ti liner CFRP overwrap isolation valve | 1.45 dia sphere OD | 110 | 1540 |
| bus | Gas distribution and filters | 4 | SS regulators redundant feed strings | 0.8 x 0.45 x 0.4 | 65 | 260 |
| bus | Shadowed radiator panel | 10 | Al honeycomb heat pipes optical solar reflectors one face | 4 x 8 x 0.045 | 104 | 1040 |
| bus | Cold plate and pumped loop | 2 | Al cold plates stainless tubes separate pumped loops | 1.0 x 0.8 x 0.7 | 230 | 460 |
| bus | Electrical distribution and harness | 2 | Al/Cu trunk SiC breakers | 1.1 x 0.8 x 0.5 | 225 | 450 |
| bus | Energy storage | 4 | Li-ion 20 kWh module with Al case | 0.8 x 0.6 x 0.45 | 150 | 600 |
| bus | Sunshield quadrants | 4 | Titanium foil ceramic fabric and Al foil standoffs | 4 x 4 x 0.12 | 130 | 520 |
| bus | Pointing and safing | 4 | Steel momentum wheel star tracker IMU and small gas jets | 0.6 x 0.55 x 0.5 | 95 | 380 |
| bus | Guidance and clock | 2 | Rad-tolerant Si compute and memory on Al card cage | 0.6 x 0.4 x 0.35 | 48 | 96 |
| bus | Deep space terminal | 2 | CFRP dish X/Ka feed amplifier and ranging transponder | 2 dia x 0.8 deployed | 110 | 220 |
| bus | Berthing robot and interface | 2 | Al arm Ti soft-capture latch and load cell | 3 reach x 0.45 stowed cross section | 170 | 340 |
| bus | Debris blankets and brackets | 1 | Nextel multilayer shield cabling brackets and spares | 4.9 dia x 6.3 distributed | 550 | 550 |
| lander | Primary deck and cargo rails | 1 | Al-Li beams Ti locks robotic roll-off | 5.6 dia x 1.1 | 1050 | 1050 |
| lander | Fuel tank | 4 | Ti bladder tank MMH standoff blanket | 2.65 dia sphere OD | 145 | 580 |
| lander | Oxidizer tank | 4 | Ti diaphragm tank MON-3 standoff blanket | 2.65 dia sphere OD | 150 | 600 |
| lander | Throttle engine including valve pack | 6 | Ni chamber and refractory nozzle 100 kN assumption | 0.8 dia x 1.4 | 120 | 720 |
| lander | Helium bottles and manifolds | 4 | CFRP Ti-lined bottle regulators stainless tubing | 0.6 dia x 1.5 | 80 | 320 |
| lander | Landing struts footpads | 6 | Al crush cartridge Ti foot joint deployed spread 9 m | 3.2 x 0.9 x 0.5 | 105 | 630 |
| lander | Surface power pack | 2 | Li-ion 24 kWh module charge from bus before release | 1.2 x 0.7 x 0.55 | 180 | 360 |
| lander | Short arc solar wings | 2 | III-V coverglass foldout Al hinge and drive | 2 x 6 x 0.03 | 100 | 200 |
| lander | Navigation and communications | 2 | Si computers Ka relay radar lidar and IMU | 0.7 x 0.5 x 0.45 | 90 | 180 |
| lander | Attitude jets feed and flight wiring | 1 | Ti brackets Cu wire valve clusters | 4.5 dia x 0.25 distributed | 220 | 220 |
| lander | Shield and thermal control | 1 | Nextel Ti sunshield Al radiator straps thermostats | 5.9 dia x 0.25 stowed | 450 | 450 |
| lander | Discharge winch and ramp | 1 | Al telescoping rails brushless motor and bridles | 4 x 1.6 x 0.35 folded | 300 | 300 |

| Stage | Allocated hardware t | 18% growth t | Dry design t |
| --- | --- | --- | --- |
| ascent | 2.4 | 0.4 | 2.826 |
| bus | 16.2 | 2.9 | 19.116 |
| lander | 5.6 | 1.0 | 6.620 |

## Build-sequence labels

| Phase | Optimistic | Central | Pessimistic | Operational milestone |
| --- | --- | --- | --- | --- |
| 0 | 2026–2029 | 2026–2032 | 2026–2039 | Artemis and orbital refilling |
| 1 | 2030–2034 | 2033–2039 | 2040–2054 | Moon pilot |
| 2 | 2035–2042 | 2040–2051 | 2055–2074 | Moon factory and driver qualification |
| 3 | 2043–2055 | 2052–2069 | 2075–2104 | Mercury seed |
| 4 | 2056–2074 | 2070–2099 | 2105–2159 | Conditional growth and first ring |
| 5 | 2075–2084 | 2100–2109 | 2160–2174 | Engine support demonstration |

| Phase | Earth → Moon ground t | Earth → staging t | Moon ground → staging net t | Staging → Mercury wet t | Mercury seed received t | Mercury support received t | Ring freight committed gross t | In slots by phase end, incremental t |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 15.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 1 | 140.1 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 2 | 828.8 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| 3 | 982.7 | 2,358.7 | 200.0 | 2,425.2 | 100.0 | 0.0 | 0.0 | 0.0 |
| 4 | 1,512.7 | 3,538.1 | 300.0 | 3,637.8 | 0.0 | 300.0 | 0.0 | 0.0 |
| 5 | 192.0 | 0.0 | 0.0 | 0.0 | 0.0 | 100.0 | 347.3 | 0.0 |
| Total | 3,671.2 | 5,896.8 | 500.0 | 6,063.1 | 100.0 | 400.0 | 347.3 | 0.0 |

Use a solid arrow for each booked freight stream and a dashed arrow for the proposed ring and engine handoffs. The first conditional ring slot is **1 in 2115**. For the ring inset label 347.3 t gross at Mercury, 69.8 t in the working slot and 0.94 AU. Show the assumed 120 t/year assembly-port service and 6.98-year minimum powered transit at duty. For the Earth inset label each full 75 t landed load with 14 tankers and one cargo ship, plus a separately shared depot.
