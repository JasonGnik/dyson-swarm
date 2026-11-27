# Flight article, stowage and render handoff

<!-- COL industrial R3 -->

## CAD-COL · Round 3 industrial changes

**Render the industrial generator with eight 3 × 3 m control vanes and two solid-Mg pods.** The pilot remains the 550 km R2 drawing below. The standard industrial generator weighs 961.12 kg with two 30 kg billets. The advanced local-production drawing weighs 1368.67 kg with two 32 kg billets. Both retain the 625 m² Si planform and 156 m² dry customer leaves. The R2 industrial substitution table farther down is historical.

- **Delete on industrial views:** both xenon bottles, charge, dual regulator/filters, capillaries, all four prior heads/PPUs, and their 48 V feeder pairs. Remove their brackets and old plume overlays. Replace four 19 kg battery trays with four 5 kg safing batteries. Keep RCD patches, wheel cluster, protected 1 kV port and existing PV hinge geometry.
- **Hero and family view:** vane-pivot centres (m) are x = ±29.5, y = −9.8, −3.2, +3.2, +9.8 and z = 0. Opposite vanes pair through the centre of mass. Each square has 2.122 m corner radius. The extreme sway envelope is x = ±31.63 m and |y| ≤ 11.93 m. Heads centre at (0,0,±5.0) m. Put cartridges, drives and processors at the fore/aft mast heads with their axes near z. Solar-wing surfaces remain at their nominal ±23.5° cant. Plot the 14–38° optional PV trim sweep as ghost geometry only.
- **Exploded and stowed view:** show four 4 m and four 7.5 m tip outriggers using nested sections ≤2.5 m, centre-mounted two-axis yokes, four edge rails and four radial half-battens on each vane. Fold 3 m membranes in 0.375 m increments. Stow detached 3 m edge rails along the 3.4 m cargo rack. A slotted 0.66 m can and dry feed replace every gas fitting. Two 5 m telescoping pod masts pack in nested lengths ≤2.5 m. Treat the reference article's heavier spreaders as distinct cargo lots; R2 pilot rack loads do not apply.
- **Power/thermal cutaway:** route an independent 6.2 m insulated 1 kV pair to each head and show integral isolation and a dry neutralizer with replaceable inserts. Keep graphite straps between hot hardware and pipe saddles. The four 0.5 × 1 m radiator petals per pod extend in an edge-on-to-Sun plane, with two Ti/water pipes per petal. Leave gimbal sweep and the entire divergence cone clear of both wing and compute leaves. The two sunward/anti-sunward exhaust cones still require plume/deposition ray testing. Show conductive and radiative heat arrows and a failed-petal detail. Never draw a fluid connection to the compute leaves.
- **Detail views:** label the old Xe amount removed, standard Mg amount and local-source reference amount separately. Show oxide back/front orientation, opposite tip torque arms, the small RCD edge patches and a cutaway of the metal feedstock. For the local reference show the segmented glass substrate, locally fabricated hybrid package, 3 mm Al MPPT spreader and 2:1 reeved thermal take-up. These are conditional process substitutions. The exact source/material split per SKU is in the reference table below.

### Added or resized industrial flight parts


