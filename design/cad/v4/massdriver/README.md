# Mass-driver program terminal and depot CAD

The three engineering plates show the receiving and cooling hardware reviewed on 27 November 2026. Open the [lunar freight plate](renders/lunar_receipt.png), [Mercury cargo plate](renders/mercury_cargo.png) or [Mercury cooling plate](renders/mercury_heat.png). All are 1920 × 1080. Exploded positions appear only in the illustrations. All three exchange formats represent the assembled articles, including the internal parts.

| Assembly | STEP | STL | GLB | Components and mass |
|---|---|---|---|---|
| Orbital assay tray | [STEP](exports/lunar_tray.step) | [STL](exports/lunar_tray.stl) | [GLB](exports/lunar_tray.glb) | [BOM](exports/lunar_tray_bom.json) |
| Connecting Ridge surface court | [STEP](exports/moon_court.step) | [STL](exports/moon_court.stl) | [GLB](exports/moon_court.glb) | [BOM](exports/moon_court_bom.json) |
| Mg solids drum | [STEP](exports/magnesium_drum.step) | [STL](exports/magnesium_drum.stl) | [GLB](exports/magnesium_drum.glb) | [BOM](exports/magnesium_drum_bom.json) |
| External rack pallet | [STEP](exports/transfer_pallet.step) | [STL](exports/transfer_pallet.stl) | [GLB](exports/transfer_pallet.glb) | [BOM](exports/transfer_pallet_bom.json) |
| Ground pallet spreader pads | [STEP](exports/surface_spreaders.step) | [STL](exports/surface_spreaders.stl) | [GLB](exports/surface_spreaders.glb) | [BOM](exports/surface_spreaders_bom.json) |
| One radiator cassette | [STEP](exports/radiator_cassette.step) | [STL](exports/radiator_cassette.stl) | [GLB](exports/radiator_cassette.glb) | [BOM](exports/radiator_cassette_bom.json) |
| Mercury utility block | [STEP](exports/mercury_block.step) | [STL](exports/mercury_block.stl) | [GLB](exports/mercury_block.glb) | [BOM](exports/mercury_block_bom.json) |

STEP and STL use millimetres, Z up. GLB uses metres, Y up. The court inherits the named CAD2 freight assembly. The surface pad set and the pallet share a mating origin. The Mercury site is one 496-item block on a local flat datum. Display envelope volumes carry owner procurement masses. The cassette underside drawing enlarges a corner without changing proportions. Coating, adhesive, fluid and unmodeled margins do not appear as solids. CAD readback tests shape validity, solid counts, mesh counts and bounding boxes. Load checks cover only the specified static cases. [Verification](exports/verification.json) · [Component interfaces](../../../swarm/massdriver/accelerator/notes/interfaces.md) · [Review](../../../review1127/MD.md)

Run from the design directory. Scripts use one or two CPU threads. Rebuilding the Moon court requires the parent CAD2 freight-yard STEP.

```bash
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
py=.venv-dyson/bin/python
area=swarm/massdriver/accelerator
cad=cad/v4/massdriver
"$py" "$area/calcs/review.py"
"$py" "$area/calcs/cooling.py"
"$py" "$cad/build.py"
"$py" "$area/calcs/procurement.py"
"$py" "$area/calcs/fixtures.py"
"$py" "$area/calcs/pooling.py"
"$py" "$area/calcs/check.py"
export MD_RENDER_WORK="$(mktemp -d /tmp/md-plates.XXXXXX)"
export BLENDER_USER_CONFIG="$MD_RENDER_WORK/config"
for view in tray yard drum pallet panel site
do
  /opt/blender-dl/blender-4.2.3-linux-x64/blender -b --factory-startup -t 2 --python-exit-code 1 -P "$cad/render.py" -- "$view"
done
"$py" "$cad/plates.py"
"$py" "$cad/verify.py"
```
