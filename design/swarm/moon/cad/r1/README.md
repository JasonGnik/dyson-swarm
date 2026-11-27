# Archived Round 1 delivery

The following record describes the superseded 100 t concept. Regeneration instructions refer to the original Round 1 scripts. The current release is in [the Round 3 CAD guide](../README.md).

# Connecting Ridge lunar pilot CAD

The model places a 100 t robotic seed factory on the Moon designer’s reference grid. Eight solar feeders surround the power court. The hot works, clean coupon line, thermal fields, crane yard and freight terminal occupy separate courts. The six plates show how the equipment fits together and where cargo crosses the plant boundary.

## Files and plates

| File | Contents |
|---|---|
| [moon_base.step](exports/moon_base.step) | Millimetre, Z-up assembly with named solids, finish labels and repeated equipment definitions. Select a component in the assembly tree to inspect it. |
| [moon_base.glb](exports/moon_base.glb) | Metre, Y-up site model with PBR materials and repeated mesh instances. Includes wheel mesh, drum lips and tracker grids. |
| [moon_bom.json](exports/moon_bom.json) | All 69 landed inventory rows with counts, materials, dimensions and allocated masses, plus the CAD cross-reference, component counts, input hashes and reopen results. |
| [Site hero](../../../renders/moon_base_hero_r1.png) | Perspective from the service side of the site. The inset locates all 80 tower axes and marks the remote landing and mining distances. |
| [Processing section](../../../renders/moon_processing_plant_cutaway_r1.png) | Cut MRE vessel, second cell, screened feed, open clean canopy, deposition chamber, zone trial and transfer lock. |
| [Exploded MRE module](../../../renders/moon_exploded_plant_module_r1.png) | Hood and anode, refractory cartridge, heater, jacket and cradle. The second cell remains installed 3 m away. |
| [Freight acceptance](../../../renders/moon_mass_driver_hero_r1.png) | Six covered stock bays and the weighing berth at the external transport interface. |
| [Stillage and scale](../../../renders/moon_mass_driver_detail_r1.png) | Open and closed reusable surface stillages, four load cells, traceability tags and a metering inset. |
| [Excavator detail](../../../renders/moon_excavator_detail_r1.png) | Opposed open-pocket drums, sealed arms, compliant wheels, battery covers and navigation head. |

## Geometry and mass basis

The site coordinate frame has east along +x, north along +y and height along +z. The power junction is the origin. Each PV wing measures 5 × 3 m, with its centre 6 m above grade. The field supplies 1,200 m² of PV aperture. The 26 cold and 18 warm radiator tiles supply 260 and 180 m² of active face. The 40 m² paved work apron comprises 400 ceramic pavers. The two gas spheres have a combined usable inventory of 54 kg of gaseous oxygen. These values come from the designer’s proposed envelopes and calculations. [CAD handoff](../notes/cad_spec.md) · [Design basis](../notes/design.md) · [Field layout](../out/field.json)

The landed schedule closes at **100,000 kg**. Its allocations include internal electrical hardware, supplies and spares. The CAD uses 32 equipment definitions and 201 site placements. Each placement can contain many solids, including the pavers in the single work-apron placement. The BOM links each definition to the owner’s schedule and identifies 18 inventory-only rows. Packed tools, consumables and electronics retain their scheduled masses. Applying bulk density to the enclosed CAD volumes would overcount the equipment. [Owner’s parts ledger](../out/parts.json)

The mass-driver filenames retain the requested interface names. The Moon handoff ends at accepted, weighed surface freight and its external electrical service meter. The stillage returns to the plant. The design credits **0 t/year of qualified dispatch**. Its **120 t/year** case depends on an external provider. Accelerator coils and a flight sabot have no equipment allocation in the Moon handoff. [Freight interface](../notes/cad_spec.md) · [Transport allowance](../out/moon.json)

## Scale and open engineering questions

Site court centres and individual tower positions follow the owner files. Placements within each court, shed fittings, section thicknesses, scoop profiles, seals, finishes and cable routes are illustrative. The STEP contains the principal solids. The GLB adds fine detail. Blender adds terrain, lighting, equipment labels and routed feeders for the plates.

The process section brings the two courts together and removes selected enclosure faces. The exploded section keeps radial dimensions and enlarges axial service gaps. The freight detail opens one lid through the specified 95°. The excavator depicts a single 520 kg machine in a lowered pose. MRE cartridge life, dirty-to-clean transfer, robot traction, pressure integrity and actual removal clearances still require qualification.

Earth is an enlarged photographic context element. Its apparent size, phase and sightline are illustrative. The terrain and distant relief are procedural. The site awaits survey, polar horizon and illumination data, plume analysis and radiator view factors. The Earth image comes from NASA’s Apollo 17 frame AS17-148-22727. [NASA image used for the plate](https://images-assets.nasa.gov/image/as17-148-22727/as17-148-22727~medium.jpg)

## Reopen and balance checks

The final STEP reopened with **4,022 solids**. The build checked the extent of all **201 placements** against their source geometry and validated the solids of one reopened exemplar of every equipment definition. The site spans **380.715 × 203.667 × 7.582 m**, including the paver depth below grade. The GLB reopened with **181 stored meshes** and **1,176 mesh instances**. Its coordinate transform and outer dimensions agree with the STEP within the fine-trim tolerance.

Pint checks the landed mass, installed PV and radiator face areas, PV nameplate and the designer’s annual bus-energy ledger. These are consistency checks. The verification script also checks the designer file hashes, STEP instance labels, GLB dimensions and the headers of all six 1920 × 1080 PNGs.

The initial STEP export repeated each tracker’s internal parts for every field instance. Explicit Open CASCADE assembly references fixed the count. Visual review prompted revisions to chamber supports, jacket diameter, freight aisle clearance, open-lid framing, drum intake pockets, wheel mesh and clean transfer gates. The first verified package had 3,050 solids. Completing the equipment and its service details brought the final count to 4,022.

## Regeneration

Run from the swarm root. The work directory stores the temporary mesh library, projections and raw passes. The wrapper acquires the shared Blender lock separately for each view.

~~~bash
set -eu
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1
py=/workspace/dyson-swarm/design/.venv-dyson/bin/python
cad=moon/cad
work=$(mktemp -d "$cad/work.XXXXXX")
"$py" "$cad/build.py" "$work"
for view in base_hero processing_plant_cutaway exploded_plant_module mass_driver_hero mass_driver_detail excavator_detail
do
    bash "$cad/render_one.sh" "$work" "$view"
done
"$py" "$cad/plates.py" "$work"
"$py" "$cad/verify.py"
~~~

[Source loader](source.py) reads the designer’s JSON, YAML and dimensional statements. [Concept geometry](detail.py) supplies the additional illustrative detail. [Solid construction](geometry.py), [STEP instancing](step_instances.py) and [the build script](build.py) export the models. [Blender rendering](render.py) uses Cycles CPU, adaptive sampling up to 64 samples, four threads and OpenImageDenoise. [Plate composition](plates.py) draws leaders from projected 3D anchors and calibrates each scale bar to its camera.
