# Connecting Ridge lunar industry · Round 3 CAD

The first industrial site adds an 880,100 kg campus to the 26,377 kg ridge pilot. The district repeats that campus ten times and retains the pilot once. The orbital warehouse has a separate mass budget and coordinate frame. All three facilities are reference designs. The Moon release records zero commissioned surface hardware and zero qualified freight delivery. [Moon design](../notes/design.md) · [CAD handoff](../notes/cad_spec.md) · [industrial ledger](../out/industrial.json)

## Plates

All plates are 1920 × 1080. Each numbered leader starts at a Blender-projected point on the scene. The main scale bar measures distances parallel to the image plane at the subject centre. Perspective, sectioning, displaced parts and enlarged insets are identified on the sheets.

| Plate | What to inspect |
|---|---|
| [Industrial base](../../renders/moon_base_hero.png) | The two electrolysis courts, oxygen buffer, silicon shop and radiator fields. The inset locates the solar sectors, repeats the industrial parcel ten times and shows the separate pilot field. |
| [Processing plant cutaway](../../renders/moon_processing_plant_cutaway.png) | The carbothermal hearth and gas loop, salt basket, aluminum pot, silicon bell and thin-film chamber. The equipment has been brought together for comparison. |
| [Exploded electrolysis module](../../renders/moon_exploded_plant_module.png) | The rectangular hot face inside its liner carrier, two overhead leads, jacket, sample tap and supply cabinet. Compare the exploded unit with its assembled section and the wetted-gap inset. |
| [Surface freight yard](../../renders/moon_mass_driver_hero.png) | The 32 × 18 m custody-transfer yard with 30 stillages, two packing benches and a covered truck. The external transport corridor has no released alignment. |
| [Cislunar receiving depot](../../renders/moon_mass_driver_detail.png) | The low-speed berth, two transfer arms, inspection drawer, stock buffer and local power. The reference service starts here after rendezvous. |
| [Radiator and pump detail](../../renders/moon_radiator_thermal_detail.png) | One raised face exposes the coolant tubes beside an intact cassette. One station serves two isolated strings. Warm and cold fields have independent fluid loops. |
| [Digger and covered hauler](../../renders/moon_excavator_detail.png) | The industrial vehicles show the opposed intake drums, traction drives, bin pivots, tipping rams and contamination lid. |
| [Retained pilot](../../renders/moon_pilot.png) | The 28 t-budget pilot, including two field groups, the offload ramp, battery boxes, oxygen receiver and laboratory. |

The two legacy filenames containing `mass_driver` identify the ground and orbital boundaries of the proposed service. The transport and Moon releases leave the full track, electromagnetic stator, flight carrier, capture equipment and their mass allocations open. A full-track plate and an internal stator/sabot section therefore have no source geometry in this issue. [Transport handoff](../../massdriver/notes/cad_spec.md) · [Phase 2 and 3 freight accounts](../out/industrial.json)

## Released models and reconciliation

| Assembly | STEP and GLB | Equipment placements | Solids after STEP reopen | GLB meshes / instances |
|---|---|---:|---:|---:|
| One industrial campus | [STEP](exports/moon_base.step) · [GLB](exports/moon_base.glb) | 5,425 | 43,439 | 273 / 20,197 |
| One retained pilot | [STEP](exports/moon_pilot.step) · [GLB](exports/moon_pilot.glb) | 146 | 1,705 | 176 / 560 |
| One post-rendezvous depot | [STEP](exports/moon_depot.step) · [GLB](exports/moon_depot.glb) | 12 | 179 | 24 / 43 |
| Ten-campus district | [Instanced GLB](exports/moon_district.glb) | 54,250 | Uses the campus STEP master | 273 / 201,970 |

The district GLB uses `EXT_mesh_gpu_instancing` and repeats every campus mesh placement in a five-by-two flat occupancy study. The candidate 2.2 × 1.6 km parcel envelope sets the pitch. Surveyed parcel origins, inter-campus cables and the relative placement of the pilot await a site survey. Import the pilot separately at its own local east/north/up datum. STEP uses millimetres and Z-up. GLB uses metres and Y-up.

The [machine-readable BOM](exports/moon_bom.json) records 48 campus rows, 52 retained pilot rows and seven orbital warehouse rows. Each row carries the owner's dimensions, materials and allocated mass. The CAD map lists named subcomponents, display finishes, counts and STEP inclusion. A grouped equipment definition can contain multiple procurement rows. Masses come from the owner's allocations, and additions for subcomponents would double-count their parent equipment. Unassigned allowances, excavated ground, freight in transit and product output carry no hardware solids. The 3,570 kg orbital unit holds up to 3,000 kg working stock per campus. [Pilot parts ledger](../out/parts.json) · [industrial ledger](../out/industrial.json)

## Drawing assumptions and open engineering

- The campus follows the owner's court centres. Individual fittings, supports, cabinet interiors, branch routes, freight fixtures and service poses are illustrative. The long power trunks are represented by their terminal equipment. Crane load paths, pipe pressure drops, buried routes, foundation reactions, dust isolation and installation clearances require engineering release.
- The 224 melt cartridges each have a 265 × 180 × 255 mm liquid well. The 250 × 200 mm working faces enter independently from above, with an 8 mm face gap and 22 mm bottom clearance. The real-scale section preserves those dimensions. The exploded service stack has added vertical space to reveal the internals. Electrode and liner life remain experimental.
- Each radiator has a 2.5 × 4 m one-sided face and a 0.22 m perimeter lip. The thermal detail displaces half a cover to expose the tubes. The reference allocates 3,000 m² warm and 2,200 m² cold per campus. Site view factors, grazing solar illumination, fouling and pump performance remain open.
- Only the pilot mast coordinates and elevations follow the released local terrain samples. The pilot workshop terrace, industrial terrain and distant relief are illustrative. Earth's enlarged image, phase and bearing are visual context. [Pilot field samples](../out/field.json) · [NASA Apollo 17 image AS17-148-22727](https://images-assets.nasa.gov/image/as17-148-22727/as17-148-22727~medium.jpg)

## Regeneration and checks

Run these commands from the swarm root. Each Blender invocation takes the shared lock and uses four CPU threads, Cycles adaptive sampling up to 64 samples and OpenImageDenoise. The work directory carries raw render passes and camera projections.

~~~bash
set -eu
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
py=/workspace/dyson-swarm/design/.venv-dyson/bin/python
cad=moon/cad
work=$(mktemp -d "$cad/work.XXXXXX")
"$py" "$cad/build.py" "$work"
for view in base_hero processing_plant_cutaway exploded_plant_module mass_driver_hero mass_driver_detail radiator_thermal_detail excavator_detail pilot
do
    bash "$cad/render_one.sh" "$work" "$view"
done
"$py" "$cad/plates.py" "$work"
"$py" "$cad/verify.py"
~~~

The build and independent verifier reopen the three STEP documents, validate the unique B-reps, and count every placement and solid. They compare the GLB instance counts and bounds, reconcile the district instance translations, and check the source hashes, assigned masses, bus energy residual, thermal peaks, model dimensions and PNG integrity. These are drawing and accounting checks. Qualification still depends on hardware tests and the industrial site survey. [Build](build.py) · [Verification](verify.py) · [Release inputs](source.py)

The [Round 1 archive](r1/README.md) records the superseded 100 t concept. Its six images carry the suffix `_r1`. The current release uses the Round 3 industrial handoff and the retained pilot data released in Round 2.
