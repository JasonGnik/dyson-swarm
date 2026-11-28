# Phase 3 mirror-cap gate

**Release decision — HOLD. Provisional visual score 8/10.** The conditional 75° cap produces 4.4844 × 10¹⁷ N fresh and 4.3717 × 10¹⁷ N aged. Credited flight thrust for the hardware shown is 0 N. The smaller 34.25° travel cap reaches 4.37 ly in 46.61 or 47.21 Myr with ideal braking.

## Known open problems

- The as-drawn tile cannot float. It weighs 2,077.09 kg dry against the aged insertion ceiling of 1,329.59 kg. Removing the carriage and ballast still leaves 747.50 kg to shed (36.0% of the dry tile). Even a perfect isolated square reflector is limited to 1,531.30 kg.
- The mirror skin weighs 775.7 kg, the frame 480.1 kg, the shafts and vanes 466.8 kg and the tension network 241.0 kg. Meeting the ceiling requires a lighter optical and structural design that still holds its figure and steers. Removing all four service trusses saves only 18.8 kg.
- The reviewed 1,285 kg allocation yields +15.16 kg for four tiles with a 100 kg tool and 10 kg feed before charging temporary lines. The installed four-tile case including the lines is -3,158.69 kg in signed margin. The service pose needs external support. The parked mature case needs at least 10.54 N. Capture, release and loss of a contact need dynamic tests.
- The installed diagonal has a buckling capacity/load ratio of 0.246. It carries only about 25% of the screened compression. Bracing, effective length and load distribution need redesign and tests within the tighter mass budget. Free optical figure, aging and coating recovery also remain open.

## Acceptance

| Check | Result | Evidence |
|---|---|---|
| Run A exhibit checks | **PASS** | 19 passed, 0 failed. Includes STEP readback, four split leaves, fits, meshopt and per-instance dimensions. |
| Reference and Run A source identity | **PASS** | Compared reviewed producer, model, calculation and CAD-source SHA-256 values. |
| Native exchanges and inspection | **PASS** | 64 optical bands, 421 bay part masters, 1,166,579 solid occurrences, 8 independent banks and 4 leaves. |
| Inspected render sources | **PASS** | Blender 4.2.3 LTS, 0e22e4fcea03, headless Cycles CPU, 8 threads, 10 samples, OpenImageDenoise. |
| engine_over_sun.png | **PASS** | Art-area exposure, 1920 × 1080 and visually reviewed digest. 1.19 MiB. |
| bay_closeup.png | **PASS** | Art-area exposure, 1920 × 1080 and visually reviewed digest. 0.64 MiB. |
| edge_joint_exploded.png | **PASS** | Art-area exposure, 1920 × 1080 and visually reviewed digest. 0.35 MiB. |
| how_it_pushes.png | **PASS** | Art-area exposure, 1920 × 1080 and visually reviewed digest. 0.48 MiB. |
| carriage.png | **PASS** | Art-area exposure, 1920 × 1080 and visually reviewed digest. 0.80 MiB. |
| earth_shade.png | **PASS** | Art-area exposure, 1920 × 1080 and visually reviewed digest. 0.39 MiB. |
| mission_trace.png | **PASS** | Art-area exposure, 1920 × 1080 and visually reviewed digest. 0.22 MiB. |
| v4 matched-size comparison | **PASS** | Four current views paired with the cap, panel, exploded and service references. |
| Delivered GLBs | **PASS** | The four lazy-loaded viewer assets are byte-identical to Run A. |
| File and download budgets | **PASS** | Largest release file 29.67 MiB. All four GLBs together 2.65 MiB against 8 MiB mobile and 16 MiB desktop per hero. |
| fresh optical force and radial tile balance | **PASS** | 75° net 4.4844124e+17 N north. Rim tile pressure and gravity each give 17.4785 N. |
| fresh Earth disk and infrared | **PASS** | 51 Earth samples. Required direct-disk attenuation 0.854% to 2.655%. |
| fresh clocks and interpolation | **PASS** | 75° continuous push gives 1.1870 ly at 10 Myr. The 34.25° case takes 46.6053 Myr to reach 4.37 ly at rest. |
| aged optical force and radial tile balance | **PASS** | 75° net 4.3716944e+17 N north. Rim tile pressure and gravity each give 17.0401 N. |
| aged Earth disk and infrared | **PASS** | 51 Earth samples. Required direct-disk attenuation 1.109% to 3.450%. |
| aged clocks and interpolation | **PASS** | 75° continuous push gives 1.1572 ly at 10 Myr. The 34.25° case takes 47.2138 Myr to reach 4.37 ly at rest. |
| Representative opposed ray directions | **PASS** | Both displayed rim directions obey specular reflection. The plate magnifies their cross-track deviation. |
| Fresh orbital-response caption | **PASS** | Sampled linear forced-minus-unforced response includes gravity from the distributed cap. |
| Aged tile insertion | **FAIL** | Run A physical screen -747.5009. |
| Aged four-point carriage service | **FAIL** | Run A physical screen -3158.6948. |
| Installed corner compression factor at least one | **FAIL** | Run A physical screen 0.2457. |
| Desktop and mobile browser smoke | **PASS** | 36/36 checks passed, 0 recorded errors. Chromium 156.0.8078.47. |
| Browser evidence matches served sources | **PASS** | Hashed viewer scripts, landing page, data, meshes and shared vendor modules. |
| desktop capture | **PASS** | Actual browser capture [1920, 1080]. |
| desktop overview transfer | **PASS** | 1.48 MiB / 3 MiB. Cold cache with python http.server, including dependencies and JSON. |
| desktop time to interactive | **PASS** | 2.92 s / 3.00 s under 10 Mbit/s, 100 ms RTT. |
| desktop geometry and memory | **PASS** | 78 calls, 201,420 triangles and 93.4 MiB estimated at the peaks of ten views. |
| desktop software tour frame time | **FAIL** | Cap / joint / cell p95 483.3 / 66.7 / 250.0 ms. Target 16.7 ms. |
| mobile capture | **PASS** | Actual browser capture [780, 3050]. |
| mobile overview transfer | **PASS** | 1.48 MiB / 3 MiB. Cold cache with python http.server, including dependencies and JSON. |
| mobile time to interactive | **PASS** | 2.34 s / 3.00 s under 10 Mbit/s, 100 ms RTT. |
| mobile geometry and memory | **PASS** | 78 calls, 201,420 triangles and 49.0 MiB estimated at the peaks of ten views. |
| mobile software tour frame time | **FAIL** | Cap / joint / cell p95 216.6 / 16.8 / 316.6 ms. Target 33.3 ms. |
| Named laptop and phone | **OPEN** | Both viewports used Chromium with SwiftShader. Physical-device p95 and resident allocations require measurement. |
| Anti-Lego visual rubric | **FAIL** | 8/10. Pass requires 9/10 and full marks on function and geometry integrity. |
| Jason’s appearance verdict | **OPEN** | The seven plates and the matched v4 comparisons are ready for Jason’s review. |

