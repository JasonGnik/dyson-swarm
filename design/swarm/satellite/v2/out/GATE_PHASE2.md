# Phase 2 collector gate

**Release decision — HOLD.** The provisional visual score is 8/10. Jason’s appearance review and measurements on physical devices remain open.

## Spacecraft budget

The proposed spacecraft weighs 2,591.9 kg fueled and 2,511.9 kg dry. The computer receives 100 kW. In clear sunlight the bus dispatches 110.6 kW and the derated system has 20.4 kW of spare rail capacity.

The smallest modeled temperature margin is 11.97 K at a solar-cell contact. The cartridges carry 80 kg of magnesium, of which 72 kg is usable. The clear lane requires 226.43 m/s from 272.92 m/s available, leaving 46.49 m/s. Holding the aged slot requires 380.39 m/s and exceeds that allowance. [Operating cases](budget.md)

## Acceptance

| Check | Result | Evidence |
|---|---|---|
| Run A engineering | **PASS** | 29 collector checks passed, 0 failed. See gate_A.json. |
| Revision and viewer model | **PASS** | Run A, budget, full GLB, installed viewer copy and native STEP fingerprint. |
| Static compressed model | **PASS** | The served gzip payload expands byte-for-byte to the light GLB. |
| overview.png | **PASS** | [1920, 1080], 0.45 MiB. Image-area luminance and inspected-file digest checked. |
| exploded_hinge.png | **PASS** | [1920, 1080], 0.58 MiB. Image-area luminance and inspected-file digest checked. |
| compute_cutaway.png | **PASS** | [1920, 1080], 0.88 MiB. Image-area luminance and inspected-file digest checked. |
| heat_path.png | **PASS** | [1920, 1080], 0.44 MiB. Image-area luminance and inspected-file digest checked. |
| detail_pv.png | **PASS** | [1920, 1080], 0.59 MiB. Image-area luminance and inspected-file digest checked. |
| v4 comparison sheet | **PASS** | Four equal-size view pairs include the station, hub, exploded panel and service plate. |
| Live browser and controls | **PASS** | 33/33 browser assertions. Chromium 156.0.8078.47. Picking, mass, filters and pixel-exact reassembly. |
| Individual file size | **PASS** | Largest deliverable is collector_v2.step at 13.65 MiB. |
| Hero download | **PASS** | Light 4.00 MiB / 8 mobile. Full 6.59 MiB / 16 desktop. |
| desktop snapshot | **PASS** | [1920, 1080]. Actual browser capture. |
| desktop first transfer | **PASS** | 1.54 MiB / 3 MiB over the local static server, including modules and model. |
| desktop interactive time | **FAIL** | 4.84 s / 3.00 s from navigation, empty cache, 10 Mbit/s, 100 ms RTT. |
| desktop rendering budget | **PASS** | 82 draw calls, 207,260 triangles, approximately 95.2 MiB of resident resources at the busiest sampled view. |
| desktop software frame timing | **FAIL** | Overview / hinge / tile p95 of 416.7 / 133.4 / 166.7 ms. Target 16.7 ms. |
| mobile snapshot | **PASS** | [720, 1954]. Actual browser capture. |
| mobile first transfer | **PASS** | 1.54 MiB / 3 MiB over the local static server, including modules and model. |
| mobile interactive time | **PASS** | 2.68 s / 3.00 s from navigation, empty cache, 10 Mbit/s, 100 ms RTT. |
| mobile rendering budget | **PASS** | 82 draw calls, 207,260 triangles, approximately 45.5 MiB of resident resources at the busiest sampled view. |
| mobile software frame timing | **FAIL** | Overview / hinge / tile p95 of 283.4 / 16.7 / 50.0 ms. Target 33.3 ms. |
| Physical integrated GPU and phone | **OPEN** | The two viewport captures use Chromium with SwiftShader. Named laptop and phone runs are outstanding. |
| Anti-Lego visual rubric | **FAIL** | 8/10. Release requires 9/10 and full marks on function and geometry integrity. |
| Jason’s appearance verdict | **OPEN** | Jason has the four-view comparison and review prompts below. |
| Run A shared reference suites | **FAIL** | Carried forward. Engine 13 failures. Swarm 0 failures. See reference_evals.json. |
| Sparse-swarm entry and wired-path tour | **OPEN** | This inspector starts at one spacecraft. Six run A BOM routes are available in inspection_paths.json. The Phase 2 sparse-swarm entry and guided wire walk remain open. |

## Visual critique

[Compare the plates against v4](../renders/comparison.jpg).

| PLAN criterion | Score | Observation |
|---|---:|---|
| Function and load path | 2/2 | The tile shows the lifted card, its power fingers and its four supports. The adjacent section follows one ceramic lid through the pad and copper to the emitting back. The joint exposes separate deployment and cant axes. |
| Form across scales | 1/2 | The fine crown teeth and drilled fork cheeks hold up beside the v4 hub. Across the whole spacecraft the four blankets read as nearly uninterrupted rectangles. Several tip supports disappear before the vanes do. |
| Geometry integrity | 2/2 | Run A reopened 347 solid masters and reconciled 543,303 occurrences. The native contact, sweep, aperture and mass checks pass. The close-ups retain physical gauges and declare their section cuts and service gaps. Tool access and full tolerance stacks still need hardware work. |
| Materials and light | 1/2 | The sleeve, brushed axle, copper and white paint separate under the raking light. The dark cell glass, woven struts and restrained insulation are harder to distinguish at spacecraft scale. The glass coupon helps with the cell layers. |
| Inspection value | 2/2 | A visitor can pick an installed occurrence, read its mass, inspect the joint or a tile and return exactly to the installed picture. The card service pose overlaps some fingers in projection. The lookup also gives keyboard access to the tiny parts. |

## Browser measurements

The fixed tour drags the camera for ten seconds each around the spacecraft, wing joint and compute tile. Both viewport tests ran on the same software renderer. The estimated memory adds the measured mesh buffers, the multisampled colour and depth buffers and a 32 MiB allowance for lighting maps, textures and selection. Driver allocations can differ. [Raw browser evidence](viewer_smoke.json)

## For Jason

- Start with the portrait. Point to the wings that collect light and the leaves that give heat back to space.
- Open the bearing plate. Identify the pin that lets the wing deploy and the axle that turns it toward the Sun. Check whether the exposed fasteners read clearly with the flange withdrawn.
- On the compute plate, find the raised card, its contact fingers and the white surface that stays behind. Compare the joint detail and the wing silhouette with the v4 sheet.
