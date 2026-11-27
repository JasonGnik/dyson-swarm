"""Remote service review. SI except explicit kW, kWh, h and kg columns."""
import csv
import json
import math
from pathlib import Path
import sys

import numpy as np
from pint import UnitRegistry
from scipy.special import j0, j1

HERE = Path(__file__).resolve().parent
SWARM = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0,str(SWARM/"moon/calcs"))
from polar_field import run as horizon_field

u = UnitRegistry()
SIGMA = 5.670374419e-8
LOAD = 10.  # kW, hypothetical remote load
CLEAR = 15*.25*1.361*.80  # kW bus per Moon project tower
EFF = .96  # both cable terminal efficiencies
RACK_KWH_KG = 140/1050
EOL = .85*.8
DIS = .95
CHG = .95
with (SWARM/"moon/calcs/parts.tsv").open() as f:
    parts = list(csv.DictReader(f,delimiter="\t"))
TOWER_KG = sum(float(p["count"])*float(p["kg_each"]) for p in parts if p["assembly"]=="PV field")/20


def cable(load, voltage=3000., length=1000., section=6.):
    # Fixed sending voltage, constant-power load, high-voltage root of P=I(V-IR).
    resistance = (2*length*u.m*4e-8*u.ohm*u.m/(section*u.mm**2)).to("ohm").magnitude
    disc = voltage**2 - 4*resistance*load*1000/EFF
    if disc < 0:
        return dict(feasible=False,voltage_V=voltage,route_m=length,section_per_pole_mm2=section,max_remote_kW=EFF*voltage**2/(4*resistance*1000))
    current = 2*load*1000/EFF/(voltage+math.sqrt(disc))
    source = voltage*current/(EFF*1000)
    metal = (2*length*u.m*section*u.mm**2*2700*u.kg/u.m**3).to("kg").magnitude
    # ASSUMED incremental cable/hardware masses, explicitly separate from the heavier Moon reels.
    bom = dict(Al_conductors=metal,jackets_separators_fiber=.055*length,
               reel_and_terminations=35.,two_protected_converter_boxes=32.,mounts=12.)
    heat = dict(source_converter_kW=(1-EFF)*source,distributed_I2R_kW=current**2*resistance/1000,
                receiver_converter_kW=load*(1/EFF-1))
    assert abs(source-load-sum(heat.values())) < 1e-8
    return dict(feasible=True,voltage_V=voltage,route_m=length,section_per_pole_mm2=section,
                loop_ohm=resistance,current_A=current,receiver_voltage_V=voltage-resistance*current,
                dc_input_kW=source,delivered_kW=load,efficiency=load/source,heat=heat,BOM_kg=bom)


def terminal(path, stages, bom):
    """Energy chain at rated load. Separate radiation missing a receiver from terminal heat."""
    pin = LOAD/math.prod(stages.values())
    p = pin
    losses = {}
    for k,eta in stages.items():
        losses[k] = p*(1-eta)
        p *= eta
    spill = losses["intercept"]
    tx = losses["source"]+losses["launch_optics_or_aperture"]
    rx = losses["receiver"]+losses["regulation"]
    assert abs(pin-LOAD-tx-rx-spill)<1e-10
    return dict(path=path,stages=stages,dc_input_kW=pin,efficiency=LOAD/pin,source_heat_kW=tx,
                receiver_heat_kW=rx,spill_kW=spill,BOM_kg=bom)


def compare():
    wire = cable(LOAD)
    wire.update(path="3 kV DC radial feeder",source_heat_kW=wire["heat"]["source_converter_kW"],
                receiver_heat_kW=wire["heat"]["receiver_converter_kW"],spill_kW=0)
    optic = terminal("optical 1 km scenario",dict(source=.96*.53,launch_optics_or_aperture=.90,
                     intercept=.80,receiver=.50,regulation=.96),
                     dict(source_driver_optics_mount=120.,receiver_tile_mount=35.))
    lam = 299792458/1e10
    x = math.pi*10*4/(lam*1000)  # focused circular aperture idealized Airy encircled power
    rf = terminal("10 GHz 1 km scenario",dict(source=.60,launch_optics_or_aperture=.85,
                  intercept=(1-j0(x)**2-j1(x)**2)*.80,receiver=.70,regulation=.96),
                  dict(radiating_aperture=1.5*math.pi*5**2,rectenna=2.*math.pi*4**2,
                       power_electronics_and_mounts=100.))
    for row in [wire,optic,rf]:
        # Dedicated emitting surfaces, cold-plate design allowance uses 295 K face, 240 K
        # effective sink, 0.85 emissivity. Count at both ends, exclude customer heat on every row.
        row["radiator_flux_W_m2"] = .85*SIGMA*(295**4-240**4)
        row["radiator_m2"] = 1000*(row["source_heat_kW"]+row["receiver_heat_kW"])/row["radiator_flux_W_m2"]
        row["BOM_kg"]["radiators_plumbing"] = row["radiator_m2"]*4
        towers = math.ceil(row["dc_input_kW"]/CLEAR)
        row.update(source_towers_clear=towers,link_only_kg=sum(row["BOM_kg"].values()))
        row["source_plus_link_kg"] = row["link_only_kg"]+towers*TOWER_KG+1556.
        row["source_plus_link_kg_per_daylight_kW"] = row["source_plus_link_kg"]/LOAD
        row["break_even_total_embodied_and_freight_MJ_kg_20yr_3000h_yr"] = 10*3000*20*3.6/row["source_plus_link_kg"]
    return [wire,optic,rf]


