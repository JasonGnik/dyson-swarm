# Jason King’s solar outflow engine

In Run D, laser light lifts solar gas from one pole. The gas leaves at **900 km/s** and pushes the Sun in the opposite direction. The engine switches poles halfway through the journey. With active control of the planets, the model travels **4.37 light-years in 1.190 million years** and finishes at rest. The fresh mirror cap takes 46.64 million years for the same distance. Both clocks start after construction. The Run D trajectory follows the solar axis. [Engineering design](DESIGN.md)

![Swarm beams converge on a solar pole beneath a plume of escaping gas](renders/outflow_engine.png)

## Open the exhibits

From the repository root, run the command below. The hardware viewer and simulator load entirely from the local server.

```sh
python3 -m http.server 8175 --bind 127.0.0.1
```

- **Inspect the hardware.** Choose a scene, hover over a part or click to keep its label, then use **Explode** to open the assembly. The inspector reads the identity, subsystem, material, dry mass, function and readiness from the CAD. The three Run D articles use illustrative inspection offsets. The optional historical fusion modules use their exported exploded poses. [Hardware viewer](http://127.0.0.1:8175/web/caplan/) · [Viewer screenshot](renders/viewer.png)
- **Fly the design.** The Solar System opens with v2 active. Choose **Inspect solar pole** to see the plume and beam paths. Open **Planet control forces**, advance the mission clock or switch to v1 in the engine ladder. At high warp, the simulator assumes ideal orbital tracking. [Live simulator](http://127.0.0.1:8175/web/sim/) · [Physics and controls](../../sim/live/README.md) · [Test record](../../sim/live/TESTS.md)

## The hardware

![Segmented optical head and polar relay pointing assembly](renders/station_or_receiver.png)

![Underside of an optical trim receiver with Jupiter behind it](renders/planet_control.png)

![Ice-fed comet shepherd head with exposed radiator blades](renders/comet_shepherd.png)

## The ladder

![Mirror cap and laser outflow travel times, with Caplan fusion as an optional branch](renders/ladder.png)

Run D passes 26 conditional engineering checks. Solar plasma and biosphere dose, planetary force transfer, actual comet coverage, and stellar and climate response remain open. Flight admission depends on those measurements. [Run D gate](exports/gate_D.json)

## Reproduce the plates

The Cycles renderer uses eight CPU threads, eight samples and one process per image. The standalone active CAD exchange supplies all three physical articles. The Sun, plasma, light paths, comparison cap and host bodies are illustrations. The plate setter uses the exhibit’s typography and layout. From the repository root, with Blender 4.2 LTS on the path, run the following commands.

```sh
c=design/engine/caplan
node "$c/render/decode.cjs" active_control
for plate in outflow_engine station_or_receiver planet_control comet_shepherd ladder
do
  blender -b -t 8 --python-exit-code 1 -P "$c/render/plates.py" -- "$plate" || break
  design/.venv-dyson/bin/python -B "$c/render/letterpress.py" "$plate" || break
done
```

This workstation’s official Blender 4.2.3 LTS installation and intermediate positives reside in the Caplan scratch directory. The local launcher is `python3 -B design/engine/caplan/.work/runtime.py`; it accepts the Blender arguments above. [Rendering source](render/plates.py)
