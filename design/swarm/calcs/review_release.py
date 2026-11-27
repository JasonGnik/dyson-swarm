"""November operating scenarios. R3 publications are comparison inputs to this release."""
import json
import sys
from swarm_common import ROOT, Q_, load_params, save_json

sys.path.extend([str(ROOT/"collector/calcs"), str(ROOT/"mercury/calcs")])
from r2_physics import env, thermo
from r3_orbit import evaluate, planets
from math import floor
from r3_growth import run
from r3_service import metered_work_GWh


def read(path):
    return json.loads((ROOT/path).read_text())


def collector():
    params = load_params(ROOT/"collector/params.yaml")
    bus = params["candidate_leaf_bus"]
    control = params["round3_industrial"]
    gen = read("collector/out/industrial_generator.json")
    grown = read("collector/out/industrial_control.json")["grow_mass_with_compute_kg"]
    fresh = gen["operating_point"]["cosine"]
    hot = thermo("Si",env(.65,aged=True),age=9.99,stowed=2.25,fault_tiles=16,hotel_W=2638,leaf_bus=bus)
    time, positions = planets(365)
    steering = {}
    for name,command,slot,area,rho in [("clear_worn",fresh,fresh,.6,.65),("aged_healthy",hot["cosine"],fresh,1,.82),
                                       ("aged_worn",hot["cosine"],fresh,.6,.65),("aged_new_slot",hot["cosine"],hot["cosine"],.6,.65)]:
        orbit = evaluate(time,positions,72,grown,albedo=rho,available=area,wing_cosine=command,slot_cosine=slot)
        steering[name] = control["commissioning_m_s"] + control["retirement_m_s"] + control["station_impulse_margin"]*orbit["residual_max_rolling20_m_s"]
    host = read("collector/out/hosts.json")
    parts = {r["name"]: r for r in host["parts"]}
    trunk = parts["Leaf distribution trunk conductors"]["mass_kg"]
    extra_endpoint = sum(parts[k]["unit_mass_kg"] for k in ("Regulated 1 kV to 48 V converter",
                             "Converter dry radiator fins","Endpoint graphite spreader"))
    candidate_mass = (gen["mass_kg"] + host["host_increment_kg"]
                      + (bus["cooled_endpoints"]-8)*extra_endpoint + trunk*(bus["conductor_mm2"]/420-1))
    return dict(candidate_pair_mass_kg=candidate_mass, candidate_end_of_cassette_eligible_W=hot["eligible_load_W"], candidate_junction_K=hot["junction_K"],
                candidate_endpoint_K=hot["endpoint_fin_K"], steering_budget_m_s=steering,
                retuned_transition_m_s=None, operating_claim="SWX combined test duty only; a new slot requires transfer and checkout.")


def lifetime():
    """Sensitivity at fixed 0.65 AU equivalent exposure during powered cruise.
    Use monthly midpoint power and deplete service hours only at actual visits.
    """
    p = load_params(ROOT/"mercury/params.yaml")["round3"]
    bus = load_params(ROOT/"collector/params.yaml")["candidate_leaf_bus"]
    service = read("mercury/out/mercury.json")["reference"]["customer_energy"]["regional"]
    visits = {r["age_yr"]:r for r in service["manifest_by_service_age"]}
    cruise = visits[0]["transfer_yr"]
    cases = {}
    for name, aged, exchange in [("clear_serviced", False, True), ("aged_serviced", True, True),
                                 ("aged_no_replacement_cassette", True, False)]:
        accumulated = []
        for year in range(20):
            work = 0.
            attended = year in visits and year > 0 and (exchange or year != 10)
            uptime = p["buyer_duty"] * (.96 if attended else 1)
            for month in range(12):
                t = year + (month+.5)/12
                exposure = t-10 if exchange and year>=10 else cruise+t
                case = thermo("Si",env(.65,aged=aged),age=exposure,stowed=0,
                              fault_tiles=16 if aged else 0,hotel_W=2638 if aged else 480,leaf_bus=bus)
                work += metered_work_GWh(100000,case["eligible_load_W"],uptime,Q_(1,"yr").m_as("h")/12)
            accumulated.append(work)
        cases[name]=dict(annual_thermal_ceiling_GWh=accumulated,lifetime_ceiling_GWh=sum(accumulated))
    return dict(assumptions="96 V candidate, constant clear or persistently aged optics, 3 yr powered cruise at equivalent lane flux, "
                "fresh spare on arrival at year ten if delivered. Aged cases have 140 live tiles and full thruster power. "
                "Aged fixed-slot control exceeds the available impulse; these thermal ceilings earn no operating fleet credit.",
                measured_operation_GWh=0, selected_failure_duty=None, cases=cases)


def regional():
    params=load_params(ROOT/"mercury/params.yaml")
    p=params["round3"]
    config=params["review_terminal"]
    terminal=read(config["source"])["mercury"]
    ref=read("mercury/out/mercury.json")["reference"]
    plant=ref["selected_districts"]["regional"]
    service=ref["customer_energy"]["regional"]
    gen=read("collector/out/industrial_generator.json")
    legacy=read("mercury/out/mercury_r2.json")
    ports={"studied":terminal[config["nominal_kg_yr_field"]],
           "outage_350K":terminal["thermal_cases"][config["hotter_outage_case"]]["served_tonnes_with_original_bus_yr"]*1000,
           "expanded_R3":p["terminal_capacity_kg_yr"]}
    cases={}
    # Same original cohorts and fractional service stages as SWX. MD2 sizes the newer integer-cargo case.
    ratings=Q_(service["lifetime_delivered_GWh"],"GWh") / Q_(len(service["age_history"]),"yr")
    for name,capacity in ports.items():
        terms=dict(p,terminal_capacity_kg_yr=capacity)
        result=run(terms,plant,service,gen,legacy,25)
        peak=max(result["history"],key=lambda row:row["active_pairs"])
        cases[name]=dict(annual_gross_limit_kg=capacity, peak_pairs=peak["active_pairs"],peak_year=peak["year"],
                         lifetime_mean_at_peak_TW=(ratings*peak["active_pairs"]).m_as("TW"))
    supply = read("bom/out/blk1_supply.json")
    founding = next(s for s in supply["shipments"] if s["age_yr"]==0)
    import_per_attempt = founding["earth_kg_per_accepted"] * founding["success_fraction"]
    delivered = min(1000*config["supplier_contracted_t_yr"], supply["qualified_landed_kg"])
    funded_starts = floor(delivered/import_per_attempt)
    return dict(precondition="Presumed installed district in 2150 with regional purchases and R3 fractional spares.",
                growth_scenarios=cases, workshop_only_district_year=config["workshop_only_district_commissioned_year"],
                funded_first_attempts_from_actual_receipts=funded_starts, contracted_supplier_t_yr=config["supplier_contracted_t_yr"])


if __name__=="__main__":
    save_json(ROOT/"out/review_operating_cases.json",dict(regional=regional(),collector=collector(),service_sensitivity=lifetime()))
