"""Extract the browser's compact, auditable SI input ledger. Run with the design venv."""
import ast
from functools import lru_cache
import json
import math
from pathlib import Path
import re

import yaml

ROOT = Path(__file__).resolve().parents[3]
OUTPUT = ROOT / "web/sim/data/parameters.json"
E = "design/engine/exhibit/exports/"
V5 = "design/engine/cap_v5/out/cap_v5.json"
B = E + "budget.json"
C = "design/swarm/satellite/v2/out/budget.json"


@lru_cache
def read(file):
    with (ROOT / file).open() as stream:
        return yaml.safe_load(stream) if file.endswith(".yaml") else json.load(stream)


def generate():
    values, sources = {}, {}

    def take(name, file, key, transform=None, formula=None):
        data = read(file)
        for part in key.split("."):
            data = data[int(part) if isinstance(data, list) else part]
        values[name] = transform(data) if transform else data
        sources[name] = dict(file=file, key=key)
        if formula:
            sources[name]["formula"] = formula

    for key in ("L_sun_W", "GM_sun_m3_s2", "G_m3_kg_s2", "R_sun_m", "AU_m", "c_m_s", "earth_radius_AU"):
        take(key, "design/params.yaml", "constants." + key, float)
    take("target_ly", "design/params.yaml", "statite.alpha_benchmark_ly")
    for key in ("radius_AU", "panel_m", "slot_pitch_m", "fold_deg", "reference_coated_fraction", "rim_deg"):
        take(key, B, "geometry." + key)
    take("area_m2", B, "geometry.panel_m", lambda n: n*n, "square planform, side²")
    for key in ("cad_dry_kg", "aged_dry_ceiling_kg", "CAD_removable_ballast_kg", "dry_g_per_m2", "ceiling_g_per_m2"):
        take(key, B, "mass." + key)
    take("stop_deg", E+"panel_screens.json", "controls.nominal_optical_stop_deg")
    take("rings", E+"rings.json", "rings")
    take("solar_axis", "design/engine/cap_v5/out/distributed_gravity.json", "spin_axis")
    for age, case in (("fresh", "polar"), ("aged", "aged")):
        prefix = age+"_"
        for field in ("rho", "vane", "rim_bias"):
            take(prefix+field, V5, case+".input."+field)
        for field in ("ring_pressure_Pa", "solar_recoil_correction_N"):
            take(prefix+field, E+"photon_flow.json", "cases."+age+"."+field)
        for field in ("cos_colatitude", "loading_g_m2", "vane_deg", "minus_stop_over_bare", "plus_stop_over_bare",
                      "residual_lateral_over_bare", "collective_stop_reserve_fraction"):
            take(prefix+field, V5, case+".rings_rim_to_pole."+field)
        # Subtract the nominal point-source force once, offline. What remains
        # is the released finite-disk, returned-light and two-face IR correction.
        bare = read(E+"photon_flow.json")["bare_flux_W_m2"] / values["c_m_s"]
        corrected = []
        for i, z in enumerate(values[prefix+"cos_colatitude"]):
            bias = math.radians(values[prefix+"rim_bias"])*math.sqrt(1-z*z)/math.sin(math.radians(values["rim_deg"]))
            vane = values[prefix+"vane"]
            fold = math.tan(math.radians(values["fold_deg"]))
            direct = 0
            for angle, fraction in ((bias, values["reference_coated_fraction"]-vane),
                                    (bias+math.radians(values[prefix+"vane_deg"][i]), vane)):
                mu = 1/math.sqrt(1+fold**2+math.tan(angle)**2)
                rho = values[prefix+"rho"]
                direct += fraction*mu*(1-rho+2*rho*mu**2)
            corrected.append(values[prefix+"ring_pressure_Pa"][i]/bare-direct)
        values[prefix+"transport_correction"] = corrected
        sources[prefix+"transport_correction"] = dict(file=E+"photon_flow.json",
            key="cases."+age+".ring_pressure_Pa", formula="released pressure / (bare_flux_W_m2 / c) minus point-source folded facet coefficient at released command",
            inputs=["fold_deg","rim_deg","reference_coated_fraction","c_m_s"]+
                   [prefix+k for k in ("cos_colatitude","rho","vane","rim_bias","vane_deg")])
        take(prefix+"narrow_loading", V5, "narrow_rim_"+age+".rings_rim_to_pole.loading_g_m2")
        take(prefix+"narrow_cos", V5, "narrow_rim_"+age+".rings_rim_to_pole.cos_colatitude")
        for mode in ("push", "brake"):
            take(prefix+mode+"_N", E+"mission_trace.json", "series."+prefix+mode+".force_N")
    take("travel_rim_deg", V5, "narrow_rim_fresh.input.rim")
    for name,key in (("collector_kg","mass.wet_kg"), ("grown_kg","propellant.grown_wet_kg"),
                     ("collector_budget_beta","propellant.orbit_bias_beta"), ("pv_projected_m2","nominal.PV_projected_m2"),
                     ("available_dv","propellant.available_m_s"), ("required_dv","propellant.required_m_s"),
                     ("margin_dv","propellant.margin_m_s")):
        take(name,C,key)
    take("collector_area_m2", "design/swarm/collector/params.yaml","round2.physical_area_m2")
    for name,key,pattern in (("collector_orbit_AU","configuration",r"at ([\d.]+) AU"),
                             ("collector_span_m","basis.0",r"([\d.]+) m span")):
        take(name,C,key,lambda line:float(re.search(pattern,line)[1]),f"numeric value matching {pattern}")
    # Preserve the aggregate radiation response of the v2 force budget at its
    # design area, then let the runtime apply the loaded area and wet mass.
    val = values
    values["collector_pressure_coefficient"] = (val["collector_budget_beta"] * val["grown_kg"] *
        val["GM_sun_m3_s2"] * 4*math.pi*val["c_m_s"] / (val["L_sun_W"] * val["pv_projected_m2"]))
    sources["collector_pressure_coefficient"] = dict(file=C,key="propellant.orbit_bias_beta",
        inputs=["grown_kg","GM_sun_m3_s2","c_m_s","L_sun_W","pv_projected_m2"],
        formula="beta * grown mass * GM * 4πc / (luminosity * projected area)")

    # Read the constants without importing the producers and their output pipelines.
    def assigned(file, name):
        tree = ast.parse((ROOT / file).read_text())
        return next(n.value for n in tree.body if isinstance(n, ast.Assign)
                    and any(isinstance(t, ast.Name) and t.id == name for t in n.targets))

    file = "design/sim/nbody.py"
    elements = ast.literal_eval(assigned(file, "ELEMENTS"))
    masses = [ast.literal_eval(v.left) + ast.literal_eval(v.right) if isinstance(v, ast.BinOp)
              and isinstance(v.op, ast.Add) else ast.literal_eval(v) for v in assigned(file, "GM_PLANETS").elts]
    values["planets"] = [dict(name=name, elements=list(row), gm_km3_s2=gm)
                         for (name, row), gm in zip(elements.items(), masses, strict=True)]
    sources["planets"] = dict(file=file, key="ELEMENTS, GM_PLANETS",
                              elements="https://ssd.jpl.nasa.gov/planets/approx_pos.html",
                              masses="https://ssd.jpl.nasa.gov/astro_par.html")
    file = "design/engine/cap_v5/calcs/planet_screen.py"
    values["mission_axis"] = ast.literal_eval(assigned(file, "MISSION").args[0])
    sources["mission_axis"] = dict(file=file, key="MISSION", frame="J2000 ecliptic Cartesian")
    exports = "design/engine/caplan/exports/"
    gate = read(exports+"gate_D.json")
    active = read(exports+"sim_params.json")["profiles"]["active"]
    if not (gate["conditional_engineering_passed"] and active["working_design_profile"]):
        raise ValueError("Run D no longer passes the working-design model gate")
    take("active", exports+"sim_params.json", "profiles.active")
    take("active_climate", exports+"caplan_design.json", "active.climate")
    take("active_open_checks", exports+"gate_D.json", "open_checks")
    # All three allocations use captured sunlight at full thrust, upstream of losses.
    # swarm_requirements contains the older outflow_working case and the shared
    # collector reference. Its older customer budget is a different mission.
    for name, key in (
        ("power_total_W", "swarm.total_collector_W"),
        ("power_polar_W", "escape.polar_collector_W"),
        ("power_planets_W", "swarm.planet_collector_W"),
        ("power_shepherds_W", "swarm.cloud_collector_W"),
        ("power_rated_W", "swarm.rated_W"),
        ("polar_conversion", "escape.chain"),
        ("shepherd_unit_force_N", "comet_defense.unit_force_N"),
    ):
        take(name, exports+"caplan_design.json", "active."+key)
    take("reference_collector_m2", exports+"swarm_requirements.json",
         "outflow_working.collector_comparison.projected_aperture_per_v2_m2")
    if not math.isclose(sum(values[k] for k in ("power_polar_W", "power_planets_W",
                                                "power_shepherds_W")), values["power_total_W"]):
        raise ValueError("Active full-thrust allocations do not close")
    return dict(schema=3, values=values, provenance=sources)


if __name__ == "__main__":
    OUTPUT.write_text(json.dumps(generate(), indent=2, allow_nan=False)+"\n")
