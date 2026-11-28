#!/usr/bin/env bash
# Render sequentially with the local 4.2 LTS package or a conventional Blender executable.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
design=$(cd "$here/../../.." && pwd)
collector="$design/swarm/satellite/v2"
exhibit="$design/engine/exhibit"
caplan="$design/engine/caplan"
work="$caplan/.work"
mkdir -p "$work" "$exhibit/.work/runB" "$collector/.work/runB"
export TMPDIR="$work" XDG_CACHE_HOME="$work" BLENDER_USER_RESOURCES="$work" PYTHONDONTWRITEBYTECODE=1
if [[ -n "${BLENDER:-}" ]]; then
  blender=("$BLENDER")
elif [[ -f "$work/runtime.py" && -d "$work/blender-runtime/4.2" ]]; then
  blender=(python3 -B "$work/runtime.py")
else
  blender=(blender)
fi
if (($#==0)); then
  set -- overview exploded_hinge compute_cutaway engine_over_sun bay_closeup outflow_engine station_or_receiver planet_control comet_shepherd
fi
for shot in "$@"; do
  case "$shot" in
    overview|exploded_hinge|compute_cutaway)
      if [[ ! -f "$collector/.work/runB/masters.bin" || ! -f "$collector/.work/runB/masters.json" ]]; then node "$collector/render/decode.cjs"; fi
      if [[ "$shot" == exploded_hinge && ! -f "$collector/.work/runB/hinge.npz" ]]; then
        "${CAD_PYTHON:-$design/.venv-dyson/bin/python}" -B "$collector/render/hinge_detail.py"
      fi ;;
    engine_over_sun|bay_closeup)
      asset=engine_bay
      if [[ "$shot" == bay_closeup ]]; then asset=engine_detail; fi
      if [[ ! -f "$exhibit/.work/runB/$asset.bin" || ! -f "$exhibit/.work/runB/$asset.json" ]]; then node "$here/decode.cjs" "$asset"; fi ;;
    outflow_engine|station_or_receiver|planet_control|comet_shepherd)
      if [[ ! -f "$work/active_control.bin" || ! -f "$work/active_control.json" ]]; then node "$caplan/render/decode.cjs" active_control; fi ;;
    *) echo "Unknown photograph $shot" >&2; exit 2 ;;
  esac
  "${blender[@]}" -b --factory-startup -t 8 --python-exit-code 1 -P "$here/photo.py" -- "$shot"
done
