"""Sunlight, local planet heat and eclipse in the delivered-customer orbit."""
import numpy as np
from scipy.stats import qmc
from r2_io import *
from r2_host import host
from r2_thermal import generator,common_case

def regional():
    col=peer('collector/out/element.json');g=generator(col);h=host()
    cases=[]
    # Representative worst eclipse (Sun in orbital plane). Earth IR and albedo are boundary assumptions,
    # Mercury reradiates a fraction of the local solar day, varied with phase at peri/apohelion.
    for site,R,alt,r,albedo,Tnight in [('LEO',6371008.4,400e3,1.,.30,240.),('Mercury_peri',2439700,400e3,.3075,.10,110.),('Mercury_apo',2439700,400e3,.4667,.10,110.)]:
        phi=np.arange(144)*2*np.pi/144
        ang=math.asin(R/(R+alt));u=qmc.Sobol(2,scramble=True,seed=19).random_base2(10)
        mu=1-u[:,0]*(1-math.cos(ang)); transverse=np.sqrt(1-mu*mu)
        ray=np.stack([mu,transverse*np.cos(2*np.pi*u[:,1]),transverse*np.sin(2*np.pi*u[:,1])],axis=1)
        omega=2*np.pi*(1-math.cos(ang))
        rows=[]
        for t in phi:
            lit=abs((t+math.pi)%(2*math.pi)-math.pi)<math.pi-ang
            sun=np.array([-np.cos(t),np.sin(t),0.])
            di=max(0,np.cos(t))
            M=SIGMA*Tnight**4+(0 if site=='LEO' else (1-albedo)*SOL/r**2*di)
            ref=albedo*SOL/r**2*di
            # Edge-on-to-Sun thermal/load panels have normal to local orbital plane.
            qr=omega/math.pi*np.mean(abs(ray[:,2]))*(.85*M+.18*ref)
            choices=[]
            for a in range(0,81,5):
                n=sun*math.cos(math.radians(a))+np.array([0,0,1])*math.sin(math.radians(a))
                qw=omega/math.pi*np.mean(abs(ray@n))*(.8*M+.86*ref)
                row=dict(sunlit=int(lit),extra_wing_absorbed_W_m2=qw,extra_rack_absorbed_W_m2=qr,angle_wing_IR={},solar_multiplier=1)
                k=common_case(g,h,r,row,False,'normal',a)
                choices.append(k)
            v=max(choices,key=lambda x:(round(x['load_W']),-x['wing_loaded_K']))
            rows.append(v)
        cases.append(dict(site=site,altitude_m=alt,heliocentric_r_AU=r,eclipse_fraction=ang/math.pi,
            mean_load_W=float(np.mean([x['load_W'] for x in rows])),peak_load_W=max(x['load_W'] for x in rows),
            min_rack_capacity_W=min(x['rack_rejection_capacity_W'] for x in rows),
            thermal_failure_daylight_fraction=sum(not v['qualified_under_trial'] and v['solar_incident_W']>0 for v in rows)/len(rows),
            maximum_wing_K=max(x['wing_loaded_K'] for x in rows),trial_open_survival_failed=any(v['open_K']>447 for v in rows),
            net_user_energy_basis='no compute in eclipse or failed daylight; 144 orbital phases, uncalibrated uniform apparent planetary disk with phase-dependent exitance'))
    return cases
if __name__=='__main__': put('local_orbits',dict(cases=regional()))
