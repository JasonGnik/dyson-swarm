"""Find an FV stationary branch from a simulated profile, then test in physical time."""
from pathlib import Path
import json
import argparse

import numpy as np
from scipy.optimize import least_squares
from threadpoolctl import threadpool_limits
import model as m

@m.jit
def residual(z,g,nu,flux,mref):
    dx,af,vol,pot,pc,base,Tb=g
    dy,ld,md,heat=m.terms(z,g,nu,flux,0)
    rho=np.exp(z[::3])
    T=np.exp(z[2::3])
    u=1e5*z[1::3]
    theta,ei,x,cv,erho=m.eos(rho,T)
    dm=dy[::3]*rho*vol
    du=dy[1::3]*1e5
    eq=np.zeros_like(z)
    eq[::3]=dm/mref
    eq[1::3]=(du*rho*vol+dm*u)/(rho*(theta+u*u)*(af[:-1]+af[1:])/2)
    eq[2::3]=(rho*vol*(cv*T*dy[2::3]+u*du)+dm*(ei+erho+pc+.5*u*u))/max(1000.,mref*m.BIND)
    return eq


@m.jit
def derivative(z,g,nu,flux,mref):
    matrix=np.zeros((len(z),len(z)))
    delta=z.copy()
    for i in range(len(z)):
        step=1e-6
        delta[i]+=step
        plus=residual(delta,g,nu,flux,mref)
        delta[i]-=2*step
        minus=residual(delta,g,nu,flux,mref)
        delta[i]=z[i]
        matrix[:,i]=(plus-minus)/(2*step)
    return matrix


def solve(path,n,end,ghz=None,flux=None,expansion=None,refine=True,hot_side=False,restart=False,focus=None):
    with threadpool_limits(limits=1):
        orig=json.loads(path.read_text())
        F=orig['incident'] if flux is None else flux
        ghz=orig['GHz'] if ghz is None else ghz
        a=orig['expansion'] if expansion is None else expansion
        g,z=m.grid(n,a,focus=focus)
        q=orig['profile']
        alt=np.cumsum(g[0])-g[0]/2
        for i,(key,f) in enumerate([('rho_kg_m3',np.log),('u_m_s',lambda v:np.array(v)/1e5),('T_K',np.log)]):
            z[i::3]=np.interp(alt,q['height_m'],f(q[key]))
        nu=m.LASER if ghz==0 else ghz*1e9
        mref=max(abs(orig['outer_mass']),1e-10)
        args=(g,nu,F,mref)
        lo=np.tile([-80.,-99.,np.log(200.)],len(g[0]))
        hi=np.tile([-2.,99.,np.log(3e8)],len(g[0]))
        trial=z.copy()
        err=float(max(abs(residual(z,*args))))
        neval=0
        if refine and not hot_side and not restart:
            sol=least_squares(residual,np.clip(z,lo+.001,hi-.001),jac=derivative,bounds=(lo,hi),
                              args=args,gtol=1e-11,ftol=1e-12,xtol=1e-12,x_scale='jac',max_nfev=700)
            err=float(max(abs(sol.fun)))
            neval=sol.nfev
            if err<.025:
                trial=sol.x.copy()
        print(path.stem,n,'stationary solve residual',err,'evals',neval,flush=True)
        z=trial
        # Perturb the lower corona as an independent stability check.
        if not restart:
            z[2::3]+=.003*np.exp(-(np.log((alt+1e4)/2e7))**2)
        data,z,z0,g,md,heat=m.run(n=n,expansion=a,ghz=ghz,flux=F,end=end,wall=140.,initial=z,sample=True,mode=3 if hot_side else 0,focus=focus)
        data.update(root_residual=err,seed=str(path.relative_to(path.parents[1])),previous_duration_s=orig["t"],root_nfev=neval, used_stationary_seed=bool(refine and not hot_side and err<.025),
                    profile=dict(height_m=alt.tolist(),T_K=np.exp(z[2::3]).tolist(),
                                 rho_kg_m3=np.exp(z[::3]).tolist(),u_m_s=(1e5*z[1::3]).tolist(),
                                 face_mass=md.tolist(),deposited_W_m2=heat.tolist()))
        folder=path.parents[1]/('transport' if hot_side else ('continue_'+path.parent.name if restart else 'relaxed'))
        if focus:
            folder=path.parents[1]/'focused'
        folder.mkdir(exist_ok=True)
        name=f'a{a:g}_f{ghz:g}_p{F:.0e}.json'
        if focus:
            name=f'z{focus[0]:.0f}_dx{focus[1]:g}_'+name
        (folder/f'n{n}_{name}').write_text(json.dumps(data,indent=1)+'\n')
        print('physical verification', data['stop'],data['mass_spread'],data['recent_mass_change'],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('path',type=Path)
    p.add_argument('--n',type=int,default=48)
    p.add_argument('--end',type=float,default=1e6)
    for key in ('ghz','flux','expansion'):
        p.add_argument('--'+key,type=float)
    p.add_argument('--interpolate',dest='refine',action='store_false')
    p.add_argument('--hot-side',action='store_true')
    p.add_argument('--restart',action='store_true')
    p.add_argument('--focus',type=float,nargs=2,metavar=('HEIGHT_M','SPACING_M'))
    args=p.parse_args()
    solve(**vars(args))
