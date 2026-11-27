Completed the Moon CAD package and visually inspected all six **1920 × 1080** plates. The [STEP assembly](/workspace/dyson-swarm/design/swarm/moon/cad/exports/moon_base.step) and [GLB model](/workspace/dyson-swarm/design/swarm/moon/cad/exports/moon_base.glb) both passed reopen checks against the current designer inputs. The [BOM](/workspace/dyson-swarm/design/swarm/moon/cad/exports/moon_bom.json) links geometry to the landed inventory. The [README](/workspace/dyson-swarm/design/swarm/moon/cad/README.md) documents regeneration and scale assumptions.

| Site and processing | Equipment and freight |
|---|---|
| [Moon base hero](/workspace/dyson-swarm/design/swarm/renders/moon_base_hero.png) | [Excavator detail](/workspace/dyson-swarm/design/swarm/renders/moon_excavator_detail.png) |
| [Processing plant cutaway](/workspace/dyson-swarm/design/swarm/renders/moon_processing_plant_cutaway.png) | [Freight acceptance hero](/workspace/dyson-swarm/design/swarm/renders/moon_mass_driver_hero.png) |
| [Exploded electrolysis cell](/workspace/dyson-swarm/design/swarm/renders/moon_exploded_plant_module.png) | [Stillage and weighing cart detail](/workspace/dyson-swarm/design/swarm/renders/moon_mass_driver_detail.png) |

**Key numbers and open engineering questions**

- **100,000 kg** across 69 landed BOM rows. Eighteen inventory-only rows cover supplies, spares and other hardware without separate CAD geometry.
- **4,022 STEP solids** across 201 placements. The assembly spans **380.715 × 203.667 × 7.582 m**.
- **80 tracking wings** provide 1,200 m² of PV aperture and a calculated **408 kW DC nameplate**.
- **44 radiator tiles** provide 260 m² of cold face and 180 m² of warm face. Terrain-dependent heat rejection remains unverified.
- **Two electrolysis cells** have a combined design feed of 12 kg/h. Cartridge life and removal clearances still require qualification.
- **Two 520 kg excavators** use opposed drums. Scoop geometry and wheel mesh are illustrative pending soil and traction tests.
- **0 t/year of freight dispatch is qualified.** The 120 t/year case assumes an external provider. The two mass-driver filenames show the surface handoff specified by the Moon designer. Accelerator coils and a flight sabot are outside that handoff.
- The site relief and enlarged Earth are illustrative. A terrain survey and polar horizon measurements are still needed to establish illumination and Earth visibility.