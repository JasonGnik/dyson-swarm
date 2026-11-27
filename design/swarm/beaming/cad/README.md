# Power delivery at the customer meter · Round 2 CAD

**UNVERIFIED concept CAD - swarm v2 (r2)**

The selected compute rack connects directly to its solar-wing host through a four-metre wired root. BEAM’s principal separately priced product is a **100 m, 1 kV DC feeder** for a rack that needs separation. That kit weighs **355.8076 kg**. The regional RF source, dedicated optical payload and instrument receiver bays are conditional alternatives. The ordinary collector carries zero wireless transmitters. The passive engine and the two surface factories purchase zero external power. [Designer’s decision](../notes/design.md) · [Mechanical handoff](../notes/cad_spec.md) · [Versioned customer interface](../out/transmitter_spec.json)

## Drawings

Each current plate is a 1920 × 1080 PNG. The lettering connects a projected point on the model to the component guide. A scale bar applies only to its own orthographic viewport.

| Hardware | Current plates |
| --- | --- |
| Optional wired feeder | [Receiving end and full span](../../renders/beaming_feeder_hero.png) · [Exploded 2 m bay](../../renders/beaming_feeder_exploded.png) · [Cassette and cable section](../../renders/beaming_feeder_cutaway.png) |
| Regional fixed RF test | [Installed source](../../renders/beaming_transmitter_hero.png) · [Exploded source](../../renders/beaming_transmitter_exploded.png) · [Cold-side detail](../../renders/beaming_tile_cutaway.png) |
| Instrument receiver | [100-tile RF bay](../../renders/beaming_receiver_hero.png) · [Rear collection frame and coupon detail](../../renders/beaming_bay_rear.png) · [Optical tile section](../../renders/beaming_receiver_cutaway.png) · [RF tile section](../../renders/beaming_rf_section.png) · [Four mount options](../../renders/beaming_rf_mounts.png) |
| Separate optical test | [Cabinet, optics clearance, skid and nine panels](../../renders/beaming_relay_or_coronal_emitter.png) |
| Customer and engine interfaces | [Local meters, conditional RF and optical paths, GEO parcel and passive cap](../../renders/beaming_network.png) |

The legacy relay filename now opens the separate optical payload envelope. R2 procures neither the R1 station gateway nor a coronal emitter. Six superseded plates carry the suffix `_r1`, including the former [collector optical head](../../renders/beaming_transmitter_hero_r1.png) and [station relay](../../renders/beaming_relay_or_coronal_emitter_r1.png). The two superseded STEP/GLB pairs are in [round1](round1/). The continuing RF mount and section views were overwritten.

## Export register

STEP assemblies use millimetres. GLBs use metres and glTF’s Y-up axes. The installed masses are the designer’s wet or packaged allowances. The BOM retains the source rows with materials, dimensions and quantities. Its `alternatives.bays` entry records each of the five bay kits, first-fill imports, integer spares and exchanges, incoming yield, packing, hours and retired mass. [CAD BOM](exports/bom.json) · [Verification record](exports/verification.json) · [Producer’s independent checks](../out/verification.json)

| Assembly | Installed kg | STEP solids | GLB mesh batches |
| --- | ---: | ---: | ---: |
| 100 m DC feeder · [STEP](exports/feeder.step) · [GLB](exports/feeder.glb) | 355.8076 | 1,567 | 1,043 |
| Four endpoint radiators · [STEP](exports/endpoint_radiators.step) · [GLB](exports/endpoint_radiators.glb) | 48.0000 | 104 | 20 |
| Regional RF source · [STEP](exports/regional_source.step) · [GLB](exports/regional_source.glb) | 77.0000 | 87 | 29 |
| Dedicated optical payload · [STEP](exports/optical_payload.step) · [GLB](exports/optical_payload.glb) | 706.0000 | 125 | 45 |
| Complete RF space bay · [STEP](exports/rf_bay.step) · [GLB](exports/rf_bay.glb) | 555.6140 | 302 | 473 |
| Bare collection frame · [STEP](exports/bay_backbone.step) · [GLB](exports/bay_backbone.glb) | 206.8140 | 202 | 173 |
| Optional independent flight kit · [STEP](exports/independent_bay_kit.step) · [GLB](exports/independent_bay_kit.glb) | 114.0000 | 65 | 15 |
| Optical space tile · [STEP](exports/optical_space.step) · [GLB](exports/optical_space.glb) | 5.5680 | 70 | 98 |
| RF space tile · [STEP](exports/rf_space.step) · [GLB](exports/rf_space.glb) | 3.4880 | 58 | 90 |
| Mercury RF tile · [STEP](exports/rf_mercury.step) · [GLB](exports/rf_mercury.glb) | 14.8480 | 39 | 91 |
| Lunar RF tile · [STEP](exports/rf_moon.step) · [GLB](exports/rf_moon.glb) | 13.8980 | 38 | 90 |
| Earth RF tile · [STEP](exports/rf_earth.step) · [GLB](exports/rf_earth.glb) | 35.3980 | 39 | 91 |
| Nested optical submodule · [STEP](exports/optical_submodule.step) · [GLB](exports/optical_submodule.glb) | 0.1400 | 204 | 203 |
| Nested RF card · [STEP](exports/rf_receive_card.step) · [GLB](exports/rf_receive_card.glb) | 0.0400 | 51 | 20 |

