# CAD / render quality bar (Jason, 2026-11-27 11:07 CST, firm)

The swarm satellite must look and BE real engineering, like NASA/JPL spacecraft CAD. Anything that reads as
boxes, slabs or placeholders FAILS the gate.

Required detail (each part: real dimensions, material, mass, and its place in the BOM/mass budget):
- PV wings: real cell strings, cell pitch and gaps, interconnects/bus bars, string wiring, blanket substrate
  layers, tensioning/edge cords, wing spars.
- Deployment: hinges, latches, hold-down/release mechanisms, deployable booms (e.g. ROSA/TRAC/STEM-style)
  with root fittings and deployment sequence.
- Structure: truss members with real cross-sections and node joints/fittings; fasteners (bolts, inserts) at joints.
- Radiators: panels with embedded/attached heat pipes, manifolds, coating callouts.
- Electrical: harnesses with bundle routing, clamps, connectors.
- Compute module: chassis, boards/racks, thermal straps, enclosure, mounting.
- Attitude / propulsion: thruster and control-vane mechanisms (actuators, pivots), reaction wheels or equivalent,
  star trackers, sun sensors.
- Comms: antennas (with mounts, gimbals if any), feeds, cabling.
Renders: photoreal Blender Cycles with proper physically based materials (Kapton/gold MLI, cell glass, anodized
aluminum, CFRP, copper), real lighting (hard sunlight + space black + fill), plus EXPLODED view, SECTIONED view,
close-ups of mechanisms, and DIMENSIONED engineering drawings (title block, views, key dims, part balloons + parts list).
CPU budget still applies: Cycles CPU, -t 2, denoise; use more samples only for the final hero shots, one at a time.
red_team must REJECT (BLOCKING) any part that is a primitive box/cylinder standing in for a mechanism, any missing
fastener/joint detail at load paths, any render that looks like untextured blocks.
After the satellite round passes, write render paths at the top of harness/state/ROUND1_SUMMARY.md.

## Minimum reference (Jason, 11:08 CST)
Jason says the OLDER CAD looked like actual engineering and the new swarm CAD does not. These are the MINIMUM
quality reference for the swarm satellite AND the cap panel: comparable part count and mechanical detail, or better.
- design/cad/v3/station_v3.py, station_detail.py, station_blender.py; renders design/cad/v3/renders/station_side.png,
  station_hero.png, station_exploded.png, station_core_detail.png
- design/cad/v3/mirror_v3.py, mirror_detail.py, mirror_blender.py; renders design/cad/v3/renders/mirror_hero.png,
  mirror_exploded.png, mirror_hub_detail.png, mirror_tip_detail.png
- design/cad/v4 station4_v4 assembly (626 parts; design/cad/v4/exports/station4_v4_bom.json)
Look at those images and scripts before modeling; reuse their modeling and Blender material/lighting approach.
red_team: compare new renders side by side with these; BLOCKING if part count or mechanical detail is clearly lower.
Report the new assembly's part count next to 626.
