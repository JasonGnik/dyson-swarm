"""Surface freight service requirements, conventional terminal inventory and annual fleet cover."""
import math
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"blockers"))
from review_io import C, Q_, check, fingerprints, put, read, table

INPUTS=["mercury/out/mercury.json","mercury/out/reference_history.json","mercury/out/blk1_bootstrap.json",
        "bom/out/blk1_supply.json","massdriver/params.yaml"]
from terminal_inventory import FULL_BLOCKS as BLOCKS, PILOT_BLOCKS, first_port, utility_parts

BANKS=20           # dedicated new 2000 m2 radiator groups per terminal block
RATING=Q_(25,"MW")
FACE=Q_(380,"K")
GRID=Q_(45,"MJ/kg")
PRICE_HEAT=.55

def terminal_case(hours,sink,heat_share=.55):
    flux=.88*C.sigma_SB*(FACE**4-Q_(sink,"K")**4)
    active_area=Q_(2000*(BANKS-math.ceil(.2*BANKS)),"m^2")
    reject=(active_area*flux).to("MW")
    bus=min(RATING,max(Q_(0,"MW"),reject)/heat_share)
    return dict(sink_K=sink,heat_share=heat_share,productive_h=hours,net_W_m2=flux.m_as("W/m^2"),
                signed_rejection_MW=reject.magnitude,grid_MW=bus.magnitude,
                annual_t=(bus*Q_(hours,"h")/GRID).m_as("t"))

def orbital():
    inner=Q_(.38709927,"au")
    outer=Q_(.65,"au")
    a=(inner+outer)/2
    vi=(C.GM_sun*(2/inner-1/a))**.5
    vo=(C.GM_sun*(2/outer-1/a))**.5
    return dict(Mercury_escape_km_s=4.25,escape_energy_MJ_kg=(.5*Q_(4.25,"km/s")**2).m_as("MJ/kg"),
        excess_departure_km_s=(vi-(C.GM_sun/inner)**.5).m_as("km/s"),
        receiving_circularization_km_s=((C.GM_sun/outer)**.5-vo).m_as("km/s"),
        ideal_coplanar_transfer_days=(math.pi*(a**3/C.GM_sun)**.5).m_as("day"))

