Built both CAD models and verified a complete regeneration with `.venv-dyson/bin/python calcs/run_all.py`. All eight CAD outputs matched the standalone runs byte for byte. Both STEP files reimported successfully, and trimesh verified 11 watertight shells for the mirror and 7 for the station.

| Model | Render | CAD files |
|---|---|---|
| Lifting mirror | [mirror_render.png](/workspace/dyson-swarm/design/cad/mirror_render.png) | [STEP](/workspace/dyson-swarm/design/cad/mirror.step) · [STL](/workspace/dyson-swarm/design/cad/mirror.stl) · [JSON](/workspace/dyson-swarm/design/cad/mirror_cad.json) |
| Caplan engine station | [engine_station_render.png](/workspace/dyson-swarm/design/cad/engine_station_render.png) | [STEP](/workspace/dyson-swarm/design/cad/engine_station.step) · [STL](/workspace/dyson-swarm/design/cad/engine_station.stl) · [JSON](/workspace/dyson-swarm/design/cad/engine_station_cad.json) |

- **Mirror.** The 1,000 m square film uses the full 6 g/m² baseline allowance, giving an estimated mass of 6,000 kg. Its equivalent thickness is 4.23 µm at the assumed film density. The CAD exaggerates the thickness to 0.30 m.
- **Station.** At 0.4 AU, the modeled waste heat requires a radiator footprint of **4.33 × 10¹⁹ m²**. Two representative panels depict **2.16 × 10⁸ m²**. Station hardware dimensions are unverified concept assumptions.

The dimensions, assumptions, and modeling limits are in [notes/cad.md](/workspace/dyson-swarm/design/notes/cad.md).