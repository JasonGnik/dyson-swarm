# Stellar engine - concept CAD v3

**UNVERIFIED concept CAD - v3**

Jason King's concept pairs a swarm of 1 km solar lifting mirrors with a 44 km Caplan-type engine station. The mirrors concentrate sunlight on a photospheric patch. The station concept collects lifted plasma, returns hydrogen sunward and uses the helium feed for its outward exhaust. The project design and calculation assumptions are in [DESIGN.md](../../DESIGN.md).

## Source files

| File | Role |
| --- | --- |
| [v3_params.py](v3_params.py) | Shared read-only YAML loader and paths. |
| [mirror_detail.py](mirror_detail.py) | Mirror envelopes, materials and illustrative hardware dimensions. |
| [mirror_v3.py](mirror_v3.py) | Build123d mirror assemblies, export generation and render mesh staging. |
| [mirror_blender.py](mirror_blender.py) | Mirror materials, lighting, cameras and projected annotations. |
| [station_detail.py](station_detail.py) | Station envelopes, materials and illustrative subsystem geometry. |
| [station_v3.py](station_v3.py) | Build123d station assembly, exports and STEP reimport validation. |
| [station_blender.py](station_blender.py) | Station rendering and Pillow annotation, including the intake half-section. |
| [swarm_scene.py](swarm_scene.py) | Configures and invokes the swarm renderer, then composes the annotated plates. |
| [swarm_blender.py](swarm_blender.py) | Renders the orbital context and scale ladder using the existing GLBs. |
| [overview_sheet.py](overview_sheet.py) | Composes six finished plates into a single Pillow overview. |
| [STATUS.md](STATUS.md), [runs/](runs/) | Checkpoints and historical run records. |

## Render plates

All PNGs are 1920 × 1080. Sizes are from `ls -lh`. Use the individual plates to read the fine callouts and section labels.

| File | Size | View |
| --- | ---: | --- |
| [overview_sheet.png](renders/overview_sheet.png) | 852K | Six-view review sheet combining station, mirror and swarm views. |
| [mirror_hero.png](renders/mirror_hero.png) | 692K | Deployed film with boom-tip and hub insets. |
| [mirror_hub_detail.png](renders/mirror_hub_detail.png) | 666K | Bus, avionics, payout and deployment hardware. |
| [mirror_tip_detail.png](renders/mirror_tip_detail.png) | 385K | Articulated vane and boom tip. |
| [mirror_stowed.png](renders/mirror_stowed.png) | 728K | Compact package with a human scale reference. |
| [mirror_exploded.png](renders/mirror_exploded.png) | 418K | Exploded hub assembly. |
| [station_hero.png](renders/station_hero.png) | 1.1M | Three-quarter Caplan station view. |
| [station_side.png](renders/station_side.png) | 727K | Side elevation with axial dimensions and directions. |
| [station_core_detail.png](renders/station_core_detail.png) | 903K | Fusion core, field coils and nearby services. |
| [station_intake_detail.png](renders/station_intake_detail.png) | 547K | Magnetic collector and axial half-section. |
| [station_exploded.png](renders/station_exploded.png) | 712K | Axial subsystems, frame and representative radiator wings. |
| [swarm_context.png](renders/swarm_context.png) | 467K | Orbital context, illustrated mirror distribution and flow paths. |
| [swarm_scale_ladder.png](renders/swarm_scale_ladder.png) | 410K | Orbit, station, aperture, bus and star-tracker scale references. |

## Exports

STEP assemblies use millimetres. STL is unitless with coordinates in millimetres and preserves separate component shells with overlapping or coincident interfaces. GLB coordinates are metres, with material groups and additional visual detail where applicable.

| File | Size | Contents |
| --- | ---: | --- |
| [mirror_v3.step](exports/mirror_v3.step) | 7.4M | Deployed mirror assembly. |
| [mirror_hub_v3.step](exports/mirror_hub_v3.step) | 4.5M | Hub and deployment hardware detail assembly. |
| [mirror_v3.stl](exports/mirror_v3.stl) | 26M | Tessellated deployed mirror solids. |
| [mirror_v3.glb](exports/mirror_v3.glb) | 9.7M | Material-grouped deployed mirror, including mesh-only details. |
| [mirror_stowed_v3.glb](exports/mirror_stowed_v3.glb) | 1.6M | Material-grouped stowed mirror. |
| [mirror_v3_bom.json](exports/mirror_v3_bom.json) | 307K | Part inventory, source dimensions, film estimate and stowed metadata. |
| [station_v3.step](exports/station_v3.step) | 21M | Station assembly across nine subassemblies. |
| [station_v3.stl](exports/station_v3.stl) | 73M | Tessellated station part shells. |
| [station_v3.glb](exports/station_v3.glb) | 26M | Station mesh grouped by subsystem and material. |
| [station_v3_bom.json](exports/station_v3_bom.json) | 26K | Station subsystem inventory, envelopes and radiator reporting inputs. |

## Geometry inputs

The keys below refer to [params.yaml](../../params.yaml). Values in the detail modules supply additional illustrative geometry.

