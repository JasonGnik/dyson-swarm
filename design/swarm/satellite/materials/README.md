# Swarm satellite component and materials register

The current-grade industrial generator carries four silicon PV wings and two solid-magnesium propulsion pods. Its attached computer receives power through a protected 1 kV feeder and distributes it along two 48 V leaves. The stock estimate below covers the initial wet flight article at 0.65 AU. Each battery, captive joint, harness, radiator working-fluid charge and propellant billet belongs to exactly one installed procurement line.

## Installed candidate

Use the installed register for the revised wing wiring, the 48 V distribution and the radiator finish. It lists every procured part with its quantity, unit and total mass, mechanical geometry, candidate stock, assembly method, electrical and thermal interfaces, failure response and CAD identity. The changes table connects each modified entry to the released source. The final assembly geometry and purchase allowance are reported separately for each part. [Installed register](installed_register.json) · [STEP stock readback](../cad/mass_properties.json) · [Thermal and power cases](../analysis/results.json)

| Installed candidate boundary | kg |
|---|---:|
| Generator wet, including two 32 kg magnesium billets | 1,120.718 |
| Host including both voltage levels and all radiator hardware | 1,380.118 |
| Pair wet, carried for performance | **2,500.836** |
| Pair dry | **2,436.836** |

The 68 generator rows and 24 host rows form the full 92-line procurement set. The STEP readback identifies 2,122.248 kg of modelled material from volume and density, plus 341.339 kg of internal component allowances assigned at known locations. Those quantities sum to 2,463.587 kg. A separate purchase estimate, including thickness-based paint stock, wire cut lengths, thermal saddles, leaf supports, root bearings and pod plumbing, gives 2,471.362 kg before examining STEP mass. The planning mass carries the larger expense wherever a particular row's CAD exceeds its allowance and preserves existing provisions in every other row. These row provisions account for the 37.249 kg between the readback and the carried 2,500.836 kg. They exclude mission-level growth margin. Supplier bills and weighing the actual assemblies will retire them. [Independent procurement basis](procurement_basis.json) · [Per-row reconciliation](installed_register.json)

The structural group exceeds its independent purchase estimate by 6.30%, above the 5% limit. It totals 241.118 kg against 226.831 kg. The largest excess is the wing root gimbal and bearing, at 37.712 kg against 23.159 kg. Keyed sleeves and captive pins add 5.239 kg above their 7.040 kg provision. Other structural fittings reduce the group difference. The installed mass carries each excess. The structural comparison remains open for redesign or a justified independent allowance. [CAD comparison by subsystem and part](../cad/mass_properties.json)

The two new compute-support procurement lines buy two transverse truss and root-bridge kits at 29.423 kg for the pair, plus 624 individual bolted tile mounts at 23.175 kg before local machining. The 653 distinct STEP part definitions all map to a procurement line. Vendor internal mass and the 37.249 kg retained provision still require mass evidence from the hardware supplier. [Fabricated stock by component](installed_register.json)

Two material changes explain much of the revision. Sizing the reflecting/emitting finish for the vendor's optical specification adds 247.380 kg above the previous tile finish provision. The increased vehicle mass requires 64 kg of magnesium at departure. Each billet is approximately 585.4 mm long in a 660 mm cartridge. The CAD shows the follower and retention hardware. The propulsion budget carries the unusable heel during thrust accounting. The earlier fit and the earlier 60 kg program trade remain in the source register.

The wing now uses long cassette taps to reach the outer-edge power conditioning equipment. Each station splits into two converter halves. Each half has a separate input and output pair, whose hot resistance includes both terminal contacts. The eight endpoint power branches deliver 1 kV to the compute converters. Eight lower-voltage pairs descend to four half-leaf circuits. Fourteen metres of 210 mm² stock per polarity and half-leaf preserve the aluminium mass of the previous 420 mm² layout. The extra sleeve surface, branching wire, boots, palms and fasteners add mass. [Wing station cut schedule](../cad/mppt_wiring.json) · [Endpoint cut schedule](../cad/routing.json)

