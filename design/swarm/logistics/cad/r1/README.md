# Logistics CAD · Mercury seed delivery

One 10 t factory rack travels through three vehicles. A lunar shuttle lifts the boxes to high lunar orbit. A separately delivered electric bus carries the packed Mercury lander between planets. The bus leaves before Mercury capture. The 121.261 t wet departure mass therefore includes the bus, lander, cargo, xenon and landing propellant. The lunar shuttle has its own assembly and mass account.

## Drawings

All plates are 1920 × 1080. The model views use orthographic cameras. Numbered leaders terminate at projected CAD coordinates. Scale bars apply to the adjacent view.

| Plate | What to inspect |
| --- | --- |
| [Cruise assembly](../../renders/logistics_seed_transporter_hero.png) | Twelve solar wings, two outward-facing radiator banks, the antenna, the cargo rack and its sunward shield. |
| [Exploded stages](../../renders/logistics_seed_transporter_exploded.png) | Lunar ascent and disposal, the two-deck xenon bus, separated descent equipment and the factory payload. |
| [Lander cutaway](../../renders/logistics_seed_transporter_cutaway.png) | Section through the forward pair of tanks on each level. The first rack contains the designer's 30 oriented shipping boxes. |
| [Fleet at common scale](../../renders/logistics_fleet_lineup.png) | Cargo, tanker and crew HLS reference upper stages, transporter, packaged collector and a 1.75 m standing figure. |
| [Transfer map](../../renders/logistics_trajectory_map.png) | Sun-centered orbital geometry and the two consignments that meet at lunar staging. The dashed arc is schematic. |
| [Freight schedule](../../renders/logistics_build_sequence.png) | Six central program phases, ten-year seed transits and the conditional first ring slot in 2115. |
| [Electric drive detail](../../renders/logistics_propulsion_detail.png) | Aft view of both thruster rings, power processors and gas bottles. Insets show wing feathering and a radiator cross-section. |
| [Landing and plume clearance](../../renders/logistics_clearance_detail.png) | An aft clearance construction and the deployed six-foot support polygon. The plate gives each sketch its own scale. |

## Solids and mass ledger

| Assembly | STEP in millimetres | GLB in metres | Valid solids on reopen | STEP bounding box in vehicle XYZ |
| --- | --- | --- | ---: | --- |
| Bus, lander and rack 01, deployed cruise pose | [Transporter STEP](exports/seed_transporter.step) | [Transporter GLB](exports/seed_transporter.glb) | 505 | 70.000 × 30.230 × 36.786 m |
| Lunar cargo ascent stage, bare, feet extended | [Ascent STEP](exports/lunar_ascent.step) | [Ascent GLB](exports/lunar_ascent.glb) | 37 | 6.257 × 6.257 × 6.600 m |

The lunar feet are clocked 45° relative to X and Y, giving an 8 m diameter circle through their centers. The 70 × 28 m cruise figure describes the solar wings. The radiator crossbars extend the assembled Y envelope to 30.23 m. The ascent export retains the hardware that stays at lunar staging. The cruise rack contains the transferred boxes and its restraint structure.

The STEP hierarchy is functional group → named hardware instance → colored solid, with drawing material in the solid label. The GLBs batch surfaces by group and PBR material and follow glTF's Y-up convention. Welds, seam lines, thin traces and surface bands are visual details. Category masses come from the designer's ledger. Adding the dry growth allowance once gives 2.8261 t for ascent, 19.116 t for the bus and 6.6198 t for the lander. CAD envelopes include clearances and can have much larger volumes than the represented material. The graphical supports belong to their parent hardware allocations. They carry no independent mass credit. [CAD bill of materials and input digests](exports/cad_bom.json) · [Designer parts ledger](../out/vehicle_bom.json) · [First-rack packing data](../out/seed_manifest.json)

## Geometry review

| Pass | Finding | Revision and check |
| --- | --- | --- |
| Initial assembly | The packed factory, landing stage and cruise bus closed at 121,261.010 kg. The first radiator layout placed five 4 × 8 m blades across each bank with about 1 m spacing between facing surfaces. The cruise render exposed mutual obstruction. | Retained the 320 m² area and moved the blades into two splayed coplanar banks. Their nominal emitting faces point outboard. Each bank center plane lies 1.00 m beyond the photovoltaic edge. |
| Package layout | An initial 12 × 9 × 11 m collector allocation provided 1,188 m³. The 50 specified 5.4 × 5.4 × 2.2 m terminal keep-outs alone total 3,207.6 m³. | Replaced the bulk placeholder with 50 explicit envelopes in two columns, five longitudinal positions and five tiers. A third lane is reserved for the remaining freight. The resulting 16.8 × 28.0 × 11.9 m package is an illustrative Mercury-port allocation. Restraints, packing of the third lane and launch packaging require separate work. |
| Tank and frame review | The original xenon row shared the nominal radius of the spine posts. Some diagonal lander posts intruded on the tank envelope. | Moved the 14 xenon centers outward and clocked the two decks. Added individual saddle attachments. The spheres clear the nominal spine envelope by 150 mm. Lander vertical posts clear the outer tank envelope by 127 mm. The lunar tank pair has external side rails. |
| Final export and plate review | The earlier 495/45 and intermediate 491/45 solid counts are obsolete. The cutaway's initial engine callout pointed through the removed portion. | Reopened 505 cruise and 37 lunar solids. Verified the counts for all 37 designer BOM lines, the individual positions of 22 spheres and the bounds and placements of 30 cargo boxes. Retargeted the leader to a surviving nozzle and inspected the finished plates. |

