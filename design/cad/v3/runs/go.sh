# usage: cd design/cad/v3 && bash runs/go.sh <ID>
i=$1; cd /workspace/dyson-swarm/design/cad/v3
cat runs/common.txt runs/p-$i.txt > runs/full-$i.txt
nohup codex exec --skip-git-repo-check --cd /workspace/dyson-swarm/design/cad/v3 --sandbox workspace-write -c sandbox_workspace_write.network_access=true --json --color never -o runs/$i-last.md - < runs/full-$i.txt > runs/$i.jsonl 2> runs/$i.err &
echo "started $i pid $!"
