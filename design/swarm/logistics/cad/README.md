# Round 2 logistics CAD

The first Mercury workshop launches from Earth orbit. Its stack has three hydrolox departure stages, three storable Mercury-capture stages and a polar lander. A **separate Earth launch** supplies the 0.65 AU power mission with two generators, two compute hosts and two electric transfer pods. The Moon receives its own 28 t pilot and 72 t expansion shipments. These are conditional missions in the R2 ledger. The as-flown Mercury receipt is zero. [Designer release](../notes/design.md) · [CAD specification](../notes/cad_spec.md) · [Mission ledger](../out/logistics.json)

## Drawing index

Each PNG is 1920 × 1080. Scale bars refer to the adjacent orthographic view. Exploded gaps, inspection offsets, cropped details and schematic insets are identified on the sheets.

| Plate | Inspect |
|---|---|
| [01 · Assembly in Earth orbit](../../renders/logistics_seed_transporter_hero.png) | The 3,835.63 t stack, free tandem pod, fixed cold-hold station and fluid carrier. |
| [02 · Transporter exploded](../../renders/logistics_seed_transporter_exploded.png) | All seven burn layers, separation interfaces, nominal pod capacity, actual fill, engines and downstream wet mass. |
| [03 · Tank-module cutaway](../../renders/logistics_seed_transporter_cutaway.png) | Hydrolox and storable pairs, frame, sectioned tank envelopes, feed junction and isolated engine. |
| [04 · Workshop on Mercury](../../renders/logistics_landed_workshop.png) | Two independent hoists, exposed battery cabinet, mill and controller after top offload, and six-pad footprint. |
| [05 · Inner-lane power service](../../renders/logistics_power_service_hero.png) | Two complete industrial generators and hosts. The compute-bay inset separates the cards and spreaders for inspection. |
| [06 · Electric pod](../../renders/logistics_propulsion_detail.png) | Fifteen ion heads, five xenon tanks, processor cases, gimbal and six radiator leaves per generator. |
| [07 · Near-Earth pilot](../../renders/logistics_local_feeder.png) | The 1 AU generator, included 3 m feeder, compute customer, eclipse support and orbit kit. |
| [08 · Standoff feeder](../../renders/logistics_standoff_feeder.png) | A distinct near-Earth configuration adds a 100 m triangular carrier and two conductors ahead of the host's local root. |
| [09 · Fleet at common scale](../../renders/logistics_fleet_lineup.png) | Cargo, tanker, depot, crew HLS, workshop stack, eight packed crates, Falcon references, Orion and a 1.75 m human reference. |
| [10 · Earth–Venus–Mercury trajectory](../../renders/logistics_trajectory_map.png) | Propagated 2056 departure, Venus encounter and Mercury capture. The separate lunar freight path appears in a schematic inset. |
| [11 · Conditional build sequence](../../renders/logistics_build_sequence.png) | All six work packages, launch counts, Earth-origin freight branches, modeled receipts and unfunded alternatives. |
| [12 · Mercury export option](../../renders/logistics_export_port_option.png) | Surface plant, independent chemical exporter and a separate orbital receiver. Qualified throughput is zero. |
| [13 · Thermal comparison](../../renders/logistics_clearance_detail.png) | The historical carrier's corrected radiator banks, one-panel-out hot-planet failure and the R2 pod's own rejection allocation. |

The eight original plates carry an `_r1` suffix and retain their original title blocks. [Round 1 cruise view](../../renders/logistics_seed_transporter_hero_r1.png) The historical source and solid exports are in [r1/](r1/). The former lunar ascent stage and xenon carrier serve as comparison models.

## CAD assemblies

STEP uses millimetres and named component hierarchies. GLB uses metres, glTF Y-up and material batches. The STEP counts below are for each asset. A subassembly can appear both inside a larger assembly and in a detail export. The inventory uses the LOG mass owners to prevent double counting.

| Configuration | CAD / mesh | Reopened solids | XYZ extent in m |
|---|---|---:|---|
| 2056 Earth departure, lander and packed workshop | [STEP](exports/seed_transporter.step) · [GLB](exports/seed_transporter.glb) | 3,729 | 40.275 × 37.279 × 56.496 |
| Mercury platform, deployed equipment and offloaded articles | [STEP](exports/landing_platform.step) · [GLB](exports/landing_platform.glb) | 237 | 26.266 × 25.032 × 10.416 |
| Two-berth station and deployed modular cold plant | [STEP](exports/staging_station.step) · [GLB](exports/staging_station.glb) | 597 | 20.900 × 106.100 × 10.496 |
| One industrial generator, host and SEP pod; two fly | [STEP](exports/lane_service_unit.step) · [GLB](exports/lane_service_unit.glb) | 382 | 52.100 × 48.000 × 11.135 |
| One 750 km pilot, host, local feeder and orbit kit | [STEP](exports/near_earth_service.step) · [GLB](exports/near_earth_service.glb) | 312 | 52.100 × 48.000 × 8.035 |
| Near-Earth alternative with extra standoff feeder | [STEP](exports/stand_off_service.step) · [GLB](exports/stand_off_service.glb) | 777 | 52.100 × 48.000 × 108.035 |
| One independent electric pod | [STEP](exports/sep_pod.step) · [GLB](exports/sep_pod.glb) | 66 | 15.600 × 2.490 × 3.480 |
| Eight launch crates for the two-pair flight | [STEP](exports/paired_freight.step) · [GLB](exports/paired_freight.glb) | 104 | 3.400 × 1.700 × 13.600 |
| Optional surface port with separate exporter on display | [STEP](exports/optional_port.step) · [GLB](exports/optional_port.glb) | 79 | 24.800 × 20.650 × 9.150 |
| Optional orbit receiver | [STEP](exports/optional_receiver.step) · [GLB](exports/optional_receiver.glb) | 9 | 11.400 × 4.220 × 4.098 |

