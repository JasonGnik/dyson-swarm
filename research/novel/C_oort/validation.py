"""Independent IAS15, separatrix, and phase-space flux checks."""
import ctypes as ct
import json

import astropy.units as u
import numpy as np
import rebound
from scipy.integrate import quad
from scipy.stats import qmc

from experiment import (A_CEN, AU, BURN, DIR, END, GAL, MU, MYR, OUT, POLE,
                        SI, TIDE, TIERS, YEAR, BarycentricMeanEcliptic,
                        load_integrator, secular_max_e, stark_open, states, unit_vectors)


def eccentricity(p):
    r = np.array(p.xyz)
    v = np.array(p.vxyz)
    return np.cross(v, np.cross(r,v))/MU - r/np.linalg.norm(r)


def ias15_case(a,e,i,phase,force,direction):
    x,y = unit_vectors(np.array([np.cos(i)]),np.array([.2]),np.array([.8]))
    initial = states(np.array([a]),np.array([e]),x,y,np.array([1.4]))[0]
    j = np.sqrt(1-e*e)*np.cross(x,y)[0]
    ev = e*x[0]
    parallel = (ev@direction)*direction
    pred = parallel+(ev-parallel)*np.cos(phase)+np.cross(direction,j)*np.sin(phase)
    period=2*np.pi*np.sqrt(a**3/MU)
    duration=phase*np.sqrt(MU/a)/(1.5*force)
    sim = rebound.Simulation()
    sim.G=MU
    sim.add(m=1)
    sim.add(x=initial[0],y=initial[1],z=initial[2],
            vx=initial[3],vy=initial[4],vz=initial[5])
    sim.N_active=1
    sim.integrator="ias15"

    def external(ptr):
        p=ptr.contents.particles[1]
        p.ax+=force*direction[0]
        p.ay+=force*direction[1]
        p.az+=force*direction[2]

    sim.additional_forces=external
    sim.integrate(duration)
    actual=eccentricity(sim.particles[1])
    return {"a_au":a,"initial_e":e,"orbital_periods":duration/period,
            "a_engine_over_solar_gravity":force*a*a/MU,
            "predicted_e_vector":pred.tolist(),"ias15_e_vector":actual.tolist(),
            "abs_vector_error":float(np.linalg.norm(pred-actual))}


def circular_channel(func):
    rs=10000.
    force=MU/rs**2
    direction=np.array([0.,0.,1.])
    radius=rs*np.array([.40,.43])
    ic=np.column_stack([radius,np.zeros((2,3)),np.sqrt(MU/radius),np.zeros(2)])
    data=np.full((2,13),-1.)
    func(2,ic,data,MU,1000.,5000,5000,0,0,force*direction,GAL,0.,2*rs)
    open_path=stark_open(ic,direction,force)
    assert open_path.tolist()==[False,True]
    assert list(data[:,9]>2*rs)==[False,True]
    return {"analytic_critical_a_over_r_stark":float(np.sqrt(3-2*np.sqrt(2))),
            "test_initial_a_au":radius.tolist(),"channel_open":open_path.tolist(),
            "final_r_au":data[:,9].tolist()}


def kepler_flux():
    func = ct.CDLL(str((OUT/"integrate.so").resolve())).backward
    vec = np.ctypeslib.ndpointer(dtype=np.float64, flags="C_CONTIGUOUS")
    func.argtypes = [ct.c_int,vec,vec,vec,ct.c_double,ct.c_double,
                     ct.c_double,vec,vec,ct.c_double]
    func.restype = None
    n1,n2=3000.,100000.
    norm=2*(n1**-.5-n2**-.5)
    duration=END
    logspan=np.log(n2/n1)
    values=[]
    for seed in range(4):
        f,g,t=qmc.Sobol(3,scramble=True,seed=47+seed).random_base2(14).T
        a=n1*np.exp(f*logspan)
        q=5*g
        when=np.ascontiguousarray(duration*t)
        vel=np.sqrt(MU*(2/q-1/a))
        ic=np.column_stack([q,np.zeros((len(a),3)),vel,np.zeros_like(a)])
        out=np.zeros((len(a),3))
        func(len(a),ic,when,out,MU,2000.,BURN,np.zeros(3),GAL,0.)
        P=2*np.pi*np.sqrt(a**3/MU)
        w=(a**-1.5/norm)*a*logspan*(2*(1-q/a)/a)*5*duration/P
        values.append(float(np.mean(w*(out[:,2]>=5))))
    def integrand(a):
        period=2*np.pi*np.sqrt(a**3/MU)
        return a**-1.5/norm*(1-(1-5/a)**2)*min(1.,duration/period)
    analytic=quad(integrand,n1,n2,epsabs=1e-13,points=[(MU*(duration/(2*np.pi))**2)**(1/3)])[0]
    assert abs(np.mean(values)/analytic-1)<.01
    return {"kepler_exact":analytic,"kepler_backward_replicates":values,
            "relative_error":float(np.mean(values)/analytic-1)}


