"""Join live owner records at named physical boundaries, preserve the qualified R2 series."""
import math
from r3_engine import calculate as engine_calc, config, export
from r2_io import AU, C, HERE, L, Q_, SWARM, YEAR, digest, peer, read

DEPENDENCIES=['mercury/out/mercury.json','mercury/out/reference_history.json','moon/out/moon.json',
    'collector/out/industrial_generator.json','collector/out/industrial_control.json',
    'beaming/out/beaming.json','../sim/out/statite_cap_v3.json','../v3_STATUS.md']
ZERO=dict(live_elements=0,first_sunlight_fraction_Lsun=0.,compute_mean_W=0.,
          factory_swarm_W=0.,engine_swarm_W=0.,Earth_swarm_W=0.)


def equivalent_year(history,required,allow_extension=False):
    for r in history:
        if r['active_pairs']>=required:
            return dict(year=r['year'],basis='inside published annual series')
    if allow_extension:
        a,b=history[-2:]; factor=b['active_pairs']/a['active_pairs']
        if factor>1:
            years=math.ceil(math.log(required/b['active_pairs'])/math.log(factor))
            return dict(year=b['year']+years,basis='ARCH extrapolation of final two unconstrained production rows',extra_years=years)
    return dict(year=None,basis='no crossing in published series')


def mapped_fraction(count,dense):
    tau=dense['bare_unshadowed_area_sum_fraction']/dense['PV_share_of_projected_area']/dense['uniform_sin_latitude_limit']
    return dense['first_photospheric_fraction']*math.expm1(-tau*count/dense['pairs'])/math.expm1(-tau)


