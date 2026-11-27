"""Current wired-system checks. A dated interface can arrive before detailed producer ledgers."""
import math
from collections import Counter
from ledger import AU,C,GM,L,LIGHT,YEAR
from orbit import integrate,ELEMENTS,MASSES,FORCE

DOC={o:f"{o}/out/{n}.json" for o,n in [("collector","element"),("beaming","beaming"),("moon","moon"),
     ("mercury","mercury"),("logistics","logistics"),("architecture","architecture"),("bom","bom")]}
def is_r2(a,owner):
    path=DOC.get(owner)
    if not path or not (a.root/path).is_file():return False
    return str(a.read(path).get("revision","")).lower().startswith(("r2","r3","round 2","col r2"))

def generator(a):
    path=DOC["collector"]
    a.context("collector",path)
    c=a.read(path)
    parts=c.get("parts",[])
    mass=sum(x["count"]*x["unit_mass_kg"] for x in parts)
    totals=Counter()
    mats=Counter()
    pairs=[]
    mixtures={}
    if parts and "composition" not in parts[0]:
        # Read the published literal recipes without executing the peer's calculation.
        import ast
        tree=ast.parse((a.root/"collector/calcs/r2_inventory.py").read_text())
        assignment=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="M" for t in n.targets))
        mixtures={kw.arg:ast.literal_eval(kw.value) for kw in assignment.value.keywords}
    for x in parts:
        m=x["count"]*x["unit_mass_kg"]
        pairs.append((x["name"],x["mass_kg"],m))
        totals[x["subsystem"]]+=m
        for k,f in x.get("composition",mixtures.get(x["material"],{})).items():mats[k]+=f*m
    material=c["materials_by_mass_kg"]
    pairs.extend((k,mats[k],material.get(k,0)) for k in material.keys()|mats.keys())
    if "mass_by_subsystem_kg" in c:
        pairs.extend((k,m,c["mass_by_subsystem_kg"].get(k,0)) for k,m in totals.items())
    pairs.extend([("flight kg",c["mass_kg"],mass),("wet kg",c["mass_kg"],c["propellant_kg"]+c["dry_mass_kg"]),
                  ("electrical specific W/kg",c["specific_power_W_kg"],c["P_electric_W"]/c["mass_kg"])])
    if "installed_system_mass_kg" in c:
        pairs.append(("generator and host kg",c["installed_system_mass_kg"],c["mass_kg"]+c["host_incremental_kg"]))
    a.pairs("Wired generator inventory and specific power",pairs,"Independently extend the flight parts and material compositions.")
    sun=L*c["area_m2"]*c.get("operating_point",{}).get("cosine",1)/(4*math.pi*(c["orbit_radius_AU"]*AU)**2)
    a.row("PASS" if math.isclose(sun,c["P_sun_intercepted_W"],rel_tol=.001) else "WARN","Bare-Sun intercept",
          "Projected geometric estimate. A difference above 0.1% needs a pointing, cap, area or operating-mode explanation.",
          dict(published_W=c["P_sun_intercepted_W"],bare_sun_W=sun))
    # BLK2 assigns the lunar assay load to local PV and a separate surface feeder.
    # Preserve the original program requirement when evaluating a pre-BLK2 release.
    service = "power_service/out/service.json"
    if (a.root/service).is_file():
        a.context("collector",path,service,"blockers/BLOCKERS.md")
        remote = a.read(service)
        fault = next(r for r in remote["dispatch"] if r["config"]=="six_thermal_fault_revised_store")
        required = remote["conditional_interruptible_assay_W"]
        ok = (c["transmitter_count"]==c["P_beamed_W"]==0 and remote["conditional_remote_port_W"]>=required>0
              and fault["credited_shift_hours_if_critical_service_intact"]>=3000
              and fault["essential_unserved_kWh"]==0 and remote["commissioned_remote_W"]==0)
        a.check("Allocated remote service and generator boundary",ok,
                "BLK2 allocates the remote assay to a separate lunar cable. Generator beam credit and commissioned service are zero.",
                dict(contract_W=required, credited_shift_hours=fault["credited_shift_hours_if_critical_service_intact"]))
        a.context("collector",path)
    else:
        a.check("Required remote beam capability",c["transmitter_count"]>0 and c["P_beamed_W"]>0,
                "Program requirement calls for collectors that beam power to remote users. The selected generator serves a co-located wired load.",
                dict(installed_heads=c["transmitter_count"],emitted_W=c["P_beamed_W"],electric_W=c["P_electric_W"]),
                "Record which remote users require a separate qualified transmitter or revise the system requirement explicitly.")
    a.check("Electrical conversion bounds",0<=c["P_beamed_W"]<=c["P_tx_input_W"]<=c["P_electric_W"]<=c["P_sun_intercepted_W"],
            "Gross, electrical and launched power on the published generator.",dict(incident_W=c["P_sun_intercepted_W"],DC_W=c["P_electric_W"],beam_W=c["P_beamed_W"]))
    a.context("collector",path,"architecture/out/traffic.json",ELEMENTS,MASSES,FORCE)
    el=c
    industrial="collector/out/industrial_generator.json"
    selection="collector/out/selection.json"
    if c["orbit_radius_AU"]==1 and (a.root/industrial).is_file():
        ranked=a.read(selection).get("selected",{})
        if "Near-Earth" in ranked.get("option",""):
            drag=ranked.get("drag_correction",{})
            if drag:
                opt=ranked["option"]
                km=550 if "dawn" in opt else 800 if "800 km" in opt else 400
                force=.5*drag["reference_density_kg_m3"]*3.986e14/(6371000+1000*km)*2.2*drag["projected_area_m2"]
                a.context("collector",selection,"collector/calcs/r2_selection.py")
                a.pairs("Selected near-Earth reboost",[
                    ("drag force N",drag["force_N"],force),("xenon kg/year",drag["reboost_xenon_kg_yr"],force*YEAR/(24000*.8))],
                    "Independent circular-speed drag and annual impulse calculation at the selected assumed density. Storms, orbital decay and refill delivery are unqualified.")
            el=a.read(industrial)
            a.context("collector",industrial,"architecture/out/traffic.json","collector/params.yaml",ELEMENTS,MASSES,FORCE)
    r=el["orbit_radius_AU"]
    traffic=a.read("architecture/out/traffic.json")
    tracks=[v for v in traffic.get("orbital_tracks",[]) if math.isclose(v["r_AU"],r)]
    cr=1.15 # architecture/calcs/r2_orbits.py normal-incidence pressure assumption
    beta=cr*L*el["area_m2"]/(4*math.pi*LIGHT*GM*el["mass_kg"])
    if tracks and math.isclose(traffic["area_mass_m2_kg"],el["area_m2"]/el["mass_kg"]):
        beta=tracks[0]["beta"]
    out=integrate(r,beta)
    ver="collector/out/verification.json"
    budget=a.read(ver).get("dark_and_propulsion",{}) if (a.root/ver).exists() else {}
    if el.get("revision")!="r3" and "inner_allocated_delta_v_m_s" in budget and "annual_dv_m_s" in out:
        # Producer reserves 35 m/s for commissioning and 100 m/s for disposal in the industrial case.
        years=20
        maneuver=budget["inner_allocated_delta_v_m_s"]-35-100
        dv=out["annual_dv_m_s"]
        windows=[sum(dv[i:i+years]) for i in range(len(dv)-years+1)]
        out.update(lifetime_station_allocation_m_s=maneuver,nominal_annual_allocation_m_s=maneuver/years,
                   first_20yr_demand_m_s=windows[0],maximum_20yr_demand_m_s=max(windows),
                   worst_20yr_margin_m_s=maneuver-max(windows))
    a.context("collector",industrial if el is not c else path,ver,"collector/calcs/r2_verify.py",ELEMENTS,MASSES,FORCE)
    a.row("KNOWN_LIMIT","Century free orbit and station-keeping","One heliocentric industrial collector under IAS15, four perturbers, pressure and PR drag. A separate perfectly tracked circular reference gives the ideal disturbance impulse. Compare all 20-year hardware lives with the inner station-keeping allocation. This excludes closed-loop transients, eclipses, attitude slews and failures.",out)
    if "operating_point" in c:
        from ledger import SIG
        b=c["operating_point"]
        a.context("collector",path,"collector/calcs/r2_physics.py","collector/params.yaml")
        pairs=[("PV incident W",b["PV_direct_incident_W"]+b["PV_secondary_incident_W"],b.get("PV_to_rack_net_IR_W",0)+sum(b[k] for k in ("PV_direct_reflected_W","PV_secondary_reflected_W","PV_transmitted_W","PV_emitted_W","dispatched_gross_W"))),
               ("rack heat W",b["rack_emitted_W"],b["rack_net_electrical_heat_W"]+b["rack_external_absorbed_W"])]
        losses=sum(b[k] for k in ("tap_loss_W","MPPT_loss_W","gen_trunk_loss_W","root_loss_W","endpoint_loss_W","leaf_loss_W","POL_loss_W"))
        pairs.append(("electric W",b["dispatched_gross_W"],480+b["rail_W"]+losses))
        a.pairs("Generator and load energy",pairs,"Incident equals reflected, transmitted, radiated and dispatched DC. Electricity pays loads, assumed 480 W hotel and seven metered loss stages.")
        conf=a.read("collector/params.yaml")["round2"]
        k=(b["PV_emitted_W"]/(SIG*.845*sum(conf["two_face_view"])*c["area_m2"]))**.25
        rad=(b["rack_emitted_W"]/(conf["customer_area_m2"]*(.91+.87)*.86*SIG))**.25
        resistance=.85+math.log(.0625/.016)/(2*math.pi*160*.0012)
        junction=rad+b["rail_W"]*resistance/(64*conf["customer_area_m2"])
        a.pairs("Generator, radiator, electronics temperatures",[("PV K",b["PV_K"],k),("radiator K",b["plate_K"],rad),("junction K",b["junction_K"],junction)],
                "Invert the emitted radiative flux on the two projected surfaces. Add package/contact conduction for the electronics.")
        a.check("Wired design point material limits",k<=b["PV_limit_K"] and b["open_K"]<=conf["open_limit_K"] and junction<=conf["junction_limit_K"],
                "Compare the selected assembly with its material limits.",dict(loaded_PV_K=k,open_PV_K=b["open_K"],junction_K=junction,radiator_K=rad))
    elif "end_of_life_balance" not in c:
        a.row("WARN","Wired generator thermal closure","The interface scalar powers alone do not close absorbed, reflected, radiated and hotel-load flows or electronics material limits.",
              {"generator_fields":len(c)})
    wireless="collector/out/wireless_host.json"
    if (a.root/wireless).is_file():
        from scipy.special import roots_legendre
        w=a.read(wireless);nodes,weights=roots_legendre(12);pairs=[]
        for rec in w["scenarios"]:
            z=rec["gap_m"]
            # Integrate cosine-weighted emission and projected area over 0.4 x 0.2 m.
            fraction=sum(wx*wy*.02*z*z/(math.pi*(z*z+(.2*x)**2+(.1*y)**2)**2)
                         for x,wx in zip(nodes,weights) for y,wy in zip(nodes,weights))
            P=w["P_beamed_W"]*.9*fraction
            pairs.extend([("capture",rec["fraction"],fraction),("incident W",rec["received_optical_W"],P),
                          ("net logger W",rec["net_rail_W"],P*8*.096**2/.08*.20*.75-.000030)])
        a.context("collector",wireless,"collector/calcs/r2_wireless.py")
        a.pairs("Optional short-range optical witness",pairs,"Integrate diffuse transfer to the fixed receiver and compare its net logger rail. This optional pallet serves a different boundary from the distant power users.")
