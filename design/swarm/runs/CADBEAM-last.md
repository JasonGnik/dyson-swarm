Completed the BEAM concept CAD package with **eight annotated 1920 × 1080 renders and nine STEP/GLB assembly pairs**. All **960 STEP solids** reopened and matched their source positions and dimensions. The handoff includes the [CAD README](/workspace/dyson-swarm/design/swarm/beaming/cad/README.md), [bill of materials](/workspace/dyson-swarm/design/swarm/beaming/cad/exports/bom.json), and [verification results](/workspace/dyson-swarm/design/swarm/beaming/cad/exports/verification.json).

| Render group | Plates |
|---|---|
| Collector transmitter | [Hero](/workspace/dyson-swarm/design/swarm/renders/beaming_transmitter_hero.png) · [Exploded assembly](/workspace/dyson-swarm/design/swarm/renders/beaming_transmitter_exploded.png) · [Cold-plate cutaway](/workspace/dyson-swarm/design/swarm/renders/beaming_tile_cutaway.png) |
| Station optical receiver | [Field hero](/workspace/dyson-swarm/design/swarm/renders/beaming_receiver_hero.png) · [Tile cutaway](/workspace/dyson-swarm/design/swarm/renders/beaming_receiver_cutaway.png) |
| Gateway and rectenna | [Relay pack](/workspace/dyson-swarm/design/swarm/renders/beaming_relay_or_coronal_emitter.png) · [RF tile cutaway](/workspace/dyson-swarm/design/swarm/renders/beaming_rf_section.png) · [Four mounting options](/workspace/dyson-swarm/design/swarm/renders/beaming_rf_mounts.png) |

**Key numbers and open problems**

- The **5 m** optical terminal has a **277 kg** installed allocation. At nameplate, **40 kW DC** divides into **14 kW optical output** and **26 kW heat**.
- The **1 m² optical space tile** weighs **5.568 kg** and carries **16 submodules**. Section views identify the layers shown at **20× thickness**.
- The **1 m² station rectenna** weighs **3.488 kg** and contains **256 receiving packages**.
- The populated RF card is **1.195 mm** thick against a **0.6 mm** allowance. Package seating and clearance remain unresolved.
- The selected relay gateway weighs **1,048 kg** per **250 kW** pack, including **31 radiator panels** totaling **124 m²**.
- The modeled gateway rejects **88.46 kW** against **87.5 kW** of nameplate heat. Losing one panel leaves a **1.89 kW shortfall** at full load.
- The conditional **1 MW** station case requires an optical field **173.35 km** on a side. Field support, power collection and cold receiver performance remain unqualified. BEAM assigns **0 W firm remote capacity**.