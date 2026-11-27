"""Isolated mirror thermal, radiation-pressure and orbit sizing."""
from math import asin, cos, degrees, pi, radians

from common import AU, C, GM, L, P, Q_, RS, SB, c, save

p = P["lifting_mirror"]
s = P["statite"]
r = p["radius_AU"] * AU
area = Q_(p["side_m"], "m") ** 2
flux = (L / (4 * pi * r**2)).to("W/m^2")
ideal_limit = (L / (2 * pi * c * GM)).to("g/m^2")


def loading(optics):
    # Opaque surface with isotropic reradiation in the radial-force model.
    return ideal_limit * (optics["absorptance"] + 2 * optics["reflectivity"]) / 2


def orbit(density):
    sigma = Q_(density, "g/m^2")
    mass = (sigma * area).to("kg")
    beta = (loading(p) / sigma).to("").m
    effective_gm = GM * (1 - beta)
    return dict(areal_density=sigma, mass=mass, beta=beta,
                circular_speed=(effective_gm / r)**0.5 if beta < 1 else None,
                period=(2*pi*(r**3/effective_gm)**0.5).to("day") if beta < 1 else None,
                characteristic_acceleration=(beta * GM / r**2).to("m/s^2"))


baseline = orbit(p["areal_density_g_m2"])
temperature = (flux*p["absorptance"]/(SB*p["total_emissivity"]))**0.25
temperature_limit = Q_(p["temperature_limit_K"], "K")
pv_power = Q_(p["electronics_W"], "W")
pv_area = pv_power / (flux * p["pv_efficiency"])
limit = Q_(s["temperature_limit_K"], "K")
# Largest allowed cap with clearance for the full solar disk. Each ray
# returned to the Sun is absorbed there and reradiated isotropically.
def cap_at(rim_deg):
    fraction = (1-cos(radians(rim_deg)))/2
    gain = 1/(1-s["reflectivity"]*fraction)
    radius = (gain*L*s["absorptance"]/(4*pi*SB*s["total_emissivity"]*limit**4))**0.5
    clearance = 90-rim_deg-s["max_planet_inclination_deg"]-degrees(asin((RS/radius).to("").m))
    return fraction, gain, radius, clearance


rim = s["max_rim_deg"]
if cap_at(rim)[3] < 0:
    from scipy.optimize import brentq

    rim = brentq(lambda angle: cap_at(angle)[3], 0, rim)
fraction, gain, hover_r, clearance = cap_at(rim)
stat_sigma = gain*loading(s)
gross_incidence = L*fraction*gain
# Cap receives (1+reflectivity) times incident radial momentum. The
# returning beam transfers the reflected part back to the Sun in reverse.
thrust = (gross_incidence*(1-fraction)/c).to("N")
foil = (Q_(s["aluminum_um"], "um") * Q_(C["aluminum_density_kg_m3"], "kg/m^3")).to("g/m^2")
save("01_mirrors", dict(
    ideal_loading_limit=ideal_limit, lifting=dict(
        **baseline, radius=r.to("astronomical_unit"), area=area, flux=flux, adjusted_loading_limit=loading(p),
        temperature=temperature, temperature_limit=temperature_limit,
        temperature_margin=temperature_limit-temperature,
        radiation_force=(baseline["mass"]*baseline["characteristic_acceleration"]).to("N"),
        reflected_power=(flux*area*p["reflectivity"]).to("W"),
        absorbed_power=(flux*area*p["absorptance"]).to("W"), separate_radiator_mass=Q_(0, "kg"),
        pv_power=pv_power, pv_area=pv_area.to("m^2"),
        pv_mass=(pv_area*Q_(p["pv_kg_m2"], "kg/m^2")).to("kg"),
        sensitivity=[orbit(density) for density in p["sensitivity_g_m2"]]),
    statite=dict(radius=hover_r.to("astronomical_unit"), temperature=limit, areal_density=stat_sigma,
                 adjusted_loading_limit=stat_sigma, normal_incidence_beta=1.0,
                 radial_force_fraction_for_hover=1.0, foil_loading=foil,
                 remaining_loading=stat_sigma-foil, rim=Q_(rim, "degree"),
                 sightline_clearance=Q_(clearance, "degree"), captured_fraction=fraction,
                 recycling_gain=gain, gross_incidence=gross_incidence.to("W"),
                 thrust=thrust, ideal_eq34_upper_bound=(L*fraction/c).to("N"),
                 radial_behavior="Neutral at fixed effective loading for inverse-square forces")))
