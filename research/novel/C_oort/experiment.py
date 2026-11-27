#!/usr/bin/env python3
"""Reproduce the Oort-cloud experiment and its tables/figures."""
import ctypes as ct
import json
import os
from pathlib import Path
import subprocess
import time
from urllib.request import urlretrieve

import astropy.constants as c
import astropy.units as u
from astropy.coordinates import SkyCoord, BarycentricMeanEcliptic
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rebound
from scipy.stats import qmc

os.chdir(Path(__file__).resolve().parent)
OUT = Path("out")
OUT.mkdir(exist_ok=True)
MYR = 1e6
YEAR = u.yr.to(u.s)
AU = u.au.to(u.m)
MU = c.GM_sun.to_value(u.au**3/u.yr**2)
SI = YEAR**2/AU
TIDE = 4*np.pi*0.1*c.GM_sun.value/u.pc.to(u.m)**3*YEAR**2
A_CEN = SkyCoord("14h39m36.50s", "-60d50m02.3s", frame="fk5")
ECL = SkyCoord(lon=0*u.deg, lat=90*u.deg, frame=BarycentricMeanEcliptic)
GAL = SkyCoord(l=0*u.deg, b=90*u.deg, frame="galactic").icrs.cartesian.xyz.value
POLE = ECL.icrs.cartesian.xyz.value
DIR = {"polar": POLE, "alpha": A_CEN.icrs.cartesian.xyz.value}
TIERS = {"baseline": 2.30e-11, "fastest": 1.18e-10, "caplan": 1e-9,
         "stretch": 1.59e-9, "ceiling": 3.18e-8}
END = 5*MYR
BURN = 3*MYR
BIN = .5*MYR
BINS = np.arange(0, END+BIN, BIN)
REPS = 8
POWER = int(os.environ.get("OORT_POWER", 13))
STEP = 2000.
Q_EDGE = 15.
SAMPLE_MIN, SAMPLE_MAX = 3000., 100000.


def load_integrator():
    version = "5.2.3"
    if rebound.__version__ != version:
        raise RuntimeError(f"Expected REBOUND {version}, found {rebound.__version__}")
    header = OUT/"rebound.h"
    if not header.exists():
        urlretrieve(f"https://raw.githubusercontent.com/hannorein/rebound/{version}/src/rebound.h", header)
    # The drift ABI uses only this public particle layout (64-bit Linux).
    particle = header.read_text().split("struct reb_particle {", 1)[1].split("};", 1)[0]
    (OUT/"rebound_particle.h").write_text("struct reb_simulation;\n#define REB_PAD(s)\n"
                                          "struct reb_particle {" + particle + "};\n")
    lib = OUT/"integrate.so"
    rebound_lib = Path(rebound.clibrebound._name).resolve()
    subprocess.run(["gcc", "-O3", "-shared", "-fPIC", "-fopenmp", "-Iout",
                    "integrate.c", str(rebound_lib), "-lm",
                    f"-Wl,-rpath,{rebound_lib.parent}", "-o", str(lib)], check=True)
    func = ct.CDLL(str(lib.resolve())).ensemble
    vec = np.ctypeslib.ndpointer(dtype=np.float64, flags="C_CONTIGUOUS")
    func.argtypes = [ct.c_int, vec, vec, ct.c_double, ct.c_double,
                     ct.c_int, ct.c_int, ct.c_int, ct.c_int, vec, vec, ct.c_double, ct.c_double]
    func.restype = None
    return func


def unit_vectors(cosi, node, arg):
    sini = np.sqrt(1-cosi*cosi)
    zero = np.zeros_like(cosi)
    x = np.stack([np.cos(node), np.sin(node), zero], axis=-1)
    y = np.stack([-np.sin(node)*cosi, np.cos(node)*cosi, sini], axis=-1)
    return (x*np.cos(arg)[..., None]+y*np.sin(arg)[..., None],
            y*np.cos(arg)[..., None]-x*np.sin(arg)[..., None])


def states(a, e, x, y, mean):
    # Monotone eccentric anomaly inversion, including near-parabolic inputs.
    lo = np.zeros_like(mean)
    hi = np.full_like(mean, 2*np.pi)
    for _ in range(49):
        mid = (lo+hi)*.5
        low = mid-e*np.sin(mid) < mean
        lo, hi = np.where(low, mid, lo), np.where(low, hi, mid)
    E = (lo+hi)*.5
    pos = ((np.cos(E)-e)[:,None]*x +
           (np.sqrt(1-e*e)*np.sin(E))[:,None]*y)*a[:,None]
    vel = (-np.sin(E)[:,None]*x + (np.sqrt(1-e*e)*np.cos(E))[:,None]*y)
    vel *= (np.sqrt(MU/a)/(1-e*np.cos(E)))[:,None]
    return np.column_stack([pos, vel])


