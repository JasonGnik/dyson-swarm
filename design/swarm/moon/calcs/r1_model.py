"""Lunar pilot balances. Run with the project interpreter; no external data fetch."""
import csv
import hashlib
import json
import math
import os
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE.parent / "calcs"))
from swarm_common import C, Q_, load_params, save_json

from field import evaluate
from dispatch import annual

P = load_params(BASE / "calcs/r1_params.yaml")
W, M, R, F, L = (P[k] for k in ("power", "mining", "processing", "fab", "logistics"))
YEAR = P["year_h"]
# Rounded engineering atomic weights and physical constants, SI.
AT = {"Si": 28.085, "Al": 26.982, "Fe": 55.845, "Ti": 47.867, "O": 15.999}
OXIDES = {"SiO2": ("Si", 1, 2), "Al2O3": ("Al", 2, 3), "FeO": ("Fe", 1, 1), "TiO2": ("Ti", 1, 2)}
SOLAR = (C.L_sun / (4 * math.pi * C.AU**2)).to("W/m^2").magnitude


def publish(filename, obj):
    raise RuntimeError("Historical replay only: use model.py for the current Moon release")
    temp = path.with_suffix(".partial")
    save_json(temp, obj)
    os.replace(temp, path)


def close(a, b):
    assert math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-8), (a, b)


def manifest():
    with (BASE / "calcs/r1_parts.tsv").open() as stream:
        parts = list(csv.DictReader(stream, delimiter="\t"))
    by_assembly, local = Counter(), Counter()
    for part in parts:
        part["kg_each"] = float(part["kg_each"])
        part["count"] = int(part["count"])
        part["kg_total"] = part["kg_each"] * part["count"]
        by_assembly[part["assembly"]] += part["kg_total"]
        local[part["local_copy"]] += part["kg_total"]
    close(sum(by_assembly.values()), P["seed_kg"])
    return {"parts": parts, "assembly_kg": dict(by_assembly), "copy_material_kg": dict(local),
            "seed_total_kg": sum(by_assembly.values())}


