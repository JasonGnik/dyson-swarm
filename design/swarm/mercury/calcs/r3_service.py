"""Named-load service and mass/energy on both sides of the interplanetary transfer."""
import math
from r3_industry import article

# A one-way industrial cargo stage shares the active generator during cruise. These are
# conventional deep-space systems; wet tanks scale with propellant and are paid per delivery.
TUG=[('electric propulsion heads and gimbals',95,'ceramic discharge channels, bought magnets and valves','four 0.60 x 0.55 x 0.65 m units'),
     ('power processors and input harness',140,'Al heat sinks, supplied power electronics','four 0.8 x 0.6 x 0.45 m bays'),
     ('cruise radiator and manifolds',150,'Al panels, bought valves and fluid','three 5 x 3 m two-sided panels'),
     ('carrier frame and service avionics',90,'Al structure, supplied sensors and controls','3.4 x 1.7 x 1.5 m')]
def metered_work_GWh(demand_W, available_rail_W, available_fraction, hours):
    """Customer energy after electrical/thermal limits and operational downtime."""
    if min(demand_W, available_rail_W, hours) < 0 or not 0 <= available_fraction <= 1:
        raise ValueError("Invalid service power, time or availability fraction")
    return min(demand_W, available_rail_W) * available_fraction * hours / 1e9


