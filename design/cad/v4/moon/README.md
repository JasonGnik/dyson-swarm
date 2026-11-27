# Connecting Ridge lunar factory CAD

Open the [site plate](renders/site.png) for the layout, the [processing section](renders/process.png) for the melt cell and retort, the [freight plate](renders/freight.png) for surface custody, and the [offload plate](renders/landing.png) for the candidate ground interface.

The district carries ten industrial campuses and one retained pilot, for **8,827.377 t** of assigned surface equipment. The industrial geometry uses a flat east–north–up planning datum. The pilot has its own terrain datum. Its position relative to the ten parcels remains unsurveyed. The district file uses court footprints and simplified mast and wing solids so all ten parcels can be opened together. The campus file resolves every equipment row. Each close-up is a subset or an inspection pose of that inventory. [Owner handoff](../../../swarm/moon/notes/cad_spec.md) · [Review BOM](exports/moon_bom.json)

| Model | What it contains | Named solids | Surface meshes | Browser model |
|---|---|---|---|---|
| District layout | 400 twenty-wing sectors, 8,000 industrial wings, court and pad footprints | [STEP](exports/district.step) | [STL](exports/district.stl) | [GLB](exports/district.glb) |
| Industrial campus | One detailed campus, 5,425 equipment placements from 48 rows | [STEP](exports/campus.step) | [STL](exports/campus.stl) | [GLB](exports/campus.glb) |
| Retained pilot | One 26.377 t pilot, two pilot mast groups at owner terrain elevations | [STEP](exports/pilot.step) | [STL](exports/pilot.stl) | [GLB](exports/pilot.glb) |
| Melt cartridge | Installed working well, two independent conductors, insulating glands, hood, jacket, withdrawal arrangement | [STEP](exports/cartridge.step) | [STL](exports/cartridge.stl) | [GLB](exports/cartridge.glb) |
| Carbothermal train | Sectionable retort, detachable gas spool and one shared treatment skid in an inspection pose | [STEP](exports/carbon_train.step) | [STL](exports/carbon_train.stl) | [GLB](exports/carbon_train.glb) |
| Solar sector | Twenty wings and masts plus the local feeder | [STEP](exports/pv_sector.step) | [STL](exports/pv_sector.stl) | [GLB](exports/pv_sector.glb) |
| Landing and offload | Candidate circle, tiled service hardstand, four edge instruments, redeployed gantry and rover, visiting-vehicle interface proxy | [STEP](exports/landing.step) | [STL](exports/landing.stl) | [GLB](exports/landing.glb) |
| Freight handoff | Two weighing and packing benches plus 30 closed stillages at the proposed transport boundary | [STEP](exports/freight_yard.step) | [STL](exports/freight_yard.stl) | [GLB](exports/freight_yard.glb) |

STEP and STL coordinates are millimetres, Z up. GLB uses metres, Y up. STL contains component shells, including internal equipment. The detailed campus STL is about 540 MB. GLB preserves shared meshes and is the smaller interactive model. Material appearances, hidden routes and small fittings are concept geometry. Read allocated procurement masses from the BOM. Its stage counts exclude excavated soil, the external vehicle and the unallocated transport leg.

## Rebuild

Run from the v4 directory with the owner R3 source tree available. The Blender library, camera projections and intermediate images go into the temporary work directory. The verifier checks the unit balances, the exported triangle counts, the readback bounds, working clearances and shadow tests. The builder validates the uniquely referenced STEP solids and the location and solid count of each assembly instance.

```bash
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
py=/workspace/dyson-swarm/design/.venv-dyson/bin/python
blender=/opt/blender-dl/blender-4.2.3-linux-x64/blender
work=$(mktemp -d /tmp/cad2-moon.XXXXXX)
export BLENDER_USER_CONFIG="$work/blender-config"
"$py" moon/build.py "$work" district campus pilot cartridge carbon_train pv_sector landing freight_yard
"$py" moon/verify.py "$work"
for view in site cell carbon field landing yard stillage
do
    "$blender" -b --factory-startup -t 2 --python-exit-code 1 -P moon/render.py -- "$work" "$view"
done
"$py" moon/plates.py "$work"
```

The [CAD2 review](../../../review1127/CAD2.md) gives the measured differences from R3, physical assumptions, source links and remaining engineering work.
