"""Finite Starship launch and industrial material accounts. Use the design venv."""
import json
import math
from datetime import date
from pathlib import Path

import pint
import yaml

ROOT = Path(__file__).resolve().parents[1]
SWARM = ROOT.parent
PARAM = yaml.safe_load((ROOT / "params.yaml").read_text())
U = pint.UnitRegistry()


def load(path):
    return json.loads((SWARM / path).read_text())


MOON = load("moon/out/industrial.json")
MERC = load("mercury/out/mercury.json")["reference"]
LANDER = load("logistics/out/vehicle_bom.json")["parking_lander"]
WINDOWS = load("logistics/out/mission_windows.json")["solved_arrivals"] + load("spacex_baseline/out/early_windows.json")
CAMPUS = MOON["phases"]["phase_2"]["reference_design"]
MACHINE = MERC["selected_districts"]["regional"]
SERVICE = MERC["customer_energy"]["regional"]
AGES = SERVICE["manifest_by_service_age"]
DEMO = load("logistics/out/logistics.json")["near_Earth"]
START = 2026


def fleet(p, year):
    t = START + (year - START) / p["cadence_time_stretch"]
    knots = p["fleet_knots"]
    for left, right in zip(knots, list(knots)[1:]):
        if t <= right:
            return round(knots[left] * (knots[right] / knots[left]) ** ((t - left) / (right - left)))
    return list(knots.values())[-1]


def leo(p, year):
    if year < START + p["cadence_time_stretch"]:
        return 52  # rounded flight-load estimate, only for early ramp
    return p["leo_t"] if year >= p["v4_year"] else min(p["leo_t"], 100)


def init(p):
    rows = {}
    for year in range(START, p["end_year"] + 1):
        n = fleet(p, year)
        row = dict(year=year, fleet_flights_yr=n, leo_capacity_t_flight=leo(p, year))
        for body in ["moon", "mercury"]:
            row[body + "_slots"] = min(math.floor(n * p[body + "_share"]), p[body + "_slots_max_yr"])
        for field in ["moon_depots", "moon_tankers", "moon_receivers", "moon_earth_landed_t", "moon_campuses",
                      "moon_installed_t", "moon_import_stock_t", "moon_consumed_support_t", "moon_robots_h",
                      "mercury_freighters", "mercury_fluid_deliveries", "mercury_earth_landed_t",
                      "mercury_regional_received_t", "mercury_local_new_plant_t", "mercury_installed_t",
                      "pair_dispatch", "live_pairs", "first_light_fraction", "pair_service_port_reserved_t",
                      "surface_process_reserved_GWh", "earth_launch_cost_proxy_USD"]:
            row[field] = 0
        rows[year] = row
    return rows


def lunar_manifest(p, net, payload, slots):
    ratio = math.exp(p["moon_delta_v_km_s"] / (.00980665 * p["moon_isp_s"]))
    loaded = (p["moon_receiver_dry_t"] + net) * (ratio - 1) / (.99 - .002 * ratio)
    dt = 365.25 / slots
    retain = (1 - p["moon_storage_loss_per_day"]) ** dt
    offload = p["moon_tanker_fraction_of_LEO"] * payload * .97
    stored = 0.
    for n in range(1, slots + 1):
        stored = min(p["depot_capacity_t"], stored * retain + offload)
        if stored * retain * p["moon_line_efficiency"] >= loaded:
            return n, loaded
    return None


