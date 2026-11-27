"""Check the four round-three completion receipts at three-minute intervals."""
import json
import time
from datetime import datetime, timezone
from pathlib import Path
HERE=Path(__file__).resolve().parent
STATE=HERE/'sync_r3.json'
TAGS=('MOON','MERC','ARCH','COL')

def watch():
    start=time.time()
    if STATE.exists():
        start=datetime.fromisoformat(json.loads(STATE.read_bytes())['started']).timestamp()
    deadline=start+90*60
    while True:
        now=time.time()
        sizes={}
        for tag in TAGS:
            path=HERE.parent/f'runs/{tag}3-last.md'
            sizes[tag]=path.stat().st_size if path.is_file() else 0
        done=all(sizes.values())
        record=dict(started=datetime.fromtimestamp(start,timezone.utc).isoformat(),
                    checked=datetime.fromtimestamp(now,timezone.utc).isoformat(),marker_bytes=sizes,
                    complete=done,timed_out=not done and now>=deadline)
        stage=STATE.with_suffix('.part')
        stage.write_text(json.dumps(record,indent=2)+'\n');stage.replace(STATE)
        if done or now>=deadline:return
        time.sleep(min(180,deadline-now))
if __name__=='__main__':watch()
