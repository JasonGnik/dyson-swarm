# Visual realism pass
Runs: V1 (live sim realism, web/sim) then V2 (Blender photoreal re-renders + infographic versions). Physics must stay identical; all tests must pass.
Before screenshots: design/sim/live/screens/before/. After: design/sim/live/screens/ (names *_after.png per V1 prompt).
If box restarts: git ls-files -d | xargs -d '\n' git checkout -- ; resume thread (first line of runs/V?.jsonl).
Commit: web/sim design/sim/live web/caplan web/engine web/collector design/engine/caplan design/engine/exhibit design/swarm/satellite/v2 (renders/scripts only) runs/V*. Do not deploy.
- V1 started 14:27:17, thread 01a223d7-0ade-7b31-872d-3fd9de2ca6c8
- V1 done 14:58