def flows(feed_factor=1, current_eff=None, fab_yield=None):
    """kg per active processing hour; outputs and rejects keep separate identities."""
    glass_in = R["glass_feed_kg_h"] * feed_factor
    cell_in = R["mre_feed_kg_h"] * feed_factor
    raw = (glass_in + cell_in) / M["sift_pass"]
    glass = glass_in * R["glass_cast_yield"]
    metal = {}
    oxygen = 0
    for oxide, (name, n, m) in OXIDES.items():
        reduced = cell_in * R["oxide_fraction"][oxide] * R["reduction_fraction"][oxide]
        metal[name] = reduced * n * AT[name] / (n * AT[name] + m * AT["O"])
        oxygen += reduced - metal[name]
    alloy = sum(metal.values())
    o2 = oxygen * R["oxygen_capture"]
    slag = cell_in - alloy - oxygen
    trial = alloy * F["research_alloy_fraction"]
    trial_si = metal["Si"] * F["research_alloy_fraction"] * F["silicon_trial_yield"]
    billets = (alloy - trial) * R["alloy_saleable_fraction"]
    a = F["attempted_area_m2_h"] * feed_factor
    y = F["yield_fraction"] if fab_yield is None else fab_yield
    si_layer = (Q_(F["silicon_density_kg_m3"], "kg/m^3") * Q_(F["silicon_thickness_um"], "um")).to("kg/m^2").magnitude
    si_input = si_layer / F["source_utilization"]
    other = F["imported_contact_barrier_and_seal_kg_m2"]
    imported = a * (si_input + F["imported_dopants_contacts_etc_input_kg_m2"])
    good_film = a * y * (F["glass_kg_m2"] + si_layer + other)
    good_import_in_film = a * y * (si_layer + other)
    film_reject = a * F["glass_kg_m2"] + imported - good_film
    stock = glass - a * F["glass_kg_m2"]
    solid_residual = (raw * (1-M["sift_pass"]) + glass_in - glass + slag +
                      trial - trial_si + alloy - trial - billets + film_reject)
    close(raw + imported, stock + billets + o2 + oxygen - o2 + trial_si + good_film + solid_residual)
    # Four mole electrons per mole O2 evolved, before gas capture losses.
    charge = Q_(oxygen, "kg/h") / Q_(0.031998, "kg/mol") * 4 * Q_(96485.33, "C/mol")
    amps = (charge / (current_eff or R["faradaic_efficiency"])).to("A").magnitude
    electricity = {
        "excavate_haul_sift": raw * M["mine_haul_screen_kWh_kg_raw"],
        "melt_form_anneal": glass_in * R["glass_kWh_kg_feed"],
        "mre_rectifier": amps * R["cell_voltage"] / (1000 * R["rectifier_efficiency"]),
        "mre_heat_and_tap": cell_in * R["mre_other_kWh_kg_feed"],
        "oxygen_condition": o2 * R["oxygen_condition_kWh_kg"],
        "finish_and_inspect": (glass + billets) * R["shop_kWh_kg_good_glass_and_alloy"],
        "fab": a * F["fab_kWh_m2_attempted"],
        "research_separation": trial * F["silicon_trial_kWh_kg_alloy_in"],
    }
    gross_rate = {"cast_glass_stock": stock, "graded_mixed_alloy": billets, "hybrid_PV_coupons": good_film,
                  "oxygen_gas_at_receiver": o2, "trial_Si_unassayed": trial_si}
    local = {"cast_glass_stock": stock * R["glass_retained_fraction"],
             "graded_mixed_alloy": billets * R["alloy_retained_fraction"]}
    export = {k: gross_rate[k] - v for k, v in local.items()}
    return dict(raw_kg_h=raw, glass_feed_kg_h=glass_in, mre_feed_kg_h=cell_in, slag_kg_h=slag,
                reduced_elements_in_alloy_kg_h=metal, o2_evolved_kg_h=oxygen, o2_uncaptured_kg_h=oxygen-o2,
                solid_residuals_including_fab_kg_h=solid_residual, current_A_total=amps, active_load_kW=electricity,
                gross_products_kg_h=gross_rate, reserve_for_local_use_kg_h=local, export_stock_kg_h=export,
                import_fab_kg_h=imported, embodied_import_fraction_PV=good_import_in_film/good_film,
                PV_good_m2_h=a*y, film_target_feed_kg_h=a*si_input, finish_kg_h=glass+billets,
                imported_per_good_PV_kg=imported/good_film)


def thermal(T, area, sink):
    flux = C.sigma_SB * W["eps"] * W["sky_factor"] * (Q_(T, "K")**4 - Q_(sink, "K")**4)
    return (flux * Q_(area, "m^2")).to("kW").magnitude


