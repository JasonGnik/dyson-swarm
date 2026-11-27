import math
from collections import Counter
from ledger import AU, GM, YEAR, L, LIGHT

def architecture(a):
    doc="architecture/out/architecture.json"
    par="architecture/params.yaml"
    traf="architecture/out/traffic.json"
    eng="architecture/out/engine_interface.json"
    photons="architecture/out/photon_transport.json"
    parent="../sim/out/statite_cap_v3.json"
    a.context("architecture",doc,par,traf,photons)
    d,p,t,e,mc=map(a.read,[doc,par,traf,eng,photons])
    el=d["element"]
    pitch=p["pitch_over_side"]*el["aperture_m"]
    for key in ["cap_compatible_layout","standalone_expansion","two_band_current_geometry"]:
        belt=d[key]
        depth=slots=0.
        tests=[]
        for b in belt["bands"]:
            lo,hi=[r*AU for r in b["bounds_AU"]]
            n=math.floor((b["bounds_AU"][1]-b["bounds_AU"][0])*AU/pitch)
            limit=lo+n*pitch
            slots+=math.pi*n*(lo+limit)/pitch
            depth+=el["area_m2"]/(2*pitch**2)*math.log(limit/lo)
            tests.append(("rings",b["rings"],n))
        sky=belt["sky_fraction"]
        capture=-sky*math.expm1(-depth/sky)
        tests.extend([("slots",belt["slots_upper_approx"],slots),("optical depth",belt["tau"],depth),
                      ("capture fraction",belt["capture"],capture),("shadow loss",belt["shadow_loss"],1-capture/depth),
                      ("fleet kg",belt["whole_fleet_mass_kg"],slots*el["mass_kg"])])
        a.pairs(key+" ring geometry",tests,"Integrated independent area/(4πr²) over rings, then Poisson coverage within the occupied sky.")
    lo,hi=p["coexisting_band_AU"]
    belt=d["cap_compatible_layout"]
    r=(hi+lo)*AU/2
    omega=math.sqrt(GM*(1-t["mean_beta"])/r**3)
    dr=pitch/r
    syn=omega*(-math.expm1(-1.5*math.log1p(dr)))/(2*math.pi)*YEAR
    debris=t["debris"]
    volume=4*math.pi/3*belt["sky_fraction"]*(hi**3-lo**3)*AU**3
    encounters=belt["slots_upper_approx"]/volume*el["area_m2"]*debris["relative_speed_m_s"]*YEAR
    a.pairs("Mixed debris encounters",[("hits per fragment-year",debris["full_belt_mixed_fragment_hit_rate_yr"],encounters)],
            "Number density × cross section × relative speed. Intact circular lanes have disjoint radial envelopes at nominal pitch.")
    a.row("KNOWN_LIMIT","Adjacent-ring conjunctions","Computed synodic azimuth laps per pair and rate of passing slot longitudes. An inclined-plane passage requires node and radial coincidence for a close approach. Dense-fleet collision frequency requires error and debris lifetime distributions.",
          dict(pair_laps_per_year=syn,slot_longitudes_passed_per_year=syn*2*math.pi*r/pitch,radial_separation_m=pitch,
               mixed_fragment_hits_per_year=encounters))
    a.context("architecture",doc,photons,parent)
    cap=a.read(parent)["local"]["thrust_N"]
    tests=[]
    for label,x in mc.items():
        delta=x["cap_plus_belt_N"]-cap
        tests.append((label+" delta N",x["delta_north_N"],delta))
    a.pairs("Signed Shkadov interaction",tests,"Recover the paired northward recoil increment using the v3 calibrated cap baseline.")
    x=mc["reference"]
    shade=max(0,1-1/x["combined_earth_direct"])
    bound=d["coexistence"]["escaping_beam_delta_N_if_all_first_hop_power_changes_direction_by_2"]
    a.pairs("Earth shade and axial bounds",[("shade",d["coexistence"]["earth_photospheric_shade_for_bare"],shade),
            ("low N",d["coexistence"]["delta_interval_including_beams_N"][0],x["delta_north_N"]-bound),
            ("high N",d["coexistence"]["delta_interval_including_beams_N"][1],x["delta_north_N"]+bound)],
            "Restore unit direct irradiance and bound photon redirection momentum.")
    low=min(v["delta_north_N"]-3*v["delta_standard_error_N"] for v in mc.values())-bound
    a.row("PASS" if low>0 else "WARN","Radiative thrust change sign","Least favorable sampled optical case minus three sampling standard errors and the published beam momentum bound. Coherent propulsion recoil remains a separate uncertainty.",
          dict(reference_delta_N=x["delta_north_N"],sensitivity_lower_N=low,coherent_exhaust_N=d["scheduled_service"]["max_coherent_exhaust_reaction_N"]))
    a.context("architecture",eng,doc,"../v3/out/lift_compare.json")
    cap=e["installed_relay_field_capacity"]
    rf=a.read("../v3/out/lift_compare.json")["radio_cases"]["central"]["eta_delivered"]
    for target in e["targets"]:
        required=target["gross_kg_s"]*e["specific_lift_work_J_kg"]/rf
        a.pairs(str(target["acceleration_m_s2"])+" RF demand",[("required W",target["mechanisms"]["RF_central"]["required_target_W"],required)],"Lift work divided by central incident-RF conversion.")
        delivered=cap["coronal_RF_W"]
        a.row("KNOWN_LIMIT" if delivered<required else "PASS",str(target["acceleration_m_s2"])+" RF service",
              "Conditional installed capacity compared with the modeled escaping-flow demand.",
              dict(required_W=required,installed_conditional_W=delivered,shortfall_factor=required/delivered))
    need=e["station"]["hotel_planning_W"]
    a.row("KNOWN_LIMIT" if cap["station_DC_W"]<need else "PASS","Station hotel service","Full dedicated receiver capacity against assumed hotel load.",
          dict(required_W=need,conditional_capacity_W=cap["station_DC_W"],firm_W=d["external_firm_service_W"]["engine"]))
    a.pairs("Passive cap control power",[("DC W",e["S"]["full_control_DC_W"],e["S"]["panel_count"]*e["S"]["control_W_per_panel"])],
            "Local control power is separate from propulsive input.")