|Part|Material|Dimensions|Count|Each kg|Installed kg|
|---|---|---|---|---|---|
|Battery modules|LiFePO4|four isolated 210 × 135 × 105 mm, 5 kg charge-limited LiFePO4 packs; sunlit EP only|4|5.0000|20.0000|
|Vane reflective foil|Al|3 × 3 m × 12 µm rolled foil; quadrant seams and 25 mm free edge|8|0.2916|2.3328|
|Vane rear oxide emitter and optical overcoat|film_finish|3 × 3 m, 6 µm equivalent opaque-back emitter plus 0.1 µm front protection|8|0.1318|1.0541|
|Vane edge rails|Al|3 m × 20 mm OD × 0.30 mm; four sliding rails per sail|32|0.1504|4.8125|
|Vane radial battens|Al|two 2.12 m semicrosses each axis, 16 mm OD × 0.35 mm|32|0.0985|3.1520|
|Vane outrigger and telescoping sleeve|Al|folded struts, 4 × 4.0 m and 4 × 7.5 m tubes, 44 mm OD × 0.65 mm; average includes collars|8|1.6800|13.4400|
|Vane root azimuth and elevation set|magnet|two Ø75 × 50 mm geared motors, encoder, flexure and bearings in 0.22 × 0.16 × 0.12 m yoke|8|1.2500|10.0000|
|Vane tip driver and sun-angle resolver|board|70 × 50 × 20 mm sealed board plus two sun diodes|8|0.2000|1.6000|
|Vane feed and telemetry loom|cable|35 m per tip × two 0.16 mm² Cu power wires plus twisted data and insulation|8|0.2700|2.1600|
|Vane folding latches and cleats|steel|eight 50 × 12 × 5 mm pieces per vane including cloth-edge clips|8|0.2100|1.6800|
|Mg propulsion head|Hall|Ø180 × 180 mm field yoke, discharge channel and evaporator; 1.2 kW total pod input incl heaters|2|4.5000|9.0000|
|Dry electron emitter insert|emitter|four Ø18 × 42 mm tungsten-based inserts per pod, isolated heater contacts|8|0.0740|0.5920|
|Solid feed cartridge housing|cartridge|Ø225 × 660 mm slotted can, followers, dust seal, 205 mm usable bore|2|2.6000|5.2000|
|Magnesium feedstock|Mg|Ø200 mm billet at 1740 kg/m³, 548.8 mm long; 10% unavailable heel allowance|2|30.0000|60.0000|
|Heater shutter and feed drive|board|145 × 100 × 80 mm baseplate, metering insert and motor|2|1.1500|2.3000|
|Power processor and isolation|board|260 × 180 × 90 mm; protected 1 kV supply, 1.2 kW each|2|2.8000|5.6000|
|Pod balancing gimbal|magnet|Ø225 × 170 mm two-axis fork with harness loops, limited to outward hemisphere|2|2.2000|4.4000|
|Axial telescoping pod mast|Al|5 m × 80 mm OD × 1.1 mm wall with keyed collars|2|4.2000|8.4000|
|Propulsion HV feeder pair|Al|two 2 mm² Al × 6.2 m each pod, at 1 kV|2|0.0670|0.1339|
|Propulsion isolation jacket and shield|PI|6.2 m × 2 poles plus telemetry overbraid each pod|2|0.1800|0.3600|
|Pod radiator petals|Al|four 0.5 × 1 m × 2.5 mm skins per pod, emitter both faces|8|3.3750|27.0000|
|Pod solid spreader straps|graphite|0.18 m × 0.40 m × 3 mm per petal; distributed heat sources at root|8|0.4320|3.4560|
|Pod radiator coating and root clamps|coating|2 faces per petal, 30 µm film; 0.4 m keyed bent-edge clamp|8|0.1600|1.2800|
|Sealed Ti water heat pipe and wick|Ti|1.1 m x 12.7 mm OD x 0.5 mm wall, Ti screen wick; two per petal|16|0.1350|2.1600|
|Water charge in heat pipes|water|20 mL deionized per independent sealed tube|16|0.0200|0.3200|


### Advanced local-production article

Each local line retains the standard drawing dimensions unless new geometry appears in its row. Earth mass includes installed precision inserts. Full materials and process gates are machine-readable. [Reference BOM](../out/industrial_localization.json)

