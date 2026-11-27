"""Run one sweep partition at a time. Each result records its physical stop time."""
import argparse
from concurrent.futures import ProcessPoolExecutor

import json
from pathlib import Path
import model

def execute(case):
    n,a,nu,F,t,wall,ramp,group=case
    folder=Path(__file__).resolve().parent/"out"/group
    folder.mkdir(exist_ok=True)
    tag=f"n{n}_a{a:g}_f{nu:g}_p{F:.0e}"
    path=folder/(tag+".json")
    try:
        result,z,z0,g,md,heat=model.run(n=n,expansion=a,ghz=nu,flux=F,end=t,wall=wall,sample=True,ramp=ramp)
        import numpy as np
        result["profile"] = dict(height_m=(np.cumsum(g[0])-g[0]/2).tolist(),T_K=np.exp(z[2::3]).tolist(),
                                  rho_kg_m3=np.exp(z[::3]).tolist(),u_m_s=(1e5*z[1::3]).tolist(),
                                  face_mass=md.tolist(),deposited_W_m2=heat.tolist())
    except (ArithmeticError, ValueError) as exc:
        result=dict(n=n,expansion=a,GHz=nu,incident=F,stop=repr(exc))
    path.write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
    print(tag,result['stop'],round(result.get('t',0)),round(result.get('mass_spread',0),3),flush=True)

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument('--group',choices=('cases','step','optical_mesh'),default='cases')
    ap.add_argument('--ramp',type=float,default=50000.)
    ap.add_argument('--n',type=int,default=48)
    ap.add_argument('--expansion',type=float,default=1.)
    ap.add_argument('--ghz',type=float,nargs='+',default=[.5,.914,3.,0.])
    ap.add_argument('--flux',type=float,nargs='+')
    ap.add_argument('--end',type=float,default=3e5)
    ap.add_argument('--wall',type=float,default=120.)
    ap.add_argument('--workers',type=int,default=4)
    args=ap.parse_args()
    cases=[(args.n,args.expansion,nu,F,args.end,args.wall,args.ramp,args.group) for nu in args.ghz
           for F in (args.flux if args.flux is not None else
                     ((1e10,1e12,1e15) if nu==0 else (1e5,1e7,1e9)))]
    with ProcessPoolExecutor(args.workers) as pool:
        list(pool.map(execute,cases))
