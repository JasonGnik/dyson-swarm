"""Shared loader: units registry + params.yaml. Usage: from common import ureg, Q_, P, save"""
import json, pathlib, yaml, pint
ROOT = pathlib.Path(__file__).resolve().parent.parent
ureg = pint.UnitRegistry(); Q_ = ureg.Quantity
ureg.define("jansky = 1e-26 * watt / meter**2 / hertz = Jy")
P = yaml.safe_load((ROOT / "params.yaml").read_text())
def save(name, d):
    """Write results dict (values may be pint Quantities) to calcs/out/<name>.json with units."""
    def conv(v):
        if isinstance(v, pint.Quantity):
            return {"value": float(v.magnitude), "unit": str(v.units)}
        if isinstance(v, dict): return {k: conv(x) for k, x in v.items()}
        if isinstance(v, (list, tuple)): return [conv(x) for x in v]
        return v
    out = ROOT / "calcs" / "out"; out.mkdir(exist_ok=True)
    (out / f"{name}.json").write_text(json.dumps(conv(d), indent=2))


def read_output(name):
    """Restore quantities from a subsystem JSON output."""
    def restore(value):
        if isinstance(value, dict):
            if set(value) == {"value", "unit"}:
                return Q_(value["value"], value["unit"])
            return {key: restore(item) for key, item in value.items()}
        if isinstance(value, list):
            return [restore(item) for item in value]
        return value

    return restore(json.loads((ROOT / "calcs" / "out" / f"{name}.json").read_text()))


def phase_radius(phase):
    radius = {
        "phase1": P["phase1"]["orbit_radius_AU"],
        "phase2": P["baseline"]["orbit_radius_AU"],
        "phase3": P["mercury"]["phase3_radius_AU"],
    }[phase]
    return Q_(radius * P["constants"]["AU_m"], "m")
