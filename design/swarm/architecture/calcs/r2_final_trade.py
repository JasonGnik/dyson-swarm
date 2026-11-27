"""Selected COL maintenance policy with independent orbit/drag and dedicated-vs-shared launch costs."""
import numpy as np
from r2_io import *

def final_trade(dawn,log):
    selection=peer('collector/out/selection.json')['selected']
    h=dawn['age_history'];rows=[];use=0.;first=None;ded_first=None
    initial=selection['initial_accepted_input_GWh']
    impulse=selection['drag_correction']['reboost_xenon_kg_yr']
    full=log['launch_energy_accounting']['F9_input_GWh']/.95
    for rec in selection['annual']:
        y=rec['year']
        if y>20:break
        p=float(np.interp(y-.5,[x['age_yr'] for x in h],[x['mean_W'] for x in h]))
        # Charge owner's availability, exchange downtime and tile faults from annual incremental
        # metering, replacing its eclipse fraction with the independent seasonal orbit result.
        owner_inc=rec['load_GWh']-(selection['annual'][y-2]['load_GWh'] if y>1 else 0)
        # Reference owner daylight factor is 95% for this orbit. Avoid applying the eclipse factor twice.
        hours=YEAR/3600
        owner_fraction=min(1,owner_inc*1e9/(max(1,rec['year_rail_kW']*1000)*hours*(1-h[0]['mean_eclipse_fraction'])))
        increment=min(p,rec['year_rail_kW']*1000)*hours/1e9*owner_fraction
        old=use;use+=increment
        if first is None and increment and use>=rec['input_GWh']:first=y-1+(rec['input_GWh']-old)/increment
        if ded_first is None and increment and use>=rec['input_GWh']+full:ded_first=y-1+(rec['input_GWh']+full-old)/increment
        rows.append(dict(year=y,useful_GWh=use,all_input_GWh=rec['input_GWh'],net_GWh=use-rec['input_GWh'],ratio=use/rec['input_GWh'],
            build_to_positive_yr=selection['age_stowed_yr']+first if first is not None else None,
            all_input_plus_full_F9_GWh=rec['input_GWh']+full,net_after_extra_dedicated_launch_GWh=use-rec['input_GWh']-full,
            build_to_positive_plus_full_launch_yr=selection['age_stowed_yr']+ded_first if ded_first is not None else None,
            imported_through_life_kg=rec['through_life_import_kg']))
    return dict(orbit='550 km solar synchronous dawn-dusk; Earth-built co-located customer, matched COL cassette/repair policy',
        annual=rows,initial_accepted_input_GWh=initial,initial_import_kg=selection['initial_accepted_import_kg'],
        imported_kg_per_commissioned_kW=selection['imported_kg_per_commissioned_kW'],growth_kW_yr=0.,
        potential_import_bounded_kW_per_yr=selection['imports_limited_kW_yr_with_full_20yr_service_booked'],
        cost_of_named_dedicated_launch_GWh=full,annual_refill_budget_kg=impulse,actual_altitude_of_LOG_dated_proposal_km=log['near_Earth']['altitude_km'],
        limitations='Dedicated sensitivity adds a whole extra F9 input to the modeled shared-route and service costs, conservatively keeping the shared launch allocation. Neither the inclination-specific quote nor the refill contract is accepted.')
