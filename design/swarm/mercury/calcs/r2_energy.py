"""Price customer-meter work and cargo to the same electrical port. Values in kg, MJ, W."""
import math
from collections import Counter
from r2_physics import process, YEAR_H, SIGMA
from r2_growth import setup

def flight_recipe(c):
    # Local fabrication only where the supplier's component function tolerates it.
    mass=c['mass_kg']; finished=Counter();sold=Counter()
    for row in c.get('parts',[]):
        kg=row['mass_kg']; mat=row.get('material')
        # Preserve complete electronic, compound, alloy and flight-PV procurements.
        # Generic Al structure can be formed locally subject to its own bought fittings.
        if mat=='Al' or mat=='glass':
            local=kg*(1-row['import_fraction'])
            fractions={'Al':1} if mat=='Al' else {'Si':.467,'O':.533}
            for el,v in fractions.items():finished[el]+=local*v
            sold[row['name']]+=kg-local
        else:sold[row['name']]+=kg
    # If a peer publishes supplier BOM as an auxiliary file, preserve all unitemized mass as purchased.
    remainder=mass-sum(finished.values())-sum(sold.values())
    assert remainder>-.01,(remainder,mass)
    sold['unitemized supplier allotment']+=max(0,remainder)
    if not finished: # early interface lacking child chemistry: bound by all-purchased
        return dict(mass_kg=mass,purchased_kg=mass,local_finished_kg={},feed_kg=0,process_electric_MJ=75*mass,grade_basis='all purchased')
    gross={k:v/.85 for k,v in finished.items()}
    red={k:v for k,v in gross.items() if k=='Al'} # Conservative metal route, limit O in product independently
    r=process(finished,gross,red)
    return dict(mass_kg=mass,purchased_kg=sum(sold.values()),purchased_by_material_kg=dict(sold),
                grade_basis='published component chemistry; imported active and precision SKUs',
                dry_shop_kg=mass-c.get('propellant_kg',0),separate_fluid_fill_kg=c.get('propellant_kg',0),**r)
def host(c,beam,arch=None):
    watts=min(100000,c.get('P_named_load_W',100000),c.get('P_wired_bus_W',c['P_electric_W']))
    area=watts/(2*.84*.80*SIGMA*(320**4-150**4))
    # 100 kW purchaser. PV thermal, feeder losses and computing heat each have their own boundary.
    parts=[('compute enclosures and processor drawers',180,.85,'8 drawers 0.8 x 0.6 x 0.45 m'),
           ('shielded rack and latch structure',140,.2,'2.4 x 1.6 x 2 m'),('cold plates and redundant transport',115,.35,'8 plates 0.8 x 0.6 x 0.04 m plus two 8 m trunks'),
           ('cooler DC and fault memory',45,.85,'0.6 x 0.4 x 0.4 m'),
           ('shaded radiator',2.5*area,.15,f'{area:.1f} m2 planform at 320 K'),
           ('100 m power feeder',float(beam.get('feeder_installed_kg',355.8)),0,'peer BEAM DC feeder and conversion')]
    if arch and arch.get('revision')=='r2':
        parts=[(p['name'],p['total_kg'],p['import_mass_fraction'],p['dimensions']) for p in arch['parts']]+[parts[-1]]
        area=arch['radiator_planform_m2']
    imp=sum(kg*share for _,kg,share,_ in parts)+float(beam.get('feeder_import_kg',50))
    return dict(named_load='100 kW co-located orbital compute electronics connector',meter_W=watts,
         mass_kg=sum(x[1] for x in parts),purchased_kg=imp,radiator_planform_m2=area,parts=[
         dict(name=n,mass_kg=m,purchased_fraction=(impf if n!='100 m power feeder' else float(beam.get('feeder_import_kg',50))/m),envelope=d) for n,m,impf,d in parts])
