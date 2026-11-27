"""Named-customer economics. Cost scaling is screening, never a trajectory or a booked receipt."""
from r2_publish import *
def loadenv(r,route):
    if route.startswith('Near-Earth'):
        # Irradiance sensitivity includes terrestrial long-wave and conservatively thermalizes albedo.
        return env(1.,sec=(30.,160.),radsec=(60.,80.))
    return env(r)
def economics(t,r,route,interval=10.,fragile=False,life=25):
    rows=inventory(t);pk=packaging()
    wet=total(rows);ship=wet*(1+P['planning_mass_growth_fraction'])+total(pk)
    unitcost=route['initial_input_GWh']/route['installed_system_kg'] # includes upstream sensitivities, tug/acceptance in peer comparator
    unitimp=route['imported_kg']/route['installed_system_kg']
    earth=route['option'].startswith('Near-Earth')
    st=route['build_to_checkout_yr']
    purchased=sum(x['mass_kg']*x['import_fraction'] for x in rows)
    # Peer imports include the reference ship. Replace only the flown customer and generator SKUs.
    if earth: ancillary=0
    else: ancillary=max(0,unitimp-(route['_peer_precision_kg']/route['installed_system_kg']))
    def cost(kg,imp):
        # peer Earth option priced against average hardware. Add an incremental electronic-process allowance.
        return kg*unitcost+imp*P['imported_precision_extra_kWh_per_kg']/1e6
    def imports(kg,imp):return kg/.96 if earth else (ancillary*kg+imp)/.96
    spent=cost(ship,purchased);mass_import=imports(ship,purchased)
    drag={}
    annual_reboost=0
    if earth:
        dawn='dawn' in route['option']
        high='800 km' in route['option']
        rho=1e-13 if high or dawn else 2.e-12
        ram=route.get('_ram_m2',400)
        speed=(3.986e14/(6371000+(800e3 if high else (550e3 if dawn else 400e3))))**.5
        force=.5*rho*speed**2*2.2*ram
        annual_reboost=force*31557600/(24000*.8)
        # Allocate independent transport-stage equivalent initial cargo mass and its energy/imports.
        stage=ship*(.16 if high else (.08 if dawn else 0.))
        spent+=cost(stage,0);mass_import+=imports(stage,0)
        drag=dict(reference_density_kg_m3=rho,projected_area_m2=ram,force_N=force,reboost_xenon_kg_yr=annual_reboost,
             transfer_stage_cargo_equivalent_kg=stage,reference_capacity_N=2*4*550*.50*.8/24000,
             orbit_qualified=False)
    initial_cost=spent;initial_imp=mass_import
    events={};purchased_spares=0
    for x in rows:
        period=x['exchange_interval_yr']
        if x['subsystem']=='PV cassette':period=interval
        if period>=20 and x['subsystem']!='PV cassette':continue
        if period>=99:continue
        # Ground-to-commission time consumes calendar life of electronics, actuators and battery.
        first=max(1,int(math.floor(period-(st if x['subsystem']!='PV cassette' else 0))))
        step=first
        while step<life:
            events.setdefault(step,[0,0]);events[step][0]+=x['mass_kg'];events[step][1]+=x['mass_kg']*x['import_fraction']
            step+=max(1,int(math.floor(period-(st if x['subsystem']!='PV cassette' else 0))))
    # If 25 y is requested, renew 20-year hardware at year 20; buses undergo remanufacturing.
    if life>20:
        hull=[x for x in rows if x['exchange_interval_yr']>=20 and x['subsystem']!='PV cassette']
        events.setdefault(20,[0,0]);events[20][0]+=total(hull);events[20][1]+=sum(x['mass_kg']*x['import_fraction'] for x in hull)
    en=loadenv(r,route['option']);end=0.;cross=None
    series=[]; cumulative_input=spent
    for y in range(life):
        trip=y in events;year_in=0;year_imp=0
        if trip:
            sp,ip=events[y];gross=sp*1.18*1.18+28 # handling fixture + 18% packaging + growth
            year_in=cost(gross,ip);year_imp=imports(gross,ip);purchased_spares+=ip
            spent+=year_in;mass_import+=year_imp
        if earth:
            # Cargo reserves with one 28 kg refill fixture per two-year service and acceptance;
            # 400 km needs multiple gas visits per year because the 35 kg vessels are small.
            gas=annual_reboost
            n_fill=math.ceil(gas/25) if gas>12.5 else (.5 if gas else 0)
            gross=gas*1.4+n_fill*28
            c=cost(gross,gas)+gas*24000**2/(2*.50)/3.6e12
            im=imports(gross,gas)
            spent+=c;mass_import+=im;year_in+=c;year_imp+=im
        age=y%interval+.5
        # 1 m2 radiator unit hit process; failed tiles dark until inspection every 2 years.
        mu=min(1,(r/.65)**2)
        lost=math.ceil(156*(1-math.exp(-dust(r,mu)*((y%2)+.5)*P['compute_tile_fatal_probability'])))
        if y and y%2==0:
            exchange=min(156,math.ceil(156*(1-math.exp(-dust(r,mu)*2*P['compute_tile_fatal_probability']))))
            # Include active tile, electronics & clamp. Separate visit unless coincident with scheduled repair.
            mass=exchange*total([x for x in rows if x['name'] in ['Radiating tile faceplate','Emitter finish and dielectric','Tile ribs and keyed clips','Solid TIM and copper spreader','Compute package','Card SRAM local POL and board']])/156
            gross=mass*1.18**2+(0 if trip else 28)
            c=cost(gross,.35*mass);im=imports(gross,.35*mass)
            spent+=c;mass_import+=im;year_in+=c;year_imp+=im;trip=True
        b=thermo(t,en,age=age,stowed=st,fault_tiles=lost,fatal=1 if fragile else None)
        availability=route['availability']*P['rack_availability']*(1-(2/365.25 if trip else 0))
        output=b['eligible_load_W']*availability*HOURS/1e9
        prev=end;end+=output
        if cross is None and end>spent and output:cross=y+max(0,spent-prev)/output
        series.append(dict(year=y+1,load_GWh=end,input_GWh=spent,net_GWh=end-spent,EROI=end/spent,year_rail_kW=b['eligible_load_W']/1000,
            first_positive_yr_from_commissioning=cross,first_positive_yr_from_build=None if cross is None else st+cross,
            retired_and_replacement_freight_input_GWh=year_in,year_import_kg=year_imp,through_life_import_kg=mass_import,repair_visit=trip,
            isolated_tiles=lost,zero_freight_conditional=True))
    peak=thermo(t,en,stowed=st)['eligible_load_W']/1000
    return dict(option=route['option'],tech=t,r_AU=r,pv_exchange_yr=interval,age_stowed_yr=st,conditional_commissioned_kW=peak,
        initial_accepted_input_GWh=initial_cost,initial_accepted_import_kg=initial_imp,first_fill_customer_SKU_import_kg=purchased,drag_correction=drag,
        imported_kg_per_commissioned_kW=initial_imp/peak if peak else None,
        firm_delivered_W=0,firm_growth_kW_yr=0,spent_GWh_per_gross_kg=unitcost,source_route_installed_reference_kg=route['installed_system_kg'],
        imports_limited_commissioned_kW_per_year_before_retirements={str(tpy):peak*1000*tpy/initial_imp for tpy in [3,10,100]},
        imports_limited_kW_yr_with_full_20yr_service_booked={str(tpy):peak*1000*tpy/series[19]['through_life_import_kg'] for tpy in [3,10,100]},
        years=[series[i-1] for i in (5,10,20,25) if i<=life],annual=series)
