"""Independent release-3 checks at the flight article, freight customer and annual fleet boundaries."""
import csv
import json
import math
from collections import Counter

from ledger import AU, C, L, LIGHT, YEAR

GEN="collector/out/industrial_generator.json"
CTRL="collector/out/industrial_control.json"
LOC="collector/out/industrial_localization.json"
MERC="mercury/out/mercury.json"
MOON="moon/out/moon.json"
HISTORY="mercury/out/reference_history.json"
CAL="architecture/out/capture_calendar.json"
ENG="architecture/out/engine_interface.json"
BOM="bom/out/bom.json"
PORT="massdriver/out/massdriver.json"


def collector(a):
    a.context("collector", GEN, CTRL, LOC, "collector/params.yaml", "collector/calcs/r3_orbit.py")
    g,ctrl,loc=map(a.read,(GEN,CTRL,LOC))
    cfg=a.read("collector/params.yaml")["round3_industrial"]
    ref=loc["reference"]
    p=L/(4*math.pi*(g["orbit_radius_AU"]*AU)**2*LIGHT)
    ve=cfg["Mg_Isp_s"]*C.g0.to("m/s^2").m
    vector=cfg["effective_impulse_vector_fraction"]
    force=2*ctrl["propulsion_peak_input_W"]*cfg["wall_to_jet_efficiency"]*vector/ve
    measured=[("peak force N",ctrl["propulsion_peak_delivered_N"],force)]
    inv=[]
    for label,v,cases,required,available in [
        ("current",g,ctrl["service_cases"],ctrl["full_impulse_reserve_case_m_s"],ctrl["available_delivered_delta_v_m_s"]),
        ("localized",ref,ctrl["reference_service_cases"],ctrl["reference_impulse_reserve_case_m_s"],ctrl["reference_available_delivered_delta_v_m_s"])]:
        parts=v["parts"]
        chemicals=Counter()
        for part in parts:
            for species,f in part["composition"].items():
                chemicals[species]+=part["count"]*part["unit_mass_kg"]*f
        fill=[part for part in parts if part["name"]=="Magnesium feedstock"]
        fill_kg=sum(part["mass_kg"]*part["composition"]["Mg"] for part in fill)
        domestic=sum(part["mercury_kg"]*part["composition"]["Mg"] if label=="localized" else part["mass_kg"]*part["current_mercury_fraction"]*part["composition"]["Mg"] for part in fill)
        inv.extend([(label+" mass kg",v["mass_kg"],sum(chemicals.values())),(label+" dry and fill kg",v["mass_kg"],v["dry_mass_kg"]+fill_kg),
                    (label+" xenon kg",chemicals["Xe"],0),(label+" declared Xe",v["materials_by_mass_kg"].get("Xe",0),0),
                    (label+" fill kg",v["propellant_kg"],fill_kg),(label+" local Mg fill kg",domestic,fill_kg if label=="localized" else 0)])
        mass=cases["nominal"]["maneuver_mass_kg"]
        capacity=-ve*vector*math.log1p(-cfg["usable_propellant_fraction"]*fill_kg/mass)
        worst=max(cases[k]["residual_max_rolling20_m_s"] for k in ("one_pair_parked_and_trim","phase_90_deg","phase_180_deg"))
        budget=cfg["commissioning_m_s"]+cfg["retirement_m_s"]+cfg["station_impulse_margin"]*worst
        measured.extend([(label+" capacity m/s",available,capacity),(label+" allocated m/s",required,budget)])
        a.check(label+" Mg maneuver margin",capacity>=budget and force>=cases["one_pair_parked_and_trim"]["peak_residual_N"],
                "Compare usable propellant and electrical thrust with the owner's sparse-orbit contingency. Persistent shading is a separate stress case.",
                dict(fill_kg=fill_kg,mercury_sourced_fill_kg=domestic,available_m_s=capacity,required_m_s=budget,
                     peak_N=force,contingency_peak_N=cases["one_pair_parked_and_trim"]["peak_residual_N"]),
                "Reconcile the declared reserve and the worst supported service case.")
        for case,r in cases.items():
            # Vector momentum balance for specular reflection, absorption and asymmetric thermal emission.
            mu=math.sqrt(.5);rho=r["reflectance"];k=(2/3)*(.72-.10)/(.72+.10)
            live=p*r["vane_area_m2"]*r["live_area_fraction"]*r["solar_fraction"]
            normal=2*rho*mu-k*(1-rho)
            at45=live*mu*((1-rho)+normal*mu)
            high=live*((1-rho)+2*rho-k*(1-rho))
            measured.extend([(case+" inward N",r["negative_radial_increment_N"],at45),
                             (case+" outward N",r["positive_radial_increment_N"],high-at45),
                             (case+" lateral N",r["transverse_increment_N"],live*mu**2*normal)])
    at=ctrl["attitude"]
    attitude=[("COP moment",at["disturbance_torque_if_CoP_off_50mm_Nm"],p*g["area_m2"]*1.14*.05),
              ("tip pitch",at["differential_tip_torque_Nm"],2*p*9*.4*29.5),
              ("tip roll",at["roll_torque_from_transverse_tip_pair_Nm"],2*p*9*.25*9.8),
              ("gimbal Nm",at["gimbal_required_90deg_in_30s_Nm"],1.8*4*(math.pi/2)/30**2)]
    a.pairs("Industrial flight mass, xenon exclusion and Mg provenance",inv,"Extend chemistry from individual parts. The standard and localized feedstock have distinct sourcing assumptions.")
    a.pairs("Photon force envelope and electric impulse",measured,"Resolve nominal and extreme vane attitudes and apply the flight mass, usable fill and vector efficiency to the rocket equation.",atol=1e-12)
    a.pairs("Collector torque budget",attitude,"Take moments about the center of mass for the quoted center-of-pressure offset, tip arms and gimbal inertia.",atol=1e-12)
    torque=at["disturbance_torque_if_CoP_off_50mm_Nm"]
    a.check("Collector attitude authority",min(at["differential_tip_torque_Nm"],at["roll_torque_from_transverse_tip_pair_Nm"])>=torque and at["gimbal_assumed_max_torque_Nm"]>=at["gimbal_required_90deg_in_30s_Nm"],
            "Static available moment versus the 50 mm disturbance and the gimbal slew case. Simultaneous full translation and rotation is unverified.",
            dict(disturbance_Nm=torque,roll_Nm=at["roll_torque_from_transverse_tip_pair_Nm"],pitch_Nm=at["differential_tip_torque_Nm"]))


