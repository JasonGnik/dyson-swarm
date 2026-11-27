# Mercury industrial district CAD · R3

The reference factory occupies 40 × 25 km of Mercury’s surface. Its western 36 columns hold 900 independently isolatable workshops. Four columns on the east hold 100 support groups, including the covered freight yards. Both kinds of plot carry 100 tonnes of equipment. The pilot plate shows the proposed first delivery to the surface. The qualified-today ledger records zero accepted Mercury factory mass and zero accepted orbital freight. [R3 handoff](../notes/cad_spec.md) · [Design and qualification record](../notes/design.md) · [Reference and evidence columns](../out/mercury.json)

## Drawing set

| Plate | Reading the drawing |
|---|---|
| [01 · Regional complex](../../renders/mercury_base_hero.png) | All 1,000 plot centres follow the spherical height datum. The oblique overview carries a 5 km scale. The perspective inset shows a local shop and the astronomical horizon. |
| [02 · Plant cutaway](../../renders/mercury_factory_cutaway.png) | Follow a lot from feed handling through the retort, lined electrolysis vessel, rolling and optical acceptance. A 25 m deployed generator appears in a separate elevation. |
| [03 · Replication module exploded](../../renders/mercury_replication_module_exploded.png) | The primary illustration separates the 1,050 kg strip caster. A second frame and strip sit behind and beside the machine. The inset displays the 14 support equipment types once each. The exchange assembly has all 78 deployed units. |
| [04 · Freight terminal](../../renders/mercury_mass_driver_hero.png) | Two inspection halls, metrology carts, dispatch racks and an outbound service boundary. The orbital inset shows the customer-side cruise configuration with its photovoltaic generator deployed. |
| [05 · Cargo rack cutaway](../../renders/mercury_mass_driver_detail.png) | One generator rack and one compute rack represent the two pairs. Open frames and a lifted dust cover expose the proposed stowed articles. |
| [06 · Thermal detail](../../renders/mercury_thermal_radiator_detail.png) | A partially opened 10 × 10 m panel exposes the channel sheet, isolated branches, trench section and folding shade station. The aggregate area budget counts one emitting face per support panel. |
| [07 · Pilot](../../renders/mercury_pilot.png) | The 10 t boot kit has a cold-start circuit, four first-light PV wings, an unloading winch and 84 phase-change cells. Power and storage are reference allocations. |

The six superseded PNGs carry the suffix `_r1`. Their 100 t seed and illustrative outbound equipment belong to the previous drawing set.

### Freight interface

The design handoff directs CAD to draw the terminal boundary, inspection hall and cargo frames. The separate freight study selects a linear-motor family for research. Both sources leave the installed track, carrier, surveyed alignment and dynamic cargo envelope unresolved. Consequently the issued drawings end at the marked eastern handoff, with an independent orbital inset. A whole-track drawing and a coil, stator and sabot section remain outstanding. There is no accepted Mercury-to-orbit freight service. [MERC freight handoff](../notes/cad_spec.md) · [Freight-terminal study](../../massdriver/notes/design.md)

## Exchange assemblies and verification

STEP uses millimetres, Z up, labelled Open CASCADE solid definitions and repeated occurrences. GLB uses metres, Y up and material-batched, instanced geometry. The builder imports each exported STEP and checks **every solid** for validity. It opens each GLB independently and compares the placed material-mesh count with the intended assembly. The final delivery check repeats those imports and validates the seven PNG streams and input fingerprints.

| Assembly | STEP | GLB | Placed units | Valid reopened solids | Placed mesh nodes |
|---|---|---|---:|---:|---:|
| Regional plot layout | [STEP](exports/mercury_district.step) | [GLB](exports/mercury_district.glb) | 1,000 | 1,000 | 7,000 |
| One productive cell | [STEP](exports/mercury_seed.step) | [GLB](exports/mercury_seed.glb) | 268 | 3,125 | 1,251 |
| One industrial support group | [STEP](exports/mercury_support_group.step) | [GLB](exports/mercury_support_group.glb) | 78 | 1,096 | 398 |
| Four stowed product racks | [STEP](exports/mercury_cargo.step) | [GLB](exports/mercury_cargo.glb) | 4 | 236 | 26 |
| Boot pilot | [STEP](exports/mercury_boot_pilot.step) | [GLB](exports/mercury_boot_pilot.glb) | 12 | 179 | 43 |
| Fixed cruise-stage equipment | [STEP](exports/mercury_cruise_stage.step) | [GLB](exports/mercury_cruise_stage.glb) | 12 | 117 | 32 |
| Open auxiliary cooling cassette | [STEP](exports/mercury_cooling_panel.step) | [GLB](exports/mercury_cooling_panel.glb) | 1 | 56 | 6 |

The district STEP supplies survey-scale parcel bodies. Its GLB adds enlarged land-use symbols. Open the cell and support-group exchanges for equipment-scale inspection. The field bays, panel grids, surface markings and repeated fins use mesh detail. The cooler exchange exposes one panel; the plate shows its connection to the adjacent pump and shade station. The orbital exchange contains four heads, four power processors, three two-sided radiators and one carrier. The orbital inset also depicts the payload. Cartridge geometry and loaded mass centres still require supplier data. The seven reopening counts total **5,809 valid solids** across the independently inspectable files. These counts describe CAD entities and cannot be added to obtain a physical plant inventory.

