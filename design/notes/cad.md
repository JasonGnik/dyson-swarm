# Stellar-engine concept CAD

The lifting mirror is the nearer-term engineering study. The Caplan station is a far-future schematic showing a magnetic intake ring, H/He separator, fusion core, helium-fed exhaust nozzle away from the Sun, and hydrogen return accelerator toward the Sun. Each STEP contains separate solids. Each STL uses millimetres and contains independent watertight shells. Small gaps separate component envelopes. [Caplan 2019, §3 and Fig. 3](https://doi.org/10.1016/j.actaastro.2019.08.027)

| Component | Baseline dimensions and sizing |
| --- | --- |
| Mirror film | 1,000 m square at 6 g/m². Assigning the entire areal-density allowance to film gives 6,000 kg. The equivalent thickness is 4.23 µm at an assumed 1,420 kg/m³. CAD uses 0.30 m for visibility. |
| Mirror hardware | Four 0.8 m diameter perimeter tension cords, 4 × 4 × 1.5 m central hub, 0.242 m square PV patch for electronics, four 30 × 18 m attitude vanes. |
| Station envelope | 0.4 AU heliocentric distance, 44 km axial span. Intake ring 24 km outer diameter, 20 km bore, 3 km axial length. |
| Station processing and jets | Separator 12 km diameter × 7 km long, core 16 km diameter × 12 km long, nozzle 8 to 18 km outer diameter × 13 km long, H accelerator 5 km diameter × 10 km long. |
| Station cooling | Two 12 × 9 km representative panels cover 2.16 × 10⁸ m². R waste heat of 8.41 × 10²⁶ W requires a 1.63 × 10²¹ m² footprint at 1,500 K, emissivity 0.90, and two emitting faces. Total emitting area is about 3.26 × 10²¹ m². The field is independently supported in the hover model. |

The dimensions and density under `cad:` in `params.yaml` are **UNVERIFIED** concept assumptions. The PV area comes from `calcs/out/01_mirrors.json`. The cooling footprint is calculated from `calcs/out/02_engine.json` using the waste heat and `params.yaml` radiator settings. The CAD JSONs report both models’ dimensions and part lists. [Mirror CAD data](../cad/mirror_cad.json) · [Station CAD data](../cad/engine_station_cad.json)

**Deployment and commissioning timescales are unresolved.** Mirror deployment duration depends on the unfurling sequence, tensioning and optical checkout. Station commissioning duration depends on orbital assembly, radiator deployment and staged checkout of the intake and jets.

Mirror laminate layup, hardware masses, tension loads, and attitude control remain open. Station internals, plume interaction, heat transport, radiator-field layout, and stationkeeping are outside these geometry models. Magnetic collection, lift efficiency, fusion ignition, and fusion-to-jet efficiency remain **UNVERIFIED**. [Mirror sizing](01_mirrors.md) · [Engine sizing](02_engine.md)