def sample(power):
    draws = np.vstack([qmc.Sobol(6, scramble=True, seed=718+i).random_base2(power)
                       for i in range(REPS)])
    f, g, cosi, node, arg, mean = draws.T
    norm = 2*(SAMPLE_MIN**(-.5)-SAMPLE_MAX**(-.5))
    a = SAMPLE_MIN*(SAMPLE_MAX/SAMPLE_MIN)**np.minimum(1,2*f)
    a = np.where(f < .5, a, (SAMPLE_MIN**(-.5)-(2*f-1)*norm/2)**-2)
    ap = a**(-1.5)/norm
    aw = ap/(.5*ap+.5/(np.log(SAMPLE_MAX/SAMPLE_MIN)*a))
    q = Q_EDGE*(a/Q_EDGE)**(2*g)
    q = np.where(g < .5, q, a*(1-(1-Q_EDGE/a)*np.sqrt(np.maximum(0,2*g-1))))
    e = 1-q/a
    p = 2*e/a
    proposal = .5*(p/(1-Q_EDGE/a)**2+1/(q*np.log(a/Q_EDGE)))
    weight = {str(edge): aw*(q>=edge)*p/((1-edge/a)**2*proposal)
              for edge in (15,32)}
    x,y = unit_vectors(2*cosi-1, 2*np.pi*node, 2*np.pi*arg)
    return a,e,x,y,states(a,e,x,y,mean*2*np.pi),weight


def secular_max_e(a,e,x,y,direction,acc,duration):
    j = np.sqrt(1-e**2)[:,None]*np.cross(x,y)
    ev = e[:,None]*x
    # e(phi) = e_parallel + e_perp cos(phi) + (direction cross j) sin(phi).
    ep = (ev@direction)[:,None]*direction
    v = ev-ep
    w = np.cross(direction,j)
    C = (np.sum(v*v,axis=1)+np.sum(w*w,axis=1))/2 + np.sum(ep*ep,axis=1)
    X = (np.sum(v*v,axis=1)-np.sum(w*w,axis=1))/2
    Y = np.sum(v*w,axis=1)
    phi = 1.5*acc*SI*duration/np.sqrt(MU/a)
    turn = np.mod(np.arctan2(Y,X), 2*np.pi)
    end = C+X*np.cos(2*phi)+Y*np.sin(2*phi)
    return np.sqrt(np.clip(np.maximum(np.maximum(e**2,end),
                        np.where(turn<=2*phi,C+np.hypot(X,Y),0)),0,1))


def stark_open(initial, direction, force):
    r,v = initial[:,:3], initial[:,3:]
    R = np.linalg.norm(r,axis=1)
    z = r@direction
    U = R+z
    ek = np.sum(v*v,axis=1)/2-MU/R
    E = ek-force*z
    pu = R*(np.sum(r*v,axis=1)/R+v@direction)/(2*U)
    L = np.cross(r,v)@direction
    cu = 2*U*pu**2+L**2/(2*U)-force*U**2/2-E*U
    disc = 4*E**2-6*force*cu
    m = (-2*E+np.sqrt(np.maximum(0,disc)))/(3*force)
    minimum = ((force/2*m+E)*m+cu)*m-L**2/2
    return ~((disc>0)&(m>U)&(minimum<0))


def replicate_mean(weight, array):
    w = weight.reshape(REPS,-1)
    return (w*array.reshape(REPS,-1)).sum(axis=1)/w.sum(axis=1)


def summarize(weight, data, escape_r, acc, direction):
    raw = {}
    for col,label in enumerate(("15","5","1")):
        times = data[:,col]
        prior_barrier = (data[:,0]>=0)&(data[:,col]>data[:,0]+.01)
        raw[label] = {}
        for mode, valid in (("all",times>=0), ("direct",(times>=0)&~prior_barrier)):
            raw[label][mode] = {
                "count": int(np.count_nonzero(valid & (weight>0))),
                "reps": replicate_mean(weight,valid).tolist(),
                "bins": [replicate_mean(weight, valid&(times>=left)&(times<right)).tolist()
                         for left,right in zip(BINS[:-1],BINS[1:])],
            }
    escape = (data[:,8]>0)&(data[:,9]>escape_r)&(data[:,10]>0)
    raw["escape"] = float(replicate_mean(weight,escape).mean())
    raw["escape_shutdown"] = float(replicate_mean(weight,(data[:,6]>0)&(data[:,7]>0)).mean())
    raw["positive_end"] = float(replicate_mean(weight,data[:,8]>0).mean())
    if acc and np.any(escape & (weight>0)):
        ew = weight[escape]
        raw["escape_centroid_along_force_pc"] = float(np.average(
            data[escape,11]/(acc*SI),weights=ew)*u.au.to(u.pc))
        raw["escape_centroid_speed_kms"] = float(np.average(
            data[escape,12]/(acc*SI),weights=ew)*AU/YEAR/1000)
    return raw