|Industrial reference part|Count|Reference geometry / stock|Reference installed kg|Earth kg|
|---|---|---|---|---|
|Diced active cells|160000|60 × 60 mm; Si 60 µm; supported ELO 20 µm nominal at 132 g/m²; CIGS/perovskite deposited stack 2.5/3 µm nominal; Si|80.525|0.240|
|Segmented cover slips|160000|61 × 61 × 0.050 mm; glass|72.932|0.146|
|Blanket carrier|100|100 carriers of 1.25 × 5 m; 35 µm 0.625 m segmented sheets; aluminosilicate|53.594|0.300|
|Cell bond pads|160000|60 mm cell; patterned 60 µm pad at 11% coverage with spring stops; glass|15.000|0.380|
|Rear dielectric emitter|100|1.25 × 5 m × 12 µm; oxide|11.625|0.233|
|Serpentine traces|320000|retain routed length; enlarge former copper cross-section 1.68×; existing Al section retained; Al|9.057|0.010|
|Bypass dies with bonds|80000|4 × 4 × 1 mm; one per two cells; ceramic/Al/FeSi hybrid|3.600|1.300|
|String blocking and fuse|500|18 × 8 × 3 mm; one per string; ceramic/Al/FeSi hybrid|0.450|0.180|
|Cassette strain relief and latch|100|same length, up to 30% higher mass; bracket section redesign and fit check; iron|12.350|0.238|
|Fold hinge tapes|800|1.25 m × 15 mm × 80 µm slotted Al tapes, two straps per seam; Al|3.000|0.200|
|Wing longitudinal tube segments|80|retain length and OD; wall 1.125× prior laminate or equivalent Al tie area; Al|151.460|0.319|
|Deployable battens|24|retain length and OD; wall 1.125× prior laminate or equivalent Al tie area; Al|27.121|0.057|
|Keyed sleeve and captive pin|80|same length, up to 30% higher mass; bracket section redesign and fit check; iron|9.152|0.176|
|Perimeter tension cable|8|same length, up to 30% higher mass; bracket section redesign and fit check; iron|14.335|0.276|
|Cross ties|24|retain length and OD; wall 1.125× prior laminate or equivalent Al tie area; Al|1.458|0.003|
|Spring takeup and load cell|16|120 × 70 × 55 mm with 80 mm stroke; ceramic/Al/FeSi hybrid|5.600|0.280|
|Wing root gimbal and bearing|4|0.50 m dia × 0.18 m machined ring; Al|22.000|0.044|
|Cant motor encoder and fail-feather spring|4|retain bounding dimensions; 15% design mass reallocation; iron|11.040|0.432|
|Deployment drums brakes and ratchets|8|Ø0.24 × 0.32 m; Al|14.400|0.029|
|Hub yoke and panel frames|1|1.6 × 1.4 × 0.95 m six 2 mm ribbed faces, lightened; Al|34.000|0.068|
|Grapple sockets and mating guides|8|same length, up to 30% higher mass; bracket section redesign and fit check; iron|4.784|0.092|
|Cassette edge jumper plug|100|45 × 25 × 12 mm double break; ceramic/Al/FeSi hybrid|3.700|0.180|
|Tether points guide saddles fasteners|400|same length, up to 30% higher mass; bracket section redesign and fit check; iron|9.360|0.180|
|Wing quadrant MPPT power stages|20|0.32 × 0.20 × 0.055 m; 5 per wing; up to 22 kW each; ceramic/Al/FeSi hybrid|50.000|4.600|
|MPPT cold spreaders|20|0.55 × 0.40 × 0.004 m per power stage; Al|47.520|0.095|
|MPPT radiating fins|40|2 × 0.5 m × 0.7 mm folded pairs; edge-on; Al|75.600|0.151|
|MPPT laminated graphite spreader|40|40 plates 2.0 × 0.5 m × 3.0 mm; Al|324.000|0.400|
|Local cassette tap pair|100|two 8 mm² × 3.5 m conductors per cassette; Al|15.120|0.030|
|Wing HV trunk pair|4|two 30 mm² × 26.5 m up to full quadrant current; Al|17.172|0.034|
|Trunk and tap insulation|1|1200 V double wall, equivalent 0.8 mm radial plus saddles; aluminosilicate|10.200|0.425|
|1 kV rail isolators and bus bars|6|0.20 × 0.16 × 0.09 m; ceramic/Al/FeSi hybrid|9.300|0.900|
|Flight and power supervision computer|3|0.19 × 0.13 × 0.055 m redundant isolated lanes; ceramic/Al/FeSi hybrid|2.850|2.000|
|Star tracker and baffle|2|Ø95 × 170 mm; ceramic/Al/FeSi hybrid|1.700|0.800|
|Sun head|8|38 × 24 × 15 mm; ceramic/Al/FeSi hybrid|0.304|0.190|
|IMU and holdover clock|2|80 × 70 × 40 mm; ceramic/Al/FeSi hybrid|0.580|0.480|
|Crosslink transceiver with shutter|2|0.14 m aperture × 0.24 m body; ceramic/Al/FeSi hybrid|2.800|1.600|
|Wheel motor and rotor|4|retain bounding dimensions; 15% design mass reallocation; iron|7.590|0.297|
|Variable reflectance trim patches|16|0.50 × 0.50 × 0.00022 m; aluminosilicate|1.555|1.296|
|Battery modules|4|four isolated 210 × 135 × 105 mm, 5 kg charge-limited LiFePO4 packs; sunlit EP only; Al|20.000|20.000|
|Isolated battery boost and 48 V rails|2|0.24 × 0.17 × 0.08 m, two 1.2 kW lanes; ceramic/Al/FeSi hybrid|3.600|0.720|
|Local harness telemetry and heater straps|8|eight 2.5 m looms with 6 mm jacket and bus-bond clips; aluminosilicate|2.592|0.108|
|Bus thermal shield and emitter|2|two 1.4 × 1.6 × 0.001 m plates, stand-offs & MLI; Al|14.000|0.028|
|Vane reflective foil|8|3 × 3 m × 12 µm rolled foil; quadrant seams and 25 mm free edge; Al|2.333|0.005|
|Vane rear oxide emitter and optical overcoat|8|3 × 3 m, 6 µm equivalent opaque-back emitter plus 0.1 µm front protection; film_finish|1.054|0.002|
|Vane edge rails|32|3 m × 20 mm OD × 0.30 mm; four sliding rails per sail; Al|4.813|0.010|
|Vane radial battens|32|two 2.12 m semicrosses each axis, 16 mm OD × 0.35 mm; Al|3.152|0.006|
|Vane outrigger and telescoping sleeve|8|folded struts, 4 × 4.0 m and 4 × 7.5 m tubes, 44 mm OD × 0.65 mm; average includes collars; Al|13.440|0.027|
|Vane root azimuth and elevation set|8|retain bounding dimensions; 15% design mass reallocation; iron|11.500|0.450|
|Vane tip driver and sun-angle resolver|8|70 × 50 × 20 mm sealed board plus two sun diodes; ceramic/Al/FeSi hybrid|1.600|0.420|
|Vane feed and telemetry loom|8|35 m per tip × two 0.16 mm² Cu power wires plus twisted data and insulation; aluminosilicate|2.592|0.108|
|Vane folding latches and cleats|8|same length, up to 30% higher mass; bracket section redesign and fit check; iron|2.184|0.042|
|Mg propulsion head|2|Ø180 × 180 mm field yoke, discharge channel and evaporator; 1.2 kW total pod input incl heaters; iron|9.000|1.600|
|Dry electron emitter insert|8|four Ø18 × 42 mm tungsten-based inserts per pod, isolated heater contacts; Al|0.592|0.592|
|Solid feed cartridge housing|2|Ø225 × 660 mm slotted can, followers, dust seal, 205 mm usable bore; Al|5.200|0.200|
|Magnesium feedstock|2|Ø200 mm billet at 1740 kg/m³, 585.4 mm long; 10% unavailable heel allowance; Mg|64.000|0.000|
|Heater shutter and feed drive|2|145 × 100 × 80 mm baseplate, metering insert and motor; ceramic/Al/FeSi hybrid|2.300|0.350|
|Power processor and isolation|2|260 × 180 × 90 mm; protected 1 kV supply, 1.2 kW each; ceramic/Al/FeSi hybrid|5.600|1.400|
|Pod balancing gimbal|2|retain bounding dimensions; 15% design mass reallocation; iron|5.060|0.198|
|Axial telescoping pod mast|2|5 m × 80 mm OD × 1.1 mm wall with keyed collars; Al|8.400|0.017|
|Propulsion HV feeder pair|2|retain routed length; enlarge former copper cross-section 1.68×; existing Al section retained; Al|0.134|0.010|
|Propulsion isolation jacket and shield|2|6.2 m × 2 poles plus telemetry overbraid each pod; aluminosilicate|0.432|0.018|
|Pod radiator petals|8|four 0.5 × 1 m × 2.5 mm skins per pod, emitter both faces; Al|27.000|0.054|
|Pod solid spreader straps|8|180 × 400 × 11.25 mm per petal; Al|17.496|0.050|
|Pod radiator coating and root clamps|8|2 faces per petal, 30 µm film; 0.4 m keyed bent-edge clamp; oxide|1.280|0.026|
|Sealed Ti water heat pipe and wick|16|1.1 m x 12.7 mm OD x 0.5 mm wall, Ti screen wick; two per petal; Al|2.160|2.160|
|Water charge in heat pipes|16|20 mL deionized per independent sealed tube; Al|0.320|0.320|

