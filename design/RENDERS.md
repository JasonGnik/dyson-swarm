# Jason King’s stellar-engine exhibit

## Visual realism V2

Select either image for the full plate. The left column preserves the labeled exhibit artwork. The right column opens the 1920 × 1080 Cycles photograph. Scores are a visual self-review. Jason’s appearance sign-off is open.

The five numbers under each photograph score **function and load path, form across scales, geometry integrity, materials and light, and inspection value**, in that order. Each earns 0–2 points. Geometry credit follows the released CAD and the way the photograph represents it. Mechanical qualification and appearance sign-off have separate records. The plan requires full marks on function and integrity as well as a total of at least nine. [Realism rubric](sim/PLAN.md#two-walk-in-exhibits)

## Collector

| Plate | Before · labeled | After · photograph | What to look for |
|---|---|---|---|
| **Installed collector** | [![Installed collector labeled plate](swarm/satellite/v2/renders/overview.png)](swarm/satellite/v2/renders/overview.png)<br>7/10 | [![Installed collector photograph](swarm/satellite/v2/renders/overview_photo.png)](swarm/satellite/v2/renders/overview_photo.png)<br>**8/10** · 2 / 1 / 2 / 2 / 1 | Four canted blankets flank the central bus. The white radiator leaves cross the array, and the cover-slip pattern resolves on the nearer wing. The protected cable is still too small to trace across the spacecraft. |
| **Wing joint** | [![Wing joint labeled plate](swarm/satellite/v2/renders/exploded_hinge.png)](swarm/satellite/v2/renders/exploded_hinge.png)<br>8/10 | [![Wing joint photograph](swarm/satellite/v2/renders/exploded_hinge_photo.png)](swarm/satellite/v2/renders/exploded_hinge_photo.png)<br>**9/10** · 2 / 2 / 2 / 2 / 1 | The tooth profile, pin, bearing and hollow journal separate along their service axes. Small retainers need the labeled view for identification. |
| **Compute cutaway** | [![Compute cutaway labeled plate](swarm/satellite/v2/renders/compute_cutaway.png)](swarm/satellite/v2/renders/compute_cutaway.png)<br>8/10 | [![Compute cutaway photograph](swarm/satellite/v2/renders/compute_cutaway_photo.png)](swarm/satellite/v2/renders/compute_cutaway_photo.png)<br>**9/10** · 2 / 1 / 2 / 2 / 2 | The withdrawn card exposes ceramic lids, copper spreaders and parallel power fingers above the white cold plate. Several card windows still overlap in projection. |

## Mirror engine

| Plate | Before · labeled | After · photograph | What to look for |
|---|---|---|---|
| **Mirror field over the Sun** | [![Mirror field over the Sun labeled plate](engine/exhibit/renders/engine_over_sun.png)](engine/exhibit/renders/engine_over_sun.png)<br>7/10 | [![Mirror field over the Sun photograph](engine/exhibit/renders/engine_over_sun_photo.png)](engine/exhibit/renders/engine_over_sun_photo.png)<br>**9/10** · 1 / 2 / 2 / 2 / 2 | A foreground tile crosses the solar limb. Open slots separate it from its neighbours, and the far-side rows curve away. The steering banks are readable. The recoil direction needs the companion diagram. |
| **Bay tension cartridge** | [![Bay tension cartridge labeled plate](engine/exhibit/renders/bay_closeup.png)](engine/exhibit/renders/bay_closeup.png)<br>8/10 | [![Bay tension cartridge photograph](engine/exhibit/renders/bay_closeup_photo.png)](engine/exhibit/renders/bay_closeup_photo.png)<br>**9/10** · 2 / 2 / 2 / 2 / 1 | Follow the load from the bonded pad through the spring and guide to the captive tie. The tight rear view reveals the coils and leaves the complete ten-metre fold outside the frame. |

## Solar outflow and control hardware

| Plate | Before · labeled | After · photograph | What to look for |
|---|---|---|---|
| **Active polar outflow** | [![Active polar outflow labeled plate](engine/caplan/renders/outflow_engine.png)](engine/caplan/renders/outflow_engine.png)<br>7/10 | [![Active polar outflow photograph](engine/caplan/renders/outflow_engine_photo.png)](engine/caplan/renders/outflow_engine_photo.png)<br>**9/10** · 2 / 2 / 2 / 2 / 1 | The nearest relay, converging paths, polar footprint and expanding exhaust share one frame. Individual distant relays are silhouettes. |
| **Polar relay** | [![Polar relay labeled plate](engine/caplan/renders/station_or_receiver.png)](engine/caplan/renders/station_or_receiver.png)<br>7/10 | [![Polar relay photograph](engine/caplan/renders/station_or_receiver_photo.png)](engine/caplan/renders/station_or_receiver_photo.png)<br>**9/10** · 2 / 2 / 2 / 2 / 1 | A reflected solar highlight crosses the figured sectors. The radial spars lead to the collar and the elevated optical head. The bearing remains underneath the dish. |
| **Planetary receiver at Jupiter** | [![Planetary receiver at Jupiter labeled plate](engine/caplan/renders/planet_control.png)](engine/caplan/renders/planet_control.png)<br>8/10 | [![Planetary receiver at Jupiter photograph](engine/caplan/renders/planet_control_photo.png)](engine/caplan/renders/planet_control_photo.png)<br>**9/10** · 2 / 2 / 2 / 2 / 1 | Jupiter’s belts give scale to the underside portrait. The radiator leaves, central winding and perimeter ribs have distinct finishes. The ballast and gravitational coupling are outside the field. |
| **Comet shepherd** | [![Comet shepherd labeled plate](engine/caplan/renders/comet_shepherd.png)](engine/caplan/renders/comet_shepherd.png)<br>7/10 | [![Comet shepherd photograph](engine/caplan/renders/comet_shepherd_photo.png)](engine/caplan/renders/comet_shepherd_photo.png)<br>**8/10** · 1 / 2 / 2 / 2 / 1 | Against the measured limb of Tempel 1, alternating radiator faces, copper traces and the central head are distinct. Even after reframing, the deployed blades obscure the anchor-to-feed path. |

## What changed at review

The first mirror proof looked like a flat grid. The final camera sits just outside the rim and sees near tiles in front of distant rows. Each displayed tile shares the released exterior mesh, including the service frame and steering banks. One row in three of the 64 modeled rings is sampled. Tiles are enlarged within their slots and solar distance is compressed to keep both scales visible. The Sun, hardware sizes, relay population and infrared beam visibility in the outflow plate also use independent display scales. Use the labeled plates for dimensions and physical quantities. [Mirror release](engine/exhibit/exports/GATE_PHASE3.md) · [Active hardware release](engine/caplan/README.md)

In the first bay proof the spring sat behind the film. The final lens looks across its attachment from the rear. The collector proof also lost the individual cassettes, and the planetary receiver’s underside fell into shadow. Raking light and a revised camera angle separate their surfaces. The compute plate uses the released card and package withdrawal offsets. The comet portrait uses Tempel 1 as distant context for the proposed shepherd during approach. [Collector service poses](swarm/satellite/v2/out/exploded_transforms.json) · [Bay inspection](engine/exhibit/exports/inspection.json)

## Light, sources and replay

Blender 4.2.3 LTS rendered each PNG in a separate eight-thread Cycles CPU process with adaptive sampling, a 24-sample ceiling and OpenImageDenoise. A 5,772 K key, faint directional fill, AgX and restrained lens glare separate metal, coated glass, paint and foil. The solar shader combines fine intergranular lanes, spot groups, limb darkening and an emissive coronal envelope. The polar plume is a three-dimensional emission field. Solar colours and radiance are graded for simultaneous viewing of the surface and hardware.

The three interactive exhibits use photographic posters, a local half-float studio environment, AgX and filtered shadows. Each retains access to labeled diagrams. The optional fusion-module inspection shows the superconducting coil assembly inside its released titanium cryostat. The four active-engine photographs follow the optical outflow branch. [Collector viewer](../web/collector/index.html) · [Mirror viewer](../web/engine/index.html) · [Outflow viewer](../web/caplan/index.html)

- Solar System Scope / INOVE supplied the solar activity, Jupiter and Milky Way maps under CC BY 4.0. The renders reuse the exhibit’s resized maps, apply a new solar colour grade and add procedural granulation and stars. [Original textures](https://www.solarsystemscope.com/textures/) · [License](https://creativecommons.org/licenses/by/4.0/) · [Local preparation](sim/live/prepare_sky.py)
- The comet context is the pre-impact Tempel 1 photograph PIA02127, credited to NASA/JPL-Caltech/UMD. The render places the grayscale image behind the CAD and adjusts its exposure. [NASA Photojournal](https://science.nasa.gov/photojournal/hit-me-with-your-best-shot/)
- The viewers use a 256 × 128 half-float conversion of Blender’s studio EXR by Greg Zaal / Poly Haven, distributed with Blender under CC0. [Poly Haven license](https://polyhaven.com/license)

From the repository root, run the full queue with the command below. Append a plate stem such as `bay_closeup` to rerender one image. A finished PNG replaces its destination after the render succeeds. The original plate scripts and their source geometry remain available for the labeled editions. [Render entry point](engine/exhibit/render/photos.sh) · [Live simulator comparison](sim/live/VISUAL_REVIEW.md)

```sh
design/engine/exhibit/render/photos.sh
```
