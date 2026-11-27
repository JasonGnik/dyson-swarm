# V3 design evaluation

From `design/` run:

```sh
.venv-dyson/bin/python evals/run_evals.py
```

The evaluator writes [results.md](results.md) and [results.json](results.json), reports every FAIL and WARN, and exits with status 1 when any check fails. The final six console lines summarize the run. The v2 evaluation is archived in [archive_v2/evals_v2](../archive_v2/evals_v2/).

S is the photon-only mission case. The evaluator compares its graded ring loading, thrust, temperature and Earth irradiance with the 0.688 AU slotted-local trace. Commissioning can pass only under the stated 50-year film-life requirement. Durability remains a known limit. The accepted checks and status meanings are in the [rubric](rubric.md).

The **Engine loop** section compares escape-work efficiency and thrust yield at each modeled power boundary. The sunlight comparison uses the direct-delivery sensitivity from the E3 power ledger and first-pass power intercepted by active cap film. The DS-10 check reads the current firm ports independently. E1, E2, the atmospheric runs, R2d, R3a, the hover station and the tug ring receive zero mission credit. The runner checks the five published PNGs and invokes each engine module's pytest suite in a separate interpreter to isolate their sibling modules named `model`. The engine suites share a 15-minute deadline.

Clean calculation runs use temporary copies. One exercises the live DS-10 interface. The other reproduces the seven saved JSONs using the matching archived relay and architecture when the revision has changed. The suite identifies the documented pre-V8b simulation snapshot by its digest and labels the affected results as historical. A replacement snapshot must agree with the current case inputs. Legacy simulation tests use their archived v2 inputs.

The [source bounds](literature_bounds.yaml) identify literature anchors and distinguish them from engineering assumptions. [Known limits](known_limits.yaml) record open questions and the evidence needed to close them.