def routes(c,beam,flight,arch=None,orbits=None):
    h=host(c,beam,arch); useful=c['mass_kg']+h['mass_kg'];local=h['mass_kg']-h['purchased_kg']
    # Merchant uplink to a near-Mercury orbital customer: packaged cryogenic carrier concept.
    # Common ideal hydrolox effective exhaust + dry tank/engine mass grows with propellant.
    isp=440.;dv=3650.;z=math.exp(dv/(isp*9.80665))-1
    carrier_fixed=.12*useful;structural=.16
    prop=z*(useful+carrier_fixed)/(1-z*structural);dry=carrier_fixed+structural*prop
    o=prop*6/7;hyd=prop/7
    # Insulated LOX / LH2 tank screen: individual fluid chambers, finite wall and minimum gauge.
    tanks=[]
    for name,fluid,rho,stress in [('LOX',o,1140,120e6),('LH2',hyd,70,120e6)]:
        volume=fluid/rho/.92;r=(volume*3/(4*math.pi))**(1/3)
        thick=max(.0015,.3e6*r/(2*stress))
        m=4*math.pi*r*r*(thick*2700+5)*1.3
        tanks.append(dict(fluid=name,fluid_kg=fluid,radius_m=r,wall_m=thick,mass_including_insulation_and_support_kg=m))
    tankmass=sum(x['mass_including_insulation_and_support_kg'] for x in tanks)
    assert dry>tankmass
    surface_fab=flight['process_electric_MJ']+h['mass_kg']*180
    loc={p["site"]:p for p in (orbits or {}).get("cases",[])}
    near_avail=loc.get("LEO",{}).get("mean_load_W",60000)/100000
    # Perihelion endpoint is a conditional lower operating screen. Survival failure means zero firm delivery.
    Hg=loc.get("Mercury_peri",{}).get("mean_load_W",20000)/100000
    r=[]
    for name,placed,transit,extraMJ,additional_imp,performance in [
        ('Near-Earth wired compute, Earth manufacture',0,.15,0,useful,near_avail),
        ('Mercury parking orbit, cryogenic cargo',useful+dry+prop,.15,prop*60+dry*220,flight['purchased_kg']+h['purchased_kg']+prop+dry*.6,Hg),
        ('Mercury parking orbit, purified local LOX',useful+dry+prop,.15,prop*60+dry*220+o*45,flight['purchased_kg']+h['purchased_kg']+hyd+dry*.6,Hg),
        ('Inner lane via parking and one-way SEP',None,2,None,None,.87)]:
        if placed is None:
            # Same load; debit separate tug, its propellant, and scaler for added surface carrier.
            tug=.40*useful;ev=35000;gas=(useful+tug)*math.expm1(13000/ev)
            ratio=(useful+tug+gas)/useful
            placed=(useful+dry+prop)*ratio
            extraMJ=ratio*(prop*60+dry*220)+tug*220+gas*ev*ev/(2*.62*1e6)
            additional_imp=flight['purchased_kg']+h['purchased_kg']+(prop+.6*dry)*ratio+gas+.65*tug
            transit=max(2,gas*ev*ev/(2*.62*150000*.65*YEAR_H*3600))
        earth=name.startswith('Near')
        # Electricity plus allocated upstream transport energy equivalent; no assumption of zero launch cost.
        expense=(useful*300 if earth else surface_fab)+extraMJ+additional_imp*(1000 if earth else 5000)
        if 'purified local LOX' in name:
            # Dedicated pilot bears the entire optional oxygen station on first use.
            expense+=1600*5300+500*180
        if not earth:expense+=additional_imp*300 # fabrication of imports
        normal=min(h['meter_W'],c['P_electric_W']*.95)
        row=dict(option=name,meter_W=normal,availability=performance,initial_input_GWh=expense/3.6e6/.96,
                 upstream_transport_sensitivity_MJ_kg=(1000 if earth else 5000),build_to_checkout_yr=transit+.25,
                 installed_system_kg=useful,gross_surface_freight_kg=placed,imported_kg=additional_imp,
                 source_kg_per_commissioned_kW=(additional_imp+(1600 if 'purified local LOX' in name else 0))/(normal/1000)/.96,generator_wet_kg=c['mass_kg'],
                 energy=[],qualified_delivered_W=0)
        service_parts=[(p['mass_kg'],p.get('exchange_interval_yr',20)) for p in c.get('parts',[])]
        if arch:service_parts += [(p['total_kg'],p['replacement_yr']) for p in arch['parts']]
        service_parts.append((float(beam.get('feeder_installed_kg',355.8)),10))
        row['spares_policy']='exchange generator/host by supplier schedule, feeder at 10 yr. Mass-proportional first-placement intensity with independent delivery surcharge excluded.'
        for life in (5,10,20):
            yrs=range(1,life+1);annual=normal*performance*YEAR_H/1e9
            rep=[sum(kg for kg,period in service_parts if period and i%period==0 and i<life)*row['initial_input_GWh']/useful for i in yrs]
            work=[annual*.99**((i-1)%10)*(.96 if i>1 and rep[i-2] else 1) for i in yrs]
            delivered=sum(work);cost=row['initial_input_GWh']+sum(rep)
            balance=-row['initial_input_GWh'];cross=None
            for i,q,debit in zip(yrs,work,rep):
                if balance<0 and balance+q>=0 and cross is None:cross=transit+.25+i-1-balance/q
                balance+=q-debit
            row['energy'].append(dict(service_yr=life,lifetime_meter_GWh=delivered,through_life_input_GWh=cost,net_GWh=delivered-cost,
                 annual_exchange_GWh=rep,expected_time_to_positive_from_build_yr=cross,EROI=delivered/cost))
        row['landed_energy_sensitivity_20yr']= [
            dict(additional_upstream_MJ_kg=g,net_GWh_before_incremental_replacement_transport=
                 row['energy'][-1]['net_GWh']-additional_imp*g/.96/3.6e6) for g in (0,5000,15000)]
        r.append(row)
    return h,dict(cryogenic_carrier=dict(engine_and_tank_dry_kg=dry,tanks=tanks,propellant_kg=prop,
                 assumed_exit_Isp_s=isp,parking_dv_m_s=dv,assumed_tank_pressure_Pa=300000,boiloff_and_flight_qualified=False,
                 warm_oxygen_pod_used_kg=0,other_dry_allowance_kg=dry-tankmass),comparison=r)
