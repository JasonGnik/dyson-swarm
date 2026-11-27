"""Mercury operating and inventory envelopes. Run from any directory."""
import csv
import hashlib
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE.parent
sys.path.insert(0, str(ROOT / "calcs"))
from swarm_common import C, Q_, load_params, save_json
from site_checks import assess

P = load_params(BASE / "params.yaml")
F, D = P["factory"], P["delivery"]
SECONDS = Q_(1, "year").to("s").magnitude
LS = C.L_sun.to("W").magnitude
MM = C.mercury_mass.to("kg").magnitude
grade, recovery = P["feed_mass_fractions"], P["recovery"]
with (BASE / "calcs/parts.csv").open() as stream:
    parts = list(csv.DictReader(stream))
def item_mass(row):
    return int(row["count"]) * float(row["each_kg"])
seed = sum(map(item_mass, parts))
factory_import = sum(item_mass(r)*float(r["import_share"]) for r in parts)/seed
assert abs(sum(grade.values())-1) < 1e-10


def siblings():
    files = [ROOT/"collector/out/element.json", ROOT/"moon/out/moon.json",
             *(sorted((ROOT/"logistics/out").glob("*.json")))]
    docs, stamps = {}, {}
    for path in files:
        if path.exists():
            raw = path.read_bytes()
            name = str(path.relative_to(ROOT))
            docs[name] = json.loads(raw)
            stamps[name] = hashlib.sha256(raw).hexdigest()
    return docs, stamps

def collector(docs):
    c = docs.get("collector/out/element.json")
    if c:
        mass, materials = c["mass_kg"], c["materials_by_mass_kg"]
        assert math.isclose(sum(materials.values()), mass, rel_tol=1e-6), "collector materials do not close"
        whole=defaultdict(float)
        bought={}
        for row in c.get("parts",[]):
            if row["name"] in P["buy_whole_flight_units"] and "composition" in row:
                bought[row["name"]]=row["mass_kg"]
                for k,v in row["composition"].items():
                    whole[k]+=v*row["mass_kg"]
        return dict(whole_import_by_material_kg=dict(whole),whole_import_by_flight_unit_kg=bought,source="collector/out/element.json", mass=mass, materials=materials,
                    gross=c["P_sun_intercepted_W"], dc=c["P_electric_W"],
                    beam=c["P_beamed_W"], life=c["lifetime_yr"], area=c["area_m2"],
                    ring=c["orbit_radius_AU"],pv_intercept_W=c.get("P_PV_intercepted_W"),
                    wet_with_growth_kg=c.get("wet_with_growth_kg"),revision=c.get("revision",c.get("status")))
    c = P["collector_proxy"]
    mass = c["installed_mass_kg"]
    gross = (C.L_sun*Q_(c["sun_facing_area_m2"], "m^2")/(4*math.pi*(C.AU*c["orbit_AU"])**2)).to("W").magnitude
    return dict(source="collector_proxy ASSUMPTION", mass=mass, gross=gross,
                dc=gross*c["bus_efficiency"], beam=None, life=c["life_yr"],
                area=c["sun_facing_area_m2"], ring=c["orbit_AU"],
                materials={k:v*mass for k,v in c["elemental_mass_fractions"].items()})

