"""Active engine balance at the station, including a conditional radiator mass."""
from math import acos, pi, sqrt

from scipy.optimize import brentq

from common import AU, C, GM, L, P, Q_, RS, SB, c, read_output, save

p = P["engine"]
m = P["lifting_mirror"]
r = p["radius_AU"] * AU
g = GM / r**2
lift_inf = (GM / RS).to("J/kg")
lift_station = (lift_inf - GM/r).to("J/kg")
speed = p["primary_speed_over_c"] * c
he = p["helium_feed_fraction"]
eta = p["fusion_to_jet_efficiency"]
he_atom = Q_(C["atom_He4_u"], "u")
mass_defect = 3*he_atom - Q_(C["atom_C12_u"], "u")
energy = (mass_defect*c**2/(3*he_atom)).to("J/kg")
hardware = {key: Q_(value, "kg") for key, value in p["hardware_mass_kg"].items()}
dry = sum(hardware.values())
radiator_flux = p["radiator_faces"]*p["radiator_emissivity"]*SB*Q_(p["radiator_K"], "K")**4
loading = Q_(p["radiator_kg_m2"], "kg/m^2")
fall_ratio = (RS/r).to("").m
free_fall = (r**3/(2*GM))**0.5 * (acos(sqrt(fall_ratio)) + sqrt(fall_ratio*(1-fall_ratio)))
efold = (r**3/(2*GM))**0.5


def balanced(capture, delivery_factor, lift_efficiency, fusion_return):
    delivered = L * capture * delivery_factor
    returned = 1 - he
    ash = he * (1 - (energy/c**2).to("").m) if fusion_return else he
    available = he * energy
    directed = eta * available
    dry_weight = dry * g

    def kinetic(momentum, fraction):
        # Stable relativistic kinetic energy per kg of gross feed.
        ratio = (momentum / (fraction*c)).to("").m
        return fraction * c**2 * ratio**2 / (sqrt(1 + ratio**2) + 1)

    def state(gross):
        weight_per_flow = dry_weight/gross
        if fusion_return:
            energy_ratio = (directed/c**2).to("").m
            upper = sqrt(energy_ratio*(energy_ratio + 2*ash))
            momentum = brentq(
                lambda v: ((kinetic(v*c, ash) +
                            kinetic(v*c + weight_per_flow, returned))/directed).to("").m - 1,
                0, upper) * c
        else:
            momentum = he * speed
        back_momentum = momentum + weight_per_flow
        return momentum, back_momentum

    # The study charges photosphere-to-infinity binding even to returned feed.
    lift_only_flow = (delivered * lift_efficiency/lift_inf).to("kg/s")
    if fusion_return:
        gross = lift_only_flow
    else:
        nominal_cost = kinetic(he*speed, returned)
        reference_flow = (delivered/(lift_inf/lift_efficiency + nominal_cost)).to("kg/s")

        def solar_residual(scale):
            gross = scale * reference_flow
            _, back = state(gross)
            return (gross*(lift_inf/lift_efficiency + kinetic(back, returned))/delivered).to("").m - 1

        # Start at half the nominal flow, selecting the high-throughput branch.
        gross = reference_flow * brentq(solar_residual, 0.5, 1.01)

    momentum, back = state(gross)
    thrust = (gross*momentum).to("N")
    escaping = gross*he
    primary_power = (gross*kinetic(momentum, ash)).to("W")
    return_power = (gross*kinetic(back, returned)).to("W")
    fusion_directed = primary_power + (return_power if fusion_return else Q_(0, "W"))
    burn_all = (gross*available).to("W")
    fusion = burn_all if fusion_return else fusion_directed/eta
    waste = fusion - fusion_directed
    radiator_area = (waste/radiator_flux).to("m^2")
    radiator_mass = (radiator_area*loading).to("kg")
    speed_primary = momentum/ash / sqrt(1 + (momentum/(ash*c)).to("").m**2)
    speed_return = back/returned / sqrt(1 + (back/(returned*c)).to("").m**2)
    return dict(
        captured_power=(L*capture).to("W"), delivered=delivered.to("W"),
        lift_work=(gross*lift_inf).to("W"), lift_efficiency=lift_efficiency,
        gross_lift=gross, mass_loss=escaping, escaping_ash=gross*ash,
        hydrogen_return=gross*returned, thrust=thrust,
        primary_speed=speed_primary.to("km/s"), return_speed=speed_return.to("km/s"),
        primary_kinetic=primary_power, return_kinetic=return_power,
        fusion_directed_power=fusion_directed,
        solar_return_power=Q_(0, "W") if fusion_return else return_power,
        lift_efficiency_net_optical=lift_efficiency,
        lift_efficiency_total_delivered=(gross*lift_inf/delivered).to("").m,
        fusion_power=fusion, burn_all_power=burn_all, burn_all_over_L=(burn_all/L).to(""),
        helium_burn_fraction=(fusion/burn_all).to(""), waste_heat=waste,
        waste_over_L=(waste/L).to(""), radiator_area=radiator_area,
        radiator_mass=radiator_mass, station_mass=dry, station_and_radiators_mass=dry+radiator_mass,
        radiator_support=p["radiator_support"],
        radiator_projected_area_over_sphere=(radiator_area/(4*pi*r**2)).to(""),
        gravity_on_station=dry_weight.to("N"), station_pull_on_sun=dry_weight.to("N"),
        sunward_jet_momentum=(gross*back).to("N"),
        specific_return_energy=kinetic(back, returned).to("J/kg"))


