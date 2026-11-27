"""Regenerate validation measurements using the production operators."""
import json
import numpy as np
from scipy.integrate import solve_ivp
import model as m


def controls():
    a,z,z0,g,_,_=m.run(n=48,mode=1,flux=0.,end=1e5,sample=True)
    result={"hydrostatic":dict(seconds=a["t"],max_relative_density_change=max(abs(np.expm1(z[::3]-z0[::3]))),
                               max_speed_m_s=max(abs(z[1::3]))*1e5)}
    for n in (48,96):
        g,ini=m.grid(n,1.,True)
        alt=np.cumsum(g[0])-g[0]/2
        pert=ini.copy()
        pert[1::3]*=1+.03*np.exp(-((alt/m.R-2)/.8)**2)
        a,z,_,_,_,_=m.run(n=n,mode=2,flux=0.,end=8e4,sample=True,initial=pert)
        result['parker_'+str(n)]=dict(seconds=a['t'],rms_relative_speed_error=np.sqrt(np.mean(((z[1::3]-ini[1::3])/ini[1::3])**2)),
                                      max_T_rel=max(abs(np.expm1(z[2::3]-ini[2::3]))),
                                      sonic_radius_analytic_R=m.GM/(4*m.KBM*1.8e6*m.R),
                                      sonic_radius_sim_R=np.interp(np.sqrt(2*m.KBM*1.8e6),z[1::3]*1e5,1+alt/m.R))
    for n in (24,48):
        t0,ne,L=1e6,1e17,1e6
        cv=3*m.k*ne
        dx=L/n
        initial=t0+10*np.cos(2*np.pi*(np.arange(n)+.5)/n)
        dt=cv/(1e-11*t0**2.5*(2*np.pi/L)**2)
        def rhs(t,T):
            q=np.array([m.heatflux(T[i-1],T[i],ne,ne,dx) for i in range(n)])
            return (q-np.roll(q,-1))/(dx*cv)
        sol=solve_ivp(rhs,[0,dt],initial,method="BDF",rtol=1e-11,atol=1e-9)
        expected=(initial-t0)/np.e
        result['diffusion_'+str(n)]=dict(seconds=dt,max_error_K=max(abs(sol.y[:,-1]-t0-expected)),
                                          relative_amplitude_error=max(abs(sol.y[:,-1]-t0-expected))/max(abs(expected)))
    return result


if __name__=='__main__':
    (m.ROOT/'out/validation.json').write_text(json.dumps(controls(),indent=2)+'\n')
