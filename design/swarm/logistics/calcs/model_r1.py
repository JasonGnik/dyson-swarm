"""Compute one bounded freight campaign. Run with design/.venv-dyson/bin/python."""
raise SystemExit("Historical Round 1 implementation. Use calcs/model.py for the current release.")
from pathlib import Path
from math import ceil, floor, expm1, log, sqrt, pi, cos, radians, degrees, acos, isclose
import csv
import hashlib
import json
import sys
from collections import defaultdict


sys.dont_write_bytecode = True
from verification import accumulation, descent as simulate_descent, seed_packing, preposition

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "calcs"))
from swarm_common import C, Q_, load_params, save_json

P = load_params(HERE / "params.yaml")
E, M, R, S = [P[key] for key in ("earth", "mission", "ring", "schedule")]
G0 = C.g0.to("km/s**2").magnitude
MU = C.GM_sun.to("km**3/s**2").magnitude
AU = C.AU.to("km").magnitude
YEAR = Q_(1, "year").to("s").magnitude
checks = {}
def check(label, value):
    checks[label] = bool(value)
    if not value:
        raise ValueError(label)

def prop(final_t, dv, ve):
    return final_t * expm1(dv / ve)

def close(label, left, right):
    check(label, isclose(left, right, rel_tol=1e-9, abs_tol=1e-8))

def energy_t(mass_t, velocity_kms, efficiency):
    return (0.5 * Q_(mass_t, "tonne") * Q_(velocity_kms, "km/s")**2 / efficiency).to("MWh").magnitude

def atomic(name, data):
    path = HERE / "out" / name
    tmp = path.with_suffix(".part")
    save_json(tmp, data)
    tmp.replace(path)

interfaces = {}
def upstream(name, path):
    data = (ROOT / path).read_bytes()
    obj = json.loads(data)
    interfaces[name] = dict(path=path, sha256=hashlib.sha256(data).hexdigest(),
                            revision=obj.get("revision", obj.get("status", "see upstream")))
    return obj

moon = upstream("moon", "moon/out/moon.json")
merc = upstream("mercury", "mercury/out/mercury.json")
element = upstream("collector", "collector/out/element.json")
arch = upstream("architecture", "architecture/out/architecture.json")
moon_seed = moon.get("seed_mass_kg", 100000)/1000
mercury_seed = merc.get("seed_mass_kg", (merc.get("factory_mass_kg") or [100000])[0])/1000
kit = M["kit_t"]

with (HERE/"calcs/parts.csv").open() as f:
    parts = list(csv.DictReader(f))
base_mass = defaultdict(float)
for part in parts:
    part["count"] = int(part["count"])
    part["each_kg"] = float(part["each_kg"])
    part["line_mass_kg"] = part["count"] * part["each_kg"]
    base_mass[part["stage"]] += part["line_mass_kg"]/1000
dry = {s: m*(1+M["hardware_growth_fraction"]) for s,m in base_mass.items()}
atomic("vehicle_bom.json", dict(parts=parts, base_t=base_mass, design_dry_t=dry,
                               design_growth_fraction=M["hardware_growth_fraction"], basis="Engineering allocations; envelopes and masses unqualified."))