cap = p["realistic_capture"]
optics = m["reflectivity"] * m["intercept"]
ideal = p["ideal_lift_efficiency"]
baseline = p["lift_efficiency"]
real = balanced(cap, optics, baseline, True)
ideal_r = balanced(cap, 1, ideal, True)
ideal_r0 = balanced(cap, 1, ideal, False)
ideal_gross = (L/lift_inf).to("kg/s")
mirror = read_output("01_mirrors")["lifting"]
save("02_engine", dict(
    realistic=real, fallback=balanced(cap, optics, baseline, False),
    realistic_ideal=ideal_r, fallback_ideal=ideal_r0,
    corrected_ceiling=balanced(1, 1, ideal, False),
    published_ceiling=dict(captured_power=L, lift_work=L, gross_lift=ideal_gross,
                           mass_loss=ideal_gross, thrust=(ideal_gross*speed).to("N"),
                           status="All-stream ideal Eq. 7 bound; station momentum and jet energy unclosed"),
    reconciliation=dict(
        return_power_gain=(ideal_r["gross_lift"]/ideal_r0["gross_lift"]).to(""),
        nozzle_gain=(ideal_r["thrust"]/ideal_r["mass_loss"]/speed).to(""),
        combined_gain=(ideal_r["thrust"]/ideal_r0["thrust"]).to("")),
    realistic_lift_sensitivity={str(eff): balanced(cap, optics, eff, True)
                                for eff in p["lift_efficiency_sensitivity"]},
    lift_to_station=lift_station, lift_to_infinity=lift_inf,
    triple_alpha_energy=(mass_defect*c**2).to("MeV"), energy_per_helium_mass=energy,
    primary_speed=speed.to("km/s"),
    absorbed_by_lifting_swarm=(real["captured_power"]*m["absorptance"]).to("W"),
    station=dict(radius=r.to("astronomical_unit"), hardware=hardware, dry_mass=dry,
                 reference_kepler_period=(2*pi*(r**3/GM)**0.5).to("day"),
                 free_fall_to_photosphere=free_fall.to("day"), open_loop_efold=efold.to("day"),
                 controller_response_target=(efold*p["control_response_fraction"]).to("day"),
                 radial_model="Unstable with fixed jet momentum, neutral for exact inverse-square feedforward",
                 isolated_mirror_flux=mirror["flux"])))
