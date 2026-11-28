**Run C closes conditionally. The fastest trip under the adopted planetary and comet limits is 91.60 million years** to move 4.37 light-years and brake. The schedule uses 90% thrust for the first 5 million years, reaches 28.75 m/s, and switches poles at 46.05 million years. The unconstrained Run A reference remains **1.19 million years**. [Design report](/workspace/dyson-swarm/design/engine/caplan/DESIGN.md)

**Gate C passed 26 of 26 checks. All 22 regression tests passed.** The regenerated STEP and compressed glTF files meet their size limits. All six checked bores are clear, and the reopened assembly has no disconnected components. [Gate C](/workspace/dyson-swarm/design/engine/caplan/exports/gate_C.json)

| Key result | Run C |
|---|---:|
| Fusion output per reactor | 37.24 GW from deuterium and helium-3 |
| Heat rejection per train | 47.42 GW capacity for 42.45 GW load |
| Loaded train mass | 12.44 million kg against a 22.63-million-kg support ceiling |
| Guided solar-feed capture | 64.2% required |
| Cruise thrust / swarm beam power | 3.98 × 10¹⁶ N / 1.095 × 10²⁴ W |
| Solar mass removed | 0.0480% over the trip |

Two design choices determine the result. **Planetary orbit trim is required** because solar mass loss changes precession over the long trip. With trim, Neptune’s peak eccentricity change is 0.0000252 against the 0.007 operating limit. **Gentler departure is also required** by the startup comet screen. The full working history produced 1.39–1.45 times the unforced direct-passage rate, below the adopted twofold limit. [Planet results](/workspace/dyson-swarm/design/engine/caplan/exports/planetary_screen.json) · [Comet results](/workspace/dyson-swarm/design/engine/caplan/exports/working_cloud_flux_2e-14_14_2000.json)

The largest outstanding assumptions are sustained direct-conversion fusion, long-lived lithium cooling, guided feed, orbital trim, and access to **about 43% of Jupiter’s modeled deuterium inventory**. The gate also assumes a ±1% annual broadband Earth-irradiance envelope. Neutron dose, stellar activity and real-cloud hazards remain open, so 91.60 Myr is a screened design result, not a demonstrated biosphere-safe minimum. [Assumption register](/workspace/dyson-swarm/design/engine/caplan/analysis/future_assumptions.json)

**Next run:** render the revised bank and converter cutaway, load the new GLBs in `web/caplan`, and integrate `profiles.future` into the live sim using its signed acceleration, changing mass and two supported poles. [Sim profile](/workspace/dyson-swarm/design/engine/caplan/exports/sim_params.json) · [Integration notes](/workspace/dyson-swarm/design/engine/caplan/analysis/README.md)