chem_ve = G0*M["mercury_isp_s"]
sep_ve = G0*M["sep_isp_s"]
lander_final = dry["lander"] + kit
descent = prop(lander_final, M["mercury_descent_kms"],chem_ve)
capture = prop(lander_final+descent, M["mercury_capture_kms"],chem_ve)
storable = capture + descent
cruise_dryend = lander_final + storable + dry["bus"]
xenon = prop(cruise_dryend, M["sep_dv_kms"], sep_ve)
cruise_wet = cruise_dryend+xenon
orbit_freight = cruise_wet-kit
shuttle_end = kit+dry["ascent"]
hydrolox = prop(shuttle_end, M["lunar_ascent_kms"], G0*M["lunar_ascent_isp_s"])
h2 = hydrolox/(1+M["lunar_OF"])
lox = hydrolox-h2
water = 9*h2/M["prop_handling_yield"]
water_energy = water*M["water_kWh_per_kg"] # t times kWh/kg = MWh
water_time = water_energy/(M["water_plant_power_kW"]*M["water_plant_duty"]*8.766)
close("water atom accounting", water, hydrolox+(8*h2-lox)+(1-M["prop_handling_yield"])*water)
close("cruise mass continuity", cruise_wet, kit+dry["lander"]+storable+dry["bus"]+xenon)
close("storable integrated capture and descent", chem_ve*log((lander_final+storable)/lander_final),M["mercury_capture_kms"]+M["mercury_descent_kms"])
power=M["sep_heads_on"]*M["sep_head_kW"]
thrust=(2*M["sep_eff"]*Q_(power,"kW")/Q_(sep_ve,"km/s")).to("N").magnitude
flow=thrust/(sep_ve*1000)
burn_year=xenon*1000/(flow*YEAR)
sep_energy=energy_t(xenon,sep_ve,M["sep_eff"])
close("jet energy and power time",sep_energy,power/1000*burn_year*YEAR/3600)
solar_flux=(C.L_sun/(4*pi*C.AU**2)).to("W/m^2").magnitude
bus_power=solar_flux*M["array_area_m2"]*M["array_EOL_eff"]*M["array_bus_delivery"]/1000
heat=power*(1-M["sep_eff"])+M["hotel_kW"]+(power+M["hotel_kW"])*(1/M["array_bus_delivery"]-1)
rad=(C.sigma_SB*Q_(M["radiator_area_m2"],"m^2")*M["radiator_eps"]*M["radiator_view"]*(Q_(M["radiator_K"],"K")**4-Q_(M["radiator_sink_K"],"K")**4)).to("kW").magnitude
def array_temp(incident, electrically_loaded=True):
    net=M["solar_alpha"]-(M["array_EOL_eff"] if electrically_loaded else 0)
    return (Q_(incident*net,"W/m^2")/(M["solar_eps_sum"]*C.sigma_SB))**0.25
temp=array_temp(solar_flux).to("K").magnitude
check("PV generation covers one disabled wing",bus_power*11/12>power+M["hotel_kW"])
check("one failed radiator panel",rad*9/10>heat)
check("SEP throughput relative to ground demonstrated head",xenon*1000/M["sep_heads_on"]<918)
check("SEP time and duty",burn_year/M["sep_duty"]<M["sep_time_allowance_yr"])
# Internal diameter estimates, 5 percent ullage. No pressure-vessel qualification.
def sph(d): return pi*d**3/6
def capsule(d,l): return sph(d)+pi*d*d*(l-d)/4
def fluid_capacity(volume,rho): return volume*0.95*rho/1000
caps = dict(xenon=fluid_capacity(14*sph(1.40),M["xenon_density_kg_m3"]),
            MMH=fluid_capacity(4*sph(2.60),M["storable_density_kg_m3"][0]),MON3=fluid_capacity(4*sph(2.60),M["storable_density_kg_m3"][1]),
            LH2=fluid_capacity(capsule(3.04,5.1),70),LOX=fluid_capacity(capsule(2.49,3.0),1140))
loads = dict(xenon=xenon,MMH=storable/(1+M["storable_OF"]),MON3=storable*M["storable_OF"]/(1+M["storable_OF"]),LH2=h2,LOX=lox)
check("single Xe bottle isolated before loading",caps["xenon"]*13/14>=xenon)
for species in loads: check("tank capacity "+species,caps[species]>=loads[species])
mercury_g=3.70
thrust_weight=(6-1)*M["mercury_engines_kN"]/((lander_final+descent)*mercury_g)
check("one-engine-out initial descent thrust to weight",thrust_weight>1.6)
check("one-engine-out lunar ascent thrust to weight",2*M["lunar_ascent_engine_kN"]/((shuttle_end+hydrolox)*1.62)>1.5)
# Mercury spherical reference state, two-body dynamics.
mu_mercury=22031.87 # km3/s2 JPL
r_mercury=2439.7
parking_r=r_mercury+300
vpark=sqrt(mu_mercury/parking_r)
vinf_max=sqrt(max(0,(vpark+M["mercury_capture_kms"])**2-2*vpark**2))
def circular(au): return sqrt(MU/(AU*au))
def hohmann(a,b):
    va,vb=circular(a),circular(b)
    return [abs(va*(sqrt(2*b/(a+b))-1)),abs(vb*(1-sqrt(2*a/(a+b)))),pi*sqrt(((a+b)*AU/2)**3/MU)/86400]
