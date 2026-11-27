"""Statite material and launch ledger with idealized heliocentric transfers."""
from math import ceil, exp, pi

from common import AU, C, GM, P, Q_, read_output, save

p = P["industry"]
s = read_output("01_mirrors")["statite"]
shade = read_output("01_mirrors")["earth_sunshade"]
earth = C["earth_radius_AU"] * AU
mercury = C["a_mercury_AU"] * AU


def transfer(start, end):
    semimajor = (start + end) / 2

    def burn(r):
        return abs((GM * (2/r - 1/semimajor))**0.5 - (GM/r)**0.5).to("km/s")

    departure, arrival = burn(start), burn(end)
    return dict(departure=departure, arrival=arrival, delta_v=departure+arrival,
                hohmann_coast=(pi*(semimajor**3/GM)**0.5).to("day"))


def launch(speed_key):
    speed = Q_(C[speed_key], "km/s")
    return dict(escape_speed=speed, kinetic=(speed**2/2).to("MJ/kg"),
                electrical=(speed**2/(2*p["mass_driver_efficiency"])).to("MJ/kg"))


inbound = transfer(earth, mercury)
g0 = Q_(C["g0_m_s2"], "m/s^2")
sep_ratio = exp((inbound["delta_v"]/(g0*Q_(p["sep_Isp_s"], "s"))).to("").m)
seed = Q_(p["seed_kg"], "kg")
usable_payload = p["lunar_payload_kg"] * p["lunar_payload_derate"]
mass = (s["mass"] + shade["mass"]).to("kg")
save("05_logistics", dict(
    statite_segment_mass=s["segment_mass"], cap_film_mass=s["mass"], earth_shade_mass=shade["mass"],
    combined_finished_mass=mass, first_pass_cap_ore_mass=s["mass"]/p["mirror_recovery"],
    finished_mass_fraction_of_mercury=(mass/Q_(C["M_mercury_kg"], "kg")).to("").m,
    derated_lunar_payload_allowance=Q_(usable_payload, "kg"),
    derated_lunar_payload_flights=ceil(p["seed_kg"]/usable_payload),
    lunar_driver=launch("moon_escape_km_s"), mercury_driver=launch("mercury_escape_km_s"),
    earth_to_mercury=dict(**inbound, sep_mass_ratio=sep_ratio,
                          sep_propellant_for_seed=(sep_ratio-1)*seed),
    mercury_to_cap_radius_circular_parking=transfer(mercury, s["radius"]),
    transfer_status="ASSUMPTION: coplanar patched conics. Polar delivery, parking-to-statite transition and deployment energy are UNVERIFIED."))
