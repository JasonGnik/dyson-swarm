"""Round 2 release. Run model.py. Atomic authoritative ledger plus versioned projections."""
from pathlib import Path
import sys, json, hashlib, os, tempfile
from datetime import date,timedelta
from math import ceil, exp, log, log2, pi, sqrt
import numpy as np
import yaml
from arrival import solve,lander,stage
from services import demo,lane,replacements,F9_INPUT,FH_INPUT,SHIP_CHEM,SHIP_INPUT,budget
from ballistic import direct
from terminal_arc import sweep as terminal_sweep
from campaign import refill,assemble
from thermal_r2 import radiators
from hardware import surface,work,service,ion,total
from trajectories import EPH,AU
HERE=Path(__file__).resolve().parents[1];ROOT=HERE.parent
sys.path.insert(0,str(ROOT/'calcs'))
from swarm_common import Q_,C,load_params
def clean(obj):
    if isinstance(obj,np.generic):return obj.item()
    raise TypeError(type(obj))
def encode(obj):return json.dumps(obj,default=clean,sort_keys=True,allow_nan=False).encode()
def atomic(path,obj):
    with tempfile.NamedTemporaryFile(mode='w',dir=path.parent,prefix='.'+path.stem,delete=False) as f:
        json.dump(obj,f,default=clean,indent=2,allow_nan=False);f.write('\n');name=f.name
    os.chmod(name,0o644)
    os.replace(name,path)
def read_inputs():
    files={'COL':'collector/out/element.json','COL_inner':'collector/out/industrial_generator.json','COL_pack':'collector/out/assembly_details.json',
           'BEAM':'beaming/out/beaming.json','ARCH_host':'architecture/out/service_host.json','ARCH':'architecture/out/architecture.json','MERC':'mercury/out/mercury.json','MOON':'moon/out/moon.json'}
    data={};hashes={}
    for k,p in files.items():
        raw=(ROOT/p).read_bytes();hashes[k]=hashlib.sha256(raw).hexdigest();data[k]=json.loads(raw)
        assert data[k].get('revision')=='r2',p
    return data,hashes
def census(c,dates):
    rows=[]
    for f in [1e-6,1e-3,1e-2,.1]:
        # Ideal nonoverlap only. Active stock is integral of exponential installation over finite life.
        units=ceil(f*C.L_sun.to('W').magnitude/c['P_sun_intercepted_W'])
        scenarios=[]
        for t0,d in zip(dates,[3,5,10]):
            g=log(2)/d;life=20
            # Installation begins with one generator and then at one new unit per year, growing as exp(gt).
            elapsed=log(units*g/(1-exp(-g*life)))/g
            scenarios.append(ceil(t0+elapsed))
        rows.append(dict(fraction=f,active_generators_first_pass=units,installed_kg=units*c['mass_kg'],
             full_replacement_t_yr=units*c['mass_kg']/20/1000,
             qualified_dates=[None]*3,bounded_program_dates=[None]*3,unlimited_factory_mathematical_dates=scenarios,
             ideal_annual_wing_rate_at_target=[units*log(2)/d/(1-exp(-log(2)*20/d)) for d in (3,5,10)]))
    return rows