def freight(a):
    m,mer,port=map(a.read,(MOON,MERC,PORT))
    a.context("moon",MOON,PORT,"moon/params.yaml")
    cases=m["mass_driver"]["mature_service_scenarios"]
    cfg=next(v for v in a.read("moon/params.yaml").values() if isinstance(v,dict) and "reference_escape_speed_m_s" in v)
    v=cfg["reference_escape_speed_m_s"]
    pairs=[]
    for name,x in cases.items():
        tender=x["surface_tender_kg_yr"]
        kinetic=.5*1.15*tender*v**2/3.6e6
        bus=kinetic/.65
        pairs.extend([(name+" departure kWh",x["departure_kWh_yr"],bus),(name+" loss kWh",x["departure_conversion_loss_kWh_yr"],bus-kinetic),
                      (name+" net annual receipts",x["reference_received_kg_yr"],tender*cfg["freight_receipt_fraction"]),
                      (name+" rejected freight",x["unreceived_or_rejected_kg_yr"],tender-x["reference_received_kg_yr"])])
    a.pairs("Lunar departure energy, losses and delivered tonnes",pairs,"Compare annual gross kinetic work, 65% conversion and 90% receipt on the tendered cargo boundary.")
    big=cases["phase_3"];moon=port["moon"]
    a.pairs("Lunar terminal cross-check",[("energy MWh",moon["departure_bus_MWh_yr"],big["departure_kWh_yr"]/1000),
            ("depot receipts kg/yr",moon["received_reference_kg_yr"],big["reference_received_kg_yr"]),
            ("calendar kW",moon["calendar_bus_kW"],big["departure_kWh_yr"]/(YEAR/3600))],
            "Compare the freight terminal's independent release with the lunar operator's Phase 3.")
    a.context("mercury",MERC,PORT)
    r=mer["reference"];t=r["terminal"];md=port["mercury"]
    duty=r["selected_districts"]["regional"]["productive_equivalent_h_yr"]
    MWh=t["annual_cargo_kg"]*t["terminal_price_MJ_kg"]/3600
    heat=MWh/duty*r["reference_parameters"]["terminal_to_heat_fraction"]
    a.pairs("Mercury terminal bus and heat budget",[("annual MWh",t["annual_bus_MWh"],MWh),("calendar MW",t["mean_bus_MW"],MWh/(YEAR/3600)),
            ("active MW",t["operating_bus_MW"],MWh/duty),("active heat MW",t["operating_heat_MW"],heat),
            ("radiator m²",t["required_one_sided_port_m2"],heat*1e6/t["surface_heat_flux_W_m2"]),
            ("independent terminal cargo kg/yr",md["annual_gross_kg"],t["annual_cargo_kg"]),
            ("escape comparator MJ/kg",md["escape_kinetic_comparator_MJ_per_kg"],.5*4250**2/1e6)],
            "45 MJ/kg is a purchased service allowance. Compare its average power and heat using productive hours. The escape energy is a separate comparison.")
    for site in ("moon","mercury"):
        a.context(site,PORT,MOON if site=="moon" else MERC)
        a.row("KNOWN_LIMIT","Launcher hardware and shot cadence","Only a terminal service envelope was released. Track length, coil current/field/force, pulse power, per-shot heat and demonstrated shot cadence cannot be verified from the submitted hardware.",
              dict(installed_launcher_kg=port["launcher_installed_mass_kg"],qualified_received_kg_yr=moon["qualified_receipts_kg_yr"] if site=="moon" else 1000*md["qualified_surface_to_lane_t"]))


