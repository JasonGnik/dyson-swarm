"""Iteration 0: optimistic continuous envelope, superseded by model.py."""
import math
from pathlib import Path
import sys
BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE.parent / "calcs"))
from swarm_common import C, Q_, load_params, save_json

p = load_params(BASE / "params.yaml")
c = p["collector_proxy"]
watts = (C.L_sun * Q_(c["sun_facing_area_m2"], "m^2") /
         (4 * math.pi * (C.AU * c["orbit_AU"])**2)).to("W").magnitude
mass = c["installed_mass_kg"]
years = list(range(31))
factory = [100000 * 2**(max(y-3, 0)/3) for y in years]
kits = [0 if y <= 3 else 0.45*factory[y-1]/mass for y in years]
power = [sum(kits[max(0,i-4):i+1])*watts for i in years]
ore = max(v / (p["feed_mass_fractions"][k] * p["recovery"][k])
          for k,v in c["elemental_mass_fractions"].items() if k != "imported")
def report():
    return dict(status="PROVISIONAL iteration 0, fractional kits; no import, plant or heat constraints. See notes/iterations.md.",
        interface="local collector proxy", years_after_seed_arrival=years, factory_mass_kg=factory,
        collector_elements_produced_per_year=kits, captured_power_W=power,
        captured_fraction_L_sun=[w/C.L_sun.magnitude for w in power],
        early_doubling_time_yr=dict(optimistic=1.5,central=3,pessimistic=7),
        ore_kg_per_kg_installed=ore,
        product_by_element_kg_per_kit={k:v*mass for k,v in c["elemental_mass_fractions"].items()},
        targets=[dict(capture_fraction=f,installed_mass_kg=f*C.L_sun.magnitude/watts*mass,
                      first_fill_ore_fraction_mercury=f*C.L_sun.magnitude/watts*mass*ore/C.mercury_mass.magnitude)
                 for f in p["targets"]])
if __name__ == "__main__":
    save_json(BASE / "out" / "first_pass.json", report())