<!-- end COL industrial R3 -->

Model one four-wing generator with the two compute radiator leaves fixed to its hub. The four solar surfaces sum to 625 m². The 25 m in the interchange is the side of a square with equal area. The deployed longest span is approximately 52 m. Show the three transport racks and optional wireless service port as separate configurations. All part masses below are design estimates with explicit envelopes. Solid models should preserve aggregate mass where a board, motor, heat spreader or battery is represented as an assembly.

## Datums and kinematics

Use metres in the assembly. Origin is the hub centre. The +z axis points toward the Sun. The 1.6 × 1.4 × 0.95 m hub has its long dimension along x. Two wing roots feed +x and two feed −x. At each end the wing planforms occupy y = +0.75…+7.00 m and y = −7.00…−0.75 m. Roots span from |x| = 0.80 to 1.05 m. Wing tips lie at |x| = 26.05 m. Cant axes are the longitudinal centrelines at y = ±3.875 m, z = 0. The two wings at each x end rotate in opposite senses. Leave swept gaps for canted edges, cables and hinges. Dimensions specify nominal alignment before twist. One sleeve darkens on a jammed-wing view.

Each 6.25 × 25 m wing has five 1.25 m strips across and five 5 m cassettes along its length. Two 25 m edge booms each take ten 2.5 m segments. Six transverse batten stations per wing sit at 0, 5, 10, 15, 20 and 25 m. Each cassette carries twenty rows by eighty columns of 60 mm cells on 62.5 mm pitch. Every 0.625 m there is an electrically bridged, cell-free hinge seam inside the pitch gap. Fold 2 by 8 facets with no glass over a crease. Jumper loops follow neutral bending axes. Render deployer drums as tape and control-cable reels. The diced glass stack unfolds from a tray. Confirm area lost at the seam against the existing inactive pitch allowance.

The two customer leaves are in the y–z plane at x = 0. The north leaf spans y = +1.00…+14.00 m and z = −3…+3 m, and the south leaf mirrors it. Each has 13 × 6 square tiles. Their thin edges face the Sun. They project outside the PV surfaces in the y direction and sit inside the central x clearance passage. Stop both wing slews on an unreleased service clamp. Mount each site's populated board behind its coated heat spreader with the die bonded to its copper pad. Place 8 × 8 dies per tile, four dies per 0.245 m board, 16 boards per tile. Leave exterior IR sight lines between/open through boards. Treat both emissive finish and the projected board blockage as thermal features in the cutaway.

Place the four 19 kg battery trays around the hub centre, two on either side of the centreline. Place two tanks at (0, ±0.38, 0) m and put opposed thruster heads near (±0.75, ±0.58, 0) m. Alternate jets outward clear of the leaf and wing edges. Show a labelled plume keep-out envelope requiring CAD plume analysis. Route each battery feeder through a 48 V isolator and the bus perimeter to its processing unit with 3 m conductor one way including service loop. Route a separate 2.6 m gas line from regulator to each head. Mount star cameras on opposing faces with baffles clear of +z and hot fins. The two crosslinks look along the assembly corridor. Group the four skew wheels near the CG. A four-metre 1 kV feeder from the interlocked hub connector includes service folds to the matched converter bank. A 14 m pair of 48 V aluminum bars follows each leaf root to its last row. Include thermal expansion loops and insulating saddles at the prescribed lengths. The 20 source stages tap panels at 2.5, 7.5, 12.5, 17.5 and 22.5 m from each wing root. Each stage has two edge-on 2 × 0.5 m fins on its central spreader. The 8 endpoint fins stand clear of the central bay at the first leaf columns and have their own graphite plies. The case geometry must demonstrate the assumed thermal sight lines.

