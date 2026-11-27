# usage: bash runs/go.sh <ID>
i=$1; cd /workspace/dyson-swarm/design/cad/v4
cat runs/common.txt runs/p-$i.txt > runs/full-$i.txt
nohup codex exec --skip-git-repo-check -m gpt-6.2-astra -c model_reasoning_effort=high --cd /workspace/dyson-swarm/design/cad/v4 --sandbox workspace-write -c sandbox_workspace_write.network_access=true --json --color never -o runs/$i-last.md - < runs/full-$i.txt > runs/$i.jsonl 2> runs/$i.err &
echo "started $i pid $!"
