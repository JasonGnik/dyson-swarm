#!/bin/bash
set -eu
cd "$(dirname "$0")"
py=../../../.venv-dyson/bin/python
blender=/opt/blender-dl/blender-4.2.3-linux-x64/blender
"$py" views.py
if [ "$#" -eq 0 ]; then set -- hero exploded section fleet service; fi
for view in "$@"; do
  flock /tmp/swarm-blender.lock "$blender" -b --factory-startup -t 4 --python-exit-code 1 -P blender.py -- "$view" > ".work/$view.log" 2>&1
done
