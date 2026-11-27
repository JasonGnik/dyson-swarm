#!/bin/bash
# usage: resume.sh TAG NEWTAG   (resumes TAG's thread with prompt p-NEWTAG.txt; logs NEWTAG.*)
TAG=$1; NEW=$2; S=/workspace/dyson-swarm/design/swarm; R=$S/runs
TID=$(head -1 $R/$TAG.jsonl | sed 's/.*"thread_id":"\([^"]*\)".*/\1/')
cd $S
nohup codex exec resume -m gpt-6.2-astra -c model_reasoning_effort="high" -c sandbox_mode="workspace-write" -c sandbox_workspace_write.network_access=true -c 'sandbox_workspace_write.writable_roots=["/tmp"]' --skip-git-repo-check --json -o $R/$NEW-last.md $TID - < $R/p-$NEW.txt > $R/$NEW.jsonl 2> $R/$NEW.err &
echo $! > $R/$NEW.pid; echo "resumed $TAG thread $TID as $NEW pid $!"
