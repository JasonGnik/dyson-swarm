"""Shared swarm units, nominal solar constants, and file I/O."""

import json
from pathlib import Path
from types import SimpleNamespace

import pint
import yaml

ROOT = Path(__file__).resolve().parents[1]
ureg = pint.UnitRegistry()
Q_ = ureg.Quantity
C = SimpleNamespace(
    L_sun=Q_(3.828e26, "W"),
    GM_sun=Q_(1.3271244e20, "m^3/s^2"),
    R_sun=Q_(6.957e8, "m"),
    AU=Q_(1, "au"),
    c=Q_(299792458, "m/s"),
    sigma_SB=Q_(5.670374419e-8, "W/m^2/K^4"),
    g0=Q_(9.80665, "m/s^2"),
    mercury_mass=Q_(3.3011e23, "kg"),
)


def load_params(path=ROOT / "swarm_params.yaml"):
    """Return the YAML mapping. Relative paths resolve from the caller's cwd."""
    return yaml.safe_load(Path(path).read_text())


def save_json(path, data):
    """Write JSON. Pint quantities serialize as magnitude and units."""
    def encode(value):
        if isinstance(value, pint.Quantity):
            return {"magnitude": value.magnitude, "units": str(value.units)}
        raise TypeError(f"Cannot serialize {type(value).__name__}")

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=2, default=encode, allow_nan=False) + "\n")