def transfer(c, docs):
    r1, r2 = C.AU*D["mercury_orbit_AU"], C.AU*c["ring"]
    v1, v2 = (C.GM_sun/r1)**0.5, (C.GM_sun/r2)**0.5
    dv = (abs(v1*((2*r2/(r1+r2))**0.5-1))+abs(v2*(1-(2*r1/(r1+r2))**0.5))).to("m/s").magnitude
    ve = D["tug_exhaust_m_s"]
    dry = 1 + D["tug_dry_per_installed_kg"] + D["packaging_Al_per_installed_kg"]
    prop = dry * math.expm1(dv*D["placement_dv_margin"]/ve)
    e = (Q_(ve,"m/s")**2*prop/(2*D["tug_efficiency"])).to("MJ/kg").magnitude
    t = dict(circular_reference_dv_m_s=dv, budget_dv_m_s=dv*D["placement_dv_margin"],
                propellant_kg_per_kg_kit=prop, surface_cargo_kg_per_kg_kit=dry+prop,
                sep_electric_MJ_per_kg_kit=e, ideal_escape_MJ_per_kg=(
                    Q_(D["escape_speed_m_s"],"m/s")**2/2).to("MJ/kg").magnitude,
                tug_mean_electric_W_per_kit=e*c["mass"]*1e6/(SECONDS*D["transit_yr"]),
                status="Circular coplanar transfer reference; eccentric release, inclination, capture and rendezvous unqualified.")

    ring = docs.get("logistics/out/logistics.json",{}).get("mercury_to_ring",{})
    t.update(tug_kg_per_kg=D["tug_dry_per_installed_kg"], packaging_kg_per_kg=D["packaging_Al_per_installed_kg"],
             local_O2_kg_per_kg=0, source="Mercury independent direct-escape screening assumption",
             transit_yr=D["transit_yr"], surface_service_MJ_kg=D["surface_service_MJ_kg"])
    if "ring_useful_t" in ring:
        m=ring["ring_useful_t"]
        tug=ring["tug_dry_t"]/m
        # Preserve the LOG initial parking orbit, inclination, packing ratio and orbital trim;
        # update heliocentric transfer and powered duration if COL changes mass, ring or DC.
        inc=math.radians(ring["plane_change_deg"])
        edel=(v1*v1+v2*v2-2*v1*v2*math.cos(math.pi*inc/2))**0.5
        dv=1000*(ring["park_escape_spiral_kms"]+ring["slot_trim_kms"])+edel.to("m/s").magnitude
        exhaust=ring["tug_total_kms"]*1000/math.log1p(ring["SEP_propellant_t"]/(m+ring["tug_dry_t"]))
        prop=(1+tug)*math.expm1(dv/exhaust)
        placed=1+tug+prop
        pack=placed*ring["packaging_t"]/ring["assembled_wet_t"]
        oxygen=(placed+pack)*ring["cold_gas_O2_t"]/(ring["assembled_wet_t"]+ring["packaging_t"])
        gross=placed+pack+oxygen
        sep=ring["SEP_electric_MWh"]*3.6/ring["SEP_propellant_t"]*prop
        power=(ring["SEP_electric_MWh"]*3.6e9/(ring["minimum_power_limited_years"]*SECONDS)
               if "tug_bus_count" in ring else c["dc"]*P["operations"]["transit_collector_output_share"]*P["operations"]["transit_thrust_duty"])
        time=max(D["transit_yr"],sep*1e6*c["mass"]/(power*SECONDS))
        if (math.isclose(c["mass"]/1000,m) and math.isclose(c["ring"],ring["orbit_AU"])
                and math.isclose(dv,ring["tug_total_kms"]*1000)):

            assert math.isclose(gross,ring["driver_gross_t"]/m,rel_tol=1e-8)
        t.update(source="LOG parking, tug, packaging and power interface; evaluated at live COL radius",
                 plane_change_deg=ring["plane_change_deg"],tug_PV_area_m2=ring.get("tug_bus_count",0)*1440,
                 independent_tug_power_in_log="tug_bus_count" in ring, effective_exhaust_m_s=exhaust,
                 peer_reference_kit_kg=m*1000,peer_reference_ring_AU=ring["orbit_AU"],
                 budget_dv_m_s=dv, tug_kg_per_kg=tug, packaging_kg_per_kg=pack,
                 propellant_kg_per_kg_kit=prop,local_O2_kg_per_kg=oxygen,
                 surface_cargo_kg_per_kg_kit=gross,sep_electric_MJ_per_kg_kit=sep,
                 surface_service_MJ_kg=ring["driver_electric_MWh"]*3.6/ring["driver_gross_t"],
                 transit_yr=time,tug_mean_electric_W_per_kit=power)
    else:
        t["transit_yr"]=max(t["transit_yr"],e*1e6*c["mass"]/(c["dc"]*P["operations"]["transit_collector_output_share"]*P["operations"]["transit_thrust_duty"]*SECONDS))
        t["tug_mean_electric_W_per_kit"]=e*1e6*c["mass"]/(t["transit_yr"]*SECONDS)
    vehicle=docs.get("logistics/out/vehicle_bom.json")
    if vehicle is None and (ROOT/"logistics/out/vehicle_bom.json").exists():
        vehicle=json.loads((ROOT/"logistics/out/vehicle_bom.json").read_bytes())
    bus_parts=[r for r in (vehicle or {}).get("parts",[]) if r["stage"]=="bus"]
    if bus_parts and "tug_bus_count" in ring:
        # Extend each seed bus by its second tank bank, regulators and mounting kit.
        weights=defaultdict(float)
        for r in bus_parts:
            weights[r["part"]]+=r["line_mass_kg"]
        weights["Xenon tank"]+=weights["Xenon tank"]
        weights["Gas distribution and filters"]+=weights["Gas distribution and filters"]
        weights["Central spine and load rings"]+=150
        total=sum(weights.values())
        local=defaultdict(float)
        purchased=0.
        for item,weight in weights.items():
            share,mix=P["tug_parts"].get(item,[1,"frame"])
            purchased+=weight/total*share
            for el,v in P["local_material_classes"][mix].items():
                local[el]+=weight/total*(1-share)*v
        assert math.isclose(purchased+sum(local.values()),1)
        t.update(tug_dry_import_fraction=purchased,tug_local_elements_per_kg_dry=dict(local))
    else:
        t.update(tug_dry_import_fraction=D["tug_import_fraction"],
                 tug_local_elements_per_kg_dry={"Al":1-D["tug_import_fraction"]})
    return t

