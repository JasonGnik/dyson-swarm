"""Read-only census. No source mutation or reliance on file owner/mtime as author."""
import csv
import json
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ZONE = ZoneInfo("America/Chicago")
CUTOFF = datetime(2026, 11, 27, 4, 8, tzinfo=ZONE)
NEW_ROUND = datetime(2026, 11, 27, 8, 4, tzinfo=ZONE)


def write(name, header, rows):
    with (HERE / name).open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(header)
        writer.writerows(sorted(rows))


def visit():
    for tree in ("design", "research"):
        for base, dirs, files in os.walk(ROOT / tree):
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in
                       {"venv", "site-packages", "__pycache__"}]
            for name in files:
                yield Path(base, name)


late, runs, status = [], [], []
for path in visit():
    rel = path.relative_to(ROOT).as_posix()
    stamp = datetime.fromtimestamp(path.stat().st_mtime, ZONE)
    name = path.name.lower()
    if "checkpoint" in name or ("status" in name and name.endswith(".md")):
        if path.suffix.lower() in {".md", ".txt", ".log"}:
            lines = path.read_text(errors="replace").splitlines()
            keys = ("executor", "by hand", "limit hit", "usage limit", "no codex", "orchestrat",
                    "reran", "0 w firm", "added calcs", "drafted", "wrote", "recovery as")
            marks = [str(i) for i, line in enumerate(lines, 1) if any(k in line.lower() for k in keys)]
            status.append((rel, len(lines), ",".join(marks)))
    if CUTOFF <= stamp and not rel.startswith("design/review1127/aud/"):
        late.append((rel, stamp.isoformat(), "overnight" if stamp < NEW_ROUND else "review setup/current"))
    if "runs" not in rel.split("/") and "runs_v1" not in rel.split("/"):
        continue
    if path.suffix != ".jsonl":
        continue
    types, event_times = [], []
    for line in path.read_text(errors="replace").splitlines():
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        types.append(entry.get("type", ""))
        if "timestamp" in entry:
            event_times.append(entry["timestamp"])
    last = path.with_name(path.stem + "-last.md")
    runs.append((rel, stamp.isoformat(), types[-1] if types else "empty",
                 ";".join(event_times[:1]+event_times[-1:]), last.stat().st_size if last.exists() else "",
                 datetime.fromtimestamp(last.stat().st_mtime, ZONE).isoformat() if last.exists() else ""))
write("file-times.csv", ("path", "mtime_Chicago", "window"), late)
write("status-index.csv", ("path", "lines_scanned", "keyword_lines"), status)
write("run-index.csv", ("log", "mtime_Chicago", "last_event", "embedded_times",
                        "last_message_bytes_if_present", "last_message_mtime_Chicago"), runs)
