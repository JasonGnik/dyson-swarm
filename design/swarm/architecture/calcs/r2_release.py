"""Integrate the selected hardware, flight/industrial calendars, useful energy and checks."""
import numpy as np
from r2_io import *
from r2_port import port
from r2_final_trade import final_trade
from r2_economics import charges, HRS
from datetime import date

def pout(name):return read(HERE/'out'/f'{name}.json')
def contributors():
    selected=['collector/out/element.json','collector/out/hosts.json','collector/out/assembly_details.json',
        'beaming/out/transmitter_spec.json','beaming/out/beaming.json','mercury/out/mercury.json','mercury/out/replication.json',
        'moon/out/moon.json','logistics/out/logistics.json','collector/params.yaml','collector/out/selection.json','collector/out/industrial_generator.json','../engine/alfven/out/results.json','../engine/alfven_antenna/out/results.json','../engine/alfven_antenna/out/engine_interface.json','collector/calcs/r2_selection.py','collector/calcs/r2_physics.py',
        'collector/calcs/r2_inventory.py','../sim/statite_cap.py','../sim/nbody.py','../sim/out/statite_cap_v3.json',
        '../calcs/out/01_mirrors.json','../calcs/out/02_engine.json','../v3/out/lift_compare.json','../v3_STATUS.md','../engine/lift_em/out/engine_interface.json','../engine/atmos/REPORT.md',
        'logistics/params.yaml','calcs/swarm_common.py','architecture/params.yaml','mercury/out/mercury_r1.json','logistics/notes/r1/logistics.json']
    return {str(p.resolve().relative_to(DESIGN)):digest(p) for p in [*(SWARM/name for name in selected),*(HERE/'calcs').glob('r2_*.py')] if p.exists()}

def complete_parts(col,hosts):
    return col['parts']+hosts['parts']

def cost_rows(label,r,ages,watts,parts,pack,merc,log):
    opts=merc['orbital_freight_and_energy']['comparison'];earth=label in ['LEO','dawn-dusk']
    near=earth or label.startswith('Mercury')
    ref=opts[0] if earth else opts[1] if near else opts[-1]
    kg=sum(p['mass_kg'] for p in parts)
    refkg=ref['installed_system_kg'];y=.96
    f=1. if near else charges(r,label)['freight_electric_kWh_per_kg']/charges(.65,label)['freight_electric_kWh_per_kg']
    # Remove the reference's 4% acceptance markup before re-applying it to own serial batches.
    specific=ref['initial_input_GWh']*1e6*y/refkg
    local_product=sum(p['mass_kg']*p['import_fraction'] for p in parts)
    ref_product=merc['generator_recipe']['purchased_kg']+merc['orbital_customer']['purchased_kg']
    extra=0 if earth else max(0.,(ref['imported_kg']-ref_product)/refkg)*f
    def delivery(lines,packing=False):
        mass=sum(x['mass_kg'] for x in lines)
        package=pack*mass/kg if packing else 0.
        purchased=mass+package if earth else sum(x['mass_kg']*x['import_fraction'] for x in lines)
        E=(mass+package)*specific*f/y
        return dict(hardware_kg=mass,packaging_kg=package,input_kWh=E,purchased_product_kg=purchased/y,
            transport_import_kg=extra*(mass+package)/y,precision_kg=sum(x['mass_kg']*x['import_fraction'] for x in lines)/y)
    cost=delivery(parts,True)
    transit=(ref['build_to_checkout_yr']-.25)*f
    growth=0.
    result=[]
    for life in [5,10,20]:
        first=None;balance=-cost['input_kWh'];tot=0.;spares=[]
        for year in range(life):
            if year:
                due=[p for p in parts if year%p['exchange_interval_yr']==0]
                if due:
                    v=delivery(due,True)
                    spares.append(dict(year=year,**v));balance-=v['input_kWh']
            # 10-year blanket exchanges. Each other hardware line has its own interval.
            annual=float(np.interp(year%10+.5,ages,watts))*.94*HRS/1000
            if year and due:annual*=1-3/365.25
            if annual and balance<0<=balance+annual and first is None:first=year-balance/annual
            balance+=annual;tot+=annual
        expense=cost['input_kWh']+sum(x['input_kWh'] for x in spares)
        result.append(dict(site=label,radius_AU=r,operating_yr=life,installed_kg=kg,packed_kg=kg+pack,first_fill=cost,
            lifetime_useful_GWh=tot/1e6,lifetime_input_GWh=expense/1e6,net_GWh=balance/1e6,return_ratio=tot/expense,
            years_to_positive_after_checkout=first,build_to_positive_yr=transit+.25+first if first is not None else None,
            build_to_checkout_yr=transit+.25,minimum_stowed_plus_service_life_yr=transit+.25+life,
            imports_kg_per_commissioned_nameplate_kW=(cost['purchased_product_kg']+cost['transport_import_kg'])/100,
            imports_kg_per_mean_net_kW=(cost['purchased_product_kg']+cost['transport_import_kg'])/(tot/HRS/life) if tot else None,
            prior_to_trajectory_qualification=True,realized_orbital_growth_per_yr=0.,spare_shipments=spares,
            energy_scope='MERC same-class procurement, fabrication and transport normalized per kg; 96% acceptance once, packaged initial and dated spares. 94% rack availability in addition to environment. Site-specific heat and age curves. No credit for surplus DC.',
            unit_all_in_input_kWh_kg_before_acceptance=specific*f,
            cost_source=ref['option'],inner_route_scaling_relative_to_0p65=f))
    return result