def first_crossing(rows, target, extend=False):
    for row in rows:
        if row["active_pairs"] >= target:
            return row["year"]
    if extend and len(rows) >= 2:
        last, previous = rows[-1], rows[-2]
        if last["active_pairs"] > previous["active_pairs"] > 0:
            growth = math.log(last["active_pairs"] / previous["active_pairs"])
            dt = last["year"] - previous["year"]
            return last["year"] + math.ceil(dt * math.log(target / last["active_pairs"]) / growth)
    return None


def growth(a):
    a.context("mercury",MERC,HISTORY,LOC,GEN)
    ref = a.read(MERC)["reference"]
    histories = a.read(HISTORY)["annual"]
    article = ref["article"]
    intercept = a.read(GEN)["P_sun_intercepted_W"]
    wet = a.read(LOC)["reference"]["mass_kg"]
    mm = C.mercury_mass.to("kg").m
    pairs = [("intercept per collector W",article["intercept_W"],intercept),
             ("local generator kg",article["industrial_generator_wet_kg"],wet)]
    for item in ref["milestones"]:
        n = math.ceil(L * item["fraction"] / intercept)
        label = str(item["fraction"])
        pairs.extend([(label+" generators",item["active_pairs_required"],n),
                      (label+" generator kg",item["generator_kg"],n*wet),
                      (label+" Mercury fraction",item["generator_fraction_Mercury"],n*wet/mm),
                      (label+" installed Mercury fraction",item["installed_pair_fraction_Mercury"],n*(wet+article["host_kg"])/mm)])
    a.pairs("Reference capture inventory and Mercury mass fractions",pairs,
            "Compute the number of illuminated pairs from target power and the collector's intercepted sunlight. Divide installed masses by Mercury's mass.",atol=1e-16)
    timers=[]; mistakes=[]; checked=0; samples=0; max_rel=0
    for source, cases in ref["growth"].items():
        for case, item in cases.items():
            name=source+"_"+case
            rows=histories[name]
            requested=item["requested_doubling_yr"]
            max_add=item["copy_only_max_fractional_new_capacity_per_year"]
            doubling=1/min(1/requested,math.log2(1+max_add))
            timers.append((name+" doubling yr",item["realized_early_doubling_yr"],doubling))
            ratio=rows[1]["districts"]/rows[0]["districts"]
            timers.append((name+" first two district inventories",ratio,2**(1/doubling)))
            for row in rows:
                expected=row["active_pairs"]*intercept
                for observed in [row["captured_power_W"],row["captured_fraction"]*L]:
                    max_rel=max(max_rel,abs(expected-observed)/max(1,abs(expected)))
                samples+=1
            for fraction, actual in item["dates"].items():
                predicted=first_crossing(rows,float(fraction)*L/intercept)
                checked+=1
                if predicted!=actual: mistakes.append((name,fraction,actual,predicted))
            timers.append((name+" peak fraction",item["peak_capture"],max(row["active_pairs"] for row in rows)*intercept/L))
    a.pairs("Factory doubling time and realized inventory growth",timers,
            "Limit the requested annual copy rate by plant capacity and compare the resulting doubling period with the first two annual district counts and the peak intercept fraction.",atol=1e-23)
    a.check("Every Mercury reference year and milestone",not mistakes and max_rel<1e-10,
            "Scan annual active inventories for the first crossing of each target. A missing crossing remains undated.",
            dict(histories=len(histories),annual_records=samples,milestones=checked,worst_relative_power_error=max_rel,mismatches=mistakes[:8]))
    densefiles=("architecture/out/dense_reference.json","architecture/out/dense_reference_current_cap.json")
    a.context("architecture",CAL,HISTORY,MERC,*densefiles)
    cal=a.read(CAL)
    feasible=[s for k,s in ref["growth"]["regional"].items() if k.endswith("_bounded") and
              min(s["contemporaneous_fleet_net_GWh_per_current_annual_start"],s["net_GWh_per_life_including_reinvestment"])>0]
    selected=min(feasible,key=lambda x:x["realized_early_doubling_yr"])["requested_doubling_yr"]
    prefix=f"regional_{selected}yr_"
    bounded=histories[prefix+"bounded"]
    by_year={r["year"]:r for r in bounded}
    span=math.sin(math.radians(8))
    residual=0; count_error=0
    for row in cal["annual"]:
        src=by_year.get(row["year"],{})
        count=src.get("active_pairs",0)
        predicted=-span*math.expm1(-count*intercept/L/span)
        residual=max(residual,abs(predicted-row["reference"]["first_sunlight_fraction_Lsun"]))
        count_error=max(count_error,abs(count-row["reference"]["live_elements"]))
    peak=max(bounded,key=lambda x:x["active_pairs"])
    a.check("Annual bounded architecture fleet and shading",selected==cal["selected_requested_doubling_yr"] and
            residual<1e-24 and count_error<1e-6 and cal["peak"]["year"]==peak["year"],
            "Select the fastest energy-positive regional case. Recompute occupied-band first sunlight for each year of the architecture calendar.",
            dict(years=len(cal["annual"]),doubling_yr=selected,peak_year=peak["year"],peak_pairs=peak["active_pairs"],
                 peak_compute_W=cal["peak"]["reference"]["compute_mean_W"],maximum_absolute_fraction_error=residual,maximum_pairs_error=count_error))
    fastest=min((h for k,h in histories.items() if k.startswith("regional_") and k.endswith("_unconstrained")),key=lambda h:h[-1]["year"])
    wrong=[]
    for label,file in zip(("v3_cap","contemporary_cap"),densefiles):
        target=a.read(file)["pairs"]
        for case,series,extend in [("bounded",bounded,False),("energy_positive_unconstrained",histories[prefix+"unconstrained"],True),
                                   ("fastest_energy_negative_unconstrained",fastest,True)]:
            exp=first_crossing(series,target,extend)
            got=cal["reference_end_state_dates"][label][case]["year"]
            if exp!=got:wrong.append((label,case,got,exp))
    a.check("Dense-fleet milestone dates",not wrong,"Check bounded first crossings and the published extrapolations from the final two uncapped inventory years for both cap geometries.",
            dict(dates=6,mismatches=wrong))


