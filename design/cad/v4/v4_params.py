"""Shared params loader for CAD v4 (Case S statite cap). Read-only inputs."""
from pathlib import Path
import json, yaml
DESIGN = Path(__file__).resolve().parents[2]
P = yaml.safe_load((DESIGN / "params.yaml").read_text())
STATITE = P["statite"]
SHADE = P["sunshade"]
CONST = P["constants"]
V4 = Path(__file__).resolve().parent
V3 = V4.parent / "v3"
EXPORTS = V4 / "exports"
RENDERS = V4 / "renders"
BLENDER = "/opt/blender-dl/blender-4.2.3-linux-x64/blender"
def ledger(rel):
    """Load a JSON ledger relative to design/, e.g. ledger('calcs/out/01_mirrors.json')."""
    return json.loads((DESIGN / rel).read_text())