def stocks(traffic,T,merc,options):
    ore=merc['material_inventory']['planning_accessible_ore_kg']
    grade=merc['generator_recipe']['feed_kg']/merc['generator_recipe']['mass_kg']
    out=[]
    for lane in traffic['lanes']:
        lo,hi=lane['band_AU'];r=round((lo+hi)/2,2);cap=lo>.7
        row=next(x for x in T['cases'] if x['r_AU']==r and x['cap']==cap and x['mode']=='normal' and x['age_yr']==5)
        v=next(x for x in options if x['site']==(('cap-on' if cap else 'cap-off')+f' {r}') and x['operating_yr']==20)
        batches=[v['first_fill'],*v['spare_shipments']]
        imp=sum(x['purchased_product_kg']+x['transport_import_kg'] for x in batches)/20
        freight=sum(x['hardware_kg']+x['packaging_kg'] for x in batches)/20/.96
        kwh=v['lifetime_input_GWh']*1e6/20
        # Applying generator ore grade to host and service hardware is a declared mass-normalized stress.
        first=grade*v['packed_kg']/.96
        tau=row['mean_projected_area_m2']*math.log(hi/lo)/(2*lane['pitch_m']**2)
        s=math.sin(math.radians(12)); N=lane['geometric_slots']
        for imports in [0,3000,10000,100000]:
            port=100000. if imports else 0.
            kw=200 if imports else 0.
            limits=dict(imports=imports/imp,freight=port/freight,all_input_energy=kw*HRS/kwh,
               accessible_ore_with_300yr_replacements=ore/(first+300*grade*freight),
               geometry=N,fragments=next(t['max_subcritical_fraction'] for t in lane['thresholds'] if t['residence_days']==365.25 and t['damaging_fragments']==100)*N)
            n=math.floor(min(limits.values()))
            out.append(dict(band_AU=lane['band_AU'],radius_AU=r,imports_kg_yr=imports,freight_kg_yr=port,conditional_power_kW=kw,
                limit_active_by_resource=limits,conditional_sustainable_assets_upper=n,conditional_occupancy_upper=n/N,
                conditional_capture_upper=-s*math.expm1(-tau*n/N/s),geometric_capture=-s*math.expm1(-tau/s),
                treated_feed_per_pair_kg=first,full_fill_ore_kg=N*first,whole_Mercury_masses_at_first_fill=N*first/3.3011e23,
                annual_per_pair_import_kg=imp,annual_per_pair_freight_kg=freight,annual_per_pair_energy_kWh=kwh,
                qualified_dense_admission=0,qualified_freight_kg_yr=0))
    return out