A weighed, masked panel coupon sets acceptance for the radiator finish. The nominal 0.254 mm dry film falls within AZ Technology’s 8–12 mil application range for low solar absorptance. In that range the manufacturer reports solar absorptance from 0.06 to 0.10 and thermal emittance from 0.88 to 0.94. The manufacturer identifies yttrium oxide and silicone resin in the mixture. The dry component fractions and cured apparent density need supplier evidence. The project's mass budget assumes a maximum 2,500 kg/m³ at nominal gauge, or 0.635 kg/m². Confirm applied areal mass, thickness, optical response over incidence angle, adhesion, vacuum compatibility and end-of-life degradation on every substrate type. [Manufacturer specifications](https://www.aztechnology.com/product/38/az-410) · [Manufacturer safety data sheet](https://www.aztechnology.com/uploadimage/176063322799353.pdf)

| Finish allocation | Count of two-face kits | Gross area (m²) | Gross allocated kg |
|---|---:|---:|---:|
| Wing MPPT fins | 40 | 80 | 50.80 |
| Endpoint converter fins | 8 | 16 | 10.16 |
| Compute leaves | 156 | 312 | 198.12 |
| Total | 204 | 408 | 259.08 |

The STEP readback identified 309.061 m² of finish on the compute hardware, 75.600 m² on the wing converters and 15.181 m² on the endpoint fins. These areas correspond to 399.841 m² of physical coating. The difference from the gross stock provision allows for the masked contact and service lands. Thermal emission also depends on orientation, neighbouring surfaces and component temperature. A wire or board covering a coated surface changes the unobstructed view. [As-drawn areas by component](installed_register.json) · [Thermal model](../analysis/radiation.py)

The total finish provision changes by 10.3632 kg for each 100 kg/m³ change in cured density at nominal gauge. The estimate includes no separate adhesive layer. A primer or adhesion promoter required by a selected substrate must fit the weighed panel's areal-mass limit or be added to the budget. On each populated tile face, coat the exposed plate through its open card grid and the outward-facing card surfaces, with connector pads, thermal lands, service points and mating surfaces masked. Coating on the graphite-backed fins belongs on the exposed radiating skin. The 408 m² is a gross stock ceiling. The thermal model must use the exposed, thermally coupled area, shadows and actual board response. The dry compute leaf conducts heat to its faces. Each propulsion pod uses a solid saddle to couple sources to separately sealed titanium/water pipes.

### Heat rejection from the harness

Four half-leaf kits conduct heat from the insulated 48 V wiring into the radiator. Each aluminium saddle cups half the wire circumference, then returns through two formed webs to bonded feet. An independent strip estimate gives 13.821 kg for the blanks. After the bends and intersecting junctions are modelled, the as-formed metal totals 12.977 kg. The two silicone bond interfaces add 3.450 kg. Each kit gets its share of the 17.271 kg flat-stock procurement provision. The fitted lengths per wire family sum to 102.960 m for trunk conductors, 396.448 m for individual tile feeds and 23.840 m for the converter downleads. Unbonded ends and service seams require a separate hot-spot check. [Fitted cut schedule](../cad/saddles.json) · [Independent stock calculation](saddle_budget.py)

