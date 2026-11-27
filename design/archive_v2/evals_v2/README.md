# Stellar-engine evaluations

Run this command from the design directory.

```sh
.venv-dyson/bin/python evals/run_evals.py
```

The command writes [results.json](results.json) and [results.md](results.md), prints failures, warnings and status counts, and exits 1 if any check fails. It uses the project environment and runs offline. Reference URLs were checked separately with curl GET during the rework. URL reachability establishes access to a source, and the reference table describes what each source supports.

The suite reads [../params.yaml](../params.yaml) independently of the calculation modules. It recomputes photon pressure and thermal equilibria, active jet momentum and energy, fuel-limited trajectories, orbital transfers, mirror energy return, and factory growth. A clean rebuild runs the public `calcs/run_all.py` entry point in scratch space. Saved and rebuilt calculation and CAD JSONs must match, and both sets of CAD artifacts are inspected.

- [keys.yaml](keys.yaml) maps files, shared inputs, reference cases and documentation sections.
- [literature_bounds.yaml](literature_bounds.yaml) records intervals, source URLs and historical context.
- [known_limits.yaml](known_limits.yaml) records model assumptions and evidence needed to retire each limit.
- [rubric.md](rubric.md) defines evidence and tolerances.
- [reviewer_prompt.md](reviewer_prompt.md) specifies the independent review format.

Case S is the passive cap, R is the conditional hover design, C is the published all-stream ceiling, and C_corrected is the idealized ceiling with hydrogen return. The archive contains the compute-era evaluation history.

## Physics simulation checks

The Sim section reads the six saved production JSONs and runs analytic tests with the project Python. Run `.venv-dyson/bin/python sim/run_sim.py` for tests alone or add `--production` to regenerate the snapshots. The evaluator consumes the snapshots directly.

Set `STELLAR_EVAL_OUTPUT_DIR` to an existing scratch directory to save both reports there.