def service(p,parts,host,pack,r2,grade,recovery,case='regional',route='bulk_service',dv=None,propellant='Xe'):
    all_rows=parts['parts']+host['parts'];recipes=pack['material_recipes']
    mass=parts['mass_kg']+host['host_increment_kg'];sec=365.25*86400
    cost_rate=r2['dated_energy_and_manifests']['minimum_LOG_delivery_GWh_per_t']*3600
    epochs=[]
    for yr in range(20):
        rows=all_rows if yr==0 else [i for i in all_rows if yr%i['exchange_interval_yr']==0]
        if not rows:continue
        a=article(rows,recipes,grade,recovery,p);fraction=a['mass_kg']/mass
        racks=pack['packaging_kg']*fraction
        sail_area=100000*fraction if route=='sail_finish' else 0
        sail_kg=.030*sail_area+(700*fraction if sail_area else 0)
        dry_fixed=sum(t[1] for t in TUG)*fraction+sail_kg
        exhaust=(p['exhaust_km_s'] if propellant=='Xe' else 24)*1000;z=math.expm1((3 if sail_area else dv or p['electric_transfer_dv_km_s'])*1000/exhaust)
        gas=z*(a['mass_kg']+racks+dry_fixed)/(1-.15*z)
        tug=dry_fixed+.15*gas
        gross=a['mass_kg']+racks+tug+gas
        eff=p['propulsion_efficiency'] if propellant=='Xe' else .40
        stage_energy=gas*exhaust**2/(2*eff)/1e6
        cruise=max(p['transfer_years_minimum'],stage_energy*1e6/(p['transit_electric_kW']*fraction*1000*p['transit_power_duty']*sec))
        sail_years=0
        if sail_area:
            sunlight=1361/.65**2
            force=1.8*sunlight*sail_area/299792458*.25
            sail_years=(a['mass_kg']+racks+tug)*10000/force/sec
            cruise+=sail_years
        # The return route is unbooked. No free packaging or stage mass recovery.
        dry_support=tug+racks;extra_gas=0;regional_support=.50*(tug-sail_kg)+.75*sail_kg+.10*racks;plant_ore=dry_support*8
        if route=='chemical_parking':
            # LOG's system-level ascent commodity bill normalised to delivered payload.
            chem=p['chemical_reference']
            dry_stage=gross*chem['stage_dry_t']/chem['downstream_t']
            process=gross*chem['power_to_produce_MWh']*3.6/chem['downstream_t']
            extra_gas=gross*chem['surface_water_processed_t']/chem['downstream_t']
            dry_support+=dry_stage;regional_support+=dry_stage*.50;plant_ore+=dry_stage*8
        else:process=gross*p['terminal_surface_service_MJ_kg']
        shop=a['mass_kg']-sum(i['mass_kg'] for i in rows if i['material']=='Xe')+dry_support
        local=a['local_fabrication_MJ']+dry_support*p['machine_MJ_kg']+process
        purchased_gas=gas if propellant=='Xe' else 0
        if propellant=='Mg':
            # Separate reduction batch; taking no free metal from a booked copy's residue is conservative.
            extra_ore=gas/(grade['Mg']*recovery['Mg']*.90)
            plant_ore+=extra_ore
            local+=2.6*extra_ore+gas*75/.90
        precision=a['precision_production_MJ']+regional_support*p['precision_embodied_MJ_kg']+(purchased_gas+extra_gas)*p['regional_propellant_MJ_kg']
        supplied=a['regional_kg']+regional_support+purchased_gas+extra_gas
        regional_trip=supplied*p['regional_precision_MJ_kg'] if case=='regional' else 0
        eta=p['minimum_acceptance']*p['transfer_survival']
        total=(local+precision+regional_trip+stage_energy)/eta
        epochs.append(dict(age_yr=yr,article=a,service_mass_fraction=fraction,packaging_kg=racks,stage_dry_kg=tug,
              sail_area_m2=sail_area,sail_hardware_kg=sail_kg,sail_characteristic_travel_years=sail_years,compute_packages=sum(i['count'] for i in rows if i['name']=='Compute package')/eta,cruise_propellant_kg=gas,surface_departure_cargo_kg=gross,acceptance=eta,transfer_yr=cruise,
              local_factory_and_terminal_MJ=local,local_if_entire_supply_chain_MJ=local+precision,
              specialty_and_gas_production_MJ=precision,regional_delivery_MJ=regional_trip,SEP_MJ=stage_energy,
              surface_port_electric_MJ=process,extra_water_for_chemical_route_kg=extra_gas,
              expected_total_GWh=total/3.6e6,expected_nonlocal_kg=supplied/eta if case=='regional' else 0,
              specialty_and_fluids_kg_if_manufactured_on_Mercury=supplied/eta,
              expected_shop_kg=shop/eta,expected_feed_kg=(plant_ore+a['bulk_ore_kg'])/eta,
              expected_refinery_feed_kg=(plant_ore+a['bulk_ore_kg'])/eta,
              expected_web_m2=(parts['area_m2']*sum(i['mass_kg'] for i in rows if i['name']=='Diced active cells')/
                 next(i['mass_kg'] for i in all_rows if i['name']=='Diced active cells'))/eta))
    initial=epochs[0]
    # Allow each new generator enough energy/time to haul its share of all later spare
    # consignments in a constant-size booked fleet. Their power is never generated by the spares.
    required_years=sum(x['SEP_MJ'] for x in epochs)/(p['transit_electric_kW']*.001*p['transit_power_duty']*sec)
    portfolio_years=max(initial['transfer_yr'],required_years*(1+1e-10))
    lag=portfolio_years+p['checkout_years']
    # New outbound customer generators share cruise power with co-manifested service parts.
    cruise_budget_MJ=p['transit_electric_kW']*.001*p['transit_power_duty']*sec*portfolio_years/initial['acceptance']
    initial_debt=initial['expected_total_GWh']; balance=-initial_debt;cross=None;annual=[];out=0
    for yr in range(20):
        due=next((x for x in epochs if x['age_yr']==yr),None)
        if yr and due:balance-=due['expected_total_GWh']
        available_rail = parts['P_named_load_W'] * p['annual_efficiency_retention']**(yr%10)
        availability = p['buyer_duty'] * (.96 if yr and due else 1)
        work = metered_work_GWh(parts['P_named_load_W'], available_rail, availability, 8766)
        if cross is None and balance<0<=balance+work:cross=lag+yr-balance/work
        out+=work;balance+=work;annual.append(dict(service_age_yr=yr+1,delivered_GWh=work,cumulative_net_GWh=balance))
    all_in=sum(e['expected_total_GWh'] for e in epochs)
    made=sum(e['specialty_and_fluids_kg_if_manufactured_on_Mercury'] for e in epochs)
    max_earth=max(0,(out-all_in)*3.6e6/cost_rate)
    return dict(sourcing=case,transport=route,transfer_propellant=propellant,load=parts['named_load'],named_peak_kW=parts['P_named_load_W']/1000,
        cruise_available_MJ_per_new_accepted_start=cruise_budget_MJ,stages=TUG,manifest_by_service_age=epochs,age_history=annual,lifetime_delivered_GWh=out,lifetime_cost_GWh=all_in,
        lifetime_net_GWh=balance,service_energy_return=out/all_in,payback_from_dispatch_years=cross,dispatch_to_load_yr=lag,
        specialty_and_consumables_through_life_kg=made,regional_kg_per_initial_commissioned_kW=initial['expected_nonlocal_kg']/(parts['P_named_load_W']/1000),
        max_extra_Earth_kg_through_life_at_LOG_price=max_earth,critical_Earth_fraction_of_specialty_flow=max_earth/made)
