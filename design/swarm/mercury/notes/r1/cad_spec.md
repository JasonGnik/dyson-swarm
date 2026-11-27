# Mercury factory CAD handoff

Show an uncrewed industrial cell on a dry polar crest. A mine and a sealed hot line feed a clean assembly bay downhill. The extended solar wings, warm vault, segregated radiators and cargo receiving yard should be visible as distinct facilities. The 100 t mass is landed machinery. Excavated slopes, vault stone, grading and the off-site freight service have separate boundaries.

## Coordinates and views

Use metres. X follows the crest, +Y runs downslope, +Z points along local vertical. All placements, panels and material selections below are **ASSUMPTION / engineering envelope**. Prepare a 1 km × 1 km terrain patch around (0,0) on a sphere of radius 2,439,700 m. At 500 m from a tangent point the surface falls only 0.051 m. Show planetary curvature on the distant horizon or a wider location inset. The local grade is an illustrative 3° across the works, with flat pads and sunken storage. No surveyed coordinates exist.

| Facility | Center (x,y) m or extent | Construction and clearances |
|---|---|---|
| Two mine cuts | (−290,100) and (−245,100), each top 30 × 16 m, bottom 18 × 8 m, depth 4 m | Benches and slopes subject to bearing tests. Nominal prismoidal volume 1,184 m³ each, 3.43 kt at 2,900 kg/m³. Extend or open another cut when exhausted. Retain 8 m haul lane. |
| Covered mill and volatile hall | (−105,80), 12 × 8 × 4.5 m | Dirty entrance faces mine. Separate covered hoppers for feed, sulfide-rich fraction and milled oxide. Two parallel lanes. |
| Electrolysis hall | (−80,80), 12 × 8 × 4.5 m | Two 3.5 m cells and bus racks, roof lifting panel, 1.2 m nominal service aisle, sealed product taps. |
| Refining/casting hall | (−55,80), 12 × 8 × 4.5 m | Two refining skids, casting stations, oxygen/condensate manifold. Place O₂ outside hot envelope behind berm. |
| Web and mechanical fabrication hall | (−30,80), 12 × 8 × 4.5 m | Two web lines alongside each other. Fold out rollers/extrusion cells on covered side pads. Shop volume is vacuum; individual chambers provide controlled gas and dust isolation. |
| Assembly and test hall | (−5,80), 12 × 8 × 4.5 m | Rail gantries along X, load lock on −X side. Place stowed sections in chamber, deploy full collector in orbit. |
| Repair/control hall | (20,80), 12 × 8 × 4.5 m | Machine tools and controls. Locate insulated thermal vault beside the hall at (22,94). |
| Survival vault | (22,94), 6.4 × 4.3 × 3.4 m envelope | 180 t local rock ≈ 62.1 m³ at 2,900 kg/m³. Slab stack has Al spreaders, vacuum blanket and ceramic support feet. Liner and charge loop are seed hardware. Put isolation valves and essential drawers at accessible end. |
| PV field | Four independently switched sectors near (±165,−150) and (±165,−345) | Each sector has twenty 10 × 5 m articulated wings in a 5 × 4 array. Preliminary 40 m center pitch. Show solar disk low and wings feathered. Shadow map and trench lengths require terrain design. |
| Radiator field | (−20,155) process and (80,155) clean | 40 panels of 6 × 4 m and 20 panels of 6 × 6 m. One sky-facing side counted. Use low-absorptance rear baffles, isolate the loops, show shadow edge on terrain. |
| Tailings | (−170,180), initial 60 × 30 m pad, maximum piled depth 4 m | Separate silicate residue, volatile condensates and reusable coarse rock. Capacity at assumed 1,600 kg/m³ loose bulk density ≈11.5 kt before side slopes. Show staged extensions; no berm mass on the plant bill. |
| Cargo halls | (75,80) and (92,80), each 12 × 8 × 4.5 m | Covered folded panels, hoists, soft pads, mass metering, inspection, segregated oxidizer filling. External service boundary beyond +X. |
| Replication assembly pad | (35,30), 32 × 24 m | Daughter cells ship as modules. Illustrate jig, removable roof, weigh station, unfolded field cassettes and local stone in a different material hatch. |

