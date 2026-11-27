"""Back-solve a tangent electric insertion; free slot longitude at first installation."""
from math import sin,cos,pi,sqrt,exp,ceil
import numpy as np
from numpy.linalg import norm
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
from trajectories import MU,AU,DAY,state,jan,iso,unit
from services import replacements,budget,FH_INPUT
from hardware import total,service,ion

def sweep(c,h,pack,year,life):
    til=np.deg2rad(23.439291+8);normal=np.array([0,-sin(til),cos(til)])
    jd=brentq(lambda t:state('earth',t)[0]@normal,jan(year)+55,jan(year)+115);rp,vp=state('earth',jd)
    ur=unit(rp);ut=unit(np.cross(normal,ur))
    rr=norm(rp);r2=.65*AU;sp=replacements(c,h,0,life)
    dry=c['mass_kg']+h['mass_kg']+sp+pack+total(service)+total(ion)
    init=np.array([r2,0.,0.,sqrt(MU/r2)])
    opts=[]
    for acc_ms2 in [.00040,.00055,.00070,.00085,.001]:
        a=acc_ms2/1000
        def rhs(t,y,burn):
            p=y[:2];v=y[2:]
            return np.r_[v,-MU*p/norm(p)**3-burn*a*unit(v)]
        for burn_days in [65,85,105,125,145,165,185,205]:
            sec=burn_days*DAY
            tr=solve_ivp(lambda t,y:rhs(t,y,True),(0,-sec),init,method='DOP853',rtol=2e-10,atol=1e-10)
            mid=tr.y[:,-1]
            if norm(mid[:2])>=rr:continue
            def event(t,y):return norm(y[:2])-rr
            event.terminal=True
            co=solve_ivp(lambda t,y:rhs(t,y,False),(0,-360*DAY),mid,events=event,method='DOP853',rtol=2e-10,atol=1e-10)
            if not co.t_events[0].size:continue
            launch=co.y[:,-1];ray=unit(launch[:2]);tan=np.array([-ray[1],ray[0]])
            vsolar=ur*(launch[2:]@ray)+ut*(launch[2:]@tan)
            c3=norm(vsolar-vp)**2; dv=a*sec
            # 0.30 km/s navigation/gravity/SRP correction allowance; ideal crossing stitched at Earth center.
            gas=dry*(exp((dv+.30)/39.2266)-1);m0=dry+gas
            peak_kW=m0*acc_ms2*39226.6/(2*.65)/1000
            power_req_1au=max(peak_kW*(norm(mid[:2])/AU)**2,peak_kW*.65**2)
            if c3>36 or peak_kW>14*6.8 or power_req_1au+2>c['P_wired_bus_W']/1000*.65**2*.92 or gas>2000:continue
            back=solve_ivp(lambda t,y:rhs(t,y,False),(0,-co.t[-1]),launch,rtol=1e-11,atol=1e-10,method='DOP853')
            arr=solve_ivp(lambda t,y:rhs(t,y,True),(0,sec),back.y[:,-1],rtol=1e-11,atol=1e-10,method='DOP853')
            er=norm(arr.y[:2,-1]-init[:2]);ve=norm(arr.y[2:,-1]-init[2:])*1000
            elapsed=-co.t[-1]/DAY+burn_days
            n=ceil(1000/c['mass_kg'])
            energy=gas*39226.6**2/(2*.65)/3.6e12
            # Two separate positive-C3 launches avoid unverified two-article packing and high-C3 price assumptions.
            b=budget(n*m0,n*FH_INPUT,n*energy,95*n,life,elapsed/365.25)
            opts.append(dict(**b,departure=iso(jd),arrival=iso(jd+elapsed),C3=c3,days=elapsed,
                 thrust_days=burn_days,command_kms=dv,reserve_kms=.30,peak_kW=peak_kW,injection_kg_each=m0,gas_kg_each=gas,
                 propagated_error_km=er,propagated_velocity_error_ms=ve,gross_kgkg=m0/c['mass_kg'],
                 transfer_GWh_per_generator_t=energy/(c['mass_kg']/1000),stacks=n,qualified_kg=0,
                 limiting_model='planar Sun gravity, Earth-centered patched departure; not a full finite-sphere departure. Higher C3, two FH launches; no dated receipt credit.'))
    return min(opts,key=lambda o:o['transfer_GWh_per_generator_t']) if opts else {'feasible':False}
