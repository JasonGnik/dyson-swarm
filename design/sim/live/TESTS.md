# Guided simulation test record

## Acceptance

**24 tests passed in 66.55 seconds on 28 November 2026.** Both the local interaction replay and the desktop capture tour completed with zero console errors, page exceptions, failed requests, HTTP errors or off-site requests. All eight requested images passed the visual review.

The suite contains 22 retained physics and input-ledger cases, one active-power accounting case and one Chromium interaction replay. The browser uses the checked-in page and module worker over loopback. The capture command runs the same interaction checks at the desktop photography size. [Reproduction commands](README.md#reproduce-the-ledger-checks-and-images)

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

## Power accounting

The new test reads the active design and live profile independently of the browser. The three collected-power allocations sum to the export total and display as 81.06%, 18.80% and 0.14%. Installed capacity includes a further 5% reserve. The polar laser output after conversion equals the difference between the all-service beam bounds at full departure and at zero polar thrust. This gives 59.44% of collected power leaving as polar laser light. [Accounting assertion](tests/test_story.py) · [Active design](../../engine/caplan/exports/caplan_design.json) · [Dispatch profile](../../engine/caplan/exports/sim_params.json)

## Numerical checks

The active tests check signed material recoil and momentum, final solar mass and braking, bounded feedback against the independent SI evaluator, Earth’s irradiance envelope, and controlled versus passive Neptune drift over 24,000 years. The other regressions exercise one-day nine-body integration, long-trip hybrid continuity, collector trajectories, whole-Sun coverage, and historical optical and mass limits. The assertions retain their release tolerances. [Active checks](tests/test_active.py) · [Other physics and ledger checks](tests/test_physics.py)

## Captured evidence

The six scenes and the journey card are 1920 × 1080 PNGs. The phone capture is 412 × 844. The visual review records the initial readability issues and the revised frames. [Story review and individual plates](STORY_REVIEW.md) · [Screenshots](screens/)