**Hero view.** Oblique perspective looking downslope toward mine, refinery, assembly, power, radiator fields and freight service boundary. Use low-angle sunlight, black sky and a visible sunlit ridge beyond. Include a separate plan at scale showing field spacing and the haul road. **Factory module cutaway.** Explode one of the parallel production lanes in flow order, labeling drum excavator, hopper, vapor trap, refractory hot cell, casting, Si refining, rolled web, string bonding, optical acceptance and packed cassette. Show the separation between a 1,600 °C-class melt vessel, its insulated outer shell and 390 K cooling circuit. **Freight detail.** Show the external mass-driver service in site context, with the CAD detail centered on the 5.4 m handling lift, weighed cradle, packed kit, barrier, transfer port and an independent orbital staging inset. The 11 t port group is a customer-side receiving and handling installation. Detailed accelerator/coil, fast carrier, track and release hardware have no build or qualification entry in this Mercury BOM. **Thermal detail.** Section the vault and one radiator panel; label slab stack, blanket gap, branch isolation, drainback vessel and celestial view.

## Installed hardware

Dimensions are installed equipment envelopes including voids. Each mass is an allocated subsystem mass. Metal densities multiplied by bounding-box volume would overstate mass. The CAD team can use the CSV directly for assembly metadata. Reserve is real mass with a manifest allocation, and local civil stock is additional.

<!-- PARTS -->

