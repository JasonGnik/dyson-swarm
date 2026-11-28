"""Independent 10-body Cartesian propagation in AU and Julian years, DOP853."""
import numpy as np
from numba import njit
from scipy.integrate import solve_ivp
from active_control import (l, G, A, T, RAMP, LEVEL, TIMES, UAX, MASSES, M0, SUN0,
                            NAT, AXIS, NAMES, state, engineering, save)

Y, AU = l.YR,l.AU
GG = G*Y**2/AU**3
C = l.C*Y/AU
AA = A*Y**2/AU
TT = TIMES/Y
RATES = abs(LEVEL)
# Exact integral of |level| at each knot, yr.
CUM = np.r_[0.,np.cumsum(.5*(RATES[:-1]+RATES[1:])*np.diff(TT))]
MOON_FRAC = 4902.800118/403503.235625
M = np.r_[SUN0,MASSES,MASSES[2]*MOON_FRAC]
M[3] -= M[-1]
LABELS = ['Sun',*NAMES,'Moon']
# JPL approximate heliocentric osculating means at J2000; only the initial epoch is used.
TABLE=np.array([
 [.38709927,.20563593,7.00497902,252.25032350,77.45779628,48.33076593],
 [.72333566,.00677672,3.39467605,181.97909950,131.60246718,76.67984255],
 [1.00000261,.01671123,-.00001531,100.46457166,102.93768193,0],
 [1.52371034,.09339410,1.84969142,-4.55343205,-23.94362959,49.55953891],
 [5.202887,.04838624,1.30439695,34.39644051,14.72847983,100.47390909],
 [9.53667594,.05386179,2.48599187,49.95424423,92.59887831,113.66242448],
 [19.18916464,.04725744,.77263783,313.23810451,170.95427630,74.01692503],
 [30.06992276,.00859048,1.77004347,-55.12002969,44.96476227,131.78422574]])
OMEGA=np.r_[2*np.pi,2*np.pi/TABLE[:,0]**1.5,2*np.pi*365.25/27.32]
OMEGA[3]=OMEGA[-1] # equal Earth and Moon response time for inertial station errors
CAP=np.array([.05*A]+[r['photon_trim_rating_m_s2'] for r in engineering()['planets'].values()]+[engineering()['planets']['EMB']['photon_trim_rating_m_s2']])*Y**2/AU


def kepler(row,mu):
    a,e,i,L,peri,node=row
    i,L,peri,node=np.deg2rad([i,L,peri,node])
    E=L-peri
    for _ in range(12):
        E-=(E-e*np.sin(E)-L+peri)/(1-e*np.cos(E))
    u=np.array([np.cos(node),np.sin(node),0])
    v=np.array([-np.sin(node)*np.cos(i),np.cos(node)*np.cos(i),np.sin(i)])
    p=u*np.cos(peri-node)+v*np.sin(peri-node)
    q=-u*np.sin(peri-node)+v*np.cos(peri-node)
    return np.r_[a*((np.cos(E)-e)*p+np.sqrt(1-e**2)*np.sin(E)*q),
                 np.sqrt(mu/a)/(1-e*np.cos(E))*(-np.sin(E)*p+np.sqrt(1-e**2)*np.cos(E)*q)]


def initial(epoch):
    ref=np.zeros((10,6))
    sun=SUN0-NAT*epoch*Y
    for j,row in enumerate(TABLE):
        ref[j+1]=kepler(row,GG*(sun+MASSES[j]))
    # Resolve the EMB into Earth and Moon. Representative lunar phase.
    moon=kepler([384400e3/AU,.0549,5.145,218.3,83.35,125.04],GG*MASSES[2])
    ref[3]-=MOON_FRAC*moon
    ref[9]=ref[3]+moon
    weights=M.copy()
    weights[0]=sun
    ref-=np.average(ref,axis=0,weights=weights)
    _,_,k,kd,kdd=state(epoch*Y)
    run=np.column_stack(target(ref,np.zeros((10,3)),k,kd*Y,kdd*Y**2,sun)[:2])
    return np.stack([ref,run]).ravel()


