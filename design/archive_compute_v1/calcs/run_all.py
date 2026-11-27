"""Regenerate outputs in dependency order with the invoking Python."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
CALCS = ROOT / "calcs"
SCRIPTS = (
    "02_collector.py", "04_power_beaming.py", "01_mission.py", "03_thermal.py",
    "05_mercury_materials.py", "06_manufacturing.py", "07_logistics.py",
    "08_swarm_ops.py", "09_integration.py",
)


def main():
    (CALCS / "out").mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="dyson-mpl-") as config:
        env = dict(os.environ, MPLCONFIGDIR=config, PYTHONDONTWRITEBYTECODE="1",
                   OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
        for script in (*[CALCS / name for name in SCRIPTS], ROOT / "cad" / "collector.py"):
            print(f"Running {script.relative_to(ROOT)}", flush=True)
            subprocess.run([sys.executable, str(script)], cwd=script.parent, env=env, check=True)


if __name__ == "__main__":
    main()
