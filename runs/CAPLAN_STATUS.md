# Caplan ladder thruster status
Runs: CA (engineering+physics+CAD, xhigh) then CB (renders/glTF/viewer + sim integration + tests, high).
Outputs: design/engine/caplan/{analysis,cad,exports,render,renders}, web/caplan/, web/sim/. Never folders named out.
If box restarts: git ls-files -d | xargs -d '\n' git checkout -- ; resume thread id (first line of runs/C?.jsonl) via codex exec resume <id> ... -
Commit: design/engine/caplan, web/caplan, web/sim, design/sim/live, web/index.html, design/swarm (only if changed by CA/CB), runs/C*.prompt, runs/C*-last.md, this file. Do not deploy.
- CA started 09:35:17, thread 01a222cb-ba8e-73b2-9126-a17389114960
- CA done 10:08
- CA committed; PAUSED before CB: Caplan rung fails as drawn (heat 1.26 MW vs 750 GW/reactor; helium inventory 8.04e6 vs 4.41e6 kg; ideal profile exceeds Neptune eccentricity limit 8x). Needs Jason decision on what to show in sim (only-working-designs rule).