def histories(options,stocks,dispatch,merc,log,near_date=None,near_life=0):
    # Each serial joins only after both components reach checkout, and is removed at the earlier retirement.
    pair=next(v for v in options if v['site']=='cap-off 0.65' and v['operating_yr']==20)
    stock=next(v for v in stocks if v['radius_AU']==.65 and v['imports_kg_yr']==10000)
    per=stock['annual_per_pair_import_kg']*20
    lead=pair['build_to_checkout_yr']
    proof=merc['firm']['calendar_year'][0]
    manifest=peer('mercury/out/replication.json')['central']['annual'];factory={x['year']:x for x in manifest}
    entry={'qualified':[],'dated_log_proposal':[],'extended_contract':[]}
    if near_date and near_life>0:
        entry['dated_log_proposal'].append(dict(generator='LEO-PV-001',user='LEO-CPU-001',site='near-Earth',depart=near_date-.25,
              generator_checkout=near_date,user_checkout=near_date,retirement=near_date+near_life,conditional=True))
    if near_date and near_life:
        v=log['near_Earth']['records'][-1]
        entry['dated_log_proposal'][-1].update(site='near-Earth',customer_average_W=v['useful_load_kW']*1000,
            captured_W=SOL*625*log['near_Earth']['lit_fraction'],origin='Earth, LOG alternate integrated rack')
    feasible=[v for v in log.get('inner_lane',{}).values() if v.get('delivered_by_model')]
    if feasible:
        best=max(feasible,key=lambda x:x['service_life_yr'])
        t=best['transfer'];arr=date.fromisoformat(t['arrival'])
        arrival=arr.year+(arr-date(arr.year,1,1)).days/365.25
        start=arrival+.25
        for i in range(best['stacks']):
            entry['dated_log_proposal'].append(dict(generator=f'LOG-LANE-PV-{i+1:03}',user=f'LOG-LANE-CPU-{i+1:03}',site='0.65 AU',
                depart=arrival-t['years'],generator_checkout=start,user_checkout=start,retirement=start+best['service_life_yr'],
                customer_average_W=1000*best['useful_load_kW']/best['stacks'],origin='Earth, LOG industrial generator and alternate ARCH rack',
                conditional=True))
    for yr in range(300):
        # Whole kits + all scheduled wear booked upfront, replenish as each asset retires.
        total_target=min(stock['conditional_sustainable_assets_upper']*(1+yr//20),int((yr+1)*10000/per))
        existing=len(entry['extended_contract'])
        active=sum(x['retirement']>proof+yr+lead for x in entry['extended_contract'])
        count=max(0,min(total_target-existing,stock['conditional_sustainable_assets_upper']-active))
        for _ in range(count):
            j=len(entry['extended_contract'])+1;dt=proof+yr
            entry['extended_contract'].append(dict(generator=f'TRIAL-PV-{j:04}',user=f'TRIAL-CPU-{j:04}',site='0.65 AU',
                depart=dt,generator_checkout=dt+lead,user_checkout=dt+lead,retirement=dt+lead+20,conditional=True))
    histories={}
    point=next(v for v in dispatch['cases'] if v['r_AU']==.65 and not v['cap'] and v['mode']=='normal' and v['age_yr']==5)
    near=next(v for v in options if v['site']=='LEO' and v['operating_yr']==5)
    for key,assets in entry.items():
        series=[]
        for yr in range(2030,proof+301):
            # Average elapsed overlap of on-station and active customer lives during this year.
            solar=useful=n=0.
            for x in assets:
                age=max(x['generator_checkout'],x['user_checkout'])
                overlap=max(0,min(yr+1,x['retirement'])-max(yr,age))
                n+=int(age<=yr+1-1e-8<x['retirement'])
                if not overlap:continue
                if x['site']=='near-Earth':
                    solar+=overlap*x['captured_W'];useful+=overlap*x['customer_average_W']
                else:
                    solar+=overlap*SOL/.65**2*point['mean_projected_area_m2'];useful+=overlap*x.get('customer_average_W',pair['lifetime_useful_GWh']*1e9/(20*HRS))
            f=factory.get(yr,{}) if key=='extended_contract' else {}
            series.append(dict(year=yr,active_serial_pairs_at_year_end=n,mean_bare_capture_fraction=solar/L,
               compute_mean_W=useful,engine_W=0.,swarm_to_Mercury_W=0.,swarm_to_Moon_W=0.,swarm_to_Earth_grid_W=0.,
               separately_supplied_Mercury_preheater_W=f.get('preheat_meter_MJ',0)*1e6/YEAR))
        histories[key]=dict(assets=assets,annual=series,peak_pairs=max(x['active_serial_pairs_at_year_end'] for x in series))
    return histories

def root_recoil():return pout('recoil')['sparse_differential']

def main():
    col=peer('collector/out/element.json'); host=peer('collector/out/hosts.json'); pack=peer('collector/out/assembly_details.json')['packaging_kg']
    M=peer('mercury/out/mercury.json');log=peer('logistics/out/logistics.json');moon=peer('moon/out/moon.json');beam=peer('beaming/out/beaming.json')
    tr=pout('traffic');t=pout('selected_dispatch');sun=pout('photon_transport');dawn=pout('dawn_dusk');parts=complete_parts(col,host)
    options=[]
    for r in params()['study_radii_AU'][:-1]:
        for cap in (False,True):
            v=[x for x in t['cases'] if x['r_AU']==r and x['cap']==cap and x['mode']=='normal']
            options+=cost_rows(('cap-on' if cap else 'cap-off')+f' {r}',r,[x['age_yr'] for x in v],[x['mean_user_W'] for x in v],parts,pack,M,log)
    for row in [*t['regional'],dict(site='dawn-dusk',r_AU=1,age_history=dawn['age_history'])]:
        hist=row['age_history']
        options+=cost_rows(row['site'],row['r_AU'],[x['age_yr'] for x in hist],[x['mean_W'] for x in hist],parts,pack,M,log)
    capacity=stocks(tr,t,M,options)
    years=log.get('milestones',{}).get('first_near_Earth_collector',[])
    manifest=histories(options,capacity,t,M,log,years[1] if years else None,20 if years else 0)
    final=final_trade(dawn,log)
    pick=next(v for v in t['cases'] if v['r_AU']==.65 and not v['cap'] and v['age_yr']==5 and v['mode']=='normal')
    aperture=pick['mean_projected_area_m2']
    target_table=[]
    for goal in [0,1e-6,.01,.1,.12,.25]:
        n=math.ceil(-math.log1p(-goal)*4*math.pi*(.65*AU)**2/aperture)
        target_table.append(dict(fraction=goal,independent_full_sky_screen_count=n,generator_mass_kg=n*col['mass_kg'],
            installed_kg=n*col['installed_system_mass_kg'],admitted_date=None if goal else 0))
    scale=max(x['max_excursion_m'] for x in tr['formation_faults'])
    ext=next(v for v in root_recoil() if v['radius_AU']==.88 and v['front_thermal_probability']==.5)
    electric_force=2*550*4*.5*.8/24000
    propulsion=dict(max_directed_EP_N_per_asset=electric_force,required_axial_fraction_to_reverse_differential=abs(ext['north_photon_delta_N_per_asset'])/electric_force,
        nominal_call='oppositely phased circular controls cancel axial exhaust on average; asymmetric jets can reverse the small photon increment',
        zero_installed_change_N=0.)

    eng=port()
    eng['latest_atmosphere_research']={'source':'engine/atmos/REPORT.md','best_reported_experiment_GHz':3,
        'interpretation':'1D RF wind exists for some trial initial states; heating power to mass flux and convergence do not establish engine thrust. Selected source is zero.'}
    eng['input_sha256']=contributors();put('engine_interface',eng)
    root=dict(status='Calculated R2 operating regimes. Qualified service and qualified industrial orbit production remain zero.',
        selected_topology=eng['topology_id'],engine_port_id=eng['port_id'],external_firm_service_W=dict.fromkeys(['engine','Mercury','Moon','compute','Earth'],0.),
        element={k:col[k] for k in ('area_m2','aperture_m','mass_kg','orbit_radius_AU','P_sun_intercepted_W','P_electric_W','P_named_load_W','P_beamed_W','materials_by_mass_kg')},
        selected_host=dict(mass_kg=host['host_increment_kg'],materials_by_mass_kg=host['materials_by_mass_kg'],installed_kg=col['installed_system_mass_kg'],
         complete_parts_file='collector/out/hosts.json',separate_100m_feeder_count=0,receivers=0,thermal_area_m2=host['thermal_area_m2']),
        selected_energy_return=final,alternative_technologies_owner=col['baseline_PV'],milestone_screens=target_table,exhaust=propulsion,
        legacy_dense_geometry=old('architecture')['cap_compatible_layout'],wireless_and_wired_comparisons=beam.get('service_rank',[]),
        LOG_dated_near_energy=log.get('near_Earth',{}),LOG_dated_inner_energy=log.get('inner_lane',{}),
        selected_direct_route='customer local, four-metre wired root',regional_sites=t['regional'],candidate_rankings=options,
        sustainable_capacity=capacity,service_histories=manifest,geometric_lanes=tr['lanes'],cap=sun['cap'],earth_shade=sun['earth_closed'],signed_sparse_delta=pout('recoil')['sparse_differential'],
        horizon_sensitivity_300yr='Extended scenario only. No validated massive swarm; zero committed date for 10%.',
        peer_status={k:v.get('stage',v.get('release_status',v.get('release',v.get('status',v.get('revision'))))) for k,v in [('COL',col),('MERC',M),('LOG',log),('BEAM',beam),('MOON',moon)]},
        mercury_whole_campaign_energy=M['full_campaign_surface_energy'],peer_growth=M['conditional_dated_growth'],merc_firm_reason=M['firm']['reason'],planned_log_surface_receipts=log.get('planned_mercury_payload_kg_by_year',{}),
        mercury_planning_feed_kg=M['material_inventory']['planning_accessible_ore_kg'],surface_demand={'moon':moon['operating_demand_W'],'moon_external_W':moon['power_peak_dc_W'],
         'Mercury':M['surface_demand_trade']},peer_energy_comparisons=M['orbital_freight_and_energy']['comparison'],
        primary_assumptions='No automatic annual launch allocations. Selected operating histories debit shadows, heat, equipment ages and replacements. Shared-launch, qualified dormant life, propulsion and customer terms are assumptions.',
        input_sha256=contributors())
    put('architecture',root)
    checks={}
    def check(key,val,maximum,unit,inputs):
        checks[key]=dict(actual=float(val),limit=float(maximum),margin=float(maximum-val),unit=unit,
            passed=bool(val<=maximum),input_sha256={str(p.relative_to(DESIGN)):digest(p) for p in inputs})
    check('installed_mass_abs_error',abs(sum(p['mass_kg'] for p in parts)-col['installed_system_mass_kg']),1e-5,'kg',[SWARM/'collector/out/element.json',SWARM/'collector/out/hosts.json'])
    check('maximum_selected_energy_residual',max(x['max_abs_energy_residual_W'] for x in t['cases']),1e-4,'W',[HERE/'out/selected_dispatch.json'])
    check('qualified_external',sum(root['external_firm_service_W'].values()),0,'W',[HERE/'out/engine_interface.json'])
    for i,row in enumerate(options):
        assert math.isclose((Q_(row['lifetime_useful_GWh'],'GWh')-Q_(row['lifetime_input_GWh'],'GWh')).to('GWh').m,row['net_GWh'],abs_tol=1e-9)
    check('Earth_ideal_shade_absorbed_residual',max(abs(x['tuned_residual_over_bare']) for x in sun['earth_closed']['shade_designs']),.001,'fraction of bare absorption',[HERE/'out/photon_transport.json'])
    check('cap_procurement_hover_minimum_required',1,min(sun['cap']['procurement_hover_force_over_gravity']),'force ratio',[DESIGN/'sim/out/statite_cap_v3.json'])
    check('isolated_dark_failure_entire_set',max(x['max_open_K'] for x in t['cases'] if x['mode']=='blackout'),447,'K',[HERE/'out/selected_dispatch.json'])
    check('required_field_ack',1,int(eng['acknowledgement']['acknowledged']),'consumer acknowledgment',[DESIGN/'engine/lift_em/out/engine_interface.json',DESIGN/'engine/alfven_antenna/out/engine_interface.json'])
    check('uncontained_failure_envelope',max(x['max_excursion_m'] for x in tr['formation_faults']),940,'m',[HERE/'out/traffic.json'])
    put('checks',dict(metrics=checks,energy_return_scope='Purchased energy and stipulated freight allocation; climate, procurement and commissioning failures retained.',input_sha256=contributors()))
if __name__=='__main__':main()
