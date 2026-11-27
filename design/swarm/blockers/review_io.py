"""Shared review I/O. Each calculation is run from its own file using the design venv."""
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "calcs"))
from swarm_common import C, Q_, save_json

def read(name):
    return json.loads((ROOT / name).read_text())

def put(name, value):
    save_json(ROOT / name, value)

def table(name, rows):
    with (ROOT / name).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

def check(value, expected):
    if not math.isclose(value, expected, rel_tol=1e-9, abs_tol=2e-6):
        raise ValueError(f"{value} differs from {expected}")

def fingerprints(names):
    return {n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names}
