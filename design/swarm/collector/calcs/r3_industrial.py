"""Run with project Python -B. An immutable R2 generator is the industrial redesign parent."""
from collections import Counter
import hashlib,json,math
from pathlib import Path
from r3_parts import body,reference,REMOVE,MIX
from r3_checks import feedback,wing_compare,manufacturing
from r3_orbit import planets,demand,evaluate,rolling,PRESS,YEAR,GM,R,AU
from r2_physics import ROOT,C,env,thermo,save_json,Q_,load_params
import numpy as np
P=load_params(ROOT/'params.yaml')['round3_industrial']
OUT=ROOT/'out';PARENT=ROOT/'round2/out/industrial_generator.json'
def put(name,content):
    path=OUT/(name+'.tmp-r3');save_json(path,dict(content,revision='r3'));path.replace(OUT/(name+'.json'))
def total(rows):return sum(p['mass_kg'] for p in rows)
def chemistry(rows):
    m=Counter()
    for p in rows:
        assert abs(sum(p['composition'].values())-1)<1e-7
        for k,f in p['composition'].items():m[k]+=f*p['mass_kg']
    m.update({k:0 for k in ('Xe','Ga','Ge','In','Ag')})
    assert abs(sum(m.values())-total(rows))<1e-7
    return dict(m)
def capacity(kg,fill):
    return P['effective_impulse_vector_fraction']*P['Mg_Isp_s']*C.g0.to('m/s^2').m*math.log(kg/(kg-P['usable_propellant_fraction']*fill))
def size(kg,dv,isp,vector=.65):
    return kg*(-math.expm1(-dv/(isp*9.80665*vector)))/.90
def signed_cases(ts,pos,kg):
    return {n:evaluate(ts,pos,72,kg,**kw) for n,kw in [
        ('nominal',{}),('trim_time_reserved',dict(available=.8)),('one_pair_parked_and_trim',dict(available=.6,albedo=.65)),
        ('persistent_10pct_shadow',dict(solar=.90,available=.6,albedo=.65)),('phase_90_deg',dict(phase=np.pi/2,available=.6,albedo=.65)),
        ('phase_180_deg',dict(phase=np.pi,available=.6,albedo=.65))]}
def heat():
    # Upper-bound every nonjet watt as pod heat. Weakest case has one failed petal and three working pairs of pipes.
    rows=[]
    for live in (4,3,2):
        q=1200*(1-.18);area=live*.5
        # Shaded edge, local PV IR and 3 deg solar error. All solar/IR numbers are sizing allowances.
        incoming=.16*(PRESS*C.c.to('m/s').m)*math.sin(np.deg2rad(3.5))+.78*160
        skin=((q/area+incoming)/(1.55*.78*C.sigma_SB.to('W/m^2/K^4').m))**.25
        qpipe=q/(2*live)
        rise=(q/area)*.125**2/(2*160*.0025)+qpipe*.12
        rows.append(dict(live_petals_per_pod=live,waste_W=q,skin_K=skin,peak_case_K=skin+rise,each_pipe_W=qpipe,
                         accepted_at_full_power=bool(skin+rise<400 and qpipe<=170)))
    return rows
