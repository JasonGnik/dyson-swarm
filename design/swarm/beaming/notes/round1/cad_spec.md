# CAD handoff for the BEAM terminals and receivers

Model one collector terminal, one optical receive tile, one receive-only RF tile with four mounting choices, and one gateway service pack. Show fields and large apertures by instancing or dimensioned outlines. An Earth receiving field tens of kilometres across cannot be represented faithfully by a few metre-scale tiles without two scale bars. Dimensions are metres unless stated. Masses are installed allowances in kilograms. Mixed-material boxes include their contents; a solid CAD prism filled at the density of its case material will give the wrong mass.

The [network drawing](network.png) uses the live contact ledger and identifies each conversion boundary.

## Assembly placement and drawing views

| View | Layout and callouts |
|---|---|
| Transmitter hero | Telescope axis is local +Z; primary clear aperture Ø5.0, overall 5.4 × 5.4 × 2.2. Place sectors about that axis. Show back of yoke on COL's service bay, visible cold connections, power connector and clearance to adjacent PV and radiators. Label 40 kW DC, 14 kW launched, 26 kW thermal at nameplate. |
| Transmitter exploded | Separate primary assembly, six backplane sectors, six baffle sectors, yoke, four mounting feet, protected conversion head, isolation/instrument covers, cold plate and paired lines. Show disconnection plane at the collector. The internal active conversion package is a purchased-equipment envelope. |
| Thermal tile cutaway | Cut the rear service bay through its 0.06 m cold plate; show contact surface, fluid passage allowance, supply/return pair, isolation box, joint and structural load path. The COL radiator appears in ghost outline. A 5 m rim and a 5.4 m swept plan envelope are different callouts. |
| Optical receiver hero and section | Show a square patch of the field and a single 1 m removable tile. Sixteen submodules form a 4 × 4 face. Place the bond/spreader layer against the rear radiator, show rear louver, loom, bypass and the two temperature coupons. Magnify thin layers with an explicit exaggeration factor. |
| RF receiver hero and section | Show 4 × 4 receive-only cards over four spacer/screen sections. Pick one station rack and one Mercury, lunar or terrestrial rack for comparison. Call out RF-to-DC plane, bypass, DC distribution boundary and exposed rear skin. Ground pads, IR skirt or weather cover use the mounting kit for the specific site. |
| Gateway cutaway | Show one 250 kW service pack, one independently isolable pressure circuit and two pumps as allowances within the pack. Show 31 panels of 2 × 2 m on a deployable field separated from the optical and RF faces. Use separate scale bars for the pack, the RF face and the optical field. The pressure line routing and structural span are unqualified. |
| Network diagram | Use the topology in the design note. Distinguish irradiance at an aperture, DC at a bus and thermal rejection. Draw independent terminals as parallel links, shade the cap and show the north-axis exclusion cone. Use a separate inset for the 200 MHz research case with no baseline allocation. Add an Earth inset with an off-limb optical arrival and a broad RF service footprint. |

A common one-metre tile has four light perimeter rails. Seat the cards or cells against a rear spreader. A segmented DC output and local bypass let a failed submodule be disconnected. Pair supply and return conductors. The reference thermal skin is a 0.4 mm aluminum sheet whose 1.08 kg mass follows from 2,700 kg/m³. The tile uses an external connector and two temperature sensing points. Output electronics are already included in the tile mass and the 96% conditioning budget. External backbone structure, switchyard and power distribution over the full site still need a separate design.

The next two receiving-card cutaways subdivide the packaged unit masses. **CAD mass allocations only**, estimated from volume and package allowances. Keep the parent mass when the nested drawing is hidden. Per 0.25 m square optical submodule (0.140 kg total), draw 100 thinned 24 × 24 × 0.05 mm die/carrier units at 0.00018 kg each, one 250 × 250 × 0.5 mm silica cover at 0.069 kg, one 250 × 250 × 0.3 mm composite carrier at 0.033 kg, and one distributed contact/bond/seal layer at 0.020 kg. Gaps, edge contacts and cover losses enter the module derating. Growth substrate recovery, carrier thinning yield, dislocation density and thermal cycling remain manufacturing risks.

Per 0.25 m square RF receive card (0.040 kg total), reserve a 250 × 250 × 0.125 mm polyimide core at 0.011 kg, patterned copper layers within 250 × 250 × 0.035 mm per face at 0.014 kg combined, sixteen receive/rectify packages of 8 × 8 × 1 mm at 0.0004 kg each, and encapsulation, edge connector and bond at 0.0086 kg combined. Sixteen cards give 256 packaged receiving paths per square metre. This packaging count sets the drawing granularity only. Input matching, temperature response and available RF power per receiving path must be measured before freezing the card geometry.

