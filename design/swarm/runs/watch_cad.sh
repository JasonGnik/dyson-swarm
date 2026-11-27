#!/bin/bash
# launch CAD-<TAG> once <sub>/notes/cad_spec.md exists and the designer has published out json
S=/workspace/dyson-swarm/design/swarm
declare -A M=([COL]=collector [BEAM]=beaming [MOON]=moon [MERC]=mercury [LOG]=logistics)
while true; do
  left=0
  for t in COL BEAM MOON MERC LOG; do
    [ -f $S/runs/CAD$t.pid ] && continue
    left=1
    d=${M[$t]}
    if [ -f $S/$d/notes/cad_spec.md ] && ls $S/$d/out/*.json >/dev/null 2>&1; then
      sleep 120; bash $S/runs/launch.sh CAD$t; echo "$(date +%H:%M) launched CAD$t" >> $S/runs/watch.log
    fi
  done
  [ $left = 0 ] && break
  sleep 60
done
