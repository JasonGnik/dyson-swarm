import math
from collections import Counter
from scipy.optimize import brentq
from ledger import AU, GM, L, SIG, LIGHT

def evaluate(a):
    el="collector/out/element.json"
    par="collector/params.yaml"
    ver="collector/out/verification.json"
    tx="beaming/out/transmitter_spec.json"
    a.context("collector",el,par,ver,tx)
    e,p,v,t=map(a.read,[el,par,ver,tx])
    mass=e["mass_kg"]
    comp=Counter()
    material=Counter()
    lines=[]
    for row in e["parts"]:
        m=row["unit_mass_kg"]*row["count"]
        lines.append((row["name"],row["mass_kg"],m))
        comp[row["subsystem"]]+=m
        for k,f in row["composition"].items():
            material[k]+=f*m
    for sums,field in [(comp,"mass_by_subsystem_kg"),(material,"materials_by_mass_kg")]:
        lines.extend((k,e[field].get(k,0),sums[k]) for k in sums.keys()|e[field].keys())
    lines.extend([("wet",mass,sum(comp.values())),("wet material",mass,sum(material.values())),
                  ("dry+prop",mass,e["propellant_kg"]+e["dry_mass_kg"])])
    a.pairs("Parts, assemblies, materials and wet mass",lines,"Count × unit mass. Purchased packages enter once.")
    r=e["orbit_radius_AU"]*AU
    sun=L/(4*math.pi*r*r)
    pv=p["pv"]
    rad=p["radiator"]
    A=e["PV_blanket_area_m2"]
    R=e["radiator_planform_m2"]
    n=e["transmitter_count"]
    area=e["area_m2"]
    a.pairs("Aperture and specific power",[("incident W",e["P_sun_intercepted_W"],sun*area),
            ("cell W/kg",e["specific_power_W_kg"],e["P_electric_W"]/mass),
            ("launched W/kg",e["specific_aperture_power_W_kg"],e["P_beamed_W"]/mass)],
            "Sun-normal aperture and wet flight mass.")
    for mode in ("end_of_life_balance","beginning_of_life_balance"):
        b=e[mode]
        sinks=["P_beamed_W","exhaust_kinetic_W","rad_IR_W","blanket_IR_W","trim_IR_W","reflected_W"]
        dc=["P_beamed_W","terminal_heat_W","hotel_W","pump_W","EP_bus_W","feeder_loss_W",
            "spine_loss_W","MPPT_loss_W","PV_wiring_loss_W"]
        a.pairs(mode+" energy", [("incident W",sun*area,sum(b[k] for k in sinks)),
                ("generated W",b["P_electric_W"],sum(b[k] for k in dc)),
                ("absorbed W",sun*area-b["reflected_W"],sum(b[k] for k in sinks[:-1])),
                ("aperture W",b["P_beamed_W"],b["P_tx_input_W"]*t["dc_to_beam_efficiency"])],
                "Reflected light leaves the incident boundary. The absorbed ledger includes thermal IR, beam and exhaust.")
        a.check(mode+" conversion bounds",all(b[k]>=0 for k in sinks+dc) and
                0<=b["P_beamed_W"]<=b["P_tx_input_W"]<=b["P_electric_W"]<=sun*A,
                "All energy sinks nonnegative and each conversion has available input.",
                {"solar_W":sun*area,"electric_W":b["P_electric_W"],"beam_W":b["P_beamed_W"]})
        # Invert the independent two-face conduction/radiation system using the metered net extraction.
        # Partial loading changes the number of working strings, not the temperature of a loaded string.
        load=b["active_electrical_fraction"]
        def surfaces(back):
            rear=SIG*(pv["eps_back"]*pv["sky_back"]*(back**4-3**4)+
                     pv["equivalent_exchange_to_terminal"]*(back**4-pv["terminal_skin_K"]**4))
            front=back+pv["through_resistance_m2K_W"]*rear
            return front,rear+SIG*pv["eps_front"]*pv["sky_front"]*(front**4-3**4)
        def temperature(net):
            tb=brentq(lambda T:surfaces(T)[1]-(pv["alpha"]*sun-net),100,900)
            return surfaces(tb)[0]
        loaded=temperature((b["P_electric_W"]-b["PV_wiring_loss_W"])/(A*load))
        opened=temperature(0)
        x,y,z=t["external_dimensions_m"]
        masked=n*math.sqrt((x*y)**2+(x*z)**2+(y*z)**2)
        eps_area=rad["eps"]*(R*rad["sky_front"]+(R-masked)*rad["sky_back_clear"])
        radT=(3**4+(rad["alpha"]*sun*R+b["radiator_internal_heat_W"]/b["available_radiator_fraction"])/(SIG*eps_area))**0.25
        a.pairs(mode+" independent equilibria", [("loaded PV K",b["loaded_front_K"],loaded),
                ("open PV K",b["open_K"],opened),("radiator K",b["radiator_mean_K"],radT)],
                "Two-face Stefan–Boltzmann balance includes rear exchange, conduction, blocked area and unavailable panels.")
        a.check(mode+" thermal limits",loaded<=pv["normal_limit_K"] and opened<=pv["survival_limit_K"] and radT<=rad["mean_limit_K"],
                "Compare component temperatures with allocated limits.",dict(loaded_K=loaded,open_K=opened,radiator_K=radT,
                limits_K=[pv["normal_limit_K"],pv["survival_limit_K"],rad["mean_limit_K"]]))
    b=e["end_of_life_balance"]
    beta=(sun*area+b["reflected_W"])/LIGHT/(mass*GM/r**2)
    a.pairs("Radiation pressure and orbit",[("beta",v["orbit_attitude"]["beta_srp"],beta),
            ("circular m/s",v["orbit_attitude"]["circular_speed_srp_m_s"],math.sqrt(GM*(1-beta)/r))],
            "Opaque sun-normal deck with specular reflection. Static support requires beta = 1.")
    h=v["hydraulics"]
    plate=b["radiator_mean_K"]+h["fin_max_delta_K"]+h["coolant_film_drop_K"]+p["radiator"]["coolant_rise_K"]+2
    junction=plate+b["terminal_heat_W"]/n*.0009
    a.check("Electronics cold-plate screening",plate<=h["plate_limit_K"],"Conduction from electronics to radiating panel. Contact drop 2 K and package resistance 0.0009 K/W are collector assumptions.",
            dict(plate_K=plate,plate_limit_K=h["plate_limit_K"],baseline_junction_K=junction))
    a.row("KNOWN_LIMIT","Electronics junction qualification","A component-specific junction limit and measured package resistance are required for qualification.",{"baseline_junction_K":junction})