def engine(a):
    a.context("architecture",ENG,GEN,LOC,CAL,"../engine/alfven_antenna/out/results.json")
    e=a.read(ENG)
    r=e["v3_optional_research_link"]
    v=e["v2_withdrawn_planning_option"]
    efficiency=v["assumed_delivered_optical_to_bus"]
    heads=math.floor(r["generator_bus_W"]/r["source_DC_W"])
    generator=a.read(LOC)["reference"]["mass_kg"]
    published=e["antenna_article"]["consumer_port"]
    gross=a.read(GEN)["P_sun_intercepted_W"]
    target=2.1e23
    pairs=[]
    for option in v["options"]:
        eta=option["eta_electrical_to_basal"]
        label=str(eta)
        bus=target/eta; received=bus/efficiency
        pairs.extend([(label+" basal W",option["basal_W"],target),(label+" bus W",option["antenna_bus_W"],bus),
                      (label+" bus fraction Lsun",option["bus_fraction_Lsun"],bus/L),(label+" received W",option["incident_optical_W"],received),
                      (label+" receiver heat W",option["receiver_conversion_heat_W"],received-bus),
                      (label+" receiving area m²",option["illuminated_area_at_article_flux_m2"],received/published["incident_irradiance_W_m2"])])
        for case in option["cases"]:
            label2=label+" "+case["case"]
            n=math.ceil(received/(case["propagation_capture"]*r["aperture_exit_W"]))
            gens=(n+heads-1)//heads
            pairs.extend([(label2+" links",case["simultaneous_links"],n),(label2+" generators",case["dedicated_generators"],gens),
                          (label2+" head kg",case["head_mass_kg"],n*r["package_mass_kg"]),(label2+" generator kg",case["generator_mass_kg"],gens*generator),
                          (label2+" intercepted W",case["captured_sunlight_W"],gens*gross),(label2+" emitter input W",case["generator_bus_draw_W"],n*r["source_DC_W"])])
    a.pairs("Withdrawn v2 engine option, both couplings and all link cases",pairs,
            "Compute 2.1e23 W divided by basal coupling and receiver efficiency. Convert received light to lower bounds on simultaneous links, generator inventory, electrical work and illuminated area.")
    power=published["incident_W_per_article_on"]
    flux=published["incident_irradiance_W_m2"]
    dc=published["station_DC_W_per_article_on"]
    duty=published["one_pole_duty_ceiling"]
    single=r["aperture_exit_W"]*r["ideal_pupil_capture_upper"]
    n=math.ceil(power/single)
    gens=(n+heads-1)//heads
    solar=[L/(4*math.pi*(radius*C.R_sun.to("m").m)**2) for radius in (2,6,10)]
    pairs=[("receiver area m²",r["receiver_area_m2"],power/flux),("on irradiance W/m²",r["incident_beam_flux_W_m2"],power/r["receiver_area_m2"]),
           ("on incident W",r["required_incident_on_W"],power),("single head W",r["single_head_incident_ceiling_W"],single),
           ("per generator",r["heads_per_generator_electrical_ceiling"],heads),("head inventory",r["ideal_minimum_simultaneous_heads"],n),
           ("generator inventory",r["ideal_minimum_generators"],gens),("mean incident W",r["average_incident_W"],duty*power),
           ("annual incident kWh",r["annual_incident_kWh"],power*duty*YEAR/3.6e6),("annual bus kWh",r["annual_bus_kWh"],dc*duty*YEAR/3.6e6),
           ("on receiver heat W",r["receiver_conversion_heat_W"],power-dc),("v2 bare solar flux W/m² at 6 solar radii",v["receiver_flux_and_thermal"][0]["incident_W_m2"],solar[1])]
    pairs.extend((f"solar load at {radius} solar radii",observed,predicted) for radius,observed,predicted in zip((2,6,10),r["bare_solar_flux_at_2_6_10_Rsun_W_m2"],solar))
    a.pairs("v3 optional article link, receiver flux and heat",pairs,"Check the article power boundary, solar background, ideal link lower bound, and duty-weighted energy against the consumer port.")
    a.check("No commissioned engine link",r["operational_date"] is None and r["qualified_annual_kWh"]==r["firm_W"]==e["firm_propulsion_demand_W"]==0,
            "Inventory dates are conditional. The v3 remote research article has no commissioned source.",
            dict(firm_W=r["firm_W"],qualified_kWh=r["qualified_annual_kWh"],conditional_on_W=power,solar_6R_W_m2=solar[1],ideal_minimum_heads=n,ideal_minimum_generators=gens))


