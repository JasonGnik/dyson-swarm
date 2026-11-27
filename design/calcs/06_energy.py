"""Statite production energy and a separate factory-energy sensitivity."""
from math import pi

from common import L, P, Q_, read_output, save

p = P["industry"]
s = read_output("01_mirrors")["statite"]
launch = read_output("05_logistics")["mercury_driver"]["electrical"]
inputs = {key: Q_(val, "MJ/kg") for key, val in p["build_energy_MJ_kg"].items()}
inputs["launch"] = launch
build = sum(inputs.values())
life = Q_(p["mirror_life_yr"], "yr")
local_gain = s["recycling_gain"]
incident = L * local_gain / (4*pi*s["radius"]**2)
reflected = (incident * P["statite"]["reflectivity"] * s["area"] / s["mass"]).to("W/kg")
factory_share = p["factory_beam_share"]
factory = reflected * factory_share * p["factory_intercept"] * p["factory_conversion"] * p["availability"]
save("06_energy", dict(
    inputs=inputs, total_build_per_kg=build, build_per_segment=(build*s["segment_mass"]).to("J"),
    cap_build_energy=(build*s["mass"]).to("J"),
    cap_replacement_electric_power=(s["mass"]*build/life).to("W"),
    gross_reflected_power_per_kg=reflected, baseline_harvested_power=Q_(0, "W"),
    baseline_electric_payback=None,
    factory_diversion_sensitivity=dict(
        fraction=factory_share, electrical_power_per_kg=factory, payback=(build/factory).to("day"),
        lifetime_eroi=(factory*life/build).to("").m,
        status="ASSUMPTION: reuses v2 factory capture and conversion factors. Diverting cap reflections changes recycling and thrust and requires re-tracing."),
    build_status="ASSUMPTION: inherited v2 processing allowances plus Mercury escape. Placement and shade production energy are UNVERIFIED."))