def main():
    ref=read(INPUTS[0])["reference"]
    district=ref["base_district"]
    history=read(INPUTS[1])["annual"]["regional_25yr_bounded"]
    boot=read(INPUTS[2]); supply=read(INPUTS[3])
    epoch=boot["scenarios"][0]["port_acceptance_conditional_year"]
    h=.90*district["productive_equivalent_h_yr"]
    cases=[terminal_case(h,T) for T in (270,330,350,400)]+[terminal_case(h,330,1.)]
    capacity=cases[1]["annual_t"]
    parts=utility_parts(district["support_parts"])
    table("massdriver/out/blk1_terminal_parts.csv",parts)
    old_start=ref["reference_parameters"]["plant_start_year"]
    def districts_at(i):return math.ceil(history[min(i,len(history)-1)]["districts"])
    horizon=next(i for i,x in enumerate(history) if x["districts"]>=747)+26
    schedule=[]; worst=0.
    def expansion(i):
        x=history[min(i,len(history)-1)]
        return districts_at(i)*(1+math.ceil(x["accepted_surface_freight_kg"]/1000/x["districts"]/capacity))
    for i,x in enumerate(history):
        tonnes=x["accepted_surface_freight_kg"]/1000
        per=tonnes/x["districts"]
        worst=max(worst,per)
        needed=math.ceil(per/capacity)
        assert needed<BLOCKS
        if i<=horizon:
            sites=districts_at(i)
            planned=expansion(i)
            schedule.append(dict(year_if_R3_demand_resumes=epoch+x["year"]-old_start,
                original_R3_year=x["year"],R3_district_equivalents=x["districts"],
                installed_blocks_required=planned,blocks_due_to_order_for_3yr_lead=max(0,expansion(i+3)-expansion(i+2)),
                total_gross_demand_t=tonnes,active_blocks_per_full_district=needed,
                coverage_with_one_down_per_site_t=(planned-sites)*capacity))
    table("massdriver/out/blk1_scaling.csv",schedule)
    # Steady district: no daughter investment. Book all replacement visits for every cohort.
    factory=boot["scenarios"][0]["accepted_blocks"]
    import_cap=1000*1000
    port_mass,port_import=first_port(district["support_parts"],1e7)
    plant_spares=.015*(sum(factory[k]*v["earth_kg"] for k,v in supply["factory"].items())+port_import)
    tool_spares=boot["maintenance_kit_kg_per_cell_yr"]*900
    available_before_renewal=import_cap-plant_spares-tool_spares
    # Reserve an entire capital inventory over a 20-year planning life, including
    # its Earth share. Routine overhaul and worn tools are still consumed annually.
    life_years=20
    renewal=port_import/life_years
    remaining=available_before_renewal-renewal
    life=supply["lifetime_earth_kg_per_accepted"]
    svc=ref["customer_energy"]["regional"]
    manifests=svc["manifest_by_service_age"]
    gross_kg=sum(e["surface_departure_cargo_kg"]/e["acceptance"] for e in manifests)
    maint=.015*(1e8+port_mass)+port_mass/life_years
    cost=boot["resource_intensities_per_kg"]
    resource_keys={"shop":"expected_shop_kg","mining":"expected_feed_kg","refinery":"expected_refinery_feed_kg",
        "web_m2":"expected_web_m2"}
    limits={k:v*900-maint*cost[k] for k,v in boot["capacities_per_cell_yr"].items()}
    starts={k:limits[k]/sum(e[key] for e in manifests) for k,key in resource_keys.items()}
    starts.update(inbound=remaining/life,surface_MJ=limits["surface_MJ"]/sum(e["surface_MJ_per_accepted"] for e in supply["shipments"]),
                  terminal=(PILOT_BLOCKS-1)*capacity*1000/gross_kg)
    eta=manifests[0]["acceptance"]
    assert all(e["acceptance"]==eta for e in manifests)
    attempts=math.floor(min(starts.values())/eta)
    rate=attempts*eta
    assert rate>=0 and (rate+eta)*life>remaining>=rate*life
    # Same-year reconstruction of old first dispatch. Source labels distinguish mass tendered from received.
    row=manifests[0]
    gross=(row["article"]["mass_kg"]+row["packaging_kg"]+row["stage_dry_kg"]+row["cruise_propellant_kg"])
    check(gross,row["surface_departure_cargo_kg"])
    first=ref["conditional_calendar_summary"]["regional"]["first_operating_year"]
    check(first["accepted_pair_equivalents_dispatched"]*gross/row["acceptance"],history[0]["accepted_surface_freight_kg"])
    first_t=history[0]["accepted_surface_freight_kg"]/1000
    input_energy=GRID*Q_(first_t,"t")
    first_gwh=input_energy.m_as("GWh");check(first_gwh,ref["terminal"]["annual_bus_MWh"]/1000)
    lifetime_gross=rate*gross_kg
    qc=dict(science_basis="circular coplanar comparator; separate R3 surface-to-parking and SEP service",
        first_consignment_kg=gross,first_year_grid_GWh=first_gwh,first_year_ground_heat_GWh=first_gwh*PRICE_HEAT,
        first_year_operating_MW=(input_energy/Q_(h,"h")).m_as("MW"),first_district_t=first_t,
        R3_peak_t_per_district_year=worst,max_network_t=max(x["accepted_surface_freight_kg"] for x in history)/1000,
        R3_years_checked=len(history),blocks_per_site=BLOCKS,block_service_life_years_assumed=20,
        block_active_h_per_20yr=20*h,block_throughput_t_per_20yr=20*capacity,
        first_year_grid_GWh_at_actual_steady_starts=(GRID*Q_(rate*gross/row["acceptance"],"kg")).m_as("GWh"))
    planning=ref["reference_parameters"]["transport_capital_kg_per_district"]
    portions=dict(total_port_budget_kg=planning,identified_utility_kg=sum(p["district_kg"] for p in parts),
        identified_utility_earth_kg=sum(p["district_earth_kg"] for p in parts),
        unitemized_procurement_kg=planning-sum(p["district_kg"] for p in parts))
    family_flow={}
    for e in supply["shipments"]:
        for klass,mass in e["earth_kg_by_family_per_attempt"].items():
            family_flow[klass]=family_flow.get(klass,0)+mass*attempts/1000
    check(sum(family_flow.values()),rate*life/1000)
    operating=dict(no_daughter_build=True,inbound_cap_t=import_cap/1000,overhaul_earth_t=plant_spares/1000,
        tool_kits_earth_t=tool_spares/1000,available_for_products_earth_t=remaining/1000,
        annual_port_renewal_earth_t=renewal/1000,port_replacement_period_yr=life_years,
        expected_starts_without_port_renewal=available_before_renewal/life,
        port_life_sensitivity_expected_starts={str(y):max(0,math.floor((available_before_renewal-port_import/y)/(life*eta)))*eta for y in (10,20,40)},
        attempts_per_nonempty_service_age_yr=attempts,steady_product_earth_t_by_family=family_flow,
        starts_per_year_upper_bounds=starts,stationary_expected_accepted_pairs_per_yr=rate,
        steady_annual_earth_product_t=rate*life/1000,steady_annual_surface_t=lifetime_gross/1000,
        steady_attempts_per_yr=sum(rate/e["acceptance"] for e in manifests),
        expected_steady_live_pair_equivalents=rate*20,first_dispatch_batch_year=epoch+1,
        first_meter_year_if_qualified=epoch+1+math.ceil(svc["dispatch_to_load_yr"]),
        pilot_service_blocks=PILOT_BLOCKS, pilot_capital_kg=port_mass, pilot_capital_earth_kg=port_import,real_first_meter_year=None,qualified_surface_t_per_year=0)
    put("massdriver/out/blk1_service.json",dict(input_sha256=fingerprints(INPUTS),port=qc,
        route=orbital(),thermal_cases=cases,inventory=portions,constrained_operation=operating))
    put("architecture/out/blk1_calendar.json",dict(case="Earth-supplied single Mercury district, funded scenario only",
        pilot_year=2057,conditional_stock_gates_t=boot["scenarios"][0]["gates_t"],
        port_procurement_gate=epoch,**operating,R3_growth_resumption="counterfactual separate annual table in massdriver/out/blk1_scaling.csv"))
if __name__=="__main__":
    main()
