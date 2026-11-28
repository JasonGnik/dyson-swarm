"""Inner belt cross-check with time-dependent gravity from the ten-body orbit replay."""
import numpy as np
from numba import njit
from scipy.integrate import solve_ivp
from active_planets import (GG,Y,AU,M,NAT,AA,AXIS,T,initial,derivative,kepler,scalars,flight_masses,save)
from active_control import state

ORBITS=[(45.,42.,2.),(60.,35.,15.),(100.,35.,15.),(480.,76.,12.),(1500.,76.,45.)]


@njit
def rhs(t,y,epoch):
    q=y[:120].reshape(2,10,6)
    tracers=y[120:].reshape(2,5,6)
    massive,unused=derivative(t,y[:120],epoch,1,1e-5)
    mass=M.copy()
    mass[0]-=NAT*Y*(epoch+t)
    level,x,k,kd,kdd=scalars(epoch+t)
    real=flight_masses(mass,x)
    tail=np.zeros((2,5,6))
    peaks=np.zeros(5)
    for j in range(5):
        ar=np.zeros(3)
        ad=np.zeros(3)
        for i in range(10):
            r=q[0,i,:3]-tracers[0,j,:3]
            d=q[1,i,:3]-tracers[1,j,:3]
            ar+=GG*mass[i]*r/np.dot(r,r)**1.5
            ad+=GG*real[i]*d/np.dot(d,d)**1.5
        ref=tracers[0,j]
        act=tracers[1,j]
        w=1/3. # three years in these units
        command=(k*ar+2*kd*ref[3:]+kdd*ref[:3]-ad+AA*level*AXIS
                 -2*w*(act[3:]-k*ref[3:]-kd*ref[:3])-w*w*(act[:3]-k*ref[:3]))
        peaks[j]=np.linalg.norm(command)/AA
        command*=min(1.,1.25/max(peaks[j],1e-18))
        tail[0,j,:3]=ref[3:]
        tail[0,j,3:]=ar
        tail[1,j,:3]=act[3:]
        tail[1,j,3:]=ad+command-AA*level*AXIS+1e-3*AA*AXIS
    return np.concatenate((massive,tail.ravel())),peaks


def run():
    epoch=T/Y/2-40
    base=initial(epoch)
    stars=base.reshape(2,10,6)
    _,_,k,kd,_=state(epoch*Y)
    ref=np.array([stars[0,0]+kepler([a,1-q/a,i,20*j,70*j,37*j],GG*(M[0]-NAT*epoch*Y))
                  for j,(a,q,i) in enumerate(ORBITS)])
    act=ref*k
    act[:,3:]+=kd*Y*ref[:,:3]
    y=np.concatenate([base,ref.ravel(),act.ravel()])
    ts=np.linspace(0,180,361)
    hist=solve_ivp(lambda t,y:rhs(t,y,epoch)[0],(0.,180.),y,t_eval=ts,rtol=1e-10,atol=1e-13,method='DOP853')
    if not hist.success: raise RuntimeError(hist.message)
    peak=np.zeros(5)
    errors=np.zeros(5)
    for t,y in zip(hist.t,hist.y.T):
        peak=np.maximum(peak,rhs(t,np.ascontiguousarray(y),epoch)[1])
        k=scalars(epoch+t)[2]
        a,b=y[120:].reshape(2,5,6)
        errors=np.maximum(errors,np.linalg.norm(b[:,:3]-k*a[:,:3],axis=1)*AU)
    return dict(heliocentric_families_a_q_i=ORBITS,epoch_yr=epoch,duration_yr=180.,thrust_capacity_in_A=1.25,
                peak_thrust_in_A=peak.tolist(),peak_tracking_error_m=errors.tolist(),bias_in_A=.001,
                scope='Restricted tracers with all ten moving masses. Full nonlinear gravity, coaccelerating frame, fixed original twin and active feedback during reversal. Five initial conditions; close encounters and population-weighted impact rates are unresolved.')


if __name__=='__main__':
    save('active_belt_nbody.json',run())
