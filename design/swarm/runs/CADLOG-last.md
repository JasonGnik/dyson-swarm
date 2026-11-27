Completed the logistics CAD package. The cruise transporter and lunar ascent stage have separate STEP and GLB exports. Both STEP files reopened successfully, and all 37 designer BOM line counts matched. [CAD files and regeneration instructions](/workspace/dyson-swarm/design/swarm/logistics/cad/README.md) · [CAD BOM](/workspace/dyson-swarm/design/swarm/logistics/cad/exports/cad_bom.json) · [Verification report](/workspace/dyson-swarm/design/swarm/logistics/cad/exports/verification.json)

| Render | Companion view |
|---|---|
| [Seed transporter hero](/workspace/dyson-swarm/design/swarm/renders/logistics_seed_transporter_hero.png) | [Exploded stages](/workspace/dyson-swarm/design/swarm/renders/logistics_seed_transporter_exploded.png) |
| [Lander cutaway](/workspace/dyson-swarm/design/swarm/renders/logistics_seed_transporter_cutaway.png) | [Propulsion detail](/workspace/dyson-swarm/design/swarm/renders/logistics_propulsion_detail.png) |
| [Fleet lineup](/workspace/dyson-swarm/design/swarm/renders/logistics_fleet_lineup.png) | [Landing and plume clearances](/workspace/dyson-swarm/design/swarm/renders/logistics_clearance_detail.png) |
| [Earth–Moon–Mercury trajectory map](/workspace/dyson-swarm/design/swarm/renders/logistics_trajectory_map.png) | [Freight build sequence](/workspace/dyson-swarm/design/swarm/renders/logistics_build_sequence.png) |

**Key numbers and open problems**

- **121.26 t** leaves high lunar orbit to deliver **10.00 t** of factory cargo. The ascent shuttle stays behind.
- **505 cruise solids and 37 ascent solids** passed STEP reopen checks, including placement checks for 22 propellant spheres and 30 shipping boxes.
- **12 solar wings** provide **1,440 m²** across a **70 × 28 m** deployed envelope.
- **40 of 48 ion heads** operate at **272 kW** total and produce **9.01 N** of modeled thrust.
- **320 m² of radiators** provide **166.7 kW** of modeled rejection against **125.3 kW** of cruise heat. I moved the banks outboard to clear their emitting faces. Thermal ray tracing remains open.
- The illustrative **16.8 × 28.0 × 11.9 m** collector package accommodates 50 terminal envelopes. The remaining equipment still needs a packing trial.
- The **10-year transfer** remains conditional on a dated gravity-assist solution reaching Mercury at or below **1.20 km/s** arrival excess speed.