## Visual review

[Compare four matched-size view pairs with the v4 plates](../renders/comparison.jpg). The older panels supply visual references for this review. All printed performance figures come from v5.

| Criterion | Score | Observation |
|---|---:|---|
| Function and load path | 2/2 | The bell receives the terminal cone, jaws bear on the shoulder, and carriage wheels load the rails through the pierced gussets. The four-line pose identifies the external reactions required for service. |
| Form across scales | 1/2 | Bands, staggered seams, dark slots and crossed chords catch distinct glints across the wide silhouette. At thumbnail size the repeated panels still read as a continuous clad dome. Only the local patch makes the independent mirrors and the width of the gaps unmistakable. |
| Geometry integrity | 1/2 | Run A reopened 421 bay masters, checked 227 registered interfaces and reconciled the dry mass. Joint and bay reassembly pass in the browser. Full service sweeps, interference under load, retention and global fold figure are unresolved. |
| Materials and light | 2/2 | The wide cap separates a warm grazing glint from a blue rim. The joint resolves the pale machined bell, amber sleeve and steel spindle. The Earth plate isolates illustrative film, gold MLI, two rear finishes and a copper lead under common light. |
| Inspection value | 2/2 | Visitors can move from a selected sector to a tile and folded cell, isolate either terminal of a joined pair, and explode and restore the coupling. The print plate carries a magnified ridge profile beside the true-relief photograph. |

## Browser measurement

The desktop capture used a 1920 × 1080 viewport. The mobile capture used 390 × 780 CSS pixels at device scale factor 2. Each software benchmark orbits the cap, joint and cell for ten seconds each. Peak geometry and draw counts cover ten views. Memory is a proxy from active attribute and instance buffers, multisampled colour and depth, two resolved buffers and a 32 MiB lighting allowance. Driver allocations and sustained hardware frame rates remain open. [Browser evidence](viewer_smoke.json) · [Recorded visual inspection](../render/plate_review.json)

For Jason’s review, follow a bright band to a slot, pick a cell, then turn the terminal until both jaw pivots are visible. In the parked view, trace the roller contact into the gusset and perimeter tube.
