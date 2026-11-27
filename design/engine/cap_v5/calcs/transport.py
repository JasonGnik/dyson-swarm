"""Independent axisymmetric solar ray trace and diffuse two-face view-factor solve.
Lengths in cap radii, fluxes in bare solar irradiance, momenta in bare flux/c.
Class order fixed optic then vane. Positive tangent points poleward.
"""
import os
for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import numpy as np
import yaml
from scipy.special import ndtri
from scipy.stats import qmc
from pint import UnitRegistry

ROOT = Path(__file__).resolve().parents[1]
DESIGN = ROOT.parents[1]
P = yaml.safe_load((ROOT / "params.yaml").read_text())
K = yaml.safe_load((DESIGN / "params.yaml").read_text())["constants"]
L, GM, RS, AU, C, SB, G = (float(K[key]) for key in
    ("L_sun_W", "GM_sun_m3_s2", "R_sun_m", "AU_m", "c_m_s", "sigma_SB", "G_m3_kg_s2"))
R = P["radius_AU"] * AU
Q = RS / R
FILL = (P["panel_m"] / P["pitch_m"]) ** 2
U = UnitRegistry()
FLUX = (L*U.W/(4*np.pi*(R*U.m)**2)).to("W/m^2").m
LOAD = (FLUX*U.W/U.m**2/(C*U.m/U.s)/(GM*U.m**3/U.s**2/(R*U.m)**2)).to("g/m^2").m

@dataclass(frozen=True)
class Design:
    cant: float = 1.0
    rim: float = 75.
    rho: float = .9
    eps: tuple = (.03, .42)
    aperture: float = P["aperture"]
    vane: float = .1   # fraction of total footprint, not fraction of optical area
    rim_cant: float | None = None
    rim_bias: float = 0.  # degrees, fixed facets only; scales with sin(colatitude)
    occupancy: float = 1.
    actual: bool = True  # actual projected solar area and tilted IR normals
    slope: float = 2.
    alternating_age: bool = False

def geometry(d, n):
    lo = np.cos(np.deg2rad(d.rim))
    z = lo+(np.arange(n)+.5)*(1-lo)/n
    h = np.sqrt(1-z*z)
    amplitude = np.full(n,d.cant) if d.rim_cant is None else d.cant+(d.rim_cant-d.cant)*h/h[0]
    bias = np.deg2rad(d.rim_bias)*h/np.sin(np.deg2rad(P["rim_deg"]))
    return lo,z,h,np.tan(np.deg2rad(amplitude)),bias

def reflectance(d,n):
    return np.where(d.alternating_age & (np.arange(n)%2==1),P["reflectance_aged"],d.rho)

def normalize(*vec):
    mag = np.sqrt(sum(x*x for x in vec))
    return [x/mag for x in vec]

def histogram(i,w,n):
    return np.bincount(i, weights=w, minlength=n)

