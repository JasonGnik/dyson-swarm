"""Independent Cartesian planetary integration (DOP853) and trim allocation.
Epoch elements from swarm/evals/orbit.py; primaries interact gravitationally.
"""
import hashlib
import math
import numpy as np
from scipy.constants import astronomical_unit as AU, c
from scipy.integrate import solve_ivp
from scipy.spatial.transform import Rotation
from common import SWARM, INPUTS, save
from collector import point, GEN, HOST, LOC, SUN, GMS

YEAR=31557600.
# a,e,i,mean longitude,longitude of perihelion,node,GM (JPL, project J2000 initial cases).
PLANETS=np.array([
    [.38709927,.20563593,7.00497902,252.25032350,77.45779628,48.33076593,22031.868551],
    [.72333566,.00677672,3.39467605,181.97909950,131.60246718,76.67984255,324858.592],
    [1.00000261,.01671123,-.00001531,100.46457166,102.93768193,0,403503.235625],
    [5.202887,.04838624,1.30439695,34.39644051,14.72847983,100.47390909,126712764.1]])
RAD=.65
PRESS=SUN/RAD**2/c


def ephemeris(t):
    mu=np.r_[GMS,PLANETS[:,-1]*1e9]*YEAR**2/AU**3
    x=np.zeros((5,3));v=x.copy()
    for j,(a,e,i,l,p,n,_) in enumerate(PLANETS,1):
        mean=math.radians(l-p)
        anomaly=mean
        for _ in range(8):anomaly-=(anomaly-e*math.sin(anomaly)-mean)/(1-e*math.cos(anomaly))
        ex,ey=math.cos(anomaly),math.sin(anomaly)
        rotation=Rotation.from_euler('ZXZ',[n,i,p-n],degrees=True)
        x[j]=rotation.apply([a*(ex-e),a*math.sqrt(1-e*e)*ey,0])
        v[j]=rotation.apply(np.array([-ey,math.sqrt(1-e*e)*ex,0])*math.sqrt((mu[0]+mu[j])/a)/(1-e*ex))
    def rhs(_,state):
        loc,vel=state.reshape(2,5,3)
        d=loc[None,:,:]-loc[:,None,:]
        rr=np.einsum('ijk,ijk->ij',d,d)
        np.fill_diagonal(rr,np.inf)
        acc=np.einsum('ij,ijk,j->ik',rr**-1.5,d,mu)
        return np.r_[vel.ravel(),acc.ravel()]
    sol=solve_ivp(rhs,(0,t[-1]),np.r_[x.ravel(),v.ravel()],t_eval=t,method='DOP853',rtol=2e-11,atol=3e-13)
    assert sol.success
    positions=sol.y[:15].T.reshape(-1,5,3)
    return positions[:,1:]-positions[:,:1]


def screen(t,planets,mass,phase=0.,live=1.,reflect=.82,light=1.,aged=False,retune=False):
    def core(mu):return PRESS*625*mu*(.86+.28*mu**2)
    mu=point()['mu'];mu_hot=point(aged=aged)['mu']
    h=math.sqrt(.5);ir=2/3*(.72-.10)/(.72+.10)
    def vane(coeff,rho):
        return coeff*((1-rho)+(2*rho*coeff-ir*(1-rho))*coeff)
    bias=PRESS*72*vane(h,.82)
    nominal=core(mu_hot if retune else mu)+bias
    beta=nominal/(mass*GMS/(RAD*AU)**2)
    omega=math.sqrt(GMS*(1-beta)/(RAD*AU)**3)
    arg=omega*t*YEAR+phase
    ci,si=math.cos(math.radians(8)),math.sin(math.radians(8))
    radial=np.stack([np.cos(arg),ci*np.sin(arg),si*np.sin(arg)],axis=1)
    tangent=np.stack([-np.sin(arg),ci*np.cos(arg),si*np.cos(arg)],axis=1)
    d=planets-RAD*radial[:,None,:]
    grav=lambda v:v/np.linalg.norm(v,axis=2)[:,:,None]**3
    cancel=np.einsum('ijk,j->ik',grav(planets)-grav(d),PLANETS[:,-1]*1e9/AU**2)
    pr=beta*GMS/(RAD*AU)**2*omega*RAD*AU/c
    desired=np.stack([np.sum(cancel*radial,axis=1),np.sum(cancel*tangent,axis=1)+pr,cancel@np.array([0,-si,ci])],axis=1)
    norm=lambda f:np.sqrt(np.sum(f*f,axis=1))
    def rolling(f):
        yearly=(f[1:]+f[:-1]).reshape(100,-1).mean(axis=1)*YEAR/2
        return float(max(np.convolve(yearly,np.ones(20),'valid')))
    full=rolling(norm(desired))
    pressure_area=PRESS*72*light*live
    middle=pressure_area*vane(h,reflect)
    desired[:,0]-=(core(mu_hot)*light+middle-nominal)/mass
    side=pressure_area*h*h*(2*reflect*h-ir*(1-reflect))
    radial_limit=np.where(desired[:,0]>0,pressure_area*vane(1,reflect)-middle,middle)
    duty=mass*(np.abs(desired[:,0])/radial_limit+np.abs(desired[:,1:]).sum(axis=1)/side)
    left=norm(desired)*np.maximum(0,1-1/np.maximum(duty,1))
    residual=rolling(left)
    return dict(beta=beta,full_20yr_m_s=full,uncovered_20yr_m_s=residual,all_photon_time=float(np.mean(duty<=1)),
                peak_EP_N=float(left.max()*mass),budget_m_s=135+1.25*residual)


def main():
    source='evals/orbit.py'
    INPUTS[source]=hashlib.sha256((SWARM/source).read_bytes()).hexdigest()
    t=np.linspace(0,100,36501);p=ephemeris(t)
    out={}
    for name,kg in [('current',GEN['mass_kg']),('localized',LOC['mass_kg'])]:
        m=(kg+HOST['host_increment_kg'])*1.18
        configs={'nominal':{},'worn':dict(live=.6,reflect=.65),'worn_phase90':dict(live=.6,reflect=.65,phase=math.pi/2),
                 'worn_phase180':dict(live=.6,reflect=.65,phase=math.pi),'ten_percent_shadow':dict(live=.6,reflect=.65,light=.9),
                 'aged_wings_nominal_vanes':dict(aged=True),'aged_wings_worn_vanes':dict(aged=True,live=.6,reflect=.65),
                 'aged_wings_retuned_new_slot':dict(aged=True,live=.6,reflect=.65,retune=True)}
        out[name]={k:screen(t,p,m,**kw) for k,kw in configs.items()}
    assert abs(out['current']['nominal']['all_photon_time']-.814)<.002
    b0=out['current']['nominal']['beta']
    b1=out['current']['aged_wings_retuned_new_slot']['beta']
    radius=RAD*AU
    out['retuned_slot']=dict(fixed_angular_rate_radius_shift_m=radius*(((1-b1)/(1-b0))**(1/3)-1),
        fixed_radius_relative_advance_m_per_day=(math.sqrt(1-b1)-math.sqrt(1-b0))*math.sqrt(GMS/radius)*86400)
    save('steering.json',out)
if __name__=='__main__':main()
