# CAD v4: Case S photon statite cap (UNVERIFIED concept CAD)

v4 follows the converged design in [../../v3/cad_changes.md](../../v3/cad_changes.md). The mission hardware is the slotted north polar statite cap at 0.688 AU and the Earth L1 shade. The Alfvén antenna is an optional research article. The electric station is future research hardware, and both carry **0 N** of credited mission thrust. v3 is kept unchanged in [../v3/](../v3/).

## Plates (renders/, 1920×1080)

| Series | Files |
| --- | --- |
| Statite panel P-01…06 | panel_hero, panel_hub_detail, panel_vane_detail, panel_ballast_states, panel_exploded, panel_service |
| Cap C-01…04 | cap_layout (64 rings, 0.688 AU), cap_sector (shell → ring → 6×6 slots → segment, vane sweep), cap_tilted (35.103° Alpha Centauri rim), system_view (Earth illumination + L1 shade, disk vs cap-IR rays) |
| Research atlas A1…A7 | antenna_hero, antenna_detail, antenna_orbit, shade_flyer, shade_cloud, station_future, station_future_jets |
| Summary | overview_sheet |

## Exports verified in the November 27 integration

Each STEP was reopened and every returned solid was tested with Open CASCADE. The table also counts GLB mesh definitions and checks STL byte lengths against triangle counts. The three CAD1 assemblies use the current `.bom.json` ledgers. Their older `_bom.json` files are historical. The cap and panel depict v3, including its 880 kg fixed foil and tape allocation and its 1,425.64 kg dry mass. The v5 candidate has a different mass gate. [Solid and optical checks](../../review1127/CAD1.md) · [Cap and Moon review](../../review1127/CAD2.md)

| File | Bytes | Readback |
|---|---:|---|
| antenna_v4.bom.json | 63,525 | Readable JSON |
| antenna_v4.glb | 6,118,888 | 361 mesh definitions |
| antenna_v4.step | 5,558,421 | 2661 / 2661 solids valid |
| antenna_v4.stl | 30,230,484 | 604,608 triangles |
| antenna_v4_bom.json | 42,185 | Readable JSON |
| cap_layout.glb | 936,404 | 64 mesh definitions |
| cap_layout.step | 896,535 | 64 / 64 solids valid |
| cap_layout.stl | 3,621,184 | 72,422 triangles |
| cap_tilted.glb | 941,784 | 64 mesh definitions |
| cap_tilted.step | 899,680 | 64 / 64 solids valid |
| cap_tilted.stl | 3,601,084 | 72,020 triangles |
| cap_v4_bom.json | 72,244 | Readable JSON |
| panel_hub_v4.step | 6,355,765 | 546 / 546 solids valid |
| panel_v4.glb | 12,668,056 | 181 mesh definitions |
| panel_v4.step | 17,109,660 | 1118 / 1118 solids valid |
| panel_v4.stl | 35,996,684 | 719,932 triangles |
| panel_v4_bom.json | 93,127 | Readable JSON |
| shade_flyer_v4.bom.json | 4,254 | Readable JSON |
| shade_flyer_v4.glb | 399,076 | 37 mesh definitions |
| shade_flyer_v4.step | 352,921 | 94 / 94 solids valid |
| shade_flyer_v4.stl | 1,060,884 | 21,216 triangles |
| shade_flyer_v4_bom.json | 5,104 | Readable JSON |
| station4_v4.bom.json | 12,247 | Readable JSON |
| station4_v4.glb | 9,267,552 | 264 mesh definitions |
| station4_v4.step | 13,661,759 | 626 / 626 solids valid |
| station4_v4.stl | 24,471,584 | 489,430 triangles |
| station4_v4_bom.json | 12,154 | Readable JSON |

## Regenerate

Python: `/workspace/dyson-swarm/design/.venv-dyson/bin/python`. Blender: `/opt/blender-dl/blender-4.2.3-linux-x64/blender -b --factory-startup -t 2 -P <script> -- …`.
1. Panel: `panel_v4.py` builds geometry, STEP, STL, GLB and BOM. `panel_blender.py` renders the clean passes (Blender), then composes with `--compose`. See the docstrings.
2. Cap: `cap_layout.py` handles exports, and `cap_plates.py` renders the clean passes through `cap_blender.py` and writes all four C plates.
3. The [CAD1 reproduction guide](../../review1127/CAD1.md#open) gives the current antenna, shade and station commands.
4. `overview_sheet.py`.

Headline dimensions come from params.yaml (`statite`, `sunshade`, `cad.engine_station`) and the JSON ledgers through `v4_params.ledger()`. Sub-component dimensions the calculations don't set live in `*_detail.py` and are marked ILLUSTRATIVE.

## Reading the plates

Use the individual plate legend for its magnification, active area and optical boundary. Static export validity establishes geometry. Ballast service, structural loads, protected facets and in-flight control require tests. The six retained panel plates have no verified pixel-to-final-script replay.
