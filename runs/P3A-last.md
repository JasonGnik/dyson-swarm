**Run A is complete.** The 64-ring cap, kilometre mirror tile, 10 m folded cell, edge joint and repair carriage are ready for run B. The tile has **421 distinct part definitions and 1,166,579 solid occurrences**, including 19,992 opposed half-facets.

**The carriage still needs external support.** Its four rollers seat on truss rails, keeping the load off the foil. The dry tile weighs **2,077.09 kg** against the reviewed aged ceiling of **1,329.59 kg**. Charging the full 100 kg carriage, feedstock and temporary lines leaves the four-tile service case **3,158.69 kg short**. The main diagonals also fail the reviewed buckling screen. [Budget](./design/engine/exhibit/exports/budget.md) · [Carriage calculation](./design/engine/exhibit/exports/carriage.json)

The conditional v5 replay reproduced **4.484 × 10¹⁷ N fresh** and **4.372 × 10¹⁷ N aged**, **87.9% / 80.7%** steering reserve, **5.987 × 10¹⁹ kg** stock, and **0.85–3.45%** direct-disk shading at Earth. The separate 34.25° mission rim reaches 4.37 ly in **46.61–47.21 Myr** with ideal braking. [Mission trace](./design/engine/exhibit/exports/mission_trace.json) · [Photon flow](./design/engine/exhibit/exports/photon_flow.json)

**Gate A passed all 19 exhibit checks and all six pytest cases.** The largest gap across 227 checked interfaces was **0.400 mm**. CAD dry mass and the independent cut-stock estimate agree within **0.041%**. [Gate results](./design/engine/exhibit/exports/gate_A.json)

| Scale | Compressed GLB | STEP |
|---|---|---|
| Whole cap | [0.325 MB](./design/engine/exhibit/exports/engine_cap.glb) | [7.955 MB](./design/engine/exhibit/exports/cap.step) |
| Ring patch and service poses | [0.421 MB](./design/engine/exhibit/exports/engine_ring.glb) | [Joined edge pair, 0.502 MB](./design/engine/exhibit/exports/edge_link.step) |
| Kilometre tile | [0.582 MB](./design/engine/exhibit/exports/engine_bay.glb) | [31.110 MB](./design/engine/exhibit/exports/bay.step) |
| Six detail views | [1.456 MB](./design/engine/exhibit/exports/engine_detail.glb) | Included in the tile STEP |

For **run B**, load the cap first and use the LOD anchors to enter the true-scale geometry. The README gives the scene indices, vane pivots, exploded poses and comparison shots for visual sign-off. [Run B instructions](/workspace/dyson-swarm/design/engine/exhibit/README.md) · [LOD anchors](/workspace/dyson-swarm/design/engine/exhibit/exports/lod.json)