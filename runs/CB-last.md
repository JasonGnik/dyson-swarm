Run D is now the default in the [live simulator](http://127.0.0.1:8175/web/sim/). It travels **4.37 light-years in 1.190 Myr**, including braking, versus **46.637 Myr** for the fresh mirror cap. That gives v2 **39.19× the average travel speed**. The route follows the solar axis, with Alpha Centauri shown as a separate bearing.

The [hardware viewer](http://127.0.0.1:8175/web/caplan/) is running locally. Its 3.24 MB package includes selectable CAD parts, hover labels and exploded views for the polar relay, planet-control receiver and comet shepherd.

**All 23 tests passed.** Chromium reported zero errors. With active control, Neptune’s peak eccentricity-vector change was **3.22 × 10⁻⁷**, below the **0.007** limit. With control disabled, it reached **0.00848**. Modeled Earth irradiance stayed within **±0.202%**. [Test record](/workspace/dyson-swarm/design/sim/live/TESTS.md)

- **Renders** — [Five 1920×1080 museum plates](/workspace/dyson-swarm/design/engine/caplan/README.md) · [Viewer screenshot](/workspace/dyson-swarm/design/engine/caplan/renders/viewer.png)
- **Simulator screenshots** — [Moving system](/workspace/dyson-swarm/design/sim/live/screens/v2_solar_system.png) · [0.600 Myr braking leg](/workspace/dyson-swarm/design/sim/live/screens/v2_warp.png) · [Solar plume](/workspace/dyson-swarm/design/sim/live/screens/v2_sun_plume.png) · [Mirror cap](/workspace/dyson-swarm/design/sim/live/screens/ladder_v1.png)

High warp assumes ideal orbital tracking. Physical force transfer, solar exposure, comet coverage and climate response remain open. During setup, Blender created two prohibited scratch directories. I removed both and verified the final directory names and file sizes.