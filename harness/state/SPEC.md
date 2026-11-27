# Living spec (lead owns; one value per quantity; update only through the gate)

Goal: design a real Dyson swarm and the stellar thruster that moves the solar system (Case S v5 photon
statite cap), and every component in them, from physics, CAD, evals, sims and primary sources.
OUT OF DESIGN SCOPE (Jason, 2026-11-27): Moon/Mercury/Mars bases, factories, launch rails, freight logistics.
Only brief notes on how a component is made and what technology is needed. Existing factory files stay as
archive; do not extend them.

## Commands
- Engine evals: cd /workspace/dyson-swarm/design && .venv-dyson/bin/python evals/run_evals.py
- Swarm evals:  cd /workspace/dyson-swarm/design/swarm && ../.venv-dyson/bin/python evals/run_evals.py
- Accepted counts (2026-11-27 10:39 CST, after INT): engine 87 PASS / 0 FAIL / 8 WARN / 18 KNOWN_LIMIT;
  swarm 139 PASS / 0 FAIL / 101 WARN / 17 KNOWN_LIMIT.

## Baseline (seed from design/CODEX_REVIEW_2026-11-27.md; the lead must re-verify before trusting)
- Engine: photon statite cap (Case S) and the reviewed variant in review1127/ENG.md. See DESIGN.md.
- Swarm element: 4-wing 625 m2 PV, 961 kg, 0.65 AU, 100 kW compute host. See swarm/SWARM.md.
- Thruster: v5 candidate (+/-1 deg protected vanes) 4.484e17 N fresh / 4.372e17 N aged per review1127/ENG.md
  and engine/cap_v5/; 4.37 ly push/brake clock 46.61-47.21 Myr. Re-verify.
- Factories/schedules: archive only (review1127/SPX.md, AMB.md); not extended.

## Session budget
- At most 5 subagents open at once; at most 2 heavy CPU jobs at once.
- Stop after 3 accepted rounds (order in ORCHESTRATOR.md) or when no actionable requirement remains, whichever comes first.

## Quality bar (binding)
See harness/state/QUALITY_BAR.md. The CAD and render gate is part of acceptance for SAT-2.