def products():
    mercury=peer(DEPENDENCIES[0]); histories=peer(DEPENDENCIES[1]);moon=peer(DEPENDENCIES[2])
    assert mercury['revision']==moon['revision']==histories['revision']=='r3'
    ref=mercury['reference']; port=engine_calc(); elem=peer('collector/out/industrial_generator.json')
    dense=read(HERE/'out/dense_reference.json');current=read(HERE/'out/dense_reference_current_cap.json')
    gov=ref['growth']['regional']
    # The fastest published calendar that pays both for new machines and today's cohorts.
    good=[g for k,g in gov.items() if k.endswith('_bounded') and g['contemporaneous_fleet_net_GWh_per_current_annual_start']>0 and g['net_GWh_per_life_including_reinvestment']>0]
    sel=min(good,key=lambda x:x['realized_early_doubling_yr']);d=sel['requested_doubling_yr']
    bounded=histories['annual'][f'regional_{d}yr_bounded'];free=histories['annual'][f'regional_{d}yr_unconstrained']
    fast=min((h for k,h in histories['annual'].items() if k.startswith('regional_') and k.endswith('_unconstrained')),key=lambda h:h[-1]['year'])
    serv=ref['customer_energy']['regional'];district=ref.get('selected_districts',{}).get('regional',ref['district'])
    lag=math.ceil(serv['dispatch_to_load_yr'])
    age_W=[r['delivered_GWh']*1e9/(YEAR/3600) for r in serv['age_history']]
    orbit_lanes=ref.get('lane_geometric_slots',math.inf)
    def snapshots(hist):
        rows=[];slat=math.sin(math.radians(8))
        for i,x in enumerate(hist):
            # Fractional-equivalent cohort inventory; explicitly price annual retirements, culls and lag.
            total=0.;draw=0.
            for age,watts in enumerate(age_W):
                j=i-lag-age
                if j<0:continue
                n=hist[j]['dispatched_pair_equivalents'];total+=n;draw+=n*watts
            actual=x['active_pairs']
            expected_mean_W=draw*actual/total if total else 0
            raw=x['captured_fraction']
            unique=-slat*math.expm1(-raw/slat)
            rows.append(dict(year=x['year'],qualified_today=dict(ZERO),
                reference=dict(live_elements=actual,first_sunlight_fraction_Lsun=unique,
                    compute_mean_W=expected_mean_W,compute_peak_W=actual*serv['named_peak_kW']*1000,
                    factory_swarm_W=0.,engine_swarm_W=0.,Earth_swarm_W=0.,factory_site_count=x['districts'],
                    local_factory_available_mean_capacity_W=x['districts']*district['available_MJ_yr']*1e6/YEAR,
                    owner_raw_unshadowed_fraction_Lsun=raw,processed_ore_kg=x['processed_ore_kg'])))
        return rows
    official=snapshots(bounded)
    epoch=ref['reference_parameters']['plant_start_year']
    official=[dict(year=y,qualified_today=dict(ZERO),reference=dict(**ZERO,compute_peak_W=0.,factory_site_count=int(y==epoch),
                local_factory_available_mean_capacity_W=(district['available_MJ_yr']*1e6/YEAR if y==epoch else 0.),
                owner_raw_unshadowed_fraction_Lsun=0.,processed_ore_kg=None)) for y in (2026,2045,2100,epoch)]+official
    peak=max(official,key=lambda t:t['reference']['first_sunlight_fraction_Lsun'])
    assert peak['reference']['live_elements']<orbit_lanes
    first=next(x['year'] for x in official if x['reference']['live_elements']>0)
    yrset={2026,2045,2100,epoch,first,first+5,2200,2300,2400,2500,2700,3000,peak['year'],official[-1]['year']}
    chosen=[r for r in official if r['year'] in yrset]
    enddates={k:dict(qualified=None,bounded=equivalent_year(bounded,model['pairs']),
                     energy_positive_unconstrained=equivalent_year(free,model['pairs'],True),
                     fastest_energy_negative_unconstrained=equivalent_year(fast,model['pairs'],True))
              for k,model in [('v3_cap',dense),('contemporary_cap',current)]}
    scaling=[]
    for target in (1e-6,1e-3,.01,.1):
        year=ref['growth']['regional'][f'{d}yr_unconstrained']['dates'][str(target)]
        if year is None:continue
        x=next(row for row in free if row['year']==year)
        scaling.append(dict(year=year,owner_nominal_target=target,live_pairs=x['active_pairs'],
               owner_nominal_capture=x['captured_fraction'],outside_cap_same_count_Lsun=mapped_fraction(x['active_pairs'],dense),
               raw_ore_mass_Mercuries=x['processed_ore_kg']/C.mercury_mass.to('kg').m))
    for option in port['v2_withdrawn_planning_option']['options']:
        for scenario in option['cases']:
            need=scenario['dedicated_generators']
            scenario['earliest_reference_capacity_equivalent']=dict(qualified_year=None,
                bounded=equivalent_year(bounded,need),
                unconstrained_economically_positive=equivalent_year(free,need,scenario['captured_fraction_Lsun']<=1),
                unconstrained_earliest_including_negative=equivalent_year(fast,need,scenario['captured_fraction_Lsun']<=1),
                interpretation='Generator-equivalent inventory in compute campaign. Redirecting it removes compute revenue and requires a new head factory, receivers and transfers. These dates cannot commission an engine.')
    science=port['v3_optional_research_link']
    science['reference_generator_inventory_year_only']=equivalent_year(bounded,science['ideal_minimum_generators'])
    science['operational_date']=None
    energy_trade=[]
    for region,groups in ref['growth'].items():
        for key,g in groups.items():
            if not key.endswith('_bounded'):continue
            sc=ref['customer_energy'][region]
            energy_trade.append(dict(supply=region,doubling_request_yr=g['requested_doubling_yr'],
                early_realized_doubling_yr=g['realized_early_doubling_yr'],lifetime_compute_GWh=sc['lifetime_delivered_GWh'],
                positive_from_dispatch_service_only_yr=sc['payback_from_dispatch_years'],
                first_fill_imported_kg_per_peak_kW=sc['regional_kg_per_initial_commissioned_kW'],
                growing_flow_GWh_per_current_start=g['contemporaneous_fleet_net_GWh_per_current_annual_start'],
                lifetime_net_including_factory_GWh=g['net_GWh_per_life_including_reinvestment']))
    moons={}
    for phase,p in moon['industrial_reference']['phases'].items():
        v=p['reference_design'];moons[phase]=dict(commissioned_local_W=p['qualified_today']['customer_power_W'],
            local_process_on_W=v['industrial_power_while_producing_kW']*1e3,
            local_annual_generation_kWh=v['annual_generated_industrial_bus_kWh'],
            surface_installed_kg=v['surface_installed_hardware_kg'],swarm_feed_W=0.,
            L2_freight_trial_kg_yr=v['freight']['reference_received_kg_yr'],deployment_year=None)
    cal=dict(scenario=f'regional {d}-year requested doubling, site/ore limited, finite service life',
        epoch_assumption=ref['epoch_assumption'],first_active_year=first,selected_requested_doubling_yr=d,
        annual=official,samples=chosen,peak=peak,qualified_today_source=mercury['qualified_today']['archive'],
        definition='Calendar-year mean purchased compute electricity by lagged live cohort, after MERC operating duty, aging and outages. Proportional age mixing if aggregate cull differs from reconstructed cohorts. Fractional counts are expected pair-equivalents. Site capacity is separate self-generation. No dated lunar deployment. One sparse 0.65 AU band is cap-off, capped by its own slot ledger; uniform eight-degree angular belt is a shadow sensitivity at vanishing optical depth.',
        moon_phases=moons,energy_and_growth_trades=energy_trade,selected_service_economics={k:v for k,v in serv.items() if not isinstance(v,(list,dict))},
        bounded_district_count_ceiling=sel['max_developed_sites'],
        first_district_surface_work_mean_W=sel['first_operating_year']['work_by_resource']['surface_energy']*1e6/YEAR,
        unbounded_sensitivities=scaling,reference_end_state_dates=enddates,
        earth_freight_stress=ref.get('as_published_Earth_components',{}),
        notes_on_dates='ARCH equivalent-count extensions hold the last unconstrained owner growth factor beyond the last published year. The optical-depth interpolation uses a uniform relative fill in each of the exterior bands. Both use unpriced access to other radii; no exterior receiver, reserves, customer or deployment calendar is funded.')
    buying_factor=serv['lifetime_delivered_GWh']*1e9/(len(serv['age_history'])*YEAR/3600*serv['named_peak_kW']*1000)
    for name,design in [('dense_reference',dense),('dense_reference_current_cap',current)]:
        edges=design['first_sunlight_Sankey_W']
        design['duty_and_age_transfer_sensitivity']=dict(fraction=buying_factor,
            compute_mean_W=edges['compute_online_W']*buying_factor,
            curtailed_or_unpurchased_W=edges['compute_online_W']*(1-buying_factor),
            basis='MERC sparse customer lifetime useful energy per aggregate nameplate-hour. Applied to dense online output as a sensitivity, separate from the operating calendar.')
        export(name,design)
    port['reference_calendar_source']=cal['scenario'];port['reference_calendar_epoch']=epoch
    sha={key:digest(SWARM/key) for key in DEPENDENCIES}
    port['input_sha256_r3'].update(sha)
    cal['input_sha256']=sha
    arch=read(HERE/'round2/architecture.json')
    arch.update(round3_status='Two-column R3 release; R2 qualified portfolio retained, reference regional industrial work conditional.',
        engine_owner_revision='v3',firm_propulsion_demand_W=0.,qualified_today=dict(ZERO),
        reference_capture_target_Lsun=.10,capture_calendar=dict(file='capture_calendar.json',scenario=cal['scenario'],samples=chosen,
            qualified_r2_firm_growth=0.,reference_end_state_dates=enddates),
        end_state_reference=dense,end_state_contemporary_parent=dict(file='dense_reference_current_cap.json',pairs=current['pairs'],
            first_photospheric_fraction=current['first_photospheric_fraction'],delta_north_N=current['delta_north_N']),
        owner_revisions={k:peer(k).get('revision') for k in DEPENDENCIES[:6]},round3_input_sha256=sha,
        round2_field_scope='Inherited study fields, including cap, sparse recoil, service histories, input_sha256 and selections, retain their Round 2 scenarios. Use capture_calendar and end_state_reference for Round 3.')
    export('engine_interface',port);export('capture_calendar',cal);export('architecture',arch)
    for f in sorted((HERE/'round2').glob('*.json')):
        if f.stem in ['engine_interface','architecture','checks']:continue
        data=read(f); data['calculation_basis']='Frozen Round 2 sparse analyses carried forward, independent of the R3 dense design.'
        export(f.stem,data)


if __name__=='__main__':products()