def qualified_values(node, archive, path=(), inside=False):
    """Return (field path, qualified value agrees with its independent baseline)."""
    if isinstance(node, dict):
        for key, value in node.items():
            location=path+(key,)
            if inside and key in ("accepted","earth_freighted_r2") and "qualified_today" in path and "sha256" in node and "archive" in node:
                archived_key={"accepted":"firm","earth_freighted_r2":"dated_energy_and_manifests"}[key]
                yield location, value==archive[archived_key]
                continue
            field=(key=="qualified" or key=="qualified_today" or key=="qualified_year" or key=="qualified_timeline" or
                   (key.startswith("qualified_") and key.endswith(("_W","_t","_kg","_kg_yr","_kWh","_t_yr","_m2"))))
            yield from qualified_values(value,archive,location,inside or field)
    elif isinstance(node,list):
        for i,value in enumerate(node):
            yield from qualified_values(value,archive,path+(str(i),),inside)
    elif inside:
        if path[-1]=="year" and path[-4:-2]==("qualified","annual"):
            return  # Observation epoch of the annual qualified series.
        if path[-1] in ("status","source","reason","generator_origin","archive","sha256","basis","boundary","interpretation"):
            return
        if node is None or isinstance(node,(float,int)):
            yield path,node is None or node==0
        elif isinstance(node,str) and any(s in path for s in ("qualified_year","qualified_timeline")):
            yield path,False


