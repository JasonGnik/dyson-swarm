"""Smart upstream injection: one nearly tangent half-ellipse into the actual 8 degree lane."""
from math import sqrt, pi, ceil, exp,log
import numpy as np
from numpy.linalg import norm
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
from trajectories import state,unit,jan,iso,AU,MU,DAY
from arrival import maneuver
from services import budget,FH_INPUT,replacements
from hardware import service,total

def direct(c,h,pack,year,life):
    tilt=np.deg2rad(23.439291+8);normal=np.array([0,-np.sin(tilt),np.cos(tilt)])
    jd=brentq(lambda t:state('earth',t)[0]@normal,jan(year)+55,jan(year)+115)
    r,v=state('earth',jd);r1=norm(r);r2=.65*AU;a=(r1+r2)/2
    vr=unit(np.cross(normal,r));v0=vr*sqrt(MU*(2/r1-1/a))
    vf=-vr*sqrt(MU/r2); coast=pi*sqrt(a**3/MU);vinf=norm(v0-v)
    def rhs(t,y):return np.r_[y[3:],-MU*y[:3]/norm(y[:3])**3]
    tr=solve_ivp(rhs,(0,coast),np.r_[r,v0],method='DOP853',rtol=2e-12,atol=1e-10)
    initial=tr.y[:,-1];dv=norm(vf-initial[3:])
    burn=dv/.008
    # Constant in-plane kick centered on the nominal insertion; compare to freely moving slot.
    pre=solve_ivp(rhs,(0,-burn/2),initial,rtol=1e-11,atol=1e-10).y[:,-1]
    dvvec=(vf-initial[3:])/burn
    def powered(t,y):return rhs(t,y)+np.r_[[0,0,0],dvvec]
    end=solve_ivp(powered,(0,burn),pre,rtol=1e-11,atol=1e-10).y[:,-1]
    goal=solve_ivp(rhs,(0,burn/2),np.r_[-r/r1*r2,vf],rtol=1e-11,atol=1e-10).y[:,-1]
    delta=norm(end[:3]-goal[:3]);error=norm(end[3:]-goal[3:])
    stages=[];spares=replacements(c,h,0,life)
    installed=c['mass_kg']+h['mass_kg']+total(service)+spares+pack
    load=installed/1000
    for _ in range(2):
        ratio=exp((dv+.14)/2/(.00980665*320))
        pods=engines=1
        for _ in range(40):
            dry=.12+pods*.13+engines*.046
            prop=(load+dry)*(ratio-1)/(1-ratio*.004);wet=load+dry+prop
            ps=ceil(prop/1.25);es=ceil(wet*8/30)
            if (ps,es)==(pods,engines):break
            pods,engines=max(pods,ps),max(engines,es)
        stages.append(dict(downstream_t=load,prop_t=prop,dry_t=dry,tank_pairs=pods,thirty_kN_engines=engines,wet_t=wet));load=wet
    count=ceil(1000/c['mass_kg']);prop=sum(s['prop_t'] for s in stages)
    # Mix energy charge 12 MJ/kg (manufacture plus embodied chemistry) is an assumption, per kg mixture.
    rec=budget(count*1000*load,count*FH_INPUT,count*prop*12/3600,95*count,life,coast/DAY/365.25)
    return dict(**rec,year=year,stacks=count,launches=count,packed_each_t=load,installed_generators_t=count*c['mass_kg']/1000,
        departure=iso(jd),departure_JD=jd,arrival=iso(jd+coast/DAY),arrival_JD=jd+coast/DAY,coast_days=coast/DAY,departure_C3_km2_s2=vinf**2,
        Earth_departure=maneuver(398600.4355,6778.14,vinf,.018,False),insertion_command_kms=dv+.14,finite_burn_s=burn,
        propagated_slot_error_km=delta,propagated_slot_velocity_error_ms=1000*error,finite_stages=stages,spares_each_kg=spares,
        injection_qualification='No provider C3 payload agreement; 16.8 t to Mars is only a scale reference.',
        transfer_GWh_per_generator_t=prop*12/3600/(c['mass_kg']/1000),
        gross_kg_per_generator_kg=load*1000/c['mass_kg'],service_first_pass_W=c['P_sun_intercepted_W']*count)