def inner_screen():
    # Illustrative fixed-a populations. The stated e, i and q are model choices,
    # except for the Sedna discovery orbit (Brown et al. 2004, section 3).
    cases=[("classical",45.,0.,2.,30.),("scattered-60",60.,1-35/60,15.,30.),
           ("scattered-100",100.,1-35/100,15.,30.),
           ("Sedna-like",480.,1-76/480,11.927,30.),
           ("inner-Oort-like",1500.,1-76/1500,45.,30.)]
    phases=qmc.Sobol(2,scramble=True,seed=24).random_base2(14)*2*np.pi
    # Orthonormal rotation from ecliptic components to ICRS.
    ref=POLE
    ex=np.cross([0,0,1],ref)
    ex/=np.linalg.norm(ex)
    ey=np.cross(ref,ex)
    basis=np.column_stack([ex,ey,ref])
    result={}
    for label,a,e,inc,boundary in cases:
        n=len(phases)
        x,y=unit_vectors(np.full(n,np.cos(np.deg2rad(inc))),*phases.T)
        axis=np.full(n,a)
        eccentricity0=np.full(n,e)
        result[label]={}
        for k,acc in TIERS.items():
            for d,direction in DIR.items():
                max_e=secular_max_e(axis,eccentricity0,x,y,-basis.T@direction,acc,BURN)
                q=a*(1-max_e)
                result[label][f"{k}/{d}"]={
                    "a_au":a,"initial_q_au":a*(1-e),"initial_i_deg":inc,
                    "q_min_p05_p50_p95":np.quantile(q,[.05,.5,.95]).tolist(),
                    "fraction_qmin_lt30":float(np.mean(q<boundary)),
                    "epsilon_initial_aphelion":float(acc*SI*(a*(1+e))**2/MU)}
    return result


def circular_ring_screen():
    # JPL SSD Approximate Positions Table 1 and DE440 Planetary Masses.
    radii=np.array([5.20288700,9.53667594,19.18916464,30.06992276])
    gm=np.array([126712764.100000,37940584.841800,5794556.400000,6836527.100580])
    gm*=1e9*YEAR**2/AU**3
    r=45.
    cosine=np.cos(2*np.pi*np.arange(2048)/2048)
    offset=r-radii[:,None]*cosine
    distance=np.sqrt(r*r+radii[:,None]**2-2*r*radii[:,None]*cosine)
    first=MU/r**2+gm@np.mean(offset/distance**3,axis=1)
    second=-2*MU/r**3+gm@np.mean(1/distance**3-3*offset**2/distance**5,axis=1)
    omega,kappa=np.sqrt(first/r),np.sqrt(second+3*first/r)
    g=omega-kappa
    tilt=A_CEN.transform_to(BarycentricMeanEcliptic()).lat.rad
    return {"g_rad_per_myr":g*MYR,"precession_period_myr":2*np.pi/g/MYR,
            "alpha_e_max":{k:float(3*acc*SI*abs(np.cos(tilt))/(g*np.sqrt(MU/r))
                   *np.sin(min(g*BURN,np.pi)/2)) for k,acc in TIERS.items()}}


if __name__=="__main__":
    func=load_integrator()
    tests=[ias15_case(1000.,e,i,.59,MU/1000**2*3e-4,np.array([0.,0.,1.]))
           for e,i in [(0.,.7),(.75,1.0)]]
    assert max(case["abs_vector_error"] for case in tests)<.005
    analytic={}
    for k,acc in TIERS.items():
        analytic[k]={"r_stark_au":float(np.sqrt(MU/(acc*SI))),
                     "delta_v_3myr_kms":acc*BURN*YEAR/1000,
                     "omega_at_10000au_per_myr":float(1.5*acc*SI/np.sqrt(MU/10000)*MYR)}
    result={"ias15":tests,"stark_channel":circular_channel(func),
            "kepler_flux":kepler_flux(),"inner_screen":inner_screen(),
            "circular_45au_planet_rings":circular_ring_screen(),
            "analytic_tiers":analytic,"tide_at_z_10000au_m_s2":TIDE*10000/SI,
            "alpha_ecliptic_latitude_deg":A_CEN.transform_to(BarycentricMeanEcliptic()).lat.deg,
            "period_au_myr":{str(r):2*np.pi*np.sqrt(r**3/MU)/MYR for r in (3000,10000,100000)},
            "vcirc_10000au_kms":np.sqrt(MU/10000)*AU/YEAR/1000}
    (OUT/"validation.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="inner_screen"},indent=2))