def release():
    parent=json.loads(PARENT.read_text());refill=P['Mg_fill_kg']
    rows=body(parent,refill);ref=reference(rows)
    mass=total(rows);refkg=total(ref);host=parent['host_incremental_kg'];grown=(mass+host)*1.18
    refgrown=(refkg+host)*1.18
    ts,pos=planets(365)
    cases=signed_cases(ts,pos,grown);mature=signed_cases(ts,pos,refgrown)
    # Whole-article kinematics includes unchanged compute host. Grown ref article can need a longer Mg cartridge.
    def required(z):return P['commissioning_m_s']+P['retirement_m_s']+P['station_impulse_margin']*max(z[k]['residual_max_rolling20_m_s'] for k in ['one_pair_parked_and_trim','phase_90_deg','phase_180_deg'])
    ref_fill=refill
    while capacity(refgrown,ref_fill)<required(mature):
        ref_fill+=2
        ref=reference(body(parent,ref_fill));refkg=total(ref);refgrown=(refkg+host)*1.18
        mature=signed_cases(ts,pos,refgrown)
    base_req=required(cases)
    if capacity(grown,refill)<base_req:raise ValueError('primary fill does not close')
    # One daily feed-forward time series and half-cadence rerun on the identical reference.
    t2,p2=planets(180)
    coarse=evaluate(t2,p2,72,grown,available=.6,albedo=.65)
    tests=[evaluate(ts,pos,A,grown) for A in (0,32,72,128,288,512)]
    base=parent['operating_point'];ve=1800*9.80665
    worst_dv=cases['one_pair_parked_and_trim']['residual_max_rolling20_m_s']
    energy=grown*worst_dv*ve/(2*.18*.65)
    warmstandby_W=P['hot_standby_W']*(1-cases['one_pair_parked_and_trim']['days_fraction_fully_photonic'])
    newhotel=P['normal_nonpropulsive_hotel_W']+P['control_hotel_W']+warmstandby_W+energy/(20*YEAR)
    b=thermo('Si',env(.65),stowed=2.25,hotel_W=newhotel)
    full=thermo('Si',env(.65),stowed=2.25,hotel_W=220+18+2400)
    # Inclination replay adds no housekeeping onto the R2 budget of 480 W. New hotel explicitly replaces it.
    sensible=heat()
    vabs=PRESS*C.c.to('m/s').m*(1-.82)*72*2**-.5
    incident=PRESS*C.c.to('m/s').m*72*2**-.5
    emit=(vabs/(72*(.72+.10)*C.sigma_SB.to('W/m^2/K^4').m))**.25
    dry=mass-refill;current_import=sum(x['mass_kg']*(1-x['current_mercury_fraction']) for x in rows);target_import=sum(x['earth_kg'] for x in ref)
    pnew=chemistry(rows);refmat=chemistry(ref)
    summary=dict(source=parent['product'],mass_kg=mass,dry_mass_kg=dry,propellant_kg=refill,propellant_material='Mg',
        wet_with_growth_kg=1.18*mass,areal_density_kg_m2=mass/625,parts=rows,materials_by_mass_kg=pnew,
        specific_power_W_kg=b['max_MPP_gross_W']/mass,bus_specific_power_W_kg=b['max_MPP_bus_W']/mass,
        P_sun_intercepted_W=b['PV_direct_incident_W'],P_wired_bus_W=b['max_MPP_bus_W'],P_electric_W=b['max_MPP_gross_W'],
        P_electric_dispatched_W=b['dispatched_gross_W'],P_bus_dispatched_W=b['bus_W'],P_named_load_W=b['eligible_load_W'],operating_point=b,
        installed_system_mass_kg=mass+host,first_fill_precision_import_kg=sum(x['mass_kg']*x['import_fraction'] for x in rows),
        current_grade_earth_import_kg=current_import,current_grade_earth_import_fraction=current_import/mass,
        reference_earth_import_kg=target_import,reference_earth_import_fraction=target_import/refkg,reference_mass_kg=refkg,
        mass_by_subsystem_kg={g:total([p for p in rows if p['subsystem']==g]) for g in sorted({p['subsystem'] for p in rows})},
        product='625 m² industrial Si PV generator with separately metered photon vanes and solid-Mg backup',propulsion='hybrid photon trim and gas-free Mg EP, design reference only',
        solar_trim_area_m2=72,additional_solar_incident_on_trim_W=incident,reference_mercury_made_fraction=1-target_import/refkg,
        material_recipes={p['material']:p['composition'] for p in rows},engineering_reference='industrial_localization.json',control_reference='industrial_control.json',firm_commissioned_load_W=0,
        status='R3 conditional sparse cap-off industrial article; no accepted slot, qualified Mg engine or factory origin',
        provenance='R2 physical parts retained where identified; all new dimensions, efficiencies, processing grades and 20-year life are unverified design assumptions.')
    element=dict(parent,**{})|summary
    refimp=Counter();reflocal=Counter()
    for p in ref:
        for el,v in MIX[p['import_stock']].items():refimp[el]+=v*p['earth_kg']
    for k,v in refmat.items():reflocal[k]=v-refimp[k]
    assert min(reflocal.values())>=-1e-6
    count=math.ceil(C.L_sun.to('W').m*1e-6/b['PV_direct_incident_W'])
    loc=dict(parent_reference=dict(mass_kg=parent['mass_kg'],Earth_import_kg=sum(p['mass_kg']*(p['import_fraction'] if p['material'] in ('Al','glass') else 1.) for p in parent['parts'])),
        current_grade=dict(mass_kg=mass,earth_import_kg=current_import,mercury_made_fraction=1-current_import/mass,demonstrated_mercury_fraction=0),
        reference=dict(parts=ref,mass_kg=refkg,propellant_kg=ref_fill,propellant_material='Mg',dry_mass_kg=refkg-ref_fill,installed_with_host_grown_kg=refgrown,
        earth_import_kg=target_import,earth_import_fraction=target_import/refkg,mercury_made_fraction=1-target_import/refkg,
        materials_by_mass_kg=refmat,earth_materials_by_mass_kg=dict(refimp),mercury_materials_by_mass_kg=dict(reflocal),
        import_ceiling_at_95pct_kg=.05*refkg,headroom_kg=.05*refkg-target_import,import_kg_per_100kW_customer_kW=target_import/100,
        checks='Installed flight article only, excludes plant/capital, repair, reagents and all shipment hardware; zero qualified Mercury production.'),
        scale=dict(generator_count_for_1e_minus6_Lsun=count,prior_Xe_kg=count*35,new_Xe_kg=0,new_initial_Mg_kg=count*refill,
            reference_initial_Mg_kg=count*ref_fill,reference_first_fill_Earth_kg=count*target_import,
            atmosphere_Xe_equivalents_before=count*35/2e12,atmosphere_Xe_equivalents_after=0,
            design_floor_import_kg_per_year_if_replaced_every_20yr=count*target_import/20),parent_sha256=hashlib.sha256(PARENT.read_bytes()).hexdigest())
    trade=[]
    for label,isp,eff,ev in [('Mg Hall',1800,.18,'derated from measured Mg Hall anode data; gas-free neutralizer unverified'),
                        ('Al cathodic arc',800,.10,'metal plasma experiment family; assumed system Isp/efficiency'),
                        ('S pulsed discharge',550,.08,'solid S discharge experiment; assumed system Isp/efficiency'),
                        ('Na ion',1800,.20,'laboratory Na ion-source evidence only; assumed system Isp/efficiency')]:
        trade.append(dict(option=label,assumed_Isp_s=isp,assumed_wall_efficiency=eff,fill_for_common_delta_v_kg=size(grown,base_req,isp),
                          wall_energy_for_common_delta_v_MWh=grown*base_req*isp*9.80665/(2*eff*.65)/3.6e9,evidence=ev))
    ctrl=dict(method='IAS15 perturbing planets, prescribed 8 degree inclined circular slot, sunlight/cap off, 100 yr sampled daily. Four forcing bodies, paired-control convex hull. Residual is sufficient by construction; no autonomous orbit or collision clearance.',
        software='collector/calcs/r3_orbit.py',grow_mass_with_compute_kg=grown,actuator_scale_sweep=tests,service_cases=cases,reference_service_cases=mature,
        historical_20yr_reference_m_s=96.76854488332263,full_impulse_reserve_case_m_s=base_req,reference_impulse_reserve_case_m_s=required(mature),
        available_delivered_delta_v_m_s=capacity(grown,refill),reference_available_delivered_delta_v_m_s=capacity(refgrown,ref_fill),regular_ops_electric_GWh_20yr=energy/3.6e12,
        propulsion_peak_input_W=2400,propulsion_peak_delivered_N=2*2400*P['wall_to_jet_efficiency']*P['effective_impulse_vector_fraction']/ve,minimum_two_pod_bus_W=full['bus_W'],
        powered_actuator_average_W=18,original_hotel_W=480,revised_average_hotel_W=newhotel,operating_point_during_full_burn=full,heat=sensible,
        vane_heat_W=vabs,vane_reflected_W=incident-vabs,vane_incident_W=incident,vane_equilibrium_K=emit,
        dark_safe_h=20*64*.925/180,propellant_trades=trade)
    ctrl.update(daily_minus_180_steps_yr_residual_m_s=worst_dv-coarse['residual_max_rolling20_m_s'],wing_only=wing_compare(ts,pos,grown,cases),
        worst_conjunction_feedback=feedback(ts,pos,grown,cases['one_pair_parked_and_trim']),standby_budget_W=warmstandby_W,
        full_life_station_and_idle_MWh=(energy+warmstandby_W*20*YEAR+18*20*YEAR)/3.6e9)
    current_stock=Counter()
    for p in rows:
        for el,f in p['composition'].items():current_stock[el]+=p['mass_kg']*p['current_mercury_fraction']*f
    loc['bridge_same_hardware_local_qualified_Mg']=dict(mass_kg=mass,earth_kg=current_import-refill,mercury_made_fraction=1-(current_import-refill)/mass)
    loc['manufacturing']=manufacturing(loc)
    current_case=dict(reference=dict(mercury_materials_by_mass_kg=current_stock,earth_import_kg=current_import,mass_kg=mass,parts=[]))
    loc['manufacturing']['current_estimate']=manufacturing(current_case)['reference_estimate']
    loc['reference']['scheduled_20yr_replacement_import_kg']=sum(x['earth_kg']*(math.ceil(20/x['exchange_interval_yr'])-1) for x in ref)
    loc['reference']['scheduled_20yr_replacement_wet_hardware_kg']=sum(x['mass_kg']*(math.ceil(20/x['exchange_interval_yr'])-1) for x in ref)
    loc['reference']['shop_wear_and_district_import_kg']=None
    loc['reference']['localization_steps']=[dict(step='Qualify Mg billet only',Earth_import_kg=current_import-refill,mass_kg=mass),
         dict(step='Replace imported Si cell and qualify local wafers plus screened contacts',Earth_import_kg=current_import-refill-next(z['mass_kg'] for z in rows if z['name']=='Diced active cells')+.24,mass_kg=mass),
         dict(step='Complete resized structural, thermal, hybrid electronic substrate and actuator lines',Earth_import_kg=target_import,mass_kg=refkg)]
    ctrl['depot_comparison']=dict(refill_mass_kg=20,canister_kg=3,assumed_accepted_receipt=.90,assumed_handling_loss=.02,
       surface_dispatch_kg_per_accepted_fill=(20+3)/(.9*.98),fleet_visits_per_year_if_one_refill_per_life=count/20,
       case='One optional 20 kg maintenance fill per 20 yr; fuel-only calculation omits carrier, circularization, depot and flight acceptance.',firm_depot_kg_yr=0)
    ph=ctrl['service_cases']['nominal']
    wc=ctrl['service_cases']['one_pair_parked_and_trim']
    ctrl['attitude']=dict(RCD_surface_m2=4,RCD_delta_reflectivity_assumed=.15,RCD_force_upper_N=PRESS*4*.15,
       RCD_translation_upper_20yr_m_s=PRESS*4*.15*20*YEAR/grown,CoM_translation_if_20kg_pack_moves_0p6m_m=20*.6/grown,
       CoM_translation_torque_Nm=PRESS*625*1.14*20*.6/grown,
       disturbance_torque_if_CoP_off_50mm_Nm=PRESS*625*1.14*.05,
       differential_tip_torque_Nm=2*(PRESS*9*.4)*29.5,roll_torque_from_transverse_tip_pair_Nm=2*(PRESS*9*.25)*9.8,
       steering_cycle_30min_lifetime=20*YEAR/1800,gimbal_assumed_max_torque_Nm=.20,
       gimbal_required_90deg_in_30s_Nm=1.8*4*(math.pi/2)/30**2,
       trim_authority_fraction_reserved=.20,wheel_skew_momentum_Nms=3.088384)
    # Demonstrated Earth air inventory is a separate external comparison. No transport hardware is designed here.
    gms=GM;src=.387*AU;dest=.65*AU
    dv=abs(math.sqrt(gms/src)*(math.sqrt(2*dest/(src+dest))-1))+abs(math.sqrt(gms/dest)*(1-math.sqrt(2*src/(src+dest))))
    packaged=ctrl['depot_comparison']['surface_dispatch_kg_per_accepted_fill']
    transfer_mass=(packaged+10)*math.expm1(dv/ve)
    ctrl['depot_comparison'].update(coplanar_parking_to_lane_dv_m_s=dv,assumed_depot_delivery_carrier_dry_kg=10,
         transfer_propellant_lower_kg=transfer_mass,dispatch_lower_bound_with_one_way_carrier_kg=packaged+10+transfer_mass,
         one_way_transfer_electric_MWh=transfer_mass*ve**2/(2*.18)/3.6e9,
         gross_Mg_feed_toward_one_fill_kg=20/(.90*.98)+transfer_mass)
    depot_snapshot=ROOT/'notes/peer_inputs/MDRIVE_R3_receipt.json'
    active_driver=ROOT.parent/'massdriver/out/massdriver.json'
    if active_driver.exists():
        driver=json.loads(active_driver.read_text())['mercury']
        peer={k:driver[k] for k in ('annual_gross_kg','surface_budget_MJ_per_kg','qualified_surface_to_lane_t','certified_payload_g_limit')}
        save_json(depot_snapshot,peer)
    else:peer=json.loads(depot_snapshot.read_text())
    ctrl['depot_comparison'].update(peer_surface_capacity=peer,
         surface_input_MWh_for_accepted_refill_and_carrier=ctrl['depot_comparison']['dispatch_lower_bound_with_one_way_carrier_kg']*peer['surface_budget_MJ_per_kg']/3600)
    def stamp(path): return hashlib.sha256((ROOT.parent/path).read_bytes()).hexdigest()
    ctrl['input_sha256']={i:stamp(i) for i in ['evals/orbit.py','collector/round2/out/industrial_generator.json','collector/params.yaml','mercury/params.yaml']}
    ctrl['checks']=dict(chemistry_and_mass_close=abs(sum(pnew.values())-mass)<1e-6 and abs(sum(refmat.values())-refkg)<1e-6,
        zero_Xe_in_both=pnew['Xe']==refmat['Xe']==0,signed_trim_increments=ph['negative_radial_increment_N']>0 and ph['positive_radial_increment_N']>0,
        reference_95pct=(1-target_import/refkg)>=P['local_reference_minimum'],full_thrust_exceeds_peak=ctrl['propulsion_peak_delivered_N']>wc['peak_residual_N'],
        healthy_and_single_petal_thermal=sensible[0]['accepted_at_full_power'] and sensible[1]['accepted_at_full_power'],
        repeated_heat_pipe_failure_derates=not sensible[2]['accepted_at_full_power'],reference_reserve=capacity(refgrown,ref_fill)>required(mature),
        bus_and_customer_close=abs((Q_(b['dispatched_gross_W'],'W')-Q_(sum(b[k] for k in ['tap_loss_W','MPPT_loss_W','gen_trunk_loss_W','root_loss_W','endpoint_loss_W','leaf_loss_W','POL_loss_W','rail_W'])+newhotel,'W')).to('W').m)<.001)
    assert all(ctrl['checks'].values()),ctrl['checks']
    assert 0<target_import/refkg<=.05 and all(abs(x['mass_kg']-x['unit_mass_kg']*x['count'])<1e-8 for x in rows+ref)
    assert b['thermal_pass'] and full['thermal_pass'] and abs(b['rail_W']-1e5)<.01 and pnew['Xe']==0 and refmat['Xe']==0
    put('industrial_localization',loc);put('industrial_control',ctrl);put('industrial_generator',element)
    from r3_report import render
    render(element,loc,ctrl)
    return element,loc,ctrl
if __name__=='__main__':release()
