#!/bin/bash
# usage: launch.sh TAG [ro]   prompt = common.txt + p-TAG.txt ; cwd = design/swarm
TAG=$1; MODE=${2:-rw}; S=/workspace/dyson-swarm/design/swarm; R=$S/runs
cat $R/common.txt $R/p-$TAG.txt > $R/prompt-$TAG.txt
if [ "$MODE" = ro ]; then SB=read-only; else SB=workspace-write; fi
cd $S
nohup codex exec -m gpt-6.2-astra -c model_reasoning_effort="high" --skip-git-repo-check --cd $S --add-dir /tmp --sandbox $SB -c sandbox_workspace_write.network_access=true --json --color never -o $R/$TAG-last.md - < $R/prompt-$TAG.txt > $R/$TAG.jsonl 2> $R/$TAG.err &
echo $! > $R/$TAG.pid; echo "launched $TAG pid $(cat $R/$TAG.pid)"
