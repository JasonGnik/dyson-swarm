"""Extend the existing cargo trade to earlier dates using its identical spacecraft."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT.parent / "logistics/calcs"))
from trajectories import optimize_route
from arrival import solve, lander


def main():
    vehicle, burn = lander()
    windows = []
    for year in (2036, 2038, 2040, 2042, 2044, 2048, 2050, 2052):
        for assist in (False, True):
            route = optimize_route(year, assist)
            if route:
                record = solve(route, vehicle, burn)
                record["max_leg_residual_km"] = max(leg["terminal_position_residual_km"] for leg in route["legs"])
                windows.append(record)
    (ROOT / "out/early_windows.json").write_text(json.dumps(windows, indent=1) + "\n")


if __name__ == "__main__":
    main()
