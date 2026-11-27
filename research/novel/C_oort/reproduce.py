#!/usr/bin/env python3
"""Run all experiments in order with the current Python interpreter."""
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
env = os.environ.copy()
env.setdefault("MPLCONFIGDIR", str(ROOT/"out"/".mpl"))
env.setdefault("OMP_NUM_THREADS", "4")
env.setdefault("OPENBLAS_NUM_THREADS", "1")
Path("out").mkdir(exist_ok=True)
for script in ("experiment.py", "rare_flux.py", "validation.py", "report.py"):
    print(f"Running {script}", flush=True)
    subprocess.run([sys.executable, script], env=env, check=True)
