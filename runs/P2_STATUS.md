# Phase 2 status (executor notes)
- P2A done (thread 01a22044-1d7b-7613-86b1-eb0adb98b07f): CAD/budgets/glb in design/swarm/satellite/v2/out, summary runs/P2A-last.md
- P2B (thread 01a2208a-a57a-7ba2-8ae6-bbfa53aa0400): renders+viewer+gate. Box restarted 23:15; resumed as runs/P2B2.jsonl at 23:19.
- If P2B2 dies: `codex exec resume 01a2208a-a57a-7ba2-8ae6-bbfa53aa0400 ...` with a "continue" prompt (see runs/P2B2.prompt).
- After P2B: secret scan, commit only v2 + web/collector + runs prompts (exclude node_modules, .work), push. Do not start Phase 3.
- P2B done 23:53; committing.
