"""Read-only owner inputs. Each run records a content fingerprint for its inputs."""
import hashlib
import json
from pathlib import Path

import pint

HERE = Path(__file__).resolve().parent
SWARM = HERE.parents[1] / "swarm"
U = pint.UnitRegistry()
INPUTS = {}


def data(path):
    raw = (SWARM / path).read_bytes()
    INPUTS[path] = hashlib.sha256(raw).hexdigest()
    return json.loads(raw)


def save(name, results):
    results["input_sha256"] = INPUTS
    (HERE / name).write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
