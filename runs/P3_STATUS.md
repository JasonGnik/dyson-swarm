# Phase 3 status (executor notes)
Plan: P3A (CAD+physics+exports, dir design/engine/exhibit/) then P3B (Blender renders + web/engine viewer + gate). Outputs go in folders named `exports/` (NOT `out/`, which box wipes).
If box restarts: `git ls-files -d | xargs git checkout --` to restore wiped tracked files; resume the Codex thread id from first line of runs/P3?.jsonl with `codex exec resume <id> ... -` and a continue prompt.
Commit only design/engine/exhibit, web/engine, runs/P3* (not .jsonl/.err). Older staged files (cap_v5 panel work etc.) left alone unless P3 depends on them.
- P3A started 06:24:19, thread 01a2221c-d4a3-7733-aeae-fcab14cc3306
- P3A done 07:17
- P3B started 07:24:21, thread 01a22253-dbc7-7892-8bdf-4fae2e174825
- P3B done 07:56
