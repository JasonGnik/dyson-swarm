"""Run analytic simulation tests and optionally regenerate physics snapshots."""
import argparse
import os
from pathlib import Path
import subprocess

SIM = Path(__file__).resolve().parent
ROOT = SIM.parent
PYTHON = ROOT / ".venv-dyson" / "bin" / "python"
MODULES = ("light_delivery", "mirror_dynamics", "station_dynamics",
           "planets8", "nbody", "hotspot_lift")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--production", action="store_true", help="run all production scripts after tests pass")
    args = parser.parse_args()
    env = dict(os.environ, OMP_NUM_THREADS="1", NUMBA_NUM_THREADS="2",
               PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1")
    tests = subprocess.run([PYTHON, "-m", "pytest", "-q", "-p", "no:cacheprovider", "sim/tests"],
                           cwd=ROOT, env=env)
    if tests.returncode:
        print("Analytic validation FAIL. Production skipped.")
        return 1
    if not args.production:
        print("Analytic validation PASS. Production skipped.")
        return 0

    failed = []
    for module in MODULES:
        print(f"Running {module}", flush=True)
        try:
            result = subprocess.run([PYTHON, SIM / f"{module}.py"], cwd=ROOT, env=env,
                                    timeout=12 * 60 if module == "nbody" else 10 * 60)
        except subprocess.TimeoutExpired:
            print(f"{module} exceeded its production time limit.", flush=True)
            failed.append(module)
        else:
            if result.returncode:
                failed.append(module)
    print(f"Analytic validation PASS. Production {len(MODULES) - len(failed)}/{len(MODULES)} passed.")
    if failed:
        print("Production failures — " + ", ".join(failed))
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
