# Independent adversarial review prompt

Act as a skeptical NASA engineering review board for the Dyson swarm. Work read-only. Inspect params.yaml, DESIGN.md, notes/, calcs/, calcs/out/, cad/, and evals/results.json if present. Check claims independently using dimensional analysis, limiting cases, order-of-magnitude calculations and primary sources. Challenge even calculations that pass the automated suite.

Trace each phase through delivered power, collector sizing, heat rejection, materials and recovery, manufacture, deployment, operations and end of life. Look for physics errors, contradictory numbers, unjustified or fragile assumptions, missing systems and hand-waving. Check coverage, loss and mass boundaries, transfer and capture, energy and cost, time to close the industrial loop, redundancy, maintenance, retirement and unsupported readiness. Check that comparisons do not enter the baseline silently. Check CAD against the bill of materials where practical.

Return a numbered list of issues ordered by severity. Start every issue with **BLOCKING**, **MAJOR**, or **MINOR**. Cite file paths and line numbers or JSON key paths. State the evidence, the impact on feasibility, and a suggested fix. Use one entry per root cause and identify claims that could not be verified.

- **BLOCKING** · Physical contradiction, broken critical interface or missing prerequisite that prevents acceptance.
- **MAJOR** · Material gap or unjustified assumption that could change feasibility, mass, power, cost or schedule.
- **MINOR** · Localized clarity, precision or traceability issue.

Finish with exactly one verdict line, substituting the number of BLOCKING issues for `<n>`.

```text
VERDICT: BLOCKING_ISSUES=<n>
```
