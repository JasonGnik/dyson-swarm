# Satellite engineering plates

[Deployed spacecraft](deployed.png) · [Exploded assembly](exploded.png) · [Propulsion section and compute tile](section.png) · [Trim and deployment hardware](mechanisms.png) · [Optical terminal](optics.png) · [PV strings and contacts](pv_detail.png)

[Installed leaf, mounting deck and heat-pipe details](interfaces.png) · [Dimensioned general arrangement and parts list](drawing.png) · [Dimensioned wing-root clevis drawing](joint_drawing.png) · [Render manifest](manifest.json) · [Native STEP](../pair.step)

The final inspected assembly has **653 distinct part definitions, 2,056,981 component placements and 2,059,364 placed solids**, compared with 626 solids in the station reference. Many placements are repeated cells, contacts and compute packages. The installed wet mass is **2,500.836 kg**. CAD volumes and the explicitly listed supplier allowances account for 2,463.587 kg. Retained procurement allowances explain the balance. The deployed envelope measures **62.034 × 28.000 × 10.220 m**. The solar-wing tip span is 52.100 m.

The control case inhibits magnesium firing. The hot-path assembly shown on sheet 3 has a modeled heat-rejection shortfall. Physical mounting and a traced feed path address different questions from the sustained thermal operating limit.


## Reading the drawings

The general arrangement shows the spacecraft in projection along its native axes. The deployed envelope and the PV tip span refer to different features. Balloons identify six rows in the materials register. The clevis drawing uses OpenCascade hidden-line removal on the assembled parts. The displayed fit is nominal. Machining tolerances, lubrication, bearing life, release under preload and qualification testing require additional engineering.

The PV wing overview shows the sunward faces of individually positioned cover slips and the opposite emitting faces of the actual tile carrier. The cassette detail resolves the 62.5 mm pitch. The rear-contact close-up suppresses dielectric and cover layers so the copper tabs, bypass die and its bonds can be inspected. The enlarged layer gaps in the adjacent image are illustration offsets. The section uses a CAD half-space cut through the propulsion station. Selected radiator plates are hidden to reveal the cartridge, thermal interfaces and discharge hardware. The flight-bus inset has both thermal skins removed. One tile is lifted from the two transverse bays shown on sheet 9 to expose the collars and backbone. Grid-card, connector and local harness features below the size of a pixel are omitted in the assembly exposure. Each detail plate returns to the relevant source component.

The Cycles images use hard solar lighting, two broad reflection lights and fill against a dark field. Reflectance, finish roughness and microtexture in these images are visualization assumptions. Engineering thermal properties and material procurement details are in the [analysis](../../analysis/README.md) and [installed register](../../materials/installed_register.json).

## Reproduction

Run in the workspace root after building the CAD and installed register. Use the CadQuery dependency environment specified in the [CAD handoff](../README.md). Stage and expose in the order below. Every camera runs separately on two CPU threads with denoising. The hero uses 24 samples. The other views use 12.

```bash
export PYTHONPATH=/tmp/dyson_satcad/vendor
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
plate_dir=design/swarm/satellite/cad/plates
design/.venv-dyson/bin/python -B "$plate_dir/release.py"
```

The manifest records the source STEP hash, counts and PNG hashes. The source scripts read current CAD geometry, shared dimensions and the frozen component register. Changes to a stock section, part position or cassette pitch require staging and rendering again.
