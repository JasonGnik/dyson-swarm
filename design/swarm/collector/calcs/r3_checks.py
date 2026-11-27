"""Additional industrial qualification screens and option boundaries. All new process rates are assumptions."""
import math
import numpy as np
from r2_physics import ROOT,C,S1,env,thermo,load_params
from r3_orbit import PRESS,R,YEAR,GM,AU,demand,rolling
def wing_compare(ts,pos,kg,control):
    # Upper bound with freedom to roll the bus about the Sun line; preserves incidence while steering.
    # Lower bound is the existing fixed-axis wing with no new bus roll. Only one transverse component can be controlled.
    a=demand(ts,pos,control['nominal']['beta'])
    out=[]
    for spec in (.05,.14):
        def f(deg):
            mu=math.cos(math.radians(deg))
            return PRESS*625*mu*((1-spec)+2*spec*mu**2)
        base=f(23.532)
        trans=PRESS*625*2*spec*math.cos(math.radians(23.532))**2*math.sin(math.radians(23.532))
        for roll in [False, True]:
            arr=a.copy()
            cross=np.linalg.norm(a[:,1:],axis=1) if roll else np.abs(a[:,1])
            effort=abs(a[:,0])*kg/np.where(a[:,0]<0,base-f(38),f(14)-base)+cross*kg/trans
            rem=1-1/np.maximum(1,effort)
            arr[:,:2]*=rem[:,None]
            if roll:arr[:,2]*=rem
            mag=np.linalg.norm(arr,axis=1)
            out.append(dict(assumed_specular_fraction=spec,unlimited_roll=roll,radial_plus_N=f(14)-base,radial_minus_N=base-f(38),
              transverse_N=trans,residual_max_rolling20_m_s=rolling(mag,ts),days_fraction_fully_photonic=float(np.mean(mag<1e-14))))
    return out
def feedback(ts,pos,kg,case):
    """Local Hill-state simulation, operations stress only. Pulse Mg once each 90 min.
    Simulate 12 days around the most demanding point, interpolate actual vector disturbance.
    """
    a=demand(ts,pos,case['beta']);start=int(np.clip(np.argmax(np.linalg.norm(a,axis=1))-6,0,len(a)-14))
    om=math.sqrt(GM*(1-case['beta'])/(R*AU)**3)
    caps=np.array([case['positive_radial_increment_N'],case['transverse_increment_N'],case['transverse_increment_N']])/kg
    neg=case['negative_radial_increment_N']/kg
    core_shift=case['radial_bias_shift_m_s2']
    peak=.65*2*2400*.18/(1800*9.80665)/kg
    dt=30.;period=5400.;clock=0.;r=np.array([10.,-12.,6.]);v=np.zeros(3)
    commanded_vane=np.zeros(3);direction=np.zeros(3);duration=0.;ideal=0.;max_error=0.;starts=0;on=False;fuel_dv=0.;max_speed=0.;t_on=0.;warm_blocks=0
    for i in range(round(12*86400/dt)):
        time=i*dt
        demand_now=np.array([np.interp(ts[start]+time/YEAR,ts,a[:,k]) for k in range(3)])
        hill=np.array([3*om**2*r[0]+2*om*v[1],-2*om*v[0],-om**2*r[2]])
        if i%int(period/dt)==0:
            requested=demand_now-hill-r/(3*period)**2-2*v/(3*period)
            q=requested.copy();q[0]-=core_shift
            E=abs(q[0])/(caps[0] if q[0]>=0 else neg)+(abs(q[1])+abs(q[2]))/caps[1]
            commanded_vane=q/max(1,E);commanded_vane[0]+=core_shift
            miss=requested-commanded_vane
            direction=miss/max(np.linalg.norm(miss),1e-20)
            duration=min(period,period*np.linalg.norm(miss)/peak)
        # Exact fractional on-time of a burn centered in the current block. This cancels first moment error.
        burn_start=(period-duration)*.5
        phase=time%period
        overlap=max(0.,min(phase+dt,burn_start+duration)-max(phase,burn_start))
        burn=direction*peak*(overlap/dt)
        active=overlap>0
        if active and not on:starts+=1
        on=active;fuel_dv+=np.linalg.norm(burn)*dt;t_on+=overlap
        feed=demand_now.copy();feed[0]-=core_shift
        effort=abs(feed[0])/(caps[0] if feed[0]>=0 else neg)+(abs(feed[1])+abs(feed[2]))/caps[1]
        ideal+=np.linalg.norm(feed)*(1-1/max(1,effort))*dt
        ac=hill-demand_now+commanded_vane+burn
        r+=v*dt+.5*ac*dt**2;v+=ac*dt
        max_error=max(max_error,np.linalg.norm(r));max_speed=max(max_speed,np.linalg.norm(v))
    return dict(window_start_year=float(ts[start]),duration_days=12,integrator_dt_s=dt,pulse_period_s=period,initial_position_error_m=[10,-12,6],
          maximum_error_m=max_error,end_error_m=float(np.linalg.norm(r)),maximum_speed_error_m_s=max_speed,pulse_starts=starts,
          hot_duty_fraction=t_on/(12*86400),delivered_Mg_delta_v_m_s=fuel_dv,ideal_continuous_residual_in_window_m_s=ideal,impulse_ratio=fuel_dv/ideal,accepted_flight_slot=False,
          limitations='Uses perfect state, 1-day forcing interpolation, instantaneous hot Mg thrust and pair-averaged vane authority. Startup, attitude jitter and debris remain open.')
def manufacturing(loc):
    p=load_params(ROOT.parent/'mercury/params.yaml')
    grade=p['feed_mass_fractions'];recover=p['recovery'];MJ=p['factory']['extract_and_purify_MJ_kg']
    def cost(stock,bought,mass,shop=.82):
        by={k:v/(grade[k]*recover[k]*shop) for k,v in stock.items() if v>1e-8}
        feed=max(by.values());metal=sum(MJ[k]*v/shop for k,v in stock.items() if v>1e-8)
        return dict(single_feed_kg=feed,limiting_element=max(by,key=by.get),shop_yield=shop,ore_treatment_MJ=feed*2.6,
            reduction_and_purification_MJ=metal,fabrication_MJ=mass*75,precision_import_MJ=bought*400,
            aggregate_proxy_MJ=feed*2.6+metal+mass*75+bought*400,omitted='flight-grade purification, wafer fabs, district/seed energy and freight; these require measured line yields')
    c=loc['reference'];d=cost(c['mercury_materials_by_mass_kg'],c['earth_import_kg'],c['mass_kg'])
    failures={}
    for label,parts in [('no_solar_grade_Si',{'Diced active cells'}),('no_hybrid_power_line',{'Wing quadrant MPPT power stages','Power processor and isolation','1 kV rail isolators and bus bars'}),
                         ('no_Mg_grade',{'Magnesium feedstock'}),('no_Al_spreader_braze',{'MPPT laminated graphite spreader'})]:
        extra=sum(x['mercury_kg'] for x in c['parts'] if x['name'] in parts)
        failures[label]=dict(additional_import_kg=extra,mercury_made_fraction_if_bought=1-(c['earth_import_kg']+extra)/c['mass_kg'])
    return dict(reference_estimate=d,reference_65pct_shop_yield=cost(c['mercury_materials_by_mass_kg'],c['earth_import_kg'],c['mass_kg'],.65),failed_process_sensitivity=failures)
