"""Sample the six publisher completion markers every three minutes for up to 90 minutes."""
import datetime
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TAGS = ['COL', 'BEAM', 'MOON', 'MERC', 'LOG', 'ARCH']
STATE = ROOT / 'bom/out/synchronization.json'


def markers():
    return {tag: path.stat().st_size if path.exists() else 0
            for tag in TAGS for path in [ROOT / f'runs/{tag}2-last.md']}


def poll():
    start = time.monotonic()
    observations = []
    while True:
        sizes = markers()
        elapsed = time.monotonic() - start
        status = 'complete' if all(sizes.values()) else ('timeout' if elapsed >= 5400 else 'waiting')
        observations.append(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                                 elapsed_s=round(elapsed, 1), marker_bytes=sizes))
        tmp = STATE.with_suffix('.tmp')
        tmp.write_text(json.dumps(dict(status=status, observations=observations), indent=2) + '\n')
        tmp.replace(STATE)
        if status != 'waiting':
            return
        time.sleep(min(180, 5400 - elapsed))


if __name__ == '__main__':
    poll()