def feeder(a):
    path=DOC["beaming"]
    spec="beaming/out/transmitter_spec.json"
    par="beaming/params.yaml"
    a.context("beaming",path,spec,par)
    d,t,p=map(a.read,[path,spec,par])
    f=p["round2"]["feeder"]
    r=d.get("feeder",t["reference_feeder"])
    source=r["source_W"]
    current=source/f["voltage_V"]
    resistance=2*r["length_m"]*f["resistivity_hot_ohm_m"]/(f["conductor_mm2"]*1e-6)
    wire=current**2*resistance
    joints=current**2*f["joint_resistance_loop_ohm"]
    out=(source-wire-joints)*f["receiver_converter_eff"]
    a.pairs("Wired local service", [("conductor W",r["conductor_heat_W"],wire),("joints W",r["joint_heat_W"],joints),
            ("net W",r["conditioned_user_W"],out),("conversion and wiring W",r["total_loss_W"],source-out),
            ("installed feeder kg",t["installed_feeder_kg"],sum(i["count"]*i["unit_kg"] for i in t["feeder_parts"]))],
            "Rebuild conductor resistance, current, connector and conversion losses and installed hardware.")
    if "spectrum" in d:
        from current_links import compare
        compare(a,d,p)
    a.context("beaming",path,spec)
    a.row("KNOWN_LIMIT","Interplanetary link qualification","The selected port is wired. The dated Round 1 audit contains diffraction, flux, exposure, temperatures and coronal aperture results for the priced wireless alternatives.",
          {"baseline_emitted_W":t["baseline_beam_W"],"firm_external_W":t["firm_external_W"]})