@njit
def scalars(t):
    j=min(max(np.searchsorted(TT,t,side='right')-1,0),len(TT)-2)
    dt=TT[j+1]-TT[j]
    h=max(0.,min(dt,t-TT[j]))
    level=LEVEL[j]+(LEVEL[j+1]-LEVEL[j])*h/dt
    ds=(RATES[j+1]-RATES[j])/dt
    total=CUM[j]+RATES[j]*h+ds*h*h/2
    x=np.exp(-A*Y/UAX*total)
    k=x**(1/3)
    rate=-A*Y/UAX*abs(level)/3
    return level,x,k,k*rate,k*(rate**2-(A*Y/UAX*ds/3 if 0<=t<TT[-1] else 0.))


@njit
def gravity(body,mass):
    result=np.zeros((10,3))
    for i in range(10):
        for j in range(i):
            d=body[j,:3]-body[i,:3]
            factor=GG/np.dot(d,d)**1.5
            result[i]+=factor*mass[j]*d
            result[j]-=factor*mass[i]*d
    # Leading test-body Schwarzschild correction about the Sun (also charge its reflex).
    for i in range(1,10):
        r=body[i,:3]-body[0,:3]
        v=body[i,3:]-body[0,3:]
        dist=np.sqrt(np.dot(r,r))
        mu=GG*mass[0]
        pn=mu/(C**2*dist**3)*((4*mu/dist-np.dot(v,v))*r+4*np.dot(r,v)*v)
        result[i]+=pn
        result[0]-=pn*mass[i]/mass[0]
    return result


@njit
def target(ref,ar,k,kd,kdd,sun):
    # Preserve the unforced orbit of the rock-mass Earth-Moon binary. Transport
    # its barycentre homologously. Translate the Sun by its true reflex correction.
    r=ref[:,:3].copy()
    v=ref[:,3:].copy()
    rp=k*r
    vp=k*v+kd*r
    ap=k*ar+2*kd*v+kdd*r
    for array,original in ((rp,r),(vp,v),(ap,ar)):
        emb=array[3]*(1-MOON_FRAC)+array[9]*MOON_FRAC
        delta=original[9]-original[3]
        array[3]=emb-MOON_FRAC*delta
        array[9]=emb+(1-MOON_FRAC)*delta
    b=k-k**-2
    bd=kd*(1+2/k**3)
    bdd=kdd*(1+2/k**3)-6*kd**2/k**4
    w=M/sun
    w[0]=0.
    w[5:9]=0.
    com=w@r
    gamma=NAT*Y/sun
    cv=w@v+gamma*com
    ca=w@ar+2*gamma*cv
    rp[0]+=b*com
    vp[0]+=b*cv+bd*com
    ap[0]+=b*ca+2*bd*cv+bdd*com
    return rp,vp,ap


@njit
def flight_masses(m,x):
    actual=m.copy()
    actual[0]*=x
    actual[5:9]*=x
    return actual


@njit
def derivative(t,y,epoch,mode,bias):
    time=epoch+t
    f,x,k,kd,kdd=scalars(time)
    mass=M.copy()
    mass[0]-=NAT*Y*time
    bodies=y.reshape(2,10,6)
    ref,run=bodies[0],bodies[1]
    ar=gravity(ref,mass)
    ad=gravity(run,flight_masses(mass,x))
    rp,vp,ap=target(ref,ar,k,kd,kdd,mass[0])
    result=np.empty((2,10,6))
    result[0,:,:3]=ref[:,3:]
    result[0,:,3:]=ar
    result[1,:,:3]=run[:,3:]
    us=np.empty((10,3))
    for i in range(10):
        dr=run[i,:3]-rp[i]
        dv=run[i,3:]-vp[i]
        trim=(ap[i]-ad[i]
              -2*OMEGA[i]*dv-OMEGA[i]**2*dr)
        mag=np.sqrt(np.dot(trim,trim))
        us[i]=trim
        if mag>CAP[i]:
            trim*=CAP[i]/mag
        error=bias*AA*np.array([np.cos(i),np.sin(i),.25])
        if (mode==0 and i>0) or (mode==2 and i==3):
            # Free planets in the accelerating coordinate frame.
            result[1,i,3:]=ad[i]-AA*f*AXIS
        else:
            result[1,i,3:]=ad[i]+trim+error
    return result.ravel(),us


