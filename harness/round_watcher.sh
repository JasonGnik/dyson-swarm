#!/usr/bin/env bash
set -u
cd /workspace/dyson-swarm || exit 1
state=harness/state
progress=$state/PROGRESS.md
done_file=$state/WATCH.done
touch "$done_file" || exit 1

log() { printf -- '- %s WATCH %s\n' "$(date '+%Y-%m-%d %H:%M')" "$*" >> "$progress" || exit 1; }
block() {
    git reset -q || exit 1
    log "round $round BLOCKED: $1"
}

ignore_large() {
    python3 - <<'PY'
import os, re, stat, subprocess

paths = subprocess.check_output(["git", "ls-files", "--others", "--exclude-standard", "-z"])
rules = []
for path in filter(None, paths.split(b"\0")):
    info = os.lstat(path)
    if stat.S_ISREG(info.st_mode) and info.st_size > 10_000_000:
        if b"\n" in path or b"\r" in path:
            raise ValueError("large filename cannot be represented in .gitignore")
        rules.append(b"/" + re.sub(rb"([\\*?\[ ])", rb"\\\1", path))
if rules:
    with open(".gitignore", "a+b") as ignore:
        ignore.seek(0)
        existing = set(ignore.read().splitlines())
        new = [rule for rule in rules if rule not in existing]
        if new:
            ignore.write(b"\n# Untracked files larger than 10 MB\n" + b"\n".join(new) + b"\n")
PY
}

scan() (
    [[ -x /tmp/gitleaks ]] || { echo 'gitleaks missing'; exit 1; }
    report=$(mktemp) || exit 1
    trap 'rm -f -- "$report"' EXIT
    trap 'exit 1' HUP INT TERM
    chmod 600 "$report" || exit 1
    /tmp/gitleaks git --pre-commit --staged --no-banner --redact=0 \
        --report-format json --report-path "$report" . >/dev/null 2>&1
    status=$?
    case $status in
        0) exit 0 ;;
        1) ;;
        *) exit 1 ;;
    esac
    python3 - "$report" 2>/dev/null <<'PY'
import json, re, sys

with open(sys.argv[1]) as report:
    findings = json.load(report)
if not isinstance(findings, list) or not findings:
    sys.exit(1)
files = set()
for finding in findings:
    if not re.fullmatch(r"[0-9a-fA-F]{64}", finding["Secret"]):
        files.add(json.dumps(finding["File"]))
if files:
    print("possible secret in " + ", ".join(sorted(files)))
    sys.exit(1)
PY
)

process_round() {
    local reason output sha subject="Round $round accepted: $title"
    # Recover a commit made just before a watcher interruption.
    if ! git log -1 --format=%s 2>/dev/null | grep -Fxq -- "$subject"; then
        ignore_large && git add -A || { block 'staging failed'; return; }
        if ! reason=$(scan); then
            block "${reason:-gitleaks scan failed}"
            return
        fi
        if ! git commit -m "$subject"; then
            block 'commit failed'
            return
        fi
    fi
    sha=$(git rev-parse --short HEAD) || exit 1
    if output=$(git push origin main 2>&1); then
        log "round $round pushed $sha"
    else
        log "round $round push FAILED: ${output##*$'\n'}"
    fi
}

stamp='[0-9]{4}-[0-9]{2}-[0-9]{2}[ T][0-9]{2}:[0-9]{2}(:[0-9]{2})?'
pattern="^(- )?(\\[?$stamp\\]?[[:space:]]+)?ROUND ([0-9]+) ACCEPTED:[[:space:]]*(.*)$"
while :; do
    # Sample liveness before reading so the last pass includes the lead's final writes.
    live=0
    if [[ -f $state/LEAD.pid ]] && read -r pid < "$state/LEAD.pid" &&
        [[ $pid =~ ^[1-9][0-9]*$ ]] && kill -0 "$pid" 2>/dev/null; then
        live=1
    fi
    found=0
    while IFS= read -r line || [[ -n $line ]]; do
        [[ $line =~ $pattern ]] || continue
        round=${BASH_REMATCH[4]}
        title=${BASH_REMATCH[5]}
        grep -Fxq -- "$round" "$done_file" && continue
        found=1
        process_round
        printf '%s\n' "$round" >> "$done_file" || exit 1
    done < "$progress" || exit 1
    if (( !live && !found )); then
        log 'exiting (lead finished)'
        exit 0
    fi
    (( live )) && sleep 60
done
