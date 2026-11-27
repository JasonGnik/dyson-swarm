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
    ore = (factory-seed)*closure + produced/p["mirror_recovery"]
    return dict(first_pass=time, with_replacement=replacement_time, factory_at_completion=factory,
                cumulative_output=produced.to("kg"), factory_imports=imports.to("kg"),
                peak_factory_import_rate=(factory*growth*(1-closure)).to("kg/yr"),
                linear_first_pass=(target/(seed*throughput)).to("yr"),
                linear_max_active_element_stock=(seed*throughput*lifetime).to("kg") if replace else None,
                finished_mass_fraction_of_mercury=(target/mercury).to(""),
                mercury_feedstock_fraction=(ore/mercury).to(""))


def constrained_schedule(cap_target, shade_target, ore_multiplier, life_yr):
    limits = p["commissioning_sensitivity"]
    growth = log(2)/p["doubling_time_yr"]
    import_rate = Q_(limits["max_factory_import_kg_s"], "kg/s").to("kg/yr").m
    output_cap = Q_(limits["max_mirror_ore_kg_s"], "kg/s").to("kg/yr").m*p["mirror_recovery"]*ore_multiplier
    factory_growth_cap = import_rate/(1-closure)
    transition = max(0, log(factory_growth_cap/(growth*seed.m))/growth)
    transition_mass = seed.m*(1+expm1(growth*transition))
    specific_rate = throughput.m
    active_target = (cap_target/p["availability"]).to("kg").m

    def factory_mass(time):
        if time < transition:
            return seed.m*(1+expm1(growth*time))
        return transition_mass+factory_growth_cap*(time-transition)

    def output(time):
        return min(output_cap, specific_rate*factory_mass(time))

    # Include both production-rate kinks in the integration window.
    saturation_mass = output_cap / specific_rate
    if saturation_mass <= transition_mass:
        saturation = max(0, log(saturation_mass / seed.m) / growth)
    else:
        saturation = transition + (saturation_mass-transition_mass)/factory_growth_cap

    def produced(start, end):
        points = [t for t in (transition, saturation) if start < t < end]
        return quad(output, start, end, points=points, epsrel=1e-9)[0]

    def reach(residual):
        if residual(0) >= 0:
            return 0
        end = 1
        while residual(end) < 0:
            end *= 2
        return brentq(residual, 0, end)

    # Stage the shade first using film-rate mass equivalents, then stock
    # the working cap with replacement and allow time for checkout.
    shade_complete = reach(lambda t: produced(0, t)-shade_target.to("kg").m)
    capacity = dict(lifetime_margin=Q_(life_yr-active_target/output_cap, "yr"),
                    feasible=output_cap*life_yr >= active_target,
                    availability_adjusted_target=Q_(active_target, "kg"),
                    max_active_element_stock=Q_(output_cap*life_yr, "kg"),
                    finished_output_cap=Q_(output_cap, "kg/yr").to("kg/s"),
                    minimum_lifetime_at_output_cap=Q_(active_target/output_cap, "yr"))
    if output_cap*life_yr < active_target:
        return dict(shade_mass_equivalent_complete=Q_(shade_complete, "yr"),
                    commissioned=None, **capacity)
    if output_cap*life_yr == active_target:
        cap_complete = max(shade_complete, saturation)+life_yr
    else:
        cap_complete = shade_complete+reach(lambda t: produced(
            max(shade_complete, shade_complete+t-life_yr), shade_complete+t)-active_target)
    return dict(shade_mass_equivalent_complete=Q_(shade_complete, "yr"),
                element_inventory_ready=Q_(cap_complete, "yr"),
                commissioned=Q_(cap_complete+limits["checkout_yr"], "yr"),
                **capacity)


hardware = read_output("01_mirrors")
cap_mass = hardware["statite"]["mass"]
shade_mass = hardware["earth_sunshade"]["mass"]
targets = {"S_cap": (cap_mass, True), "Earth_shade_mass_equivalent": (shade_mass, False)}


def ore_scenarios(life_yr):
    return {label: constrained_schedule(cap_mass, shade_mass, multiplier, life_yr)
            for label, multiplier in (("tight_ore", 1), ("relaxed_ore",
                p["commissioning_sensitivity"]["relaxed_mirror_ore_multiplier"]))}


def replacement_inventory():
    """Virgin ore for the availability-adjusted stock and its rolling replacements."""
    stock = cap_mass/p["availability"]
    yield_from_ore = p["mirror_recovery"]
    initial_ore = stock/yield_from_ore
    horizon = Q_(10, "Myr")
    remaining = mercury-initial_ore
    if remaining.m <= 0:
        raise ValueError("First stock consumes the entire ten-Myr mining allocation")
    required_recovery = max(0., 1-(remaining*lifetime/(initial_ore*horizon)).to("").m)
    scenarios = []
    selected = p["retired_panel_recycle_fraction"]
    for recycle in sorted(set([selected, *p["retired_panel_recycle_scenarios"]])):
        if not 0 <= recycle <= 1:
            raise ValueError("Net retired-panel recovery must be between zero and one")
        ore_rate = (initial_ore*(1-recycle)/lifetime).to("kg/Myr")
        total = initial_ore+ore_rate*horizon
        scenarios.append(dict(retired_panel_recycle_fraction=recycle, virgin_ore_rate=ore_rate,
                              mercury_masses_per_Myr=(ore_rate*Q_(1, "Myr")/mercury).to("").m,
                              total_mercury_masses_in_first_10_Myr=(total/mercury).to("").m,
                              within_first_10_Myr_budget=bool(total <= mercury),
                              minimum_life_replacements_only=(initial_ore*(1-recycle)*horizon/mercury).to("yr"),
                              minimum_life_including_first_stock=(initial_ore*(1-recycle)*horizon/remaining).to("yr")))
    return dict(stock=stock, initial_virgin_ore=initial_ore, replacement_rate=(stock/lifetime).to("kg/s"),
                selected_recycle_fraction=selected, scenarios=scenarios,
                minimum_recycle_at_required_life=required_recovery,
                minimum_recycle_replacements_only=max(0., 1-(mercury*lifetime/(initial_ore*horizon)).to("").m),
                budget=mercury, horizon=horizon,
                status="Cap stock and replacements only. Constant annualized turnover. Recovery is usable finished material per retired kg after collection and reprocessing. Initial stock is virgin. Other mining uses, net recovery and durability UNVERIFIED.")


save("07_build", dict(
    replacement_inventory=replacement_inventory(),
    baseline={key: schedule(mass, p["doubling_time_yr"], replace)
              for key, (mass, replace) in targets.items()},
    doubling_sensitivity={str(dt): {key: schedule(mass, dt, replace)
                                   for key, (mass, replace) in targets.items()}
                         for dt in p["doubling_sensitivity_yr"]},
    commissioning_sensitivity=ore_scenarios(lifetime.m),
    deployment_status=hardware["statite"]["deployment_status"],
    commissioning_scope="Conditional stock accumulation and checkout dates. Flight commissioning is UNVERIFIED.",
    film_life_sensitivity_yr={str(life): ore_scenarios(life) for life in p["film_life_sensitivity_yr"]},
    lifetime_status="DESIGN REQUIREMENT (ASSUMPTION/UNVERIFIED). Static statite film durability needs qualification.",
    cap_finished_mass=cap_mass, shade_finished_mass=shade_mass, assumed_lifetime=lifetime,
    seed=seed, throughput=throughput, closure_fraction=closure,
    status="ASSUMPTION: inherited speculative factory model; shade uses film-rate mass equivalents. Unconstrained build omits ore and import throughput caps."))
