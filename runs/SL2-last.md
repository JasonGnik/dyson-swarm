**Solar System is now the default view.** The worker integrates mutual gravity between the Sun and all eight planets, with engine thrust applied only to the Sun. At high warp, a labeled hybrid advances the planets on Sun-relative ellipses while the system’s centre of mass travels toward the destination. The camera can follow the system or stay in the launch frame. [Simulation guide](/workspace/dyson-swarm/design/sim/live/README.md) · [JPL orbital elements](https://ssd.jpl.nasa.gov/planets/approx_pos.html)

The swarm now shows **3,072 collectors on 48 orbital planes** around the whole Sun. The north-pole mirror thruster has its own color and persistent label. Only compliant tiles appear in the public controls.

**All 18 tests passed.** The planets stayed bound for 10,000 years of mutual-gravity integration and another 50 million years in hybrid mode. Chromium exercised 5 Myr/s playback with zero console errors. Including planetary mass changes the fresh full-cap result from **1.1870 to 1.1854 ly at 10 Myr**, and gives **46.64–47.25 Myr** to Alpha Centauri with ideal braking. [Test results](/workspace/dyson-swarm/design/sim/live/TESTS.md)

The test-only overweight replay reproduced **6.825 × 10⁻¹³ m/s² at 0 N thrust**. Falling tiles still attracted the Sun after losing hover. The public readouts now distinguish engine-only Sun acceleration from system drift.

Open limits are the high-inclination swarm’s optical and thermal qualification, and long-term orbital perturbations omitted during hybrid playback.

**Screenshots:** [Solar System](/workspace/dyson-swarm/design/sim/live/screens/solar_system.png) · [Million-year warp](/workspace/dyson-swarm/design/sim/live/screens/solar_system_warp.png) · [Whole swarm](/workspace/dyson-swarm/design/sim/live/screens/swarm_full.png) · [Engine hover](/workspace/dyson-swarm/design/sim/live/screens/engine_hover.png) · [Mobile](/workspace/dyson-swarm/design/sim/live/screens/mobile.png)