ref=hohmann(1,0.387098)
# Atmospheric drag is absent; launch to an ellipse touching the surface then raise periapsis.
def ring_lane(au,inc,extra_kms=0,mass_scale=1):
    v0=circular(0.387098)
    v1=circular(au)
    semi=(r_mercury+parking_r)/2
    surface=sqrt(mu_mercury*(2/r_mercury-1/semi))
    apex=sqrt(mu_mercury*(2/parking_r-1/semi))
    circ_dv=vpark-apex+0.075
    edel=sqrt(v0*v0+v1*v1-2*v0*v1*cos(pi/2*radians(inc)))
    trim=R["arrival_trim_kms"]
    dv=vpark+edel+trim+extra_kms
    # A pilot tug uses copies of the seed bus. Fit one extra bank of twelve
    # xenon tanks to each bus so that the array and radiator fly independently
    # of the stowed collector. Reserve capacity and a complete spare head set.
    mass_kit=mass_scale*element["mass_kg"]/1000
    added_bank_t=(12*110+260+150)/1000*(1+M["hardware_growth_fraction"])
    for buses in range(1,101):
        tug=buses*(dry["bus"]+added_bank_t)
        final=mass_kit+tug
        gas=prop(final,dv,sep_ve)
        if gas<0.95*buses*(1+12/14)*caps["xenon"] and gas*1000/(40*buses)<918:
            break
    else:
        return dict(orbit_AU=au,plane_change_deg=inc,tug_total_kms=dv,
                    feasible_with_these_buses=False,reason="Asymptotic tank or head throughput capacity exceeded")
    placed=final+gas
    shell=placed*R["packaging_fraction"]
    gas_circ=prop(placed+shell,circ_dv,0.60)
    gross=placed+shell+gas_circ
    ee=energy_t(gas,sep_ve,M["sep_eff"])
    elapsed=ee/(buses*power/1000*R["duty"]*YEAR/3600)
    return dict(orbit_AU=au,plane_change_deg=inc,driver_release_kms=surface,apoapsis_circ_and_margin_kms=circ_dv,
                cold_gas_O2_t=gas_circ,packaging_t=shell,assembled_wet_t=placed,driver_gross_t=gross,
                park_escape_spiral_kms=vpark,heliocentric_edelbaum_kms=edel,slot_trim_kms=trim,
                tug_total_kms=dv,tug_bus_count=buses,tug_power_kW=buses*power,tug_dry_t=tug,SEP_propellant_t=gas,ring_useful_t=mass_kit,
                driver_electric_MWh=energy_t(gross,surface,R["driver_eff"]),SEP_electric_MWh=ee,
                minimum_power_limited_years=elapsed,cap_intersection_review_required=True)
ring=ring_lane(element["orbit_radius_AU"],R["low_inclination_deg"])
ref_ring=hohmann(0.387098,element["orbit_radius_AU"])
high_lane=ring_lane(element["orbit_radius_AU"],60)
net=E["tanker_gross_offload_t"]*E["depot_delivery_fraction"]
def earth_leg(payload,dv):
    fuel=prop(E["ship_dry_t"]+payload,dv,G0*E["engine_isp_s"])/0.98
    check("LEO capacity "+str(dv),fuel<=E["upper_capacity_t"])
    return fuel,ceil(fuel/net)