def cross(a):
    el="collector/out/element.json"
    merc="mercury/out/mercury.json"
    arch="architecture/out/architecture.json"
    log="logistics/out/logistics.json"
    a.context("cross-subsystem",el,merc,arch,log)
    c,m,d,lg=map(a.read,[el,merc,arch,log])
    ac=d["element"]
    mc=m["collector"]
    tests=[(k,ac[k],c[k]) for k in ["area_m2","mass_kg","P_electric_W","P_tx_input_W","P_beamed_W","orbit_radius_AU","lifetime_yr"]]
    for k,v in [("mass","mass_kg"),("dc","P_electric_W"),("beam","P_beamed_W"),("gross","P_sun_intercepted_W"),("ring","orbit_radius_AU")]:
        tests.append(("Mercury "+k,mc[k],c[v]))
    mats=c["materials_by_mass_kg"]
    tests.extend((k,mc["materials"].get(k,0),mats.get(k,0)) for k in mats.keys()|mc["materials"].keys())
    tests.append(("Logistics flight kg",lg["mercury_to_ring"]["ring_useful_t"]*1000,c["mass_kg"]))
    a.pairs("Element flight interfaces",tests,"Compare wet flight mass, like-for-like energy boundaries and per-material inventory.")
    a.row("KNOWN_LIMIT","Architecture material handoff","Architecture references the collector ledger and publishes scalar mass and power. An independent material inventory for installed collector and service-host hardware is unavailable in its element record.",
          {"collector_material_classes":len(mats),"architecture_material_classes":len(ac.get("materials_by_mass_kg",{}))})
    for sc,case in m["scenarios"].items():
        an=case["annual"]
        curve=d["conditional_annual_curves"][sc]["annual"]
        pairs=[]
        for row,j in zip(curve,an["years_after_seed_arrival"],strict=True):
            for ak,mk in [("active","active_elements"),("collector_DC_W","electric_power_W"),("intercepted_W","captured_power_W"),
                          ("factory_mass_kg","factory_mass_kg"),("capture_fraction","captured_fraction_L_sun")]:
                pairs.append((f"{j} {ak}",row[ak],an[mk][j]))
            pairs.append(("year",row["year"],j))
        a.pairs(sc+" native growth curve",pairs,"Same seed epoch, commissioning, retirement and coplanar transfer. Inclined contingencies have a different cost basis.",atol=1e-27)