def recipe(local, imported, forming, freight, service_energy=0, exported_oxygen=0):
    ore = max(local[k]/(grade[k]*recovery[k]) for k in local)
    limiting = max(local, key=lambda k:local[k]/(grade[k]*recovery[k]))
    # Free oxygen proxy from the fraction of Al and Si rendered to metal rather than used as glass.
    # Other oxides remain in mixed residue or hardware; verify redox by mineralogical assay.
    coproduct = {"O": 0.8*local.get("Al",0)*48/54+0.5*local.get("Si",0)*32/28.1,
                 "S": ore*grade["S"]*0.45, "Na": ore*grade["Na"]*0.20, "K": ore*grade["K"]*0.20}
    evolved=coproduct["O"]
    coproduct["O"]=max(0,evolved-exported_oxygen)
    extra_O=max(0,exported_oxygen-evolved)
    extracted = {k:local.get(k,0)+coproduct.get(k,0) for k in recovery}
    residue = {k:ore*v-extracted.get(k,0) for k,v in grade.items()}
    assert min(residue.values()) >= -1e-8
    for k,v in extracted.items():
        assert v <= ore*grade[k]*recovery[k]+1e-8
    ej = ore*F["electric_MJ_kg_ore"]+forming+sum(v*F["extract_and_purify_MJ_kg"][k] for k,v in extracted.items())
    assert math.isclose(sum(residue.values())+sum(extracted.values()), ore)
    ej+=extra_O*P["operations"]["extra_oxygen_MJ_per_kg"]
    wear=ore*P["operations"]["purchased_wear_kg_per_kg_feed"]
    return dict(local_kg=local, import_kg=imported, imported_wear_to_scrap_kg=wear, ore_kg=ore,
                limiting_element=limiting, additional_electrolytic_O2_kg=extra_O, recovered_kg=extracted, coproduct_kg=coproduct,
                mixed_residue_kg=residue, factory_electric_MJ=ej,
                freight_electric_MJ=freight*service_energy, freight_kg=freight)

def recipes(c, t, buy_ti=None):
    local_shop=defaultdict(float)
    for r in parts:
        mix=P["local_material_classes"][r["local_mix_class"]]
        assert math.isclose(sum(mix.values()),1)
        for k,v in mix.items():
            local_shop[k]+=item_mass(r)*(1-float(r["import_share"]))*v/seed
    assert math.isclose(sum(local_shop.values())+factory_import,1)
    shop = recipe(dict(local_shop),
                  {"precision_parts":factory_import}, F["factory_fabricate_MJ_kg"], 0)
    local, imported = defaultdict(float), defaultdict(float)
    for k,v in c["materials"].items():
        share = F["precision_import_fractions"].get(k,0) if k in recovery else 1
        bought=c.get("whole_import_by_material_kg",{}).get(k,0)
        assert 0 <= bought <= v+1e-8
        remainder=max(0,v-bought)
        if share < 1:
            local[k] += remainder/c["mass"]*(1-share)
        imported[k] += (bought+remainder*share)/c["mass"]
    local["Al"] += t["packaging_kg_per_kg"]
    for el,weight in t["tug_local_elements_per_kg_dry"].items():
        local[el]+=t["tug_kg_per_kg"]*weight
    local["O"] += t["local_O2_kg_per_kg"]
    if buy_ti is None:
        buy_ti=P["operations"]["buy_marginal_titanium"]
    if buy_ti and local["Ti"]>0:
        other_feed=max(v/(grade[k]*recovery[k]) for k,v in local.items() if k!="Ti")
        extra=max(0,local["Ti"]-other_feed*grade["Ti"]*recovery["Ti"])
        local["Ti"]-=extra
        imported["Ti"]+=extra
    imported["tug_hardware"] += t["tug_kg_per_kg"]*t["tug_dry_import_fraction"]
    imported["transfer_propellant"] += t["propellant_kg_per_kg_kit"]
    freight = t["surface_cargo_kg_per_kg_kit"]
    assert math.isclose(sum(local.values())+sum(imported.values()), freight)
    kit = recipe(dict(local), dict(imported), F["kit_fabricate_MJ_kg"]*(1+t["packaging_kg_per_kg"]+t["tug_kg_per_kg"]), freight, t["surface_service_MJ_kg"],t["local_O2_kg_per_kg"])
    # The accepted flight assembly includes its installed fluids. Exclude separately filled service propellants.
    kit["separate_service_fluids_kg"]=t["propellant_kg_per_kg_kit"]+t["local_O2_kg_per_kg"]
    kit["shop_film_m2_per_kg_kit"]=(c["area"]+t.get("tug_PV_area_m2",0))/c["mass"]
    return shop,kit