def trace(d, command, m, seed):
    n = len(command)
    lo, _, _, cant, bias = geometry(d,n)
    sky = (1-lo)/2 * FILL*d.occupancy
    areas = np.array([d.aperture-d.vane, d.vane])
    transfer = np.zeros((n,n))
    # Solar moment coefficients for every destination class, ring and source latitude
    coeff = np.zeros((2,5,n,n))
    out = np.zeros((6,n))
    max_lat = -90.
    sample_n = 2**m
    gen = qmc.Sobol(6, scramble=True, seed=seed)
    rms = np.hypot(d.slope,P["jitter_per_axis_mrad"])*.001
    for _ in range(sample_n//min(sample_n,32768)):
        u = gen.random(min(sample_n,32768)).T
        j = (u[0]*n).astype(int)
        z = lo+(1-lo)*u[0]
        h = np.sqrt(1-z*z)
        impact = Q*np.sqrt(u[1])
        north = impact*np.cos(2*np.pi*u[2])
        east = impact*np.sin(2*np.pi*u[2])
        radial = np.sqrt(1-impact**2)
        dz = z*radial+h*north
        # Closest point to origin followed by nearest sphere root. Stable near disk center.
        closest_z = z*impact**2-h*north*radial
        s_z = (closest_z+np.sqrt(Q**2-impact**2)*dz)/Q
        s = np.clip(((s_z+1)*n/2).astype(int),0,n-1)
        err_n, err_e = rms*ndtri(u[3:5])
        tilt_e = cant[j]*np.where(u[5]<.5,-1.,1.)
        rho=reflectance(d,n)[j]
        for k, angle in enumerate((bias,bias+command)):
            nr, nt, ne = normalize(1.,np.tan(angle[j])+err_n,tilt_e+err_e)
            cosin = radial*nr+north*nt+east*ne
            rr, rt, re = radial-2*cosin*nr, north-2*cosin*nt,east-2*cosin*ne
            rz = z*rr+h*rt
            miss2 = rt*rt+re*re
            hit = (rr<0)&(miss2<Q**2)
            t_z = (z*miss2-h*rr*rt-np.sqrt(np.maximum(0.,Q**2-miss2))*rz)/Q
            t = np.clip(((t_z[hit]+1)*n/2).astype(int),0,n-1)
            w = (cosin/radial if d.actual else np.ones(len(z))) * n/sample_n
            transfer += histogram(t*n+s[hit],w[hit]*sky*areas[k]*rho[hit],n*n).reshape(n,n)
            for b, val in enumerate((1.,radial-rho*rr,north-rho*rt,east-rho*re,dz)):
                coeff[k,b] += histogram(j*n+s,w*val,n*n).reshape(n,n)
            for b, val in enumerate((1.,dz,(~hit)*rho,(~hit)*rho*rz,hit*rho*rz,hit*rho)):
                out[b] += histogram(s,w*val*sky*areas[k]/n,n)
            # Forward sphere intersections, cap recrossing and maximum specular latitude at 1 AU.
            assert not np.any((~hit)&(z-2*rr*rz>=lo))
            travel = -rr+np.sqrt(rr**2+(AU/R)**2-1)
            if np.any(~hit):
                max_lat = max(max_lat,np.rad2deg(np.arcsin(np.max((z+travel*rz)[~hit])*R/AU)))
    return dict(transfer=transfer,coeff=coeff,out=out,max_lat=max_lat)

def illuminate(op,stellar_input):
    n=len(stellar_input)
    lum = np.linalg.solve(np.eye(n)-op['transfer'],stellar_input)
    assert np.max(abs(lum-op['transfer']@lum-stellar_input)) < 1e-12
    sun_pz = (2/3)*np.mean(lum*(-1+(np.arange(n)+.5)*2/n))
    caught, in_z, escaped, escape_z, return_z, returned = op['out']@lum
    return dict(rings=op['coeff']@lum,lum=lum,solar_force=in_z-sun_pz-escape_z,
                sun_recoil=return_z-sun_pz,direct=lum.mean()-caught,escaped=escaped,caught=caught,
                returned=returned,max_spec_lat_deg=op['max_lat'])

@lru_cache(maxsize=4)
def chords(rim,n,az):
    lo,z,h,_,_ = geometry(Design(rim=rim),n)
    ph = (np.arange(az)+.5)*np.pi/az
    co,si = np.cos(ph),np.sin(ph)
    # Row receives, column emits. Reflection symmetry about meridian permits half-circle.
    zi,zj = z[:,None,None],z[None,:,None]
    hi,hj = h[:,None,None],h[None,:,None]
    dot = zi*zj + hi*hj*co
    length = np.sqrt(2*(1-dot))
    radial = length/2
    tn = (zi*hj*co-hi*zj)/length
    te = -hj*si/length
    return radial,tn,te

def normals(d,command,ir=False):
    _,_,_,cant,bias = geometry(d,len(command))
    # IR rotations are deterministic. Random normals enter the solar BRDF directly.
    if ir and not d.actual:
        cant = np.zeros_like(cant)
        bias = command = np.zeros_like(bias)
    return np.array([normalize(np.ones(len(cant)),np.tan(angle),cant) for angle in (bias,bias+command)])

def faces(d,command,X,Y,Z):
    """Projected fractions of incoming chord relative to radial sheet by class and side.
    Side 0 is sunward. Split both azimuthal cants exactly. Cap the total encounter
    probability at one in near-tangent directions (unresolved grazing overlap).
    """
    norms = normals(d,command,ir=True)
    proj=[]
    for nr,nt,ne in norms:
        p = nr[:,None,None]*X+nt[:,None,None]*Y
        delta = ne[:,None,None]*Z
        proj.extend((.5*(np.maximum(p+delta,0)+np.maximum(p-delta,0))/X,
                     .5*(np.maximum(-p-delta,0)+np.maximum(-p+delta,0))/X))
    sizes = np.repeat([d.aperture-d.vane,d.vane],2)
    cover = FILL*d.occupancy*sum(v*a for v,a in zip(proj,sizes))
    correction = np.maximum(1.,cover)
    return [v/correction for v in proj]

def exchange(d,command,az):
    n = len(command)
    lo,z,h,_,_ = geometry(d,n)
    group = np.array([d.aperture-d.vane,d.vane])
    sky = FILL*d.occupancy*(1-lo)/2
    X,Y,Z = chords(d.rim,n,az)
    factors = faces(d,command,X,Y,Z)
    # Uniform bare spherical view factor dA/(4 pi R²), times oblique cosines
    # at both ends. Normalize per unit physical receiving area.
    view = np.empty((4,n,4,n))
    moments = np.empty((2,4,n,4,n))
    for a,recv in enumerate(factors):
        for b,emit in enumerate(factors):
            kernel = recv*emit.transpose(1,0,2)*sky*group[b//2]/n
            view[a,:,b,:] = kernel.mean(axis=2)
            moments[0,a,:,b,:] = (kernel*X).mean(axis=2)
            moments[1,a,:,b,:] = (kernel*Y).mean(axis=2)
    weights = np.repeat(group,2)
    flat = view.reshape(4*n,4*n)
    reciprocal = flat*np.repeat(weights,n)[:,None]
    assert abs(reciprocal-reciprocal.T).max()<1e-13
    assert np.max(flat.sum(axis=1)) < 1
    return view,moments

def heat(d,command,sol,operators):
    n=len(command)
    lo,z,h,_,_=geometry(d,n)
    group=np.array([d.aperture-d.vane,d.vane])
    sky=FILL*d.occupancy*(1-lo)/2
    view,moments=operators
    v = view.reshape(2,2,n,4*n)
    ef,eb = d.eps
    solar_heat = (1-reflectance(d,n))*sol['rings'][:,0]
    H = np.zeros((2,2,n))
    for _ in range(60):
        B = (solar_heat+ef*H[:,0]+eb*H[:,1])/(ef+eb)
        J = np.stack([ef*B+(1-ef)*H[:,0],eb*B+(1-eb)*H[:,1]],axis=1)
        new = v@J.ravel()
        if abs(new-H).max()<1e-13:
            break
        H = new
    assert abs(new-H).max()<1e-12
    assert abs(J.sum(axis=1)-H.sum(axis=1)-solar_heat).max()<1e-12
    # Diffuse recoil plus each absorbed/reflected incoming momentum. Input flux already
    # includes reflected IR, so radiosity accounts for recoil of that reflected part.
    incoming = (moments.reshape(2,2,2,n,4*n)@J.ravel()).sum(axis=2)
    norm = normals(d,command,ir=True)
    pressure = incoming + 2/3*norm[:,:2].transpose(1,0,2)*(J[:,0]-J[:,1])
    power = sky*np.mean(group@(J-H).sum(axis=1))
    ir_pz = sky*np.mean(group@(pressure[0]*z+pressure[1]*h))
    return dict(force=ir_pz,pressure=pressure,escape=power,J=J,B=B,
                temperatures=(B*FLUX/SB)**.25,irradiance=H)

def state(d,command,m,seed,az):
    op = trace(d,command,m,seed)
    operators = exchange(d,command,az)
    n=len(command)
    lo,z,h,_,_=geometry(d,n)
    sky=(1-lo)/2*FILL*d.occupancy
    group=np.array([d.aperture-d.vane,d.vane])
    extra=np.zeros(n)
    ret_z=0.
    # Reverse solar rays by optical reciprocity to transfer front radiosity landing
    # on the finite photosphere; reemit in its local source band.
    for _ in range(5):
        sol=illuminate(op,1+extra)
        ir=heat(d,command,sol,operators)
        if not d.actual:
            break
        j=ir['J'][:,0]
        new=sum(a*(op['coeff'][k,0].T@j[k]) for k,a in enumerate(group))*sky*Q**2
        ret_z=-sky*Q**2*sum(a*np.mean((op['coeff'][k,4]@np.ones(n))*j[k]) for k,a in enumerate(group))
        if abs(new-extra).max()<2e-13:
            break
        extra=new
    ir['escape']-=extra.mean()
    sol['ir_reaches_sun_L']=extra.mean()
    sol['solar_force']+=ret_z
    sol['sun_recoil']+=ret_z
    group = np.array([d.aperture-d.vane,d.vane])
    radial,lat = [group@(sol["rings"][:,i+1]+ir["pressure"][i]) for i in (0,1)]
    power = sol["direct"]+sol["escaped"]+ir["escape"]
    assert abs(power-1)<2e-11
    reaction=sol['sun_recoil']+sky*np.mean(radial*z+lat*h)
    closure=(sol['solar_force']+ir['force'])-reaction
    return dict(sol=sol,ir=ir,force_closure_L_c=closure,load=radial*LOAD,lat=lat,force=(sol['solar_force']+ir['force'])*L/C,
                energy_residual=power-1)

def trim(d,n=64,m=16,seed=1205,az=96,neutral=False):
    angle = np.zeros(n)
    for _ in range(12):
        s = state(d,angle,m,seed,az)
        if neutral or np.max(abs(s["lat"]))<1e-6:
            break
        angle = np.clip(angle-s['lat']/(2*reflectance(d,n)*d.vane*s['sol']['rings'][1,0]),
                        -np.deg2rad(P["vane_stop_deg"]),np.deg2rad(P["vane_stop_deg"]))
    return s,angle
