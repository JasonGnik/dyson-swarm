# Dyson Swarm+ test record

**33 tests passed on 28 November 2026.** Healthy browser runs reported zero console errors, page exceptions and failed requests. The independent-checkout cold load and hard reload both passed.

The local Chromium replay uses the public UI, the actual worker, the released CAD files and the studio environment. It treats console errors, page exceptions, failed HTTP responses, failed requests and unexpected off-site requests as failures on healthy paths. Fault-injection cases allow only their specified diagnostic.

| Area | Acceptance check |
|---|---|
| Opening | The canvas fills the viewport. The guide and Engineering start closed. Field notes collapse and reopen. CAD, studio lighting and the engineering library are lazy-loaded. The main view has no force panel, percentages or clock controls. |
| Guide | Start, six forward shots, finish and reverse navigation. Check the actual eye positions, current text, highlighted connections and the restored step after inspection. Drag to orbit outside the guide. |
| Picking | Hit real scene coordinates for the collector, relay, pole, Sun, Earth, its helper and a shepherd. Hover the collector and verify both the pointer and the inspection hint. |
| Inspection | Exercise four CAD assemblies, the polar cross-section, the Sun and all eight planets. Verify visible node labels, nonempty source-backed numbers, HDR completion, rendered triangles, the highlighted scene connection and clean close with Escape and the close button. Drag and zoom the collector, enter the real hinge assembly, focus its pin and open its Engineering chapter. |
| Roadmap | Open the construction sequence. Select each of the eight stages and verify camera arrival and highlighted objects. |
| Engineering | Verify seven subject chapters, rendered MathML, derivation and ledger entries, original paper links, planet forces and the power split. Inspect anchors in the page, every generated reading and the served dialogs. |
| Touch | Tap a collector label in a 412 × 844 touch context. Verify a loaded CAD sheet, clean return to the same chapter and no horizontal page overflow. |
| Dynamics | The worker advances on the direct branch, with eight bound planetary orbits, nine applied force vectors and positive escaping flow. The numerical assertions and ledger reproduction tests retain their original tolerances. |

## Cold start and recovery

The independent checkout test starts a plain Python HTTP server on a temporary port, with the candidate exhibit overlaid in its normal location. The browser disables its HTTP cache for load and reload at 1440 × 900, DPR 2. It checks advancing time, all seven fallback illustrations, a live planet scene, the receiver GLB and Engineering.

For a committed release the test can make its own clean clone. For this working-tree review it uses the existing independent clean checkout supplied as `DYSON_FRESH_CLONE=/tmp/fresh2`. The test copies its web dependencies to scratch, overlays the proposed `web/sim`, and serves that isolated tree. This exercises the uncommitted candidate while preserving both source workspaces.

| Injected condition | Expected result |
|---|---|
| Previous worker protocol on older URLs | The page requests the worker with `?story=2` and advances normally. |
| Delayed CAD fetch | The system boots without fetching a GLB. Leave an in-flight inspection, navigate the guide, then open a different assembly. The returning response shows the requested assembly. |
| Late first snapshot | Navigate with the illustrated fallback. Deliver the held snapshot and recover live motion in the selected chapter. |
| Missing collector GLB | Show an in-panel error. Preserve the original diagnostic in Engineering. A different model still opens. |
| Worker exception | Preserve the originating worker stack and allow illustrated chapter navigation. |
| Draw exception | Use the current chapter's illustration. The next chapter resumes the live renderer. |
| WebGL2 unavailable | Advance the physics, show chapter illustrations and open the pole cutaway. The original graphics diagnostic stays in Engineering. |

[Browser replay](tests/browser.cjs) · [Cold-start replay](tests/startup.cjs) · [Static content check](tests/test_engineering.py) · [Reproduction commands](README.md#reproduce-the-ledger-reader-and-captures)

## Power accounting

The power test reads the active design and live profile independently of the browser. The three collected-power allocations sum to the export total and appear in Engineering as 81.06%, 18.80% and 0.14%. Installed capacity includes a further 5% reserve. The polar laser output after conversion equals the difference between the all-service beam bounds at full departure and at zero polar thrust. This gives 59.44% of collected power leaving as polar laser light. [Accounting assertion](tests/test_story.py) · [Active design](../../engine/caplan/exports/caplan_design.json) · [Dispatch profile](../../engine/caplan/exports/sim_params.json)

## Numerical checks

The active tests check signed material recoil and momentum, final solar mass and braking, bounded feedback against the independent SI evaluator, Earth’s irradiance envelope, and controlled versus passive Neptune drift over 24,000 years. The other regressions exercise one-day nine-body integration, long-trip hybrid continuity, collector trajectories, whole-Sun coverage, and historical optical and mass limits. The assertions retain their release tolerances. [Active checks](tests/test_active.py) · [Other physics and ledger checks](tests/test_physics.py)


## Captured evidence

The desktop scenes, right panel, roadmap, inspections and Engineering are 1920 × 1080. The mobile sheet places three actual phone captures side by side. A native portrait is also supplied. The four Clock references are separate 1440 × 900 captures of the local reference build. [Visual review](KSTYLE_REVIEW.md) · [Screenshot directory](screens/)

The earlier guided exhibit recorded 32 passing tests. Its original rendering and recovery investigation is retained as historical evidence. [Previous scene review](STORY_REVIEW.md) · [Earlier startup investigation](BUGFIX_NOTES.md)
