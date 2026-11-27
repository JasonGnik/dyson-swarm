# CAD1 review · 27 November 2026

The station STEP is usable again. I traced the fault to 36 liner parts, rebuilt their surfaces, and reopened every solid in the delivered file. The antenna’s drawn receiver and radiator now have the active areas required by its power and heat ledgers. I rebuilt the shade as a 600 mm film with three instrumented control tabs. Its ideal mass and count reconcile, but putting those flyers into the published reference cloud would cause substantial overlap. All seven plates have fresh two-thread Cycles passes and reviewed callouts.

## CONFIRMED

| Delivered assembly | Reopened STEP solids passing BRepCheck | Reopened GLB mesh groups | Triangles in each of GLB and STL |
|---|---:|---:|---:|
| [Antenna](../cad/v4/exports/antenna_v4.step) | 2,661 / 2,661 | 361 | 604,608 |
| [Shade flyer](../cad/v4/exports/shade_flyer_v4.step) | 94 / 94 | 37 | 21,216 |
| [Future station](../cad/v4/exports/station4_v4.step) | 626 / 626 | 264 | 489,430 |

- **Release checks.** The validator read the files from disk. Each STEP assembly passed as a whole and each solid had positive volume. GLB and STL had finite vertices, equal triangle counts and matching three-axis extents after the metre/millimetre and axis conversions. STEP contains principal hardware, while the meshes also include repeated fine detail. The tests establish file and solid integrity. They do not establish collision clearance or a printable union. [Verification script](../cad/v4/cad1_verify.py)
- **Antenna geometry.** The conductor centres are 20 km apart. Two 3 km contact radii, 24 spokes per end and four heads per spoke give 192 heads. Reopened Mo ribbon faces total 278,999.367 m² for both ends. The 27,019,095.86 kg article mass is the engine allocation, including one duty-weighted year of xenon. The CAD chord solids represent tube outside diameters. [Engine ledger](../engine/alfven_antenna/out/results.json) · [Antenna BOM](../cad/v4/exports/antenna_v4.bom.json)
- **Antenna energy and heat.** At 100 A RMS, the wire dissipates 18.325 kW. Contact loss, wave power, converter loss and auxiliary loads bring the bus to 53.094 kW. With 30% assumed receiver efficiency, the incident requirement is 176.979 kW. Subtracting local waves, hot-wire dissipation and energy carried into the off-window leaves 151.435 kW on the cold loop. A 300 K face at emissivity 0.90 with 50 W/m² parasitic load rejects 363.37 W/m² net, requiring 416.751 m². The projected active receiver requires 16.089 m² at 11 kW/m². Cell temperature and array-level efficiency are assumptions. [Power and thermal model](../engine/alfven_antenna/model.py) · [Yin et al., laser-cell experiment](https://www.jos.ac.cn/article/id/8d621e49-a5f2-488c-b659-cbdc8c7f12a7)
- **Orbit and supply.** At six solar radii, the circular period is 40.858 h. An 82° inclination gives an 8° closest approach to the pole. Integrating orbital phase inside the southern 30° boundary gives 16.1166% duty and a 28.52 kW orbit-mean incident request. The optical interface supplies 0 W firm. The published favorable single-pass case estimates 0.070 W outward at the base. Both the antenna and future station carry 0 N credited mission thrust. [Antenna interface](../engine/alfven_antenna/out/engine_interface.json) · [Research ledger](../engine/alfven_antenna/out/results.json)
- **Shade sizing.** Solving `1.19445481 × (1 − b) + 0.03210461 = 1` gives **18.96760%** disk blocking. Scaling the reference area by this fraction divided by 0.018 yields **4.9526513 × 10¹³ m²**. At 4.2 g/m² the allowance is **2.0801135 × 10¹¹ kg**. A 0.6 m disk contributes 0.28274334 m² and 1.187522 g, giving **175,164,207,073,956 flyers** after rounding up. Outboard tabs earn zero screen-area credit. [Mirror and shade ledger](../calcs/out/01_mirrors.json) · [Angel, optical design and reference flyer](https://doi.org/10.1073/pnas.0608163103)
- **Station fault boundary.** The full balanced formation budget sums to 2.714920 × 10¹⁸ kg. The model specifies ten active opposed pairs, two spare returns, 20% reserve return kinetic power and a 1 ms effective local paired trip. Its one-hour outage gives 240.17 km inward drift and 44.10 days of idealized trim to cancel the acquired speed. The picture shows one representative local layout. [Station model and fault case](../engine/station/out/station_mass_budget.json)

## CHANGED

All filenames below pair the archived plate with its replacement.

| Plate | Before | After | Engineering change |
|---|---|---|---|
| A1 · Antenna assembly | [Old](baseline/v4_renders_before/antenna_hero.png) | [New](../cad/v4/renders/antenna_hero.png) | Clocked spokes by half a pitch to remove the collinear spine/spoke run. Added split ceramic sliding guides, saddle straps, keeper studs and a true-scale guide inset. Contact rims are field boundaries. |
| A2 · Electrode hardware | [Old](baseline/v4_renders_before/antenna_detail.png) | [New](../cad/v4/renders/antenna_detail.png) | Corrected the active tile pitch. Added the receiver monitoring loom, insulating cleats and contactor feedthroughs. The local Mo cutaway states its thickness enlargement. |
| A3 · Orbit | [Old](baseline/v4_renders_before/antenna_orbit.png) | [New](../cad/v4/renders/antenna_orbit.png) | Replaced mixed face-on and edge-on traces with one projected inclined orbit. The highlighted arc is computed from latitude. The side feed and approach are illustrative, and the published supply is explicit. |
| A4 · Shade flyer | [Old](baseline/v4_renders_before/shade_flyer.png) | [New](../cad/v4/renders/shade_flyer.png) | Replaced the central box, radial harnesses, cylindrical hinges and decorative optical rings with a fixed tab, distributed sensors and PV, perimeter traces and a bonded honeycomb. The exported film is 1.4 µm thick. The relief enlargement applies only to the plate. |
| A5 · Shade cloud | [Old](baseline/v4_renders_before/shade_cloud.png) | [New](../cad/v4/renders/shade_cloud.png) | Replaced the shaded wedge with a dimensioned centre distance and an elongated reference cloud. The plate gives separate enlargement factors for depth, transverse size, Earth and icons, plus a quantitative overlap test. |
| A6 · Future station | [Old](baseline/v4_renders_before/station_future.png) | [New](../cad/v4/renders/station_future.png) | Rebuilt the liners, gave the bore continuity through feed bends, moved spare service skids over the return cartridges, and anchored leaders to camera-visible, named components. |
| A7 · Channels and coolant joint | [Old](baseline/v4_renders_before/station_future_jets.png) | [New](../cad/v4/renders/station_future_jets.png) | Identifies both spare feeds and a real winding. A section of the same platform CAD shows the 10 m connection, hollow fittings, flanges, tie studs and bellows envelope at metre scale. |

**Antenna area iteration.** The old display had 409.920 m² of radiator and 15.141 m² of receiver after tile gaps. Its STEP retained only 15 of the 45 radiator tiles and omitted all 25 active receiver tiles. Adding gaps outside the active rectangles brought the measured STEP faces to 416.751 and 16.089 m². The full model also includes insulated feeders and 39 representative guide stations. Lug dimensions, thermal travel, conductor sag and support spacing are illustrative. [Antenna geometry](../cad/v4/antenna_detail.py)

**Shade iteration.** The old 1.2 mm visual carrier went into the exports. The replacement distinguishes the physical 1.4 µm film, 3.6 µm added web and 100 µm tab envelope from the image’s ×40 relief. Forty-eight mirror-bank envelopes cover 2.000% of the disk, down from 2.674%. The carrier outlines occupy 3.333% before the root overlap, including room for PV and tracker windows. These larger outboard surfaces also enter the outstanding radiation-pressure budget. The revised mass ledger reserves approximately 0.400 g for the film and leaves 0.788 g for everything else. That remainder is an allowance. [Flyer geometry](../cad/v4/shade_detail.py) · [Flyer BOM](../cad/v4/exports/shade_flyer_v4.bom.json) · [Angel, Fig. 4](https://doi.org/10.1073/pnas.0608163103)

The first redesigned web used 350 µm lands and a 1.2 mm rim. I narrowed the assumed lands to 90 µm and the rim to 0.40 mm. Summing the web rectangles, full annulus and six root patches now bounds their in-disk area at **0.844%**. That calculation double-counts intersections and the portions of the root patches outside the disk. The web width in the reviewed drawing is ×16 so the lands remain legible. Optical reflectivity, stiffness and manufacturing yield require measurements. [Footprint check](../cad/v4/cad1_verify.py)

**Station iteration.** Default ShapeFix still left 16 of the 36 failing parts invalid. Each replacement petal or guide liner uses six planar facets across its angular span and ruled side faces. A stand-alone sector test passed before I rebuilt the entire station. The corrected ducts use swept annuli through the bends. The 10 m joint now has an assumed 2.4 m bore and 3.2 m tube OD in place of the 14 m solid connector. The folds are envelopes around a continuous tube. Pressure compliance, gasket sealing and flow capacity remain unverified. [Liner diagnosis](../cad/v4/cad1_liner_diagnosis.py) · [Station build](../cad/v4/station4_build.py) · [Station geometry](../cad/v4/station4_detail.py) · [Station BOM](../cad/v4/exports/station4_v4.bom.json)

**Plate review.** I opened all seven delivered PNGs, the clean passes and the baseline plates. The full-platform camera could not resolve the coolant link, so I added a cropped view from the same station model. The first composed flyer showed poor web contrast. The second pass made the web visible at its stated enlargement and added the antenna guide inset. The final composition moved the S01 feed label clear of its cartridge and routed returning leaders from the feature-facing edge of the text. Each plate is 1920 × 1080. Cycles used two CPU threads, 14 or 20 samples and OpenImageDenoise. [Hardware compositor](../cad/v4/antenna_plates.py) · [Context and station compositor](../cad/v4/a_plates_extra.py) · [Visible-point anchors](../cad/v4/v4_anchor.py)

## ERRORS FOUND

1. The original 570-solid station had **36 invalid solids and 52 failing faces**. Four intake petals each had one bad face. Sixteen guide liners each had one and sixteen had two. A reproduction using the original rotated revolutions localized the failures to 4 conical, 32 cylindrical and 16 planar faces. Standalone checks of the edges found zero invalid edges. The README’s attribution to edge-parameter flags was insufficient to diagnose the failure. The rebuilt station passes directly after a fresh STEP read. [Reproducible geometry diagnosis](../cad/v4/cad1_liner_diagnosis.py)
2. The old antenna orbit picture implied power from a cap sector. The published architecture has no stellar transmitter. The old cold-deck drawing also treated the outside rectangles of spaced tile arrays as active area. Both affected how a reader could interpret feasibility. [Interface ledger](../engine/alfven_antenna/out/engine_interface.json)
3. The old station joint label selected blue platform equipment and the winding label selected a blue enclosure. The new compositor uses Blender first-hit rays against the complete drawn assembly, preserving part identity in front of other hardware. The 10 m joint gets a separate trimmed view. [Hardware renderer](../cad/v4/antenna_blender.py)
4. The shade ledger scales Angel’s 4.7 × 10¹² m² reference. The paper distinguishes that area estimate from the higher-mass dispersed cloud after overlap and off-axis losses. The old plate’s cloud envelope could suggest those effects had already been handled at Case S density. [Angel, reference area and distributed cloud](https://doi.org/10.1073/pnas.0608163103)

## OPEN

**Cloud geometry is the largest shade uncertainty found here.** As a sensitivity, put all Case S disk area uniformly into the reference 6,200 × 7,200 km ellipse. The ratio of summed to projected area is 1.413. For parallel rays, opaque footprints and independent random placement, the union-to-sum ratio is `(1 − exp(−τ))/τ`. This gives **46.45% overlap loss**. It is a projected-area diagnostic. Finite solar size, the depth distribution, partial transmission, correlated trajectories and the location of the penumbra on Earth determine the actual flux. A broader cloud reduces overlap while sending more shadow off Earth. No revised fleet count is justified yet. [Sensitivity calculation](../cad/v4/cad1_shade_checks.py) · [Angel, reference cloud](https://doi.org/10.1073/pnas.0608163103)

**Equilibrium and control.** I kept 1.85 Gm as the ledger reference and solved a separate circular, collinear Sun–Earth force balance. The calculation applies the ledger’s direct gain to the unshadowed inverse-square irradiance and uses a radiation force per unit area of `2 R_eff F/c`. At 1.85 Gm it requires **4.016% effective reflectivity** under Case S. Holding the assumed coefficient at 4.5% instead gives **1.903 Gm**. The same solver gives 1.824 Gm under bare sunlight, compared with Angel’s rounded 1.85 Gm reference. The required coefficient lies inside Angel’s proposed 3.5–5.5% range. Packaging reflectivity, illumination inside the cloud, cap IR momentum, disturbances, saturation and closed-loop control remain unverified. The Moon is omitted. [Static solver](../cad/v4/cad1_shade_checks.py) · [Angel](https://doi.org/10.1073/pnas.0608163103) · [JPL DE440 parameters](https://ssd.jpl.nasa.gov/astro_par.html)

**Hardware qualification.** A flyer prototype must close the 0.788 g residual, survive stacking and release, and demonstrate broadband deflection and six-axis control with its tab electronics powered. Antenna shielding, moving electrical isolation, thermal view factors, guide loads, and plasma coupling need tests. The station still lacks measured post-trip impulse, a viable one-hour recovery and a demonstrated loaded coolant joint. Intersecting CAD service envelopes, fastener holes, seals, and complete electrical/plumbing interfaces need manufacturing development. The geometric verifier does not test those properties. [Antenna research report](../engine/alfven_antenna/REPORT.md) · [Station research report](../engine/station/REPORT.md)

**Regeneration and handoff.** From `design/cad/v4`, use the commands below. The scoped release BOMs use the `.bom.json` suffix. The pre-review `*_bom.json` files, README export table and overview sheet describe the earlier snapshot.

```bash
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
py=../../.venv-dyson/bin/python
blender=/opt/blender-dl/blender-4.2.3-linux-x64/blender
"$py" antenna_detail.py
"$py" shade_detail.py
"$py" shade_context_detail.py
"$py" station4_build.py
"$blender" -b --factory-startup -t 2 --python-exit-code 1 -P antenna_blender.py
"$blender" -b --factory-startup -t 2 --python-exit-code 1 -P shade_blender.py
"$py" antenna_plates.py
"$py" a_plates_extra.py
"$py" cad1_liner_diagnosis.py
"$py" cad1_verify.py
```

## SOURCES

- Angel’s primary study supplies the reference optical design, effective reflectivity, screen/ear dimensions and cloud geometry. These are proposed design parameters. [Angel, PNAS (2006)](https://doi.org/10.1073/pnas.0608163103)
- Sánchez and McInnes model how the equilibrium and Earth illumination depend on screen location, radiation pressure and shadow geometry. Their comparison supports keeping those dependencies explicit in this review. [Sánchez and McInnes, PLOS ONE (2015)](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0136648)
- JPL provides Earth’s gravitational parameter for the independent equilibrium calculation. [JPL Solar System Dynamics](https://ssd.jpl.nasa.gov/astro_par.html)
- The antenna receiver and shield have component-scale precedents. The space environments and component sizes in the ledger require separate qualification. [Yin et al., 1064 nm InGaAsP converters](https://www.jos.ac.cn/article/id/8d621e49-a5f2-488c-b659-cbdc8c7f12a7) · [NASA, Parker shield construction](https://www.nasa.gov/centers-and-facilities/goddard/cutting-edge-heat-shield-installed-on-nasas-parker-solar-probe/)