Per gateway pack, the remote radiator field is 124 m² planform. A 2 m square fluid panel allowance of 24 kg consists of two 2 × 2 × 0.0008 m Al faces (17.28 kg total at 2,700 kg/m³), welded internal ribs, working fluid and headers (5.2 kg combined) and finish/mounts (1.52 kg). A heater failure can freeze a water loop during shutdown; require drain/freeze-tolerant qualification or an appropriate coolant before claiming restart. The pack avionics row covers local monitoring and protection. Shared field-power routing, formation propulsion, replenishment and site engineering remain outside the listed pack mass.

The cold near-Sun electronics, umbrella shield and VHF aperture in the network inset are an unqualified geometry study. Use projected area and temperatures in the RF driver table as callouts. No procurement quantity is assigned to that branch. High-power source internals, target acquisition, carrier phasing and steering controls are outside this mechanical handoff.

<!-- BEGIN CALCULATED TABLES -->

### One optical transmitting terminal

| Part | Material | Envelope or stock (m) | Count | kg each | kg subtotal |
| --- | --- | --- | --- | --- | --- |
| primary reflector assembly | coated SiC sandwich | disc D5.0 x 0.08 | 1 | 80 | 80 |
| backplane sectors | CFRP and Al honeycomb | 60 degree sector R2.6 x 0.18 | 6 | 7 | 42 |
| terminal support yoke | Al alloy box sections | 5.4 x 0.35 x 0.25 hollow | 2 | 8 | 16 |
| sealed conversion head | rare-earth glass silica and Al enclosure | 0.8 x 0.6 x 0.45 | 1 | 82 | 82 |
| DC isolation and instrumentation box | SiC electronics Al and Cu | 0.5 x 0.4 x 0.25 | 1 | 12 | 12 |
| liquid cold plate | Al with working fluid | 0.8 x 0.6 x 0.06 | 1 | 12 | 12 |
| quick disconnect line set | steel and coolant | 2.2 long x 0.035 OD | 2 | 2.5 | 5 |
| instrument enclosure and passive cover | Al and silica | 0.45 x 0.3 x 0.2 | 1 | 6 | 6 |
| light baffle sectors | blackened Al foil and ribs | 60 degree sector R2.65 x 0.45 | 6 | 2 | 12 |
| power and data loom | Cu polyimide | 2.2 x 0.05 x 0.03 | 2 | 2 | 4 |
| mounting feet | Ti alloy | 0.16 x 0.14 x 0.10 | 4 | 1.5 | 6 |

Terminal assembly subtotal **277 kg**. Cold plate, local fluid and lines are included.

### One square metre of receiver, common parts

| Part | Material | Envelope or stock (m) | Count | kg each | kg subtotal |
| --- | --- | --- | --- | --- | --- |
| isolated DC board | Si and Al enclosure | 0.12 x 0.08 x 0.025 | 1 | 0.13 | 0.13 |
| bypass and disconnect | ceramic and Cu | 0.06 x 0.03 x 0.02 | 2 | 0.025 | 0.05 |
| DC loom and plug | Cu polyimide | 1.0 x 0.012 x 0.008 | 2 | 0.055 | 0.11 |
| edge frame | thin wall Al | 1 x 0.025 x 0.018 | 4 | 0.065 | 0.26 |
| temperature coupon | Pt alumina | 0.025 x 0.015 x 0.005 | 2 | 0.004 | 0.008 |
| rear radiator skin | coated Al | 1 x 1 x 0.0004 | 1 | 1.08 | 1.08 |

### Optical face additions per tile

| Part | Material | Envelope or stock (m) | Count | kg each | kg subtotal |
| --- | --- | --- | --- | --- | --- |
| PV submodule | InGaAs on thinned carrier silica cover and contacts | 0.25 x 0.25 x 0.0015 | 16 | 0.14 | 2.24 |
| spreader bond pad | graphite and adhesive | 0.25 x 0.25 x 0.0005 | 16 | 0.05 | 0.8 |

### RF face additions per tile

| Part | Material | Envelope or stock (m) | Count | kg each | kg subtotal |
| --- | --- | --- | --- | --- | --- |
| patterned receive and rectifier card | Cu on polyimide with Schottky dice | 0.25 x 0.25 x 0.0006 | 16 | 0.04 | 0.64 |
| card spacer and rear screen | honeycomb and Al mesh | 0.5 x 0.5 x 0.025 | 4 | 0.08 | 0.32 |

### Mount additions per space tile

