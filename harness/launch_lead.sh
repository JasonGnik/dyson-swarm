#!/usr/bin/env bash
set -u
cd /workspace/dyson-swarm || exit 1
state=harness/state

alive() {
    local pid
    [[ -f $1 ]] && read -r pid < "$1" &&
        [[ $pid =~ ^[1-9][0-9]*$ ]] && kill -0 "$pid" 2>/dev/null
}

# Serialize launchers through the PID writes. Children close the lock descriptor.
exec 9<"$state" || exit 1
flock -x 9 || exit 1
if alive "$state/LEAD.pid"; then
    printf 'LEAD already running (pid %s)\n' "$(<"$state/LEAD.pid")"
    exit 0
fi

nohup codex exec --skip-git-repo-check --trust -C /workspace/dyson-swarm \
    -m gpt-6.2-astra -c model_reasoning_effort=xhigh --sandbox workspace-write \
    -c sandbox_workspace_write.network_access=true --add-dir /tmp \
    --output-schema harness/report_schema.json --json --color never \
    -o "$state/LEAD-last.md" - < harness/ORCHESTRATOR.md \
    > "$state/LEAD.jsonl" 2> "$state/LEAD.err" 9<&- &
lead=$!
printf '%s\n' "$lead" > "$state/LEAD.pid" || exit 1
printf -- '- %s LEAD launched pid %s\n' "$(date '+%Y-%m-%d %H:%M')" "$lead" >> "$state/PROGRESS.md" || exit 1
if ! alive "$state/WATCH.pid"; then
    nohup harness/round_watcher.sh </dev/null > "$state/WATCH.log" 2>&1 9<&- &
    printf '%s\n' "$!" > "$state/WATCH.pid" || exit 1
fi
