#!/bin/sh
set -eu
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
work="$here/../.work/runB"
mkdir -p "$work"
export TMPDIR="$work" XDG_CACHE_HOME="$work" BLENDER_USER_RESOURCES="$work" PYTHONDONTWRITEBYTECODE=1
blender=${BLENDER:-/opt/blender-dl/blender-4.2.3-linux-x64/blender}
node "$here/decode.cjs" engine_detail
node "$here/decode.cjs" engine_bay
"${CAD_PYTHON:-$here/../../../.venv-dyson/bin/python}" -B "$here/print_meshes.py"
if [ "$#" -eq 0 ]; then set -- engine_over_sun tile cell drive carriage sensor edge_joint_exploded finishes; fi
for shot in "$@"; do
  "$blender" -b -noaudio --factory-startup -t 8 --python-exit-code 1 -P "$here/plates.py" -- "$shot"
done
