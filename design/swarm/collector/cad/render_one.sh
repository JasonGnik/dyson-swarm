#!/usr/bin/env bash
set -eu
here="$(cd "$(dirname "$0")" && pwd)"
work=${1:?work directory}; shift
for view in "$@"; do
    flock /tmp/swarm-blender.lock /opt/blender-dl/blender-4.2.3-linux-x64/blender -b --factory-startup -t 4 --python-exit-code 1 -P "$here/render.py" -- "$work" "$view" > "$work/$view.log" 2>&1
done
