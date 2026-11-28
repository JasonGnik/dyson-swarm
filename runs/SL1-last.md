[Open the live simulation locally](http://127.0.0.1:8175/web/sim/) · [Run guide and model assumptions](/workspace/dyson-swarm/design/sim/live/README.md)

The browser integrates **3,072 individual collectors and 2,212 mirror tiles across 64 rings**. To see the design fail, open **Mirror cap**, select **Aged**, then **As drawn**. The 2,077 kg rim tile loses hover immediately and falls from 0.688 to **0.64390 AU in 20 simulated days**. In the compliant trial, every tile stays within **3.1 m** of its release radius over 60 days.

A worker computes gravity, radiation pressure and the Sun’s recoil with an adaptive-substep leapfrog integrator. The supported cap produces **4.484 × 10¹⁷ N fresh** and **4.372 × 10¹⁷ N aged**. The separate secular clock reproduces **1.187 ly after 10 Myr** and **46.61–47.21 Myr** for the ideal braked journey.

**All 11 tests passed**, including REBOUND/REBOUNDx comparisons and headless Chromium interaction tests. Chromium reported zero console errors. Desktop median frame intervals were 16.7 ms at 1× and 66.7 ms at five days/s on software WebGL. [Full test results](/workspace/dyson-swarm/design/sim/live/TESTS.md)

The main physical limits are idealized trim, fixed optical coefficients during collapse, and omitted planetary gravity. Earth is an orbit marker. Nothing was deployed publicly.

**Screenshots:** [Overview](/workspace/dyson-swarm/design/sim/live/screens/overview.png) · [Hover](/workspace/dyson-swarm/design/sim/live/screens/engine_hover.png) · [Failure](/workspace/dyson-swarm/design/sim/live/screens/engine_fail.png) · [Stellar drift](/workspace/dyson-swarm/design/sim/live/screens/drift.png) · [Mobile](/workspace/dyson-swarm/design/sim/live/screens/mobile.png)