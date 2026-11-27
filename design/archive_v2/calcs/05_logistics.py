"""Staged delivery and transfer budgets under circular patched-conic assumptions."""
from math import ceil, exp, pi

from common import AU, C, GM, P, Q_, read_output, save

p = P["industry"]
m = read_output("01_mirrors")["lifting"]
earth = C["earth_radius_AU"]*AU
mercury = C["a_mercury_AU"]*AU
working = m["radius"]
g0 = Q_(C["g0_m_s2"], "m/s^2")


def transfer(start, end):
    semimajor = (start+end)/2

    def burn(r):
        return abs((GM*(2/r-1/semimajor))**0.5-(GM/r)**0.5).to("km/s")

    departure, arrival = burn(start), burn(end)
    delta_v = departure+arrival
    sail_accel = m["beta"]*GM/max(start, end)**2*p["sail_tangential_fraction"]
    # Integrate dr/dt from angular momentum for a nearly circular SRP orbit.
    effective_gm = GM*(1-m["beta"])
    tangential_gm = m["beta"]*GM*p["sail_tangential_fraction"]
    spiral_time = effective_gm**0.5*abs(end**1.5-start**1.5)/(3*tangential_gm)
    return dict(departure=departure, arrival=arrival, delta_v=delta_v,
                sail_circular_spiral_time=spiral_time.to("day"),
                hohmann_coast=(pi*(semimajor**3/GM)**0.5).to("day"),
                sail_tangential_acceleration=sail_accel.to("m/s^2"),
                sail_impulse_time_proxy=(delta_v/sail_accel).to("day"))


def launch(speed_key):
    speed = Q_(C[speed_key], "km/s")
    return dict(escape_speed=speed, kinetic=(speed**2/2).to("MJ/kg"),
                electrical=(speed**2/(2*p["mass_driver_efficiency"])).to("MJ/kg"))


inbound = transfer(earth, mercury)
sep_ratio = exp((inbound["delta_v"]/(g0*Q_(p["sep_Isp_s"], "s"))).to("").m)
seed = Q_(p["seed_kg"], "kg")
station = read_output("02_engine")["realistic"]["station_and_radiators_mass"]
asteroids = Q_(p["asteroid_consumables_kg"], "kg")+station*p["asteroid_station_mass_fraction"]
usable_payload = p["lunar_payload_kg"]*p["lunar_payload_derate"]
save("05_logistics", dict(
    derated_lunar_payload_allowance=Q_(usable_payload, "kg"),
    derated_lunar_payload_flights=ceil(p["seed_kg"]/usable_payload),
    lunar_landed_payload_allowance=Q_(p["lunar_payload_kg"], "kg"),
    baseline_lunar_payload_flights=ceil(p["seed_kg"]/p["lunar_payload_kg"]),
    lunar_payload_flight_sensitivity=[dict(seed=Q_(mass, "kg"),
                                          flights=ceil(mass/p["lunar_payload_kg"]),
                                          derated_flights=ceil(mass/usable_payload))
                                      for mass in p["seed_sensitivity_kg"]],
    lunar_driver=launch("moon_escape_km_s"), mercury_driver=launch("mercury_escape_km_s"),
    earth_to_mercury=dict(**inbound, sep_mass_ratio=sep_ratio,
                          sep_propellant_for_seed=(sep_ratio-1)*seed),
    mercury_to_swarm=dict(**transfer(mercury, working),
                          initial_circular_srp_speed_deficit=(
                              (GM/mercury)**0.5*(1-(1-m["beta"])**0.5)).to("km/s")),
    asteroid_first_campaign=Q_(p["asteroid_consumables_kg"], "kg"),
    asteroid_total_with_station_allocation=asteroids,
    asteroid_fraction_of_main_belt=(asteroids/Q_(C["M_main_belt_kg"], "kg")).to("")))