def electricity(f, field):
    pv = SOLAR * W["pv_efficiency"] * W["wing_area_m2"] * W["pv_wings"]/1000
    clear = pv * W["delivered_fraction_in_sun"]
    sunny = clear * field["mean_equal_elevation_weights"]
    process = sum(f["active_load_kW"].values())
    hot = sum(f["active_load_kW"][k] for k in ("melt_form_anneal", "mre_rectifier", "mre_heat_and_tap",
                                                 "finish_and_inspect", "research_separation"))
    # Bound the full bus load as waste; no credit for oxygen/metal chemical energy, PV heat radiates locally.
    hot -= f["active_load_kW"]["mre_rectifier"] * (1-R["rectifier_efficiency"])
    hot -= 0.2 * f["active_load_kW"]["finish_and_inspect"]  # tool drives use cold loop
    cold = process - hot + W["lit_hotel_kW"] + W["recharge_kW"] * (1-W["charge_efficiency"])
    warm_capacity = thermal(W["warm_loop_K"], W["warm_area_m2"], W["sink_K"])
    cold_capacity = thermal(W["cold_loop_K"], W["cold_area_m2"], W["sink_K"])
    useable = W["battery_racks"] * W["rack_kWh"] * W["end_of_life_fraction"] * W["swing_fraction"]
    active_h = YEAR * W["lit_fraction"] * W["industrial_utilization_of_lit"]
    dark = YEAR * (1 - W["lit_fraction"])
    charge_bus = dark * W["survival_kW"] / (W["charge_efficiency"] * W["discharge_efficiency"])
    energy = {"industrial": process * active_h, "lit_hotel": W["lit_hotel_kW"] * (YEAR-dark),
              "dark_survival_recharged_at_bus": charge_bus, "hot_restarts": W["hot_restart_kWh"] * W["restarts_per_year"]}
    available = sunny * (YEAR-dark)
    return dict(solar_flux_W_m2=SOLAR, nameplate_kW=pv, clear_lit_bus_kW=clear, lit_bus_kW=sunny, active_h_yr=active_h,
                process_kW=process, lit_peak_with_recharge_kW=process+W["lit_hotel_kW"]+W["recharge_kW"],
                battery_EOL_usable_internal_kWh=useable, survival_h=useable*W["discharge_efficiency"]/W["survival_kW"],
                recharge_after_design_gap_h=W["survival_kW"]*W["outage_h"]/(W["recharge_kW"]*W["charge_efficiency"]*W["discharge_efficiency"]),
                annual_bus_supply_kWh=available, annual_bus_uses_kWh=energy, unassigned_kWh=available-sum(energy.values()),
                warm_demand_kW=hot, warm_capacity_kW=warm_capacity, cold_demand_kW=cold, cold_capacity_kW=cold_capacity)


def dispatch(outage, lit_hours, racks=None, multiplier=1, charger=None):
    """Hourly charge trace for repeated common-mode outages, starting at upper operating SOC."""
    capacity = (racks or W["battery_racks"]) * W["rack_kWh"] * W["end_of_life_fraction"] * W["swing_fraction"]
    soc = capacity
    low = capacity
    unmet = 0
    for _ in range(10):
        for _ in range(outage):
            need = multiplier*W["survival_kW"]/W["discharge_efficiency"]
            unmet += max(0, need-soc)*W["discharge_efficiency"]
            soc = max(0, soc-need)
            low = min(soc, low)
        for _ in range(lit_hours):
            soc = min(capacity, soc+(charger or W["recharge_kW"])*W["charge_efficiency"])
    return {"outage_h": outage, "following_lit_h": lit_hours, "cycles": 10,
            "minimum_internal_usable_kWh": low, "unserved_bus_kWh": unmet}


def peer_data():
    data, trace = {}, {}
    for name in ("collector", "logistics", "mercury"):
        for path in sorted((BASE.parent/name/"out").glob("*.json")):
            raw = path.read_bytes()
            record = json.loads(raw)
            rel = str(path.relative_to(BASE.parent))
            trace[rel] = {"sha256": hashlib.sha256(raw).hexdigest(),
                          "root_keys": list(record) if isinstance(record,dict) else [],
                          "revision": (record.get("revision") or record.get("status")) if isinstance(record,dict) else None}
            data[rel] = record
    return data, trace