A single RF space bay includes the backbone and 100 RF space tiles. Each tile already includes its face cards. The optical submodule and RF card files expose their internal mass allocations. The independent bay kit and endpoint radiators are separate additions. These nested or alternative inventories must be counted at the level purchased.

## Interfaces and unresolved clearances

- **Feeder.** The 100 m dimension runs between truss stations. Two metres separate adjacent stations. Fifty bays use 150 chords, 150 diagonals, 153 transverse ties, 153 pinned nodes and 102 pole standoffs. The span drawing ghosts a 3 × 2 m patch at each owner interface. The CAD includes the equipment beyond the reference planes. The source box opens both poles. Red identifies the positive jacket and teal the return.
- **Power and heat.** The published 322 kW case is a comparison operating point. At 322 A it loses 7.258 kW in the conductors, 62.21 W at the joints and 6.294 kW in the user converter, leaving 308.386 kW at the meter. The 207.412 kW R2 source case delivers 200.288 kW on this feeder. The selected four-metre host has a separate budget. The two cold plates each fit four 6.5 kg cassettes. The 100 m kit assumes host heat rejection. Separate 12 kg, 4 m² panels add 24, 36 or 48 kg according to load. The four-panel export applies at 322 kW. Each panel includes two 0.30 mm skins, internal ribs, headers, heat pipes and mounting allowances.
- **Structural and insulation limits.** The 300 mm slide exceeds the modeled 276 mm free expansion by 24 mm before installation tolerances. The tube walls and 120 mm² metal cross section are sized inputs. The 19-wire section is an illustrative lay with that total area inside the 17 mm jacket. Braiding, bend allowances, termination routing, host attachments, pressure drops, fatigue, insulation and joint dynamics need qualification.
- **Regional source.** The stationary 77 kg package models a 2 m broad face, fixed bracket, protected equipment, heat pipes and two radiator panels. Its 2.5 kW bus supplies a 1 kW launch test and 1.5 kW of waste heat. The assumed radiator screen gives 1.865 kW. The three plan outlines illustrate equal emitting material across different spans. Mesh finish and package geometry are mechanical representations of external envelopes.
- **Optical cost floor.** The 706 kg estimate includes the 250 kg industrial cabinet, the optical service volume and nine one-sided radiator modules. The cabinet supplier gives 430 × 808 × 900 mm at 10 kW. The CAD uses those outer dimensions. All remaining flight packaging, support, spectral match and thermal performance are unqualified. [IPG cabinet datasheet](https://cdn.ipgphotonics.com/4be8a158-00db-4fa5-ae1a-b01f00ee3212/IPG_YLS-U-ECO_DS_EN_LTR.pdf)
- **Bay and tile detail.** The 10 × 10 m RF bay uses 100 cartridge envelopes for field-scale CAD. The separate tile STEP files retain the boards, rear skin, coupons, louver or terrain kit. The common backbone weighs 206.814 kg. Ten row circuits and the 48 V trunk have a modeled 19.53 W loss at 1 kW. Independent bays need their own collection outlet. The 40 m and 100 m fields are dimensioned plan insets, with 16 and 100 attached bays respectively.
- **Wafer stack.** An optical submodule has 100 patches with 2 µm InGaAs on 100 µm GaAs, a 0.4 mm silica cover and 0.3 mm composite carrier. The CAD assigns the rounding remainder to the edge bond to close the 140 g parent allocation. The populated RF stack is **1.195 mm** against the **0.6 mm** parent card allowance. The two exports preserve the discrepancy for package fit review. Thin layers in the section images carry a 20× thickness annotation. Production copies use nominal thicknesses.
- **Customer scope.** Field supports, warm receiver IV curves, controls, flight survival and continuous delivery remain unqualified. The GEO quantity prices a terrestrial receiving parcel. No orbital source or external propulsion supply is included.

## Regeneration

Run from `design/swarm`. Build inputs include the three R2 producer JSONs, parameters, handoff notes and the producer’s network diagram. The builder reads their revision and hashes, rebuilds the assemblies and stages inspection meshes. The render wrapper acquires the shared lock separately for every Blender 4.2.3 pass. Cycles uses CPU, four threads, 64 adaptive samples and OpenImageDenoise.

```bash
set -eu
py=/workspace/dyson-swarm/design/.venv-dyson/bin/python
work=$(mktemp -d /tmp/cad-beam-r2.XXXXXX)
export OPENBLAS_NUM_THREADS=1
"$py" -B beaming/cad/build.py "$work"
bash beaming/cad/render.sh "$work" feeder_hero feeder_span feeder_start feeder_exploded \
  feeder_cutaway cable_detail end_rads transmitter_hero transmitter_exploded tile_cutaway \
  receiver_hero bay_rear coupon_detail receiver_cutaway card_optical rf_section card_rf \
  rf_mounts relay_or_coronal_emitter
"$py" -B beaming/cad/compose.py "$work"
"$py" -B beaming/cad/verify.py
```

[Mechanical geometry](r2_hardware.py) extends the [R1 tile and component builders](assemblies.py) and [assembly exporter](geometry.py). [Build](build.py) reopens every STEP, checks that each solid is valid, and matches its bounds to an original component within 0.015 mm. [Verification](verify.py) checks GLB metadata and extents, unit balances, counts and allowance boundaries. [Rendering](render.py) supplies the clean passes and projected anchors. [Composition](compose.py) adds the source-driven callouts and checks the source fingerprints again.