def face(item):
    r = next(r for r in parts if r["item"]==item)
    return int(r["count"])*float(r["length_m"])*float(r["width_m"])
def flux(T, sky, wall):
    return (F["radiator_emissivity"]*C.sigma_SB*(Q_(T,"K")**4 -
            (1-sky)*Q_(wall,"K")**4)).to("W/m^2").magnitude

def plant(case):
    avail = case["sun_availability"]
    peak = face("Articulated PV wing")*F["array_flux_limit_W_m2"]*F["array_efficiency"]*F["distribution_efficiency"]
    hot = face("Process radiator panels")*flux(F["process_loop_K"], F["sky_factor"], F["shield_effective_K"])
    cold = face("Clean-room radiator panels")*flux(F["cold_loop_K"], F["sky_factor"], F["shield_effective_K"])
    # Hotel power is average, charged to the cold loop. Shut process loads off during dark.
    cold_margin = (cold*avail - F["average_hotel_W"])/F["cold_heat_fraction"]
    hot_margin = hot*avail/F["process_heat_fraction"]
    proc = min(cold_margin,hot_margin,peak*avail-F["average_hotel_W"])
    assert proc > 0
    hours = min(F["proportional_hours_yr"]*case["production_factor"],avail*SECONDS/3600)
    return dict(peak_bus_W=peak, average_bus_W=peak*avail, hot_rejection_on_W=hot,
                cold_rejection_on_W=cold, available_process_W_avg=proc,
                effective_hours_yr=hours, mine_kg_yr=2*F["mine_kg_h_per_digger"]*hours,
                melt_feed_kg_yr=2*F["mre_feed_kg_h_per_vessel"]*hours,
                shop_kg_yr=F["accepted_shop_kg_h"]*hours,
                film_m2_yr=2*F["film_web_width_m"]*F["film_speed_m_per_min"]*60*hours*F["film_yield"]/F["film_passes"])

def accessible():
    r = Q_(F["cap_radius_m"],"m")
    def shell(depth,area):
        return (4*math.pi/3*area*(r**3-(r-Q_(depth,"m"))**3)*Q_(F["crust_density_kg_m3"],"kg/m^3")).to("kg").magnitude
    binding = (0.3*C.mercury_mass*Q_(D["escape_speed_m_s"],"m/s")**2).to("J").magnitude
    return dict(planning_accessible_ore_kg=shell(F["accessible_depth_m"], F["accessible_area_fraction"]),
                deep_sensitivity_ore_kg=shell(10000,0.25), uniform_sphere_disassembly_J=binding,
                uniform_sphere_specific_MJ_kg=binding/MM/1e6)
# Resources have one basis each: kg feed, kg dry hardware, m² of web, MJ bus, kg freight, kg imports.
labels = ["mine_feed_kg","melt_feed_kg","shop_dry_kg","film_m2","bus_MJ","surface_freight_kg","imports_kg"]
def vector(r, web):
    return np.array([r["ore_kg"],r["ore_kg"],sum(r["local_kg"].values())+sum(r["import_kg"].values())-r.get("separate_service_fluids_kg",0),
                     web,r["factory_electric_MJ"]+r["freight_electric_MJ"],r["freight_kg"],sum(r["import_kg"].values())+r["imported_wear_to_scrap_kg"]])
def allowance(resources,demand):
    needed = demand>0
    return max(0,float(min(resources[needed]/demand[needed])))
