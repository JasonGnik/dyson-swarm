from r2_trades import *
from scipy.integrate import solve_ivp
def verify(peers):
    e=read(OUT/'element.json');b=e['operating_point'];h=read(OUT/'hosts.json');pk=read(OUT/'assembly_details.json');s=read(OUT/'selection.json')['selected']
    mass=h['installed_with_growth_kg']; frac=.95
    V=48;R=2*3*2.2e-8/4e-6
    # Remote constant-power load at the end of the installed emergency pair.
    I=(V-math.sqrt(V**2-4*R*550))/(2*R)
    occ=76*64/( (I*V+180)/.925)
    pressure=.86+2*.14
    F=S1/.55**2*625*pressure/299792458
    beta=F/((C.GM_sun/(.55*C.AU)**2).to('m/s^2').m*mass)
    Fwing=F/4
    align=thermo('Si',env(.55),age=2)
    mu=align['cosine'];trans=Fwing*.28*mu*math.sqrt(1-mu**2)/pressure
    # Roll disturbance due to one lost specular wing. Pessimistic full axial off-centre bound separately.
    torque=trans*12.5; full_torque=Fwing*(1-mu)*12.5
    t=align['PV_K'];flux=S1/.55**2
    def transient(T0,forcing,em,heatcap,times):
        sol=solve_ivp(lambda _,z:[(forcing-em*SIG*z[0]**4)/heatcap],(0,times[-1]),[T0],t_eval=times,rtol=1e-8,atol=1e-6)
        return [float(z) for z in sol.y[0]]
    ts=[0,.05,2,10,20,35,60,300,1800,2400]
    jam=transient(t,.86*flux,1.84*.845,320,ts)
    dark=transient(b['plate_K'],.86*140,1.78*.86,3.24*870+250,ts)
    def time_limit(T,limit,absorbed,em,c):
        if absorbed<=em*SIG*limit**4:return None
        from scipy.integrate import quad
        return quad(lambda z:c/(absorbed-em*SIG*z**4),T,limit)[0]
    gasdv=.8*24000*math.log(mass/(mass-35*frac))
    dm=s['drag_correction']['reboost_xenon_kg_yr']
    panel=625/4;d=.1;Ibeam=math.pi/64*(d**4-(d-.0016)**4)
    cap=math.pi**2*75e9*Ibeam/(2*25)**2
    def bay_load(scale):
        return thermo('III-V',env(1,sec=(30,160),radsec=(60,80)),age=19.99,stowed=.4,scale=scale)['eligible_load_W']
    pkggen=total([x for x in e['parts'] if x['subsystem']!='PV cassette'])
    # Unique assignment of shipping dunnage: all cassette trays/interleaf sheets in two customer racks.
    panel_specific=total([x for x in pk['packaging_parts'] if x['name'] in ['Face-supported folded cassette tray','Interleaf sheets','Bumper separator for faceplates']])
    common=(pk['packaging_kg']-panel_specific)/3
    rack=[pkggen*1.18+common]+[(e['mass_by_subsystem_kg']['PV cassette']+h['host_increment_kg'])*1.18/2+common+panel_specific/2]*2
    limit=max(rack)*30*9.80665
    pins=limit/(7*2*math.pi*.01**2);rail=limit/(4*(.06**2-.054**2))
    chrono={'0.000 s':'Opening the user undervoltage interlock forces rack power to zero. Compute state checkpoints live in nonvolatile storage.',
      '0.050 s':'Isolate endpoint. 2 mF at 1 kV stores 1 kJ. A switched 1 kΩ bleed takes 5.99 s to reach 50 V. Keep connector locked.',
      '2 s':'Independent 48 V lane on battery is live. EP processing lane has 550 W at head and draws routed 48 V input. Command spring feather.',
      '35 s':'Healthy gimbals reach stow; jammed wing stays exposed. Inner orbit hot fault screen below.',
      '60 s':'Independent coarse sun heads and inertial propagation restart. Failed vehicle broadcasts keep-out; nearby vehicles leave conflicting slot.',
      '5 min':'When sunlight returns, hold cell strings open, check insulation and temperatures. Stage MPPT one section at a time, then 48 V, then processor clock.',
      '15 min':'Assumed health test and dispatch window only. If restart fails, switch to reserve lane. Solids need no drain or repressurization.',
      '1 h':'Request an external servicing orbit; no booked rescuer. Use EP only while power/time margin exists.',
      'later':'Controlled parking or perigee lowering draws ring-fenced disposal reserve. No automatic recapture after battery exhaustion.'}
    faults=[dict(test='opening one tile',**thermo('III-V',env(1,sec=(30,160),radsec=(60,80)),fault_tiles=1)),
        dict(test='combined aging and Earth hot boundary',**thermo('III-V',env(1,sec=(100,380),radsec=(130,260),aged=True),age=20,stowed=.4)),
        dict(test='1.65x cap + aged + 15% sky loss',**thermo('Si',env(.55,1.65,(100,150),(80,120),True),age=10)),
        dict(test='fresh loss of entire inner load, jam normal',**thermo('Si',env(.55),fixed_mu=1.,demand=0))]
    budget=dict(energy_Wh=76*64,root_bus_V=48,round_trip_resistance_ohm=R,head_current_A=I,
        remote_voltage_V=V-I*R,one_pair_loss_W=I*I*R,hotel_safe_W=180,boost_eff=.925,EP_delivered_W=550,dark_hold_h=occ,
        dawn_dusk_refill_kg_yr=dm,nominal_20yr_reboost_kg=20*dm,usable_wet_delta_v_m_s=gasdv,
        inner_allocated_delta_v_m_s=35+20*5+100,Earth_disposal_and_acquisition_m_s=122.46+35)
    residual=b['dispatched_gross_W']-sum(b[k] for k in ['tap_loss_W','MPPT_loss_W','gen_trunk_loss_W','root_loss_W','endpoint_loss_W','leaf_loss_W','POL_loss_W','rail_W'])-HOTEL
    vals={'Pint_SI_source':abs((Q_(b['PV_direct_incident_W'],'W')/Q_(625,'m^2')).to('W/m^2').m-S1)<1e-6,
       'generator_named_parts_mass':abs(e['mass_kg']-total(e['parts']))<1e-7,
       'wet_material_mass':abs(sum(e['materials_by_mass_kg'].values())-e['mass_kg'])<1e-6,
       'host_mass':abs(sum(h['materials_by_mass_kg'].values())-h['host_increment_kg'])<1e-6,
       'rack_package_closure':abs(sum(rack)-pk['design_gross_kg'])<1e-6,
       '30g_one_pin_out':pins<180e6 and rail<180e6 and max(rack)<=1100,
       'PV_energy':abs(b['panel_residual_W'])<1e-6,'rack_energy':abs(b['rack_residual_W'])<1e-6,
       'electrical_end_to_end':abs(residual)<1e-5,'wired_load':abs(b['eligible_load_W']-1e5)<1e-4,
       'one_tile_out':faults[0]['thermal_pass'],'full_EP_dark_5_48h':occ>=5.48,
       'inner_sparse_allocation':gasdv>budget['inner_allocated_delta_v_m_s'],
       '20yr_named_meter_exceeds_conditional_debit':s['years'][2]['net_GWh']>0,
       'no_unaccepted_freight_credit':s['firm_growth_kW_yr']==0,'bay_n_minus_one_design':bay_load(.75)>99000}
    assert all(vals.values()),vals
    # Conservative non-customer surfaces: absorb all measured mixed secondary according to an engineering finish, plus direct solar.
    extras=[]
    for name,area,orient,alpha,eps,internal,sky in [('generator fins',40,.045,.105,.86,b['MPPT_loss_W'],1.78),
        ('endpoint fins',8,.045,.105,.86,b['endpoint_loss_W'],1.78),('hub shield',4.48,.12,.18,.84,HOTEL,1.6),
        ('booms frames and exposed cable',33,.55,.40,.80,b['tap_loss_W']+b['gen_trunk_loss_W']+b['root_loss_W'],2.0)]:
        di=area*S1*orient;si=area*190
        qi=di*alpha+si*eps+internal
        extras.append(dict(surface=name,reference_area_m2=area,direct_incident_W=di,secondary_incident_W=si,
            reflected_W=di*(1-alpha)+si*(1-eps),transmitted_W=0,internal_W=internal,radiated_W=qi,
            external_balance_W=di+si+internal-qi-di*(1-alpha)-si*(1-eps),lumped_skin_K=(qi/(area*sky*eps*SIG))**.25))
    for case,record,solar,secondary,bad in [
            ('Earth joint hot',faults[1],S1,480,True),
            ('inner cap aged',faults[2],S1*1.65/.55**2,250,True)]:
        for surface,area,mu,loss in [('generator fins',40,.045,record['MPPT_loss_W']),
               ('endpoint fins',8,.045,record['endpoint_loss_W']),('hub shield',4.48,.12,HOTEL),
               ('booms frames and exposed cable',33,.55,record['tap_loss_W']+record['gen_trunk_loss_W']+record['root_loss_W'])]:
            paint=(surface!='booms frames and exposed cable');alpha=.16 if paint else .4
            direct=area*mu*solar;inc=area*secondary;absorb=alpha*direct+.78*inc
            extras.append(dict(case=case,surface=surface,direct_incident_W=direct,secondary_incident_W=inc,
                reflected_W=direct+inc-absorb,transmitted_W=0,internal_W=loss,radiated_W=absorb+loss,
                lumped_skin_K=((absorb+loss)/(area*1.6*.85*.78*SIG))**.25,external_balance_W=0.))
    vals['ideal_rack_longeron_buckling_midframe']=math.pi**2*69e9*(.060**4-.054**4)/(12*1.7**2)>limit/4
    assert vals['ideal_rack_longeron_buckling_midframe']
    put('verification',dict(checks=vals,conditional_only=True,DC_residual_W=residual,baseline=b,faults=faults,
        dark_and_propulsion=budget,fault_timeline=chrono,times_s=ts,unfeathered_inner_open_PV_K=jam,
        time_from_loaded_to_447K_at_055_s=time_limit(t,447,.86*flux,1.84*.845,320),eclipsed_compute_plate_K=dark,
        legacy_dense_slot_deadline_min=84.7,new_peer_outages=peers['traffic']['formation_faults'],
        exposed_auxiliary_surface_ledger=extras,hydraulics=dict(shared_liquid_kg=0,flow_branches=0,fluid_added_per_repair_kg=0,one_tile_isolated_count=1,
         hardware_evidence='solid thermal path calculation; interface/contact/spreader conductance and vacuum cycling remain to be measured. R1 24.4/0.098 kPa invalidated'),
        structure=dict(heliocentric_beta_055_upper=beta,radial_pressure_force_055_N=F,cant_loss_transverse_force_N=trans,
          transverse_torque_Nm=torque,axial_asymmetry_torque_bound_Nm=full_torque,available_skew_wheel_Nms=2*.8*.08**2*520*.58,
          spring_feather_duration_s=35,wing_mode_Hz=mode(25),first_membrane_mode_Hz=.5*math.sqrt(2/.37*(1/25**2+1/6.25**2)),
          single_boom_buckling_upper_N=cap,design_per_boom_compression_N=12,eclipse_thermal_strain_stroke_m=25*14e-6*160,
          per_boom_bend_055_m=Fwing/25/2*25**4/(8*75e9*Ibeam)),
        packing=dict(grown_rack_kg=rack,load_g=30,one_pin_out_shear_MPa=pins/1e6,base_longeron_compression_MPa=rail/1e6,braced_length_m=1.7,pinned_Euler_N_per_longeron=math.pi**2*69e9*(.06**4-.054**4)/(12*1.7**2),axial_N_per_longeron=limit/4,
          assumed_allowable_MPa=180,as_built_shock_spectrum_known=False),
        bank_trade=[dict(active_fraction=x,delivered_EO20_W=bay_load(x),one_wing_out_W=bay_load(.75*x)) for x in [.64,.8,1.]],
        open_gates=['End-to-end source + dual-end disconnect + converter + compute calorimetry','20 year hot radiation, AO and directional impact test','Measured seasonal drag, encounter and disposal trajectory','Accepted manifest and acquisition energy','Measured tray vibration and survival','Manufacturing feed assays, local Si grade and import support']))
if __name__=='__main__':verify(capture())