## Shipping and assembly

Three identical external envelopes are 3.40 × 1.70 × 1.70 m, about 9.83 m³ each. Rack G carries the hub, batteries, tanks, boom segments, folded battens and generator equipment. Rack U1 and U2 each carry 50 folded PV cassette trays and 78 1 m² customer tiles plus half the customer electronics. Split each 78-tile batch into two stacks of 39 along the 3.4 m rack length, allowing 32 mm vertical pitch and 1.25 m height. Nest 25 trays per adjacent bank in two stacks per rack, 55 mm pitch, 1.375 m high. Place the two 0.65 m tray banks in the remaining 1.3 m length and check tolerances against the 1.7 m cross section. Separate folded skins with PI interleaves. Restrain each through nesting posts, bypassing all cells. Clip root equipment against base hardpoints and cap all electrical, fluid and data connectors. X-direction acceleration goes through tray end blocks and rack longerons. Draw positive end stops and tension ties for both axial directions. Build a U-frame at each end and at midspan using three transverse ties per frame, with the floor as the fourth side. Use the tenth tie for load introduction at the dominant equipment restraint. The 1.7 m braced length is required in the pin-ended Euler screen. Provide four corner supports, eight double-shear pins per rack, and access to all six mounting faces. The static calculation uses 30 g and one pin out. Shock spectrum, dynamic buckling and the payload carrier interface are qualification gates.

At the commissioning fixture grapple the G rack, expose the hub, key and latch each boom, then insert folded battens and cassette banks. Deploy one ±x opposed pair at a time, verify traction and continuity, then power its isolated MPPT. Unfold the two dry compute leaves in balance and thermally inspect the farthest tiles. Install the 1 kV connector de-energized. Verify bleeder discharge, insulation and contact before enabling the rack. Dismantle the rack into recoverable rails/skins. Transport packaging is separate from the free-flying mass. A specific accepted electromagnetic-launch vibration envelope and receipt are unavailable.

## Views to deliver

1. **Hero, full sunlight.** Use a 3/4 view showing all four solar wings, central hub, edge-on processor leaves and true 52 m span. Label 625 m² PV and 156 m² tile planform. Include an inset showing the sparse industrial branch at opposed cant.
2. **Exploded flight article.** Align the hub, booms, five cassette stations per wing, customer converters and 13 × 6 leaves. Call out the 1 kV boundary and 48 V rail. Keep the shade and outgoing electrical arrows legible.
3. **PV cutaway.** Enlarge one diced cell and two-cell bypass group with emitter, PI, interconnect, bond and glass. Draw a separate hinge through inactive seams and the incoming cassette pair. Label micrometre thicknesses with a scale break.
4. **Radiator and bus cutaways.** Draw die, pad, TIM, Al plate and opposing IR views, plus a separate MPPT fin and converter graphite laminate. Show electronic and mechanical isolation of one dead tile. Trace hub-to-head electrical and xenon routes in different colors.
5. **Wireless service view.** Draw the optional fixed diffuse source aimed across a 2 m open, shaded service gap at the detached metrology pallet. Label the emitter and receiver DC meters, source's 60 mm window and logger's 0.4 × 0.2 m receiver. Add a separate symbol for the BEAM-owned research payload if requested. The baseline carries zero high-power terminals.
6. **Exploded stowage.** Show one G and both U racks, tray post-to-rail loads, mated clevises, cassette folding sequence and fully protected glass. Add an orthographic drawing of the swept solar and customer surfaces for collision checking.

<!-- r2 calculated tables -->

## Part schedule and material takeoff

Generator 899.208 kg wet, host 1096.363 kg, packaging 309.453 kg. Earth articles are purchased in full. Import fractions below are the assumed Mercury sourcing case; the cell and whole electronics require actual supplier qualification.

### Generator