# Count full-load design envelopes, including part-filled last flights and no carried depot balance.
surf=earth_leg(E["cargo_capacity_t"],E["cargo_surface_dv_kms"])
orb=earth_leg(E["cargo_capacity_t"],E["freight_orbit_dv_kms"])
crew=earth_leg(E["crew_hardware_and_stores_t"],E["crew_roundtrip_dv_kms"])
seed_n=ceil(mercury_seed/kit)
# Conservatively debit an entire 10 t vehicle for any part-filled seed rack.
mat=element.get("materials_by_mass_kg",{})
nonlocal_fraction=max(R["import_floor_fraction_of_kit"],sum(v for k,v in mat.items() if k not in ("Si","Al","Fe","Mg","Ti","O","Ca"))/element["mass_kg"])
# Book launches by departure phase and receipts by arrival phase.
central=S["central"]
support_arrivals=range(central[4],central[-1])
support_departures=[y-int(M["sep_time_allowance_yr"]) for y in support_arrivals]
seed_departures=[central[4]-int(M["sep_time_allowance_yr"])-1-((seed_n-1-j)//2) for j in range(seed_n)]
check("seed release lies inside phase 3", min(seed_departures)>=central[3])
check("support flight capacity matches annual import contract",kit==M["support_t_per_year"])
nonlocal_fraction=max(nonlocal_fraction,sum(v for k,v in merc.get("collector_and_transfer_recipe_per_kg_installed_before_losses",{}).get("import_kg",{}).items() if k not in ("transfer_propellant","tug_hardware"))+merc.get("transfer",{}).get("tug_dry_import_fraction",0.30)*ring["tug_dry_t"]/ring["ring_useful_t"])
expansion=moon.get("phases",[])
def moon_program(year):
    age=year-central[1]
    if age<0 or not expansion: return 0,0
    step=max((p for p in expansion if p["start_year"]<=age),key=lambda p:p["start_year"])
    build=step["incremental_hardware_from_Earth_kg"]/1000 if age==step["start_year"] and age>0 else 0
    return build,sum(step["recurring_imports_kg_yr"].values())/1000
phase=[]
ring_inventory=0.
yearly_ring=[]
annual_freight=[]
ring_tries=0
for i,name in enumerate(S["names"]):
    crew_n=S["crew_sorties"][i]
    a,b=central[i:i+2]
    support_n=sum(a<=y<b for y in support_departures)
    arrivals=sum(a<=y<b for y in support_arrivals)
    seed_batch=sum(a<=y<b for y in seed_departures)
    n=seed_batch+support_n
    lunar_seed=moon_seed if i==1 else 0
    kit_load=(mercury_seed if seed_batch else 0)+support_n*kit
    growth=sum(moon_program(y)[0] for y in range(a,b))
    repairs=sum(moon_program(y)[1] for y in range(a,b))
    local_other=S["lunar_extra_t"][i]+lunar_seed+growth+repairs
    trans_surface=kit_load+n*(dry["ascent"]+water)
    trans_orbit=n*orbit_freight
    surface_cargo=local_other+trans_surface*(1+M["cargo_packaging_fraction"])
    orbit_cargo=trans_orbit*(1+M["cargo_packaging_fraction"])
    # Plan one-year supply batches. Each vehicle receives the requirement for
    # its actual payload; forward capacity booked in earlier phases is not reused.
    yearly_surf=[]; yearly_orb=[]; yearly_tank=[]; yearly_refill=[]
    demand_s=[]; demand_o=[]
    for y in range(a,b):
        ny=seed_departures.count(y)+support_departures.count(y)
        by,ry=moon_program(y)
        ys=(lunar_seed if y==central[1] else 0)+by+ry+(S["lunar_extra_t"][i] if y==(b-1 if i==0 else a) else 0)+ny*(kit+dry["ascent"]+water)*(1+M["cargo_packaging_fraction"])
        yo=ny*orbit_freight*(1+M["cargo_packaging_fraction"])
        demand_s.append(ys); demand_o.append(yo)
    surface_loads=preposition(demand_s,E["cargo_capacity_t"],2)
    orbit_loads=preposition(demand_o,E["cargo_capacity_t"],2)
    for y,sl,ol in zip(range(a,b),surface_loads,orbit_loads):
        yc=int(y in [a+2,a+5][:crew_n])
        cargo_tasks=[earth_leg(m,E["cargo_surface_dv_kms"]) for m in sl]+[earth_leg(m,E["freight_orbit_dv_kms"]) for m in ol]
        yearly_surf.append(len(sl)); yearly_orb.append(len(ol))
        yt=sum(x[1] for x in cargo_tasks)+yc*crew[1]
        yf=sum(x[0] for x in cargo_tasks)+yc*crew[0]
        yearly_tank.append(yt); yearly_refill.append(yf)
        annual_freight.append(dict(year=y,lunar_surface_t=sum(sl),lunar_staging_orbit_t=sum(ol),tanker_frequency_days=E["tanker_spacing_days"],tankers=yt,
                                   cargo_landers=len(sl),orbital_freighters=len(ol),crew_sorties=yc,
                                   required_effective_tanker_lanes=ceil(yt*E["tanker_spacing_days"]/(365.25*E["pad_usable_fraction"]))))
    close("annual staging shipments "+str(i),sum(x["lunar_staging_orbit_t"] for x in annual_freight if a<=x["year"]<b),orbit_cargo)
    close("annual surface shipments "+str(i),sum(x["lunar_surface_t"] for x in annual_freight if a<=x["year"]<b),surface_cargo)
    ls,lo=sum(yearly_surf),sum(yearly_orb)
    campaigns=ls+lo+crew_n
    # Launch a replacement at each phase or after eight recipient ships.
    depots=ceil(campaigns/E["depot_life_campaigns"])
    tank=sum(yearly_tank)
    star=campaigns+tank+depots
    stages_ground=star*(E["upper_capacity_t"]+E["booster_capacity_t"])
    refill=sum(yearly_refill)
    installed=0
    attempted=0
    per_ring=ring["SEP_propellant_t"]+nonlocal_fraction*ring["ring_useful_t"]
    # 50% of recurring imports to new factories and spares, remainder to kits.
    # Whole kits, carried inventory, upstream factory output, finite active life.
    for year in range(a,b):
        ring_inventory += 0.5*kit*(year in support_arrivals)
        age=year-central[4]
        industrial_capacity=sum(merc.get("collector_elements_produced_per_year",[])[0:max(0,age+1)])
        permitted=max(0,floor(industrial_capacity)-ring_tries)
        new=min(permitted,floor(ring_inventory/per_ring))
        prior_good=ring_tries-ring_tries//25
        ring_inventory-=new*per_ring
        ring_tries+=new
        good=ring_tries-ring_tries//25-prior_good
        attempted+=new
        installed+=good
        yearly_ring.append(dict(year=year,released=new,accepted_after_transit=good))
    windows={s:[S[s][i],S[s][i+1]] for s in ("optimistic","central","pessimistic")}
    years=windows["central"][1]-windows["central"][0]

    # Support transport can operate across phase boundaries; batch in advance if short.
    phase.append(dict(phase=i,name=name,years_half_open=windows,annualized_years=years,
                      project_extra_infrastructure_t=S["lunar_extra_t"][i],lunar_seed_t=lunar_seed,
                      moon_factory_expansion_import_t=growth,moon_factory_maintenance_import_t=repairs,
                      seed_departures=seed_batch,support_departures=support_n,support_arrivals=arrivals,
                      landed_Mercury_seed_this_phase_t=sum(a<=y+M["sep_time_allowance_yr"]<b for y in seed_departures)*kit,
                      landed_Mercury_support_this_phase_t=arrivals*kit,
                      earth_to_LEO_manifest_cargo_t=surface_cargo+orbit_cargo,earth_to_lunar_surface_cargo_t=surface_cargo,
                      earth_to_lunar_staging_orbit_cargo_t=orbit_cargo,moon_surface_to_staging_useful_t=kit_load,
                      moon_departure_gross_t=n*(shuttle_end+hydrolox),lunar_staging_to_mercury_gross_t=n*cruise_wet,
                      mercury_surface_useful_t=kit_load,mercury_surface_lander_hardware_t=n*dry["lander"],
                      interplanetary_sorties=n,earth_surface_cargo_ships=ls,earth_staging_freighters=lo,
                      crew_HLS_sorties=crew_n,SLS_Orion_launches=crew_n,astronaut_surface_visits=2*crew_n,
                      depots=depots,tanker_launches=tank,starship_stack_launches=star,total_dedicated_earth_launches=star+crew_n,
                      tanker_gross_offload_t=tank*E["tanker_gross_offload_t"],refill_requirement_t=refill,
                      ground_methalox_full_load_t=stages_ground,earth_methane_LHV_input_TJ=stages_ground/4.6*0.050,
                      lunar_water_feed_t=n*water,lunar_ascent_hydrolox_t=n*hydrolox,lunar_LH2_t=n*h2,lunar_LOX_t=n*lox,mercury_storable_t=n*storable,cruise_xenon_t=n*xenon,
                      lunar_propulsion_plant_MWh=n*water_energy,seed_SEP_MWh=n*sep_energy,
                      conditional_ring_attempts=attempted,conditional_ring_kits=installed,mercury_surface_to_driver_gross_t=attempted*ring["driver_gross_t"],
                      ring_useful_delivery_t=installed*ring["ring_useful_t"],ring_SEP_gas_t=attempted*ring["SEP_propellant_t"],
                      ring_O2_t=attempted*ring["cold_gas_O2_t"],ring_driver_MWh=attempted*ring["driver_electric_MWh"],
                      ring_SEP_MWh=attempted*ring["SEP_electric_MWh"],annual_tankers=tank/years,peak_year_tankers=max(yearly_tank),
                      tanker_lane_years=tank*E["tanker_spacing_days"]/(365.25*E["pad_usable_fraction"]),
                      earth_to_surface_indicative_USD=surface_cargo*E["cargo_surface_price_USD_per_t"],
                      SLS_Orion_historical_comparator_USD=crew_n*E["crew_system_historical_USD"],
                      full_program_cost_USD=None))
sea_transit=ceil(max(1.,ring["minimum_power_limited_years"]))
port_years=ring["driver_gross_t"]/R["standalone_port_gross_t_yr"]
transit=ceil(port_years)+sea_transit
port_free=central[0]
ring_arrivals={}
transport_batches=[]
for row in yearly_ring:
    for batch_index in range(row["released"]):
        begin=max(row["year"],port_free)
        port_free=begin+port_years
        arrival=ceil(port_free)+sea_transit
        accepted=batch_index<row["accepted_after_transit"]
        if accepted: ring_arrivals[arrival]=ring_arrivals.get(arrival,0)+1
        transport_batches.append(dict(ready_year=row["year"],port_start_year=begin,port_finish_year=port_free,
                                      slot_arrival_year=arrival,accepted=accepted))
for row in yearly_ring:
    y=row["year"]
    row["active_at_end_of_year"]=sum(n for yr,n in ring_arrivals.items() if y-element["lifetime_yr"]<yr<=y)
for p in phase:
    a,b=p["years_half_open"]["central"]
    p["conditional_active_elements_at_phase_end"]=yearly_ring[b-1-central[0]]["active_at_end_of_year"]
    p["ring_delivered_by_date_t"]=sum(n for y,n in ring_arrivals.items() if a<=y<b)*ring["ring_useful_t"]
close("support cohorts arrive and depart once",sum(p["support_arrivals"] for p in phase),sum(p["support_departures"] for p in phase))
close("lunar factory imported increment",sum(p["moon_factory_expansion_import_t"] for p in phase),sum(p["incremental_hardware_from_Earth_kg"]/1000 for p in expansion if p["start_year"]>0))

totals={k:sum(p[k] for p in phase) for k,v in phase[0].items() if isinstance(v,(int,float)) and k not in ("phase","annual_tankers","annualized_years","conditional_active_elements_at_phase_end","peak_year_tankers")}
ship=dict(design_dry_t=dry,mercury_payload_capacity_t=kit,NRHO_departure_wet_t=cruise_wet,
          earth_to_NRHO_net_per_seed_t=orbit_freight,lunar_departure_gross_t=shuttle_end+hydrolox,
          mercury_capture_prop_t=capture,mercury_descent_prop_t=descent,mercury_landed_total_t=lander_final,
          sep_xenon_t=xenon,tank_load_t=loads,tank_usable_capacity_t=caps,lunar_ascent_prop_t=hydrolox,
          water_feed_t=water,oxygen_surplus_t=8*h2-lox,lost_water_equiv_t=water*(1-M["prop_handling_yield"]),
          LH2_t=h2,LOX_t=lox,water_plant_MWh=water_energy,water_plant_calendar_years=water_time,
          solar_bus_kW_1AU=bus_power,SEP_input_kW=power,thrust_N=thrust,SEP_kg_per_second=flow,
          burn_year=burn_year,thrust_calendar_year_at_duty=burn_year/M["sep_duty"],cruise_MWh=sep_energy,
          thrusting_heat_rejection_kW=heat,radiator_net_kW=rad,array_loaded_K=temp,
          array_open_circuit_K=array_temp(solar_flux,False).to("K").magnitude,
          perihelion_sun_angle_deg=degrees(acos(0.3075**2)),Mercury_flyby_arrival_vinf_ceiling_kms=vinf_max,
          descent_one_out_initial_TW=thrust_weight)
trade=dict(earth_mercury_hohmann_departure_arrival_kms_coast_days=ref,
           direct_chemical_mass_ratio_heliocentric_only=1+prop(1,sum(ref[:2]),G0*445),
           direct_SEP_ideal_xenon_t=prop(cruise_dryend,sum(ref[:2]),sep_ve),
           all_surface_pre_split_hydrolox_t=prop(cruise_wet+0.12*cruise_wet, M["lunar_ascent_kms"],G0*M["lunar_ascent_isp_s"]),
           ring_hohmann_kms_kms_days=ref_ring,ring_high_inclination=high_lane,
           tanker_sensitivity=[dict(offload_t=x,retention=f,cargo_tankers=ceil(surf[0]/(x*f)),crew_tankers=ceil(crew[0]/(x*f))) for x,f in [(50,.8),(80,.9),(100,.95)]])
profile=simulate_descent(mu_mercury,r_mercury,parking_r,lander_final,M["mercury_isp_s"],G0,0.90*5*M["mercury_engines_kN"],M["mercury_descent_kms"])
check("2D one engine out commanded descent plus reserve",profile["ideal_commanded_dv_kms"]+0.10<M["mercury_descent_kms"])
profile["reserve_kms"]=M["mercury_descent_kms"]-profile["ideal_commanded_dv_kms"]
ship["descent_2D_profile"]=profile
sail_year=8
a1=circular(1)*1000*(1-0.387098**1.5)/(3*sail_year*YEAR)
f1=2*solar_flux/C.c.to("m/s").magnitude*2/(3*sqrt(3))
sail_area=cruise_dryend*1000/(f1/a1-0.015)
trade["sail_reference"]=dict(ideal_years=sail_year,required_1AU_transverse_accel_ms2=a1,reflective_area_m2=sail_area,
                            sail_system_t=sail_area*.015/1000,excludes_capture_and_earth_escape=True)
ring_span=abs(element["orbit_radius_AU"]**1.5-0.387098**1.5)
ring_sail_accel=circular(1)*1000*ring_span/(3*7*YEAR)
dedicated_area=element["mass_kg"]/(f1/ring_sail_accel-0.015)
existing_accel=f1*element["area_m2"]/element["mass_kg"]
trade["ring_sail"]=dict(ideal_spiral_yr=7,fully_reflective_assumed=True,area_m2=dedicated_area,
                         additional_sail_t=dedicated_area*.015/1000,
                         ideal_years_if_existing_area_perfect_mirror=circular(1)*1000*ring_span/(3*existing_accel*YEAR),
                         unsupported_maneuvers=["planetary escape","SRP handoff","plane change","slot insertion"])
trade["depot_chronology"]={str(loss):{role:accumulation(E["tanker_gross_offload_t"],6,loss,target[0]) for role,target in [("cargo",surf),("orbital_freight",orb),("crew",crew)]} for loss in [0.0005,0.002,0.005]}
trade["unfeathered_perihelion_open_circuit_K"]=array_temp(solar_flux/.3075**2,False).to("K").magnitude
trade["no_flybys_low_thrust_coplanar_kms"]=circular(.387098)-circular(1)
trade["mercury_perihelion_velocity_departure_bias_kms"]=(sqrt(2/.3075-1/.387098)-1/sqrt(.387098))*circular(1)
trade["prior_ring_shared_array_calendar_y"]=energy_t(prop(element["mass_kg"]/1000*1.2,ring["tug_total_kms"],30),30,.6)/(element["P_electric_W"]/1e6*.20*.65*YEAR/3600)
atomic("seed_manifest.json",dict(source="mercury/calcs/parts.csv",racks=seed_packing(ROOT/"mercury/calcs/parts.csv"),
                                constraint="indivisible hardware; rotating spares repacked; orthogonal stowage in assumed folded boxes. Structural loads, restraints and access unverified"))
trade["eccentricity_allowance_ring"]=ring_lane(element["orbit_radius_AU"],R["low_inclination_deg"],9.5)
trade["collector_with_growth_ring"]=ring_lane(element["orbit_radius_AU"],R["low_inclination_deg"],mass_scale=element.get("wet_with_growth_kg",element["mass_kg"])/element["mass_kg"])
trade["no_lunar_detour_avoided_surface_t_per_sortie"]=(kit+dry["ascent"]+water)*(1+M["cargo_packaging_fraction"])
trade["no_lunar_detour_extra_orbit_t_per_sortie"]=kit*(1+M["cargo_packaging_fraction"])
trade["qualified_PSR_feed_per_sortie_t_at_2pct_and_60pct_recovery"]=water/(0.02*0.60)
trade["crew_max_effective_dry_t"]=E["upper_capacity_t"]*.98/expm1(E["crew_roundtrip_dv_kms"]/(G0*E["engine_isp_s"]))-E["crew_hardware_and_stores_t"]
trade["lunar_driver_bulk_energy_MWh_per_10t"]=10*(moon.get("mass_driver") or {}).get("service_case_grid_MJ_kg_cargo",5.6)/3.6
ship["xenon_throughput_per_active_head_kg"]=1000*xenon/M["sep_heads_on"]
ring["arrivals_by_year"]={str(y):n for y,n in ring_arrivals.items()}
ring["conditional_port_t_yr"]=R["standalone_port_gross_t_yr"]
ring["port_loading_years_per_kit"]=port_years
ring["transport_batches"]=transport_batches
ring["tug_import_fraction_used"]=merc.get("transfer",{}).get("tug_dry_import_fraction",0.30)
ring["active_after_horizon_is_conditional_on_storage_life"]=True
check("no premature project lunar cargo",not any(z["lunar_surface_t"] for z in annual_freight if z["year"]<central[1]-1))
check("ground stack inventory",totals["starship_stack_launches"]==sum(totals[k] for k in ["earth_surface_cargo_ships","earth_staging_freighters","crew_HLS_sorties","depots","tanker_launches"]))
check("refill and delivered inventory",totals["refill_requirement_t"]<=totals["tanker_gross_offload_t"]*E["depot_delivery_fraction"])
doc=dict(revision="calculated v2; conditional feasibility; see notes/design.md",as_of="2026-11-26",units="t = metric tonne; suffixes name units; USD nominal source-year",
         upstream=interfaces,lunar_seed_t=moon_seed,mercury_seed_t=mercury_seed,phase_windows_central_start_year=S["central"][:-1],
         earth_to_moon=dict(useful_cargo_per_one_way_flight_t=E["cargo_capacity_t"],fuel_tanker_net_t=net,
                            surface=[*surf],staging_orbit=[*orb],crew=[*crew],tuple_definition=["LEO refill t","tankers per ship"],
                            full_load_launches_per_landed_t_excluding_depot=(1+surf[1])/E["cargo_capacity_t"],
                            propellant_ground_load_per_full_stack_t=E["upper_capacity_t"]+E["booster_capacity_t"]),
         moon_to_mercury=ship,mercury_to_ring=ring,delta_v_kms={k:v for k,v in {**E,**M}.items() if k.endswith("_kms")},
         phases=phase,totals=totals,annual_freight=annual_freight,annual_ring_schedule=yearly_ring,
         support_arrival_years=list(support_arrivals),seed_departure_years=seed_departures,
         seed_arrival_years=[y+int(M["sep_time_allowance_yr"]) for y in seed_departures],
         ring_booked_transit_years=transit,
         funding_boundary="Dedicated project flights only; NASA/industry-wide demonstrations and SLS propellant separate. Mercury gross and uses booked by dispatch; dated landings also tabulated.",
         cost_basis="SpaceX advertised lunar cargo rate times manifested Earth-to-surface mass; excludes NRHO freight, crews, plants, development, financing and operations.",trade=trade,nonlocal_collector_mass_fraction_for_import_screen=nonlocal_fraction,
         gates=dict(lunar_driver_qualified_kg_yr=(moon.get("mass_driver") or {}).get("qualified_throughput_kg_yr"),
                    qualified_mercury_surface_to_ring_t=0,full_engine_support_year=None,
                    assisted_ephemeris_trajectory_verified=False,industry_growth_indefinite=False),
         automated_checks=checks)
doc["phase_scenario_assumptions"]={"optimistic":"two seed flights per year, 8 year cruise and early availability; unbooked","central":"two seed flights per year, 10 year cruise; funded manifest before 2110","pessimistic":"one seed flight per year, 12 year cruise, development holds; unbooked or never"}
doc["external_firm_service_W"]=arch.get("external_firm_service_W",{})
doc["earth_to_moon"].update({"tanker_gross_offload_t":E["tanker_gross_offload_t"],"post_refill_availability_fraction":0.98,"effective_dry_t":E["ship_dry_t"],"offload_fraction_reaching_recipient":E["depot_delivery_fraction"],"vacuum_isp_s":E["engine_isp_s"],"upper_ground_capacity_t":E["upper_capacity_t"],"booster_ground_capacity_t":E["booster_capacity_t"]})
doc["literature_and_assumption_register"]="notes/sources.md"
doc["phase_booking"]="Central years half-open. Cargo and energy by departure or commitment; landed_Mercury_* and ring_delivered_by_date_t by receipt. Qualified capacity is zero."
doc["mercury_factory_interface"]={"early_doubling_yr":merc.get("early_doubling_time_yr"),"recurring_import_fraction":merc.get("recurring_import_fraction"),"first_full_seed_operating_year":central[4],"scope":"industrial production is capped by upstream whole-kit series"}
doc["mercury_to_ring"]["caveat"]="Circular mean Mercury orbit, ideal inclination steering and unverified assembly/slot service. First service year conditional."
doc["moon_to_mercury"].update({"transfer_years_allowance":M["sep_time_allowance_yr"],"sorties_for_seed":seed_n,"seed_payload_per_sortie_t":kit,"flyby_assisted_SEP_allocation_km_s":M["sep_dv_kms"]})
atomic("logistics.json",doc)
for k,v in ship.items(): print(k,v)
for p in phase: print(p["phase"],p["earth_to_lunar_surface_cargo_t"],p["earth_to_lunar_staging_orbit_cargo_t"],p["conditional_ring_kits"],p["total_dedicated_earth_launches"])