The unit checks recover 1,440 m² of photovoltaic blanket and 320 m² of radiator. Under the LOG model's nominal assumptions the calculated thermal capacity is 166.71 kW against 125.33 kW of cruise waste heat. The nominal 1 AU bus supply is 469.83 kW against 272 kW of thruster input and 12 kW of hotel demand. Those balances reuse the designer's calculated performance. They do not measure the sky view factor, plume impingement, deployed stiffness or tracking performance of the drawn vehicle. [Verification report](exports/verification.json) · [Flight and thermal ledger](../out/logistics.json)

## Scale and evidence

- The solar blankets use their 30 mm CAD envelope. Their surface grid and stripe pitch are illustrative. Tank ODs describe physical keep-outs. The cut tank rim spans the combined OD-to-ID allowance. Liner sizing, pressure proof and usable liquid fill remain open. The rack's boxes follow their actual manifest coordinates, including clean-room and process radiator packages. Their internal mechanisms remain enclosed.
- The three public vehicle variants use the project's selected 52 m × 9 m SpaceX reference. The corresponding booster is 72 m, giving the 124 m reference stack stated on the fleet plate. NASA OIG describes a roughly 171 ft HLS and the tanker–depot–lander sequence. The fleet uses the ship-only baseline for direct comparison with the transporter. Fins, hull profile, payload doors, transfer fittings, elevators and legs are exterior interpretations. The human figure's height is an assumption. [SpaceX reference vehicle data](https://www.spacex.com/2337.c79c2132bc6aff75.js) · [NASA OIG IG-26-004, pp. 5–6](https://oig.nasa.gov/wp-content/uploads/2026/03/final-report-ig-26-004-nasas-management-of-the-human-landing-system-contracts.pdf)
- The map uses JPL's J2000 semimajor axes, eccentricities and perihelion longitudes for Earth–Moon, Venus and Mercury. It flattens inclination and uses arbitrary body positions. The ten-year allocation and 1.20 km/s capture-arrival ceiling come from LOG. A dated gravity-assist trajectory satisfying that ceiling remains open. [JPL approximate planetary positions](https://ssd.jpl.nasa.gov/planets/approx_pos.html) · [Mission trade and assumptions](../notes/design.md)
- All non-sourced details, finishes, carrier spacing, truss gauges, piping, gears and hinge poses are **ILLUSTRATIVE concept detail, not sized by calcs**. The nominal +Z sunward pose and orthographic section provide a static packaging reference. Flight clearance across the feathering sweep, eclipse recovery, center of mass, touchdown stability, thermal ray tracing, dynamic coupling and deployable strength require analysis. The 61° line in the aft sketch is a geometric construction. An actual ion plume needs a distribution and exposure model.

## Regeneration

Run from the swarm root. The build reads the current logistics YAML, JSON and CAD specification, plus the collector's current terminal envelope. The view stage compares source digests before rendering. Restart at the build step after a design change.

```bash
py=/workspace/dyson-swarm/design/.venv-dyson/bin/python
export OPENBLAS_NUM_THREADS=1
"$py" logistics/cad/build.py
logistics/cad/render.sh
"$py" logistics/cad/plates.py
"$py" logistics/cad/mission_plates.py
"$py" logistics/cad/service_plate.py
"$py" logistics/cad/clearance_plate.py
"$py" logistics/cad/verify.py
```

The drawing dimensions and materials are in [detail.py](detail.py). The [geometry source](geometry.py) defines hardware instances, and the [build script](build.py) exports the assemblies. The [render wrapper](render.sh) takes the shared Blender lock for every invocation. Blender runs Cycles CPU with four threads, 64 adaptive samples, OpenImageDenoise, sun key, fill and rim lights. Its transparent images and projection coordinates are staged in `.work/`. Pillow composes the final labels, star fields, scales and technical insets. For an individual rerender, pass one or more of `hero`, `exploded`, `section`, `fleet` or `service` to the wrapper. [Camera setup](views.py) · [Blender scene](blender.py) · [Export verification](verify.py)