def surface_energy(bom,site,campaign):
    _,_,wing=setup(bom); base=campaign['first_seed_commission'];years=campaign['annual']
    rows=[]
    for name,n,kg,bought,build in [
      *[(f'Local Si, {n} wings',n,n*138+280+180,n*28+125+30,n*wing['process_electric_MJ']+460*180) for n in (1,2,3,4)],
      ('Local Si, seven serviceable wings',7,7*138+280+180,7*28+125+30,7*wing['process_electric_MJ']+460*180),
      ('Purchased Si, identical circuit',7,7*138+280+180,7*138+125+30,460*180),
      ('Purchased high-efficiency blanket, five wings',5,5*138+280+180,5*110+125+30,460*180+5*28*180)]:
        load_W=min(150000,n*50*2800*(.28 if n==5 else .20)*.90*.96)
        initial=(build+5300*bought)/3.6e6/.96
        row=dict(option=name,meter='150 kW founder strip-caster feed preheater',W=load_W,installed_kg=kg,imported_kg=bought,
                 imported_kg_per_commissioned_kW=bought/(load_W/1000)/.96,initial_GWh=initial,results=[])
        # Keep metal frames and the trunk. Price swap of working film, glass and
        # contacts every eight years, inverter stack once per ten years.
        glass={'Si':45*.4674,'O':45*.5326}
        net={'Si':20+glass['Si'],'O':glass['O']}
        gross={'Si':20/.65+glass['Si']/.85,'O':glass['O']/.85}
        exchange=process(net,gross,{'Si':20/.65})['process_electric_MJ']+10*5300
        if name.startswith('Purchased'):exchange=(75 if n==7 else 110)*5300
        blanket_GWh=n*exchange/.96/3.6e6;converter_GWh=125*5300/.96/3.6e6
        row['exchange_blanket_GWh']=blanket_GWh;row['exchange_inverter_GWh']=converter_GWh
        for life in (5,10,20):
            bal=-initial;cross=None;total=0.;cost=initial
            for age in range(life):
                y=next((r for r in years if r['year']==base+age),None)
                meter_key=7 if n==5 else n
                energy=y['founder_MJ_by_active_wings'][meter_key]/3.6e6 if y else 0
                energy*=.99**(age%8)*(.96 if age in (8,10,16) else 1)
                if cross is None and bal<0 and bal+energy>=0:cross=age-bal/energy
                bal+=energy;total+=energy
                rep=(blanket_GWh if (age+1)%8==0 and age+1<life else 0)+(converter_GWh if (age+1)%10==0 and age+1<life else 0)
                bal-=rep;cost+=rep
            row['results'].append(dict(service_yr=life,load_GWh=total,net_GWh=bal,cost_GWh=cost,EROI=total/cost,
                payback_year_from_feeder_install=cross,max_additional_unpriced_energy_GWh=bal))
        rows.append(row)
    return sorted(rows,key=lambda x:-x['results'][-1]['net_GWh'])