def metrics(q,m):
    orb=[]
    # EMB composite and separate lunar relative orbit.
    for i in range(1,10):
        b=q[i].copy()
        if i==3:
            b=(1-MOON_FRAC)*b+MOON_FRAC*q[9]
        host=3 if i==9 else 0
        rel=b-q[host]
        r,v=rel[:3],rel[3:]
        mu=GG*(m[host]+(m[3]+m[9] if i==3 else m[i]))
        h=np.cross(r,v)
        e=np.cross(v,h)/mu-r/np.linalg.norm(r)
        a=1/(2/np.linalg.norm(r)-np.dot(v,v)/mu)
        orb.append((e,h/np.linalg.norm(h),a))
    return orb


def window(epoch,years,rtol,mode=1,bias=1e-5):
    # Local time avoids cancellation in the adaptive stepper near the 1.19 Myr epoch.
    y0=initial(epoch)
    grid=np.linspace(0,years,int(years*8)+1)
    phases=[(0.,years,mode)]
    if mode==2:
        fail=years/2
        restore=fail+60/Y
        phases=[(0.,fail,1),(fail,restore,2),(restore,years,1)]
        grid=np.unique(np.r_[grid,fail,restore])
    states=[]
    steps=0
    for lo,hi,run_mode in phases:
        ts=grid[(grid>=lo)&(grid<=hi)]
        seg=solve_ivp(lambda t,y: derivative(t,y,epoch,run_mode,bias)[0],(lo,hi),y0,
                      method='DOP853',rtol=rtol,atol=rtol*1e-3,t_eval=ts)
        if not seg.success: raise RuntimeError(seg.message)
        states.extend(zip(seg.t,seg.y.T))
        y0=np.ascontiguousarray(seg.y[:,-1])
        steps+=seg.nfev
    peak=np.zeros((9,3))
    ratios=np.zeros(10)
    for t,y in states:
        _,x,k,_,_=scalars(t+epoch)
        m=M.copy()
        m[0]-=NAT*Y*(t+epoch)
        q,p=y.reshape(2,10,6)
        for j,((e,h,a),(ee,hh,aa)) in enumerate(zip(metrics(q,m),metrics(p,flight_masses(m,x)))):
            vals=[np.linalg.norm(e-ee),np.rad2deg(2*np.arcsin(min(1,np.linalg.norm(h-hh)/2))),abs(aa/a-1)]
            peak[j]=np.maximum(peak[j],vals)
        us=derivative(t,np.ascontiguousarray(y),epoch,mode,bias)[1]
        ratios=np.maximum(ratios,np.linalg.norm(us,axis=1)/CAP)
    return dict(epoch_yr=epoch,duration_yr=years,comparison='original-mass, same-age unforced twin',
                sample_spacing_yr=.125,rtol=rtol,biased_fraction_of_peak=bias,
                mode=['passive','controlled','60 s Earth outage'][mode],evaluations=steps,
                peak_delta_e=peak[:,0].tolist(),peak_plane_deg=peak[:,1].tolist(),
                peak_fractional_a_change=peak[:,2].tolist(),trim_rating_fraction=ratios.tolist())


if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser()
    args.add_argument('stage',choices=['departure','refinement','brake','passive','arrival','outage'])
    key=args.parse_args().stage
    epoch,years,tol,mode={'departure':(0.,200.,5e-11,1),'refinement':(0.,200.,1e-11,1),
        'brake':(T/Y/2-40.,180.,5e-11,1),'arrival':(T/Y-40.,80.,5e-11,1),
        'outage':(T/Y-200.,2.,1e-11,2),'passive':(0.,200.,5e-11,0)}[key]
    save('active_orbits_'+key+'.json',window(epoch,years,tol,mode))
