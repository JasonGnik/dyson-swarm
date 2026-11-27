"""Dated patched-conic cargo transfers in equatorial J2000/TDB, km and seconds."""
from pathlib import Path
from datetime import date, timedelta
import numpy as np
from numpy.linalg import norm
from scipy.interpolate import CubicHermiteSpline
from scipy.optimize import minimize
from scipy.integrate import solve_ivp
from lamberthub import izzo2015

DIR=Path(__file__).resolve().parent
EPH=np.load(DIR/'de440s_knots.npz')
MU=1.32712440018e11
MERC=22031.87
RP=2739.7
DAY=86400
AU=149597870.7
G0=.00980665
VE=G0*320
BASE=date(2000,1,1)
J0=2451544.5
POLE=np.array([np.cos(np.deg2rad(61.415))*np.cos(np.deg2rad(281.01)),np.cos(np.deg2rad(61.415))*np.sin(np.deg2rad(281.01)),np.sin(np.deg2rad(61.415))])
def unit(a):return a/norm(a)
def iso(jd):return (BASE+timedelta(days=int(np.floor(jd-J0)))).isoformat()
def jan(year):return J0+(date(year,1,1)-BASE).days
orbits={b:CubicHermiteSpline(EPH['jd'],EPH[b][:,:3],EPH[b][:,3:]*DAY) for b in ('earth','venus','mercury')}
def state(name,t):
    s=orbits[name]
    return s(t),s(t,1)/DAY
def link(a,b,t,dt):
    r,v=state(a,t); q,w=state(b,t+dt)
    u,h=izzo2015(MU,r,q,dt*DAY)
    return u-v,h-w
def leo_dv(vinf):
    vc=np.sqrt(398600.4355/6778.14)
    return np.sqrt(2*vc**2+vinf**2)-vc
def cap_dv(vinf):
    vc=np.sqrt(MERC/RP)
    return np.sqrt(2*vc**2+vinf**2)-vc
def optimize_route(year,assisted=False):
    start=jan(year)
    def velocities(x):
        t=start+x[0]
        if assisted:
            d,b=link('earth','venus',t,x[1]); c,a=link('venus','mercury',t+x[1],x[2])
            return d,a,b,c
        d,a=link('earth','mercury',t,x[1])
        return d,a,None,None
    def cost(x):
        d,a,b,c=velocities(x)
        return leo_dv(norm(d))/4.36+cap_dv(norm(a))/3.14
    def fly(x):
        _,_,b,c=velocities(x)
        angle=np.arccos(np.clip(np.dot(unit(b),unit(c)),-1.,1.))
        return norm(b)-norm(c),2*np.arcsin(1/(1+6352*norm(b)**2/324858.59))-angle
    rng=np.random.default_rng(year)
    bounds=[(0,364),(70,200),(50,190)] if assisted else [(0,364),(65,160)]
    trials=rng.uniform(*np.array(bounds).T,size=(1200 if assisted else 300,len(bounds)))
    def merit(x):
        if not assisted:return cost(x)
        eq,turn=fly(x)
        return cost(x)+.4*abs(eq)+4*max(0,-turn)
    constraints=([dict(type='eq',fun=lambda x:fly(x)[0]),dict(type='ineq',fun=lambda x:fly(x)[1])] if assisted else [])
    solutions=[]
    for i in np.argsort([merit(x) for x in trials])[:12]:
        sol=minimize(cost,trials[i],method='SLSQP',bounds=bounds,constraints=constraints,options=dict(maxiter=100,ftol=1e-8))
        if sol.success and (not assisted or (abs(fly(sol.x)[0])<1e-5 and fly(sol.x)[1]>-1e-6)):
            solutions.append(sol)
    if not solutions:return None
    x=min(solutions,key=lambda s:s.fun).x
    t=start+x[0]; d,a,b,c=velocities(x)
    records=[]
    for f,to,epoch,dt in ([('earth','venus',t,x[1]),('venus','mercury',t+x[1],x[2])] if assisted else [('earth','mercury',t,x[1])]):
        r,v=state(f,epoch); q,w=state(to,epoch+dt)
        u,h=izzo2015(MU,r,q,dt*DAY)
        def rhs(s,y):return np.r_[y[3:],-MU*y[:3]/norm(y[:3])**3]
        flow=solve_ivp(rhs,(0,dt*DAY),np.r_[r,u],rtol=2e-12,atol=1e-10,method='DOP853')
        err=norm(flow.y[:3,-1]-q)
        assert err<2
        records.append(dict(origin=f,destination=to,start_JD_TDB=epoch,end_JD_TDB=epoch+dt,initial_position_km=r.tolist(),initial_velocity_kms=u.tolist(),terminal_position_residual_km=err))
    data=dict(year=year,route='EVMe' if assisted else 'EMe',departure=iso(t),arrival=iso(t+sum(x[1:])),depart_JD=t,arrival_JD=t+sum(x[1:]),time_days=sum(x[1:]),departure_vinf_kms=norm(d),arrival_vinf_kms=norm(a),arrival_vinf_vector=a.tolist(),departure_LEO_kms=leo_dv(norm(d)),ideal_capture_kms=cap_dv(norm(a)),legs=records)
    if assisted:
        bend=np.arccos(np.dot(unit(b),unit(c)))
        data.update(venus_epoch=iso(t+x[1]),venus_pericenter_altitude_km=324858.59/norm(b)**2*(1/np.sin(bend/2)-1)-6051.8,flyby_speed_mismatch_kms=abs(norm(b)-norm(c)))
    return data
if __name__=='__main__':
    import sys,json
    records=[]
    for year in map(int,sys.argv[1:]):
        for assist in [False,True]:
            rec=optimize_route(year,assist)
            if rec:records.append(rec);print(year,rec['route'],rec['departure_LEO_kms'],rec['ideal_capture_kms'],rec['arrival'],flush=True)
    (DIR/'windows.json').write_text(json.dumps(records,indent=2)+'\n')
