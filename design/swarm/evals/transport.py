import math
from ledger import AU, C, GM, YEAR
NASA="https://science.nasa.gov/mission/messenger/"
def rocket(final,delta_v,isp):
    return final*math.expm1(delta_v/(C.g0.to("km/s^2").m*isp))
def transfer(r1,r2):
    a,b=r1*AU,r2*AU
    semi=(a+b)/2
    dv=[abs(math.sqrt(GM*(2/r-1/semi))-math.sqrt(GM/r))/1000 for r in (a,b)]
    return [*dv,math.pi*math.sqrt(semi**3/GM)/86400]
def evaluate(a):
    doc="logistics/out/logistics.json"
    par="logistics/params.yaml"
    vb="logistics/out/vehicle_bom.json"
    a.context("logistics",doc,par,vb)
    d,p,b=map(a.read,[doc,par,vb])
    e,m=p["earth"],p["mission"]
    ls=d["moon_to_mercury"]
    r=d["mercury_to_ring"]
    em=d["earth_to_moon"]
    dry={}
    for row in b["parts"]:
        stage=row["stage"]
        dry[stage]=dry.get(stage,0)+row["count"]*row["each_kg"]*.001*(1+m["hardware_growth_fraction"])
    k=m["kit_t"]
    landed=k+dry["lander"]
    descent=rocket(landed,m["mercury_descent_kms"],m["mercury_isp_s"])
    capture=rocket(landed+descent,m["mercury_capture_kms"],m["mercury_isp_s"])
    escape=rocket(landed+descent+capture+dry["bus"],m["sep_dv_kms"],m["sep_isp_s"])
    tests=[("lunar ascent",ls["lunar_ascent_prop_t"],rocket(k+dry["ascent"],m["lunar_ascent_kms"],m["lunar_ascent_isp_s"])),
           ("capture",ls["mercury_capture_prop_t"],capture),("descent",ls["mercury_descent_prop_t"],descent),
           ("cruise",ls["sep_xenon_t"],escape)]
    for name in ("surface","staging_orbit","crew"):
        dv=e[{"surface":"cargo_surface_dv_kms","staging_orbit":"freight_orbit_dv_kms","crew":"crew_roundtrip_dv_kms"}[name]]
        payload=e["crew_hardware_and_stores_t"] if name=="crew" else e["cargo_capacity_t"]
        fuel=rocket(e["ship_dry_t"]+payload,dv,e["engine_isp_s"])/em["post_refill_availability_fraction"]
        tests.append((name,em[name][0],fuel))
        cnt=math.ceil(fuel/(e["tanker_gross_offload_t"]*e["depot_delivery_fraction"]))
        a.check(name+" Starship refills",cnt==em[name][1] and fuel<=e["upper_capacity_t"],
                "Round up individual tanker deliveries after offload and depot losses.",dict(required_prop_t=fuel,tankers=cnt,published=em[name][1]))
    for label,lane in [("baseline",r),("growth",d["trade"]["collector_with_growth_ring"]),
                        ("eccentric",d["trade"]["eccentricity_allowance_ring"]),("inclined",d["trade"]["ring_high_inclination"])]:
        if "SEP_propellant_t" not in lane:
            a.row("KNOWN_LIMIT",label+" transfer hardware","Producer reports infeasible sizing for this alternative.",{"dv_km_s":lane["tug_total_kms"]})
            continue
        final=lane["ring_useful_t"]+lane["tug_dry_t"]
        tests.extend([(label+" tug Xe",lane["SEP_propellant_t"],rocket(final,lane["tug_total_kms"],m["sep_isp_s"])),
                      (label+" parking O2",lane["cold_gas_O2_t"],(lane["assembled_wet_t"]+lane["packaging_t"])*math.expm1(lane["apoapsis_circ_and_margin_kms"]/.60)),
                      (label+" total dv",lane["tug_total_kms"],lane["park_escape_spiral_kms"]+lane["heliocentric_edelbaum_kms"]+lane["slot_trim_kms"]+
                       (9.5 if label=="eccentric" else 0))])
    a.pairs("Leg propellant and velocity ledgers",tests,"Tsiolkovsky with reconstructed final masses and each stage's exhaust velocity. Orbital trim O₂ uses the model's 0.60 km/s assumption.")
    a.context("logistics",doc,par,NASA)
    tests=[]
    for label,key,lo,hi in [("Earth–Mercury","earth_mercury_hohmann_departure_arrival_kms_coast_days",1,.387098),
                         ("Mercury–ring","ring_hohmann_kms_kms_days",.387098,r["orbit_AU"])]:
        tests.extend((label+" "+unit,x,y) for unit,x,y in zip(["departure km/s","arrival km/s","coast days"],d["trade"][key],transfer(lo,hi),strict=True))
    a.pairs("Hohmann transfer comparisons",tests,"Vis-viva at each endpoint and half-period of the transfer ellipse.")
    a.row("KNOWN_LIMIT","Gravity-assist itinerary","MESSENGER took about 6.6 years from launch to Mercury orbit. The booked duration exceeds the thrust duty calculation. A dated flyby sequence and arrival state would qualify this trajectory.",
          dict(booked_yr=ls["transfer_years_allowance"],thrust_at_duty_yr=ls["thrust_calendar_year_at_duty"]))
    merc="mercury/out/mercury.json"
    moon="moon/out/moon.json"
    a.context("logistics",doc,merc,moon,"collector/out/element.json")
    prod=a.read(merc)["collector_elements_produced_per_year"]
    phases=d["phases"]
    for case in ("optimistic","central","pessimistic"):
        intervals=[x["years_half_open"][case] for x in phases]
        a.check(case+" phase chronology",all(lo<hi for lo,hi in intervals) and all(l[1]==r[0] for l,r in zip(intervals,intervals[1:])),
                "Half-open phases contiguous and positive.",{"intervals":intervals})
    releases=0
    bounds=[]
    booked=d["annual_ring_schedule"]
    arrivals={int(y):n for y,n in r["arrivals_by_year"].items()}
    start=d["mercury_factory_interface"]["first_full_seed_operating_year"]
    life=a.read("collector/out/element.json")["lifetime_yr"]
    tests=[]
    for row in booked:
        y=row["year"]
        releases+=row["released"]
        bounds.append(releases-sum(prod[:max(0,y-start+1)]))
        tests.append((str(y),row["active_at_end_of_year"],sum(n for t,n in arrivals.items() if y-life<t<=y)))
    a.pairs("Commissioned fleet chronology",tests,"Arrival cohort still within its service life.")
    phases_mass=sum(x["landed_Mercury_seed_this_phase_t"] for x in phases)
    a.check("Industrial and port chronology",max(bounds)<=0 and
            all(b["ready_year"]<=b["port_start_year"]<b["port_finish_year"]<=b["slot_arrival_year"]-r["minimum_power_limited_years"]+1e-8 for b in r["transport_batches"])
            and math.isclose(phases_mass,a.read(merc)["seed_mass_kg"]/1000),
            "Cumulative releases bounded by Mercury production, port handling and powered cruise precede each arrival.",
            dict(attempted=releases,dated_arrivals=arrivals,seed_t=phases_mass,last_funded_year=booked[-1]["year"]))
    a.pairs("Surface seeds and growth imports",[("lunar kg",d["lunar_seed_t"]*1000,a.read(moon)["seed_mass_kg"]),
            ("growth t",sum(x["moon_factory_expansion_import_t"] for x in phases),
             sum(x["incremental_hardware_from_Earth_kg"]/1000 for x in a.read(moon)["phases"] if x["start_year"]>0))],
            "Compare dated industrial campaign with producer mass requirements.")