def phases(f, power, bom):
    sequence = []
    bank = Counter()
    material = bom["copy_material_kg"]
    for start, stop, n, utilization, service in P["phases"]:
        previous = sequence[-1]["installed_blocks"] if sequence else 0
        additions = n-previous
        for k, product in (("glass", "cast_glass_stock"), ("alloy","graded_mixed_alloy")):
            if previous:
                bank[product] -= additions*material[k]
                assert bank[product] >= 0, bank
        h = power["active_h_yr"] * utilization * n
        offered = {k: v*h for k,v in f["export_stock_kg_h"].items()}
        transport = min(1,L["assumed_freight_service_kg_yr"]/max(1,sum(offered.values()))) if service else 0
        shipped = {k: v*transport for k,v in offered.items()}
        reserve = {k: h*v for k,v in f["reserve_for_local_use_kg_h"].items()}
        for k,v in reserve.items():
            bank[k] += v*(stop-start)
        # Only build against a qualified buyer. Surplus castings stay in local outdoor works.
        imports = {"film_feed": h*f["import_fab_kg_h"], "wash_water": h*R["wet_clean_closed_loop_kg_h"]*(1-R["wet_clean_return"]),
                   **{k: h*f["mre_feed_kg_h"]*v for k,v in R["trace_import_kg_per_kg_mre_feed"].items()},
                   "general_replacement_units": 0.02*material["import"]*n}
        # Working-fluid and wear imports leave the boundary as water loss or scrap;
        # in steady inventory each installed replacement retires equal equipment mass.
        other_imports = sum(v for k,v in imports.items() if k != "film_feed")
        physical_out = h*(sum(f["gross_products_kg_h"].values()) + f["solid_residuals_including_fab_kg_h"]
                          + f["o2_uncaptured_kg_h"]) + other_imports
        close(h*f["raw_kg_h"]+sum(imports.values()),physical_out)
        sequence.append(dict(start_year=start, end_year_exclusive=stop, installed_blocks=n, plant_mass_kg=n*P["seed_kg"],
                             incremental_hardware_from_Earth_kg=additions*(material["import"] if previous else P["seed_kg"]),
                             nameplate_kW=n*power["nameplate_kW"], crew=0, mobile_robots=6*n,
                             mined_kg_yr=h*f["raw_kg_h"], gross_products_kg_yr={k:h*v for k,v in f["gross_products_kg_h"].items()},
                             retained_for_civil_parts_and_stock_kg_yr=reserve, surface_available_for_export_kg_yr=offered,
                             conditional_dispatch_kg_yr=shipped, unbooked_for_local_use_kg_yr={k:v-shipped[k] for k,v in offered.items()},
                             confirmed_delivered_kg_yr={k:0 for k in offered}, recurring_imports_kg_yr=imports,
                             nonfilm_water_loss_and_replacement_scrap_kg_yr=other_imports,
                             remaining_reserved_material_at_phase_end_kg=dict(bank)))
    return sequence


