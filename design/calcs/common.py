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


C = P["constants"]
L = Q_(C["L_sun_W"], "W")
GM = Q_(C["GM_sun_m3_s2"], "m^3/s^2")
M = (GM / Q_(C["G_m3_kg_s2"], "m^3/kg/s^2")).to("kg")
AU = Q_(C["AU_m"], "m")
RS = Q_(C["R_sun_m"], "m")
c = Q_(C["c_m_s"], "m/s")
SB = Q_(C["sigma_SB"], "W/m^2/K^4")


def source_json(path):
    return json.loads((ROOT / path).read_text())


def polar_step_caps():
    """30% margin, continuous step at each matching horizon."""
    profiles = source_json("sim/out/mission_profile.json")

    def step(rows):
        return next(row["a_max_m_s2"] for row in rows
                    if len(row["pulses"]) == 1 and row["pulses"][0]["ramp_kyr"] == 0)

    caps = {row["burn_Myr"]: step(row["profiles"]) for row in profiles["polar_caps"]}
    for row in profiles["polar_distance_search"]:
        caps[row["horizon_Myr"]] = step(row["continuous_variants"])
    return {t: Q_(caps[t], "m/s^2") for t in P["engine"]["report_times_Myr"]}
