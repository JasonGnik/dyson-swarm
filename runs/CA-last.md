**Run A is complete.** The [design report](/workspace/dyson-swarm/design/engine/caplan/DESIGN.md) recommends testing whether beamed power can produce a measurable, permanent push on the Sun before scaling up helium fusion.

| Rung | Time to move 4.37 ly and brake | Readiness |
|---|---:|---|
| v5 photon mirror | 46.6–47.2 Myr | CONDITIONAL |
| Laser-powered polar outflow | 7.34 Myr | BREAKTHROUGH-NEEDED |
| Caplan helium engine | 1.19 Myr ideal reference | BREAKTHROUGH-NEEDED |

The **1.19 Myr** result reproduces. Including the drawn station’s weight raises the full-feed projection to **1.65 Myr**. Restricting the banks to the selected **5° polar region** gives **12.68 Myr**. The ideal helium trajectory also exceeds the project’s Neptune eccentricity limit by more than eightfold.

**The drawn fusion bank earns zero flight thrust.** Its fins can transport about **1.26 MW** per reactor within the allowed temperature drop, against **750 GW** required. Independently, the modeled steady burn needs **8.04 million kg of helium** per train, while the return jet can support only **4.41 million kg** including hardware.

**Verification passed.** The connected 6 km bank contains **13,596 parts from 208 solid masters**. All 15,896 registered mates met the 0.5 mm tolerance. CAD mass closed within 3%, all **17 Run A checks** passed, and all **15 physics tests** passed. [Gate results](/workspace/dyson-swarm/design/engine/caplan/exports/gate_A.json) · [Station STEP](/workspace/dyson-swarm/design/engine/caplan/exports/caplan_station.step) · [Overall GLB](/workspace/dyson-swarm/design/engine/caplan/exports/caplan_overall.glb) · [Module GLB](/workspace/dyson-swarm/design/engine/caplan/exports/caplan_modules.glb)

**Run B** should load one [mission profile](/workspace/dyson-swarm/design/engine/caplan/exports/sim_params.json) at a time, apply its signed thrust once to the Sun, and dispatch lift and station-service beams from the [swarm requirements](/workspace/dyson-swarm/design/engine/caplan/exports/swarm_requirements.json). The handoff covers scene scales, exploded poses and physical-admission flags. [Run B instructions](/workspace/dyson-swarm/design/engine/caplan/analysis/README.md)