NuSil lists 1.49 W/(m·K) as typical bulk conductivity for CV-2946 and specific gravity of 1.53. DuPont lists typical Kapton HN conductivity of 0.20 W/(m·K) at 296 K. The installed harness needs a thermal conductance measurement through its complete electrically insulated jacket, adhesive and metal saddle. Thermal cycling and dielectric tests must include the flex loops and terminal transitions. [NuSil material data](https://www.nusil.com/us/en/product/27944465/cv-2946thermally-conductive-controlled-volatility-silicone) · [DuPont film data](https://www.dupont.com/content/dam/dupont/amer/us/en/ei-transformation/public/documents/en/EI-10206-Kapton-HN-Data-Sheet.pdf)

### Leaf mounting hardware

Each compute leaf transfers the load of its 78 radiating tiles through four bolted mounts per tile. The hollow spacers keep the thin faceplates clear of the transverse structure. Their captive bolts, isolation seals, washers and locknuts permit removal of a single tile. A keyed collar locates each mount on a 28 mm composite transverse tube. The 28 tubes on the pair connect at 84 crossovers to the three longitudinal backbones on each leaf. Long bonded bands span backbone segment splices. The first transverse tube transfers hinge loads into its moving root arms. The fixed hinge shoes connect through diagonal braces to the bus. The endpoint fins have their own clamps, feet, fasteners and stays. [Dimensional stock takeoff](support_budget.py) · [Native mounting components](../cad/leaf_support.py)

The frame-kit estimate includes each machined blank, tube, mount foot, fastener and adhesive sleeve. The annular film estimate uses a 0.05 mm radial bond thickness and the project epoxy density of 1,150 kg/m³. Torque and axial retention of the parts depend on adhesion to their actual prepared metal and composite surfaces. Proof-load the installed joint and check bond shear after thermal cycling. The electrical isolation washer at each tile has a separate stock entry. [Cut and fit schedule](../cad/leaf_support_budget.json)

### Generator load paths and magnesium feed

The cant bearing has separate radial liners and axial thrust washers. A 16-tooth pinion drives a 160-tooth crown with an 11 mm face, with the motor reaction taken by its fixed flange. A keyed shaft and bolted hub connect the wheel drive to its momentum rim. The mounted avionics rest on three braced equipment decks. The CAD stock and its purchase allowance are itemized under the original generator component names. [Machined fittings takeoff](support_budget.py) · [Native assembly checks](../cad/native_checks.json)

Each pod routes magnesium vapour through a titanium tube with a 44 mm bore and 0.45 mm wall. A ceramic electrical break supports the resistance film, and six thin, spaced titanium screens limit radiation. The 120 mm bellows flexes across the gimbal. The gear-driven shutter presents an 18 mm opening. A 76 × 32 mm graphite strap and clamping shoes couple each power processor to its radiator, while four 16 mm graphite conductors collect heat from the hot head. Verify conductance, screen emissivity, vapour throughput, deposition and bellows leak rate on a hot, articulated assembly. [Feed and thermal fittings](support_budget.py) · [Installed pod geometry](../cad/bus_support.py)

## Released mass basis

| Boundary | Released lines | Mass (kg) |
|---|---:|---:|
| Generator dry | 65 | 901.116 |
| Two magnesium billets | 1 | 60.000 |
| Generator wet | 66 | 961.116 |
| Compute host including feeder, converter fins and tile radiators | 18 | 1,096.363 |
| Installed pair wet | 84 | 2,057.479 |

Open the JSON to look up geometry, quantity, unit mass, installed mass, material construction, manufacturing method, mating interfaces, failure response and power/heat path for a component. For a spreadsheet, open the tab-separated notes directly. A counted set such as the vane folding latch set contains the clips listed in its geometry field. A procured electronics assembly includes its internal contacts and interconnects. The JSON identifies each line by assembly and the exact component name in the source. [Component register](register.json) · [Fabrication, interfaces and failures by part](component_notes.tsv)

“Composition mass fraction” reproduces the owner's mass-estimating recipe. “Construction” identifies the proposed physical stack or assembly and its governing material property. “Candidate stock” gives the engineering material choice for procurement development. These three fields describe the same hardware. For example, the gimbal's single booked aluminium allocation buys a carrier, clevis, bearings and captive hardware. Assigning every gram of that unit to elemental aluminium would overstate the metal inventory. The old recipes use generic electronics and composite fractions. Supplier certificates and weighed subassembly tear-downs are needed for an elemental inventory. All dimensions, recipes, material grades and operating values are project **ASSUMPTIONS** except where identified as calculated from those inputs.

The production boundary uses the current-grade generator row set and the 48 V host. The root to endpoint conductor line counts each of its two 4 m poles separately. Four distribution poles follow, one positive and one return per leaf. Thermal finishes, clamped interfaces and thermal straps transfer or reject the losses already charged at the source component. The energy-path descriptions in the register assign each loss to that hardware path once. The analysis ledger supplies the operating-case wattages. [Generator calculation and circuit](../../collector/out/industrial_generator.json) · [Host procurement](../../collector/out/hosts.json) · [Independent operating point](../../../review1127/SWX.md)

The primary frame carries the deployed wing loads through its keyed sleeves, root gimbal and hub yoke. The cassette edge latch, captive pin, guide saddle and root assembly each retain their own procurement line. Individual screws and retainers included inside a bought assembly are charged to that assembly. CAD includes them as placed parts. The costing recipes and drawings are two views of the same hardware. [Released CAD procurement ledger](../../collector/cad/exports/collector_bom.json) · [Component geometry and fold sequence](../../collector/notes/cad_spec.md)

## How to reproduce the register

Run these commands from the project root. The first check replays the original 84 procurement rows from the released design. The second rebuilds the revised purchase estimate before STEP reconciliation. The third verifies the STEP file and modelling-source hashes, placed stock volumes, bought equipment allowances, material sums and the saved installation register.

```sh
design/.venv-dyson/bin/python design/swarm/satellite/materials/build.py --check
design/.venv-dyson/bin/python design/swarm/satellite/materials/build_installed.py --procurement-basis --check
design/.venv-dyson/bin/python design/swarm/satellite/materials/build_installed.py --check
design/.venv-dyson/bin/python design/swarm/satellite/materials/build_installed.py --output /tmp/swarm-materials-register.json
```

## Source evidence and remaining tests

- NASA's ISS roll-out array documents a flexible blanket and deployable composite booms. It supports the choice of flexible PV architecture. This vehicle's pinned segment connections, tension system and return spring need deployment, hot-jam and cycling tests with the flight laminate. [NASA ROSA](https://www.nasa.gov/directorates/stmd/impact-story-roll-out-solar-arrays/) · [NASA mechanism families](https://www.nasa.gov/smallsat-institute/sst-soa/structures-materials-and-mechanisms/)
- IKAROS demonstrated an electrically switched liquid-crystal film that changed solar torque. The proposed patches need separate tests of optical contrast, drive voltage, life and adhesion. The gimballed metal vanes use a different actuator. [JAXA IKAROS experiment](https://www.jaxa.jp/press/2010/07/20100723_ikaros_e.html)
- NASA describes conductive straps, clamped joints, thermal coatings and heat pipes for spacecraft thermal control. For this design, measure sheet spreading, TIM resistance, pipe transport limits, freeze/thaw survival and aged optical properties on an integrated test article. [NASA spacecraft thermal control](https://www.nasa.gov/smallsat-institute/sst-soa/thermal-control/)
- Makela and colleagues demonstrated magnesium-fed Hall discharge in a vacuum laboratory. Feed life, dry neutralizer emission, erosion and deposition on flight optical surfaces remain tests for this pod. [Michigan Tech publication](https://digitalcommons.mtu.edu/michigantech-p/13906/)
- NASA flew a compact optical terminal on the TBIRD mission. The satellite crosslink needs its own optical alignment, thermal stability, acquisition and shutter tests in the planned viewing geometry. [NASA Pathfinder Technology Demonstrator](https://www.nasa.gov/smallspacecraft/pathfinder-technology-demonstrator/)

These sources were opened on 27 November 2026. They establish technology examples. Hardware dimensions, service life, mass, installed optical performance and electric/thermal allocations come from the project models.
