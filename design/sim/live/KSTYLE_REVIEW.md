# Dyson Swarm+ visual review

Compared the local Clock build and the live exhibit side by side at desktop size, then inspected the model crops and phone views separately. The two Clock plates that most influenced the result were the Earth hero, with one dominant body against a quiet sky, and the Dyson illustration, with its warm surface and fine collector tracks. [Clock home](screens/kclock_ref_home.png) · [Clock Dyson](screens/kclock_ref_dyson.png) · [Reference study](STYLE_KARDASHEV.md)

| Check | First pass | Final | What the captures show |
|---|---|---|---|
| Family resemblance | Pass | Pass | A nearly black violet sky surrounds a layered amber Sun. Thin orbit lines carry small panels. Pale ink, cyan connections, lime controls and the local Plex Mono face repeat the Clock's instrument styling. The spacecraft and lettering have smooth edges. |
| Full-screen opening | Pass | Pass | The system reaches all four edges. A small wordmark, two actions, collapsible field notes, camera controls and Engineering leave the center free. No page title, dashboard cards or numerical readouts occupy the sky. |
| Collection and power delivery | Fail | Pass | The first two cameras initially looked too similar. Collection now approaches the four wings from the side. The next camera pulls back along the blue route to show the bend at the relay and the hot patch. |
| Gas and recoil | Fail | Pass | Initially the jet looked like another beam, and a foreground giant planet could obscure the recoil. Spaced knots and spreading streamlines mark the gas. The recoil shot rolls the camera and isolates the inner machinery so the green arrow points away from the visible jet. |
| Orbits and comets | Fail | Pass | The first pass could label Earth through the Sun. Solar-disk occlusion now hides those labels. The orbit camera frames the local pull and Earth together. The comet shot follows a two-lobed nucleus, showing the old track and the bending track with a direction arrow. |
| Inspection detail | Fail | Pass | Thin collector layers initially interfered at grazing angles. The camera depth range now follows the actual assembly bounds. The collector can open the installed wing hinge, cassette or computer tile. The helper opens on its mounting side, where the ribs and ring are visible. A label click moves in to the named part. |
| Connection during inspection | Pass | Pass | The flight scene remains visible alongside the sheet. The route changes with the inspected article. Selecting a sampled collector follows that instance, and selecting a helper on a different planet uses its local ring. |
| Technical reading | Fail | Pass | A CSS display rule originally stretched the fraction bars across the page. The final reader uses native MathML layout. The full equation, variable explanation, operating values and derivation links fit together. |
| Right panel and build sequence | Pass | Pass | Field notes explain the current mechanism and why it matters. The roadmap keeps the ordered steps visible and expands the selected stage with the corresponding scene highlight. |
| Touch layout | Fail | Pass | The first inspection sheet left too little of the connection visible behind the guide. Opening the sheet now lifts the camera framing and temporarily clears those notes. The touch replay opens the collector and returns to the same step. |
| Public reading links | Pass | Pass | The raw assumptions and test-file anchors were removed. Engineering opens the generated readings, budgets and source ledger in the app. Original papers remain clickable. |

The 1920 × 1080 overview was also sampled for six seconds on SwiftShader. Batching the small spacecraft meshes reduced the default flight pass from 168 to 95 draw calls at 23,472 triangles. Capping the flight canvas at 1.35 million backing pixels and retaining native HUD text reduced the sampled median gap between draws from 51.9 to 41.3 ms. These measurements describe this software renderer and the opening camera. The CAD inspector has its own pixel ratio and redraws on interaction.

## Evidence

- [Default full-screen view](screens/dsplus_default.png) · [Field notes and object index](screens/dsplus_right_panel.png) · [Construction roadmap](screens/dsplus_roadmap.png)
- [Collection](screens/dsplus_guide_1.png) · [Power beams](screens/dsplus_guide_2.png) · [Heated gas](screens/dsplus_guide_3.png) · [Recoil](screens/dsplus_guide_4.png) · [Planet orbits](screens/dsplus_guide_5.png) · [Comet correction](screens/dsplus_guide_6.png)
- [Collector](screens/dsplus_inspect_collector.png) · [Collector hinge detail](screens/dsplus_inspect_collector_hinge.png) · [Relay](screens/dsplus_inspect_relay.png) · [Helper](screens/dsplus_inspect_helper.png) · [Shepherd](screens/dsplus_inspect_shepherd.png)
- [Heated pole cutaway](screens/dsplus_inspect_pole.png) · [Earth globe](screens/dsplus_inspect_planet.png) · [Solar globe](screens/dsplus_inspect_sun.png) · [Engineering](screens/dsplus_engineering.png)
- [Phone views at 1920 × 1080](screens/dsplus_mobile.png) · [Native 412 × 844 guide](screens/dsplus_mobile_portrait.png) · [Clock roadmap](screens/kclock_ref_roadmap.png) · [Clock feed](screens/kclock_ref_live-feed.png)

The captures use headless desktop Chrome and an emulated touch viewport. Jason's own aesthetic review and physical phone performance remain unverified. Construction and emplacement are a proposed sequence. The model's open physics questions and supporting evidence are accessible from Engineering.