def geometry(a):
    doc=DOC["architecture"]
    tr="architecture/out/traffic.json"
    ph="architecture/out/photon_transport.json"
    port="architecture/out/engine_interface.json"
    a.context("architecture",doc,tr,ph,port,"architecture/params.yaml")
    traffic,photo,e=map(a.read,[tr,ph,port])
    a.row("KNOWN_LIMIT","Engine delivery margin","The active RF research request has no energy allocation from the current wired system.",
          {"requested_RF_W":e["requested_RF_W"],"firm_W":e["ports"]["RF"]["firm_W"],"conditional_W":e["ports"]["RF"]["instantaneous_ceiling_W"]})
    if "alfven_interface_v2" in e:
        v=e["alfven_interface_v2"]
        a.row("KNOWN_LIMIT","Alfvén research port margin","Separate engine research request at the injected-wave boundary. The qualified power network supplies zero to this port.",
              dict(requested_wave_W=v["requested_injected_wave_W"],firm_W=v["firm_W"]))
    fleet=a.read(doc).get("service_histories",{})
    arrivals=[]
    for key,h in fleet.items():
        for rec in h["annual"]:
            y=rec["year"]
            count=sum(max(x["generator_checkout"],x["user_checkout"])<=y+1-1e-8<x["retirement"] for x in h["assets"])
            arrivals.append((key+" "+str(y),rec["active_serial_pairs_at_year_end"],count))
    if arrivals:
        a.pairs("Commissioned fleet histories",arrivals,"Count each serial pair only after both generator and customer checkout and before retirement. Compare every annual record in each shipment scenario.")
    p=a.read("architecture/params.yaml")["r2"]
    pairs=[]
    syn=[]
    for lane in traffic.get("lanes",[]):
        lo,hi=lane["band_AU"];pitch=lane["pitch_m"];r=(lo+hi)*AU/2
        count=math.pi*(hi-lo)*(hi+lo)*(AU/pitch)**2
        s=math.sin(math.radians(12))
        vol=4*math.pi/3*s*(hi**3-lo**3)*AU**3
        rate=count/vol*math.pi*p["envelope_radius_m"]**2*.2*math.sqrt(GM/r)*YEAR
        pairs.extend([("ring count",lane["rings"],math.floor((hi-lo)*AU/pitch)),("slots",lane["geometric_slots"],count),
                      ("fragment hits/yr",lane["full_density_collision_rate_per_fragment_yr"],rate)])
        syn.append(math.sqrt(GM/r**3)*(-math.expm1(-1.5*math.log1p(pitch/r)))*YEAR/(2*math.pi))
    a.pairs("Annuli, slots and collision rates",pairs,"Integrate circumference per radial pitch, then nσv over the stated volume.")
    a.row("KNOWN_LIMIT","Synodic rate and dense intercept","Adjacent radial lanes have distinct angular speeds. Full-density geometric slots do not constitute an admitted active fleet.",
          {"synodic_laps_per_year":syn,"admitted":[v["demonstrated_dense_admission"] for v in traffic.get("lanes",[])]})
    co=a.read(DOC["collector"])
    # For circular lanes of pitch p, integrate A/(4πr²) times the annular slot density 2πr dr/p².
    terms=[co["area_m2"]/(2*v["pitch_m"]**2)*math.log(v["band_AU"][1]/v["band_AU"][0]) for v in traffic.get("lanes",[])]
    belt=math.sin(math.radians(12))
    tau=sum(terms)
    occupied=belt*(-math.expm1(-tau/belt))
    a.row("KNOWN_LIMIT","Fleet intercept and mutual shading","Full geometric occupancy, face-on 625 m² class elements and independent azimuths. The Poisson overlap estimate is conditional on angular mixing; credited fleet size is the published admission count.",
          dict(unshadowed_fraction=tau,shaded_fraction=occupied,overlap_fraction_of_incident=tau-occupied,admitted_intercept_fraction=0 if all(v["demonstrated_dense_admission"]==0 for v in traffic.get("lanes",[])) else None))
    if (a.root/"architecture/out/recoil.json").is_file():
        a.context("architecture","architecture/out/recoil.json")
        recoil=a.read("architecture/out/recoil.json")
        rows=recoil["sparse_differential"]
        lower=min(x["north_photon_delta_N_per_asset"]-3*x["statistical_1sigma_N"] for x in rows)
        a.row("PASS" if lower>0 else "KNOWN_LIMIT","Sparse wired asset thrust sign",
              "Signed northward mean paired photon momentum across radius and thermal variants. Individual orbital phases can have the opposite sign.",
              dict(least_mean_minus_3sigma_N=lower,min_phase_N=min(x["phase_min_N"] for x in rows),empty_fleet_N=recoil["unoccupied_increment_N"]))
    elif "earth_closed" in photo:
        a.row("KNOWN_LIMIT","Shkadov sign with wired collectors","Published directional irradiance and cap data support illumination calculations. A paired cap-with/without-wired-fleet escaping-momentum calculation is required for the selected fleet's signed change.",
              {"cap_thrust_N":photo["cap"]["graded_thrust_N"],"legacy_recoil_comparison_N":photo["legacy_r1_recoil_N"],
               "closed_cap_direct_over_bare":photo["earth_closed"]["direct_solar_over_bare"]})
