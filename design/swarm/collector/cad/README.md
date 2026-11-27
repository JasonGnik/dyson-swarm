# Collector CAD handoff

The industrial article carries 625 m² of silicon photovoltaics and delivers electricity through a protected 1 kV port. The PV tips are 52.10 m apart. Eight additional steering vanes extend the model to 62.02 m across its edge rails. The main drawing shows the optional 100 kW computer on two radiating leaves. The industrial generator weighs 961.116 kg wet and the computer adds 1,096.363 kg. The separate Earth pilot retains its III–V cells and xenon bus. The industrial model follows the designer’s R3 change notice. Each plate retains the requested R2 series title block and identifies the industrial and pilot revisions. [Designer’s CAD handoff](../notes/cad_spec.md) · [Industrial article](../out/industrial_generator.json) · [Pilot](../out/element.json) · [Customer host](../out/hosts.json)

## Drawings

| Plate | Contents |
| --- | --- |
| [Deployed industrial article](../../renders/collector_hero.png) | Four canted wings, photon-control vanes, axial magnesium pods and attached compute leaves. The inset shows the generator alone. |
| [Exploded assembly](../../renders/collector_exploded.png) | Cassette, boom and conversion stations with an orthographic wing-sweep diagram. |
| [PV stack](../../renders/collector_cutaway_pv_stack.png) | A diced pair, segmented glass, copper bridge, bond, polyimide hinge and rear emitter. |
| [Radiator detail](../../renders/collector_detail_radiator.png) | One 64-site compute tile with a lifted service card and an inset of the separate wing MPPT fins. |
| [Optical service witness](../../renders/collector_detail_transmitter.png) | A 2 m open gap, source and receiver detail windows and the two electrical metering boundaries. |
| [Avionics and propulsion](../../renders/collector_detail_bus_avionics_propulsion.png) | Sectioned metal cartridge, discharge head, radiator petals, gimbal hemisphere and hub cutaway. |
| [Stowed article](../../renders/collector_stowed.png) | Three proposed freight racks, protected PV trays, stacked tiles, stowed bus hardware and a 1.75 m figure. |
| [Collector family](../../renders/collector_family_lineup.png) | Both generators, both attached configurations, the stand-off feeder length, metrology pair and a side elevation of the local-material reference. All use the same linear scale. |
| [Compute host](../../renders/collector_compute_host.png) | Populated and emitting faces, 48 V trunks and independent converter fins. The hub provides mounting context. |
| [Swarm patch](../../renders/collector_swarm_patch.png) | 288 instances in an illustrative local patch around 0.65 AU, with the 2 km radial and along-track trial pitch. |

## Mechanical release

STEP uses millimetres in the native spacecraft frame. The hub centre is the origin, the PV span runs along X and +Z points toward the Sun. GLB uses metres and the glTF Y-up convention. Each mechanical assembly below has a paired material-grouped GLB in the same directory. The industrial generator and attached configurations supply the primary CAD interchange. The independent host export contains its root equipment and leaves. The wing cassettes use laminate envelopes, with cell-scale construction provided by a separate true-gauge coupon.

| Native assembly | Reopened solids | Use |
| --- | ---: | --- |
| [industrial_generator.step](exports/industrial_generator.step) | 789 | Current-grade 0.65 AU Si article with eight 3 × 3 m vanes, two pods and 60 kg Mg. |
| [industrial_compute.step](exports/industrial_compute.step) | 1,027 | Si article with its customer, 2,057.479 kg before growth allowance. |
| [pilot_generator.step](exports/pilot_generator.step) | 631 | Near-Earth pilot, 899.208 kg wet including 35 kg Xe. |
| [pilot_compute.step](exports/pilot_compute.step) | 869 | Pilot with the common compute host, 1,995.571 kg before growth allowance. |
| [compute_host.step](exports/compute_host.step) | 238 | Incremental customer hardware, 156 one-square-metre tiles on two leaves. |
| [compute_tile.step](exports/compute_tile.step) | 231 | One populated tile with sixteen open-grid cards and all 64 package sites. |
| [si_coupon.step](exports/si_coupon.step) | 14 | Two cells at physical sheet gauges with a shared bypass die and local bridge. |
| [photon_vane.step](exports/photon_vane.step) | 12 | Single steering vane with backing, frame, radial battens, yoke and resolver. |
| [mg_propulsion_pod.step](exports/mg_propulsion_pod.step) | 39 | Closed cartridge, head, processor, four radiator petals and eight heat pipes. |
| [service_witness.step](exports/service_witness.step) | 33 | Separate low-power source and receiver at the service datum. |
| [rack_G.step](exports/rack_G.step) | 194 | Generator shipping layout with proposed R3 cargo placement. |
| [rack_U1.step](exports/rack_U1.step) | 172 | One populated user rack. U2 repeats this assembly. |

