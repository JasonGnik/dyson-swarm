# Collector v2 · from sunlight to a compute card

This proposed satellite catches sunlight on four blue wings and uses it to run a computer in space. The computer draws 100 kW. Two narrower leaves carry its chips and let their heat escape. At the wing roots, one joint unfolds each wing and another turns it toward the Sun.

![The deployed collector, showing the four solar wings, the central frame and the two radiator leaves.](renders/overview.png)

## Explore the spacecraft

From the repository root, start a static server.

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Open the [collector viewer](http://localhost:8000/web/collector/) in a browser. On a hosted copy of this repository, use the [relative viewer entry](../../../../web/collector/index.html). Drag to orbit, scroll or pinch to zoom, and click a part to read its name, material and installed mass. **Find a part** gives keyboard access. **Filter by subsystem** isolates related hardware. Select **Wing joint** and press **Explode** to see the bearings come apart. Press it again to put them back.

![The live click-in viewer with the spacecraft and its part inspector.](renders/viewer.png)

## From a wing joint to a chip

![Exploded wing root with the deployment pin, amber sleeve and hollow turning axle labeled.](renders/exploded_hinge.png)

The upright pin lets the wing swing out. The hollow axle turns inside two replaceable sleeves. The teeth on the large gear let a motor adjust the wing after deployment.

![A radiator tile opened from the front, showing the card above the contact fingers and cold plate.](renders/compute_cutaway.png)

A technician would disconnect the copper contacts and lift out a green card. Its four chip packages normally sit against the metal plate beneath it.

![Five separated layers showing heat flowing from the ceramic chip package to the painted back of the radiator.](renders/heat_path.png)

Follow the colours from top to bottom. Heat crosses a soft pad, spreads through copper, and enters the aluminium plate. The outer paint sheds that heat as infrared light. The illustration shows a 54 mm square section with the gaps opened so each layer is visible.

![A cut corner of a solar cassette with its glass cover and one silicon cell lifted over the copper series bridge.](renders/detail_pv.png)

On the other side of the machine, sunlight passes through a thin slip of glass into the silicon. The lifted corner reveals the copper connection on the back. The plate rulers show the projected physical scale.

The provisional visual score is **8/10** against a **9/10** release threshold. The blankets read clearly as four wings, but several thin supports and material changes vanish at this distance. Jason’s appearance verdict and frame timing on a physical laptop and phone remain open. [Phase 2 scorecard](out/GATE_PHASE2.md) · [Side-by-side v4 comparison](renders/comparison.jpg) · [Engineering budget](out/budget.md)

## Open the article

- [Native assembly in millimetres](out/collector_v2.step)
- [Full GLB](out/collector_v2.glb) and [light GLB](out/collector_v2_light.glb)
- [Exploded poses](out/exploded_transforms.json), [installed part tree and per-part mass](out/assembly.json), [visitor inspection paths](out/inspection_paths.json)
- [Every declared mate](out/contacts.json), [articulated fork and telescope checks](out/pod_sweep.json), [individual radiator balances](out/budget.json)

In the native frame +Z faces the Sun. Each glTF scene applies a single rotation into Y-up metres. The default scene uses the real cell pitch across the full blanket. The two inspection scenes restore the individual glass slips, series bridges, card windows, thermal pads and chip packages at their physical dimensions. A fourth scene opens the hinge at its local origin. Meshes share named geometry masters. Instance extras identify the native product, subsystem and mass in kg. Baked surfaces have zero additional mass. The complete repeating hierarchy, including children represented by a material in a wide view, is in the assembly index.

## What changed after the review

The 41° clear-sun working cant, 192 removable tiles, 96 V host, larger Mg charge and co-steering feed are v2 design assumptions. The standard PLAN case uses 23.5°, 156 tiles and a 48 V host. Its historical bus and power figures belong to that configuration. The audit compares v2 against the independent Round 1 installed procurement mass with equal Mg fill, as well as the v2 dimensioned stock schedule.

A shoulder pin and replaceable sleeves take hinge loads. A crown and pinion turn the journal against a stationary brake reaction link. Tapered-depth Warren spars carry the blanket and the pinned vane cleats. The four skew wheels have a separate key, hub, spider and rim. Each compute tile seats on four through-spacers. Its power contacts retract before the card lifts. The transfer fixture supports each wing during segmented-rail installation and controlled blanket payout.

A cold billet scraper meters chips through a ceramic break to a heated vaporizer. A short rigid line feeds a hot plenum with sixteen discharge ports. Turning the cartridge with the head keeps that line sealed. The dual heater circuit has a 650 W allowance per pod. Four graphite straps conduct processor heat directly to pipe saddles. The extended fork straddles the rotating radiator petals. The hub uses deck collectors, heat pipes and condenser shoes bonded to the side skins.

## Reproduce

Use the supplied Python 3.13 environment with build123d 0.13. Both native exports and their tessellations use Open Cascade. The original CadQuery model provides the physical cell recipe, clevis/bush arrangement, keyed wheel, spreader geometry and STEP assembly pattern. The heat model reuses the predecessor's cosine-weighted ray kernel with v2 faces. The orbit calculation uses the existing daily planetary forcing producer.

From the repository root, run the following commands. Dependencies and intermediate binary buffers live under v2. Processing one geometry master at a time limits mesh memory. The STEP readback visits each shared master once and verifies every instance transform by induction through the product tree.

```bash
v2="$PWD/design/swarm/satellite/v2"
py="$PWD/design/.venv-dyson/bin/python"
mkdir -p "$v2/.work"
export TMPDIR="$v2/.work" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1 MPLCONFIGDIR="$v2/.work/mpl" NUMBA_CACHE_DIR="$v2/.work/numba"
npm ci --ignore-scripts --no-audit --no-fund --cache "$v2/.work/npmcache" --prefix "$v2/cad"
"$py" -B "$v2/cad/native.py" step reopen
"$py" -B "$v2/cad/web.py"
"$py" -B "$v2/cad/sweeps.py"
"$py" -B "$v2/analysis/budget.py"
"$py" -B "$v2/analysis/inspection.py"
"$py" -B "$v2/analysis/service.py"
"$py" -B "$v2/analysis/gate.py"
"$py" -B -m pytest -q -p no:cacheprovider "$v2/analysis"
```

The optional commands `analysis/reference_evals.py engine`, `analysis/reference_evals.py swarm` and `analysis/reference_summary.py` refresh the separate [repository regression evidence](out/reference_evals.json). They redirect the existing suite reports and scratch space inside v2. The gate includes these results independently of the collector checks.

## Reproduce the plates and viewer check

The Cycles scripts use the original full GLB in native Z-up coordinates. The print-size joint uses a finer tessellation of the same run A hinge solids. The service plates apply the parent-frame offsets in metres. The package and PV sections retain their physical thicknesses and expand the spacing for inspection. The four-view comparison places each new plate and its v4 reference at the same displayed size.

Use the commands below after the run A exports exist. Set `BLENDER` to a Blender 4.2 executable if it is installed elsewhere. The plate compositor uses Pillow and fontconfig. The review copy was lettered with Instrument Serif, IBM Plex Mono and Source Sans 3.

```bash
v2="$PWD/design/swarm/satellite/v2"
export TMPDIR="$v2/.work/runB" XDG_CACHE_HOME="$v2/.work/runB" PYTHONDONTWRITEBYTECODE=1
mkdir -p "$TMPDIR"
design/.venv-dyson/bin/python -B "$v2/render/hinge_detail.py"
bash "$v2/render/cycles.sh"
python3 -B "$v2/render/letterpress.py"
```

The static viewer uses vendored Three.js r187 and meshoptimizer 0.24.0. Both licenses are under `web/collector/vendor/`. The browser batches by material, subsystem and service motion. A triangle hit maps back to its glTF occurrence. Baked surfaces identify their owning cassette or tile. The cassette inspector restores the individual glass slips and cells. Exploded offsets apply to the installed, hinge and compute views.

After a native re-export, refresh the viewer model and its gzip copy. The viewer checks the STEP revision against both inspection files. From the repo root with the server running on port 8000, run the smoke test and gate. Set `PLAYWRIGHT_MODULE` to the installed Node module path when using a nonlocal Playwright installation, and `CHROME_BIN` to the Chromium executable when using a system browser.

```bash
cp "$v2/out/collector_v2_light.glb" web/collector/
python3 -c "import gzip,pathlib; p=pathlib.Path('web/collector/collector_v2_light.glb'); p.with_suffix('.glb.gz').write_bytes(gzip.compress(p.read_bytes(),mtime=0))"
node "$v2/analysis/viewer_smoke.cjs" http://127.0.0.1:8000/web/collector/
python3 -B "$v2/analysis/gate_B.py"
```

The gate exits with status 1 while release is on hold. It checks the render dimensions, luminance within the illustration, reviewed image hashes, model and smoke-test revisions, and performance limits. [Machine-readable result](out/gate_phase2.json) · [Browser measurements](out/viewer_smoke.json) · [Phone-width snapshot](renders/viewer_mobile.png)

The restart removed the run A output directory. Regenerating it produced a new STEP fingerprint. Substituting the original STEP fingerprint back into each regenerated GLB reproduces its original run A SHA-256 exactly. All 29 collector checks and all 14 collector tests passed on the recovered outputs.

The contact graph measures separation and connected components in the installed assembly. Hardware qualification still includes joint wear, deployed dynamics, connector isolation, load-bearing contact area, paint aging, two-phase capacity, magnesium throughput and optical pointing. Holding the aged orbital slot exceeds the clear-lane propellant allowance.