def run():
    peer,hashes=read_inputs();P=load_params(HERE/'params.yaml')['r2'];c=peer['COL'];ci=peer['COL_inner']
    h=peer['ARCH_host'];beam=peer['BEAM'];short={'feeder_installed_kg':0.}
    pack=peer['COL_pack']['packaging_kg']
    reference=json.loads((HERE/'notes/r1/logistics.json').read_text())
    land,burn=lander()
    routes=[solve(w,land,burn) for w in json.loads((HERE/'calcs/windows.json').read_text())]
    selected=[r for r in routes if r['year'] in P['central_mercury_departures'] and r['route']=='EVMe']
    chosen=[]
    for r in selected:
        port=assemble(r['stages_from_payload'],land,r['departure'])
        year=r['year'];other=[t for t in routes if t['year']>year and t['site'] and t['initial_LEO_t']<10000]
        reserve=min(other,key=lambda t:t['departure']) if other else None
        end=date.fromisoformat(r['site']['date'])+timedelta(days=1)
        prop=[land,*r['stages_from_payload']]
        propmix={k:sum(s['prop_t'] for s in prop if s['kind']==k) for k in ['storable','hydrolox']}
        mix_energy=(propmix['hydrolox']/7*120+propmix['storable']*12)/3600
        # Avoid assigning metal production energy to fuel a second time.
        made=port['orbital_station_t']+sum(s['stage_dry_t'] for s in prop)+21.7
        grossenergy=port['launches']*SHIP_INPUT+made*1000*400/3.6e6+mix_energy+port['cold_energy_MWh']/1000
        chosen.append(dict(departure=r['departure'],orbit_capture=r['arrival'],landing=r['site']['date'],workcell_test=end.isoformat(),
             cargo='self-unloading 10 t machine-tool/coupon cell; one independent article per flight',
             site=r['site'],net_t=10,LEO_t=r['initial_LEO_t'],stage_mixture_t=propmix,assembly=port,
             launch_energy_GWh=port['launches']*SHIP_INPUT,post_LEO_and_fabrication_GWh=grossenergy-port['launches']*SHIP_INPUT,
             expected_energy_GWh_per_accepted_t=grossenergy/.95/10,expected_import_kg_per_accepted_kg=port['imported_manifest_to_LEO_t']/.95/10,
             loss_recovery_GWh_per_accepted_t=grossenergy*(1/.95-1)/10,
             missed_window_next_evaluated_candidate=None if reserve is None else {k:reserve[k] for k in ['departure','site','initial_LEO_t']}))
    first=chosen[0]
    moon_seed=peer['MOON']['seed_mass_kg']/1000
    moon1=refill(moon_seed);moon2=refill(100-moon_seed)
    crew=refill(6,crew=True)
    lec=demo(c,h,short,pack,P);long_demo=demo(c,h,beam,pack,P)
    # All electric alternatives use the same 8 degree Mercury industrial wing and a complete attached load.
    profiles={}
    for life in (5,10,20):
        profiles[str(life)]=lane(ci,h,short,pack,2054,'earth',life=life)
    center=profiles['10']
    byepoch=[lane(ci,h,short,pack,y,'earth',10) if y!=2054 else center for y in P['first_inner_departure_years']]
    ballistic=[direct(ci,h,pack,2054,k) for k in (5,10,20)]
    mercury=lane(ci,h,short,pack,2068,'mercury')
    boosted=lane(ci,h,short,pack,2054,'earth',boosted=True)
    # Lunar-origin tonne via LEO: common handoff and identical Earth-to-site solution.
    return_stage=stage(10,4.05,'hydrolox',6);lift=stage(return_stage['wet_stack_t'],2.95,'hydrolox',6)
    ls_return=refill(return_stage['wet_stack_t'],orbit=True)
    lunar_surface=refill(10);lunar_orbit=refill(10,orbit=True)
    lunarwater=(lift['prop_t']+return_stage['prop_t'])/7*9/.94
    receiving={'owner':'LOG; no commissioned surface export hardware','qualified_kg_yr':0,
        'surface_assets':[['pad shell / leveling supports',5200],['mobile clean crane',2400],['two transfer skids',1800],['filtered oxygen conditioner',1600],['two hydrogen coldheads and dewar',2400],['sunshade, PV and converter',2200],['navigation transponder',400],['inspection and repair goods',800]],
        'orbit_assets':[['alignment and tug node',1100],['two capture arms and tools',900],['pressure test cart',700],['power, link and heat sink',1300]],
        'delivery':'two extra 10 t surface shipments; 4 t orbit kit carried down then exported by an independent chemical launch. Industrial production and certified oxygen at zero.'}
    receiving['surface_t']=sum(x[1] for x in receiving['surface_assets'])/1000;receiving['orbit_t']=sum(x[1] for x in receiving['orbit_assets'])/1000
    # Pilot pad requires two surface flights for facilities PLUS one additional cargo flight for orbital terminal and independent chemical exporter.
    outstage=stage(receiving['orbit_t'],3.5,'hydrolox',6)
    orbparts=ceil(outstage['wet_stack_t']/10)
    receiving.update(orbit_terminal_first_launch=outstage,extra_10t_surface_flights=2+orbparts,
        Earth_launches_if_repeated_first_window=(2+orbparts)*first['assembly']['launches'],
        commissioning='survey, deploy powered pad, qualify pumps, launch independent terminal, pressure and berth test with witness article; zero annual rate until all receipts')
    ms=stage(mercury['dispatch_each_kg']/1000,3.5+mercury['transfer']['patch_escape_kms'],'hydrolox',7)
    chemwater=ms['prop_t']/7*9/.94
    ms.update(surface_water_processed_t=chemwater,power_to_produce_MWh=chemwater*9,
              own_return_prop_t=None,qualified_export_kg=0)
    thermal=radiators()
    ph=[
      dict(phase=0,name='Refilling and Artemis lander validation',start_years=[2026]*3,incremental_project_launches=0,service='background development, NASA 2027 LEO and 2028 landing targets'),
      dict(phase=1,name='Moon process pilot and independent near-Earth compute',start_years=[2030,2033,2040],incremental_project_launches=moon1['launches']+1,lunar_landed_t=moon_seed,earth_orbit_demo=1,net_earth_freight_t=moon_seed+lec['records'][1]['packed_kg']/1000),
      dict(phase=2,name='Local expansion to 100 t and optional mass-driver qualification',start_years=[2036,2042,2055],incremental_project_launches=moon2['launches'],lunar_landed_t=100-moon_seed,qualified_lunar_bulk_export_t=0),
      dict(phase=3,name='Independent Mercury workshop and seed freight qualification',start_years=[2045,2056,2068],incremental_project_launches=sum(r['assembly']['launches'] for r in chosen),LEO_to_Mercury_gross_t=sum(r['LEO_t'] for r in chosen),surface_net_t=40),
      dict(phase=4,name='First inner-lane wired pair; factory growth contingent',start_years=P['first_inner_departure_years'],incremental_project_launches=1,earth_to_slot_departure_t=center['stacks']*center['dispatch_each_kg']/1000,installed_generator_t=center['generator_installed_t'],qualified_t=0),
      dict(phase=5,name='Engine electrical support',start_years=[None]*3,incremental_project_launches=0,firm_engine_W=0)]
    dates=[int(a['transfer']['arrival'][:4]) for a in byepoch]
    # Rank all powered missions at the actual named load. Industrial work is a different product.
    ledger=[]
    for sh in chosen:
        for event,dt,qty in [('accepted Earth-built cargo at launch',sh['departure'],10),('Mercury polar parking',sh['orbit_capture'],10),('delivered ground hardware',sh['landing'],10),('conditional local checkout',sh['workcell_test'],10)]:
            ledger.append(dict(flight=sh['departure'],event=event,date=dt,net_t=qty,physical_item='same single serial 10 t workcell',international_transfer_to_factory_stock_t=0))
    book=dict(revision='r2',release='calculated design, conditional campaigns; no qualified receipt',
       peer_input_sha256=hashes,mercury_seed_t=peer['MERC']['seed_mass_kg']/1000,lunar_seed_t=moon_seed,
       reference_100t_seed_is_separate=True,selected_mercury_program_net_t=40,firm_receipts_kg=0,commissioned_mercury_imports_kg_by_year={},
       planned_mercury_payload_kg_by_year={r['workcell_test'][:4]:10000 for r in chosen},qualified_mercury_surface_to_ring_t=0,
       mercury_to_ring={'qualified_annual_throughput_t':0,'qualified_deliveries':0,'surface_chemical_exporter':ms,'electric_candidate':mercury,'port':receiving},
       moon_to_mercury=dict(seed_payload_per_sortie_t=10,central_selected_origin='Earth LEO',
         surface_detour=lunar_surface,
         lunar_return_to_common_LEO=return_stage,lunar_ascent_to_common_orbit=lift,water_t=lunarwater,surface_processing_MWh=lunarwater*9,
         orbital_option=lunar_orbit,ship_from_Earth_to_orbit_including_return_stage=ls_return),
       earth_to_moon=dict(pilot=moon1,expansion=moon2,crew_sortie=crew),vehicle_handoffs=ledger,mercury_sorties=chosen,
       near_Earth=lec,near_Earth_100m=long_demo,inner_lane=profiles,inner_lane_date_cases=byepoch,ballistic_kick=ballistic,
       elevated_C3_electric=boosted,terminal_electric=terminal_sweep(ci,h,pack,2054,10),phases=ph,
       milestones=dict(scenarios=['optimistic','central','pessimistic'],first_near_Earth_collector=P['first_orbit_demo_years'],
         first_inner_wired_pair_conditional=[y if v['delivered_by_model'] else None for y,v in zip(dates,byepoch)],
         first_10t_workcell_conditional=[(date.fromisoformat(next(a['site']['date'] for a in routes if a['year']==2045 and a['route']=='EVMe'))+timedelta(days=1)).isoformat(),first['workcell_test'],chosen[2]['workcell_test']],
         targets=census(ci,dates),qualified_first_collector=None,qualified_first_customer=None,
         unbounded_assumptions='First commissioned pair epoch used as scenario origin. Subsequent installation starts at 1 generator/year and doubles every 3/5/10 y. 20 y service. Growth, land, materials, traffic and heat are unlimited in this inversion.'),
       campaign_launches=sum(p['incremental_project_launches'] for p in ph),
       inner_lane_handoff='Integrated generator and rack share insertion velocity. Command feeder isolation, deploy, continuity test, restart, instrument delivered kWh. Financing and as-flown handoff open.',
       design_deltas={'reference_launches':1461,'direct_orbit_R1_replay_launches':1219,'legacy_ring_gross_kgkg':347.31/69.77,'legacy_SEP_GWh_t':32.5/69.77,
          'desired_gross_kgkg':347.31/69.77/2,'desired_transfer_GWh_t':32.5/69.77/2},
       thermal_LEGACY_SEP=thermal,source_kernel_sha256=str(EPH['kernel_sha256']),delivery_probability_assumption=.95,
       launch_energy_accounting=dict(F9_input_GWh=F9_INPUT,FH_input_GWh=FH_INPUT,Starship_pad_chemical_GWh=SHIP_CHEM,Starship_input_GWh=SHIP_INPUT),
       manufacturing_MJ_kg_assumption=400,reference_factory_proposed_30_100_300t_shipments=[3,10,30])
    arch_case=peer['ARCH'].get('selected_energy_return',{})
    if 'annual' in arch_case:
        book['near_Earth_dawn_dusk_peer']={k:arch_case.get(k) for k in ('orbit','annual','initial_import_kg','imported_kg_per_commissioned_kW','growth_kW_yr','annual_refill_budget_kg','limitations')}
    book['near_Earth_shared_flight']=dict(assumed_capacity_kg=12000,allocated_fraction=lec['records'][1]['packed_kg']/12000,
        marginal_flight_count_if_confirmed_primary=0,dedicated_physical_launches=1,qualified_bookings=0,
        expected_input_allocated_GWh=(lec['records'][1]['packed_kg']/12000*F9_INPUT+lec['records'][1]['fabrication_GWh'])/.95,
        condition='Requires signed co-passenger and adequate volume; cannot erase full launch from system payback.')
    book['crew_two_depot_topup']=dict(loaded_t=crew['required_t'],recipient_tank_limit_t=1600,one_depot_max_deliverable_t=1600*.98,
         viable_only_after_separate_topup=True,fluid_loaded_CH4_t=crew['required_t']/4.6,fluid_loaded_LOX_t=crew['required_t']*3.6/4.6,
         abort_orbit_unverified=True,crew_reference='four on Orion, two to surface seven days under R1 assumptions; no crew in conditional campaign')
    return book,dict(landed_frame_kit=surface,useful_workshop=work,parking_lander=land,powered_descent=burn,mission_windows=routes,
          paired_load_service=service,SEP_module=ion,ARCH_host_parts=h['parts'],generator=ci['parts'],
          near_Earth_generator=c['parts'],packaging_rows=peer['COL_pack']['packaging_parts'])