The BOM preserves the designer’s component names, material recipes or compositions, counts, individual masses and dimensional descriptions. Select one generator, add the host once, then add packaging or the witness only when applicable. The separate industrial localization register carries the proposed reference material substitutions. CAD envelopes and graphical fasteners carry no additional procurement mass. The qualification and commissioning fields in the owner data govern flight status. [CAD BOM](exports/collector_bom.json) · [Industrial material reference](../out/industrial_localization.json) · [Packaging](../out/assembly_details.json) · [Service link](../out/wireless_host.json)

## Scale and interpretation

- The industrial outer dimensions with customer fitted are approximately 62.02 × 28.00 × 10.22 m. The 25 m reference square represents PV area. The extra 72 m² of vane foil serves photon control. The family sheet’s local-material side elevation shows the common layout. The 3D files model the current-grade article.
- The projected PV stack retains physical plan dimensions. Its five sheet gauges are enlarged 15×, with additional vertical gaps for inspection. In the separate native coupon, the nominal glass, Si, bond, carrier and emitter sum to 167 µm over a cell. Contact patterns, bends, fasteners, harness dress and emitter finishes are illustrative. The full-stack GLB uses a two-sided optical surface for each steering foil to avoid depth artifacts at spacecraft scale.
- Thermal views lift the service card and separate interfaces. Material colours distinguish model features. Package footprints and representative card openings are visible at tile scale. The integrated view repeats the card population as a texture. The reported 100 kW is modelled local electrical service. The designer’s commissioned power is zero.
- The propulsion detail uses an open cartridge section for visibility. The dashed arc shows the outward pointing hemisphere. Plume angle, off-axis impingement, hub dynamic response and gimbal clearance require qualification. Harness lengths in the BOM include service loops. Drawn routes mark their connections.
- Each proposed transport envelope is 3.40 × 1.70 × 1.70 m. G carries the protected bus and 80 tube segments. Each U rack carries two banks of 25 PV trays and two 39-tile stacks. The open drawing exposes contents, so the model omits external covers. The revised G layout adds folded vane and pod handling proxies. Nested dimensions, restraint loads and a mass-driver shock spectrum for that revised load still need verification. The 309.453 kg packaging allowance comes from the designer’s three-rack schedule.
- The patch places distinct collection instances at trial grid centres with an illustrative alternate-lane phase. Hardware is enlarged 16× and lit from the viewing side. Sun glare is illustrative. This sheet represents comparative geometry. Dense flight admission is zero. [Architecture pitch](../../architecture/params.yaml) · [Traffic study](../../architecture/out/traffic.json)

## Regeneration and checks

Run from the swarm directory. Scratch GLBs, raw exposures, camera projections and renderer logs share the temporary working directory. The renderer takes the shared Blender lock for each exposure and uses four CPU threads, Cycles, 64 adaptive samples and OpenImageDenoise. Assembly and drawing inputs come directly from the designer files. Additional placement, routing, finish and display choices are **ILLUSTRATIVE concept detail, not sized by calcs**.

```bash
set -e
py=/workspace/dyson-swarm/design/.venv-dyson/bin/python
work=$(mktemp -d /tmp/collector-cad.XXXXXX)
"$py" -B collector/cad/stage.py "$work"
"$py" -B collector/cad/build.py "$work"
bash collector/cad/render_one.sh "$work" hero generator exploded pilot pilot_host compute_host
bash collector/cad/render_one.sh "$work" cutaway_pv_stack detail_radiator mppt_fin
bash collector/cad/render_one.sh "$work" detail_transmitter witness_source witness_receiver
bash collector/cad/render_one.sh "$work" detail_bus_avionics_propulsion industrial_hub stowed swarm_patch
"$py" -B collector/cad/plates.py "$work"
"$py" -B collector/cad/verify.py "$work"
```

The build checks source mass closure, PV area and cell count, heat-balance residuals, load power, xenon exclusion, vane area, component validity and deployed dimensions. Verification independently reopens every STEP and GLB, checks the expected positive-volume solid counts, decodes all ten full-resolution PNGs, records each exposure duration and checks source hashes. The overlap of the inventories for complete articles and separate subassemblies makes each reopen count specific to its own file. [Verification record](exports/verification.json)
