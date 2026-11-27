"""Perihelion-section importance sampling by backwards Hamiltonian flow."""
import ctypes as ct
import json
import os
import sys
import time

import numpy as np
from scipy.stats import qmc

from experiment import (AU, BIN, BINS, BURN, DIR, END, GAL, MU, MYR, OUT,
                        REPS, SAMPLE_MAX, SAMPLE_MIN, SI, TIDE,
                        load_integrator, unit_vectors)


def run(power=14, resume=False):
    load_integrator()
    func = ct.CDLL(str((OUT/"integrate.so").resolve())).backward
    vec = np.ctypeslib.ndpointer(dtype=np.float64, flags="C_CONTIGUOUS")
    func.argtypes = [ct.c_int, vec, vec, vec, ct.c_double, ct.c_double,
                     ct.c_double, vec, vec, ct.c_double]
    func.restype = None
    draws = np.vstack([qmc.Sobol(6,scramble=True,seed=810+i).random_base2(power)
                       for i in range(REPS)])
    f,g,w,node,arg,cosi = draws.T
    pericenter = np.where(g<.5, 2*g, 1+4*(2*g-1))
    dq_du = np.where(g<.5, 2, 8)
    time_at_peri = np.ascontiguousarray(END*w)
    x,y = unit_vectors(2*cosi-1,2*np.pi*node,2*np.pi*arg)
    r = x*pericenter[:,None]
    jobs = [(0,"polar")]+[(acc*1e-15,d) for acc in
                          (10,15,20,25,30,100,300,1000,3000,10000) for d in DIR]
    jobs += [(1.61e-13,"polar"), (4.28e-13,"polar")]  # Project passive comparisons
    jobs += [(2.30e-11,d) for d in DIR]
    output = OUT/"rare.json"
    results = json.loads(output.read_text()) if resume and output.exists() else {}
    for acc,d in jobs:
        for step in ([2000.,1000.] if (not acc or (d=="alpha" and any(abs(acc-x)<1e-25 for x in (20e-15,100e-15,2.30e-11)))) else [2000.]):
            key=f"{acc:.3g}/{d}/{step:g}"
            if key in results and results[key]["n"]==len(f):
                continue
            start = time.monotonic()
            # Certified energy coverage while the step engine is on follows
            # from conservation of E_K - F.r + Phi_tide. The larger cap
            # also covers the sampled post-burn trajectories; see the test.
            force = np.ascontiguousarray(-acc*SI*DIR[d])
            scale = MU/(2*30000.)
            maximum = max(2.5*MU/(2*SAMPLE_MIN), 6*acc*SI*SAMPLE_MAX)
            lo = np.arcsinh(-maximum/scale)
            hi = np.arcsinh(maximum/scale)
            k = lo+(hi-lo)*f
            en = scale*np.sinh(k)
            de_du = scale*np.cosh(k)*(hi-lo)
            speed = np.sqrt(2*(en+MU/pericenter))
            initial = np.column_stack([r,y*speed[:,None]])
            out = np.zeros((len(r),3))
            func(len(r),initial,time_at_peri,out,MU,step,BURN,force,GAL,TIDE)
            if not np.all(np.isfinite(out[:,:2])):
                raise RuntimeError("Nonfinite backward state")
            a,q,previous = out.T
            admissible = (a>=SAMPLE_MIN)&(a<=SAMPLE_MAX)&(q<=a)
            safe_a = np.where(admissible,a,SAMPLE_MIN)
            norm = 2*(SAMPLE_MIN**(-.5)-SAMPLE_MAX**(-.5))
            radial_force = ((time_at_peri<BURN)*(x@force)
                            -TIDE*(r@GAL)*(x@GAL))
            jac = (MU+2*en*pericenter+radial_force*pericenter**2)
            coeff = (4*safe_a*(safe_a**-1.5/norm)/(2*np.pi*(MU*safe_a)**1.5)
                     *jac*dq_du*de_du*END)
            stats = {}
            for edge in (15,32):
                edge_weight = coeff*admissible*(q>=edge)/(1-edge/safe_a)**2
                stats[str(edge)] = {}
                for target in (1,5):
                    stats[str(edge)][str(target)] = {}
                    for mode in ("all","direct"):
                        valid = (pericenter<target)&(previous>=(target if mode=="all" else 15))
                        weight = edge_weight*valid
                        reps = weight.reshape(REPS,-1)
                        stats[str(edge)][str(target)][mode] = {
                            "count":int(np.count_nonzero(weight)),
                            "reps":reps.mean(axis=1).tolist(),
                            "half_reps":reps[:,:reps.shape[1]//2].mean(axis=1).tolist(),
                            "bins":[(weight*((time_at_peri>=l)&(time_at_peri<r_))).reshape(
                                REPS,-1).mean(axis=1).tolist() for l,r_ in zip(BINS[:-1],BINS[1:])],
                            "max_abs_energy_fraction":float(np.max(np.abs(en[weight>0]),initial=0)/maximum)}
            results[key] = {"acc":acc,"direction":d,"step":step,
                            "n":len(f),"stats":stats}
            print(key,f"{time.monotonic()-start:.1f}s",stats["32"]["1"]["direct"]["count"],
                  np.mean(stats["32"]["1"]["direct"]["reps"]),flush=True)
            output.write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")
    return results


if __name__=="__main__":
    run(int(os.environ.get("OORT_RARE_POWER",14)), resume="--resume" in sys.argv)
