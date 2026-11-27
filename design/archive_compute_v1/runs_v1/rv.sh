rv () 
{ 
    i=$1;
    { 
        cat evals/reviewer_prompt.md;
        echo;
        echo "Context: design dir /workspace/dyson-swarm/design (DESIGN.md, params.yaml, calcs/, calcs/out/, notes/, cad/, evals/results.md). You are READ-ONLY: do not modify files. You may run scripts with /workspace/dyson-swarm/design/.venv-dyson/bin/python only if they write nowhere (prefer reading JSON). Output your full review as your final message. Be specific and quantitative. Only tag BLOCKING for issues that make the design physically wrong, internally inconsistent, or that misstate feasibility; things that are honestly documented as far-future open problems are MAJOR not BLOCKING."
    } > runs/p-rev$i.txt;
    nohup codex exec --skip-git-repo-check --cd /workspace/dyson-swarm/design --sandbox read-only --json --color never -o evals/review-$i.md - < runs/p-rev$i.txt > runs/rev$i.jsonl 2> runs/rev$i.err &
}