| Group / hardware | Qty | L × W × H (m) | kg each | Installed kg | Imported kg each | Material / purchased content |
| --- | --- | --- | --- | --- | --- | --- |
| mine / Opposed-drum digger | 2 | 3.2 × 2.1 × 1.8 | 1050 | 2100 | 147.0 | Al frame Fe teeth imported drives |
| mine / Haul cart with covered hopper | 3 | 3.5 × 2.2 × 1.9 | 760 | 2280 | 53.2 | Al-Mg chassis ceramic tracks |
| mine / Jaw mill and screen | 2 | 2.5 × 1.8 × 2.2 | 1380 | 2760 | 110.4 | Fe inserts ceramic jaws Al shell |
| mine / Weigh feeder and dust enclosure | 2 | 2.8 × 1.3 × 1.2 | 630 | 1260 | 31.5 | Al hopper and glass seals |
| refinery / Sealed de-volatilizer and condenser | 2 | 2.4 × 1.8 × 2.2 | 1150 | 2300 | 103.5 | ceramic retort Al cold end imported hot seals |
| refinery / Electrolysis vessel with replaceable liner | 2 | 3.5 × 2.5 × 2.8 | 3200 | 6400 | 384.0 | MgO-alumina refractory imported electrodes |
| refinery / Hot bus and regulated supply | 2 | 1.6 × 1.3 × 1.8 | 780 | 1560 | 171.6 | Al bus ceramic breaks imported switch modules |
| refinery / Settler and casting station | 2 | 2.7 × 1.9 × 2 | 1180 | 2360 | 59.0 | ceramic tundish Al framing |
| refinery / Zone refining and distillation bay | 2 | 2.6 × 1.6 × 2.1 | 1040 | 2080 | 124.8 | silica liner Fe housing imported controls |
| refinery / Gas trap and oxygen manifold | 2 | 2.2 × 1.3 × 1.7 | 400 | 800 | 48.0 | Al heat exchanger ceramic filters |
| fab / Strip caster and finishing rollers | 2 | 3.8 × 1.5 × 1.7 | 1050 | 2100 | 63.0 | Fe rolls Al bed ceramic bearings |
| fab / Si layer deposition and anneal chamber | 2 | 4.8 × 1.8 × 2 | 1550 | 3100 | 217.0 | Al vessel silica tooling imported sources |
| fab / Mask aligner contact and bond station | 2 | 2.2 × 1.5 × 1.8 | 620 | 1240 | 161.2 | Al stage quartz optics imported alignment head |
| fab / Extrusion and tube seam former | 2 | 3.5 × 1.5 × 1.6 | 760 | 1520 | 45.6 | Fe dies and Al bed |
| fab / Glass draw and cut line | 2 | 3 × 1.4 × 1.6 | 520 | 1040 | 26.0 | aluminosilicate tooling Al frame |
| fab / Filtered load-lock and pump | 2 | 1.6 × 1.2 × 1.6 | 250 | 500 | 75.0 | Al can imported bearings filters |
| assembly / Tile packaging and inspection cell | 2 | 2.4 × 1.6 × 1.9 | 680 | 1360 | 238.0 | Al stage silica optics imported metrology |
| assembly / Assembly arm on gantry | 2 | 6 × 3.2 × 2.8 | 980 | 1960 | 117.6 | Al structure Fe joints imported drives |
| assembly / Vacuum thermal and electrical test chamber | 1 | 4.5 × 3 × 3.1 | 1760 | 1760 | 211.2 | Al shell silica windows |
| assembly / Folding and cassette fixture | 2 | 4.2 × 2 × 1.8 | 580 | 1160 | 34.8 | Al jig ceramic pads |
| assembly / Optical checkout and leak cart | 2 | 1.2 × 0.9 × 1.5 | 380 | 760 | 133.0 | Al frame imported optics sensors |
| power / Articulated PV wing | 80 | 10 × 5 × 0.12 | 138 | 11040 | 13.8 | Si glass Al ribs imported drives |
| power / Field inverter and harness | 8 | 2.1 × 1.4 × 1.6 | 280 | 2240 | 50.4 | Al conductors ceramic feedthroughs imported switches |
| power / Survival battery drawer | 8 | 1.4 × 0.9 × 0.8 | 240 | 1920 | 180.0 | imported storage chemistry Al case |
| power / Power trunks and disconnects | 10 | 50 × 0.12 × 0.1 | 180 | 1800 | 10.8 | Al conductor ceramic standoffs |
| thermal / Process radiator panels | 40 | 6 × 4 × 0.09 | 118 | 4720 | 4.7 | Al channels emissive ceramic face |
| thermal / Clean-room radiator panels | 20 | 6 × 6 × 0.09 | 174 | 3480 | 7.0 | Al channels emissive ceramic face |
| thermal / Drainback pumps and accumulators | 4 | 1.8 × 1.1 × 1.5 | 420 | 1680 | 105.0 | Al shell imported working fluid seals |
| thermal / Shade baffle and piping cassettes | 6 | 12 × 4 × 0.35 | 270 | 1620 | 18.9 | Al foil standoffs and piping |
| general / Machine tool and additive repair bed | 2 | 3.8 × 2 × 2.1 | 1660 | 3320 | 199.2 | Fe ways Al frame ceramic tooling |
| general / Reference metrology and controllers | 2 | 1.3 × 0.9 × 1.7 | 600 | 1200 | 324.0 | imported chips optics Al racks |
| general / Utility and consumables skids | 3 | 2.4 × 1.8 × 1.7 | 660 | 1980 | 118.8 | Al frame silica vessels imported seals |
| civil / Unpressurized hall shell and sunshade | 6 | 12 × 8 × 4.5 | 620 | 3720 | 24.8 | Al truss basalt glass cloth foil |
| civil / Service crane and leveling rover | 2 | 4.2 × 2.2 × 2.6 | 1650 | 3300 | 231.0 | Al boom Fe joints imported drives |
| civil / Survey and power anchors | 20 | 1.1 × 0.5 × 0.5 | 49 | 980 | 2.9 | silicate foot Al mast |
| port / Freight staging enclosure | 2 | 12 × 8 × 4.5 | 1900 | 3800 | 95.0 | Al framing silicate deck |
| port / Handling lift and cradle | 2 | 5.4 × 3.2 × 2.8 | 2250 | 4500 | 225.0 | Al frame Fe hoist imported drives |
| port / Weighing bay and service fixtures | 3 | 3.6 × 2.5 × 2.2 | 900 | 2700 | 108.0 | Al frame ceramic load feet imported instrumentation |
| reserve / Rotating spares fixtures and stores | 7 | 2.4 × 1.4 × 1.5 | 700 | 4900 | 210.0 | assorted Al Si ceramic and imported bearings catalysts |
| reserve / Thermal vault liner and charging loop | 1 | 6.4 × 4.3 × 3.4 | 700 | 700 | 210.0 | Al shell multilayer foil ceramic feet and thermal straps |

