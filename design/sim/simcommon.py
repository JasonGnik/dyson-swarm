"""Shared loaders for design/sim. Reads params.yaml and calcs/out JSON in SI floats."""
import json, pathlib, yaml
import pint
ROOT = pathlib.Path(__file__).resolve().parents[1]   # design/
SIM = ROOT / "sim"; OUT = SIM / "out"
ureg = pint.UnitRegistry()

def _input_root(version):
    if version == "v2":
        return ROOT / "archive_v2"
    if version == "v3":
        return ROOT
    raise ValueError(f"Unknown design version: {version!r}")


def load_params(version="v3"):
    return yaml.safe_load((_input_root(version) / "params.yaml").read_text())

def _si(x, path, key="$"):
    if isinstance(x, dict) and set(x) >= {"value", "unit"} and isinstance(x["value"], (int, float)):
        try:
            return float(ureg.Quantity(x["value"], x["unit"]).to_base_units().magnitude)
        except Exception as exc:
            raise ValueError(f"{path}: cannot convert {key} with unit {x['unit']!r} to SI") from exc
    if isinstance(x, dict):
        return {k: _si(v, path, f"{key}.{k}") for k, v in x.items()}
    if isinstance(x, list):
        return [_si(v, path, f"{key}[{i}]") for i, v in enumerate(x)]
    return x

def load_calc(name, version="v3"):
    """name like '03_cases' -> nested dict with {value,unit} converted to SI floats."""
    path = _input_root(version) / "calcs" / "out" / f"{name}.json"
    return _si(json.loads(path.read_text()), path)

def save_json(name, d):
    OUT.mkdir(exist_ok=True)
    p = OUT / f"{name}.json"
    p.write_text(json.dumps(d, indent=2, default=float))
    return p
