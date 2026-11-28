# Case S · from the solar cap to a repair carriage

A ridge only **87.275 mm** high changes where sunlight goes. Two opposed slopes on each ten-metre cell send light past opposite sides of the Sun. More momentum escapes south, and the Sun gains momentum north. Open the front of the cell at grazing incidence to see the ridge, then turn it over to see the rear emitter.

The kilometre tile in the STEP weighs **2,077.09 kg dry**. The reviewed aged insertion ceiling is **1,329.59 kg**. The carriage seats against the underside of two rails under sunward gravity. Four keeper rollers catch reverse motion after 0.4 mm of clearance. The rails transfer load into the perimeter tube. Light still supplies too little force to hold the empty tile. All service poses require external support. The reviewed engine figures describe the conditional cap with its assumed mass budget. [Plain-language budget](exports/budget.md) · [ENG review](../../review1127/ENG.md) · [Panel review](../cap_v5/panel/review/ROUND3.md)

## Visit the exhibit

![The 64 slotted mirror bands above the Sun. The Sun’s diameter is enlarged sixteen times.](renders/engine_over_sun.png)

From the repository root, start the static server with `python3 -m http.server 8163 --bind 127.0.0.1`. Open the exhibit entrance and choose **The mirror cap**. Click a ring, then a tile, then a bright patch of film to reach one folded cell. The four scale buttons offer the same route by keyboard. Drag to orbit. The component selector identifies the material, mass and job of the part under inspection. [Exhibit entrance](http://127.0.0.1:8163/web/) · [Mirror-cap viewer](http://127.0.0.1:8163/web/engine/)

**How it pushes** follows light in and out of the cap. In the model, the full cap gains **4.48 × 10¹⁷ N northward** while most reflected light escapes south. The mirrors pull on the Sun through gravity. A smaller travel cap would take **46.61 million years** with fresh mirrors, or **47.21 million years** with aged mirrors, to gain 4.37 light-years on an unforced Sun and come to rest. That calculation assumes the thrust can reverse instantly halfway through the journey.

Use **Service and detail views** to open the edge joint, park the carriage on its rails, or see its four temporary supports. **Explode** opens the joint or tile and restores the assembled pose on the next press. **Optical condition** changes the ring’s vane command, the ideal travel curve and the light budget at Earth. The Earth control shades the direct solar disk while leaving the warm cap’s infrared contribution visible. [Desktop capture](renders/viewer.png) · [Mobile capture](renders/viewer_mobile.png)

**The drawn tile falls toward the Sun.** Even after unloading the ballast, it has to shed **747.50 kg**, about **36% of its dry mass**, to meet the aged loading limit. The film, frame, shafts, vanes and tension network dominate that weight. Removing the repair tool cannot close the gap. The installed four-tile service case is **3,158.69 kg short**, and the main diagonal can carry only about a quarter of its modeled compression load. The hardware shown earns **0 N of flight thrust**. [Full gate and known open problems](exports/GATE_PHASE3.md)

## Illustrated plates

![A kilometre tile and its true-relief folded cell with separate views of the drive, truss and pointing sensor.](renders/bay_closeup.png)

![An exploded capture head with its guide bell, latch pivots and compliant bushing.](renders/edge_joint_exploded.png)

![Incident light, escaping reflection, system recoil and the balance on a single hovering reference tile.](renders/how_it_pushes.png)

![The carriage transfers its load through the rollers into two rails. External support is required.](renders/carriage.png)

![Separate direct-disk and infrared contributions at Earth, with material samples under common light.](renders/earth_shade.png)

![The fresh and aged narrow-cap travel curves reach 4.37 light-years at zero relative speed.](renders/mission_trace.png)

The cap portrait uses the 64 run A ring boundaries and 4,393 aggregate sectors. Sun diameter is enlarged 16× and the local truss directions, seams and slots are enlarged for visibility. Each mirror hovers independently in the reference model. On the Earth plate the aluminized polymer, gold insulation, white and black finishes and copper lead are separate material samples. The native mass ledger uses the protected aluminium stack and its selective rear emitter. [Matched comparisons with the earlier plates](renders/comparison.jpg)

## Geometry downloads

| Asset | What to inspect | Scale |
|---|---|---|
| [Cap GLB](exports/engine_cap.glb) · [cap STEP](exports/cap.step) | 64 bands from the 75° rim to the solar north pole. Select a band and sector. | 1 model metre represents 1 billion physical metres. The centre of the Sun is the origin. |
| [Ring GLB](exports/engine_ring.glb) | Scene 0 shows sixteen tiles on 1,100 m pitch. Scene 1 shows four independent terminals carrying a suspended service tool. Scene 2 follows one temporary cable across a neighbouring pair's 100 m slot. | Local tangent origin, true metres. The service scene shows four 100 m corner crops. |
| [Bay GLB](exports/engine_bay.glb) · [bay STEP](exports/bay.step) | One 1,000 m mirror, eight separately driven banks in four leaves, rear tension grid, hub and four edge stations. The northeast station holds the carriage. | True metres in GLB, millimetres in STEP. The optical tile keeps its neutral rim datum. |
| [Detail GLB](exports/engine_detail.glb) · [connected edge STEP](exports/edge_link.step) | Six local views of the folded cell, capture head, parked station, carriage, geared steering drive and hub. The auxiliary STEP contains both edge stations of a joined pair. | Frame these subassemblies with the camera at their own origin. The 250 nm Al stack, cable diameters and bearing clearances retain their physical gauges. |

The native bay has **421 part definitions**, **260 assembly definitions**, and **1,166,579 solid occurrences**. It contains 9,996 tear-stop cells and 19,992 half-facets. The representative 10 m cell weighs 88.14 g with its two facets, ripstops, spring cartridges and ties. The shared grid and booms are counted at tile level. The cap's 4,393 display sectors represent the **4.07705 × 10¹⁶** equivalent tile footprints in the reference calculation. Each band has equal solid angle and contains many rows of physical tiles. Seams and raised chords at cap scale indicate local structure and slot directions. Their display relief must stay out of engineering measurements. [Native part counts, densities and mates](exports/native.json) · [Ring boundaries and scale](exports/rings.json)

## What changed at the panel

- The original STEP supplies the protected film, cable terminations, spring tensioners, split vane shafts, bearings, gear trains, harness, hub power and cooling hardware. The fitted foil carries a 200 nm structural Al layer, a 50 nm renewable Al layer, a 10 nm sunward dielectric and a 40 nm rear emitter. Its 988,199.72 m² coated area differs from the 987,703.92 m² in the headline optical model. The exhibit preserves both figures. [Native layout](../cap_v5/panel/cad/interface.json) · [Reviewed optical inputs](../cap_v5/params.yaml)
- Each added service station has a 9.6 m pair of rails on a tapered lattice with five sleeve supports, pierced gussets and catenary edge cords. The node carries a laser target, a four-quadrant sun sensor, a strain gauge and a routed lead. An outrigger carries the guide cone, pivoting jaws, compliant bushing and swaged tether terminal. The carriage exposes its opposed spools, pump casings, bogies and ten-metre pickup manifold. The service check charges 100 kg for the tool, including 76.33 kg for equipment beyond the modeled 23.67 kg, plus 10 kg of feed. [Build123d station](cad/service_node.py) · [Service calculation](exports/carriage.json)
- Two inherited ballast finger blanks were 4 mm wide at a 4.2 mm pivot bore. Each split into two solids. An 8 mm blank leaves 1.9 mm of material on each side with the same pivot and bore. The reopened STEP includes the extra mass. The rest-pose fit checks cover the pivot. Retention strength and cycle life remain open. [STEP exchange and measurements](cad/exchange.py)
- The parked rail screen puts twice the entire loaded-carriage weight at midspan on one rail under local solar gravity. It gives 4.15 MPa bending stress and 2.37 mm deflection. For the four-point study, a 1% uniform shadow, 2% loading headroom, four temporary lines and the installed dry hardware leave **−3,158.69 kg** of shared margin. The straight-line tension estimate concentrates line weight at the carriage. The reviewed 1,285 kg dry allowance and 110 kg payload give **+15.16 kg** before those lines. The release calculation uses the minimum staged insertion limit for this comparison. Both cases unload the ballast. [Review calculation](../cap_v5/calcs/release.py) · [Edge-link fittings](exports/edge_link.json)
- The inherited diagonals still screen at a buckling capacity/load ratio of 0.246. The ten-metre local slope calculation assumes fixed reference points while the deep grid supports are 50 m apart. The controls and hot/cold equipment calculations use the installed dry mass and the panel review's material assumptions. Local photovoltaic wings supply a 50 W idle and 195 W peak equipment allocation. The edge sensor lead shows its routed jacket. Its internal wiring, carriage process power and connector pinout need sizing. Recovery of usable coating, lifetime under irradiation, pad adhesion, capture dynamics and the optical figure still require hardware evidence. [Panel engineering screens](exports/panel_screens.json) · [Panel analysis](../cap_v5/panel/analysis/README.md)

## Run A handoff for the illustrated exhibit

1. Load the cap first. Enable meshopt decoding, `KHR_mesh_quantization` and `EXT_mesh_gpu_instancing`. Sector masses are fresh supported mass per aggregate instance. The component extras use kilograms. In the ring patch, the front strip includes its rear surface mass. Summing parents and children double-counts assemblies. [LOD navigation and coordinate frames](exports/lod.json)
2. Use the selected ring and azimuth to enter the local patch. The LOD index gives the native solar basis, metre origin, true-scale detail anchors and eight vane pivots. Bind each bank by its stable `extras.id`. Put the unbiased neutral pose at zero command, then apply the ring bias once and the meridional bank command about its own shaft. Keep the other two leaves available for cross-axis trim. The finite-disk telemetry is ordered rim to pole. [Ring commands and Earth light](exports/optical_cases.json)
3. Frame the ten-metre cell at a low angle. For the edge-joint plate, use detail scene 1 and the published slider offsets. For the tile explosion, lift the eight banks and lower the rear structure. The stored local matrices reconstruct the installed pose at slider zero. Use a narrower near/far clipping range in each local inspection scene. Batch repeated hardware for the phone while retaining the pick mapping. [Edge-joint transforms](exports/exploded_edge_joint.json) · [Bay transforms](exports/exploded_bay.json)
4. Use the photon data for incident, reflected and net-force arrows. The two display rays illustrate the reflection law. Their lengths are pictorial. The signed momentum rates include thermal recoil and reradiation by the Sun. In the Earth view, render the direct disk and extended IR separately and apply the shade command to the disk. Display conditional performance beside the failed hardware admission. [Photon flow](exports/photon_flow.json) · [Gate A](exports/gate_A.json)
5. Use the 75° push series for the 10 Myr comparison. The 34.25° travel series reverses halfway and ends at 4.37 ly with zero relative velocity. Interpolate position quadratically and velocity linearly within each leg. Label the frame and units on screen. Compare the cap, grazing fold, exploded coupler and service pose against the v4 plates. Visual rubric scoring, Jason's sign-off, browser timing and physical-device measurements belong to run B. [Mission samples](exports/mission_trace.json) · [v4 reference plates](../../cad/v4/README.md) · [Exhibit rubric](../../sim/PLAN.md)

## Reproduce

Run these commands from the repository root. The second command reruns the published checks independently of the build driver.

```bash
design/.venv-dyson/bin/python -B design/engine/exhibit/rebuild.py
design/.venv-dyson/bin/python -B design/engine/exhibit/analysis/gate.py
design/.venv-dyson/bin/python -B -m pytest -q -p no:cacheprovider design/engine/exhibit/analysis/test_exhibit.py
```

The driver holds one native build in memory at a time. It hashes stage inputs and outputs, replaces completed exchanges atomically and resumes from verified checkpoints. Pass `--force` to replay every producer. The Python CAD interface `cad/assembly.py` opens a named definition as a build123d compound with named children. All XCAF placements below that level retain their shared masters. Tessellation processes individual masters and writes binary views incrementally. The packer from the Phase 2 collector decodes every compressed view and validates the logical glTF. A second check decodes and measures the GPU instance streams. The `--require-flight` gate option returns a failing exit status for the physical admission checks. [Build driver](rebuild.py) · [Collector exchange conventions](../../swarm/satellite/v2/README.md)


### Render and verify the illustrated exhibit

From the repository root, the following commands generate the local print meshes, render one CPU view at a time, and compose the plates. Set `BLENDER` to the Blender 4.2.3 executable if it is installed elsewhere. The script defaults to the requested installation under `/opt/blender-dl`. Print production uses ten Cycles samples, denoising and the eight-thread limit. The run B machine used the official Linux 4.2.3 binary in exhibit scratch because the default installation was absent.

```bash
design/engine/exhibit/render/cycles.sh
python3 -B design/engine/exhibit/render/letterpress.py
python3 -B design/engine/exhibit/render/comparison.py
```

With the static server running, repeat the viewer smoke test and acceptance checks below. `CHROME_BIN` selects Chromium and `PLAYWRIGHT_MODULE` selects a local Node installation of Playwright or Playwright Core. The smoke test captures desktop and mobile, exercises picking and both explosions, and times a thirty-second tour. The gate compares the current plates with the hashes from visual inspection. A release hold returns exit code 1.

```bash
node design/engine/exhibit/analysis/viewer_smoke.cjs http://127.0.0.1:8163/web/engine/
python3 -B design/engine/exhibit/analysis/gate_B.py
```

**Run B gate — HOLD, 8/10.** All seven plates passed their image checks and all 36 browser assertions passed without console errors. The first overview transferred 1.48 MiB. Software frame times exceeded the desktop and mobile targets. Measurements on a physical laptop and phone and Jason’s appearance review remain open. [Gate JSON](exports/gate_phase3.json) · [Browser evidence](exports/viewer_smoke.json)
