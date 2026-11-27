"""Mass and power sizing. t, km, s, kW. No solved navigation trajectory."""
from math import ceil, exp, pi, sqrt


def stage_multiplier(dv, isp, inert, g0):
    ratio = exp(dv * 1000 / (g0 * isp))
    if ratio * inert >= 1:
        raise ValueError("stage cannot meet assigned delta-v")
    return ratio * (1-inert) / (1-ratio*inert)


def transfer(p, radius):
    o = p["orbit"]
    a = (1+radius) * o["au"] / 2
    earth = o["au"]
    target = earth * radius
    mu = o["mu_sun"]
    depart = sqrt(mu/earth) - sqrt(mu*(2/earth-1/a))
    arrive = sqrt(mu*(2/target-1/a)) - sqrt(mu/target)
    return depart, arrive, pi * sqrt(a**3/mu) / 86400


def electric(p, dv, burn_years):
    """Solve P from required propellant and dry power-system mass simultaneously."""
    c, g = p["cargo"], p["orbit"]["g0"]
    ve = g * c["sep_isp_s"]
    r = exp(1000*dv/ve)-1
    # kW per tonne of expelled propellant over the specified burn calendar
    kw_t = ve**2 / (2*c["sep_eff"]*burn_years*c["seconds_yr"]*c["sep_duty"])
    dead_per_prop = c["tank_kg_kg"] + kw_t*c["bus_kg_kW"]/1000
    prop = r/(1-r*dead_per_prop)  # per tonne carried
    assert prop > 0
    return dict(wet_multiple=1+prop*(1+dead_per_prop), prop_t_per_t=prop,
                bus_t_per_t=prop*dead_per_prop, kW_per_t=kw_t*prop)


def route(p, payload, refill_factor=1):
    o, s, c = p["orbit"], p["ship"], p["cargo"]
    g = o["g0"]
    dep, arr, days = transfer(p, o["mercury_AU"])
    rp = o["r_earth"]+s["leo_alt_km"]
    circular = sqrt(o["mu_earth"]/rp)
    apo = sqrt(o["mu_earth"]*(2/rp-2/(rp+s["apogee_km"])))
    dv_ship = apo-circular+s["maneuver_margin_kms"]
    earth_kick = stage_multiplier(sqrt(2)*circular-circular+0.40,c["kick_isp_s"],c["kick_inert"],g)
    trim = stage_multiplier(c["trim_kms"],c["kick_isp_s"],c["kick_inert"],g)
    land = stage_multiplier(c["land_kms"],c["land_isp_s"],c["land_inert"],g)
    sep = electric(p,c["sep_kms"],c["burn_years"])
    useful = payload/(trim*sep["wet_multiple"]*land*c["surface_pack"])
    def refill(cargo, dv):
        prop = (s["dry_t"]+cargo)*(exp(dv*1000/(g*s["isp_s"]))-1)
        assert prop <= s["prop_capacity_t"]
        return prop, ceil(refill_factor*prop/(payload*s["tanker_net"]))
    ship_prop, tankers = refill(payload,dv_ship)
    moon_payload = min(payload,s["moon_cargo_t"])
    moon_prop, moon_tankers = refill(moon_payload,s["moon_kms"])
    lunar_sep = electric(p,p["products"]["lunar_lane_dv_kms"],2)
    lunar_dry = sum(p["products"][k] for k in ("lunar_laminate_t","lunar_metal_t","lunar_kit_t"))
    moon_kit_escape_t = lunar_dry*lunar_sep["wet_multiple"] - lunar_dry+p["products"]["lunar_kit_t"]
    return dict(payload_t=payload, ideal_vinf_out_kms=dep,ideal_vinf_in_kms=arr,ideal_days=days,
                leo_direct_kms=sqrt(2*circular**2+dep**2)-circular,
                direct_arrival_speed_kms=sqrt(arr**2+2*o["mu_mercury"]/o["r_mercury"]),
                ship_kms=dv_ship, chemical_fill_t=ship_prop, mercury_refills=tankers,
                # each campaign reserves an additional depot setup/inspection flight
                mercury_flights=tankers+2, mercury_net_t=useful, mercury_lander_wet_t=useful*c["surface_pack"]*land,
                mercury_sep=sep, mercury_kW=sep["kW_per_t"]*useful*c["surface_pack"]*land,
                earth_kick_MULT=earth_kick, trim_MULT=trim, land_MULT=land,
                lunar_kit_LEO_t=moon_kit_escape_t*earth_kick,
                moon_payload_t=moon_payload,moon_fill_t=moon_prop,moon_refills=moon_tankers,
                moon_flights=moon_tankers+2, lunar_sep=lunar_sep)