def moon(p, rows, marks):
    records, campuses = [], 0
    inventory = glass = progress = 0.
    campus_mass = 880.1
    glass_recipe = MOON["copy_required_stock_kg"]["glass_ceramic"] / 1000
    glass_parts = MOON["copy_finished_local_kg"]["glass_ceramic"] / 1000
    imported = campus_mass if p["import_lunar_glass"] else campus_mass - glass_parts
    support = (CAMPUS["annual_wear_and_capital_replacement_import_allowance_kg"] +
               sum(CAMPUS["imported_process_makeup_kg_yr"].values())) / 1000
    first_received = None
    for y, row in rows.items():
        if y < p["lunar_access_year"] or campuses == 10:
            continue
        pilot = marks["moon_pilot"] is not None
        need = (p["moon_pilot_support_t_yr"] if pilot else 0) + campuses * support
        wanted = (campus_mass if campuses == 0 else 0) + (10 - max(1, campuses)) * imported
        available = row["moon_slots"]
        while available >= 3:
            # Keep at most one year's support and remaining construction sets in stores.
            amount = min(p["lunar_cargo_t"], p["moon_cargo_limit_t"], row["leo_capacity_t_flight"], max(0., wanted + need - inventory)) if pilot else 28.
            if amount < 1e-6:
                break
            item = lunar_manifest(p, amount, row["leo_capacity_t_flight"], row["moon_slots"])
            if (item is None or item[0] + 2 > available) and pilot:
                # Try lighter whole-tonne lots against the remaining flight slots.
                for smaller in range(math.ceil(amount) - 1, 0, -1):
                    trial = lunar_manifest(p, smaller, row["leo_capacity_t_flight"], row["moon_slots"])
                    if trial and trial[0] + 2 <= available:
                        amount, item = float(smaller), trial
                        break
            if item is None or item[0] + 2 > available:
                break
            n, fill = item
            available -= n + 2
            row["moon_tankers"] += n
            row["moon_receivers"] += 1
            row["moon_depots"] += 1
            row["moon_earth_landed_t"] += amount
            records.append(dict(year=y, net_t=amount, tankers=n, cargo=1, depot=1, loaded_t=fill))
            if not pilot:
                marks["moon_pilot"] = y
                # Pilot checkout and site survey precede the next year's flights.
                break
            inventory += amount
        if pilot:
            active = min(campuses, math.floor((inventory - p["moon_pilot_support_t_yr"] + 1e-8) / support))
            active = max(0, active)
            used = min(inventory, p["moon_pilot_support_t_yr"]) + active * support
            inventory -= used
            row["moon_consumed_support_t"] = used
            if campuses == 0:
                if first_received is not None and y > first_received:
                    campuses = 1
                    marks["moon_campus"] = y
                elif first_received is None and inventory >= campus_mass - 1e-7:
                    inventory -= campus_mass
                    first_received = y
            else:
                glass += active * MOON["available_annual_construction_stock_after_orders_kg"]["glass_ceramic"] / 1000 * p["moon_earned_local_fraction"]
                # No labor bank before material kits. Only completed jobs unlock more parents.
                glass_sets = 10 if p["import_lunar_glass"] else int((glass + 1e-8) / glass_recipe)
                jobs = min(10 - campuses, glass_sets, int((inventory + 1e-8) / imported))
                hours = min(active * 3000, max(0, jobs * 18000 - progress))
                progress += hours
                row["moon_robots_h"] = hours
                copies = int(progress // 18000)
                progress -= copies * 18000
                inventory -= copies * imported
                if not p["import_lunar_glass"]:
                    glass -= copies * glass_recipe
                campuses += copies
                if campuses == 10:
                    marks["moon_plant"] = y
        row["moon_campuses"] = campuses
        row["moon_installed_t"] = (26.377 if marks["moon_pilot"] else 0) + campuses * campus_mass
        row["moon_import_stock_t"] = inventory
    return records


def manifest(window, p, capacity):
    stages = [LANDER, *window["stages_from_payload"]]
    pods = sum(s["tank_pairs"] for s in stages)
    hydro = sum(s["tank_pairs"] for s in stages if s["kind"] == "hydrolox")
    fluids = sum(s["prop_t"] for s in stages)
    station = 8 + .055 * hydro
    dry = 21.7 + sum(s["stage_dry_t"] for s in stages) + station
    assert math.isclose(dry + fluids - station, window["initial_LEO_t"], rel_tol=1e-9)
    dry_flights = max(math.ceil(pods / p["mercury_pods_per_flight"]), math.ceil(dry / capacity))
    offload = .985 * p["mercury_fluid_fraction_of_LEO"] * capacity
    fluid_flights = {kind:math.ceil(sum(s["prop_t"] for s in stages if s["kind"] == kind) / offload)
                     for kind in ("hydrolox", "storable")}
    wet_flights = sum(fluid_flights.values())
    return dict(freighters=dry_flights, fluid_by_kind=fluid_flights, fluid_deliveries=wet_flights, pod_pairs=pods, wet_stack_t=window["initial_LEO_t"],
                net_surface_t=10, manifest_to_LEO_t=dry + fluids / .985, cold_storage_kW=2 * hydro)


def fractional_year(iso):
    d = date.fromisoformat(iso)
    return d.year + (d - date(d.year, 1, 1)).days / (date(d.year + 1, 1, 1) - date(d.year, 1, 1)).days


def mercury_flights(p, rows, marks):
    slots = []
    for year in range(p["mercury_assembly_ready"], 2079):
        n = rows[year]["mercury_slots"]
        slots.extend(year + (i + .5) / n for i in range(n))
    records = []
    previous = 0
    # One independent stack per sampled departure. Prefer earliest checkout with sufficient bookings.
    for window in sorted((w for w in WINDOWS if w["site"]), key=lambda w: w["site"]["date"]):
        dep = fractional_year(window["departure"])
        eligible = [t for t in slots if max(previous, dep - p["mercury_assembly_max_years"]) <= t < dep - 4 / 365.25]
        if not eligible:
            continue
        m = manifest(window, p, leo(p, int(eligible[0])))
        count = m["freighters"] + m["fluid_deliveries"]
        if count > len(eligible) or (not records and count > p["mercury_first_flight_budget"]):
            continue
        bookings = eligible[-count:]
        for i,t in enumerate(bookings):
            rows[int(t)]["mercury_freighters" if i < m["freighters"] else "mercury_fluid_deliveries"] += 1
        previous = dep
        checkout = fractional_year(window["site"]["date"]) + 1 / 365.25 + p["mercury_transit_extra_yr"]
        arrival = int(checkout)
        rows[arrival]["mercury_earth_landed_t"] += 10
        m.update(route=window["route"], departure=window["departure"], nominal_landing=window["site"]["date"],
                 accepted_year=arrival, first_booking=bookings[0],
                 assembly_cold_energy_upper_MWh=m["cold_storage_kW"]*(dep-bookings[0])*365.25*24/1000, role="workshop" if not records else "seed packet",
                 billed_USD=sum(leo(p,int(t))*1000*p["full_load_USD_kg"] for t in bookings))
        records.append(m)
        if len(records) == 1:
            marks["mercury_workshop"] = arrival
        if len(records) == 11:
            marks["mercury_seed"] = arrival + 1
            break
    return records


def industry(p, rows, marks):
    target = 110000.  # regional district plus its port, tonnes
    share = (MACHINE["nonlocal_kg"] / 1000 + .30 * 10000) / target
    per_t = dict(energy=(MACHINE["factory_MJ_per_copy"] + 10000000 * 250) / target,
                 refinery=(MACHINE["ore_kg_per_copy"] + 80000000) / target,
                 mining=(MACHINE["ore_kg_per_copy"] + MACHINE["civil_movement_kg_per_copy"] + 80000000) / target,
                 shop=1000, web=MACHINE["surface_PV_m2"] / target)
    full = dict(energy=MACHINE["available_MJ_yr"] * p["mercury_power_factor"],
                mining=MACHINE["available_excavation_kg_yr"], refinery=MACHINE["available_refinery_kg_yr"],
                shop=MACHINE["available_dry_shop_kg_yr"], web=MACHINE["available_web_m2_yr"])
    # Charge a whole operating life of kits to every accepted pair. All four batches occupy the port.
    unit = dict(energy=sum(e["local_factory_and_terminal_MJ"] / e["acceptance"] for e in AGES),
                mining=sum(e["expected_feed_kg"] for e in AGES),
                refinery=sum(e["expected_refinery_feed_kg"] for e in AGES),
                shop=sum(e["expected_shop_kg"] for e in AGES),
                web=sum(e["expected_web_m2"] for e in AGES),
                port=sum(e["surface_departure_cargo_kg"] / e["acceptance"] for e in AGES) / 1000,
                chips=sum(e["compute_packages"] for e in AGES),
                supplier=sum(e["expected_nonlocal_kg"] for e in AGES) / 1000)
    assert sum(e["SEP_MJ"] / e["acceptance"] for e in AGES) <= SERVICE["cruise_available_MJ_per_new_accepted_start"]
    mass = 0.
    ore = 0.
    reserve = load("mercury/out/mercury_r2.json")["material_inventory"]["planning_accessible_ore_kg"]
    quota = p["mercury_regional_supplier_t_yr"]
    last_caps = {}
    for y, row in rows.items():
        if marks["mercury_seed"] is None or y < marks["mercury_seed"]:
            continue
        if y == marks["mercury_seed"]:
            mass = 100.
        elif marks["mercury_district"] is None or y <= marks["mercury_district"] + p["mercury_operating_years"]:
            before = mass
            # Seed workshops use the R2 qualification time; all later scale-up uses the slower industrial interval.
            early = mass < 200 - 1e-7
            local_import_fraction = .24774 if early else share
            goal = 200 if early else target
            interval = p["daughter_years"] if early else p["district_doubling_years"]
            capacities = {k:v * mass / target for k,v in full.items()}
            capacities["refinery"] = min(capacities["refinery"], reserve - ore)
            # O&M has first call; inability to operate freezes growth. Inactive plant is retained as hardware only.
            overhaul = mass * .015
            max_work = min(quota / local_import_fraction, *(capacities[k] / rate for k,rate in per_t.items()))
            repair = min(max_work, overhaul)
            growth = max(0, min(goal - mass, mass * math.expm1(math.log(2) / interval), max_work - repair))
            work = growth + repair
            row["mercury_local_new_plant_t"] = growth * (1 - local_import_fraction)
            row["mercury_regional_received_t"] = work * local_import_fraction
            row["surface_process_reserved_GWh"] = work * per_t["energy"] / 3.6e6
            ore += work * per_t["refinery"]
            mass += growth
            if early and mass >= 200 - 1e-7:
                marks["mercury_daughter"] = y
            if before < target - 1e-7 and mass >= target - 1e-7:
                marks["mercury_district"] = y
            if before >= target - 1e-7 and repair + 1e-8 >= overhaul:
                free = {k:max(0., capacities[k] - work * per_t[k]) for k in full}
                free.update(port=p["terminal_t_yr"], supplier=quota - row["mercury_regional_received_t"],
                            chips=max(0.,p["mercury_compute_packages_yr"] - 100000*work/target))
                last_caps = {k:free[k] / u for k,u in unit.items()}
                n = math.floor(min(last_caps.values()))
                row["pair_dispatch"] = n
                row["mercury_regional_received_t"] += n * unit["supplier"]
                row["pair_service_port_reserved_t"] = n * unit["port"]
                row["surface_process_reserved_GWh"] += n * unit["energy"] / 3.6e6
                ore += n * unit["refinery"]
            assert row["surface_process_reserved_GWh"] * 3.6e6 <= capacities["energy"] + .01
            assert row["mercury_regional_received_t"] <= quota + 1e-6
            assert ore <= reserve + 1.
        row["mercury_installed_t"] = mass
        lag = math.ceil(SERVICE["dispatch_to_load_yr"])
        row["live_pairs"] = sum(rows[t]["pair_dispatch"] for t in range(max(START, y-lag-19), y-lag+1))
        row["first_light_fraction"] = row["live_pairs"] * MERC["article"]["intercept_W"] / 3.828e26
        if row["live_pairs"] and marks["mercury_first_pair"] is None:
            marks["mercury_first_pair"] = y
    return dict(full_life_per_pair=unit, capacity_pairs_per_year=last_caps,
                mature_limiting_resource=min(last_caps, key=last_caps.get) if last_caps else None,
                ore_processed_kg=ore, ore_budget_kg=reserve)


def run(p, detail=False):
    rows = init(p)
    marks = dict.fromkeys(["moon_pilot","moon_campus","moon_plant","near_earth_demo","mercury_workshop",
                           "mercury_seed","mercury_daughter","mercury_district","mercury_first_pair"])
    landings = moon(p, rows, marks)
    flights = mercury_flights(p, rows, marks)
    works = industry(p, rows, marks)
    marks["near_earth_demo"] = p["earth_demo_ready"]
    demo_mass = next(s["packed_kg"] for s in DEMO["records"] if s["service_life_yr"] == 10)
    # One dedicated launch in its own slot. 625 m² sun-pointed PV in LEO during sunlight.
    demo_fraction = 625 * DEMO["lit_fraction"] / (4 * math.pi * 149597870700**2)
    for y,r in rows.items():
        r["demo_launch"] = int(y == marks["near_earth_demo"])
        assert not r["demo_launch"] or demo_mass <= 1000 * r["leo_capacity_t_flight"]
        r["earth_demo_live"] = int(0 <= y - marks["near_earth_demo"] < 10)
        r["earth_demo_first_light_fraction"] = r["earth_demo_live"] * demo_fraction
        r["swarm_total_first_light_fraction"] = r["earth_demo_first_light_fraction"] + r["first_light_fraction"]
        if marks["moon_plant"] and y > marks["moon_plant"]:
            r["moon_campuses"] = 10
            r["moon_installed_t"] = 8827.377
            r["moon_import_stock_t"] = None
        lunar = r["moon_tankers"] + r["moon_depots"] + r["moon_receivers"]
        merc = r["mercury_freighters"] + r["mercury_fluid_deliveries"]
        r["project_launches"] = lunar + merc + r["demo_launch"]
        assert lunar <= r["moon_slots"] and merc <= r["mercury_slots"]
        assert r["project_launches"] <= r["fleet_flights_yr"]
        r["earth_launch_cost_proxy_USD"] = r["project_launches"] * r["leo_capacity_t_flight"] * 1000 * p["full_load_USD_kg"]
    peak = max(rows.values(), key=lambda r:r["live_pairs"])
    totals = {k:sum(r[k] for r in rows.values()) for k in
              ["moon_tankers","moon_receivers","moon_depots","mercury_freighters","mercury_fluid_deliveries",
               "moon_earth_landed_t","mercury_earth_landed_t","mercury_regional_received_t","project_launches","earth_launch_cost_proxy_USD"]}
    result = dict(milestones=marks,first_workshop_launches=(flights[0]["freighters"] + flights[0]["fluid_deliveries"]) if flights else None,
                  peak_year=peak["year"] if peak["live_pairs"] else None,peak_live_pairs=peak["live_pairs"],
                  peak_fraction=peak["first_light_fraction"], totals=totals)
    if detail:
        moon_cost = sum((r["moon_depots"]+r["moon_tankers"]+r["moon_receivers"])*r["leo_capacity_t_flight"]*1000*p["full_load_USD_kg"] for r in rows.values())
        mercury_cost = sum(f["billed_USD"] for f in flights)
        result["transport_cost_proxies"] = dict(full_load_LEO_USD_kg=p["full_load_USD_kg"],
            moon_launch_only_USD_per_landed_kg=moon_cost / (1000*totals["moon_earth_landed_t"]),
            mercury_launch_only_USD_per_landed_kg=mercury_cost / (1000*totals["mercury_earth_landed_t"]),
            moon_advertised_freight_USD_per_kg=100000)
        result["same_2056_window"] = manifest(next(w for w in WINDOWS if w["departure"]=="2056-12-21"),p,leo(p,2056))
        result.update(annual=list(rows.values()), lunar_deliveries=landings, mercury_deliveries=flights, industry=works)
    return result


def main():
    output = {"as_of":PARAM["as_of"], "scope":"Conditional, finite industrial freight and 20 production cohorts at one capped Mercury district. Unfunded.",
              "old":{"moon_pilot":2033,"moon_plant":None,"moon_plant_t":8827.377,"workshop":2057,"workshop_launches":124,
                     "daughter":2078,"district":2150,"first_industrial_pair":2155},"cases":{}, "sensitivities":{}}
    for name, overrides in PARAM["cases"].items():
        p = {**PARAM, **overrides}
        result = run(p, True)
        output["cases"][name] = result
        variants = {"plateau_100_fleet_flights":{"fleet_knots":{2026:4,2027:10,2032:100}},
                    "triple_chip_quota":{"mercury_compute_packages_yr":3*p["mercury_compute_packages_yr"]},
                    "quarter_process_power":{"mercury_power_factor":.25},
                    "half_fleet_slots":{"moon_share":p["moon_share"]/2,"mercury_share":p["mercury_share"]/2},
                    "transfer_ready_5y_later":{"lunar_access_year":p["lunar_access_year"]+5,
                                                "mercury_assembly_ready":p["mercury_assembly_ready"]+5},
                    "half_tanker_offload":{"moon_tanker_fraction_of_LEO":p["moon_tanker_fraction_of_LEO"]/2,
                                           "mercury_fluid_fraction_of_LEO":p["mercury_fluid_fraction_of_LEO"]/2},
                    "half_lunar_usable_glass":{"moon_earned_local_fraction":.5},
                    "no_lunar_glass":{"moon_earned_local_fraction":0},
                    "import_finished_glass":{"moon_earned_local_fraction":0,"import_lunar_glass":True},
                    "first_workshop_max_200_flights":{"mercury_first_flight_budget":200},
                    "extra_transit_year":{"mercury_transit_extra_yr":1},
                    "double_industrial_doubling_time":{"district_doubling_years":2*p["district_doubling_years"]},
                    "tenth_chip_quota":{"mercury_compute_packages_yr":p["mercury_compute_packages_yr"]*.1},
                    "half_process_power":{"mercury_power_factor":.5},
                    "half_port":{"terminal_t_yr":p["terminal_t_yr"]/2},
                    "supplier_100t":{"mercury_regional_supplier_t_yr":100},
                    "no_supplier":{"mercury_regional_supplier_t_yr":0}}
        output["sensitivities"][name] = {label:run({**p,**change}) for label,change in variants.items()}
    check(output)
    (ROOT / "out/schedules.json").write_text(json.dumps(output, indent=1, allow_nan=False) + "\n")
    for name,result in output["cases"].items():
        print(name,result["milestones"],result["totals"],result["industry"]["capacity_pairs_per_year"])


def check(output):
    # Independent dimensional checks at publication boundaries.
    ratio = (6.30*U.km/U.s / (365*U.s*9.80665*U.m/U.s**2)).to("").magnitude
    pilot = 148 * (math.exp(ratio)-1) / (.99-.002*math.exp(ratio))
    old = load("logistics/out/logistics.json")
    assert abs(pilot - old["earth_to_moon"]["pilot"]["loaded_t"]) < 1e-7
    win = next(w for w in WINDOWS if w["departure"] == "2056-12-21")
    base = manifest(win,{**PARAM,"mercury_fluid_fraction_of_LEO":.875},80)
    assert (base["freighters"],base["fluid_deliveries"]) == (75,49)
    # Independently close every stage against its mixture, dry hardware and unusable propellant.
    for w in WINDOWS:
        downstream = LANDER["wet_stack_t"]
        for stage in w["stages_from_payload"]:
            assert math.isclose(downstream,stage["downstream_t"],rel_tol=1e-10)
            dry = stage["stage_dry_t"]
            fluid = stage["prop_t"]
            assert math.isclose(downstream + dry + fluid,stage["wet_stack_t"],rel_tol=1e-10)
            ratio = stage["wet_stack_t"] / (downstream + dry + stage["trapped_t"])
            isp = 445 if stage["kind"] == "hydrolox" else 320
            assert abs(.00980665 * isp * math.log(ratio) - stage["command_kms"]) < 1e-8
            downstream = stage["wet_stack_t"]
        assert math.isclose(downstream,w["initial_LEO_t"],rel_tol=1e-10)
    t = MERC["terminal"]
    power = (t["annual_cargo_kg"]*U.kg * 45*U.MJ/U.kg / U.year).to("MW").magnitude
    assert abs(power-t["mean_bus_MW"]) < .001
    assert math.isclose((t["annual_cargo_kg"]*U.kg *45*U.MJ/U.kg).to("MWh").magnitude,t["annual_bus_MWh"])
    assert t["required_one_sided_port_m2"] * t["surface_heat_flux_W_m2"] >= t["operating_heat_MW"] * 1e6 - .01
    for k, result in output["cases"].items():
        rows = result["annual"]
        for r in rows:
            assert r["pair_service_port_reserved_t"] <= PARAM["terminal_t_yr"]
            assert (r["moon_import_stock_t"] or 0) >= -1e-6
        totals = result["totals"]
        landed = result["milestones"]["moon_plant"]
        assert math.isclose(rows[landed-START]["moon_installed_t"]*1000, MOON["phases"]["phase_3"]["reference_design"]["surface_installed_hardware_kg"])
        net_construction = (28 + 880.1 + 9*(880.1 - MOON["copy_finished_local_kg"]["glass_ceramic"]/1000))
        assert math.isclose(net_construction + sum(r["moon_consumed_support_t"] for r in rows), totals["moon_earth_landed_t"])
        assert sum(f["freighters"] for f in result["mercury_deliveries"]) == totals["mercury_freighters"]
        assert sum(f["fluid_deliveries"] for f in result["mercury_deliveries"]) == totals["mercury_fluid_deliveries"]
        assert max(w["max_leg_residual_km"] for w in WINDOWS if "max_leg_residual_km" in w) < 2
        moon_year = MOON["nominal_year_per_campus"]
        assert max(a/b for a,b in zip(moon_year["thermal_peaks_kW"],CAMPUS["warm_and_cold_rejection_limit_kW"])) < 1
        assert abs(moon_year["bus_residual_kWh"]) < .001 and all(r["moon_robots_h"]*.54/18000 <= .60*r["moon_campuses"] + 1e-6 for r in rows)
        assert math.isclose(sum(x["net_t"] for x in result["lunar_deliveries"]), totals["moon_earth_landed_t"])
        assert sum(x["net_surface_t"] for x in result["mercury_deliveries"]) == totals["mercury_earth_landed_t"]
        assert sum(r["live_pairs"] for r in rows) == 20 * sum(r["pair_dispatch"] for r in rows)
        assert output["sensitivities"][k]["no_supplier"]["peak_live_pairs"] == 0
        assert output["sensitivities"][k]["no_lunar_glass"]["milestones"]["moon_plant"] is None
    output["checks"] = dict(status="PASS", lunar_fill_t=pilot, historical_workshop_freighters=75,historical_workshop_fluid_deliveries=49,
                            terminal_mean_MW=power, balances=["Earth flight slots and cost","Moon stock and receipt",
                            "Mercury receipt, imported fraction, overhaul, ore and energy","gross port and heat","20-year active cohorts",
                            "zero specialty and lunar ISRU stresses"])


if __name__ == "__main__":
    main()