| YAML keys | Use |
| --- | --- |
| `lifting_mirror.side_m` | Square aperture and dependent mirror geometry. |
| `cad.mirror.hub_width_m`, `hub_depth_m`, `assembly_clearance_m` | Bus size and assembly offsets. The hub width also sets the swarm ladder's bus reference. |
| `cad.mirror.visual_film_thickness_m`, `edge_cord_diameter_m` | CAD film and baseline edge cord. |
| `cad.mirror.vane_length_m`, `vane_width_m`, `vane_thickness_m`, `pv_thickness_m` | Vane envelopes and PV thickness. PV footprint comes from `calcs/out/01_mirrors.json` at `lifting.pv_area.value`. |
| `lifting_mirror.areal_density_g_m2`, `cad.mirror.film_density_kg_m3` | Film mass and equivalent thickness reporting. |
| `cad.engine_station.collector_outer_diameter_km`, `collector_inner_diameter_km`, `collector_length_km` | Intake taper and axial envelope. |
| `cad.engine_station.separator_diameter_km`, `separator_length_km`, `core_diameter_km`, `core_length_km` | H/He separator and fusion core envelopes. |
| `cad.engine_station.nozzle_inlet_diameter_km`, `nozzle_exit_diameter_km`, `nozzle_wall_km`, `nozzle_length_km` | Primary nozzle envelope. |
| `cad.engine_station.return_diameter_km`, `return_bore_km`, `return_length_km` | Hydrogen return accelerator envelope. |
| `cad.engine_station.radiator_length_km`, `radiator_width_km`, `radiator_thickness_km`, `assembly_clearance_km` | Representative radiator wing dimensions and axial subsystem spacing. |
| `lifting_mirror.radius_AU`, `engine.radius_AU`, `constants.AU_m`, `constants.R_sun_m` | Orbit and station placement, solar radius and unit conversion in the swarm scene. |
| `engine.hardware_mass_kg`, `engine.radius_AU` | Station BOM metadata. Required radiator area and sphere fraction are read from the `realistic` case in `calcs/out/02_engine.json`. |

## Regeneration

Run from `design/cad/v3`. The CAD builders read the existing calculation JSONs above. The following sequence overwrites generated files in `exports/` and `renders/` and uses temporary directories for intermediate render passes.

```bash
set -e
export PYTHONDONTWRITEBYTECODE=1
PY=/workspace/dyson-swarm/design/.venv-dyson/bin/python
BLENDER=/opt/blender-dl/blender-4.2.3-linux-x64/blender
mirror_work=$(mktemp -d /tmp/cad-v3-mirror.XXXXXX)
station_work=$(mktemp -d /tmp/cad-v3-station.XXXXXX)

"$PY" mirror_v3.py --render-data "$mirror_work"
"$PY" station_v3.py

"$BLENDER" -b --factory-startup -t 8 --python-exit-code 1 -P mirror_blender.py -- "$mirror_work"
"$BLENDER" -b --factory-startup -t 8 --python-exit-code 1 -P station_blender.py -- "$station_work"
"$PY" station_blender.py "$station_work"

"$PY" swarm_scene.py all
"$PY" overview_sheet.py
```

To rebuild just the overview from the current plates, run `"$PY" overview_sheet.py` with the `PY` path above. The overview uses the system DejaVu Sans fonts.

## Engineering caveats

- The 1 km mirror's approximately **4.2 µm** equivalent film thickness assigns the full 6 g/m² loading to film. CAD uses **0.3 m** for visibility. The mirror hero also enlarges ripstop tapes, seams, perimeter cords and boom rigging.
- The station's drawn radiators are **representative panels**. The design calculation calls for approximately **1.6 × 10²¹ m²** of radiator footprint. Effective area, heat transport and support of the distributed radiator field remain unresolved.
- The subcomponent dimensions and routing in `mirror_detail.py` and `station_detail.py` are illustrative and unverified by engineering calculations. Mirror mass allocation, deployment and flight loads remain open, as do station hardware performance and integration.
- The swarm context preserves the Sun and orbit radius to scale while enlarging each illustrated mirror by approximately **277,000×** and the station by **153,000×**. The 2,800 drawn mirrors, reflected paths and material flows depict the concept schematically. The scale-ladder plate uses a separate scale bar for each panel.

## Export reopen results

Build123d reopened all three STEP assemblies and counted their solids. Trimesh loaded the GLBs as scenes and the STLs as single mesh containers with processing disabled. Triangle totals sum stored mesh faces. Each GLB had one scene node per stored mesh, and each STL mesh contains multiple part shells.

| Export | STEP solids | Meshes | Triangles |
| --- | ---: | ---: | ---: |
| `mirror_v3.step` | 565 | — | — |
| `mirror_hub_v3.step` | 397 | — | — |
| `station_v3.step` | 1,670 | — | — |
| `mirror_v3.glb` | — | 82 | 560,162 |
| `mirror_stowed_v3.glb` | — | 44 | 91,034 |
| `station_v3.glb` | — | 54 | 1,515,100 |
| `mirror_v3.stl` | — | 1 | 528,354 |
| `station_v3.stl` | — | 1 | 1,515,100 |

Both mirror STEP files passed solid validity checks on reimport. The station check (`"$PY" station_v3.py --verify-step`) confirmed the assembly count and span. All station solids passed after Open CASCADE normalized edge parameters on 129 solids in memory using the verifier's 0.1 mm tolerance. These are file and geometry checks. Engineering verification remains open.