| Part | Material | Envelope or stock (m) | Count | kg each | kg subtotal |
| --- | --- | --- | --- | --- | --- |
| passive emissivity louver cassette | Al blades and bimetal hinges | 1 x 1 x 0.025 | 1 | 0.65 | 0.65 |
| deployable hinge and strut | Ti and CFRP | 1 x 0.025 OD hollow | 2 | 0.12 | 0.24 |

### Mount additions per mercury tile

| Part | Material | Envelope or stock (m) | Count | kg each | kg subtotal |
| --- | --- | --- | --- | --- | --- |
| pedestal | alumina and Ti | 0.8 x 0.04 OD | 2 | 0.7 | 1.4 |
| ground IR skirt | Al coated glass fabric | 1 x 1 x 0.001 | 1 | 0.45 | 0.45 |
| anchoring shoe | sintered regolith | 0.20 x 0.20 x 0.08 | 2 | 5.2 | 10.4 |

### Mount additions per moon tile

| Part | Material | Envelope or stock (m) | Count | kg each | kg subtotal |
| --- | --- | --- | --- | --- | --- |
| anchored leg | Al with alloy foot | 0.8 x 0.04 OD | 2 | 0.45 | 0.9 |
| anchor block | sintered regolith | 0.20 x 0.20 x 0.08 | 2 | 5.2 | 10.4 |

### Mount additions per earth tile

| Part | Material | Envelope or stock (m) | Count | kg each | kg subtotal |
| --- | --- | --- | --- | --- | --- |
| rack and ground bond | galvanized steel | 1 x 0.05 x 0.04 channel | 2 | 1.15 | 2.3 |
| ballast foot | concrete | 0.25 x 0.25 x 0.10 | 2 | 14.5 | 29 |
| weather cover | dielectric composite | 1 x 1 x 0.001 | 1 | 1.5 | 1.5 |

### Local 1 kW receiver field backbone, added to the 289 optical tiles

| Part | Material | Envelope or stock (m) | Count | kg each | kg subtotal |
| --- | --- | --- | --- | --- | --- |
| row conductors | insulated Al | 17 m x 4 mm² | 34 | 0.4896 | 16.65 |
| vertical spine conductor | insulated Al | 17 m x 70 mm² | 2 | 4.913 | 9.826 |
| load leads | insulated Al | 2 m x 35 mm² | 2 | 0.309 | 0.618 |
| field perimeter and row tubes | CFRP | 17 m OD0.06 wall0.001 | 36 | 5.042 | 181.5 |
| grid node fitting | Ti alloy | 0.06 x 0.06 x 0.03 hollow | 324 | 0.035 | 11.34 |
| rack feed disconnect | Cu ceramic Al | 0.20 x 0.14 x 0.08 | 2 | 1.1 | 2.2 |

### One gateway pack including its radiator inventory

| Part | Material | Envelope or stock (m) | Count | kg each | kg subtotal |
| --- | --- | --- | --- | --- | --- |
| sealed RF service enclosure | electronics Al and Cu | 1.2 x 0.9 x 0.7 | 1 | 160 | 160 |
| isolation and controls | SiC and Al | 0.6 x 0.4 x 0.25 | 2 | 12 | 24 |
| cold plate | Al water | 1.2 x 0.9 x 0.06 | 1 | 26 | 26 |
| pump and accumulator | steel and water | 0.6 x 0.4 x 0.35 | 2 | 12 | 24 |
| bus truss | Al hollow | 2.0 x 1.8 x 0.4 envelope | 1 | 35 | 35 |
| services and avionics | electronics harness Ti fittings | 0.8 x 0.6 x 0.3 | 1 | 35 | 35 |
| radiator panel | coated Al fluid panel | 2 x 2 x 0.03 | 31 | 24 | 744 |

RF aperture panel allowance per square metre is 3.5 kg of mesh and CFRP frame within 1 × 1 × 0.08 m. The area-equivalent edge panels require panelization at detailed design. The pack is 1,048 kg including radiator panels. The optical receiver field and the RF aperture are priced separately.

### Instance counts for each independent reference contact

| Site | Source heads active | Optical tiles | RF tiles at user | Gateway packs | RF aperture panels | Receiver + gateway mass (kg) |
| --- | --- | --- | --- | --- | --- | --- |
| compute | 495 | 279,841 | 0 | 0 | 0 | 1.558e+06 |
| station_demo | 1,019,300 | 30,049,182,409 | 97,344 | 11 | 51 | 1.673e+11 |
| mercury | 1,719,820 | 50,654,704,356 | 1,703,025 | 28 | 7,854 | 2.821e+11 |
| moon | 3,669,794 | 108,321,290,884 | 1,703,025 | 8 | 7,854 | 6.032e+11 |
| earth | 3,681,119 | 108,321,290,884 | 544,802,281 | 83 | 785,399 | 6.224e+11 |