def lunar(a):
    path=DOC["moon"];d=a.read(path);a.context("moon",path)
    a.pairs("Lunar pilot phase mass",[("seed kg",d["phases"][0]["plant_mass_kg"]+d.get("unassigned_mass_margin_kg",0),d["seed_mass_kg"])],"Initial phase versus seed boundary.")
    md=d.get("mass_driver",{})
    if all(k in md for k in ("conditional_capacity_kg_yr","service_case_grid_MJ_kg_cargo","service_case_mean_kW_at_capacity")):
        avg=md["conditional_capacity_kg_yr"]*md["service_case_grid_MJ_kg_cargo"]*1000/YEAR
        a.pairs("Lunar port rating and contracted freight",[("grid kW",md["service_case_mean_kW_at_capacity"],avg)],
                "Check the annual-capacity and mean-power fields within the current mass-driver record.",
                "Put historical nonzero service assumptions in a separate comparator and recompute the selected mean power.")
    if "service_case_mean_kW_at_comparison_capacity" in md:
        kinetic=0.5*2500**2/1e6
        grid=kinetic*1.15/.65
        a.pairs("Lunar mass-driver comparison energy",[
            ("ideal MJ/kg",md["ideal_departure_MJ_kg"],kinetic),("service MJ/kg",md["service_case_grid_MJ_kg_cargo"],grid),
            ("calendar kW",md["service_case_mean_kW_at_comparison_capacity"],grid*md["comparison_capacity_kg_yr"]*1000/YEAR)],
            "Check the 2.5 km/s comparison, 1.15 gross/net and 65% electrical efficiency against annual service power.")
    a.row("KNOWN_LIMIT","Lunar freight and doubling","Selected pilot has no booked orbital buyer. Closed replication, accelerator length, coil duty and packet cadence require an actual industrial service.",
          {"seed_kg":d["seed_mass_kg"],"qualified_export_kg_yr":md.get("qualified_throughput_kg_yr")})
