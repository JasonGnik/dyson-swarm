# Guided simulation test record

## Acceptance

**32 tests passed in 105.90 seconds on 28 November 2026.** The cold startup and hard reload at 1440 × 900, DPR 2, advanced the physics and rendered the planet chapter with zero console errors, page exceptions or failed requests. The original 24 physics, ledger and interaction tests also passed as a group. The eight additional cases cover startup and recovery. [Startup checks](tests/test_startup.py) · [Root cause and captured stacks](BUGFIX_NOTES.md)

The existing interaction replay covers the complete guide, free camera and mobile layout. The earlier desktop capture tour produced the eight images reviewed below. [Reproduction commands](README.md#reproduce-the-ledger-checks-and-images)

| Area | What the checks establish |
|---|---|
| Opening state | Scene 1 is current, Back is disabled, the engineering drawer is closed, and the public interface has no clock, slider, engine selector or mirror controls. |
| Navigation | Next and the right arrow reach all six scenes and the journey card. Back and the left arrow return through every scene. Frame checks wait for the new camera to settle and look for the expected visible hardware and force labels. |
| Operating hardware | All four released hardware models load. The scene has the local 8,920-entry star field. The exhaust has visible parcels and each of the eight planets has an inward gravity arrow in the orbit view. |
| Free camera | Explore freely opens the orbit camera. A pointer drag changes the eye position. Choosing a subject flies the free camera to it and Back returns to the journey card. |
| Direct dynamics | The worker is active, exchanges multiple snapshots, reports eight bound planetary orbits and nine force vectors, and is expelling gas at the departure plateau. The direct integrator runs throughout the tour. |
| Engineering drawer | Opening the drawer exposes the selected article, six live measurements and eight planet-control forces. Changing the inspected article updates its description, specifications and hardware file. |
| Responsive layout | The narrow-screen pass checks the 412 px viewport, power-scene callouts, navigation and drawer bounds. |
| Browser health | The replay fails on browser console errors, page exceptions, failed requests, HTTP errors or off-site requests. |

## Startup and recovery

Run the full suite from the repository root.

```sh
PYTHONDONTWRITEBYTECODE=1 design/.venv-dyson/bin/python -B -m pytest -q -p no:cacheprovider design/sim/live/tests
```

| Case | What must happen |
|---|---|
| Fresh Git HEAD | Clone the local repository into a temporary directory, verify its HEAD, and run `python3 -m http.server` from the clone root. Load and reload with the HTTP cache disabled. Check advancing worker time, four loaded GLBs, 8,920 stars, rendered triangles and the Earth label after chapter navigation. The patched page also decodes all seven chapter stills. |
| Stale worker | Make the bare worker URL return a worker requiring the preceding release's reset message. The story must reach the live planet scene with zero errors. |
| Slow assets | Hold all hardware, textures and the catalogue behind a test-controlled gate. Exercise a live chapter change with zero loaded GLBs, then release the gate and verify all four models and the catalogue arrive. |
| Late worker | Hold the actual first snapshot while models finish loading. Navigate using the chapter still, verify zero drawn triangles, then deliver the snapshot and require live planetary motion. |
| Missing model | Return HTTP 404 for the collector. The remaining three models load, the canvas keeps drawing through a chapter change, and the drawer contains the original loader error and stack. |
| Failed worker | Throw inside worker initialization. The drawer and console receive the worker's originating stack, and the next chapter still displays. |
| Failed draw | Throw during a live chapter draw. Its still appears, the error stays inside the closed drawer until opened, and a different chapter returns to live rendering with advancing time. |
| WebGL1 only | Disable WebGL2 and accelerated 2D canvas. Verify the physics advances, detailed context errors go to the drawer, and chapter navigation displays the corresponding still. |

Every case fails on uncaught page exceptions. Fault cases allow the specific injected console or HTTP error and check for unexpected errors. The harness records exception stacks and Chrome console call frames. Set `CHROME_BIN` or `PLAYWRIGHT_MODULE` to select the local Chrome executable or Playwright Core installation. [Browser assertions](tests/startup.cjs)

The fresh-HEAD check always serves committed files. For this uncommitted fix, the same checks also passed against a separate fresh clone with only the proposed exhibit files overlaid.

## Power accounting

The new test reads the active design and live profile independently of the browser. The three collected-power allocations sum to the export total and display as 81.06%, 18.80% and 0.14%. Installed capacity includes a further 5% reserve. The polar laser output after conversion equals the difference between the all-service beam bounds at full departure and at zero polar thrust. This gives 59.44% of collected power leaving as polar laser light. [Accounting assertion](tests/test_story.py) · [Active design](../../engine/caplan/exports/caplan_design.json) · [Dispatch profile](../../engine/caplan/exports/sim_params.json)

## Numerical checks

The active tests check signed material recoil and momentum, final solar mass and braking, bounded feedback against the independent SI evaluator, Earth’s irradiance envelope, and controlled versus passive Neptune drift over 24,000 years. The other regressions exercise one-day nine-body integration, long-trip hybrid continuity, collector trajectories, whole-Sun coverage, and historical optical and mass limits. The assertions retain their release tolerances. [Active checks](tests/test_active.py) · [Other physics and ledger checks](tests/test_physics.py)

## Captured evidence

The six scenes and the journey card are 1920 × 1080 PNGs. The phone capture is 412 × 844. The visual review records the initial readability issues and the revised frames. [Story review and individual plates](STORY_REVIEW.md) · [Screenshots](screens/)