def dispatch(power, pack_count, base_kW=.10, pack_kWh=30):
    """At most 10 kW after the receiver converter. Site SOC periodic at year boundary."""
    cap = pack_count*pack_kWh*EOL
    soc = cap
    rated = cable(LOAD)
    cable_current_limit = rated["current_A"]
    r = rated["loop_ohm"]
    for year in range(3):
        start = soc
        gen = sent = accepted = dc_loss = charging = withdrawn = unmet = spill = service = 0.
        low = soc
        hours = 0
        for g in power:
            # A source regulator caps line current at the rated customer port.
            load_current = min(EFF*g*1000/3000,cable_current_limit)
            available = EFF*load_current*(3000-r*load_current)/1000
            offered = available
            gen += g
            base_served = min(base_kW,available)
            deficit = base_kW-base_served
            draw = min(soc,deficit/DIS)
            soc -= draw
            withdrawn += draw
            unmet += deficit-draw*DIS
            accepted += base_served+draw*DIS
            available -= base_served
            charge = min(2.,available,(cap-soc)/CHG)
            charging += charge
            soc += charge*CHG
            available -= charge
            # Day shift is interruptible; accept only full hours at the relocated 8 kW assay.
            if available >= 8 and hours<3000:
                hours += 1
                service += 8
                available -= 8
            # Source follows actual demand. Surplus PV is curtailed before the feeder.
            used = offered-available
            actual_I = 2*used*1000/EFF/(3000+math.sqrt(3000**2-4*r*used*1000/EFF))
            input_used = 3000*actual_I/(1000*EFF)
            sent += input_used
            spill += g-input_used
            dc_loss += input_used-used
            low = min(low,soc)
        if abs(soc-start)<1e-8:
            break
    residual = gen+(start-soc)-(accepted+service+dc_loss+spill+charging*(1-CHG)+withdrawn*(1-DIS))
    assert abs(residual)<1e-6 and abs(soc-start)<1e-7
    return dict(credited_shift_hours_if_critical_service_intact=hours if unmet<1e-8 else 0,pack_kWh=pack_kWh,base_kW=base_kW,assay_hours=hours,assay_kWh=service,essential_unserved_kWh=unmet,
                essential_served_kWh=accepted,minimum_internal_kWh=low,cyclic_start_end_kWh=start,
                generated_kWh=gen,source_to_link_kWh=sent,line_and_converter_losses_kWh=dc_loss,
                unused_source_and_remote_kWh=spill,charge_input_kWh=charging,internal_withdrawal_kWh=withdrawn,
                annual_balance_error_kWh=residual)