The [CAD BOM](exports/cad_bom.json) records the R2 generation ID, source digests, stage and lander mass breakdowns, tank families, material descriptions, engine counts, module and host inventories, packed coordinates, instance counts and STEP/GLB extents. The [verification report](exports/verification.json) records independent STEP reopens, solid and file checks, stage counts, tank pitch, clearances, all 19 cargo centers, energy balances and propagated encounter residuals. Distributed electronic parts, laminates, blankets and thin lines may share a carrier solid or use GLB surface detail. Use the engineering BOM for mass and the CAD BOM for its placement boundary. [Hardware ledger](../out/vehicle_bom.json) · [Customer and lander ownership](../out/seed_manifest.json)

## Review decisions and remaining tests

- **Departure custody.** The complete 2056 stack carries 297 tandem pods and 585 chemical engines. The station's 18.395 t and its allocated 378 kW refrigeration plant remain in Earth orbit. The industrial payload is 10,000 kg. LOG owns 11,700 kg of landed support in addition to the customer equipment. The 103.164 t parking lander includes landing propellant, dry flight hardware and both cargo owners. The illustrated touchdown design case is 35.639 t with reserve.
- **Stage hardware.** The six expendable layers have 88, 60, 41, 61, 27 and 12 pods in burn order. The lander adds eight pairs. The distributed forward and aft rings, island connections and interstage braces are illustrative within the designer's structural allocations. The revised 100 mm square chord placements and segmented braces clear their own spherical envelopes; the verification report gives conservative local clearances. A first-burn axial load around 69 MN still needs load-path, buckling, mode, ignition and separation analyses. The drawings give pressure-vessel envelopes and material classes. Section screens, valves, nozzles and colored tank surfaces are drawing details.
- **Cargo clearance.** A 4 m ring, with pods centered on the well diagonals, intrudes into the rectangular keep-out. The CAD allocates a conservative 4.701 m center radius using half the 5.2 × 4.6 m well diagonal, the 1.08 m tank radius and 0.15 m clearance. The pad centers remain on a 6.5 m radius. VERIFY checks the eight exported sphere centers. This placement choice changes support geometry. Structural sizing and the stowed/deployed leg sweep need review.
- **Landing operations.** The departure export retains the exact nineteen shipping positions. The landed export shows a later crane operation with the prescribed removal sequence followed through the first drive cabinet. Item housings use the manifest dimensions. The ground placements and crane poses are illustrative. The heavy mill is 2.45 t against a 3 t hoist design case. The 537.6 kWh usable dark battery exceeds the 111-day 479.52 kWh budget by 58.08 kWh. Cabinet attachment, pad settlement, actual CG, robot access and the field coupon test remain open.
- **Power and heat.** The 0.65 AU mission retains packaging during transfer and allocates about 1,014.84 kg xenon per pod. The two hosts conditionally average 190 kW; no remote engine or Earth receiver is included. The ten-year shared-launch case credits 16.66 GWh useful and 7.04 GWh net. The 100 m option adds the BEAM feeder ahead of the host root. Its simplified CAD preserves the 50-bay triangular span; consult the supplier assembly for individual fittings. Drawn host orientation, retained-rail pose, EMI, wing/fin shading and the plume sweep need qualification. The historical 300 km thermal comparison fails with one radiator out. The chemical workshop transfer has its own thermal model. [BEAM feeder assembly](../../beaming/cad/exports/feeder.step)
- **Trajectory.** The map integrates both selected Lambert legs using the LOG initial Cartesian states, its published solar GM and the distributed DE440s interpolation grid. The view plane is Earth's instantaneous orbital plane at departure. Independently propagated endpoints agree with the target planet coordinates to 0.00060 km or better. This is numerical agreement with the released patched-conic model. The roughly 300 km Venus periapsis, dispersions, finite-burn execution, assembly cadence and polar landing still need operational qualification. [Window solution](../out/mission_windows.json)
- **Public vehicles.** The lineup uses the LOG-selected reference of 52 × 9 m for Starship and 72 m for its booster. The pictured ships are upper stages. The 8-crate package is a requested inner-lane payload configuration, subject to coupled loads and extended-fairing clearance. External finishes, transfer fittings, leg geometry, crew access and stage internals are concept allocations. [SpaceX Starship reference](https://www.spacex.com/vehicles/starship/) · [Falcon payload guide](https://www.spacex.com/assets/media/falcon-users-guide-2025-05-09.pdf) · [NASA OIG HLS report](https://oig.nasa.gov/wp-content/uploads/2026/03/final-report-ig-26-004-nasas-management-of-the-human-landing-system-contracts.pdf)

## Regeneration

Run from the swarm root with the design environment. The view script requires matching owner input hashes. Blender uses Cycles CPU, four threads, 64 adaptive samples, OpenImageDenoise and the common lock for every view. Pillow places the leaders from the saved orthographic camera projections. The working images and projection files are under `logistics/cad/.work/r2/`.

```bash
py=/workspace/dyson-swarm/design/.venv-dyson/bin/python
export OPENBLAS_NUM_THREADS=1
"$py" logistics/cad/build.py
logistics/cad/render.sh
"$py" logistics/cad/plates.py
"$py" logistics/cad/mission_plates.py
"$py" logistics/cad/verify.py
```

[Input loader](detail.py) · [Parametric geometry](geometry.py) · [STEP and GLB exporter](build.py) · [Locked render command](render.sh) · [Cameras](views.py) · [Blender scene](blender.py) · [Plate composition](plates.py) · [Trajectory and program plates](mission_plates.py) · [Reopen and release checks](verify.py)
