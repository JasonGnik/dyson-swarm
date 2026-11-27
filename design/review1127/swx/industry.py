"""Independent resource-by-cohort calculation. Capacity, service manifests and yields are project inputs."""
import math
from collections import Counter
import numpy as np
from scipy.optimize import brentq
from common import data, save, U

MERC=data('mercury/out/mercury.json')['reference']
R2=data('mercury/out/mercury_r2.json')
TERMINAL=data('massdriver/out/massdriver.json')['mercury']
P=MERC['reference_parameters']
L=3.828e26


def budgets(case,yard):
    plant=MERC['selected_districts'][case]
    service=MERC['customer_energy'][case]
    reg=case=='regional'
    port=P['transport_capital_kg_per_district']
    precursor=(plant['nonlocal_kg']+.30*port)*P['precision_embodied_MJ_kg']
    rebuild=plant['factory_MJ_per_copy']+port*P['machine_MJ_kg']
    invested=rebuild+precursor+(precursor/P['precision_embodied_MJ_kg']*P['regional_precision_MJ_kg'] if reg else 0)
    cap=[plant[k] for k in ['available_dry_shop_kg_yr','available_excavation_kg_yr','available_refinery_kg_yr','available_MJ_yr','available_web_m2_yr']]+[yard]
    ore=plant['ore_kg_per_copy']+8*port
    machines=[plant['district_kg']+port,ore+plant['civil_movement_kg_per_copy'],ore,rebuild+(0 if reg else precursor),plant['surface_PV_m2'],0]
    if not reg:
        cap.append(plant['accepted_compute_packages_yr'])
        machines.append(1e5)
    loads={}
    for row in service['manifest_by_service_age']:
        acceptance=row['acceptance']
        energy=row['local_factory_and_terminal_MJ' if reg else 'local_if_entire_supply_chain_MJ']
        physical=[row['expected_shop_kg'],row['expected_feed_kg'],row['expected_refinery_feed_kg'],energy/acceptance,row['expected_web_m2'],row['surface_departure_cargo_kg']/acceptance]
        if not reg:physical.append(row['compute_packages'])
        loads[row['age_yr']]=np.array(physical)
    return np.array(cap),np.array(machines),loads,invested


def fleet_cash(case,D,yard):
    caps,build,loads,capital=budgets(case,yard)
    service=MERC['customer_energy'][case]
    age_cost=service['manifest_by_service_age']
    d=2**(1/D)
    copy=(d-1)+P['annual_overhaul_mass_fraction']
    resources=sum(load/d**age for age,load in loads.items())
    starts=min((caps-copy*build)/resources)
    if starts<=0:return -1e9
    annual_output=sum(h['delivered_GWh']/d**(service['dispatch_to_load_yr']+h['service_age_yr']-.5) for h in service['age_history'])
    annual_inputs=sum(h['expected_total_GWh']/d**h['age_yr'] for h in age_cost)
    return annual_output-annual_inputs-copy*capital/(3.6e6*starts)


