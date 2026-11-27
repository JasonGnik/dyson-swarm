# Terminal CAD handoff

Build the two surface logistics scenes and the post-rendezvous receiving scene at actual equipment scale. The tables identify existing MOON and MERC hardware to instance in the scene. Their masses remain on their owners’ bills. Dimensions follow each owner's outer envelope. Quantities for the Mercury thermal reservation are a proposed assignment within the 100-group inventory.

## Moon landscape and ground equipment

For the hero, use the Connecting Ridge terrain in MOON's local east/north/up frame. Place the 32 × 18 m receiving yard on the campus at the proposed local (+80, −36) m offset. Instance ten campuses in the district overview. Show one surface freight yard at equipment scale, the ridge solar sectors in the distance and the approaching low-speed haul road. Identify the **factory site surveyed for lighting**, the **unallocated transport corridor** and the **post-rendezvous depot** as distinct places. Keep corridor extent, centerline and destination trajectory undimensioned. Include scale bars on each inset. The Moon owner provides the mast elevations and individual shop coordinates. [MOON CAD](../../moon/notes/cad_spec.md)

| Ordinary ground article | Per campus / district | Dimensions m | kg each / conditional local kg | Construction / callouts |
|---|---:|---|---:|---|
| Packing and inspection bench | 2 / 20 | 4.5 × 1.8 × 2.1 | 2,300 / 670 | Al frame 700 kg, handling and weighing 420 kg, closed fixture 510 kg, readers 280 kg, actuators and cables 390 kg |
| Storage stillage | 30 / 300 | 1.5 × 1.2 × 1.2 | 150 / 74 | Al frame, ceramic liner, lid and seals. Draw three rows of ten with handling access. |
| Shared equipment footing block | 240 / 2,400 in campus inventory | 0.8 × 0.5 × 0.25 | 250 / 245 | Cast glass ceramic with replaceable clamp. Assign foundation blocks to the yard only after footing tests. |
| Wing and tracker | 800 / 8,000 | 5 × 3 × 0.13 | 79 / 18 | Si laminate, battens, encoder and tracking yoke. Whole-campus field. |
| Mast and shoes | 800 / 8,000 | 6 × 0.4 mast, four 0.30 × 0.25 × 0.04 shoes | 78 / 55 | Pinned Al lattice and ceramic shoes |
| Factory feeder equipment | 40 / 400 | 2.4 × 1.2 × 2, four 250 m reels | 1,200 / 410 | Al pairs, fiber, MPPT and disconnect |
| Heated 140 kWh factory pack | 78 / 780 | 1.8 × 1.0 × 1.0 | 1,050 / 70 | 900 kg cells/BMS plus 150 kg thermal enclosure |
| Factory warm radiator | 300 / 3,000 | 2.5 × 4 × 0.08 | 125 / 75 | One active side, integrated shade and branch shutoff |
| Pump and drain package, shared warm and cold loops | 8 / 80 | 2 × 1.5 × 2 | 2,300 / 420 | Duty and standby pumps, exchanger and valves |

For the power-park detail, cut the heated storage box at the service access face. Group the 78 boxes in six rows of thirteen per industrial campus. Mark the dark-survival bus and the separately metered freight load. The freight comparison draws 25.60 kW per campus during production. Label the metering interval as one hour. The factory pack belongs to survival and production scheduling. [Industrial equipment and power ledger](../../moon/out/industrial.json)

**Ordinary berth after rendezvous.** Use a carrier alongside the truss with matched motion. Explode one berth, arm, inspection drawer and four stock positions, leaving the neighboring bay assembled. The arm transfers restrained cargo to the drawer, then to reserved storage. Show the mission interface to the historical free-flight catcher as an unresolved callout. The dimensioned truss and arm serve the slow docking interface. [Depot component schedule](../../moon/notes/cad_spec.md)

| Orbital warehouse part | Phase 3 count | Dimensions m | kg each | Material / function |
|---|---:|---|---:|---|
| Stock rack | 40 | 2.4 × 1.6 × 1.6 | 350 | Al struts, fabric nests and latches, 750 kg stock limit |
| Berth handling arm | 20 | 2.4 reach, 0.6 base diameter | 240 | Ti links, powered joints, grapple fixture |
| Receiving drawer | 10 | 1.3 × 0.8 × 1.5 | 190 | Calibrated inertial mass check, optics and lot reader |
| Docking truss | 10 | 4 × 3 × 2.4 | 580 | Al truss and compliant low-speed interface |
| Local power | 10 | 4 × 4 wing, 1.2 × 0.8 × 1.2 cabinet | 440 | Si cells, Al truss, regulator and 30 kWh buffer |
| Heat rejection | 20 | 2 × 3 × 0.08 | 85 | Al coldplate and tubes, coolant and coating |
| Service enclosure | 10 | 1.8 × 1.4 × 1.4 | 310 | Al shield, radio and interlocks |

The warehouse weighs 35,700 kg empty and holds 30,000 kg working stock. MOON budgets all warehouse hardware off-surface, with zero lunar-made mass credited. Depict the buffer as forty individually numbered occupied/free positions. The 240-working-hour downstream outage reserves all forty and leaves 6,000 kg of otherwise receivable cargo held upstream.

## Mercury landscape and thermal bank

