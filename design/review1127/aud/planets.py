"""Independent finite-time eight-planet secular screen, J2000 elements + DE440 GMs.
Midpoint Fourier integration for Laplace coefficients; propagate affine linear ODEs
by a constant state-transition matrix. Units are m, s and Myr. No project imports.
"""
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
from pathlib import Path
import json
import numpy as np
from scipy.linalg import block_diag, expm
HERE=Path(__file__).resolve().parent
AU=149597870700.
MYR=365.25*86400*1e6
GM=1.3271244004127942e20
names="Mercury Venus EMB Mars Jupiter Saturn Uranus Neptune".split()
# a,e,i,long peri,long node. JPL table 1, base terms (not rates).
a,e,inc,peri,node=np.array([
[.38709927,.20563593,7.00497902,77.45779628,48.33076593],
[.72333566,.00677672,3.39467605,131.60246718,76.67984255],
[1.00000261,.01671123,-.00001531,102.93768193,0],
[1.52371034,.09339410,1.84969142,-23.94362959,49.55953891],
[5.202887,.04838624,1.30439695,14.72847983,100.47390909],
[9.53667594,.05386179,2.48599187,92.59887831,113.66242448],
[19.18916464,.04725744,.77263783,170.95427630,74.01692503],
[30.06992276,.00859048,1.77004347,44.96476227,131.78422574]]).T
mass=np.array([22031.868551,324858.592,398600.435507+4902.800118,42828.375816,
               126712764.1,37940584.8418,5794556.4,6836527.100580])*1e9/GM
speed=np.sqrt(GM*(1+mass)/(a*AU))
initial=np.r_[e*np.exp(1j*np.deg2rad(peri)),-1j*np.deg2rad(inc)*np.exp(1j*np.deg2rad(node)),1.]
arcsec_per_year=np.pi/648000*1e6
# Table 3 La2004 substituted for frequencies only; LL eigenvectors retained.
measured_g=np.array([.673021,3.087951,4.257452,5.59,7.452,17.368,17.916,28.245])*arcsec_per_year
measured_s=np.array([-26.347855,-18.850,-17.755,-7.05,-5.59,-2.9925259,-.691736,0])*arcsec_per_year


def matrices():
    phi=(np.arange(4096)+.5)*2*np.pi/4096
    A=np.zeros((8,8))
    B=np.zeros((8,8))
    for i in range(8):
        for j in range(8):
            if i==j:
                continue
            alpha=min(a[i],a[j])/max(a[i],a[j])
            v=(speed[i]/(AU*a[i]))*MYR*.25*mass[j]/(1+mass[i])
            v*=alpha*(alpha if a[i]<a[j] else 1)
            kernel=2*v*(1+alpha*alpha-2*alpha*np.cos(phi))**-1.5
            B[i,j]=np.mean(kernel*np.cos(phi))
            A[i,j]=-np.mean(kernel*np.cos(2*phi))
        A[i,i]=sum(B[i])
        B[i,i]=-A[i,i]
    return A,B


def shifted(matrix, observed, shift):
    freq, vec=np.linalg.eig(matrix)
    order=np.argsort(freq)
    vals=(observed.copy() if observed is not None else freq[order].copy())
    vals[0]*=1+shift
    vec=vec[:,order]
    return ((vec*vals)@np.linalg.inv(vec)).real


def affine(F,acc):
    M=np.zeros((17,17),dtype=complex)
    M[:16,:16]=F
    coupling=np.diag(-1.5*MYR*acc[2]/speed)
    M[:8,8:16]=coupling
    M[8:16,:8]=coupling
    M[:8,-1]=1.5*MYR*(acc[0]+1j*acc[1])/speed
    return 1j*M


def history(M,y,duration,dt):
    steps=int(np.ceil(duration/dt))
    one=expm(M*(duration/steps))
    # A block of 64 successive time samples, then repeated block advances.
    series=np.empty((64,len(y)),complex)
    series[0]=y
    for k in range(1,64):
        series[k]=one@series[k-1]
    block=np.linalg.matrix_power(one,64).T
    parts=[series]
    for _ in range(steps//64):
        parts.append(parts[-1]@block)
    return np.concatenate(parts)[:steps+1]


def screen(nodes,dt,paired=False):
    A,B=matrices()
    data=json.loads((HERE/"mission.json").read_text())["runs"]
    polar_a=data[1]["a_m_s2"]
    alpha_a=data[3]["a_m_s2"]
    alpha_time=data[3]["ideal_trip_Myr"]
    if paired:
        trimmed=json.loads((HERE/"trim.json").read_text())
        selected=[r for r in trimmed if r["cant"]==1 and r["iteration"]=="independent_mesh_seed"]
        solar_mass=GM/6.67430e-11
        polar_a=selected[0]["force_N"]/solar_mass
        alpha_a=selected[1]["force_N"]/solar_mass
        alpha_time=2*np.sqrt(4.37*299792458*(MYR/1e6)/alpha_a)/MYR
    axis=np.array([-.3741287110,-.6339295144,-.6768759697]) # unit ecliptic axis in mission ledger
    assert abs(np.linalg.norm(axis)-1)<1e-9
    records={}
    for observed in (False,True):
        B1=shifted(B,measured_s if observed else None,0.)
        for shift in .02*np.cos(np.linspace(0,np.pi,nodes)):
            A1=shifted(A,measured_g if observed else None,shift)
            F=block_diag(A1,B1)
            free=affine(F,np.zeros(3))
            # One history supplies all three polar windows; 100 Myr ends exactly on grid.
            ctrl=history(free,initial,100.,dt)
            for sign in (1,-1):
                command=[0,0,sign*polar_a]
                polar=history(affine(F,command),initial,100.,dt)
                for window in (1,10,100):
                    size=round(window/dt)+1
                    update(records,str(window),abs(polar[:size,:16]-ctrl[:size,:16]).max(axis=0))
            half=alpha_time/2
            pos=axis*alpha_a
            ref=initial
            forced=initial
            for direction in (pos,-pos):
                leg=history(affine(F,direction),forced,half,dt)
                baseline=history(free,ref,half,dt)
                update(records,"Alpha",abs(leg[:,:16]-baseline[:,:16]).max(axis=0))
                forced,ref=leg[-1],baseline[-1]
    return {k:dict(e_by_planet=v[:8].tolist(), max_plane_deg=np.rad2deg(v[8:]).max(),
                   binding=names[np.argmax(v[:8])],fraction_of_e_limit=v[:8].max()/.01) for k,v in records.items()}


def update(records,key,peak):
    records[key]=np.maximum(records.get(key,0),peak)


if __name__=="__main__":
    results={}
    for nodes,dt in [(9,.002),(25,.001)]:
        entry=screen(nodes,dt)
        results[f"{nodes}_nodes_{dt}_Myr"]=entry
        for k,v in entry.items():
            assert v["binding"]=="Neptune" and v["fraction_of_e_limit"]<.70 and v["max_plane_deg"]<.70
            print(nodes,k,v["fraction_of_e_limit"],v["max_plane_deg"],flush=True)
    results["paired_trimmed_25_nodes_0.001_Myr"]=screen(25,.001,paired=True)
    (HERE/"planets.json").write_text(json.dumps(results,indent=2)+"\n")
