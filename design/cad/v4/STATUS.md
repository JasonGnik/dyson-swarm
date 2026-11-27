# CAD v4 status (Case S statite cap)
Plan: parallel Codex runs P (panel), C (cap layout/tilted/system), A (antenna, L1 shade, future station) -> W wrap-up -> executor visual review.
- 2026-11-27 02:52 CST setup: v4 dirs, v4_params.py, prompts.
- 2026-11-27 02:52 CST started codex runs P, C, A (gpt-6.2-astra, high)
- 2026-11-27 02:53:25 CST Run C step 1: reviewed cad_changes, v3 plates/pipeline, shared loader and mission/research ledgers. Confirmed rim-to-pole ring ordering and signed Alpha axis. Files: STATUS.md.
- 2026-11-27T02:54:00-06:00 P / inputs checked. Read cad_changes.md, Case S ledgers, v4_params.py and v3 mirror pipeline. Adopt exact mean segment mass and rim-to-pole commissioning rows.
- 2026-11-27 02:54:03 CST Run A reconciled cad_changes.md, v4_params.py, source ledgers, hardware reports and v3 CAD; no pre-existing A exports.
- 2026-11-27 03:02:23 CST Run C step 2: cap_detail.py, cap_layout.py, exports/cap_{layout,tilted}.{step,stl,glb}, exports/cap_v4_bom.json. Reopened both 64-solid STEPs, 64-shell STLs and 4,608-instance GLBs; baseline mass/area reconcile.
- 2026-11-27T03:12:18-06:00 P / CAD and mass ledger written. panel_detail.py, panel_v4.py, exports/panel_{v4.step,v4.stl,v4.glb,hub_v4.step,v4_bom.json}.
- 2026-11-27T03:12:19-06:00 P / Prepared true-scale hub roots, service vehicle and vane limit geometry in scratch for panel_blender.py.
- 2026-11-27 03:36:36 CST Run A antenna geometry and mass ledger built: antenna_detail.py, antenna_export.py, exports/antenna_v4.{step,stl,glb}, antenna_v4_bom.json.
- 2026-11-27 03:36:36 CST Run A shade hardware and count built: shade_detail.py, exports/shade_flyer_v4.{step,stl,glb}, shade_flyer_v4_bom.json.
- 2026-11-27 03:36:36 CST Run A station geometry and mass ledger built: station4_detail.py, station4_build.py, exports/station4_v4.{step,stl,glb}, station4_v4_bom.json.
- 2026-11-27T03:56:36-06:00 P / Reopened initial STEP, STL and GLB. Inspected clean Cycles views. Adjusting exploded framing, optical reflections and service fittings.
- 2026-11-27T03:56:53-06:00 P / CAD and mass ledger written. panel_detail.py, panel_v4.py, exports/panel_{v4.step,v4.stl,v4.glb,hub_v4.step,v4_bom.json}.
- 2026-11-27T03:56:54-06:00 P / Prepared true-scale hub roots, service vehicle and vane limit geometry in scratch for panel_blender.py.
- 2026-11-27 03:58:30 CST Run C step 3: rendered and inspected renders/cap_layout.png; cap_plates.py uses ordered equal-area shell geometry and a true-scale Sun.
- 2026-11-27 03:58:30 CST Run C step 4: rendered and inspected renders/cap_sector.png with cap_blender.py. First review flagged bright foil and a leader over hardware; revising.
- 2026-11-27 03:58:30 CST Run C step 5: rendered and inspected renders/cap_tilted.png. Adding an axial inset to resolve ring grades in the thin meridian projection.
- 2026-11-27T04:00:43-06:00 P / Opened all six 1920×1080 plates. Correcting feature leaders, the reduced-scale inset ratio, and the service capture angle; adding a local frame view to panel_exploded.png.
- 2026-11-27 04:08 CST Codex usage limit hit (until Dec 2); runs P, C, A died mid-polish. Executor continues directly (no Codex).
- 2026-11-27 04:13 CST executor: ran Run A compositor (antenna_hero, antenna_detail, shade_flyer) and wrote a_plates_extra.py + v4_anchor.py -> antenna_orbit, shade_cloud, station_future, station_future_jets (viewed, fixed banner/glyph/overlap issues).
- 2026-11-27 04:14 CST executor: rendered system_view.png from Run C cap_plates.system(); fixed cap_sector leader overlap; reviewed all panel/cap plates (accepted).
- 2026-11-27 04:14 CST executor: overview_sheet.py -> renders/overview_sheet.png (viewed).
- 2026-11-27 04:15 CST executor: export verification (all STEP/GLB/STL/JSON reopen; station4 STEP valid=False flag noted) + README.md. v4 COMPLETE.
- 2026-11-27 08:08:30 CST CAD1 Inspected baseline source, exports, status and ledgers. Files: STATUS.md, CHECKPOINTS.md.
2026-11-27 08:08:35 CST CAD2 intake | read v4/runs/common.txt, Moon R3 equipment and transport interface, existing plates and owner CAD; independent phase and clearance checks started.
2026-11-27 08:12:20 CST CAD2 cap plates rendered and inspected | cap_plates.py, cap_blender.py, cap_detail.py, renders/{system_view,cap_sector}.png; new paired flux accounting and camera-projected keyed leaders.
- 2026-11-27 08:19:08 CST CAD1 Rebuilt antenna, true-thickness shade flyer and station; 36 bad baseline solids isolated and faceted liner prototypes round-tripped. Files: antenna_*.py, shade_*.py, station4_*.py, exports/{antenna_v4,shade_flyer_v4,station4_v4}.*.
- 2026-11-27 08:33:52 CST CAD1 Opened all seven first-pass plates; corrected jet label/exit clearance and added a projected coolant-joint close-up. First three-assembly STEP/STL/GLB verification passed. Files: a_plates_extra.py, v4_anchor.py, cad1_verify.py, renders/{antenna,shade,station}_*.png.
- 2026-11-27 08:42:45 CST CAD1 Validated 3,381 individual reopened STEP solids, matched STL/GLB triangles and dimensions, measured active areas, and computed conditional shade overlap and static-pressure trim. Files: cad1_verify.py, cad1_shade_checks.py, exports/*.bom.json.
2026-11-27 08:44:18 CST CAD2 Moon CAD and first render critique | moon/{design,build,render,verify}.py, moon/exports/*; corrected pilot accounting, hood penetrations, rack/pack access, apron reference and PV row shading; eight named assemblies, eight STEP reopens.
- 2026-11-27 08:45:48 CST CAD1 Completed CAD1 report, checked every local report link and all seven PNG replacements against the archived images. Current station4 STEP: 626/626 valid; scoped BOMs use .bom.json. Files: review1127/CAD1.md, cad1_liner_diagnosis.py, STATUS.md.
2026-11-27 08:46:42 CST CAD2 physics and clearance verification | moon/exports/moon_bom.json, moon/verify.py; reconciled 8,827,377 kg, 1,226.713 kW and 32.019 kg wetted melt; verified field including cross-sector shadows and all GLB/STL bounds.
2026-11-27 08:47:53 CST CAD2 Moon plates reopened after visual iteration | moon/renders/{site,process,freight,landing}.png; adjusted pilot inset, well dimensions and surface materials; matched all eight GLB/STL triangle totals and bounds.
2026-11-27 08:50:48 CST CAD2 overview composed last after CAD1 completion 08:45:48 | overview_sheet.py, renders/overview_sheet.png; seven source plate digests embedded, reviewed final geometry crops.
2026-11-27 08:51:13 CST CAD2 overview visual selection | restored candidate 1 of 3, renders/overview_sheet.png and overview_sheet.py; later cap masks clipped the dark rim or left isolated leaders.
2026-11-27 08:55:49 CST CAD2 final | CAD2.md, moon/README.md, eight STEP/STL/GLB sets and moon_bom.json, four Moon and three engine PNGs. Final shoe-envelope correction, all geometry and source readbacks, 62 document links and seven 1920x1080 plates checked; coil-gun segment unallocated.

### 2026-11-27 · MD · terminal and depot hardware

Seven build123d assemblies cover the lunar tray and court, Mercury Mg drum, rack pallet, ground spreader pads, ported radiator cassette and utility block. STEP, STL, GLB and BOM readback passed. All three 1920 × 1080 Cycles plates were opened and inspected. The cooling plate shows the ported header at equipment scale. The court inherits CAD2’s installed inventory. The active accelerator and flight carrier remain open. [CAD index](massdriver/README.md) · [MD review](../../review1127/MD.md)
