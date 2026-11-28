#!/usr/bin/env bash
set -eu
v2="$(cd "$(dirname "$0")/.." && pwd)"
work="$v2/.work/runB"
mkdir -p "$work"
export TMPDIR="$work" XDG_CACHE_HOME="$work" BLENDER_USER_RESOURCES="$work" PYTHONDONTWRITEBYTECODE=1
node "$v2/render/decode.cjs"
if [ "$#" -eq 0 ]; then set -- exploded_hinge compute_cutaway heat_path overview detail_pv; fi
for shot in "$@"; do
  "${BLENDER:-/opt/blender-dl/blender-4.2.3-linux-x64/blender}" -b -t 8 --python-exit-code 1 -P "$v2/render/plates.py" -- "$shot" > "$work/$shot.log" 2>&1
done