def main():
    bom = manifest()
    close(sum(R["oxide_fraction"].values()),1)
    part_counts = {r["part"]:r["count"] for r in bom["parts"]}
    close(part_counts["Laminated cell wing"],W["pv_wings"])
    close(part_counts["Cell strings with pack monitoring"],W["battery_racks"])
    for loop in ("cold","warm"):
        close(part_counts[f"{loop.title()} radiator tile and header"]*10, W[f"{loop}_area_m2"])
    close(part_counts["Hot cartridge with electrode shoe"],R["unit_cells"])
    close(R["unit_cell_feed_kg_h"]*R["unit_cells"],R["mre_feed_kg_h"])
    f = flows()
    field = evaluate(18,1,32,True)
    power = electricity(f, field)
    year = annual(field,power,W,YEAR,power["active_h_yr"],power["process_kW"])
    close(year["process_h_delivered"],power["active_h_yr"])
    close(year["survival_unmet_kWh"],0)
    assert max(field["feeder_path_m"]) <= 250
    n = phases(f, power, bom)
    data, trace = peer_data()
    element = data.get("collector/out/element.json",{})
    spec = element.get("specific_power_W_kg")
    if not isinstance(spec,(float,int)):
        spec = L["fallback_specific_power_W_kg"]
        spec_source = "fallback assumption"
    else:
        spec_source = "collector/out/element.json specific_power_W_kg"
    ve = (2*Q_(4902.800, "km^3/s^2")/Q_(1737.4, "km"))**0.5
    def energy(v):
        return (0.5*v**2).to("MJ/kg").magnitude
    grid = energy(Q_(L["illustrative_velocity_km_s"], "km/s"))*L["gross_mass_per_kg_cargo"]/L["grid_to_kinetic_fraction"]
    pw_mass = (Q_(1,"PW")/Q_(spec,"W/kg")).to("kg").magnitude
    mass_driver = dict(status="Off-base freight service allowance; receiver, civil works and financing unqualified",
                       qualified_throughput_kg_yr=0, conditional_capacity_kg_yr=L["assumed_freight_service_kg_yr"],
                       lunar_surface_escape_km_s=ve.to("km/s").magnitude, lunar_escape_ideal_MJ_kg=energy(ve),
                       service_case_grid_MJ_kg_cargo=grid, service_case_mean_kW_at_capacity=(Q_(L["assumed_freight_service_kg_yr"],"kg")*Q_(grid,"MJ/kg")/Q_(YEAR,"hour")).to("kW").magnitude,
                       element_specific_electric_W_kg=spec, element_specific_power_source=spec_source,
                       kg_per_yr_for_PW_added_electric_per_year=pw_mass, freight_capacity_multiples_for_PW=pw_mass/L["assumed_freight_service_kg_yr"],
                       grid_GW_mean_for_PW_rate=pw_mass*grid/(YEAR*3600*1000))
    logistics = data.get("logistics/out/logistics.json",{})
    mercury = data.get("mercury/out/mercury.json",{})
    seed_capacity = logistics.get("earth_to_moon",{}).get("useful_cargo_per_one_way_flight_t",
                                                          L["fallback_landed_payload_kg"]/1000)
    merger = {"logistics_lunar_seed_t":logistics.get("lunar_seed_t"), "useful_lander_cargo_t":seed_capacity,
              "minimum_seed_only_surface_landings":math.ceil(P["seed_kg"]/(1000*seed_capacity)),
              "mercury_seed_kg":mercury.get("seed_mass_kg",L["fallback_mercury_seed_kg"]),
              "moon_mercury_capacity_t_per_sortie":logistics.get("moon_to_mercury",{}).get("mercury_payload_capacity_t"),
              "chemical_seed_departures":len(logistics.get("seed_departure_years",[])),
              "logistics_water_per_mercury_sortie_kg":1000*logistics.get("moon_to_mercury",{}).get("water_feed_t",0),
              "logistics_water_plant_per_sortie_MWh":logistics.get("moon_to_mercury",{}).get("water_plant_MWh"),
              "moon_pilot_water_export_kg_yr":0,
              "lunar_export_tonnage_credited_to_mercury_seed":0,
              "collector_orbit_AU":element.get("orbit_radius_AU"),"collector_mass_kg":element.get("mass_kg"),
              "collector_power_basis":element.get("P_electric_definition"),
              "collector_qualified_complete_kits_yr":0}
    assert f["current_A_total"]<=R["unit_cell_current_limit_A"]*R["unit_cells"]
    assert f["finish_kg_h"]<=R["shop_capacity_kg_h"]
    assert f["raw_kg_h"]<=min(M["active_excavators"]*M["net_dig_kg_h"],M["haul_payload_kg"]/M["haul_cycle_h"])
    assert power["warm_capacity_kW"]>=power["warm_demand_kW"] and power["cold_capacity_kW"]>=power["cold_demand_kW"]
    assert power["unassigned_kWh"]>=0 and power["lit_bus_kW"]>=power["lit_peak_with_recharge_kW"]
    assert power["survival_h"]>=W["outage_h"]
    dark_cases = {"baseline":dispatch(168,32), "one_rack_out":dispatch(168,32,racks=11),
                  "equatorial_night":dispatch(354,354), "prior_small_pack":dispatch(168,32,racks=8),
                  "two_gaps_close":dispatch(168,12), "old_charger_close_gaps":dispatch(168,12,charger=50), "critical_load_plus_50pct":dispatch(168,32,multiplier=1.5)}
    assert dark_cases["baseline"]["unserved_bus_kWh"] == dark_cases["one_rack_out"]["unserved_bus_kWh"] == 0
    assert dark_cases["two_gaps_close"]["unserved_bus_kWh"] == 0
    assert dark_cases["old_charger_close_gaps"]["unserved_bus_kWh"]>0
    stress = {"outages":dark_cases, "low_faradaic_efficiency_0_35_A":flows(current_eff=0.35)["current_A_total"],
              "heat_at_250K_sink_cold_kW":thermal(W["cold_loop_K"],W["cold_area_m2"],250),
              "heat_at_250K_sink_warm_kW":thermal(W["warm_loop_K"],W["warm_area_m2"],250),
              "one_cell_feed_capacity_kg_h":R["unit_cell_feed_kg_h"],
              "fab_yield_0_35_good_m2_h":flows(fab_yield=0.35)["PV_good_m2_h"]}
    assert n[-1]["conditional_dispatch_kg_yr"] and all(sum(x["conditional_dispatch_kg_yr"].values())<=L["assumed_freight_service_kg_yr"]+1e-6 for x in n)
    result = dict(peer_contract=merger,revision="2.0 — sized seed, conditional scenario", site=P["site"], seed_mass_kg=P["seed_kg"],
                  power_peak_dc_W=power["nameplate_kW"]*1000, sunlit_bus_W=power["lit_bus_kW"]*1000,
                  crew=0, robots_per_seed={"excavators":2,"haulers":2,"service_rovers":2},
                  local_new_factory_mass_fraction=(1-bom["copy_material_kg"]["import"]/P["seed_kg"]),
                  mass_driver=mass_driver, phases=n, peer_inputs=trace,
                  operating_demand_W={"survival":1000*W["survival_kW"],"lit_process_and_hotel":1000*(power["process_kW"]+W["lit_hotel_kW"]),
                                      "lit_peak_with_recharge":1000*power["lit_peak_with_recharge_kW"]},
                  collector_material_request_per_element_kg=element.get("materials_by_mass_kg",{}),
                  accounting="Annual rates within each interval. Surface stock and conditional service dispatch are separate. Confirmed delivery is zero. Mixed alloy and PV coupons have no flight collector material qualification.")
    train = bom["assembly_kg"]
    oxy_rate = f["gross_products_kg_h"]["oxygen_gas_at_receiver"]
    mre_power = sum(f["active_load_kW"][k] for k in ("mre_rectifier","mre_heat_and_tap","oxygen_condition"))
    h = power["active_h_yr"]
    performance = {"mine_haul_sift_kWh_per_kg_raw":M["mine_haul_screen_kWh_kg_raw"],
                   "plant_active_kWh_per_kg_raw":power["process_kW"]/f["raw_kg_h"],
                   "glass_furnace_kWh_per_kg_cast":R["glass_kWh_kg_feed"]/R["glass_cast_yield"],
                   "mre_gas_train_kWh_per_kg_feed":mre_power/f["mre_feed_kg_h"],
                   "mre_gas_train_kWh_per_kg_O2_full_coproduct_burden":mre_power/oxy_rate,
                   "mre_gas_train_kWh_per_kg_good_alloy_full_coproduct_burden":mre_power/f["gross_products_kg_h"]["graded_mixed_alloy"],
                   "installed_kg_per_annual_kg_offered":P["seed_kg"]/(h*sum(f["export_stock_kg_h"].values())),
                   "installed_kg_mre_and_gas_per_annual_kg_O2":(train["MRE cells"]+train["Gas shop"])/(h*oxy_rate),
                   "installed_kg_glass_shop_per_annual_kg_good_cast":train["Glass shop"]/(h*R["glass_feed_kg_h"]*R["glass_cast_yield"]),
                   "installed_kg_fab_and_assay_per_annual_m2_good":train["Assay and fab"]/(h*f["PV_good_m2_h"]),
                   "estimated_PV_coupon_peak_W_per_year":h*f["PV_good_m2_h"]*SOLAR*F["conversion_efficiency"],
                   "unallocated_grade_specific_electrolysis_kWh_per_kg_contained_metal":{
                       name:(Q_(96485.33,"C/mol") * (2*m/n_atoms) * Q_(R["cell_voltage"],"V") /
                             Q_(AT[name],"g/mol") / (R["faradaic_efficiency"]*R["rectifier_efficiency"])).to("kWh/kg").magnitude
                       for name,n_atoms,m in OXIDES.values()},
                   "gas_receiver_hours_before_offtake_or_diversion":R["batch_O2_receiver_kg"]/oxy_rate}
    assert power["cold_demand_kW"]<=stress["heat_at_250K_sink_cold_kW"]
    assert power["warm_demand_kW"]<=stress["heat_at_250K_sink_warm_kW"]
    cases = {}
    for label, pitch, stagger in (("compact_grid",9,False),("regular_grid",18,False),("staggered",18,True)):
        comparison = field if stagger else evaluate(pitch,1,32)
        cases[label] = {"mean_unshaded":comparison["mean_equal_elevation_weights"],
                        "minimum_at_half_degree":comparison["cases_by_elevation_deg"]["0.5"]["minimum"],
                        "max_feeder_m":max(comparison["feeder_path_m"])}
    case_h = f["raw_kg_h"]
    tests = {"field_spacing":cases,
             "reduced_faradaic_feed_limit_kg_h":min(1,R["unit_cells"]*R["unit_cell_current_limit_A"]/
                         stress["low_faradaic_efficiency_0_35_A"])*f["mre_feed_kg_h"],
             "mining_when_one_excavator_available_kg_h":M["net_dig_kg_h"],
             "raw_feed_needed_kg_h":case_h,
             "loss_one_cold_tile_at_250K_kW":thermal(W["cold_loop_K"],W["cold_area_m2"]-10,250)-power["cold_demand_kW"],
             "civil_pad_earthwork_kg":math.pi*15**2*0.2*1600,
             "zero_offtake_qualified_cargo_kg_yr":0,
             "power_uplift_basis":"Full annual freight electricity supplied by separate service."}
    degraded = {}
    for fraction in (0.875,0.75,0.60,0.50):
        damaged = dict(power, clear_lit_bus_kW=power["clear_lit_bus_kW"]*fraction)
        trace_year = annual(field,damaged,W,YEAR,power["active_h_yr"],power["process_kW"])
        degraded[str(fraction)] = {k:trace_year[k] for k in
                                   ("process_h_delivered","survival_unmet_kWh","minimum_usable_internal_kWh")}
    tests["uniform_PV_availability_fraction_sweep_fixed_geometry"] = degraded
    close(degraded["0.875"]["survival_unmet_kWh"],0)
    old = annual(field,dict(power,clear_lit_bus_kW=0.6*power["clear_lit_bus_kW"]),W,YEAR,
                 power["active_h_yr"],power["process_kW"],recovery_mode=False)
    tests["prior_60pct_PV_no_recovery_mode_unmet_kWh"] = old["survival_unmet_kWh"]
    assert old["survival_unmet_kWh"]>0
    close(degraded["0.6"]["survival_unmet_kWh"],0)
    assert degraded["0.5"]["process_h_delivered"]<power["active_h_yr"]
    # Imported parts are replaced at equal mass in this steady-state maintenance budget.
    tests["critical_pack_shell_heat_kW"] = (12*2*(1.8*1.0 + 1.8*1.0 + 1.0*1.0)*0.06*190)/1000
    # Array radiates absorbed light less extracted electricity from two sky-facing sides.
    tests["wing_equilibrium_K"] = {
        mode: ((Q_((0.90-eff)*SOLAR,"W/m^2")/(1.35*C.sigma_SB)+Q_(150,"K")**4)**0.25).to("K").magnitude
        for mode,eff in (("loaded",W["pv_efficiency"]),("open_circuit",0))}
    n[0]["additional_pad_civil_mass_moved_kg"] = tests["civil_pad_earthwork_kg"]
    n[0]["additional_pad_handling_kWh"] = tests["civil_pad_earthwork_kg"]*M["mine_haul_screen_kWh_kg_raw"]
    publish("trades.json",tests)
    publish("field.json", field)
    publish("parts.json",bom)
    publish("balances.json",{"per_active_hour":f,"power_per_block":power,"specific_performance":performance,"synthetic_year":year,"stress":stress,"checks":"passed; see assertions in calcs/model.py"})
    publish("moon.json",result)


if __name__ == "__main__":
    main()