def mercurian(a):
    path=DOC["mercury"];d=a.read(path);a.context("mercury",path)
    if d.get("revision")=="r3":
        return  # R3 factory and milestone checks are in round3.py
    if "generator_recipe" not in d:
        a.row("WARN","Mercury factory release","The current release contains a preliminary interface and historical arrays.",{"stage":d.get("r2_stage")})
        return
    c=d["physical_inputs"]["collector"]
    mass=C.mercury_mass.to("kg").m
    rows=[]
    for x in d["targets"]:
        n=math.ceil(x["capture_fraction"]*L/c["P_sun_intercepted_W"])
        rows.extend([("installed kg",x["installed_kg"],n*c["mass_kg"]),
                     ("finished planetary fraction",x["installed_over_Mercury"],n*c["mass_kg"]/mass),
                     ("ore planetary fraction",x["ore_over_Mercury"],x["feed_first_fill_kg"]/mass)])
    a.pairs("First-fill Mercury fractions",rows,"Use collector intercept, installed spacecraft mass, and the gross treated feed on their separate boundaries.",atol=1e-27)
    if "industrial_targets" in d:
        path2="collector/out/industrial_generator.json"
        c2=a.read(path2);rows=[]
        a.context("mercury",path,path2)
        for x in d["industrial_targets"]:
            n=math.ceil(x["capture_fraction"]*L/c2["P_sun_intercepted_W"])
            rows.extend([("elements",x["ideal_units"],n),("installed kg",x["installed_kg"],n*c2["mass_kg"]),
                         ("planet mass fraction",x["installed_over_Mercury"],n*c2["mass_kg"]/mass),
                         ("ore fraction",x["ore_over_Mercury"],x["feed_first_fill_kg"]/mass)])
        a.pairs("Industrial generator Mercury fractions",rows,"Recompute the new primary planetary baseline using the industrial article's own intercept and wet mass.",atol=1e-27)
    a.row("KNOWN_LIMIT","Mercury orbital freight capability","The industrial ledger includes conditional growth and orbital cost trades. Qualified surface-to-orbit capacity sets the operational delivery bound.",
          {"qualified_kg_yr":d["qualified_mercury_to_ring_service_kg_yr"],"seed_kg":d["seed_mass_kg"],
           "productive_block_local_fraction":d["local_replica_mass_closure"]})
