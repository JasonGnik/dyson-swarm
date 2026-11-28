# Live simulation status (executor notes)
Run SL1: build web/sim/ live physics sim (Codex). Output folders: web/sim/, design/sim/live/ (never `out`).
If box restarts: `git ls-files -d | xargs -d '\n' git checkout --`; resume Codex thread (id from first line of runs/SL1.jsonl) with `codex exec resume <id> --skip-git-repo-check -m gpt-6.2-astra -c model_reasoning_effort=high -c sandbox_mode=workspace-write -c sandbox_workspace_write.network_access=true --json -o runs/SL1-last.md -` and a continue prompt.
Commit only web/sim, design/sim/live, web/index.html, runs/SL* (not jsonl/err). Do NOT deploy publicly.
- SL1 started 08:09:43, thread 01a2227d-5f66-7ea1-9a4c-e7a4203b238c
- SL1 done 08:32:03
- Committed+pushed 0872255. Not deployed.
- SL2 started 08:37:33, thread 01a22296-dcdf-7201-ad62-3c53c3393ba3 (feedback t40u: compliant only, full swarm, solar system view)
- SL2 done 08:50:42
