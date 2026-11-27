"""Resolve the prescribed 0.65 au slot forcing along radial, along-track and orbit normal.
The sampled forces are feed-forward commands. No traffic/position feedback qualification.
"""
from pathlib import Path
import sys, math
import numpy as np
import rebound
from r2_physics import ROOT,C,Q_,S1
sys.path.append(str(ROOT.parent/'evals'))
from orbit import PLANETS
AU=C.AU.to('m').m;GM=C.GM_sun.to('m^3/s^2').m;YEAR=Q_(1,'yr').to('s').m
LIGHT=C.c.to('m/s').m;R=.65;PRESS=S1/R**2/LIGHT
def planets(steps=365):
    sim=rebound.Simulation();sim.G=GM*YEAR**2/AU**3;sim.add(m=1);sim.integrator='ias15'
    for a,e,i,L,varpi,node,mu in PLANETS:
        sim.add(primary=sim.particles[0],m=mu*1e9/GM,a=a,e=e,inc=np.deg2rad(i),Omega=np.deg2rad(node),omega=np.deg2rad(varpi-node),M=np.deg2rad(L-varpi))
    sim.move_to_com()
    t=np.arange(100*steps+1)/steps
    pos=np.empty((len(t),len(PLANETS),3))
    for i,ti in enumerate(t):
        sim.integrate(ti);origin=np.array(sim.particles[0].xyz)
        pos[i]=np.array([p.xyz for p in sim.particles[1:]])-origin
    return t,pos
def demand(t,pos,beta,phase=0):
    om=math.sqrt(GM*(1-beta)/(R*AU)**3);phi=om*t*YEAR+phase
    ci,si=np.cos(np.deg2rad(8)),np.sin(np.deg2rad(8))
    r=np.array([np.cos(phi),np.sin(phi)*ci,np.sin(phi)*si]).T
    tan=np.array([-np.sin(phi),np.cos(phi)*ci,np.cos(phi)*si]).T
    norm=np.array([0,-si,ci]);d=pos-R*r[:,None,:]
    mu=np.array([a[-1]*1e9 for a in PLANETS])
    tide=(mu[None,:,None]/AU**2*(d/np.linalg.norm(d,axis=2)[:,:,None]**3-pos/np.linalg.norm(pos,axis=2)[:,:,None]**3)).sum(axis=1)
    acc=-tide+beta*GM/(R*AU)**2*om*R*AU/LIGHT*tan
    return np.stack(((acc*r).sum(axis=1),(acc*tan).sum(axis=1),acc@norm),axis=1)
def rolling(x,t):
    steps=round(1/(t[1]-t[0]));yr=.5*(x[1:]+x[:-1]).reshape(-1,steps).sum(axis=1)*YEAR/steps
    windows=np.convolve(yr,np.ones(20),'valid')
    return float(windows.max())
def evaluate(t,pos,area,mass,albedo=.82,available=1.,phase=0,solar=1.,
             wing_cosine=.916837, slot_cosine=.916837, wing_reflectance=.14):
    # cm drift balanced pairs with opposite moment arms. Nominal 45 degree attitude.
    # The hub reference orbit tracks this outward DC bias. Area reductions leave the original bias in place.
    mu=2**-.5
    k_ir=(2/3)*(.72-.10)/(.72+.10)
    # Rear coating emits more absorbed heat outward. Recoil subtracts along the outward panel normal.
    def normal_force_coeff(c,rho):return 2*rho*c-k_ir*(1-rho)
    bias=PRESS*area*mu*((1-.82)+normal_force_coeff(mu,.82)*mu)
    def wing_force(cosine, reflectance):
        return PRESS*625*cosine*((1-reflectance)+2*reflectance*cosine**2)
    # The prescribed slot has one nominal beta. Flight samples can command a different cant.
    core=wing_force(slot_cosine,.14)
    beta=(core+bias)/mass/(GM/(R*AU)**2)
    a=demand(t,pos,beta,phase)
    # available SRP at current illumination, plus fixed reference bias shift.
    live=PRESS*solar*area*available
    fr45=live*mu*((1-albedo)+normal_force_coeff(mu,albedo)*mu)
    bias_shift=(solar*wing_force(wing_cosine,wing_reflectance)-core+fr45-bias)/mass
    requested=a.copy();requested[:,0]-=bias_shift
    inward=fr45/mass;outward=(live*((1-albedo)+normal_force_coeff(1.,albedo))-fr45)/mass
    transverse=live*mu*normal_force_coeff(mu,albedo)*mu/mass
    lit=np.broadcast_to(transverse>0,len(t))
    residual=requested.copy()
    if np.any(lit):
        radial_limit=np.where(requested[:,0]<0,inward,outward)
        side_limit=np.broadcast_to(transverse,len(t))
        effort=(np.abs(requested[lit,0])/radial_limit[lit]
                +np.abs(requested[lit,1:]).sum(axis=1)/side_limit[lit])
        residual[lit]=requested[lit]*(1-1/np.maximum(1,effort))[:,None]
    size=np.linalg.norm(residual,axis=1);whole=np.linalg.norm(a,axis=1)
    return dict(vane_area_m2=area,maneuver_mass_kg=mass,live_area_fraction=available,solar_fraction=solar,reflectance=albedo,phase_rad=phase,beta=beta,
        nominal_radial_bias_N=bias,radial_bias_shift_m_s2=bias_shift,thermal_recoil_fraction_of_absorbed_along_normal=k_ir,positive_radial_increment_N=outward*mass,negative_radial_increment_N=inward*mass,transverse_increment_N=transverse*mass,
        full_max_rolling20_m_s=rolling(whole,t),residual_max_rolling20_m_s=rolling(size,t),
        days_fraction_fully_photonic=float(np.mean(size<1e-14)),peak_residual_N=mass*float(size.max()),
        extrema_requested_um_s2=[list(a.min(axis=0)*1e6),list(a.max(axis=0)*1e6)],
        median_residual_N=float(np.median(size)*mass))
