"""Regenerate the stellar-engine calculations and available CAD."""

import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CALCS = ROOT / "calcs"
SCRIPTS = (
    "01_mirrors.py", "02_engine.py", "03_cases.py", "04_planets.py",
    "05_logistics.py", "06_energy.py", "07_build.py",
)


def main():
    env = dict(os.environ, MPLCONFIGDIR=str(CALCS / "out" / ".matplotlib"),
               PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    required = [CALCS / name for name in SCRIPTS]
    optional = [ROOT / "cad" / name for name in ("mirror.py", "engine_station.py")]
    for script in required + [path for path in optional if path.is_file()]:
        print(f"Running {script.relative_to(ROOT)}", flush=True)
        subprocess.run([sys.executable, str(script)], cwd=script.parent, env=env, check=True)


if __name__ == "__main__":
    main()
