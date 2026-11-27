from r2_publish import *
def start(peers):
    orbit=[]
    for r in sorted(set(np.round(np.arange(.10,1.51,.025),4).tolist()+[.387,.82,.88,.94])):
        for t in ['Si','III-V','CIGS','perovskite']:
            b=thermo(t,env(r),age=10,stowed=2.25)
            theta=b['cant_deg']
            eligible=b['thermal_pass'] and t!='perovskite' and theta<=75
            mass=total(inventory(t,0))
            local=sum(x['mass_kg']*(1-x['import_fraction']) for x in inventory(t,0))
            orbit.append(dict(radius_AU=r,tech=t,command_deg=theta,pass_under_75deg=eligible,ungoverned_open_K=(.86*S1/r**2/(.845*1.84*SIG))**.25,
                solar_gravity_m_s2=(C.GM_sun/(r*C.AU)**2).to('m/s^2').m,hot_voltage_V=b['hot_string_V'],PV_K=b['PV_K'],
                capped_bus_W=b['max_MPP_bus_W'],rack_W=b['eligible_load_W'] if eligible else 0,
                conditional_load_W_per_gen_kg=b['eligible_load_W']/mass if eligible else 0,
                conditional_load_W_per_local_gen_kg=b['eligible_load_W']/local if eligible else 0,
                Mercury_circular_transfer_km_s=transfer(r),in_industrial_lane=.23<=r<=.30 or .48<=r<=.68))
    phases=[]
    for k,h in peers['light']['history'].items():
        for aged in [False,True]:
            result=[]
            for x in h:
                # Bound the hottest of the two wing antennas. Separate directional face irradiances.
                sc=max(x['wing_IR_W_m2'],key=sum)
                b=thermo('Si',env(float(k),x['solar_multiplier'],sc,x['edge_on_user_IR_W_m2'],aged),age=10,stowed=2.25)
                result.append(b)
            phases.append(dict(r_AU=float(k),aged=aged,phases=len(h),mean_rail_W=float(np.mean([b['eligible_load_W'] for b in result])),
              min_rail_W=min(b['eligible_load_W'] for b in result),max_open_K=max(b['open_K'] for b in result),
              max_junction_K=max(b['junction_K'] for b in result),max_endpoint_K=max(b['endpoint_fin_K'] for b in result)))
    g=inventory('III-V',0);fixed=total([x for x in g if x['subsystem'] in ['flight services','repair']]);sweep=[]
    for side in [10,20,25,100,1000,10000]:
        ratio=(side/25)**2
        # Tiling keeps cell current and voltage bounded. One article bus only below reference; no free bus removal on aggregation.
        mass=fixed*max(1,ratio)+(total(g)-fixed)*ratio
        b=thermo('III-V',env(1,sec=(30,160),radsec=(60,80)),scale=min(1,ratio),age=20,stowed=.4)
        sweep.append(dict(side_m=side,area_m2=side**2,generator_estimate_kg=mass,architecture='one piece' if side<=25 else 'equivalent of independent 25 m flown units',
             independent_25m_units=max(1,math.ceil(ratio)),EOL_single_or_aggregate_rail_kW=b['eligible_load_W']*max(1,ratio)/1000,
             monolithic_twin_boom_mode_Hz=mode(side),installed_host_count=max(1,math.ceil(ratio)),
             equivalent_outage_if_entire_monolith_kW=b['eligible_load_W']*max(1,ratio)/1000))
    massbounds=[]
    for sigma in [.1,.37,.75,1.5,3.]:
        massbounds.append(dict(assumed_kg_m2=sigma,allowed_generator_kg=sigma*625,difference_to_actual_grown_kg=sigma*625-1.18*total(g)))
    put('orbit_trade',dict(radius_sweep=orbit,cap_phase_screen=phases,aperture_sweep=sweep,unit_loading_sweep=massbounds))
    conv=[]
    for t in TECH:
        b=thermo(t,env(.65),age=10,stowed=2.25)
        rows=inventory(t,0);conv.append(dict(tech=t,literature_reference_eff=TECH[t][0],hot_voltage_V=b['hot_string_V'],
             blanket_kg_m2=total([x for x in rows if x['subsystem']=='PV cassette'])/625,gen_kg=total(rows),rail_W=b['eligible_load_W'],
             eligible=t!='perovskite' and b['thermal_pass'],reason='coupon only; unqualified hot life' if t=='perovskite' else 'conditional'))
    opt=[]
    S=S1/.65**2
    for name,throughput,eta,hot,sink,c,kg in [('4x concentrator / III-V',.88,.185,450,405,4,2.5),
        ('closed Brayton',.85,.26,1100,500,200,5.),('thermionic',.87,.12,1700,470,1500,3.4),('TPV',.85,.34,2450,325,10000,5.2)]:
        cavity=SIG*.8*(hot**4-sink**4)*625/c
        useful_heat=max(0,S*625*throughput-cavity);electric=useful_heat*eta
        waste=useful_heat-electric;extra=waste/(2*.85*.85*SIG*sink**4)
        opt.append(dict(type=name,receiver_K=hot,sink_K=sink,assumed_optical_throughput=throughput,internal_efficiency=eta,
          cavity_loss_W=cavity,gross_W=electric,cold_waste_W=waste,extra_condenser_m2=extra,
          converter_plus_condenser_kg=kg*625+extra*3,source='R1 trade assumptions; optimistic clear condenser, excludes flight services, process and deployed mechanism qualification',qualified_at_named_load_W=0))
    tile=[]
    for sig in [.8,1.5,4.5]:
        tile.append(dict(areal_mass_kg_m2=sig,converter_tile_kg=sig*625,scope='PV subassembly only' if sig==.8 else 'integrated tile prototype',flight_bus_and_customer_excluded=True))
    assumptions=dict(DC_to_RF=.5,link_capture=.5,RF_to_DC=.60,local_converter=.95)
    opt.append(dict(type='integrated PV/RF tile + receiver',mass_options=tile,assumptions=assumptions,
        DC_required_per_100kW_customer=1e5/math.prod(assumptions.values()),waste_at_sender_per_100kW_W=1e5/math.prod(assumptions.values())*.5,
        RF_receive_heat_per_100kW_W=1e5/.95/.60*(1-.60),qualified_at_named_load_W=0))
    opt.append(dict(type='solar pumped laser + electrical receiver',assumed_optical_eff=.045,receiver_electric_eff=.45,capture=.5,
       useful_electrical_upper_W=S*625*.045*.45*.5,receiver_waste_W=S*625*.045*.5*.55,qualified_at_named_load_W=0))
    put('conversion_trade',dict(direct=conv,alternatives=opt,archived_detailed_heat_engines='../round1/out/conversion_trade.json',
      first_customer_options=[dict(type='R1 remote external 10 kW block',source_DC_W=281890,incremental_host_kg=31810,firm_W=0),
         dict(type='R1 existing service host own PV',available_W=30150,load_W=10000,incremental_receiver_kg=0,host_already_installed_required=True,firm_W=0),
         dict(type='R2 BEAM 100 m cable',source_W=322000,load_connector_W=peers['BEAM']['reference_feeder']['conditioned_user_W'],feeder_kg=peers['BEAM']['installed_feeder_kg'],load_heat_sink_external=True),
         dict(type='R2 co-located',source_W=read(OUT/'element.json')['P_bus_dispatched_W'],meter_W=100000,feeder_included=True,firm_W=0)]))
def transfer(r):
    a=.387*C.AU.to('m').m;b=r*C.AU.to('m').m;mu=C.GM_sun.to('m^3/s^2').m
    return (abs(math.sqrt(mu/a)*(math.sqrt(2*b/(a+b))-1))+abs(math.sqrt(mu/b)*(1-math.sqrt(2*a/(a+b)))))/1000
def mode(L):
    I=math.pi/64*(.10**4-(.10-2*.0008)**4)
    return 1.875**2/(2*math.pi*L**2)*math.sqrt(2*75e9*I/3.1)
if __name__=='__main__':start(capture())
