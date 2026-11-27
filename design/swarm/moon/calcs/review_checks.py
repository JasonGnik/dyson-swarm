"""Regression of the published review and independent dimension/qualification checks."""
import numpy as np
from r1_model import W as W1, flows, electricity
from field import evaluate
from dispatch import annual
from swarm_common import Q_,C


def legacy_faults():
    original=evaluate(18,1,32,True)
    plant=electricity(flows(),original)
    for v in original['cases_by_elevation_deg'].values():
        v['azimuth_samples']=np.roll(v['azimuth_samples'],-182).tolist()
    plant['clear_lit_bus_kW']*=.60
    plant['battery_EOL_usable_internal_kWh']*=11/12
    return {str(k):annual(original,plant,dict(W1,survival_kW=k),8766,plant['active_h_yr'],plant['process_kW'])
            for k in (5,6)}


def bounds(hw,p,flux):
    t=p['thermal']
    extra=t['dusty_absorptance']*(t['cap_gain']-1)*flux*(1-np.sin(np.radians(t['horizon_max_deg'])))
    cold=hw['thermal']['cold']['failed_tile_capacity_kW']-extra*(p['power']['cold_area_m2']-10)/1000
    # Retired factory full-cold restart screening: uncertain effective bulk mass set explicitly.
    bath=(154*(1600+400))/3600
    liners=210*.95*1600/3600
    crucible=380*.95*1450/3600
    mre_h=(bath+liners)/.65/26.4
    glass_h=crucible/.70/30
    return {'cap_extra_normal_to_radiator_absorbed_increment_W_m2':float(extra),
            'cap_offaxis_failed_cold_tile_capacity_kW':float(cold),
            'legacy_ramp':{'mre':{'electric_kWh':(bath+liners)/.65,'heater_kW':26.4},'glass':{'electric_kWh':crucible/.70,'heater_kW':30}},
            'legacy_100t_heating_lower_scope_kWh':(bath+liners)/.65+crucible/.70,
            'legacy_100t_heating_lower_scope_h':max(mre_h,glass_h),'legacy_warmup_scope':'bath, liners and glass vessel only; peripherals excluded',
            'coefficients_are_unqualified':True}


def electrode_supply(op, years, lifetime_h=1000):
    h=op['productive_h']+op['rejected_first_article_h']+op['starts']*7
    initial=4; used=0;total_h=0;ledger=[]
    for y in range(years):
        total_h+=h*(.5 if y==0 else 1)
        due=2*int(total_h//lifetime_h)-used
        used+=due
        need=max(0,due-initial)
        initial=max(0,initial-due)
        ledger.append({'operating_year':y+1,'replacement_cartridges_due':due,'landed_replacements':need,'remaining_seed_spares':initial})
    return ledger