def main():
    trade = compare()
    rows = []
    for indices,label,degrade,fail in [([0,2,10,12],"four_nominal",1.,False),
                                       ([0,2,10,12],"four_stressed",.6,True),
                                       ([0,2,4,10,12,14],"six_stressed",.6,True),
                                       ([0,2,4,10,12,14],"six_nominal",1.,False)]:
        _,w,_ = horizon_field("split",.25 if fail else 0.,indices)
        if fail:
            # Remove the most productive mast, retain its physical shadow.
            w[:,w.sum(axis=0).argmax()] = 0.
        p = w.sum(axis=1)*CLEAR*degrade
        if fail:
            # Find weakest 12 h recharge window excluding edges, bracket with two 168 h outages.
            start = int(np.convolve(p,np.ones(12),"valid")[168:-168].argmin()+168)
            p[start-168:start] = 0
            p[start+12:start+180] = 0
        rows.append(dict(config=label,towers=len(indices),available_packs=2 if fail else 3,
                         **dispatch(p,2 if fail else 3)))
        if label=="six_stressed":
            hot_cases = [dict(config="six_thermal_fault_old_store",towers=6,available_packs=2,
                              **dispatch(p,2,.17)),
                         dict(config="six_thermal_fault_revised_store",towers=6,available_packs=3,
                              **dispatch(p,3,.17,35))]
        if label=="six_nominal":
            final_nominal = dict(config="six_nominal_revised_store",towers=6,available_packs=4,
                                 **dispatch(p,4,.10,35))
    rows.extend(hot_cases+[final_nominal])
    storage = []
    for h in (12,168,354,88*24,104*24):
        storage.append(dict(dark_h=h,nominal_kWh_per_continuous_kW=h/(EOL*DIS),
                            installed_battery_kg_per_continuous_kW=h/(EOL*DIS*RACK_KWH_KG),
                            extra_lit_source_kW_per_continuous_kW_for_12h_recharge=h/(DIS*CHG*12)))
    field_collection = {"three_250m_reels":510., "one_MPPT_and_protection_rack":370., "two_400m_fiber_reels":136.}
    selected_kg = sum(field_collection.values())+6*TOWER_KG+trade[0]["link_only_kg"]+140/RACK_KWH_KG
    remote = final_nominal["assay_kWh"]
    # Service-only infrared balance in a parked, isolated enclosure. All geometry/thermal
    # properties here are requirements assumptions. Load electronics dissipate locally.
    thermal = {str(eps):12*eps*SIGMA*(273**4-100**4)+.10*(273-100) for eps in (.02,.04)}
    far = []
    for distance in (.01,.35,1.):
        x = math.pi*1*5/(808e-9*distance*(1*u.au).to("m").magnitude)
        fraction = 1-j0(x)**2-j1(x)**2
        far.append(dict(range_AU=distance,ideal_intercept=fraction,
                        optimistic_W_from_10kW_DC=10000*.96*.53*.9*fraction*.50*.96))
    data = dict(commissioned_remote_W=0,conditional_remote_port_W=10000,conditional_interruptible_assay_W=8000,
                standby_loss_at_273K_W_by_effective_emissivity=thermal,
                optical_1m_source_10m_receiver_farfield=far,
                mercury_20m_tower_geometric_depression_deg=math.degrees(math.acos(2439400/(2439400+20))),
                mercury_converter_flux_350K_face_330K_sink_W_m2=.85*SIGMA*(350**4-330**4),
                status="conditional design only; zero commissioned remote watts",trade=trade,
                clear_tower_kW=CLEAR,project_tower_kg=TOWER_KG,pack_nominal_Wh_kg=1000*RACK_KWH_KG,
                thermal_sensitivity_W_m2={str(s):.85*SIGMA*(295**4-s**4) for s in (180,240,280,310)},
                wire_sweep=[cable(LOAD,v,d) for v in (300,1000,3000) for d in (1000,3000)],
                storage=storage,dispatch=rows,selected_installed_kg=selected_kg,selected_collection_kg=field_collection,
                common_trade_field_distribution_pallet_kg=1556.,
                laser_eta_at_40_and_60pct_receiver=[.96*.53*.9*.8*q*.96 for q in (.40,.60)],
                selected_kg_per_10kW_peak=selected_kg/10,
                selected_kg_per_nominal_annual_mean_assay_kW=selected_kg/(remote/8760),
                selected_break_even_total_MJ_per_kg=remote*20*3.6/selected_kg,
                selected_initial_freight_GWh_at_lunar_pilot_allocation=selected_kg*31496/3.6e6,
                fission_reference_kg_per_kWe_at_mass_ceiling=6000/40,
                fission_battery_equal_mass_h_at_40kW=150*RACK_KWH_KG*EOL*DIS,
                track_mean_km_day={str(lat):2*math.pi*2439.4*math.cos(math.radians(lat))/176 for lat in (0,85,89)},
                example_tug=dict(bus_kW=90,booked_duty=.65,mean_kW=90*.65,
                                 hours_at_power_for_0p540GWh=540000/90),
                driver_charger=dict(lunar_working_kW=767895/3000,mercury_working_MW=222013/2907,
                                    mercury_reduced_window_MW=222013/2616,annual_GWh=[.767895,222.013]))
    assert rows[-1]["assay_hours"]==3000 and rows[-1]["essential_unserved_kWh"]<1e-7
    assert rows[2]["essential_unserved_kWh"]<1e-7
    assert hot_cases[0]["essential_unserved_kWh"]>0 and hot_cases[1]["essential_unserved_kWh"]<1e-7
    (HERE/"out/service.json").write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
