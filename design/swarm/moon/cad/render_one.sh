#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
work=$1
key=$2
shift 2
flock /tmp/swarm-blender.lock /opt/blender-dl/blender-4.2.3-linux-x64/blender -b --factory-startup -t 4 --python-exit-code 1 -P "$here/render.py" -- "$work" "$key" "$@"