|Part|Subsystem|Material recipe|Drawing dimensions|Count|Each kg|Installed kg|Import fraction|
|---|---|---|---|---|---|---|---|
|Diced active cells|PV cassette|ELO|60 × 60 mm; Si 60 µm; supported ELO 20 µm nominal at 132 g/m²; CIGS/perovskite deposited stack 2.5/3 µm nominal|160000|0.0004752|76.0320|1|
|Segmented cover slips|PV cassette|glass|61 × 61 × 0.050 mm|160000|0.0004558225|72.9316|0|
|Blanket carrier|PV cassette|PI|1.25 × 5 m × 25 µm|100|0.221875|22.1875|1|
|Cell bond pads|PV cassette|epoxy|60 × 60 × 0.020 mm|160000|8.28e-05|13.2480|0.9|
|Rear dielectric emitter|PV cassette|coating|1.25 × 5 m × 12 µm|100|0.11625|11.6250|0.3|
|Serpentine traces|PV cassette|Cu|65 × 1.6 × 0.06 mm; two per cell|320000|5.5848e-05|17.8714|0|
|Bypass dies with bonds|PV cassette|board|4 × 4 × 1 mm; one per two cells|80000|4.5e-05|3.6000|1|
|String blocking and fuse|PV cassette|board|18 × 8 × 3 mm; one per string|2000|0.0009|1.8000|1|
|Cassette strain relief and latch|PV cassette|Ti|two 120 × 20 × 3 mm perforated rails and cleats|100|0.095|9.5000|0.1|
|Fold hinge tapes|PV cassette|PI|0.015 × 1.25 m × 0.12 mm; eight per cassette|800|0.0032|2.5600|0.9|
|Wing longitudinal tube segments|structure|CFRP|2.5 m × 100 mm OD × 0.8 mm wall; twin per wing|80|0.9972672|79.7814|0.4|
|Deployable battens|structure|CFRP|6.25 m × 35 mm OD × 0.55 mm; two 3.125 m nested halves|24|0.5952533|14.2861|0.4|
|Keyed sleeve and captive pin|structure|Ti|130 × Ø102 × 0.7 mm split perforated sleeve|80|0.088|7.0400|0.1|
|Perimeter tension cable|structure|steel|3 mm diameter × 25 m|8|1.378374|11.0270|0.1|
|Cross ties|structure|CFRP|2 mm diameter × 6.25 m|24|0.032|0.7680|0.4|
|Spring takeup and load cell|structure|board|120 × 70 × 55 mm with 80 mm stroke|16|0.35|5.6000|0.75|
|Wing root gimbal and bearing|structure|Al|0.50 m dia × 0.18 m machined ring|4|5.5|22.0000|0.05|
|Cant motor encoder and fail-feather spring|structure|magnet|0.18 × 0.14 × 0.12 m|4|2.4|9.6000|0.7|
|Deployment drums brakes and ratchets|structure|Al|Ø0.24 × 0.32 m|8|1.8|14.4000|0.2|
|Hub yoke and panel frames|structure|Al|1.6 × 1.4 × 0.95 m six 2 mm ribbed faces, lightened|1|34|34.0000|0.04|
|Grapple sockets and mating guides|repair|Ti|Ø0.08 × 0.14 m hollow 4 mm wall|8|0.46|3.6800|0.15|
|Cassette edge jumper plug|repair|board|45 × 25 × 12 mm double break|100|0.037|3.7000|0.75|
|Tether points guide saddles fasteners|repair|steel|Ø12 × 45 mm equivalent per station|400|0.018|7.2000|0.1|
|Wing quadrant MPPT power stages|generator PMAD|board|0.32 × 0.20 × 0.055 m; 5 per wing; up to 22 kW each|20|2.5|50.0000|0.85|
|MPPT cold spreaders|generator PMAD|Al|0.55 × 0.40 × 0.004 m per power stage|20|2.376|47.5200|0.0|
|MPPT radiating fins|generator PMAD|Al|2 × 0.5 m × 0.7 mm folded pairs; edge-on|40|1.89|75.6000|0.0|
|MPPT laminated graphite spreader|generator PMAD|graphite|eight 0.10 mm sheets over 2 × 0.5 m fin, central clamped pad|40|1.6|64.0000|0.75|
|Local cassette tap pair|generator PMAD|Al|two 8 mm² × 3.5 m conductors per cassette|100|0.1512|15.1200|0.0|
|Wing HV trunk pair|generator PMAD|Al|two 30 mm² × 26.5 m up to full quadrant current|4|4.293|17.1720|0.0|
|Trunk and tap insulation|generator PMAD|PI|1200 V double wall, equivalent 0.8 mm radial plus saddles|1|8.5|8.5000|0.8|
|1 kV rail isolators and bus bars|generator PMAD|board|0.20 × 0.16 × 0.09 m|6|1.55|9.3000|0.72|
|Flight and power supervision computer|flight services|board|0.19 × 0.13 × 0.055 m redundant isolated lanes|3|0.95|2.8500|0.95|
|Star tracker and baffle|flight services|board|Ø95 × 170 mm|2|0.85|1.7000|1|
|Sun head|flight services|board|38 × 24 × 15 mm|8|0.038|0.3040|1|
|IMU and holdover clock|flight services|board|80 × 70 × 40 mm|2|0.29|0.5800|1|
|Crosslink transceiver with shutter|flight services|board|0.14 m aperture × 0.24 m body|2|1.4|2.8000|1|
|Wheel motor and rotor|flight services|magnet|Ø180 × 85 mm skew tetrahedron|4|1.65|6.6000|0.85|
|Variable reflectance trim patches|flight services|PI|0.50 × 0.50 × 0.00022 m|16|0.081|1.2960|0.9|
|Battery modules|flight services|LiFePO4|0.31 × 0.21 × 0.18 m, four independently fused trays|4|19|76.0000|1|
|Isolated battery boost and 48 V rails|flight services|board|0.24 × 0.17 × 0.08 m, two 1.2 kW lanes|2|1.8|3.6000|0.9|
|Electric propulsion head and processing unit|flight services|board|Ø0.14 × 0.25 m; power processing 0.20 × 0.15 × 0.09 m|4|2.2|8.8000|1|
|Dual xenon bottles|flight services|Ti|Ø0.34 m spherical each, 2.4 mm equivalent wall plus bosses|2|4.6|9.2000|0.25|
|Tank fill usable plus trapped heel|flight services|Xe|two 20.6 litre cavities at 17.5 kg each|2|17.5|35.0000|1|
|Regulator valves filters and sensors|flight services|steel|0.16 × 0.10 × 0.08 m|2|0.76|1.5200|0.95|
|Tank to thruster capillaries|flight services|steel|2.6 m × 3.2 mm OD × 0.4 mm wall; four dedicated lines|4|0.07227171|0.2891|0.1|
|48 V battery to PPU feeder pairs|flight services|Cu|3 m each way × 4 mm² per pole|4|0.2148|0.8592|0.0|
|Local harness telemetry and heater straps|flight services|cable|eight 2.5 m looms with 6 mm jacket and bus-bond clips|8|0.27|2.1600|0.6|
|Bus thermal shield and emitter|flight services|Al|two 1.4 × 1.6 × 0.001 m plates, stand-offs & MLI|2|7|14.0000|0.15|


