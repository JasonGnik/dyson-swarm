#!/bin/bash
# usage: launch.sh TAG DIR   (prompt = common.txt + p-TAG.txt)
TAG=$1; DIR=$2; R=/workspace/dyson-swarm/research/novel/runs
cat $R/common.txt $R/p-$TAG.txt > $R/prompt-$TAG.txt
cd /workspace/dyson-swarm/research/novel/$DIR
nohup codex exec --skip-git-repo-check --cd /workspace/dyson-swarm/research/novel/$DIR --sandbox workspace-write -c sandbox_workspace_write.network_access=true --json --color never -o $R/$TAG-last.md - < $R/prompt-$TAG.txt > $R/$TAG.jsonl 2> $R/$TAG.err &
echo $! > $R/$TAG.pid