def simulate(case,D,yard,bounded=True):
    cap,build,loads,_=budgets(case,yard)
    plant=MERC['selected_districts'][case]
    service=MERC['customer_energy'][case]
    site_limit=int(4*math.pi*2439700**2*P['surface_development_fraction']/(plant['surface_km2']*1e6))
    rule=P['annual_overhaul_mass_fraction']
    ore_left=R2['material_inventory']['planning_accessible_ore_kg']-plant['ore_kg_per_copy']
    receipts=service['manifest_by_service_age']
    cruise={h['age_yr']:h['SEP_MJ']/h['acceptance'] for h in receipts}
    cruise_surplus=service['cruise_available_MJ_per_new_accepted_start']-cruise[0]
    lag=math.ceil(service['dispatch_to_load_yr'])
    sites=1.; generations=[]; first_year=None; exceeded=None; peak=(0,0)
    dates={str(f):None for f in [1e-6,.001,.01,.1]}
    yearly=[]
    for i in range(6000):
        year=P['plant_start_year']+1+i
        if bounded:sites=max(0,min(sites,ore_left/(rule*build[2])))
        if sites<1e-7 and i>lag+20:break
        budget=cap*sites
        added=(2**(1/D)-1)*sites
        if bounded:
            budget[2]=min(budget[2],max(0,ore_left))
            added=max(0,min(added,site_limit-sites,budget[2]/build[2]-sites*rule))
        rest=np.maximum(0,budget-(sites*rule+added)*build)
        spares=np.zeros_like(cap)
        cruise_spares=0.
        for age,vector in loads.items():
            if 0<age<=i:
                spares+=generations[-age]*vector
                cruise_spares+=generations[-age]*cruise[age]
        live=spares>0
        coverage=min(1.,min(rest[live]/spares[live],default=1.))
        starts=max(0,min((rest-coverage*spares)/loads[0]))
        if cruise_spares>0:coverage=min(coverage,starts*cruise_surplus/cruise_spares)
        for age in loads:
            if 0<age<=i:generations[-age]*=coverage
        generations.append(starts)
        used=(sites*rule+added)*build+coverage*spares+starts*loads[0]
        assert np.all(used<=budget+np.maximum(1,budget)*1e-8)
        ore_left-=used[2]
        active=sum(generations[max(0,i-lag-19):i-lag+1]) if i>=lag else 0.
        fraction=active*MERC['article']['intercept_W']/L
        for f in dates:
            if dates[f] is None and fraction>=float(f):dates[f]=year
        if active>0 and first_year is None:first_year=year
        if active>peak[0]:peak=(active,year)
        if exceeded is None and sites and used[5]/sites>TERMINAL['annual_gross_kg']+1:exceeded=year
        if i==0:first_starts=starts
        yearly.append(active)
        sites+=added
        if not bounded and fraction>.1:break
    mean=service['lifetime_delivered_GWh']*1e9/(8766*20)
    return dict(first_dispatch_pairs=first_starts,first_active=first_year,peak_live=peak[0],peak_year=peak[1],
                peak_compute_TW=peak[0]*mean/1e12,first_over_studied_port=exceeded,dates=dates)


def infrastructure():
    station=data('moon/out/parts.json')
    industrial=data('moon/out/industrial.json')
    pilot=sum(row['count']*row['kg_each'] for row in station['parts'])
    campus=sum(r['per_campus']*r['kg_each'] for r in industrial['parts_per_campus'])
    depot=sum(r['per_campus']*r['kg_each'] for r in industrial['depot_parts_per_campus'])
    process=industrial['process_per_campus']
    hours=industrial['nominal_year_per_campus']['hours']
    phases={}
    for key,v in industrial['phases'].items():
        r=v['reference_design'];n=r['campuses']
        h=n*hours['processing'];total_h=n*(hours['processing']+hours['witness'])
        products={k:v*h for k,v in process['product_kg_h'].items()}
        feed=total_h*sum(process['feed_kg_h'].values())
        makeup=total_h*sum(process['imported_makeup_kg_h'].values())
        waste=total_h*sum(process['waste_kg_h'].values())
        quarantine=n*hours['witness']*sum(process['product_kg_h'].values())
        residual=feed+makeup-waste-quarantine-sum(products.values())
        assert abs(residual)<1e-7 and abs(pilot+n*campus-r['surface_installed_hardware_kg'])<1e-6
        wing_count=sum(p['per_campus'] for p in industrial['parts_per_campus'] if p['article']=='Wing and tracker')
        local_power=(20+n*wing_count)*15*.25*3.828e26/(4*math.pi*149597870700**2)
        assert abs(local_power/1000-r['site_total_generation_kW'])<1e-5
        phases[key]=dict(local_PV_kW=local_power/1000,surface_kg=pilot+n*campus,depot_kg=n*depot,production_kg_year=products,
             raw_feed_kg_year=feed,balance_kg_year=residual,cell_area_m2_year=h*process['fab_good_m2_h'],
             outside_annual_process_makeup_kg=makeup,annual_wear_import_kg=r['annual_wear_and_capital_replacement_import_allowance_kg'],
             makeup_and_wear_minus_receipts_kg_year=makeup+r['annual_wear_and_capital_replacement_import_allowance_kg']-r['freight']['reference_received_kg_yr'])
    logistics=data('logistics/out/logistics.json')
    leg=logistics['mercury_sorties'][0]
    manifest=data('logistics/out/seed_manifest.json')
    seed=next(x for x in logistics['reference_factory_size_trade'] if x['target_t']==100)
    rep=data('mercury/out/replication.json')['central']
    gene=[e['year'] for e in rep['genealogy'] if e['event']!='assembled; trials pending']
    recipe=R2['plant_recipe_per_100t'];local=sum(recipe['local_finished_kg'].values())
    interval=gene[2]-gene[0]
    return dict(moon_pilot_kg=pilot,moon_margin_kg=station['landed_budget_kg']-pilot,campus_kg=campus,phases=phases,
        workshop=dict(events=Counter(event['type'] for event in leg['assembly']['events']),
            payload_kg=sum(r['count']*r['each_kg'] for r in manifest['net_industrial']),
            LEO_t=leg['assembly']['assembled_LEO_t'],manifest_to_LEO_t=leg['assembly']['imported_manifest_to_LEO_t'],
            test_date=leg['workcell_test'],alternative_seed_flights=sum(x['launches'] for x in seed['priced_flights']),
            seed_all_on_site=max(x['checkout'] for x in seed['priced_flights'])),
        replication=dict(accepted_genealogy=gene,local_kg=local,imports_kg=100000-local,ore_kg=recipe['feed_kg'],
            lineage_interval_yr=(gene[2]-gene[0])/2,net_three_unit_CAGR=3**(1/interval)-1,
            realized_doubling_yr=interval*math.log(2)/math.log(3),
            founder_to_district_ideal_doublings=math.log2(110000/100),
            maximum_interval_for_2150_from_2073_yr=(2150-2073)/math.log2(110000/100),
            regional_25yr_ideal_installed_t_in_2150=100*2**((2150-2073)/25),
            average_doubling_from_2057_workshop_yr=93/math.log2(110000/10)))


