#!/bin/bash
R=/workspace/dyson-swarm/design/review1127/runs
L=/workspace/dyson-swarm/design/CODEX_REVIEW_2026-11-27.md
while ps -p $(cat $R/AMB.pid) >/dev/null || ps -p $(cat $R/MD2.pid) >/dev/null || ps -p $(cat $R/ENG.pid) >/dev/null; do sleep 30; done
echo "- $(date +%H:%M) Phase 2 COMPLETE (AMB, MD, MD2, ENG finished; final messages in review1127/runs/*-last.md). Watcher launched INT." >> $L
[ -f $R/INT.pid ] && ps -p $(cat $R/INT.pid) >/dev/null && exit 0
$R/go.sh INT /workspace/dyson-swarm
sleep 5
while ps -p $(cat $R/INT.pid) >/dev/null; do sleep 30; done
echo "- $(date +%H:%M) INT finished (review1127/runs/INT-last.md)." >> $L
