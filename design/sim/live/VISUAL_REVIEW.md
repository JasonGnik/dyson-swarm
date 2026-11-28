# Stellar engine exhibit · visual review

## V2 · Solar pole and kilometre mirror

| Flight plate | V1 | V2 | Function | Form | Geometry | Material and light | Inspection |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Polar plume](screens/after2_sun_plume.png) | 9 | **9/10** | 2 | 2 | 2 | 2 | 1 |
| [Mirror cap](screens/after2_mirror_cap.png) | 7 | **9/10** | 1 | 2 | 2 | 2 | 2 |

The solar disk now has a warmer continuum. Dark intergranular lanes and bright active regions remain visible inside the corona. The footprint is still partly hidden where a relay crosses the disk. The oblique mirror view brings the selected tile to about 384 projected pixels in the 1920 × 1080 capture. The four pairs of steering leaves have a distinct outline, and the ten-metre repeat fades with distance. At this scale the spring attachments still require the bay photograph. [Bay attachment](../../engine/exhibit/renders/bay_closeup_photo.png)

Both screenshots use a paused, fixed-high-quality frame and the same public camera controls as V1. The changes cover the surface shaders, mirror camera and two camera thumbnails. All 24 live tests passed in 96.47 seconds, including the numerical checks and both Chromium replays. Reproduce just these two screenshots with `design/.venv-dyson/bin/python -B design/sim/live/tests/test_browser.py --capture-v2`. Jason’s appearance review is open.

## V1 · Original six views

The opening now reads as a view across the planets. Saturn’s rings cross the foreground, the gas giants cast terminators, and the Sun sits inside the planetary orbits. The clearest engineering view is the active pole, where the beam footprints and gas leaving the photosphere can be followed in the same frame.

## Inspection

I compared the original captures with the six 1920 × 1080 plates below and inspected the hardware and plume at larger scale. The overview is at launch. The active-engine close-up and travel view are at 25.8% of mission time. The local hardware clock is at its own launch epoch. The mobile sheet contains three 412 × 844 browser captures at the same responsive breakpoint. [Before plates](screens/before/) · [Review criteria](../PLAN.md#two-walk-in-exhibits)

The first review fell below the 9/10 appearance gate. Jupiter obscured the solar disk at launch. The plume core clipped to white and overwhelmed the relay beams. During the improvement iteration I moved the overview camera, lowered the jet’s optical density, introduced solar-surface luminance variation, and reduced crowding in the relay formation. I also gave the selected hardware priority for full detail, reframed the foil along the inner cap, and placed the cloud-covered Earth and the destination marker in separate parts of the travel frame.

Each column uses the plan’s 0–2 scale. For a flight plate, function covers the visible source and consequence of the motion. Geometry integrity covers the displayed frame, source geometry and scale disclosure. For a hardware plate it also uses the released CAD validation and installed-scene triangle reconciliation. Joint removal and cutaways can be inspected in the linked CAD exhibit.

| Plate | Function and load path | Form across scales | Geometry integrity | Materials and light | Inspection value | Score |
|---|---:|---:|---:|---:|---:|---:|
| [Solar system](screens/after_solar_system.png) | 2 | 2 | 2 | 2 | 1 | **9/10** |
| [Polar plume](screens/after_sun_plume.png) | 2 | 2 | 2 | 2 | 1 | **9/10** |
| [Swarm close-up](screens/after_swarm_closeup.png) | 1 | 2 | 2 | 1 | 2 | **8/10** |
| [Mirror cap](screens/after_mirror_cap.png) | 1 | 1 | 2 | 1 | 2 | **7/10** |
| [Planets traveling](screens/after_planets_traveling.png) | 2 | 2 | 2 | 2 | 1 | **9/10** |
| [Mobile](screens/after_mobile.png) | 1 | 2 | 2 | 2 | 1 | **8/10** |

**Overall self-review is 8.3/10** (50/60). Jason’s appearance sign-off is open.

- **Solar system.** The foreground rings, planetary bands and Sun give depth to the opening. The wide launch frame is better for inspecting all eight orbits together.
- **Polar plume.** The relay dishes turn toward the footprint, the narrow shafts fade towards their ends and the exhaust spreads beyond the limb. Individual dishes crossing the bright disk lose some surface detail.
- **Swarm close-up.** The deployed span, transverse leaves, central bus and corner vanes read at this distance. The backlit view favours the blanket backs. The cell stack and electrical path are clearer in the collector inspector.
- **Mirror cap.** The near foil and curving rows show thin deployed surfaces at several distances. A kilometre of reflective film still reads as a nearly flat sheet at this angle. The ten-metre bay view is needed to trace a tension path or identify a latch.
- **Planets traveling.** Earth’s clouds, atmospheric rim, enlarged receiver and separate Alpha Centauri marker remain legible. The display exaggerates their relative sizes. The worker’s track and range readouts provide the measurable travel scale.
- **Mobile.** The complete tour fits across the phone, with the inspector below the projection. The polar footprint remains recognizable. Several compressed inner-planet labels compete for space at this width.

The most consequential remaining visual issue is the mirror. A service-scale close-up reached directly from the selected foil would make its opposed folds, support cords and attachment points easier to read. Hardware frame rate on a laptop and Jason’s assessment of the six plates remain unmeasured. [Test and performance record](TESTS.md)