Total **100,000 kg**. The element-by-element local mass for each line is in `out/parts.json`. Imported internals are purchased assemblies. Local products use assumed alloy and ceramic blends.

<!-- END PARTS -->

## Interfaces and fabrication detail

The field panels use hinged lightweight stiffeners and ceramic standoffs. Fold each 10 m wing into two 5 × 5 m half frames and subdivide the face into transportable strips for landing. The unfolded field and 12 m truss lengths are deployment dimensions. A packed-rack mass manifest is available from logistics. Clearance, center of mass, hold-down loads and cross-section in the landed vehicle still need verification. Power trunks in the parts inventory represent conductor-equivalent lengths. The actual terrain layout requires a distributed high-voltage trunk and extra locally drawn conductor.

For the field feeder, a provisional pair of 50 mm² Al conductors across a 350 m one-way sector run carries about 50 A at 10 kV and 0.5 MW. With assumed hot resistivity 4 × 10⁻⁸ Ω m this gives 0.56 Ω loop resistance, 28 V drop and 1.4 kW loss per sector. Four loops contain about 378 kg Al. The 1.8 t trunk allocation covers branches, routing, ceramic insulation and protection. Simulate shadow response at the actual relay layout; vacuum discharge across dusty insulation requires qualification.

The hot vessel envelope includes a ceramic hot face, sacrificial frozen melt or refractory lining, segmented insulation, tapped cold shell, thermal break and replaceable imported anode. A 0.8 m inside diameter × 0.65 m working depth provides roughly 0.327 m³ or 0.95 t of melt at assumed density 2,900 kg/m³. At 65 kg/h feed that is about 14.6 h nominal turnover per vessel. Accessible drain pot catches the heel before dormancy. Fit a hot-end coupon port and removable mist trap before the vacuum pump. Furnace hold-up is local feed, distinct from landed vessel dry mass.

Allow 1 m unobstructed web width at the Si and metallization stations. Draw an unwind, tension roller, inspection zone and take-up in each vacuum chamber. Use removable masks and sealed transfer tooling for imported junction coupons. Each cargo fixture contains stowed subsections. A complete collector spans multiple ground consignments. A nominal 10 t station transport batch is a metering convention; freight service determines flight packing and frequency. The manufacturing model uses aggregate annual cargo and reports whole commissioned collectors.

## Detail drawings within the mass allocations

All child masses below apply to one parent unit. Subtract them from the parent when exploding it. Dimensions are preliminary finished envelopes. Purchased valves, motors, electronics and optical heads stay as supplier assemblies.

