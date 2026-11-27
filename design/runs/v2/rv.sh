# usage: source runs/v2/rv.sh; rv <i>   (from design/)
rv () {
  i=$1
  { cat evals/reviewer_prompt.md; echo; echo "Context: design dir /workspace/dyson-swarm/design (DESIGN.md, EXPLAINED.md, NEXT_PHASE.md, params.yaml, calcs/, calcs/out/, notes/, cad/, evals/results.md, evals/known_limits.yaml). Research: /workspace/dyson-swarm/research/RESEARCH.md. Ignore archive_compute_v1/. You are READ-ONLY: do not modify files. Output your full review as your final message. Be specific and quantitative. Only tag BLOCKING for issues that make the design physically wrong, internally inconsistent, or that misstate feasibility; honestly documented far-future open problems are MAJOR not BLOCKING."; } > runs/v2/p-rev$i.txt
  nohup codex exec --skip-git-repo-check --cd /workspace/dyson-swarm/design --sandbox read-only --json --color never -o evals/review-v2-$i.md - < runs/v2/p-rev$i.txt > runs/v2/rev$i.jsonl 2> runs/v2/rev$i.err &
}
