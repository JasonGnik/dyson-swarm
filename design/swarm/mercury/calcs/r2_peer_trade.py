"""Reprice previously published marginal trades using dated transport results."""

def at_transport_prices(surface,orb,log,arch,campaign):
    sorties=log['mercury_sorties']
    # Lowest cargo-specific all-in price is an optimistic proxy for repeat freight.
    # It includes the peer's acceptance risk and hardware allocations. Do not add 300 MJ/kg to this charge.
    cheap=min(x['expected_energy_GWh_per_accepted_t'] for x in sorties)/1000
    first=sorties[0]['expected_energy_GWh_per_accepted_t']/1000
    rows=[]
    for o in surface:
        n=round((o['installed_kg']-460)/138)
        imp=o['imported_kg']; blanket=n*(10 if o['option'].startswith('Local') else 75 if n==7 else 110)
        for life in o['results']:
            end=life['service_yr'];exchange=(end-1)//8*blanket+(end-1)//10*125
            differential=(cheap-5300/3.6e6)*(imp+exchange)/.96
            cost=life['cost_GWh']+differential
            initial=o['initial_GWh']+(cheap-5300/3.6e6)*imp/.96
            rows.append(dict(service=o['option'],years=end,load_GWh=life['load_GWh'],net_GWh=life['load_GWh']-cost,
                accepted_total_cost_GWh=cost,repayment_yr=None if initial>life['load_GWh'] else life['payback_year_from_feeder_install'],
                first_fill_imported_kg_per_kW=o['imported_kg_per_commissioned_kW'],lifetime_replacements_import_kg=exchange))
    orows=[]
    for o in orb['comparison']:
        earth=o['option'].startswith('Near')
        cap=1600 if 'local LOX' in o['option'] else 0
        if earth:
            delta=(log['launch_energy_accounting']['F9_input_GWh']-o['imported_kg']*1000/3.6e6)/.96
        else:delta=(o['imported_kg']+cap)*(cheap-5300/3.6e6)/.96
        for life in o['energy']:
            # Reapply published component exchange masses at the revised capital/placement intensity.
            cost=life['through_life_input_GWh']*(1+delta/o['initial_input_GWh'])
            load=life['lifetime_meter_GWh'];cross=None
            if earth:
                bal=-(o['initial_input_GWh']+delta);annual=o['meter_W']*o['availability']*8766/1e9
                for i,rep in enumerate(life['annual_exchange_GWh']):
                    job=annual*.99**(i%10)*(.96 if i and life['annual_exchange_GWh'][i-1] else 1)
                    if cross is None and bal<0 and bal+job>=0:cross=o['build_to_checkout_yr']+i-bal/job
                    bal+=job-rep*(1+delta/o['initial_input_GWh'])
            orows.append(dict(service=o['option'],years=life['service_yr'],load_GWh=load,net_GWh=load-cost,
                accepted_total_cost_GWh=cost,repayment_yr=cross,first_fill_imported_kg_per_kW=o['source_kg_per_commissioned_kW']))
    selected=arch['selected_energy_return']
    return dict(minimum_LOG_delivery_GWh_per_t=cheap*1000,first_LOG_delivery_GWh_per_t=first*1000,maximum_LOG_delivery_GWh_per_t=max(x['expected_energy_GWh_per_accepted_t'] for x in sorties),
        proposed_surface_contract_transport_only_GWh_lower_screen=(100000+sum(campaign['proposed_receipts_kg_by_year'].values()))*cheap,
        LOG_full_factory_alternatives=[{k:v for k,v in x.items() if k!='priced_flights'} for x in log['reference_factory_size_trade']],
        LOG_geometry=[dict(date=x['landing'],latlon=x['site']['site_deg'],sun_elevation_deg=x['site']['solar_elevation_deg']) for x in sorties],
        surface_at_LOG_cost=rows,orbital_at_LOG_cost=orows,ARCH_integrated_matched_service=selected,
        semantics='Best published accepted 10-tonne transfer intensity over four flights applied as a linear marginal proxy. No booking, repeatable scale economics or common landing site implied. ARCH matched dawn-dusk host is separate from 100 m feeder tests.')