| Parent (kg each) | Internal components, envelope, material, count × kg |
|---|---|
| Opposed-drum digger (1,050) | Al-Mg chassis 2.1 × 1.4 × 0.5 m, 1 × 260<br>ceramic-lined opposite-cutting drums Ø0.7 × 1.1 m, 2 × 140<br>sealed wheel/drive pods 0.45 × 0.35 × 0.35 m, 4 × 62<br>Al hopper 1.1 × 0.85 × 0.65 m, 1 × 122<br>battery and sealed control drawer 0.7 × 0.5 × 0.35 m, 1 × 140. |
| Electrolysis vessel (3,200) | Refractory liner Ø1.3 × 1.1 m, 1 × 850<br>reinforced cold shell 2.0 × 1.9 × 1.8 m, 1 × 655<br>removable hot-face electrode lid Ø1.1 × 0.5 m, 1 × 390<br>ceramic insulation box 2.3 × 2.2 × 2.2 m, 1 × 475<br>Al cooled lower taps 0.8 × 0.5 × 0.5 m, 2 × 170<br>ceramic-footed mobile base 3.5 × 2.5 × 0.4 m, 1 × 490. |
| Devolatilizer (1,150) | Ceramic rotary retort Ø0.75 × 1.7 m, 1 × 430<br>insulated furnace casing 2.0 × 1.4 × 1.3 m, 1 × 280<br>interchangeable Al/silica vapor trap Ø0.35 × 0.7 m, 2 × 75<br>feed lock and drive 0.7 × 0.6 × 0.7 m, 1 × 180<br>gas assay manifold 0.6 × 0.4 × 0.5 m, 1 × 110. |
| Zone-refining skid (1,040) | Silica-lined trough 1.8 × 0.4 × 0.35 m, 1 × 140<br>translating heater and drive 0.55 × 0.7 × 0.7 m, 1 × 210<br>Al enclosure 2.6 × 1.6 × 1.7 m, 1 × 270<br>vacuum pump and traps 0.8 × 0.7 × 0.9 m, 1 × 190<br>Fe bed and controller 2.6 × 1.6 × 0.35 m, 1 × 230. |
| Strip line (1,050) | Fe roll pair Ø0.24 × 1.15 m, 2 × 190 hollow rolls<br>Al frame 3.8 × 1.5 × 1.2 m, 1 × 320<br>ceramic-lined feed and heated die 0.65 × 1.20 × 0.5 m, 1 × 180<br>drive and gap metrology 0.6 × 0.5 × 0.8 m, 1 × 170. |
| Si deposition chamber (1,550) | Ribbed Al shell 4.8 × 1.8 × 1.6 m, 1 × 510<br>carrier rollers Ø0.15 × 1.1 m, 6 × 26<br>heated substrate platen 1.3 × 1.1 × 0.25 m, 1 × 240<br>source and annealing heads 1.2 × 0.5 × 0.45 m, 2 × 155<br>inspection and tension control 0.6 × 0.6 × 0.8 m, 1 × 154<br>ceramic-footed bed 4.8 × 1.8 × 0.4 m, 1 × 180. |
| Optical packaging/inspection cell (680) | Al isolation table 2.4 × 1.6 × 0.4 m, 1 × 210<br>controlled enclosure 2.2 × 1.4 × 1.5 m, 1 × 120<br>pick/bond head 0.5 × 0.5 × 0.6 m, 1 × 105<br>imported alignment microscope/metrology 0.6 × 0.35 × 0.55 m, 1 × 85<br>fixtures and control rack 0.7 × 0.6 × 1.1 m, 1 × 160. |
| Field PV wing (138) | Segmented Si/glass/circuit face 50 m² at 1.5 kg/m², 1 × 75<br>folding Al rib frames 5 × 5 × 0.09 m, 2 × 18<br>gimbal and passive feather spring Ø0.3 × 0.36 m, 1 × 18<br>protected branch harness 10 m, 1 × 9. |
| Warm panel (118) | Al channel/skin 6 × 4 × 0.045 m, 1 × 76<br>rear standoffs and edge frame 6 × 4 × 0.09 m, 1 × 23<br>header and couplings 4 m assembly, 1 × 15<br>ceramic optical finish, 24 m² × 0.167 kg/m² nominal, 4 kg. |
| Clean panel (174) | Al channel/skin 6 × 6 × 0.045 m, 1 × 114<br>rear frame 6 × 6 × 0.09 m, 1 × 34<br>header and couplings 6 m assembly, 1 × 20<br>ceramic optical finish, 36 m² × 0.167 kg/m² nominal, 6 kg. |
| Service module (no additional mass) | Depict a 12 × 8 × 4.5 m hall with one 2.4 × 1.8 m utilities skid, two 1.3 × 0.9 m controller racks and one machine bed. Make separately removable panels for the vault, casting tooling, measurement bench and transverse gantry. Site totals come exclusively from the installed-hardware table. |
