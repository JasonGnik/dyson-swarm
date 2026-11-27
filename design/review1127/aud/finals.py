"""Index final messages separately, including archived copies without a JSONL sibling."""
import csv
import hashlib
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
here=Path(__file__).resolve().parent
root=here.parents[2]
rows=[]
for folder in ("design","research"):
    for base,dirs,files in os.walk(root/folder):
        dirs[:]=[d for d in dirs if not d.startswith(".") and d not in {"venv","site-packages","__pycache__"}]
        for name in files:
            if not name.endswith("-last.md"):
                continue
            path=Path(base,name)
            content=path.read_bytes()
            flags=[word for word in ("executor","by hand","usage limit","no codex") if word in content.decode(errors="replace").lower()]
            rows.append((str(path.relative_to(root)),len(content),datetime.fromtimestamp(path.stat().st_mtime,
                       ZoneInfo("America/Chicago")).isoformat(),hashlib.sha256(content).hexdigest(),
                       path.with_name(name.removesuffix("-last.md")+".jsonl").exists(),",".join(flags)))
with (here/"final-messages.csv").open("w",newline="") as f:
    writer=csv.writer(f)
    writer.writerow(("path","bytes","mtime_Chicago","sha256","sibling_jsonl","keyword_hits"))
    writer.writerows(sorted(rows))