### Compute leaves, converters and wiring

|Part|Subsystem|Material recipe|Drawing dimensions|Count|Each kg|Installed kg|Import fraction|
|---|---|---|---|---|---|---|---|
|Radiating tile faceplate|local compute host|Al|1 × 1 × 0.0012 m, 78 tiles per side leaf|156|3.24|505.4400|0|
|Emitter finish and dielectric|local compute host|coating|two 1 m² faces × 25 µm equivalent|156|0.075|11.7000|0.3|
|Tile ribs and keyed clips|local compute host|Al|1 m long × 20 mm tall × 0.8 mm; four per tile|624|0.055|34.3200|0|
|Solid TIM and copper spreader|local compute host|Cu|32 × 32 × 1 mm copper with interface film|9984|0.0092|91.8528|0.15|
|Compute package|local compute host|board|20 × 20 × 3 mm, 8 × 8 packages per tile|9984|0.0048|47.9232|1|
|Card SRAM local POL and board|local compute host|board|0.245 × 0.245 m × 1.1 mm populated, open grid 65% cutout|2496|0.058|144.7680|1|
|Leaf backbone segments|local compute host|CFRP|2 m × 70 mm OD × 1 mm wall|42|0.7|29.4000|0.4|
|Leaf root hinge and service actuator|local compute host|magnet|0.32 × 0.19 × 0.14 m|4|2.8|11.2000|0.65|
|Regulated 1 kV to 48 V converter|local compute host|board|0.40 × 0.28 × 0.11 m; 8 half-loaded conversion cassettes|8|6.5|52.0000|0.7|
|Converter dry radiator fins|local compute host|Al|one 1 × 1 m × 1.2 mm fin per converter, isolated solid plate|8|3.24|25.9200|0|
|Endpoint graphite spreader|local compute host|graphite|eighteen 0.10 mm plies × 1 × 1 m, clamped and edge-sealed|8|3.6|28.8000|0.75|
|Root to endpoint conductor|local compute host|Al|two 120 mm² × 4 m, 1 kV|2|1.296|2.5920|0|
|Leaf distribution trunk conductors|local compute host|Al|2 poles × 2 leaves × 14 m, 420 mm² at 48 V|4|15.876|63.5040|0|
|Tile 48 V feeds and fuses|local compute host|cable|2 poles × 1.3 m, 4 mm² Cu; mass includes jacket|156|0.1432|22.3392|0.4|
|Rack protected disconnect|local compute host|board|0.35 × 0.25 × 0.18 m; interlocked|2|4.8|9.6000|0.45|
|Hub to leaf harness insulation|local compute host|PI|14 m × 4 sleeves, 1 mm nominal wall|4|0.55|2.2000|1|
|Data switch and optical connector|local compute host|board|0.16 × 0.10 × 0.06 m|8|0.45|3.6000|1|
|Leaf shielding and service ties|local compute host|Al|156 edge bumpers 1 m × 0.03 m × 0.7 mm|156|0.059|9.2040|0|


### Stowage and restraints

|Part|Subsystem|Material recipe|Drawing dimensions|Count|Each kg|Installed kg|Import fraction|
|---|---|---|---|---|---|---|---|
|Rack longeron|returnable stowage|Al|3.40 m × 60 mm square × 3 mm wall|12|6.27912|75.3494|0.12|
|Rack transverse tie|returnable stowage|Al|1.70 m × 45 mm square × 2 mm wall|30|1.57896|47.3688|0.12|
|Pallet base honeycomb|returnable stowage|Al|3.40 × 1.70 × 0.045 m, bonded 2.7 kg/m²|3|15.606|46.8180|0.12|
|Face-supported folded cassette tray|returnable stowage|Al|0.65 × 0.65 × 0.055 m, 0.35 mm skins plus nesting posts|100|0.6|60.0000|0.12|
|Interleaf sheets|returnable stowage|PI|0.625 × 0.625 × 0.03 mm; 16 per cassette|1600|0.01664062|26.6250|0.12|
|Bumper separator for faceplates|returnable stowage|epoxy|1 × 1 m × 2 mm grid sheet, 5% filled|156|0.115|17.9400|0.12|
|Captive dual-shear restraint pins|returnable stowage|Ti|Ø20 mm × 70 mm including head and keeper|24|0.108|2.5920|0.12|
|Base clevis and webbing anchors|returnable stowage|Ti|0.12 × 0.08 × 0.05 m pocketed|24|0.48|11.5200|0.12|
|Dry dust cover and grounding foil|returnable stowage|PI|3.4 × 1.7 × 1.7 m cover net 26 m², 0.1 mm|3|3.8|11.4000|0.12|
|Tray clamps instrumentation and safing straps|returnable stowage|board|0.18 × 0.09 × 0.04 m equivalent fastening cluster|12|0.82|9.8400|0.12|


