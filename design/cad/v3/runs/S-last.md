Completed Run S. The parametric Caplan station spans 44 km and contains 1,670 named solids across nine STEP subassemblies. All five annotated 1920 × 1080 renders were visually reviewed.

- **Renders** — [Hero](/workspace/dyson-swarm/design/cad/v3/renders/station_hero.png), [side elevation](/workspace/dyson-swarm/design/cad/v3/renders/station_side.png), [core detail](/workspace/dyson-swarm/design/cad/v3/renders/station_core_detail.png), [intake detail](/workspace/dyson-swarm/design/cad/v3/renders/station_intake_detail.png), [exploded assembly](/workspace/dyson-swarm/design/cad/v3/renders/station_exploded.png)
- **Exports** — [STEP](/workspace/dyson-swarm/design/cad/v3/exports/station_v3.step), [STL](/workspace/dyson-swarm/design/cad/v3/exports/station_v3.stl), [GLB](/workspace/dyson-swarm/design/cad/v3/exports/station_v3.glb), [BOM](/workspace/dyson-swarm/design/cad/v3/exports/station_v3_bom.json)
- **Scripts** — [Detail dimensions](/workspace/dyson-swarm/design/cad/v3/station_detail.py), [CAD and export](/workspace/dyson-swarm/design/cad/v3/station_v3.py), [Blender and annotations](/workspace/dyson-swarm/design/cad/v3/station_blender.py)

The radiator wings represent panel hardware. The calculated footprint is approximately **1.6 × 10²¹ m²**, or **3.6%** of a sphere at 0.4 AU. Subcomponent sizing and routing remain illustrative.

On STEP reimport, Open CASCADE flagged edge parameters on 129 solids. All 1,670 passed validation after in-memory normalization using `station_v3.py --verify-step`. The STL preserves individual part shells and their joint overlaps.