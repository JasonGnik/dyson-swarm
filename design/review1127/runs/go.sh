#!/bin/bash
# usage: go.sh TAG CWD
TAG=$1; CWD=$2; R=/workspace/dyson-swarm/design/review1127/runs
cat $R/common.txt $R/p-$TAG.txt > $R/full-$TAG.txt
cd $CWD
nohup codex exec --skip-git-repo-check -m gpt-6.2-astra -c model_reasoning_effort=high --cd $CWD --add-dir /tmp --add-dir /workspace/dyson-swarm/design/review1127 --sandbox workspace-write -c sandbox_workspace_write.network_access=true --json --color never -o $R/$TAG-last.md - < $R/full-$TAG.txt > $R/$TAG.jsonl 2> $R/$TAG.err &
echo $! > $R/$TAG.pid; echo "launched $TAG pid $!"