For the hero, use MERC's 40 × 25 km district layout, the east support strip and the dry polar terrain class. The regional horizon is synthetic. Draw actual component scale in a second oblique view of the inbound inspection hall. Distinguish the 89° factory study from LOG’s 85° landing site. Place a dimensionless outbound service boundary beyond the yard. The stage after parking and the 0.64–0.66 AU product lane belong in an orbital inset. [MERC CAD](../../mercury/notes/cad_spec.md)

| Existing equipment | Count per group / district | Dimensions m | kg each | Materials / assumed local mass fraction |
|---|---:|---|---:|---|
| Covered inspection hall | 2 / 200 | 24 × 12 × 6 | 6,000 | Al frame, ceramic supports and glass isolation, 93% |
| Material handling cart | 4 / 400 | 5 × 3 × 2 | 2,000 | Al frame, Fe ways, bought drive and instruments, 77% |
| Spares and returns store | 2 / 200 | 12 × 8 × 5 | 3,000 | Al racks, oxide footing and purchased seals, 89% |
| Utility trench and connectors | 4 / 400 | 50 × 1 × 1 | 1,500 | Al conductors, ceramic duct and controls, 83% |
| Utility solar rack | 20 / 2,000 | 10 × 10 × 0.15 | 400 | Si, glass, Al and tracker, 82% |
| Shielded radiator cassette | 20 / 2,000 | 10 × 10 × 0.12 | 400 | Al channels, ceramic face, fluid and manifold, 90% |
| Pump and shade station | 4 / 400 | 6 × 4 × 3, folding shade | 1,000 | Al baffle, ceramic feet and purchased pumps, 70% |
| Isolation and distribution station | 4 / 400 | 3 × 2 × 2 | 1,000 | Al bus, ceramic insulation and purchased switches, 63% |

**Thermal cutaway.** Show a 380 K channel sheet facing the sky, ceramic emitting face, supply/return pipes, folding shade, pumped branch and an isolated cassette. Add one inset with warmer terrain in view. Reserve 1,340 installed cassettes across 67 groups for the 330 K case. Fourteen complete groups can be offline, leaving 1,060 active one-sided cassettes. Those installed panels weigh 536 t, with 482.4 t of conditional local material. The 268 existing pump/shade assemblies associated with these groups weigh another 268 t, of which 187.6 t is conditionally local. These are subsets of MERC's support bill. The stress case leaves 33 groups for other loads before considering cross-connections or outage reserves. A proposal to share them needs a coincident-load model. Pump curves, shade optical properties, direct solar leakage and fouling are unresolved. [Thermal cases](../out/massdriver.json) · [Owner support bill](../../mercury/out/mercury.json)

## Packaged payload and transfer hardware

Cut away an **ordinary shipping rack** in the inspection hall, retaining the covered neighboring rack for scale. Set the external envelope to 3.4 × 1.7 × 1.7 m. Show two generator racks and two host racks. Dimension only measured or allocated geometry, use callouts for folded panel volume, crush clearance and connector access pending a packing trial. Label the 1,100 kg static gross limit per rack. Never infer equal mass distribution from whole-consignment mass.

| Representative component from COL's earlier three-rack drawing | Geometry | Material | Unit kg |
|---|---|---|---:|
| Longeron | 3.40 m, 60 mm square, 3 mm wall | Al | 6.279 |
| Transverse tie | 1.70 m, 45 mm square, 2 mm wall | Al | 1.579 |
| Pallet base | 3.40 × 1.70 × 0.045 m | Bonded Al honeycomb | 15.606 |
| Folded-cassette tray | 0.65 × 0.65 × 0.055 m | Al skins with nesting posts | 0.600 |
| Interleaf | 0.625 × 0.625 × 0.00003 m | Polyimide | 0.0166 |
| Faceplate bumper separator | 1 × 1 × 0.002 m grid | Polymer | 0.115 |
| Dust cover | Full 3.4 × 1.7 × 1.7 m enclosure | Polyimide and grounding foil | 3.80 |

The four-rack package is a MERC allocation of 412.60 kg. Only COL's earlier three-rack assembly has individual part quantities. Scaling its sheet and tray counts by 4/3 would create fractional pieces and would mix two different packing arrangements. For fabrication, the four-rack bill still needs an integer packing map and measured loaded centers of mass. The collector drawing supplies lengths and material recipes for the visual detail. [COL stowage assembly](../../collector/notes/cad_spec.md)

**Transfer unit inset.** Show a separately carried stage and propellant lot in parking custody. Use MERC's four thruster head envelopes (0.60 × 0.55 × 0.65 m, 95 kg total, ceramic channels and purchased magnets/valves), four power-processor bays (0.8 × 0.6 × 0.45 m, 140 kg total, Al heat sinks and purchased electronics), three two-sided radiator leaves (5 × 3 m, 150 kg total including manifolds), and one 3.4 × 1.7 × 1.5 m avionics frame (90 kg, Al and sensors). The subtotal is 475 kg. Container tare adds 405.21 kg for 2,701.40 kg of Mg under MERC's 15% assumption. Volume, subdivision and support of those containers are open. This is the 6,459.24 kg total departure case. There is no extra rack-return credit.

## Drawing release boundary

The site views, warehouse and utility component schedules support planning and allocation. Detailed drawings for the active launcher stage, firing switches and storage, bucket/sabot, high-speed recovery, aiming and flight catcher are outside this handoff. The transport allowance remains an unallocated line in the mass model. A rendering of that allowance as hardware would imply geometry, mass and site selection the project has yet to establish.