def simulate(c,shop,kit,case,*,steps=None, horizon=None,port=True,policy="match_imports"):
    st=steps or F["steps_per_yr"]
    years=horizon or F["horizon_yr"]
    pl=plant(case)
    sf=vector(shop,face("Articulated PV wing")/seed)
    sk=vector(kit,kit["shop_film_m2_per_kg_kit"])
    replica=sf.copy()
    civil=P["civil"]
    moved=(civil["local_thermal_store_kg_per_cell"]+civil["local_cut_and_fill_kg_per_cell"])/seed
    replica[0]+=moved
    replica[4]+=moved*civil["move_and_screen_MJ_kg"]+civil["local_thermal_store_kg_per_cell"]/seed*civil["storage_heat_capacity_J_kg_K"]*(civil["startup_K"]-civil["ground_K"])/1e6
    q=case["import_kg_yr"]
    cap=np.array([pl["mine_kg_yr"],pl["melt_feed_kg_yr"],pl["shop_kg_yr"],pl["film_m2_yr"],
                  pl["available_process_W_avg"]*SECONDS/1e6,D["service_kg_per_cell_yr"]*int(port),q])
    # Whole cells enter service after complete build + commissioning.
    # Retain capacity to replenish seed spares and operate a freight line.
    max_cells=max(1,min(int(F["developed_area_limit_m2"]/F["site_per_cell_m2"]),
                        int(q*F["max_import_share_for_steady_repairs"]/(sf[-1]*F["reserve_for_repair_per_yr"]*seed))))
    if q and port and policy=="match_imports":
        local_cap=cap.copy()
        local_cap[-1]=math.inf
        seed_upkeep=F["reserve_for_repair_per_yr"]*seed
        export_kg=allowance(local_cap-seed_upkeep*sf,sk)
        imports_at_capacity=export_kg*sk[-1]+seed_upkeep*sf[-1]
        max_cells=min(max_cells,max(2,math.ceil(q/imports_at_capacity)))
    if policy=="hold_one":
        max_cells=1
    cells=1
    ground_wip=kit_wip=0.
    arrivals=defaultdict(int)
    transit=defaultdict(int)
    retire=defaultdict(int)
    active=produced=0
    first_copy=first_kit=first_light=None
    ceiling_ore=accessible()["planning_accessible_ore_kg"]
    ore_total=0.
    moved_total=(civil["local_thermal_store_kg_per_cell"]+civil["local_cut_and_fill_kg_per_cell"])
    repair_total=0.
    annual=defaultdict(float)
    history=defaultdict(list)
    recovered={k:[] for k in recovery}
    largest_excess=0.
    peak_heat_use=0.
    peak_power_use=0.
    peak_feed_use=0.
    peak_active=0
    def record(y):
        history["years_after_seed_arrival"].append(y)
        history["factory_mass_kg"].append(cells*seed)
        history["collector_elements_produced_per_year"].append(int(annual["built"]))
        history["active_elements"].append(active)
        history["captured_power_W"].append(active*c["gross"])
        history["captured_fraction_L_sun"].append(active*c["gross"]/LS)
        history["electric_power_W"].append(active*c["dc"])
        history["PV_intercepted_power_W"].append(active*(c.get("pv_intercept_W") or c["gross"]))
        history["outgoing_beam_W"].append(active*(c["beam"] or 0))
        for key in ["factory_parts_kg","repair_parts_kg","ore_kg","civil_mass_moved_kg","imported_wear_to_scrap_kg","mixed_residue_kg","imports_kg","surface_freight_kg","bus_MJ"]:
            history[key+"_during_year"].append(annual[key])
        for k in recovered:
            recovered[k].append(annual["recovered_"+k])
        annual.clear()
    record(0)
    for i in range(1,years*st+1):
        now=i/st
        active+=transit.pop(i,0)-retire.pop(i,0)
        peak_active=max(peak_active,active)
        if active and first_light is None:
            first_light=now
        if (i-1)/st >= F["commissioned_yr"]:
            budget=cap*cells/st
            budget[-1]=q/st
            budget[-2]=min(budget[-2],D["shared_port_limit_kg_yr"]/st)
            budget[0]=min(budget[0],max(0,ceiling_ore-ore_total-moved_total))
            upkeep=min(F["reserve_for_repair_per_yr"]*cells*seed/st,allowance(budget,sf))
            # Outage case: if no imports, idle completely. Normal runs must cover full upkeep.
            if q>0:
                assert math.isclose(upkeep,F["reserve_for_repair_per_yr"]*cells*seed/st,rel_tol=1e-7)
            left=np.maximum(0,budget-upkeep*sf)
            room=max(0,(max_cells-cells-sum(arrivals.values()))*seed-ground_wip)
            logistic=max(0,1-(cells-1)/max(1,max_cells))
            new=min(room,allowance(left,replica)*case["replication_share"]*logistic)
            left=np.maximum(0,left-new*replica)
            kg_kit=allowance(left,sk)
            spent=upkeep*sf+new*replica+kg_kit*sk
            largest_excess=max(largest_excess,float(max((spent-budget)/np.maximum(budget,1))))
            assert np.all(spent <= budget*(1+1e-10)+1e-7)
            process_W=spent[4]*1e6*st/(SECONDS*cells)
            equivalent_on_W=process_W/case["sun_availability"]
            hot=equivalent_on_W*F["process_heat_fraction"]/pl["hot_rejection_on_W"]
            cold=(process_W*F["cold_heat_fraction"]+F["average_hotel_W"])/(case["sun_availability"]*pl["cold_rejection_on_W"])
            peak_heat_use=max(peak_heat_use,hot,cold)
            peak_power_use=max(peak_power_use,(process_W+F["average_hotel_W"])/pl["average_bus_W"])
            peak_feed_use=max(peak_feed_use,spent[1]*st/(cells*pl["melt_feed_kg_yr"]))
            assert max(peak_heat_use,peak_power_use,peak_feed_use)<=1+1e-8
            ground_wip+=new
            n=int(ground_wip/seed)
            if n:
                ground_wip-=n*seed
                arrivals[i+math.ceil(F["commission_copy_delay_yr"]*st)]+=n
            kit_wip+=kg_kit
            n=int(kit_wip/c["mass"])
            if n:
                kit_wip-=n*c["mass"]
                previous=math.floor(produced*D["landed_fraction"]+0.5)
                produced+=n
                accepted=math.floor(produced*D["landed_fraction"]+0.5)-previous
                delivery=i+math.ceil(c["transfer_time_yr"]*st)
                transit[delivery]+=accepted
                retire[delivery+math.floor(c["life"]*st)]+=accepted
                first_kit=first_kit or now
            annual["built"]+=n
            for key,amount in dict(factory_parts_kg=new,repair_parts_kg=upkeep,ore_kg=spent[1],civil_mass_moved_kg=moved*new,
                                   imported_wear_to_scrap_kg=(upkeep+new)*shop["imported_wear_to_scrap_kg"]+kg_kit*kit["imported_wear_to_scrap_kg"],
                                   imports_kg=spent[-1],surface_freight_kg=spent[-2],bus_MJ=spent[4]).items():
                annual[key]+=amount
            for k in recovered:
                annual["recovered_"+k]+=(upkeep+new)*shop["recovered_kg"][k]+kg_kit*kit["recovered_kg"][k]
            annual["mixed_residue_kg"]+=(upkeep+new)*sum(shop["mixed_residue_kg"].values())+kg_kit*sum(kit["mixed_residue_kg"].values())
            ore_total+=spent[1]
            moved_total+=moved*new
            repair_total+=upkeep
        cells+=arrivals.pop(i,0)
        if cells>=2 and first_copy is None:
            first_copy=now
        assert active>=0 and cells<=max_cells
        if i%st==0:
            record(i//st)
    # Continuous upper bound valid for *every* annual import window in a constant-cap scenario;
    # add two complete kits of slack for WIP and integer arrival timing.
    imp_kit=sk[-1]*c["mass"]
    bound=(case["import_kg_yr"]*c["life"]/imp_kit+2)*c["gross"]/LS if port and q else 0
    uncapped=cap.copy()
    uncapped[-1]=math.inf
    initial=allowance(uncapped-F["reserve_for_repair_per_yr"]*seed*sf,replica)*case["replication_share"]
    noimport=uncapped-F["reserve_for_repair_per_yr"]*seed*sf-initial*replica
    q0=allowance(noimport,sk)*D["landed_fraction"]/c["mass"]
    extrapolation={}
    for target in P["targets"]:
        # Counterfactual continuous output q0 exp(gt), deterministic retirement after life.
        n=target*LS/c["gross"]
        doubling=first_copy-F["commissioned_yr"] if first_copy else None
        if not q0 or not doubling:
            extrapolation[str(target)]=None
            continue
        g=math.log(2)/doubling
        time=math.log1p(n*g/q0)/g
        if time>c["life"]:
            time=math.log(n*g/(q0*(-math.expm1(-g*c["life"]))))/g
        extrapolation[str(target)]=F["commissioned_yr"]+c["transfer_time_yr"]+time
    summary=dict(plant=pl,counterfactual_unlimited_imports_sites_and_ore_milestone_yr=extrapolation,
                 assumed_initial_accepted_kit_output_for_counterfactual_per_yr=q0,installed_cell_cap=max_cells,first_copy_service_year=first_copy,
                 first_seed_doubling_after_commission_yr=None if first_copy is None else first_copy-F["commissioned_yr"],
                 unconstrained_first_copy_build_plus_acceptance_yr=seed/initial+F["commission_copy_delay_yr"] if initial else None,
                 first_complete_kit_year=first_kit,first_capture_year=first_light,peak_capture_fraction=peak_active*c["gross"]/LS,
                 import_lifetime_upper_bound_fraction=bound, max_resource_relative_excess=largest_excess,
                 peak_loop_capacity_fraction=peak_heat_use,peak_bus_capacity_fraction=peak_power_use,peak_refinery_feed_capacity_fraction=peak_feed_use,total_ore_kg=ore_total, total_civil_mass_moved_including_seed_kg=moved_total, total_repair_kg=repair_total,
                 milestone_years_after_landing={str(f):next((y for y,v in zip(history["years_after_seed_arrival"],history["captured_fraction_L_sun"]) if v>=f),None) for f in P["targets"]})
    assert max(history["captured_fraction_L_sun"])<=bound*(1+1e-8)
    return dict(summary=summary,annual=dict(history),recovered_by_element_kg_during_year=recovered)

def budgets(c, kit, t):
    acc=accessible()
    out=[]
    for f in P["targets"]:
        n=math.ceil(f*LS/c["gross"])
        m=n*c["mass"]
        built=m/D["landed_fraction"]
        ore=kit["ore_kg"]*built
        out.append(dict(capture_fraction=f,incident_W=f*LS,ideal_nonoverlap_kit_count=n,
            installed_mass_kg=m,installed_fraction_mercury=m/MM,first_fill_surface_ore_kg=ore,
            first_fill_surface_ore_fraction_mercury=ore/MM,ore_over_planning_accessible=ore/acc["planning_accessible_ore_kg"],
            imported_first_fill_kg=(sum(kit["import_kg"].values())+kit["imported_wear_to_scrap_kg"])*built,first_fill_mixed_residue_kg=sum(kit["mixed_residue_kg"].values())*built,
            accessible_mass_sufficient=ore<=acc["planning_accessible_ore_kg"], replacement_kits_per_yr=n/c["life"]/D["landed_fraction"],
            first_fill_factory_and_freight_bus_J=built*(kit["factory_electric_MJ"]+kit["freight_electric_MJ"])*1e6,
            first_fill_in_space_sep_J=built*t["sep_electric_MJ_per_kg_kit"]*1e6,
            random_layer_mass_multiplier=-math.log1p(-f)/f if f<1 else None,
            annual_replacement_import_floor_kg=built/c["life"]*(sum(kit["import_kg"].values())+kit["imported_wear_to_scrap_kg"])))
    return out

def main():
    docs,stamps=siblings()
    c=collector(docs)
    t=transfer(c,docs)
    c["transfer_time_yr"]=t["transit_yr"]+P["operations"]["ring_checkout_yr"]
    shop,kit=recipes(c,t)
    results={k:simulate(c,shop,kit,v) for k,v in P["cases"].items()}
    growth_policies={}
    for name,mode in [("single_seed","hold_one"),("build_to_maintenance_cap","maintenance"),("match_imports_and_demonstrate_one_copy","match_imports")]:
        r=simulate(c,shop,kit,P["cases"]["central"],policy=mode)
        growth_policies[name]=dict(cell_limit=r["summary"]["installed_cell_cap"],first_capture_year=r["summary"]["first_capture_year"],
            complete_kits_in_300_yr=sum(r["annual"]["collector_elements_produced_per_year"]),peak_fraction=r["summary"]["peak_capture_fraction"])
    alternative=recipes(c,t,buy_ti=False)[1]
    coarse=results["central"]
    fine=simulate(c,shop,kit,P["cases"]["central"],steps=24)
    dry=simulate(c,shop,kit,{**P["cases"]["central"],"import_kg_yr":0},horizon=12,port=False)
    assert dry["summary"]["peak_capture_fraction"]==0
    for r in results.values():
        a=r["annual"]
        for j,x in enumerate(a["ore_kg_during_year"]):
            assert math.isclose(x, a["mixed_residue_kg_during_year"][j]+sum(v[j] for v in r["recovered_by_element_kg_during_year"].values()),rel_tol=1e-10,abs_tol=1e-6)
    per_kit=(kit["factory_electric_MJ"]+kit["freight_electric_MJ"]+t["sep_electric_MJ_per_kg_kit"])*c["mass"]*1e6
    checks=dict(annual_feed_and_element_balance=True,monthly_capacity_balance=True,zero_import_and_export_case_capture_W=0,
        half_step_first_copy_yr=fine["summary"]["first_copy_service_year"],
        half_step_peak_fraction=fine["summary"]["peak_capture_fraction"],
        hot_ground_view_net_flux_W_m2=flux(F["process_loop_K"],0.5,700),
        battery_survival_h=sum(item_mass(r) for r in parts if r["item"]=="Survival battery drawer")*F["battery_usable_Wh_per_kg"]/F["survival_W"])
    moon=docs.get("moon/out/moon.json",{})
    log=docs.get("logistics/out/logistics.json",{})
    phases=[{k:row[k] for k in ["phase","years_half_open","landed_Mercury_seed_this_phase_t",
             "landed_Mercury_support_this_phase_t","conditional_ring_attempts","conditional_ring_kits",
             "conditional_active_elements_at_phase_end"] if k in row} for row in log.get("phases",[])]
    campaign=dict(moon_qualified_freight_kg_yr=moon.get("mass_driver",{}).get("qualified_throughput_kg_yr"),
                  moon_conditional_freight_capacity_kg_yr=moon.get("mass_driver",{}).get("conditional_capacity_kg_yr"),
                  logistics_seed_t=log.get("mercury_seed_t"),phases=phases,
                  logistics_qualified_mercury_to_ring_t=log.get("gates",{}).get("qualified_mercury_surface_to_ring_t"))
    c["life_basis"]="commissioned life after transit; qualify stowed life during transfer on independent tug"
    life_trade=[]
    for factor in [1,1.5,2]:
        transit=t["transit_yr"]/factor
        life=max(0,c["life"]-transit-P["operations"]["ring_checkout_yr"])
        life_trade.append(dict(in_space_power_factor=factor,transfer_min_yr=transit,
                               remaining_ring_years_if_five_years_total=life,
                               minimum_travelling_collector_life_for_full_service_yr=c["life"]+transit+P["operations"]["ring_checkout_yr"]))
    strict_life=life_trade[0]["remaining_ring_years_if_five_years_total"]
    strict=simulate({**c,"life":strict_life},shop,kit,P["cases"]["central"]) if strict_life>=1/F["steps_per_yr"] else None
    strict_power=(strict["annual"]["captured_power_W"] if strict else [0]*len(coarse["annual"]["years_after_seed_arrival"]))
    site=assess(P)
    assert site["doubled_leak_K_after_112d"] >= site["minimum_unpowered_vault_K"]
    assert site["perihelion_normal_panel_open_K"] > site["sun_limited_panel_open_K"]
    assert checks["hot_ground_view_net_flux_W_m2"]<0
    assert abs(checks["half_step_first_copy_yr"]-coarse["summary"]["first_copy_service_year"])<1/F["steps_per_yr"]+1e-7
    al=kit["local_kg"]["Al"]
    composition_trade=[]
    for al_grade,al_recovery in [(.04,.5),(.06,.65),(.08,.75)]:
        other=max(v/(grade[el]*recovery[el]) for el,v in kit["local_kg"].items() if el!="Al")
        composition_trade.append(dict(Al_mass_grade=al_grade,Al_recovery=al_recovery,
                  fixed_recipe_common_feed_kg_per_kit=max(al/(al_grade*al_recovery),other)*c["mass"]))
    campaign.update(seed_arrival_years=log.get("seed_arrival_years",[]),
                    ring_arrivals_by_year=log.get("mercury_to_ring",{}).get("arrivals_by_year",{}),
                    dated_support_arrival_years=log.get("support_arrival_years",[]))
    result=dict(array_index="End of Julian year since full seed arrival; annual flows in preceding year. Index zero has no production.",
                scenarios_unqualified="All operating scenarios require an unqualified port and future import contract. Central total-life-debited series is separate.",
                annual_element_columns="scenarios[case].recovered_by_element_kg_during_year = chemical elements; collector_elements_produced_per_year = whole spacecraft.",
                Al_assay_trade=composition_trade,replication_policy_trade=growth_policies,site_stresses=site,status="Conditional engineering study; no qualified Mercury freight or self-copy service",
        schema_version=3,central_total_life_debited_capture_W=strict_power,peer_campaign=campaign,transfer_life_trade=life_trade,peer_input_sha256=stamps,collector=c,seed_mass_kg=seed,
        local_replica_mass_closure=1-factory_import,recurring_import_fraction=factory_import,
        plant_recipe_per_kg=shop,collector_and_transfer_recipe_per_kg_installed_before_losses=kit,
        titanium_trade=dict(mine_excess_ore_kg_per_kit=alternative["ore_kg"]*c["mass"],
                            buy_marginal_ore_kg_per_kit=kit["ore_kg"]*c["mass"],
                            added_Ti_import_kg_per_kit=(kit["import_kg"].get("Ti",0)-alternative["import_kg"].get("Ti",0))*c["mass"]),
        transfer=t,material_inventory=accessible(),targets=budgets(c,kit,t),scenarios=results,
        early_doubling_time_yr={k:r["summary"]["first_seed_doubling_after_commission_yr"] for k,r in results.items()},
        collector_electric_energy_payback_days=per_kit/(D["landed_fraction"]*c["dc"]*86400),
        factory_embodied_bus_payback_days=shop["factory_electric_MJ"]*seed*1e6/(coarse["summary"]["plant"]["average_bus_W"]*86400),
        captured_power_definition="Active gross isolated-element solar intercept at ring, no overlap at modeled small fleet; DC and emitted beam are separate. Year 0 is seed arrival.",
        qualified_mercury_to_ring_service_kg_yr=0,checks=checks,
        **{k:coarse["annual"][k] for k in ["years_after_seed_arrival","factory_mass_kg","collector_elements_produced_per_year","captured_power_W","captured_fraction_L_sun"]})
    tmp=BASE/"out/mercury.next"
    save_json(tmp,result)
    tmp.replace(BASE/"out/mercury.json")
    print(json.dumps({k:v["summary"] for k,v in results.items()},indent=2))
if __name__=="__main__":
    from round3 import run
    run()
