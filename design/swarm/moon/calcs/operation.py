"""One-hour operations with explicit cold starts, reject batches and recovery lockout."""
from collections import Counter
from datetime import datetime,timedelta
import math
import numpy as np


def simulate(profile, hardware, p, *, racks=None, critical=None, scale=1., plant_scale=1., process=True,
             terminal_kW=8., terminal_h=3000, allow_repair=False, hot_hold=True):
    w=p['power']; a=p['production']
    critical=w['critical_kW'] if critical is None else critical
    cap=(w['battery_racks'] if racks is None else racks)*w['rack_kWh']*w['eol']*w['swing']
    soc=cap; low=cap
    loads=Counter(); failures=[]; repairs=0; lock=False; repair_h=0
    warm=hardware['restart']; cold=True; interrupted=starts=completed=0;hot_gap=0
    t0=datetime(2035,1,1)
    monthly=[Counter() for _ in range(12)]
    states=Counter()
    process_h=customer_h=0.; unserved=0.; curtail=0.; discharged=0.
    heat_left={};soak=0
    cap_hot=hardware['thermal']['warm']['failed_tile_capacity_kW']*plant_scale
    cap_cold=hardware['thermal']['cold']['failed_tile_capacity_kW']*plant_scale
    # Each larger installation has proportionate cooling. The common customer is still 8 kW.
    heaters={k:v['heater_kW']*plant_scale for k,v in warm.items()}
    prod_hot=a.get("steady_warm_kW",7.5)*plant_scale
    prod_cold=a.get("steady_cold_kW",2.0)*plant_scale
    prod=prod_hot+prod_cold
    cold_peak=warm_peak=0.
    sol=np.array(profile)*scale
    for t,pv in enumerate(sol):
        month=(t0+timedelta(hours=t)).month-1
        led=monthly[month]; left=pv
        crit=min(left,critical)
        from_bat=min(soc,(critical-crit)/w['eta_discharge'])
        soc-=from_bat;discharged+=from_bat;low=min(low,soc)
        deficit=max(0.,critical-crit-from_bat*w['eta_discharge'])
        loads['critical_from_sun']+=crit;left-=crit
        if deficit>1e-7:
            if not lock: failures.append(t)
            lock=True;repair_h=0;unserved+=deficit
        q=min(left,w['recharge_kW']*plant_scale,(cap-soc)/w['eta_charge'])
        soc+=q*w['eta_charge'];left-=q;loads['pack_charge_input']+=q
        cold_load=critical+q*(1-w['eta_charge'])
        warm_load=0.
        if lock:
            states['essential_loss_lockout_h']+=1;led['lockout_h']+=1
            if allow_repair and soc>=0.8*cap and left>=2:
                left-=2;loads['restart_supervision']+=2;repair_h+=1
                if repair_h==24:
                    repairs+=1;lock=False;cold=True;heat_left={};soak=0
            else: repair_h=0
            curtail+=left
            continue
        extra=max(0.,w['lit_hotel_kW']*plant_scale-critical)
        if left>=extra and pv>=critical:
            left-=extra;loads['lit_increment']+=extra;cold_load+=extra
        # Contact-independent local customer runs until its annual service order is met.
        if customer_h<terminal_h and left>=terminal_kW and cold_load+terminal_kW<=cap_cold:
            left-=terminal_kW;customer_h+=1;loads['accepted_assay_bus']+=terminal_kW
            led['customer_h']+=1;cold_load+=terminal_kW
        available=left>=prod and cap_cold-cold_load>=prod_cold and cap_hot>=prod_hot
        if process and process_h<a['process_h_goal'] and available:
            if cold and not heat_left:
                # Forecast a productive shift before committing a cold charge.
                if t+12<=len(sol) and np.min(sol[t:t+12])>critical+prod+terminal_kW:
                    heat_left={k:v['electric_kWh']*plant_scale for k,v in warm.items()}
                    starts+=1;led['starts']+=1
            if heat_left:
                for k,limit in heaters.items():
                    draw=min(left,limit,heat_left[k],max(0,cap_hot-warm_load))
                    heat_left[k]-=draw;left-=draw;warm_load+=draw;loads['furnace_ramp']+=draw
                if sum(heat_left.values())<1e-8:
                    heat_left={};cold=False;soak=a['first_article_soak_h']
            elif not cold:
                left-=prod;cold_load+=prod_cold;warm_load+=prod_hot
                if soak:
                    loads['first_article']+=prod;soak-=1;led['reject_h']+=1
                    if soak==0: completed+=1
                else:
                    loads['production']+=prod;process_h+=1;led['productive_h']+=1
            hot_gap=0
        elif heat_left or not cold:
            hold=(a['glass_hot_hold_kW']+a['mre_hot_hold_kW'])*plant_scale
            if hot_hold and not heat_left and left>=hold and hot_gap<a['allowable_standby_gap_h'] and process_h<a['process_h_goal']:
                hot_gap+=1;loads['hot_standby']+=hold;left-=hold;warm_load+=hold
            else:
                if heat_left or soak: interrupted+=1
                cold=True;heat_left={};soak=0;hot_gap=0
        cold_peak=max(cold_peak,cold_load);warm_peak=max(warm_peak,warm_load)
        curtail+=left
    assert abs(sum(sol)-sum(loads.values())-curtail)<1e-4
    assert abs(soc-cap-loads['pack_charge_input']*w['eta_charge']+discharged)<1e-6
    assert cold_peak<=cap_cold+1e-8 and warm_peak<=cap_hot+1e-8
    return dict(generated_kWh=float(sum(sol)),loads_kWh=dict(loads),curtailed_kWh=curtail,
                essential_unserved_kWh=unserved,first_loss_h=failures[0] if failures else None,
                loss_events=len(failures),lockout_h=states['essential_loss_lockout_h'],supervised_recoveries=repairs,
                minimum_pack_kWh=low,end_pack_kWh=soc,critical_from_battery_kWh=discharged*w['eta_discharge'],
                productive_h=process_h,customer_h=customer_h,starts=starts,completed_starts=completed,
                interrupted_starts=interrupted,rejected_first_article_h=sum(x['reject_h'] for x in monthly),
                cold_peak_kW=cold_peak,warm_peak_kW=warm_peak,months=[dict(x) for x in monthly])


def combined_profile(real, az_shift=182):
    # Force the review's two common-mode 168 h outages around the weakest 12 h
    # window after an independent half-cycle shift. No recharge assumed before first gap.
    shifted=np.roll(real,round(709*az_shift/360))
    avg=np.convolve(shifted,np.ones(12),'valid')
    idx=168+int(np.argmin(avg[168:len(real)-180]))
    stress=shifted.copy()
    stress[idx-168:idx]=0
    stress[idx+12:idx+180]=0
    return stress