### Mass, area and heat accounts

The machine-readable bill carries the designer’s material, part mass, dimensions, supplier fraction and wear records. Parent quantities roll up from 40 workshop equipment types and 14 support types. Ten sourced machine subassemblies receive specific mature local-production fractions. All 137 scheduled workshop child rows remain traceable to their parent. [CAD bill of materials](exports/mercury_bom.json) · [Workshop and boot part schedules](../out/parts.json)

| Account | R3 reference |
|---|---:|
| Regional installed plant | 100,000,000 kg |
| Prospective local / purchased plant hardware | 77,094,288 kg / 22,905,712 kg |
| Separate port-and-berth capital allowance, hardware unallocated | 10,000,000 kg |
| PV / workshop radiators / additional support radiators | 3,800,000 / 1,512,000 / 200,000 m² |
| Operating terminal heat / attributed support radiator area | 42.01 MW / 54,187 m² |
| Four-rack product shipment, including 412.60 kg packaging | 2,877.63 kg |
| Fixed cruise stage / Mg cartridge tare / transfer Mg for initial dispatch | 475.00 / 405.21 / 2,701.40 kg |
| Total initial gross surface consignment | 6,459.24 kg |

The terminal radiator allocation is inside the 200,000 m² district support account. The service halls and carts already belong to the installed plant. Pint checks installed mass, site area and heat divided by net heat flux. Independent geometry and count sums reconcile PV area, radiator area, initial dispatch and boot mass. The alternate supply case adds sixteen utility parks on 70 km² each and 12 km² of specialty works, taking the inclusive plant to 308,000 t on 2,132 km². Its itemized additions are in the bill. The seven plates depict the selected regional case. [District and terminal ledger](../out/mercury.json)

### Scale and limitations

The district uses a 2,439.7 km spherical radius and the specified oblique viewing direction. The drop at 20 km from the local tangent is 82 m. Each 1 km plot is drawn as an individual terraced parcel. Factory roof and field symbols at regional scale have enlarged footprints. Local equipment envelopes come from the designer’s part schedule. Terrain relief, local grades, surface finish and the illustrative Sun bloom are drawing aids. The horizon inset enlarges the solar disk threefold. Perspective scale bars apply at their target planes. Orthographic scale bars are measured in the camera plane.

**ILLUSTRATIVE concept detail, not sized by calcs.** Civil footprints, fastener layouts, service lines, articulated mounts, cargo packing, cassette layer gaps and exploded separation fall under this designation. Scale bars use Blender projections of known model distances. Numbered leaders use the same camera and point coordinates as the scene. Sectioned shells and overlapping nominal interfaces make the machine-readable bill the source for material mass. Field clearances, ore assay, daughter strip gauge, hot-vacuum life, loaded rack mass centres, vibration and supplier acceptance require measurement. [R3 CAD handoff](../notes/cad_spec.md) · [Inherited R2 hardware dimensions](../notes/r2/cad_spec.md)

### Revisions from visual checks

The regional hero replaced the earlier single-cell hero. Its first proof clipped the near terrain in the orthographic foreground. Moving the camera back along the specified viewing line retained the projection and cleared the ground. A separate shop-level exposure resolves the individual buildings and local horizon.

The first caster proof obscured the hollow roll ends and removable die. The revised assembly includes the roll bores, split die, clamps, drive-cover ribs and the tag on the removable mechanism. Showing one representative of each support equipment type made the inset legible while preserving all 78 occurrences in the support-group export. Reviewing the freight and radiator plates led to moving the loading gantry clear of the four staged racks and aligning the two branches with the exposed header connections.

## Regeneration

Run from the shared swarm directory. Blender uses CPU Cycles, 64 adaptive samples, OpenImageDenoise and four threads. Each Blender invocation takes the shared lock. Raw renders, camera projections and staging meshes go into the temporary working directory. Each plate is composited independently at 1920 × 1080. The builder fingerprints the current inputs before each export and the compositor checks them.

```bash
set -euo pipefail
cd /workspace/dyson-swarm/design/swarm
py=../.venv-dyson/bin/python
blender=/opt/blender-dl/blender-4.2.3-linux-x64/blender
work=$(mktemp -d /tmp/mercury-r3.XXXXXXXX)
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export XDG_CONFIG_HOME="$work/config" XDG_CACHE_HOME="$work/cache"
"$py" mercury/cad/build.py
"$py" mercury/cad/stage.py "$work"
for view in base_hero factory_cutaway replication_module_exploded terminal_hero cargo_rack_cutaway thermal_radiator_detail pilot support_inset cell_inset cruise_inset; do
  flock /tmp/swarm-blender.lock "$blender" -b --factory-startup -t 4 \
    --python-exit-code 1 -P mercury/cad/render.py -- "$work" "$view"
done
"$py" mercury/cad/compose.py "$work"
"$py" mercury/cad/build.py --verify
```

[Detailed shop geometry](detail.py) · [Regional and support geometry](reference.py) · [Export and bill reconciliation](build.py) · [Scene assembly](stage.py) · [Lighting and rendering](render.py) · [Plate composition](compose.py)