def columns(a):
    archivepath="mercury/out/mercury_r2.json"
    archive=a.read(archivepath)
    byfile={}; bad=[]; src=[]
    for file in sorted(a.root.glob("*/out/*.json")):
        if file.parents[1].name not in ("architecture","collector","moon","mercury","bom","massdriver","logistics","beaming"):continue
        rel=str(file.relative_to(a.root))
        # Read one publication at a time without evicting physics inputs from the audit cache.
        count=0
        for path,ok in qualified_values(json.loads(file.read_bytes()),archive):
            count+=1
            if not ok:bad.append(rel+"#/"+"/".join(path))
        if count: byfile[rel]=count;src.append(rel)
    a.context("cross-subsystem",archivepath,*src)
    a.check("Qualified outputs across publications",bool(byfile) and not bad,
            "Inspect every qualified output in the annual and summary ledgers. The Mercury historical campaign and accepted calendar must exactly match their frozen R2 records.",
            dict(publications=len(byfile),observations=sum(byfile.values()),checks_by_file=byfile,mismatches=len(bad),examples=bad[:5]),
            "Restore the qualified baseline or cite the acceptance record for new throughput, power, material or dates.")
    a.context("bom","bom/out/bom.csv",BOM)
    bad=[];records=Counter();cells=0;reference_positive=0
    with (a.root/"bom/out/bom.csv").open() as stream:
        reader=csv.DictReader(stream)
        fields=[key for key in reader.fieldnames if key.startswith("qualified_today_")]
        for i,row in enumerate(reader,2):
            records[row["row_kind"]]+=1
            reference_positive+=float(row["reference_total_mass_kg"] or 0)>0
            for key in fields:
                raw=row[key].strip()
                if raw:
                    value=json.loads(raw)
                    if any(not ok for _,ok in qualified_values(value,{},(key,),True)):
                        bad.append((i,key))
                cells+=1
    a.check("Qualified material, count and energy on every BOM CSV row",bool(reference_positive) and len(fields)==8 and not bad,
            "Read all eight qualified columns, including nested material and source-body quantities, on every CSV record. Check weighed, unpriced and zero-inventory records.",
            dict(rows=sum(records.values()),qualified_cells=cells,by_kind=dict(records),weighed_reference_rows=reference_positive,
                 mismatches=len(bad),examples=bad[:5]))
