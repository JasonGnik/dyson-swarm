"""District capacity and time-dependent deliveries with 20-year product retirement."""
import math
import numpy as np

def run(p,plant,service,col,r2,D,cap=True,start=None,years=6000):
    seconds=365.25*86400;epoch=p['plant_start_year'] if start is None else start
    growth=math.log(2)/D
    capacity={'shop':plant['available_dry_shop_kg_yr'],'mining':plant['available_excavation_kg_yr'],
        'refinery':plant['available_refinery_kg_yr'],'surface_energy':plant['available_MJ_yr'],
        'web':plant['available_web_m2_yr'],'yard':p['terminal_capacity_kg_yr']}
    machine={'shop':plant['district_kg']+p['transport_capital_kg_per_district'],'mining':plant['ore_kg_per_copy']+plant['civil_movement_kg_per_copy']+p['transport_capital_kg_per_district']*8,
       'refinery':plant['ore_kg_per_copy']+p['transport_capital_kg_per_district']*8,'surface_energy':plant['factory_MJ_per_copy']+p['transport_capital_kg_per_district']*p['machine_MJ_kg'],'web':plant['surface_PV_m2'],'yard':0}
    nonlocal_capital=plant['nonlocal_kg']+.30*p['transport_capital_kg_per_district']
    precursor=nonlocal_capital*p['precision_embodied_MJ_kg']
    installed_energy=machine['surface_energy']+precursor+(nonlocal_capital*p['regional_precision_MJ_kg'] if service['sourcing']=='regional' else 0)
    if service['sourcing']=='all_local':machine['surface_energy']+=precursor
    ages={e['age_yr']:e for e in service['manifest_by_service_age']}
    def resources(e):
        energy=e['local_if_entire_supply_chain_MJ'] if service['sourcing']=='all_local' else e['local_factory_and_terminal_MJ']
        return dict(shop=e['expected_shop_kg'],mining=e['expected_feed_kg'],refinery=e['expected_refinery_feed_kg'],
                    surface_energy=energy/e['acceptance'],web=e['expected_web_m2'],
                    yard=e['surface_departure_cargo_kg']/e['acceptance'])
    loads={age:resources(e) for age,e in ages.items()}
    if 'accepted_compute_packages_yr' in plant:
        capacity['compute_packages']=plant['accepted_compute_packages_yr']
        machine['compute_packages']=100000  # control and metrology devices reserved per daughter (equivalent die slots)
        for age,e in ages.items():loads[age]['compute_packages']=e['compute_packages']
    cruise_by_age={a:e['SEP_MJ']/e['acceptance'] for a,e in ages.items()}
    surplus_cruise=service['cruise_available_MJ_per_new_accepted_start']-cruise_by_age[0]
    assert surplus_cruise>=0

    max_new=min(.80*capacity[k]/machine[k] for k in capacity if machine[k]>0)-p['annual_overhaul_mass_fraction']
    max_new=max(0,max_new)
    # One-year batches launch at year's end. All spares travel with the same lead as new kits.
    lag=math.ceil(service['dispatch_to_load_yr'])
    max_sites=max(1,math.floor(4*math.pi*2439700**2*p['surface_development_fraction']/(plant['surface_km2']*1e6)))
    reserve=r2['material_inventory']['planning_accessible_ore_kg']
    fvalues=(1e-6,1e-3,1e-2,.1);dates={str(f):None for f in fvalues}
    history=[];units=[];used=plant['ore_kg_per_copy'];sites=1.;first=None;min_slack=1
    for step in range(years+1):
        want=math.expm1(growth)
        add=min(want,max_new)
        if cap:add=min(add,max(0,max_sites/sites-1))
        overhaul=p['annual_overhaul_mass_fraction']
        # Preserve production feasibility if ore stock is exhausted.
        resources_year={k:v*sites for k,v in capacity.items()}
        if cap:
            resources_year['refinery']=min(resources_year['refinery'],max(0,reserve-used))
            add=min(add,max(0,resources_year['refinery']/sites/machine['refinery']-overhaul))
        requested=sites*(add+overhaul)
        if machine['refinery']*requested>resources_year['refinery']+1:
            # No full operating maintenance budget. Retire works without available overhaul.
            supported=resources_year['refinery']/(machine['refinery']*overhaul)
            sites=min(sites,supported);add=0;requested=sites*overhaul
            resources_year={k:min(resources_year[k],v*sites) for k,v in capacity.items()}
        free={k:max(0,v-requested*machine[k]) for k,v in resources_year.items()}
        # Batches supported to their next anniversary. Cull the unsupported fraction,
        # so out-of-stock repair and customer delivery do not coexist.
        debt={k:sum(units[step-age]*l[k] for age,l in loads.items() if age and step>=age) for k in free}
        fill=min([1]+[free[k]/v for k,v in debt.items() if v>0])
        new=max(0,min((free[k]-debt[k]*fill)/v for k,v in loads[0].items() if v>0))
        spare_cruise=sum(units[step-age]*v for age,v in cruise_by_age.items() if age and step>=age)
        if spare_cruise:fill=min(fill,new*surplus_cruise/spare_cruise)
        if fill<1:
            for age in loads:
                if age and step>=age:units[step-age]*=fill
        charged={k:requested*machine[k]+fill*debt[k]+new*loads[0][k] for k in free}
        min_slack=min(min_slack,min((resources_year[k]-charged[k])/max(1,resources_year[k]) for k in free))
        if not first:first=dict(gross_copy_equivalent_per_year=requested,accepted_pair_equivalents_dispatched=new,
             bottleneck=min((free[k]/v,k) for k,v in loads[0].items() if v>0)[1],
             work_by_resource=charged,resource_limits=dict(capacity))
        used+=charged['refinery'];units.append(new)
        active=sum(units[max(0,step-lag-19):step-lag+1]) if step>=lag else 0
        f=active*col['P_sun_intercepted_W']/3.828e26
        for target in fvalues:
            if f>=target and dates[str(target)] is None:dates[str(target)]=epoch+step+1
        history.append(dict(year=epoch+step+1,districts=sites,dispatched_pair_equivalents=new,active_pairs=active,
             captured_fraction=f,processed_ore_kg=used,accepted_surface_freight_kg=charged['yard'],working_factory_mass_kg=sites*plant['district_kg'],captured_power_W=active*col['P_sun_intercepted_W'],commissioned_generators_per_yr=units[step-lag] if step>=lag else 0,maintenance_service_fraction=fill))
        sites+=sites*add
        if (not cap and f>.11) or (cap and sites<1e-9 and step>lag+20 and active==0):break
    initial=service['manifest_by_service_age'][0]
    # Chase each portfolio dollar with an energy debit for the industrial reinvestment share.
    # Under exponential growth age-a spare demand/new cohorts decreases by factor (1+g)^-a.
    actual_g=min(growth,math.log1p(max_new))
    gross_copies=math.expm1(actual_g)+p['annual_overhaul_mass_fraction']
    steady_rate=max(0,min((capacity[k]-gross_copies*machine[k])/
        sum(l[k]*math.exp(-actual_g*age) for age,l in loads.items()) for k in capacity if loads[0][k]>0))
    reinvest=installed_energy*gross_copies/steady_rate/3.6e6 if steady_rate>1e-9 else None
    annualized_input=sum(x['expected_total_GWh']*math.exp(-actual_g*x['age_yr']) for x in service['manifest_by_service_age'])
    annualized_work=sum(x['delivered_GWh']*math.exp(-actual_g*(service['dispatch_to_load_yr']+x['service_age_yr']-.5)) for x in service['age_history'])
    growing_net=annualized_work-annualized_input-reinvest if reinvest is not None else None
    mass_for_earth=nonlocal_capital*gross_copies/steady_rate if steady_rate else None
    return dict(contemporaneous_fleet_net_GWh_per_current_annual_start=growing_net,calendar_mean_load_GWh_per_current_annual_start=annualized_work,calendar_service_inputs_GWh_per_current_annual_start=annualized_input,allocated_factory_specialty_kg_per_new_article=mass_for_earth,installed_replacement_energy_MJ=installed_energy,requested_doubling_yr=D,realized_early_doubling_yr=math.log(2)/actual_g if actual_g>0 else None,
        copy_only_max_fractional_new_capacity_per_year=max_new,max_developed_sites=max_sites if cap else None,
        land_and_ore_caps=cap,first_operating_year=first,dates=dates,peak_capture=max(row['captured_fraction'] for row in history),
        peak_working_districts=max(row['districts'] for row in history),minimum_relative_resource_slack=min_slack,
        early_exponential_service_starts_per_district_yr=steady_rate,
        reinvestment_GWh_per_new_service_pair=reinvest,net_GWh_per_life_including_reinvestment=service['lifetime_net_GWh']-reinvest if reinvest is not None else None,
        history=history)
