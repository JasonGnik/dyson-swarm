#!/bin/bash
cd /workspace/dyson-swarm/design/review1127/runs
for t in ${@:-AUD SWX CAD1 CAD2 BLK1 BLK2 FILM SPX}; do
 a=$(ps -p $(cat $t.pid) >/dev/null 2>&1 && echo alive || echo DONE)
 e=$(grep -c -E '"type":"(error|turn.failed)"' $t.jsonl)
 echo "$t $a lines=$(wc -l <$t.jsonl) errs=$e last=$( [ -s $t-last.md ] && echo yes || echo no)"
done
grep -h -o -E '"type":"(error|turn.failed)".{0,250}' *.jsonl | tail -3
tail -4 ../CHECKPOINTS.md | cut -c1-220
