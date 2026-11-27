"""Independent dimensional closures, hazard sensitivities, fluid and structural screens."""
import math
import json
from scipy.integrate import solve_ivp
from element import (D,Q_,C,A,SIG,AU,MU,LIGHT,YEAR,pv,rad,powr,mis,front,rear,
                     spec,shadow,run,operate,output,side)

def checks(l,r,p,e):
    hot=e['bright_cap_stress']
    wet=e['mass_kg']; grown=e['wet_with_growth_kg']; s=p['flux']; n=l['n']
    tests={}
    def close(name,v,w,unit,tol=1e-7):
        err=abs((v-w).to(unit).magnitude)
        allowed=tol*max(1,abs(w.to(unit).magnitude))
        tests[name]=dict(absolute_residual=err,units=unit,pass_test=bool(err<=allowed))
        assert err<=allowed,name
    Q=Q_
    close('irradiance area luminosity',Q(e['P_sun_intercepted_W'],'W'),
          C.L_sun*Q(A,'m²')/(4*math.pi*(r*C.AU)**2),'W')
    close('materials to installed wet',sum(Q(v,'kg') for v in e['materials_by_mass_kg'].values()),Q(wet,'kg'),'kg')
    close('line items to installed wet',sum(Q(i['unit_mass_kg'],'kg')*i['count'] for i in e['parts']),Q(wet,'kg'),'kg')
    for label,b in [('EOL',p),('BOL',e['beginning_of_life_balance']),('cap',hot)]:
        close(label+' incident flux to exits',Q(b['flux'],'W/m²')*Q(A,'m²'),sum(Q(b[k],'W') for k in
              ('P_beamed_W','exhaust_kinetic_W','reflected_W','blanket_IR_W','rad_IR_W','trim_IR_W')),'W')
        close(label+' gross DC to loads',Q(b['P_electric_W'],'W'),sum(Q(b[k],'W') for k in
              ('PV_wiring_loss_W','MPPT_loss_W','feeder_loss_W','spine_loss_W','P_tx_input_W','pump_W','hotel_W','EP_bus_W')),'W')
        close(label+' thermal port to radiator',Q(b['rad_IR_W'],'W'),Q(b['radiator_internal_heat_W']+b['radiator_solar_W'],'W'),'W')
    flow=(spec['waste_heat_W']+3500)/(rad['coolant_cp_J_kgK']*rad['coolant_rise_K'])
    tile=l['ra']/n
    def line(d,length,mdot,dist=1):
        speed=mdot/rad['coolant_density_kg_m3']/(math.pi*d*d/4)
        re=rad['coolant_density_kg_m3']*speed*d/rad['fluid_viscosity_Pas']
        friction=64/re if re<2300 else .3164*re**(-.25)
        return dict(Re=re,speed_m_s=speed,drop_Pa=dist*friction*length/d*rad['coolant_density_kg_m3']*speed**2/2)
    pipes=dict(trunk=line(.040,20,flow),headers=line(.013,20,flow/(tile/10),.4),
               parallel_channel=line(.004,1,flow/(tile*20)))
    head=sum(x['drop_Pa'] for x in pipes.values())+25000
    q=(max(p['radiator_internal_heat_W'],hot['radiator_internal_heat_W'])/(l['ra']*rad['end_life_available_fraction']))*1.7
    fin=q*rad['branch_pitch_m']**2/(8*rad['fin_k_W_mK']*rad['fin_t_m'])
    fluidfilm=(flow/(tile*20))*rad['coolant_cp_J_kgK']*rad['coolant_rise_K']/(math.pi*.004*1*550)
    # 550 W/m²/K is conservative laminar film assumption, checked by thermal-vacuum tests.
    coldplate=max(p['radiator_mean_K'],hot['radiator_mean_K'])+fin+fluidfilm+3+2
    acc_r=(3*(1.2*(tile*(20*math.pi*.002**2+2*math.pi*.0065**2)+20*math.pi*.020**2+.005))/(4*math.pi))**(1/3)
    hyd=dict(flow_kg_s_bay=flow,pipe_network=pipes,allowance_fittings_and_plate_Pa=25000,
             head_required_Pa=head,head_available_Pa=rad['pump_head_Pa'],fin_max_delta_K=fin,
             coolant_film_drop_K=fluidfilm,plate_upper_K=coldplate,plate_limit_K=320,
             nominal_internal_plate_junction_K_at_0p0009_K_W=320+spec['waste_heat_W']*.0009,
             accumulator_proof_stress_MPa=1.5*4e6*acc_r/(2*.008)/1e6,
             Xe_density_in_tanks_kg_m3=e['propellant_kg']/(8*math.pi/6*1.18**3),
             COPV_wrap_proof_membrane_MPa=18*.59/(2*.014))
    # Nominal recoil bounds. Absorptivity model assumes opaque, normal specular reflection.
    srp=p['flux']/LIGHT*(l['pa']*1.1+l['ra']*(2-rad['alpha'])+l['ta']*1.8+l['blank_area']*1.9)
    # Lambertian IR from any visible face gives at most 2P/(3c) per face.
    ir_abs=(p['blanket_IR_W']+p['rad_IR_W']+p['trim_IR_W'])*2/(3*LIGHT)
    beam=p['P_beamed_W']/LIGHT
    pressure_force=srp+ir_abs+beam
    gravity=MU/(r*AU)**2
    accel=pressure_force/wet
    pitch=2*side
    margin=(pitch-math.sqrt(2*side**2+10**2))/2
    threshold=math.sqrt(2*margin/accel)
    needed=pressure_force*mis['exhaust_m_s']/(2*mis['ep_eff']*mis['vector_eff'])
    battery=powr['battery_modules']*4*.75*.9
    pause=3600*battery/(powr['safe_W']/1000+needed/1000)
    duty=grown*mis['dv_slot_m_s_yr']/YEAR/(powr['ep_reserved_W']*2*mis['ep_eff']*mis['vector_eff']/mis['exhaust_m_s'])
    I=wet*side**2/12
    angle=math.pi/180
    turn=4*3600
    torque=4*I*angle/turn**2
    H=2*I*angle/turn
    trim=l['ta']*.5*s/LIGHT*25
    orbital=dict(nominal_optical_SRP_N=srp,thermal_recoil_bound_N=ir_abs,beam_recoil_N=beam,
           beta_srp=srp/(wet*gravity),upper_beta_all=pressure_force/(wet*gravity),sun_gravity_m_s2=gravity,
           circular_speed_srp_m_s=math.sqrt(MU*(1-srp/(wet*gravity))/(r*AU)),
           dark_error_budget_m=margin,dark_uncontrolled_time_to_margin_s=threshold,one_day_free_drift_m=.5*accel*86400**2,
           full_dark_hold_electric_W=needed,battery_usable_kWh=battery,dark_hold_and_hotel_h=pause/3600,
           bright_srp_only_hold_and_hotel_h=battery*1000/(powr['safe_W']+1.63*needed),
           full_EP_and_hotel_dark_h=battery*1000/(powr['ep_reserved_W']+powr['safe_W']),hotel_only_h=battery/(powr['safe_W']/1000),ep_vector_thrust_N=powr['ep_reserved_W']*2*mis['ep_eff']*mis['vector_eff']/mis['exhaust_m_s'],
           grown_mass_worst_annual_EP_duty=duty,annual_dv_at_90pct_duty_m_s=.9*powr['ep_reserved_W']*2*mis['ep_eff']*mis['vector_eff']/mis['exhaust_m_s']/grown*YEAR,
           balanced_wear_Xe_per_head_kg=e['propellant_kg']/12,wheel_1deg_4h_peak_Nms=H,wheel_torque_Nm=torque,
           wheel_individual_Nms=14*.2**2*300,force_trim_nominal_torque_Nm=trim,
           disturbance_torque_example_Nm=srp*.10+beam*.5,disposal_dr_km=2*r*AU*(mis['dv_disposal_m_s']/2)/math.sqrt(MU/(r*AU))/1000)
    rho=wet/A
    chord=math.pi*(.08*.0018-.0018**2)
    Itr=4*chord*.6**2
    E=70e9
    EI=.35*E*Itr*(side/10+1) # joint compliance knockdown
    struct=[]
    for size in (100,120,140,150,200,250,500,1000,3000,10000):
        # Scaled bay replication and shared hub; deliberately optimistic for a larger monolith.
        lam=rho*size
        length=size/2
        total_EI=EI*(size/10+1)/(side/10+1)
        f=1.8751**2/(2*math.pi)*math.sqrt(total_EI/(lam*length**4))
        acceleration=2e-7*length
        d=(pressure_force/A+rho*acceleration)*size*length**4/(8*total_EI)
        struct.append(dict(side_m=size,replicated_mass_kg=rho*size**2,first_bending_Hz=f,tip_deflection_m=d,
                     isolated_fault_power_W=p['P_beamed_W']*(size/side)**2,accepted=f>=.05 and d<=.10))
    local_mode=.5*math.sqrt(25/(e['mass_by_subsystem_kg']['PV']/l['pa']))*math.sqrt(1+1/100)
    structure=dict(apertures=struct,local_1x10m_membrane_mode_Hz=local_mode,
         chord_Euler_2m_bay_N=math.pi**2*E*(math.pi/64*(.08**4-(.08-2*.0018)**4))/2**2,
         thermal_slide_10m_Al_to_CFRP_for_100K_m=10*100*(23e-6-1e-6),
         pressure_sag_1m_strip_m=(pressure_force/A)/(8*25),normal_slew_design_rad_s2=2e-7)
    # Dark near-isothermal per-square-metre cooling until onset of freeze. Latent heat excluded.
    def transient(start,caps,epsilon,flux_input,times):
        sol=solve_ivp(lambda t,x:[(flux_input-epsilon*SIG*(x[0]**4-3**4))/caps],(0,max(times)),[start],
                      t_eval=times,atol=1e-7,rtol=1e-8)
        return {str(t):float(v) for t,v in zip(times,sol.y[0])}
    times=[0,10,60,300,600,1800,3600]
    er=rad['eps']*(rad['sky_front']+rad['sky_back_clear']*(1-n*shadow/l['ra']))
    cap=2.376*900+.1508*4700+.15*750 # tile, channel contents, finish (header excluded conservatively)
    freeze_s=cap/(3*er*SIG)*(195**-3-p['radiator_mean_K']**-3)
    timecases=dict(PV_dark_K=transient(p['loaded_front_K'],pv['blanket_heat_capacity_J_m2_K'],front+rear,0,times),
                   PV_cap_open_step_K=transient(p['loaded_front_K'],pv['blanket_heat_capacity_J_m2_K'],front+rear,
                                    hot['flux']*pv['alpha'],times),
                   rad_dark_pre_freeze_K=transient(p['radiator_mean_K'],cap,er,0,[0,10,60,300,600]),
                   dark_195K_onset_s=freeze_s,drain_time_at_design_flow_s=(tile*(20*math.pi*.002**2+2*math.pi*.0065**2)+20*math.pi*.020**2+.005)*600/flow)
    m=mis['dust_threshold_g']
    base=(2200*m**.306+15)**-4.38+1.3e-9*(m+1e11*m*m+1e27*m**4)**-.36+1.3e-16*(m+1e6*m*m)**-.85
    # Canonical Grün coefficient for m² is 1e11, see ECSS-E-ST-10-04C Rev.1 draft, equation 10-1.
    flux=base*YEAR*r**-mis['dust_exponent']
    dust=dict(threshold_g=m,one_face_grun_1AU_m2_yr=base*YEAR,radial_proxy_m2_yr=flux,
              cumulative_hits_one_projected_area_lifetime=flux*A*mis['lifetime_yr'],
              patch_loss_fraction=1-math.exp(-flux*mis['lifetime_yr']*mis['dust_fatal_patch_m2']),
              one_m2_tile_loss_if_every_hit_fatal=1-math.exp(-flux*mis['lifetime_yr']),
              allowable_per_hit_fatal_probability_for_10pct_tile_loss=-math.log(.9)/(flux*mis['lifetime_yr']))
    stress={}
    for label,kw in [('cap_1p443',dict(solar=1.443)),('cap_1p63',dict(solar=1.63)),
                     ('half_light',dict(solar=.5)),('60deg_cosine',dict(solar=.5)),
                     ('stronger_degradation',dict(age=.65)),('aged_radiator',dict(solar=1.63,rad_alpha=.16,eps=.78)),
                     ('lost_sky_and_coating',dict(solar=1.63,rad_alpha=.16,eps=.78,sky_loss=.15)),
                     ('degraded_cap_feather_50deg',dict(solar=1.63*math.cos(math.radians(50)),rad_alpha=.16,eps=.78,sky_loss=.15)),
                     ('all_pumps_lost',dict(pump_on=False)),('poor_terminal_efficiency',dict(tx_eff=.25)),
                     ('quarter_radiator_capacity_lost',dict(heat_frac=.75))]:
        b=operate(l,r,**kw)
        stress[label]=dict(export_W=b.get('P_beamed_W',0),loaded_front_K=b.get('loaded_front_K'),reason=b.get('reason','dispatch at limits'))
    stress['one_service_bay_isolated']=dict(export_W=p['P_beamed_W']*(n-1)/n,reason='area-scaled upper estimate; shared house load persists')
    for name,truth in [('head',head<rad['pump_head_Pa']),('plate',coldplate<320),('attitude_torque',trim>orbital['disturbance_torque_example_Nm']),
                       ('nominal_slot_duty',duty<=1),('tile_deployment_envelope',l['bx']-l['w']-1>=math.sqrt(sum(x*x for x in spec['external_dimensions_m']))),
                       ('100m_mode',struct[0]['accepted'])]:
        tests[name]=dict(pass_test=bool(truth))
    output('verification.json',dict(checks=tests,hydraulics=hyd,orbit_attitude=orbital,structure=structure,
                                   transient=timecases,dust=dust,off_design=stress))
    return tests

if __name__=='__main__':
    l,r,p,e=run()
    print(checks(l,r,p,e))