def run(peers):
    m=peers['MERC']
    if 'orbital_freight_and_energy' not in m:raise ValueError('MERC route economics pending')
    routes=m['orbital_freight_and_energy']['comparison']
    for v in routes:v['_peer_precision_kg']=m['generator_recipe']['purchased_kg']+m['orbital_customer']['purchased_kg']
    routes=list(routes)
    earth=dict(routes[0]);earth['option']+='; 800 km transfer with refill'
    routes.append(earth)
    dawn=dict(routes[0]);dawn['option']+='; 550 km dawn-dusk with refill'
    hist=peers['dawn']['age_history']
    dawn['availability']=1-max(x['mean_eclipse_fraction'] for x in hist)
    dawn['_ram_m2']=max(x['mean_ram_area_m2'] for x in hist)
    routes.append(dawn)
    rows=[]
    for i,r in [(0,1.),(1,.387),(2,.387),(3,.55),(3,.65),(len(routes)-2,1.),(len(routes)-1,1.)]:
        for tech in ['Si','III-V','CIGS']:
            rows.extend(economics(tech,r,routes[i],interval) for interval in [10,20])
    rows.sort(key=lambda x:-x['years'][2]['net_GWh'])
    chosen=rows[0]
    stress=[economics(chosen['tech'],chosen['r_AU'],next(v for v in routes if v['option']==chosen['option']),i,fragile) for i,fragile in [(5,False),(15,False),(99,False),(20,True)]]
    put('selection',dict(named_load='100 kW compute rails; electricity, no unpaid excess generation credit',rank_metric='20-year lifetime net GWh; examine import burden, commissioning and growth independently',
        selected=chosen,ranked=rows,repair_trade=stress,peer_factory_growth={k:{key:v.get(key) for key in ['first_seed_commission','first_granddaughter_acceptance','net_factory_growth_pct_yr_to_granddaughter','accepted_surface_wings']} for k,v in m['seed_import_sweep'].items()},
        seed_debit_separate=m['full_campaign_surface_energy'],qualified_orbital_freight_kg_yr=m['qualified_mercury_to_ring_service_kg_yr'],
        cost_method='Scale peer initial accepted route expenditure by grown assembly plus actual shipping rack; add 700 kWh per kg of precision hardware. Repeat per service visit. Conditional marginal kit, no credit for unfunded seed, suitable trajectory unavailable.'),
    )
    return chosen
if __name__=='__main__':run(capture())
