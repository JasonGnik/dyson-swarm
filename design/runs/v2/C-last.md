Reworked the evaluation suite for the stellar-engine baseline and ran `.venv-dyson/bin/python evals/run_evals.py`.

**123 PASS / 3 FAIL / 1 WARN / 8 KNOWN_LIMIT.** The command exited 1 and wrote [results.md](/workspace/dyson-swarm/design/evals/results.md) and [results.json](/workspace/dyson-swarm/design/evals/results.json).

| Failing check | Fix needed |
|---|---|
| Lifting-mirror material limit | Add a justified operating temperature limit for the lifting-mirror laminate in `params.yaml` and verify margin against its modeled equilibrium temperature. |
| Doubling-time assumption | Label `industry.doubling_time_yr` as speculative in `params.yaml`. The build notes already identify it as an assumption. |
| CAD note timing evidence | Document the relevant deployment or commissioning timescale in `notes/cad.md`, or explicitly identify it as unresolved. |

The hover, energy, fuel-cutoff, and trajectory checks passed. A clean `run_all.py` reproduced all seven calculation JSONs and both CAD JSONs. Both rebuilt STLs were watertight. All literature source URLs returned HTTP 200 via curl. The warning records the historical Shkadov acceleration discrepancy and compares Case R’s lift demand with natural solar wind.

Changes are confined to `evals/`.