def finish(book,bom):
    first=book['mercury_sorties'][0]
    l=book['earth_to_moon'];e=book['near_Earth']['records'][1];r=book['inner_lane']['10'];chem=book['ballistic_kick'][1]
    # Housing four empty propellant pairs in a bay requires folded modular tanks.
    # Store the full-dimensional fairing volume correction in each sortie booking (see campaign.py).
    records=bom['mission_windows']; sample=next(a for a in records if a['departure']==first['departure'])
    fuel=book['moon_to_mercury'];back=fuel['lunar_return_to_common_LEO']
    extra=refill(back['wet_stack_t'],orbit=True)['launches']; lunar=fuel['lunar_ascent_to_common_orbit']
    recurring=first['assembly']['launches']
    book['route_trade_same_10t']=[
        dict(route='direct Earth to Mercury ballistic',initial_LEO_t=next(a['initial_LEO_t'] for a in records if a['year']==2056 and a['route']=='EMe'),
             launches=assemble(next(a['stages_from_payload'] for a in records if a['year']==2056 and a['route']=='EMe'),bom['parking_lander'],'2056-05-09')['launches']),
        dict(route='Earth Venus Mercury assisted, independent workshop',initial_LEO_t=first['LEO_t'],launches=recurring),
        dict(route='Earth cargo via high lunar orbit then common LEO departure',launches_upper=recurring+extra,savings_credit_for_displaced_partial_LEO_launch=0,
             additional_wet_to_high_lunar_orbit_t=back['wet_stack_t']),
        dict(route='Earth cargo via lunar ground then common LEO departure, with locally sourced water',launches_upper=recurring+fuel['surface_detour']['launches']+refill(lunar['stage_dry_t']+back['stage_dry_t'])['launches'],
             lunar_water_t=fuel['water_t'],lunar_plant_MWh=fuel['surface_processing_MWh'],extra_hardware_and_cargo_to_lunar_surface_t=10+lunar['stage_dry_t']+back['stage_dry_t'],plant_qualification='excluded external infrastructure; unavailable'),
        dict(route='lunar-origin products via common LEO departure; no Earth science cargo descent',launches_upper=recurring+refill(lunar['stage_dry_t']+back['stage_dry_t'])['launches'],
             earth_precision_product_avoided_t=10,lunar_water_t=fuel['water_t'],qualified_t=0)]
    # R1 crane-frame ambiguity eliminated: all hardware not in the industrial customer's net ten t travels on the lander.
    warm_power=180;dark_Wh=111*24*warm_power;usable=6400*120*.70
    site=first['site']
    from trajectories import state,POLE
    # At a fixed site the Sun hardly moves over the commissioning day; verify it explicitly at 2 h steps.
    node=np.cross([0,0,1],POLE);node/=np.linalg.norm(node);along=np.cross(POLE,node)
    for trip in book['mercury_sorties']:
        t=trip['site']['JD_TDB']+np.arange(0,25,2)/24
        spin=np.deg2rad(329.5988+6.1385108*(t-2451545))
        direction=np.cos(np.deg2rad(85))*(np.cos(spin)[:,None]*node+np.sin(spin)[:,None]*along)+np.sin(np.deg2rad(85))*POLE
        pos=state('mercury',t)[0]; sun=-pos/np.linalg.norm(pos,axis=1)[:,None]
        elev=np.rad2deg(np.arcsin((direction*sun).sum(axis=1)))
        trip['minimum_commissioning_day_solar_elevation_deg']=float(min(elev))
    book['surface_acceptance']=dict(usable_dark_Wh=usable,worst_111d_draw_Wh=dark_Wh,margin_Wh=usable-dark_Wh,
            assumed_effective_emissivity=.007,insulated_area_m2=56,box_K=246,external_K=90,
            radiative_leak_W=.007*56*5.670374419e-8*(246**4-90**4),conductive_and_controller_W=63,
            first_day_site_unverified_horizon_deg=1,phase_loads_kWh={'wake and deploy 2h':3,'unload 8h':24,'coupon machining and assay 4h':32},
            credited_customer_process_kWh=32,charge_recovery_hours=dark_Wh/(18000*.85),funded_local_surface_process_continuous_kW=0,
            net_source_test='use first stock to machine a coupon, gauge it, press a heated coupon, serialize inspection; incoming hardware by itself has no earned factory replication credit')
    historical=886.41;peak=35.46
    book['gas_procurement']=dict(reference_R1_cruise_flight_t=historical,R1_peak_with_10pct_QA_15pct_stock_98pct_purification_t=peak*1.25/.98,
          historical_global_t_yr=53,actual_contract_t=0,conditional_seed_cruise_Xe_t=0,
          ring_campaign_flight_Xe_t=r['stacks']*r['transfer']['flight_gas_kg']/1000,
          scheduled_ring_procurement_t=r['stacks']*r['transfer']['flight_gas_kg']/1000*1.25/.98,
          purification_and_quality='Assume 98% fill yield, 10% sample/cluster tests and 15% quarantined reserve, separate from collector fill. Incoming gas assay, two isolated lots, witness sample.',
          qualified_ring_kr_kg=0)
    g=book['gas_procurement'];g['annual']= {str(r['year']-2):g['scheduled_ring_procurement_t']*.5,str(r['year']-1):g['scheduled_ring_procurement_t']*.5}
    tr=r['transfer']; ve=3136*.00980665;prop=(np.exp((tr['impulse_kms']+.15)/ve)-1)*tr['final_stack_kg']
    g['Kr_same_impulse_screen']=dict(discharge_Isp_s=3136,discharge_efficiency=.56,assumed_system_efficiency=.50,
        required_kg_each=prop,electric_MWh_each=prop*(ve*1000)**2/(2*.5)/3.6e9,
        lifetime_qualified_kg=0,limiter='no cluster life test; cannot credit gas substitution')
    book['reusable_and_bulk_trade']=dict(one_way_bus=r['transfer'],empty_return_bound=dict(
         dry_bus_kg=total(ion)+162,reciprocal_kms_allowance=tr['impulse_kms']+.15,
         empty_return_Xe_kg=(total(ion)+162)*(exp((tr['impulse_kms']+.15)/39.2266)-1),
         return_energy_MWh=(total(ion)+162)*(exp((tr['impulse_kms']+.15)/39.2266)-1)*(39226.6**2)/(2*.65)/3.6e9,
         return_years_assumed=2.5,roundtrip_years_including_2_month_service=5+2/12,
         qualified_returns=0,return_docking_and_earth_capture='requires separate propagated capture; upstream return fuel shipment also required'),
         shared_outbound='two attached generator/rack sets on one Heavy extended-fairing bid; each retains isolated propulsion; split-flight fallback charges two whole launches',
         split_launch_fallback_net_10y_GWh=r['net_useful_less_input_GWh']-FH_INPUT/.95,
         bulk_at_orbit='For Mercury ground product, compare integrated surface hydrolox stage and clean orbital receiving terminal. Both are charged before any projected bulk throughput.',
         mass_driver='No owner-certified throughput, physical surface installation or orbit acceptance. No scheduled cargo.')
    book['risk_sensitivity']=[]
    for name,x in [('near Earth',e),('inner lane',r),('inner ballistic',chem)]:
        for intensity in [100,400,1200]:
            for loss in [0,.05,.2]:
                spent=(x['launch_input_GWh']+x['transfer_input_GWh']+x['fabrication_GWh']*intensity/400)/(1-loss)
                book['risk_sensitivity'].append(dict(route=name,manufacturing_MJ_kg=intensity,loss_probability=loss,net_GWh=x['lifetime_useful_GWh']-spent))
    book['surface_inventory']=dict(mercury_seed_credit_t=0,factory_wear_debited_t=0,finished_factory_goods_t=0,net_driver_passages=0,
       parked_export_hardware_t=0,port_debit_kg=0,transit_collectors_from_mercury=0,accepted_mercury_export_kg=0,
       reason='Independent workcells stay on the ground. No serial from the MERC hypothetical factory ledger is booked by LOG. R1 disputed 1.56 t wear and duplicated port movement both vanish from selected shipments.')
    book['management_metrics']=dict(local_demo_conditional_growth_kW_per_yr_to_2040=e['useful_load_kW']/14,lane_first_batch_kW=r['useful_load_kW'],
        after_last_shipment_new_kW_per_yr=0,qualified_growth_kW_per_yr=0,maximum_seed_t_in_selected_mission=40,full_100t_Mercury_factory_date=None)
    book['checks']={
       'component_mass_t':abs((Q_(total(work)+total(surface),'kg').to('tonne')-Q_(21.7,'tonne')).magnitude)<1e-9,
       'elapsed_and_energy_units':abs((Q_(e['useful_load_kW'],'kW')*Q_(8766*10,'hour')).to('GWh').magnitude-e['lifetime_useful_GWh'])<1e-10,
       'earth_chemical_launch_energy_units':abs((Q_(5250/4.6,'tonne')*Q_(50,'MJ/kg')).to('GWh').magnitude-SHIP_CHEM)<1e-9,
       'all_landing_approaches':all(a['site'] and a['site']['crossrange_km']<2.5 for a in records),
       'landing_engine_out':bom['powered_descent']['peak_total_kN']<1300,'flat_horizon_sun':all(a['minimum_commissioning_day_solar_elevation_deg']>1 for a in book['mercury_sorties']),
       'dark_balance':usable>=dark_Wh and book['surface_acceptance']['radiative_leak_W']+63<=180,
       'first_seed_and_frame_total':abs(bom['parking_lander']['wet_stack_t']-sum(bom['parking_lander'][k] for k in ['stage_dry_t','prop_t','downstream_t']))<1e-7,
       'all_fuel_split':all(abs(sum(a['stage_mixture_t'].values())-(a['LEO_t']-21.7-bom['parking_lander']['stage_dry_t']-sum(s['stage_dry_t'] for s in rr['stages_from_payload'])))<1e-7 for a,rr in zip(book['mercury_sorties'],[s for s in records if s['route']=='EVMe' and s['year'] in [2056,2060,2068,2074]])),
       'no_unbooked_port':book['qualified_mercury_surface_to_ring_t']==0,'LEO_eclipse_storage':book['near_Earth']['eclipse_energy_Wh']<book['near_Earth']['available_battery_Wh'],
       'all_receipts_once':sum(book['planned_mercury_payload_kg_by_year'].values())==40000,
       'one_panel_out_deep_space':min(x['failed_one_panel_kW'] for x in book['thermal_LEGACY_SEP'] if x['distance_Mercury_radii']>=20)>125.3}
    if not all(book['checks'].values()):raise ValueError(book['checks'])
    from handling import deck
    book['cargo_fit']=deck()
    from accounting import reconcile
    reconcile(book,bom)
    gen=hashlib.sha256(encode([book,bom])).hexdigest()[:20]
    book['generation']=gen
    # One authoritative atomic file includes projections; consumers can validate secondary files against its release identifier.
    book['vehicle_bom']=dict((k,v) for k,v in bom.items() if k!='mission_windows')
    book['dated_trajectory_results']=bom['mission_windows']
    files={'vehicle_bom':dict(revision='r2',generation=gen,**book['vehicle_bom']),
          'seed_manifest':dict(revision='r2',generation=gen,net_industrial=work,landers_own=surface,events=book['vehicle_handoffs']),
          'mission_windows':dict(revision='r2',generation=gen,solved_arrivals=bom['mission_windows'],lambert_records=json.loads((HERE/'calcs/windows.json').read_text()))}
    for name,data in files.items():atomic(HERE/'out'/f'{name}.json',data)
    atomic(HERE/'out/logistics.json',book)
    return book

if __name__=='__main__':finish(*run())