def run(power):
    func = load_integrator()
    a,e,x,y,initial,weight = sample(power)
    jobs = [("tide",0,"polar","step",STEP)]
    jobs += [(k,acc,d,"step",STEP) for k,acc in TIERS.items() for d in DIR]
    jobs += [(k,acc,d,"brake",STEP) for k,acc in TIERS.items()
             if k!="ceiling" for d in DIR]
    jobs += [("baseline",TIERS["baseline"],"alpha",profile,STEP)
             for profile in ("smooth","impulse")]
    jobs += [(f"grid-{acc:.3g}",acc,d,"step",STEP)
             for acc in np.array([.5,1,2,4,8,12,17])*1e-12 for d in DIR]
    jobs += [(k,acc,d,"fine",STEP/2) for k,acc,d in
             [("tide",0,"polar"),("baseline",TIERS["baseline"],"alpha"),
              ("stretch",TIERS["stretch"],"alpha")]]
    results = {}
    prior_data = {}
    for key,acc,d,profile,dt in jobs:
        job_start = time.monotonic()
        name = f"{key}/{d}/{profile}"
        direction = -DIR[d]
        acceleration = acc*SI
        force = np.ascontiguousarray(acceleration*direction)
        coast_r = 2*np.sqrt(MU/acceleration) if acc else SAMPLE_MAX*2
        ic = initial
        if profile=="impulse":
            ic = initial.copy()
            ic[:,3:] += BURN*force
        data = np.full((len(a),13),-1.)
        func(len(a),ic,data,MU,dt,round(END/dt),round(BURN/dt),
             int(profile=="brake"),round(.5*MYR/dt) if profile=="smooth" else 0,
             force if profile!="impulse" else np.zeros(3),GAL,TIDE,coast_r)
        if profile=="impulse":
            data[:,11:13] = np.nan
        if not np.all(np.isfinite(data[:,:11])):
            raise RuntimeError(f"Nonfinite integration in {name}")
        if profile=="fine":
            previous = prior_data[key,d]
            errors = {}
            for j, target in ((0,15),(1,5),(2,1)):
                sel = (data[:,j]>=0)|(previous[:,j]>=0)
                both = (data[:,j]>=0)&(previous[:,j]>=0)
                errors[str(target)] = {
                    "event_mismatch": int(np.count_nonzero(sel & ~both)),
                    "max_shared_time_error_yr": float(np.max(np.abs(data[both,j]-previous[both,j]),initial=0))}
        elif key in ("tide","baseline","stretch") and profile=="step":
            prior_data[key,d] = data
        row = {"acc":acc,"direction":d,"profile":profile,"dt_yr":dt,
               "r_stark_au":None if not acc else float(np.sqrt(MU/acceleration)),
               "stats":{w:summarize(wt,data,coast_r,0 if profile=="impulse" else acc,direction)
                       for w,wt in weight.items()}}
        if profile=="fine":
            row["refinement"] = errors
        if acc and profile in ("step","brake"):
            open_path = stark_open(initial,direction,acceleration)
            eligible = a*(1+e)<.2*np.sqrt(MU/acceleration)
            q_min = a*(1-secular_max_e(a,e,x,y,direction,acc,BURN/(2 if profile=="brake" else 1)))
            row["pure_stark_escape_channel"] = float(replicate_mean(weight["32"],open_path).mean())
            row["secular_weak_subset"] = {
                "fraction": float(replicate_mean(weight["32"],eligible).mean()),
                "predicted_osculating_q5": float(replicate_mean(weight["32"],eligible&(q_min<5)).mean()),
                "measured_passage_q5_during_burn": float(replicate_mean(
                    weight["32"],eligible&(data[:,1]>=0)&(data[:,1]<(BURN/(2 if profile=="brake" else 1)))).mean())}
            if profile=="step":
                row["a_bands"] = {}
                for l,r in zip([3000,10000,20000,50000],[10000,20000,50000,100001]):
                    selected = (a>=l)&(a<r)
                    row["a_bands"][str(l)] = {
                        "escaped": float(replicate_mean(weight["32"]*selected,
                                             (data[:,8]>0)&(data[:,9]>coast_r)&(data[:,10]>0)).mean()),
                        "q5": float(replicate_mean(weight["32"]*selected,data[:,1]>=0).mean())}
        results[name] = row
        print(name, f"{time.monotonic()-job_start:.1f}s",
              "q1/q5 raw", row["stats"]["32"]["1"]["all"]["count"],
              row["stats"]["32"]["5"]["all"]["count"], flush=True)
        (OUT/"runs.json").write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")
    return results


if __name__ == "__main__":
    run(POWER)
