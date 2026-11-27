"""Calculate R3 without regenerating or editing any R2 evidence."""
import hashlib
import json
import math
from pathlib import Path
from collections import Counter
import model as old
from r3_industry import plant,power_park,clean_works
from scipy.optimize import brentq
from r3_service import service
from r3_growth import run as simulate
BASE=Path(__file__).resolve().parents[1]
def source(path):
    raw=path.read_bytes()
    return json.loads(raw),hashlib.sha256(raw).hexdigest()
def write(name,obj):
    path=BASE/'out'/name;tmp=path.with_suffix('.next');old.save_json(tmp,obj);tmp.replace(path)
def run():
    files={'r2':'mercury/out/mercury_r2.json','r2parts':'mercury/out/parts.json','industrial':'collector/out/industrial_generator.json','localization':'collector/out/industrial_localization.json','host':'collector/out/hosts.json','stow':'collector/out/assembly_details.json','LOG':'logistics/out/logistics.json','Moon':'moon/out/moon.json','ARCH':'architecture/out/architecture.json'}
    data={};stamps={}
    for name,path in files.items():data[name],stamps[path]=source(BASE.parent/path)
    p=old.load_params(BASE/'params.yaml')['round3']
    p['chemical_reference']=data['LOG']['mercury_to_ring']['surface_chemical_exporter']
    r2=data['r2'];col=data['industrial'];host=data['host'];pk=data['stow']
    # Industrial R3 has a heavier, locally substituted reference article inside a distinct current-grade product.
    raw_grade=col;localization=data['localization']['reference']
    if raw_grade['revision']=='r3':
        assert math.isclose(raw_grade['reference_mass_kg'],localization['mass_kg'])
        col={**raw_grade,**{k:localization[k] for k in ('mass_kg','dry_mass_kg','propellant_kg','parts')}}
    hardware=pk;ordinal=hardware['rack_count'];unit_rack=hardware['packaging_kg']/ordinal
    max_payload=hardware['shipping_mass_limit_kg_per_rack']-unit_rack
    generator_racks=math.ceil(col['mass_kg']*1.18/max_payload);host_racks=math.ceil(host['host_increment_kg']*1.18/max_payload)
    pk={**pk,'rack_count':generator_racks+host_racks,'packaging_kg':unit_rack*(generator_racks+host_racks)}
    pk['gross_cargo_mass_kg']=pk['packaging_kg']+col['mass_kg']+host['host_increment_kg']
    pk['material_recipes']={**pk['material_recipes'],'Mg':{'Mg':1},'Hall':{'Fe':.46,'Al':.18,'Cu':.13,'ceramics':.20,'other_electronics':.03},'water':{'H':.1119,'O':.8881},'emitter':{'W':.55,'Al':.23,'O':.19,'other_electronics':.03}}
    factory=plant(p,r2,data['r2parts'])
    def svc(case='regional',route='bulk_service',dv=None,propellant='Mg'):return service(p,col,host,pk,r2,old.grade,old.recovery,case,route,dv,propellant)
    scenarios={k:svc(k) for k in ('all_local','regional')}
    logistics={'sail_finish':svc(route='sail_finish'),'xenon':svc(propellant='Xe'),'chemical_parking':svc(route='chemical_parking'),'SEP_high_delta_v':svc(dv=20),'SEP_low_delta_v':svc(dv=10)}
    growth={};hist={};sensitivity={};parks_trade={};selected={};crossings={}
    def solve(f,serv,D):
        return simulate(p,f,serv,col,r2,D,False,years=0)
    def boundary(f,serv,key):
        def margin(D):return solve(f,serv,D)[key]
        if margin(2000)<=0:return None
        return 1 if margin(1)>=0 else brentq(margin,1,2000)
    def configuration(case,n):
        f=power_park(factory,r2,n)
        return clean_works(f,r2) if case=='all_local' else f
    for case,serv in scenarios.items():
        cached=[]
        for n in [0,1,2,4,8,12,16,24,32]:
            f=configuration(case,n)
            cut=boundary(f,serv,'contemporaneous_fleet_net_GWh_per_current_annual_start')
            cached.append(dict(parks=n,factory_t=f['district_kg']/1000,
                lifetime_positive_above_doubling_yr=boundary(f,serv,'net_GWh_per_life_including_reinvestment'),
                fleet_flow_positive_above_doubling_yr=cut))
        parks_trade[case]=cached
        # Earliest energy-positive growing economy among the tested investments.
        viable=[v for v in cached if v['fleet_flow_positive_above_doubling_yr'] is not None]
        threshold=min(v['fleet_flow_positive_above_doubling_yr'] for v in viable)
        winner=min((v for v in viable if v['fleet_flow_positive_above_doubling_yr']<=threshold+.02),key=lambda v:v['factory_t'])
        selected[case]=configuration(case,winner['parks']);crossings[case]=winner
    base=factory
    for case,serv in scenarios.items():
        growth[case]={}
        factory=selected[case]
        operating_interval=math.ceil(crossings[case]['fleet_flow_positive_above_doubling_yr']/5)*5+5
        for D in dict.fromkeys(p['seed_doubling_years']+[operating_interval]):
            for cap in [True,False]:
                tag=f"{D}yr_{'bounded' if cap else 'unconstrained'}"
                g=simulate(p,factory,serv,col,r2,D,cap)
                hist[case+'_'+tag]=g.pop('history');growth[case][tag]=g
        sensitivity[case]=[]
        for D in sorted(set([2,3,5,10,20,50,100,operating_interval])):
            g=simulate(p,factory,serv,col,r2,D,False,years=1)
            net=g['net_GWh_per_life_including_reinvestment'];nonlocal_mass=serv['specialty_and_consumables_through_life_kg']+g['allocated_factory_specialty_kg_per_new_article']
            # Includes all kit, packaging, tug and expended reaction mass plus repeated machinery.
            total=sum((x['surface_departure_cargo_kg']+x['extra_water_for_chemical_route_kg'])/x['acceptance'] for x in serv['manifest_by_service_age'])+g['allocated_factory_specialty_kg_per_new_article']/( (factory['nonlocal_kg']+.30*p['transport_capital_kg_per_district'])/(factory['district_kg']+p['transport_capital_kg_per_district']))
            freight=r2['dated_energy_and_manifests']['minimum_LOG_delivery_GWh_per_t']/1000
            extra=max(0,net/freight)
            flow=g['contemporaneous_fleet_net_GWh_per_current_annual_start']
            flow_specialty=sum(e['specialty_and_fluids_kg_if_manufactured_on_Mercury']*math.exp(-math.log(2)/g['realized_early_doubling_yr']*e['age_yr']) for e in serv['manifest_by_service_age'])+g['allocated_factory_specialty_kg_per_new_article']
            sensitivity[case].append(dict(doubling_request_yr=D,doubling_realized_yr=g['realized_early_doubling_yr'],net_GWh_no_Earth=net,
                through_life_plus_factory_specialty_kg=nonlocal_mass,total_mass_basis_kg=total,additional_Earth_kg_to_break_even=extra,
                maximum_Earth_share_of_specialty=min(1,extra/nonlocal_mass),minimum_non_Earth_share_of_total_mass=max(0,1-extra/total),
                contemporaneous_net_GWh_per_current_start=flow,fleet_flow_max_new_Earth_kg=max(0,flow/freight),fleet_flow_max_Earth_share_of_specialties=max(0,min(1,flow/freight/flow_specialty)),viable_with_zero_Earth=net>0))
    selected_D={case:math.ceil(w['fleet_flow_positive_above_doubling_yr']/5)*5+5 for case,w in crossings.items()}
    factory=selected['regional'];cen=scenarios['regional'];central=growth['regional'][f"{selected_D['regional']}yr_bounded"];front=cen['manifest_by_service_age'][0]
    yard_kg=central['first_operating_year']['work_by_resource']['yard']
    duty=factory['productive_equivalent_h_yr']; elec=yard_kg*p['terminal_surface_service_MJ_kg'];heat=elec*p['terminal_to_heat_fraction']
    flux=(.88*old.C.sigma_SB*((old.Q_(380,'K'))**4-old.Q_(270,'K')**4)).to('W/m^2').magnitude
    thermal=dict(annual_cargo_kg=yard_kg,annual_bus_MWh=elec/3600,mean_bus_MW=elec/(8766*3600),
        operating_bus_MW=elec/(duty*3600),operating_heat_MW=heat/(duty*3600),
        surface_heat_flux_W_m2=flux,required_one_sided_port_m2=heat*1e6/(duty*3600*flux),
        dedicated_installed_one_sided_m2=p['module_count']*2000,thermal_sink_assumed_K=270,terminal_price_MJ_kg=p['terminal_surface_service_MJ_kg'])
    milestones=[]
    for f in [1e-6,.001,.01,.1]:
        n=math.ceil(old.LS*f/col['P_sun_intercepted_W'])
        qty=col['mass_kg']*n
        milestones.append(dict(fraction=f,active_pairs_required=n,generator_kg=qty,generator_fraction_Mercury=qty/old.MM,
           installed_pair_fraction_Mercury=n*(col['mass_kg']+host['host_increment_kg'])/old.MM,
           first_fill_known_ore_fraction_Mercury=n*front['expected_feed_kg']/old.MM,
           first_fill_min_shallow_reserves=n*front['expected_feed_kg']/r2['material_inventory']['planning_accessible_ore_kg'],
           known_ore_excludes_unassayed_specialty_feed=True,
           no_overlap_generator_aperture=True))
    lane=next((v for v in data['ARCH'].get('geometric_lanes',[]) if v['band_AU']==[.64,.66]),None)
    for row in milestones:
        row['fits_published_lane_geometrically']=row['active_pairs_required']<=lane['geometric_slots'] if lane else None
    package={k:pk[k] for k in ['rack_count','external_envelope_each_m','packaging_kg','gross_cargo_mass_kg','shipping_mass_limit_kg_per_rack','interfaces']}
    limits=dict(industrial_generator_wet_kg=col['mass_kg'],host_kg=host['host_increment_kg'],intercept_W=col['P_sun_intercepted_W'],
                industrial_packed_payload_kg=col['mass_kg']+host['host_increment_kg']+pk['packaging_kg'],
                certified_acceleration_limit=None,package_source=package,original_rack_count=ordinal,reference_generator_racks=generator_racks,reference_host_racks=host_racks,collector_local_fraction=localization['mercury_made_fraction'],collector_earth_designated_kg=localization['earth_import_kg'],current_grade_generator_kg=raw_grade['mass_kg'])
    # No global reserve for trace elements or noble gas. Report required grade given the bulk-feed budget.
    trace={}
    for el in ['Cu','Ag','Xe','Ni','Li','rare_earths']:
        kg=front['article']['chemistry_kg'].get(el,0)
        trace[el]=dict(required_kg_per_attempt=kg,minimum_feed_mass_fraction_assuming_50pct_recovery=
                       kg/(.5*front['expected_feed_kg']*front['acceptance']))
    portable={case:{k:v for k,v in growth[case][f'{selected_D[case]}yr_unconstrained'].items() if k in ('dates','realized_early_doubling_yr','first_operating_year')} for case in growth}
    qualified=dict(archive='mercury_r2.json',sha256=stamps[files['r2']],accepted=r2['firm'],earth_freighted_r2=r2['dated_energy_and_manifests'],
        generator_origin='Round 2, unchanged; energy analyses in earth_freighted_r2 are conditional R2 results',
        actual_factory_and_orbit_throughput_kg_yr=0,qualified_timeline={str(x['fraction']):None for x in milestones})
    ref=dict(status='Engineering sizing assumptions. Bounded and unconstrained calendars explicitly distinct.',
        epoch_assumption='First complete selected district, industrial power parks and funded separate port available at start of 2150',
        district=factory,base_district=base,selected_districts=selected,power_park_trade=parks_trade,positive_energy_thresholds=crossings,selected_doubling_years=selected_D,reference_parameters=p,article=limits,customer_energy=scenarios,transport_trades=logistics,terminal=thermal,
        growth=growth,crossover=sensitivity,milestones=milestones,conditional_calendar_summary=portable,critical_grade_screen=trace,lane_geometric_slots=lane['geometric_slots'] if lane else None)
    stress=[]
    for case in scenarios:
        for name,updates in [('design',{}),('duty 65%',{'buyer_duty':.65}),('board energy x2',{'compute_embodied_MJ_kg':60000}),('surface price x4',{'terminal_surface_service_MJ_kg':180}),('port capital x3',{'transport_capital_kg_per_district':3*p['transport_capital_kg_per_district']})]:
            pars={**p,**updates}
            s=service(pars,col,host,pk,r2,old.grade,old.recovery,case,propellant='Mg')
            g=simulate(pars,selected[case],s,col,r2,selected_D[case],False,years=0)
            stress.append(dict(case=case,stress=name,lifetime_collector_net_GWh=s['lifetime_net_GWh'],
                 growing_fleet_net_GWh_per_current_start=g['contemporaneous_fleet_net_GWh_per_current_annual_start']))
    ref['stress_tests']=stress
    ref['supplier_rate_screen']={}
    for case,s in scenarios.items():
        district=selected[case];g=growth[case][f'{selected_D[case]}yr_unconstrained']
        rate=math.log(2)/g['realized_early_doubling_yr']
        machine=(district['nonlocal_kg']+.30*p['transport_capital_kg_per_district'])*(math.expm1(rate)+p['annual_overhaul_mass_fraction'])
        parts=sum(v['specialty_and_fluids_kg_if_manufactured_on_Mercury']*math.exp(-rate*v['age_yr']) for v in s['manifest_by_service_age'])
        ref['supplier_rate_screen'][case]={'purchase_before_first_customer_kg_per_year':machine,'specialty_throughput_kg_per_district_yr':machine+parts*g['early_exponential_service_starts_per_district_yr'],'internal_to_extended_industry':case=='all_local','fixed_100t_contract_can_fund_machine_growth':machine<=100000}
    ref['source_contract_fingerprint']=hashlib.sha256(json.dumps([localization,host,package,p['chemical_reference'],lane['geometric_slots'] if lane else None],sort_keys=True).encode()).hexdigest()
    ref['as_published_Earth_components']=dict(initial_COL_earth_designated_kg=localization['earth_import_kg'],
        initial_only_R2_delivery_GWh=localization['earth_import_kg']*r2['dated_energy_and_manifests']['minimum_LOG_delivery_GWh_per_t']/1000,
        note='Reference zero-Earth-energy case requires qualifying these parts at a regional or Mercury supplier. The COL-designated Earth purchases remain visible; customer, tug and factory needs are additional.')
    result=dict(revision='r3',qualified_today=qualified,reference=ref,input_sha256=stamps,
        column_units='Metric SI, Earth calendar years. No reference throughput is credited to the qualified column.')
    write('reference_history.json',dict(revision='r3',boundary='reference only',annual=hist))
    write('mercury.json',result)
    return result
if __name__=='__main__':run()
