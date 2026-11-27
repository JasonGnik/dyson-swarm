"""Shared params loader for CAD v3. Dims come from design/params.yaml (read-only)."""
from pathlib import Path
import yaml
DESIGN = Path(__file__).resolve().parents[2]
P = yaml.safe_load((DESIGN / "params.yaml").read_text())
MIRROR = P["cad"]["mirror"]
STATION = P["cad"]["engine_station"]
LIFT = P["lifting_mirror"]
ENGINE = P["engine"]
CONST = P["constants"]
V3 = Path(__file__).resolve().parent
EXPORTS = V3 / "exports"
RENDERS = V3 / "renders"
BLENDER = "/opt/blender-dl/blender-4.2.3-linux-x64/blender"