def freight(a):
    path=DOC["logistics"];d=a.read(path);a.context("logistics",path)
    a.row("KNOWN_LIMIT" if d.get("mercury_sorties") else "WARN","Dated R2 freight leg closure","Dated windows and intermediate stage records are tested separately. Firm receipt dates and sustained industrial throughput require a committed campaign. The archived report covers the preceding freight program.",
          {"release":d.get("release"),"phase_count":len(d.get("phases",[])),"qualified_surface_to_ring_t":d.get("qualified_mercury_surface_to_ring_t")})
def cross(a):
    paths=[DOC[k] for k in ("collector","logistics","mercury","moon","architecture","beaming")]
    a.context("cross-subsystem",*paths)
    c,l,m,mo,ar,b=map(a.read,paths)
    if "lunar_seed_t" in l:
        a.context("logistics",DOC["logistics"],DOC["moon"])
        a.pairs("Lunar seed interface",[("landed seed kg",1000*l["lunar_seed_t"],mo["seed_mass_kg"])],
                "Match the logistics manifest to the lunar seed on the same revision.","Refresh the booked seed or identify the allocation as a separate case.")
    mc=m.get("physical_inputs",{}).get("collector",{})
    ae=ar.get("element",{})
    if ae:
        a.context("architecture",DOC["architecture"],DOC["collector"])
        checks=[(k,ae[k],c[k]) for k in ("mass_kg","area_m2","P_electric_W","P_sun_intercepted_W","P_named_load_W","P_beamed_W","orbit_radius_AU") if k in ae]
        ac=ae.get("materials_by_mass_kg",{})
        checks.extend((k,ac.get(k,0),v) for k,v in c["materials_by_mass_kg"].items())
        a.pairs("Architecture collector and material inventory",checks,"Compare the physical element and all material masses against the collector release.",
                "Refresh the architecture discovery input and rerun its fleet rollups.")
    if "peer_growth" in ar and "conditional_dated_growth" in m:
        a.context("architecture",DOC["architecture"],DOC["mercury"])
        from reproduce import diff
        differences=list(diff(ar["peer_growth"],m["conditional_dated_growth"]))
        a.check("Conditional industrial growth handoff",not differences,"Compare all dates, acceptance events, growth and throughput at the same planning boundary.",
                dict(changed_paths=len(differences),examples=differences[:5]),"Refresh the architecture growth handoff from the Mercury release.")
    firm=m.get("firm",{})
    if "captured_power_W" in firm and not l.get("qualified_mercury_surface_to_ring_t"):
        a.context("cross-subsystem",DOC["mercury"],DOC["logistics"],DOC["architecture"],DOC["beaming"])
        a.check("Growth with zero orbital freight",not any(firm["captured_power_W"]) and not any(firm["captured_fraction_L_sun"]) and not b["firm_external_W"],
                "Check all published firm annual captures and the network firm export against the zero qualified Mercury launch schedule.",
                dict(years=len(firm["captured_power_W"]),maximum_firm_capture_W=max(firm["captured_power_W"],default=0),network_firm_W=b["firm_external_W"]))
    if mc:
        a.context("mercury",DOC["mercury"],DOC["collector"])
        import hashlib,json
        bom_hash=m["physical_inputs"].get("collector_BOM_sha256")
        if bom_hash:
            iso=hashlib.sha256(json.dumps(c["parts"],sort_keys=True,separators=(",",":")).encode()).hexdigest()
            a.check("Factory source material BOM",iso==bom_hash,
                "The SHA-256 covers every adopted flight part and material key.",dict(current=iso,factory=bom_hash),
                "Refresh the Mercury generator recipe against the released collector parts.")
        a.pairs("Adopted collector contract",[(k,mc[k],c[k]) for k in ("mass_kg","P_electric_W","P_sun_intercepted_W","P_named_load_W","orbit_radius_AU") if k in mc and k in c],
                "Compare matching physical fields even when both revisions are labeled r2.","Refresh the collector interface before pricing feed and delivered power.")
    elif m.get("revision")!="r3":
        a.row("WARN","Industrial collector interface","Detailed R2 collector handoff is pending.",{"collector_kg":c["mass_kg"]})
