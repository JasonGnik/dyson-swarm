"""Shared locations and atomic publications. Source ledgers are read-only."""
from pathlib import Path
import hashlib
import json
BASE = Path(__file__).resolve().parent
DESIGN = BASE.parents[1]
V5 = BASE.parent / 'cap_v5'
LEGACY = V5 / 'panel/cad'
COLLECTOR = DESIGN / 'swarm/satellite/v2/cad'
EXPORT = BASE / 'exports'
def read(path):
    return json.loads(Path(path).read_text())
def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def publish(path, data):
    tmp = path.with_suffix(path.suffix + '.partial')
    tmp.write_text(data if isinstance(data, str) else json.dumps(data, separators=(',', ':'), allow_nan=False) + '\n')
    tmp.replace(path)