### Optional electrically isolated service instrument

|Part|Subsystem|Material recipe|Drawing dimensions|Count|Each kg|Installed kg|Import fraction|
|---|---|---|---|---|---|---|---|
|Wide-angle red LED package|source|board|4 × 4 × 3 mm; four at 0.5 W DC|4|0.00035|0.0014|0.9|
|Insulated low voltage driver and emitter PCB|source|board|60 × 60 × 12 mm; current-limited 5 V branch|1|0.035|0.0350|0.9|
|Flat opal diffuser and retaining clip|source|glass|60 × 60 × 1.5 mm|1|0.014|0.0140|0.1|
|Source extrusion and conductively bonded flange|source|Al|100 × 100 × 12 mm ribbed housing|1|0.12|0.1200|0.1|
|Fused 5 V service pair|source|cable|two 0.25 mm² × 1.4 m including jacket and two plugs|1|0.018|0.0180|0.1|
|Shaded receiver Si segments|receiver|Si|96 × 96 × 0.15 mm; two strings of four|8|0.00322|0.0258|0.1|
|PV cover|receiver|glass|400 × 200 × 0.6 mm|1|0.118|0.1180|0.1|
|Receiver tile support|receiver|Al|400 × 200 × 1 mm perforated leaf with cleats|1|0.188|0.1880|0.1|
|Receiver energy harvester and storage|receiver|board|45 × 35 × 10 mm, 10 mF 3 V store|1|0.02|0.0200|0.9|
|Service pallet strain and temperature logger|receiver|board|40 × 30 × 9 mm|1|0.012|0.0120|0.9|
|Optically black shroud|receiver|Al|400 × 200 mm opening × 60 mm deep, three 0.3 mm folded sides|1|0.042|0.0420|0.1|
|Nonconducting service clip and wire|receiver|PI|four 40 × 18 × 4 mm clips plus 0.4 m internal flex|1|0.018|0.0180|0.1|


### Industrial silicon changes

Use the complete industrial generator extension for the silicon article. Substitutions relative to the published pilot below retain the 625 m² planform and cassette seating datums.

|Part|Subsystem|Material recipe|Drawing dimensions|Count|Each kg|Installed kg|Import fraction|
|---|---|---|---|---|---|---|---|
|Diced active cells|PV cassette|silicon|60 × 60 mm; Si 60 µm; supported ELO 20 µm nominal at 132 g/m²; CIGS/perovskite deposited stack 2.5/3 µm nominal|160000|0.00050328|80.5248|0|
|String blocking and fuse|PV cassette|board|18 × 8 × 3 mm; one per string|500|0.0009|0.4500|1|


### Material takeoff, kg

|Element or purchased compound|Pilot generator|Compute host|Three shipping racks|Wireless experiment|
|---|---|---|---|---|
|Ag|0.000|0.000|0.000|0.000|
|Al|279.655|723.851|232.587|0.371|
|As|17.487|0.000|0.000|0.000|
|Au|1.521|0.000|0.000|0.000|
|C|132.483|47.910|0.000|0.000|
|Cr|3.606|0.000|0.000|0.000|
|Cu|59.576|173.086|2.460|0.029|
|Fe|42.834|7.168|0.000|0.000|
|Ga|13.686|0.000|0.000|0.000|
|Ge|0.000|0.000|0.000|0.000|
|In|3.421|0.000|0.000|0.000|
|Li|1.900|0.000|0.000|0.000|
|Mg|0.000|0.000|0.000|0.000|
|Ni|32.617|0.000|0.000|0.000|
|O|77.354|40.083|1.378|0.080|
|P|11.781|0.000|0.000|0.000|
|Si|50.563|39.381|1.378|0.097|
|Ti|29.420|0.000|14.112|0.000|
|Xe|35.000|0.000|0.000|0.000|
|electrolyte_separator|5.320|0.000|0.000|0.000|
|other_electronics|3.785|10.316|0.394|0.003|
|polyimide|35.300|10.019|38.025|0.024|
|rare_earths|1.620|1.120|0.000|0.000|
|resin|60.280|43.430|19.121|0.008|

Gross design loads per rack, in G/U1/U2 order, are 856.4, 903.9, 903.9 kg. At 30 g with one restraint pin out, double-shear stress is 60.5 MPa and longeron stress is 97.2 MPa. The shipping envelope is a design proposal. Release depends on vibration, nonuniform load sharing and local buckling tests.
