"""Paired comet experiment on the actual fixed-axis two-leg history and 2 Myr coast.

Use the project's exact Kepler drifter and importance-sampled initial conditions.
Run its pure sampling definitions without importing its output/plot side effects.
"""
import argparse
import ast
import ctypes
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import rebound
from scipy.stats import qmc, t
import ladder as l
import schedule

SOURCE = l.ROOT/'research/novel/C_oort'
EXPORT = l.BASE/'exports'


def initial_conditions(power, mu):
    # Reuse these pure functions verbatim; the original module changes cwd, makes a
    # directory and loads a plotting backend on import.
    tree = ast.parse((SOURCE/'experiment.py').read_text())
    funcs = [f for f in tree.body if isinstance(f, ast.FunctionDef)
             and f.name in ('unit_vectors', 'states', 'sample')]
    scope = dict(np=np,qmc=qmc,REPS=8,SAMPLE_MIN=3000.,SAMPLE_MAX=100000.,Q_EDGE=15.,MU=mu)
    exec(compile(ast.Module(funcs,type_ignores=[]), 'C_oort/experiment.py', 'exec'), scope)
    return scope['sample'](power)[4:]


def experiment(accel, power, step_yr, working=False):
    mu = l.GM*l.YR**2/l.AU**3
    states, weights = initial_conditions(power, mu)
    duration = 2*np.sqrt(l.D/accel)/l.YR
    events=schedule.profile()
    if working:
        duration=events[-1][0]/l.YR
    burn = 2*int(np.ceil(duration/(2*step_yr)))
    dt = duration/burn
    steps = burn + int(np.ceil(2e6/dt))
    # C solver expects the fictitious acceleration on comets, in ICRS.
    axis = l.read(l.EXPORT/'caplan_design.json')['control']['outward_axis_ecliptic']
    tilt = np.deg2rad(23.4392911)
    x,y,z = axis
    axis = np.array([x,y*np.cos(tilt)-z*np.sin(tilt),y*np.sin(tilt)+z*np.cos(tilt)])
    gal = np.array([-.867666149,-.1980763734,.4559837762]) # ICRS Galactic north
    tide = 4*np.pi*.1*l.GM/(3.085677581491367e16)**3*l.YR**2
    if rebound.__version__ != '5.2.3':
        raise RuntimeError('The reference drift requires REBOUND 5.2.3')
    with tempfile.TemporaryDirectory(dir=l.BASE/'analysis') as work:
        so = Path(work)/'cloud.so'
        src=SOURCE/'integrate.c'
        if working:
            line='double sign = k >= burn ? 0 : (reverse && k >= burn/2 ? -1 : 1);'
            replacement=(f'double mid=elapsed+h/2; double sign=k>=burn ? 0 : (mid>{events[2][0]/l.YR:.17g} ? -1 : '
                         f'(mid>{events[1][0]/l.YR:.17g} ? 1 : {schedule.START/schedule.CAP:.17g}));')
            original=src.read_text()
            assert original.count(line)==1
            src=Path(work)/'forward.c'
            src.write_text(original.replace(line,replacement))
        subprocess.run(['gcc','-O3','-fopenmp','-shared','-fPIC',str(src),
                        '-I'+str(SOURCE/'out'),rebound.clibrebound._name,'-lm','-o',str(so)],check=True)
        drift = ctypes.CDLL(str(so)).ensemble
        vec = np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
        I,F = ctypes.c_int,ctypes.c_double
        drift.argtypes = [I,vec,vec,F,F,I,I,I,I,vec,vec,F,F]
        drift.restype = None
        samples = {}
        counts = {}
        for name, a in [('tide_only',0.),('drive',accel)]:
            data = np.full((len(states),13),-1.)
            drift(len(states),states,data,mu,dt,steps,burn,1,0,axis*a*l.YR**2/l.AU,gal,tide,2e5)
            # Common stripping diagnostic, identical for drive and unforced twin.
            diagnostics = {'stripped':(data[:,8]>0)&(data[:,9]>2e5)&(data[:,10]>0)}
            for col, radius in [(1,5),(2,1)]:
                diagnostics[f'direct_{radius}AU']=(data[:,col]>=0)&(data[:,col]<=data[:,0]+.01)
            samples[name]={}
            counts[name]={}
            for edge,w in weights.items():
                counts[name][edge]={k:int(np.count_nonzero(hit & (w>0))) for k,hit in diagnostics.items()}
                den = w.reshape(8,-1).sum(axis=1)
                samples[name][edge]={key:(w*hit).reshape(8,-1).sum(axis=1)/den
                                     for key,hit in diagnostics.items()}
    rows = {}
    for edge in weights:
        rows[edge] = {}
        for key, ref in samples['tide_only'][edge].items():
            driven = samples['drive'][edge][key]
            # Paired one-sided 95% t bound on driven - 2*control. No division
            # by a noisy or empty individual scramble. Descriptive for eight scrambles.
            diff = driven - 2*ref
            upper = diff.mean()+t.ppf(.95,7)*diff.std(ddof=1)/np.sqrt(8)
            rows[edge][key] = dict(tide_fraction=ref.mean(),drive_fraction=driven.mean(),
                                   ratio=driven.mean()/ref.mean() if ref.mean() else None,
                                   raw_control=counts['tide_only'][edge][key],raw_drive=counts['drive'][edge][key],
                                   tide_replicates=ref.tolist(),drive_replicates=driven.tolist(),
                                   upper95_difference_from_twice_control=float(upper),
                                   below_twice_control_95=bool(upper<0))
    return dict(working_schedule=working,acceleration_events_SI=events if working else None,acceleration_m_s2=accel,trip_Myr=duration/1e6,coast_Myr=(steps-burn)*dt/1e6,
                sample_count=len(states),scrambles=8,max_step_yr=step_yr,step_yr=dt,results=rows,
                passed_direct_flux=all(rows[e][key]['below_twice_control_95'] for e in rows
                                       for key in ('direct_1AU','direct_5AU')),
                model='First entry inside 15 AU, vertical Galactic tide, fixed GM, solar-polar push and brake. No encounters, planetary scattering or replenishment. Escape requires positive energy, outward motion and r > 200,000 AU.',
                inputs_sha256={k:l.sha(SOURCE/k) for k in ('experiment.py','integrate.c','out/rebound_particle.h')})


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--accel',type=float,default=2e-14)
    p.add_argument('--power',type=int,default=10)
    p.add_argument('--step',type=float,default=4000.)
    p.add_argument('--name',default='cloud_history.json')
    p.add_argument('--working',action='store_true')
    args=p.parse_args()
    result=experiment(args.accel,args.power,args.step,args.working)
    import json
    dest=EXPORT/args.name
    tmp=dest.with_suffix('.partial')
    tmp.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    tmp.replace(dest)
    print(result)