def main():
    out=infrastructure();growth={}
    for case,D in [('regional',25),('all_local',40)]:
        growth[case]={}
        for label,yard in [('published',4e7),('studied_port',TERMINAL['annual_gross_kg'])]:
            entry=simulate(case,D,yard)
            entry['flow_positive_above_D_yr']=brentq(lambda y:fleet_cash(case,y,yard),5,200)
            entry['flow_net_GWh_per_start']=fleet_cash(case,D,yard)
            growth[case][label]=entry
        growth[case]['unlimited']=simulate(case,D,4e7,False)['dates']
        assert growth[case]['unlimited']==MERC['growth'][case][f'{D}yr_unconstrained']['dates']
        assert abs(growth[case]['published']['flow_positive_above_D_yr']-MERC['positive_energy_thresholds'][case]['fleet_flow_positive_above_doubling_yr'])<.001
    out['growth']=growth
    cash={}
    for case in ['regional','all_local']:
        service=MERC['customer_energy'][case]
        bookings={e['age_yr']:e for e in service['manifest_by_service_age']}
        input_GWh=sum((e['local_factory_and_terminal_MJ']+e['specialty_and_gas_production_MJ']+e['regional_delivery_MJ']+e['SEP_MJ'])/e['acceptance']/3.6e6 for e in bookings.values())
        balance=0.;first=None;total_work=0.
        for age in range(20):
            if age in bookings:balance-=bookings[age]['expected_total_GWh']
            work=.1*8.766*.85*.992**(age%10)*(.96 if age and age in bookings else 1)
            if balance<0<=balance+work and first is None:first=service['dispatch_to_load_yr']+age-balance/work
            total_work+=work;balance+=work
        assert abs(input_GWh-service['lifetime_cost_GWh'])<1e-9
        cash[case]=dict(input_GWh=input_GWh,work_GWh=total_work,payback_dispatch_years=first)
    out['lifecycle']=cash
    out['terminal_GWh_year']=(U.Quantity(TERMINAL['annual_gross_kg'],'kg/year')*U.Quantity(45,'MJ/kg')).to('GWh/year').m
    save('industry.json',out)

if __name__=='__main__':main()
