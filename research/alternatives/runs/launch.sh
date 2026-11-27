#!/bin/bash
# usage: launch.sh TAG DIR [ro]   (prompt = common.txt + p-TAG.txt; DIR relative to research/alternatives, "." allowed)
TAG=$1; DIR=$2; MODE=${3:-rw}; A=/workspace/dyson-swarm/research/alternatives; R=$A/runs
if [ "$MODE" = ro ]; then cat $R/review-common.txt $R/p-$TAG.txt > $R/prompt-$TAG.txt; SB=read-only; else cat $R/common.txt $R/p-$TAG.txt > $R/prompt-$TAG.txt; SB=workspace-write; fi
cd $A/$DIR
nohup codex exec --skip-git-repo-check --cd $A/$DIR --sandbox $SB -c sandbox_workspace_write.network_access=true --json --color never -o $R/$TAG-last.md - < $R/prompt-$TAG.txt > $R/$TAG.jsonl 2> $R/$TAG.err &
echo $! > $R/$TAG.pid; echo "launched $TAG pid $(cat $R/$TAG.pid)"
