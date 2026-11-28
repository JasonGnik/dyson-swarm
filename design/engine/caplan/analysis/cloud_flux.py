"""Importance sample first perihelia throughout push, braking and two Myr of coast.

Based on research/novel/C_oort/rare_flux.py. Propagate backward across both
force discontinuities. Use paired independent randomized Sobol replicates.
"""
import argparse
import ctypes as ct
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import rebound
from scipy.stats import qmc, t
from cloud_history import SOURCE, EXPORT
import ladder as l
import schedule


def measure(accel, power, step, first_years=None, working=False):
    mu = l.GM*l.YR**2/l.AU**3
    si = l.YR**2/l.AU
    trip = 2*np.sqrt(l.D/accel)/l.YR
    events=schedule.profile()
    if working:
        trip=events[-1][0]/l.YR
    end = trip+2e6 if first_years is None else first_years
    gal = np.array([-.867666149,-.1980763734,.4559837762])
    axis = l.read(l.EXPORT/'caplan_design.json')['control']['outward_axis_ecliptic']
    tilt = np.deg2rad(23.4392911)
    ax,ay,az=axis
    axis=np.array([ax,ay*np.cos(tilt)-az*np.sin(tilt),ay*np.sin(tilt)+az*np.cos(tilt)])
    tide=4*np.pi*.1*l.GM/(3.085677581491367e16)**3*l.YR**2
    f,g,w,node,arg,ci=np.vstack([qmc.Sobol(6,scramble=True,seed=810+i).random_base2(power)
                                 for i in range(8)]).T
    q0=np.where(g<.5,2*g,1+4*(2*g-1))
    dq=np.where(g<.5,2,8)
    time=np.ascontiguousarray(end*w)
    ci=2*ci-1
    node,arg=2*np.pi*node,2*np.pi*arg
    u=np.stack([np.cos(node),np.sin(node),np.zeros_like(ci)],axis=1)
    v=np.stack([-np.sin(node)*ci,np.cos(node)*ci,np.sqrt(1-ci**2)],axis=1)
    x=u*np.cos(arg[:,None])+v*np.sin(arg[:,None])
    y=v*np.cos(arg[:,None])-u*np.sin(arg[:,None])
    r=x*q0[:,None]
    scale=mu/60000
    emax=max(2.5*mu/6000,6*accel*si*1e5)
    kmax=np.arcsinh(emax/scale)
    k=(2*f-1)*kmax
    en=scale*np.sinh(k)
    de=2*kmax*scale*np.cosh(k)
    initial=np.column_stack([r,y*np.sqrt(2*(en+mu/q0))[:,None]])
    if rebound.__version__!='5.2.3':
        raise RuntimeError('REBOUND 5.2.3 required')
    # Reuse the project's original integration kernel. Only the backward
    # forcing schedule changes, including splitting steps exactly at reversal.
    old=(SOURCE/'integrate.c').read_text()
    one='double sign = time>burn ? 0 : 1;\n            double dt = fmin(h, time-(sign ? 0 : burn));'
    two='double sign = time>burn ? 0 : (time>burn/2 ? -1 : 1);\n            double dt = fmin(h,time-(time>burn ? burn : (time>burn/2 ? burn/2 : 0)));'
    if working:
        turn=events[2][0]/l.YR
        t0=events[1][0]/l.YR
        low=schedule.START/schedule.CAP
        two=(f'double sign = time>burn ? 0 : (time>{turn:.17g} ? -1 : (time>{t0:.17g} ? 1 : {low:.17g}));'
             f'double dt = fmin(h,time-(time>burn ? burn : (time>{turn:.17g} ? {turn:.17g} : (time>{t0:.17g} ? {t0:.17g} : 0))));')
    assert old.count(one)==1
    jobs={}
    coverage={}
    with tempfile.TemporaryDirectory(dir=l.BASE/'analysis') as work:
        src=Path(work)/'history.c'
        src.write_text(old.replace(one,two))
        so=src.with_suffix('.so')
        subprocess.run(['gcc','-O3','-fopenmp','-shared','-fPIC',str(src),'-I'+str(SOURCE/'out'),
                        rebound.clibrebound._name,'-lm','-o',str(so)],check=True)
        back=ct.CDLL(str(so)).backward
        vec=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
        back.argtypes=[ct.c_int,vec,vec,vec,ct.c_double,ct.c_double,ct.c_double,vec,vec,ct.c_double]
        back.restype=None
        for job,force in [('free',0.*axis),('drive',axis*accel*si)]:
            out=np.zeros((len(f),3))
            back(len(f),initial,time,out,mu,step,trip,force,gal,tide)
            a,q,prior=out.T
            assert np.all(np.isfinite(out[:,:2]))
            allowed=(a>=3000)&(a<=1e5)&(q<=a)
            a=np.where(allowed,a,3000.)
            pa=a**-1.5/(2*(3000**-.5-1e5**-.5))
            sign=np.where(time>trip,0,np.where(time>trip/2,-1,1))
            if working:
                sign=np.where(time>trip,0,np.where(time>turn,-1,np.where(time>t0,1,low)))
            fr=sign*(x@force)-tide*(r@gal)*(x@gal)
            jac=mu+2*en*q0+fr*q0*q0
            coeff=4*a*pa/(2*np.pi*(mu*a)**1.5)*jac*dq*de*end
            jobs[job]={}
            for edge in (15,32):
                for target in (1,5):
                    keep=allowed&(q>=edge)&(prior>=15)&(q0<target)
                    key=f'initial_q_{edge}_direct_{target}_AU'
                    weighted=coeff*keep/(1-edge/a)**2
                    jobs[job][key]=weighted.reshape(8,-1).mean(axis=1)
                    coverage[job+'/'+key]=dict(events=int(keep.sum()),
                        max_fraction_of_sampled_energy=float(np.abs(en[keep]).max(initial=0)/emax))
    rows={}
    for key, free in jobs['free'].items():
        drive=jobs['drive'][key]
        diff=drive-2*free
        upper=diff.mean()+t.ppf(.95,7)*diff.std(ddof=1)/np.sqrt(8)
        rows[key]=dict(tide_per_million=free.mean()*1e6,drive_per_million=drive.mean()*1e6,
                       ratio=drive.mean()/free.mean() if free.mean()>0 else None,
                       upper95_excess_over_twice_control_per_million=upper*1e6,
                       passed=bool(upper<0),tide_replicates=free.tolist(),drive_replicates=drive.tolist())
    return dict(working_schedule=working,acceleration_events_SI=events if working else None,acceleration_m_s2=accel,trip_Myr=trip/1e6,coast_Myr=max(0.,(end-trip)/1e6),
                observation_Myr=end/1e6,n=len(f),scrambles=8,step_yr=step,results=rows,coverage=coverage,
                passed=all(row['passed'] for row in rows.values()),
                inputs_sha256={k:l.sha(SOURCE/k) for k in ('integrate.c','rare_flux.py','out/rebound_particle.h')},
                criterion='Paired one-sided 95% upper t bound on direct incidence minus 2 times the unforced twin < 0, for both cuts and targets. Model-integrated incidence, no absolute Earth impact prediction.')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--accel',nargs='+',type=float,default=[2e-14])
    p.add_argument('--power',type=int,default=12)
    p.add_argument('--step',type=float,default=4000)
    p.add_argument('--first-years',type=float)
    p.add_argument('--working',action='store_true')
    args=p.parse_args()
    for acc in args.accel:
        result=measure(acc,args.power,args.step,args.first_years,args.working)
        key=f'cloud_flux_{acc:.5g}_{args.power}_{args.step:g}.json'
        if args.working:
            key='working_'+key
        if args.first_years:
            key='startup_'+key
        path=EXPORT/key
        tmp=path.with_suffix('.partial')
        tmp.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
        tmp.replace(path)
        print(key,result['passed'],[r['ratio'] for r in result['results'].values()],flush=True)
