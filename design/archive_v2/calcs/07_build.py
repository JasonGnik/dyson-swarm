"""Factory mass and first-pass production with a mirror replacement sensitivity."""
from math import expm1, log, log1p

from scipy.integrate import quad
from scipy.optimize import brentq

from common import C, P, Q_, read_output, save

p = P["industry"]
seed = Q_(p["seed_kg"], "kg")
mercury = Q_(C["M_mercury_kg"], "kg")
throughput = Q_(p["specific_throughput_per_yr"], "1/yr")
lifetime = Q_(p["mirror_life_yr"], "yr")
closure = p["factory_mass_closure"]


def schedule(target, doubling, replace):
    growth = log(2)/Q_(doubling, "yr")
    time = (log1p((target*growth/(seed*throughput)).to("").m)/growth).to("yr")
    replacement_time = None
    if replace:
        # Deterministic lifetime: active stock is production in the last life window.
        life_active_stock = seed*throughput/growth*expm1((growth*lifetime).to("").m)
        replacement_time = (time if target <= life_active_stock else
                            lifetime+log((target/life_active_stock).to("").m)/growth).to("yr")
    completion = replacement_time if replace else time
    factory = seed*(1+expm1((growth*completion).to("").m))
    imports = (factory-seed)*(1-closure)
    produced = seed*throughput/growth*expm1((growth*completion).to("").m)
    ore = (factory-seed)*closure + (produced/p["mirror_recovery"] if replace else produced)
    return dict(first_pass=time, with_replacement=replacement_time, factory_at_completion=factory,
                cumulative_output=produced.to("kg"), factory_imports=imports.to("kg"),
                peak_factory_import_rate=(factory*growth*(1-closure)).to("kg/yr"),
                linear_first_pass=(target/(seed*throughput)).to("yr"),
                linear_max_active_mirror_stock=(seed*throughput*lifetime).to("kg") if replace else None,
                finished_mass_fraction_of_mercury=(target/mercury).to(""),
                mercury_feedstock_fraction=(ore/mercury).to(""))


def constrained_schedule(mirror_target, station_target, ore_multiplier):
    limits = p["commissioning_sensitivity"]
    growth = log(2)/p["doubling_time_yr"]
    import_rate = Q_(limits["max_factory_import_kg_s"], "kg/s").to("kg/yr").m
    output_cap = Q_(limits["max_mirror_ore_kg_s"], "kg/s").to("kg/yr").m*p["mirror_recovery"]*ore_multiplier
    factory_growth_cap = import_rate/(1-closure)
    transition = max(0, log(factory_growth_cap/(growth*seed.m))/growth)
    transition_mass = seed.m*(1+expm1(growth*transition))
    specific_rate = throughput.m
    active_target = (mirror_target/p["availability"]).to("kg").m

    def factory_mass(time):
        if time < transition:
            return seed.m*(1+expm1(growth*time))
        return transition_mass+factory_growth_cap*(time-transition)

    def output(time):
        return min(output_cap, specific_rate*factory_mass(time))

    def produced(start, end):
        points = [transition] if start < transition < end else None
        return quad(output, start, end, points=points, epsrel=1e-9)[0]

    def reach(residual):
        if residual(0) >= 0:
            return 0
        end = 1
        while residual(end) < 0:
            end *= 2
        return brentq(residual, 0, end)

    # Stage the station first using mirror-rate equivalents. Then build
    # mirror inventory, including expiration, and continue through checkout.
    station_complete = reach(lambda t: produced(0, t)-station_target.to("kg").m)
    capacity = dict(availability_adjusted_target=Q_(active_target, "kg"),
                    max_active_mirror_stock=Q_(output_cap*lifetime.m, "kg"),
                    finished_output_cap=Q_(output_cap, "kg/yr").to("kg/s"))
    if output_cap*lifetime.m < active_target:
        return dict(station_mass_equivalent_complete=Q_(station_complete, "yr"),
                    commissioned=None, **capacity)
    if output_cap*lifetime.m == active_target:
        mirrors_complete = max(station_complete, reach(lambda t: specific_rate*factory_mass(t)-output_cap))+lifetime.m
    else:
        mirrors_complete = station_complete+reach(lambda t: produced(
            max(station_complete, station_complete+t-lifetime.m), station_complete+t)-active_target)
    return dict(station_mass_equivalent_complete=Q_(station_complete, "yr"),
                mirror_inventory_ready=Q_(mirrors_complete, "yr"),
                commissioned=Q_(mirrors_complete+limits["checkout_yr"], "yr"),
                **capacity)


cases = read_output("03_cases")["cases"]
engines = read_output("02_engine")
targets = {key: (row["mirror_mass"], True) for key, row in cases.items()}
targets["R_station"] = (engines["realistic"]["station_and_radiators_mass"], False)
targets["R0_station"] = (engines["fallback"]["station_and_radiators_mass"], False)
targets["C_corrected_station"] = (engines["corrected_ceiling"]["station_and_radiators_mass"], False)
save("07_build", dict(
    baseline={key: schedule(mass, p["doubling_time_yr"], replace)
              for key, (mass, replace) in targets.items()},
    doubling_sensitivity={str(dt): {key: schedule(mass, dt, replace)
                                   for key, (mass, replace) in targets.items()}
                         for dt in p["doubling_sensitivity_yr"]},
    commissioning_sensitivity={
        label: constrained_schedule(targets["R"][0], targets["R_station"][0], multiplier)
        for label, multiplier in (("tight_ore", 1), ("relaxed_ore",
            p["commissioning_sensitivity"]["relaxed_mirror_ore_multiplier"]))},
    seed=seed, throughput=throughput, closure_fraction=closure,
    status="Assumes separate replication and output capacity; station rows use mirror-rate mass equivalents only"))
