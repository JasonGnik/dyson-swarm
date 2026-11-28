# Caplan ladder thruster status
Runs: CA (engineering+physics+CAD, xhigh) then CB (renders/glTF/viewer + sim integration + tests, high).
Outputs: design/engine/caplan/{analysis,cad,exports,render,renders}, web/caplan/, web/sim/. Never folders named out.
If box restarts: git ls-files -d | xargs -d '\n' git checkout -- ; resume thread id (first line of runs/C?.jsonl) via codex exec resume <id> ... -
Commit: design/engine/caplan, web/caplan, web/sim, design/sim/live, web/index.html, design/swarm (only if changed by CA/CB), runs/C*.prompt, runs/C*-last.md, this file. Do not deploy.
- CA started 09:35:17, thread 01a222cb-ba8e-73b2-9126-a17389114960
- CA done 10:08
- CA committed; PAUSED before CB: Caplan rung fails as drawn (heat 1.26 MW vs 750 GW/reactor; helium inventory 8.04e6 vs 4.41e6 kg; ideal profile exceeds Neptune eccentricity limit 8x). Needs Jason decision on what to show in sim (only-working-designs rule).
- Jason t45u: picked C (future tech). CC started 10:30:27, thread 01a222fe-3879-72b3-9a0a-5d36a86347dc. Then CB (renders, web/caplan, sim).
- Jason t46u: challenge all assumptions -> will resume CC thread after it finishes with assumptions prompt (runs/CC2.prompt)
- CC done 11:11; starting CC2 (resume, assumptions)
- CC2 done 11:31
- Committed CC+CC2. PAUSED before CB: planet/comet-safe limit gives 91.6 Myr (accel cap ~2e-14 m/s2, slower than mirror v5 47 Myr which uses 2.25e-13). Needs Jason decision on safety limit before sim integration.
- Jason t47u: most ambitious (1.19 Myr w/ active control). CD started 11:59:03, thread 01a2234f-542b-79d3-920c-85eb5e9a59b1. Then CB.
- CD done 12:46
- CD committed be7ac1c. CB started 12:47:11, thread 01a2237b-6846-73f0-a31e-49da83da98bf
- CB done 13:14
