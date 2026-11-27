"""Time-dependent beam heating of a solar tube. SI; powers per unit base area."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from numba import njit
from scipy.constants import k, m_p, m_e, h, e, c, epsilon_0, physical_constants
from scipy.integrate import BDF, cumulative_trapezoid
from scipy.optimize import brentq
from scipy.special import lambertw
from scipy.sparse import csc_matrix
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
R, GM = 6.957e8, 1.3271244e20
KBM, CHI = k / m_p, 13.59844 * e / m_p
SAHA = (2 * np.pi * m_e * k / h**2)**1.5
LASER = c / 1.064e-6
SIGMA_T = physical_constants["Thomson cross section"][0]
NCRIT = 4*np.pi**2*m_e*epsilon_0/e**2
BIND = GM/R
# The neutral opacity is linear in n_H0 n_e. Reuse the project RH interpolation.
import importlib.util
_spec = importlib.util.spec_from_file_location("round_one_laser", ROOT.parent/"lift_laser/model.py")
_laser = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = _laser
_spec.loader.exec_module(_laser)
LOG_T = np.linspace(np.log(500.), np.log(1e8), 1024)
HMINUS = np.sum(_laser.hminus(np.exp(LOG_T), 1., 1., 1064.), axis=0)
LEDGER = ("absorbed", "reflected", "transmitted", "scattered", "radiated",
          "cond_down", "adv_base", "adv_outer", "elastic_work", "background")
# adv fluxes include the gravitational potential relative to the base.
jit = njit(cache=True)


@jit
def eos(rho, T):
    """Saha H in its ground state. Return p/rho, internal energy, x, Cv, de/dlnrho."""
    inv = rho / (m_p * SAHA * T**1.5) * np.exp(np.minimum(600., CHI / (KBM*T)))
    x = 2 / (1 + np.sqrt(1 + 4*inv))
    slope = x*(1-x)/(2-x)
    theta = (1+x)*KBM*T
    ion = 1.5*KBM*T + CHI
    cv = 1.5*KBM*(1+x) + ion*slope*(1.5 + CHI/(KBM*T))/T
    return theta, 1.5*theta + x*CHI, x, cv, -ion*slope


RTV_T = np.array([4.3,4.59,4.61,4.89,4.91,5.39,5.41,5.74,5.76,6.29,6.31,7.])
RTV_L = np.array([-21.85,-21.85,-31+2*4.61,-31+2*4.89,-21.2,-21.2,
                  -10.4-2*5.41,-10.4-2*5.74,-21.94,-21.94,-17.73-2*6.31/3,-17.73-14/3])


@jit
def loss(T):
    """RTV A1 in SI, smooth thick cutoff; continuous high-T free-free extension."""
    if T < 1e4:
        return 0.
    # Interpolate the RTV intervals in log space. Bridging narrow gaps removes
    # discontinuous local cooling equilibria from the stiff time integration.
    logt = np.log10(T)
    logr = np.interp(logt, RTV_T, RTV_L)
    if logt>7:
        logr += .5*(logt-7.)
    return 10**(logr-13)*min(1., ((T-1e4)/(10**4.3-1e4))**2)


@jit
def heatflux(tl, tr, nel, ner, distance, hot_side=False):
    # Harmonic saturation smoothly approaches the free-streaming cap.
    T = .5*(tl+tr)
    q = -1e-11*T**2.5*(tr-tl)/distance
    cap = min(nel*tl*np.sqrt(tl), ner*tr*np.sqrt(tr))*k*np.sqrt(k/m_e)
    if hot_side:
        # Face average of classical conductivity integrated exactly in T;
        # free-streaming carriers originate on the up-gradient side.
        q = -(2/7)*1e-11*(tr**3.5-tl**3.5)/distance
        nt = ner if tr>tl else nel
        hot = max(tl,tr)
        cap = nt*k*hot*np.sqrt(k*hot/m_e)
    return q / (1 + abs(q)/max(cap,1e-100))


@jit
def ray(rho, T, x, dx, nu, incident):
    """Inward power in expanding bundle; plane-normal two-pass specular RF turn."""
    n = len(T)
    ne = rho*x/m_p
    optical = nu > 1e13
    necrit = NCRIT*nu**2
    depth = np.zeros(n)
    frac = np.ones(n)
    heat = np.zeros(n)
    impulse = np.zeros(n)
    power = incident
    reflected = transmitted = scattered = 0.
    # Spread of turning densities across the ray bundle. Sweep frequencies denote
    # the upper band edge. This removes the grid-cell impulse of a monochromatic
    # caustic while preserving total power and zero penetration above ncrit.
    survival = 1.
    returned = np.zeros(n)
    elastic_force = np.zeros(n)
    for j in range(n-1, -1, -1):
        left = np.sqrt(ne[j]*ne[max(0,j-1)])/necrit
        right = np.sqrt(ne[j]*ne[min(n-1,j+1)])/necrit
        peak = max(left,right)
        f = min(1., max(0., (1.-peak)/.06))
        new_survival = min(survival, f*f*(3.-2.*f))
        path = 1.
        if right >= 1.:
            path = 0.
        elif not optical or left >= 1:
            span = 1. if left < 1 else (1-right)/(left-right)
            # Bounded group delay at a finite-bandwidth turning point.
            path = 2*span/(np.sqrt(max(.015,1-right))+np.sqrt(max(.015,1-left)))
        ff = .03692*(1. if optical else 10.)*ne[j]**2*(-np.expm1(-h*nu/(k*T[j])))/(np.sqrt(T[j])*nu**3)
        ext = ff
        if optical:
            ff += np.interp(np.log(T[j]), LOG_T, HMINUS)*ne[j]*(1-x[j])*rho[j]/m_p
            ext = ff + ne[j]*SIGMA_T
        depth[j] = ext*dx[j]*path
        frac[j] = ff/max(ext,1e-200)
        taken = power*(-np.expm1(-depth[j]))
        heat[j] = taken*frac[j]
        impulse[j] = -taken/c
        scattered += taken*(1-frac[j])
        elastic_force[j] -= taken*(1-frac[j])/c
        power -= taken
        returned[j] = power*(1-new_survival/survival)
        impulse[j] -= 2*returned[j]/c
        elastic_force[j] -= 2*returned[j]/c
        power -= returned[j]
        survival = new_survival
        if survival==0. or power==0.:
            break
    transmitted = power
    for j in range(n):
        reflected += returned[j]
        taken = reflected*(-np.expm1(-depth[j]))
        heat[j] += taken*frac[j]
        impulse[j] += taken/c
        elastic_force[j] += taken*(1-frac[j])/c
        scattered += taken*(1-frac[j])
        reflected -= taken
    return heat, impulse, reflected, transmitted, scattered, elastic_force


def fal_profile():
    rows = [s.split() for s in (ROOT.parent/"lift_laser/inputs/FALC_82.atmos").read_text().splitlines()
            if s.strip() and not s.strip().startswith("*")]
    a = np.array([s for s in rows if len(s)==5],float)
    pops = np.array([s for s in rows if len(s)==6],float)
    rho = pops.sum(axis=1)*1e6*m_p/.72
    depth = cumulative_trapezoid(1/rho, 10*10**a[:,0], initial=0.)
    base = np.where(a[:,1]==4900.)[0][0]
    return (depth[base]-depth[:base+1])[::-1], a[:base+1,1][::-1], rho[base]


def grid(n, expansion, parker=False, focus=None):
    # Keep comparable spacing ratios in the atmosphere and extended corona.
    z, temp, base = fal_profile()
    if parker:
        edges = np.geomspace(R,10*R,n+1)
    else:
        nlo = n//3
        edges = R+np.r_[np.linspace(0,z[-1],nlo+1),
                         z[-1]+np.geomspace(1.2e4,9*R-z[-1],n-nlo)]
    if focus is not None:
        # Replace a local interval on the reference grid; start at the inferred
        # interface and grow widths smoothly until they meet the unrefined mesh.
        center,spacing = focus
        center += R
        lo,hi = np.searchsorted(edges,[center-1.2e5,center+1.2e5])
        lo=max(0,lo-1)
        hi=min(len(edges)-1,hi)
        def wing(distance):
            widths=spacing*1.12**np.arange(180)
            points=np.r_[0.,np.cumsum(widths)]
            points=points[:max(2,np.searchsorted(points,distance)+1)]
            return points*distance/points[-1]
        left=center-wing(center-edges[lo])[::-1]
        right=center+wing(edges[hi]-center)
        edges=np.r_[edges[:lo],left,right[1:],edges[hi+1:]]
        n=len(edges)-1
    r = .5*(edges[1:]+edges[:-1])
    dx = np.diff(edges)
    def area(s):
        return (s/R)**2*(1+(expansion-1)*(-np.expm1(-(s-R)/(.25*R))))
    af = area(edges)
    vol = dx*(af[:-1]+4*area(r)+af[1:])/6
    pot = GM*(edges-R)/(R*edges)
    pc = GM*(r-R)/(R*r)
    if parker:
        T = np.full(n,1.8e6)
        base = 1e-13
        Tb = T[0]
    else:
        T = np.interp(r-R,z,temp)
        dz = np.maximum(r-R-z[-1],0.)
        T += 1.1e6*(-np.expm1(-dz/2e6))
        Tb = temp[0]
    if parker:
        v = parker_velocity(r,T[0])
        vb = parker_velocity(R,T[0])
        rho = base*vb/(v*area(r))
    else:
        v = np.zeros(n)
        pface = base*eos(base,Tb)[0]
        rho = np.empty(n)
        for i in range(n):
            def mismatch(lrho):
                dens = np.exp(lrho)
                th = eos(dens,T[i])[0]
                return lrho + np.log(th/pface)+(pc[i]-pot[i])/th
            rho[i] = np.exp(brentq(mismatch,-140,0))
            pface = rho[i]*eos(rho[i],T[i])[0]*np.exp(-(pot[i+1]-pc[i])/eos(rho[i],T[i])[0])
    g = (dx,af,vol,pot,pc,base,Tb)
    return g, np.vstack((np.log(rho),v/1e5,np.log(T))).T.flatten()


def parker_velocity(r, T):
    a = np.sqrt(2*KBM*T)
    y = np.asarray(r)/(GM/(2*a*a))
    return a*np.sqrt(-lambertw(-np.exp(3-4/y)/y**4, np.where(y<1,0,-1)).real)


@jit
def riemann(dl,ul,pl,el,dr,ur,pr,er):
    """HLLC with conservative contact jump and bounding frozen sound speeds."""
    sl = min(ul-np.sqrt(5/3*pl/dl), ur-np.sqrt(5/3*pr/dr))
    sr = max(ul+np.sqrt(5/3*pl/dl), ur+np.sqrt(5/3*pr/dr))
    wl, wr = dl*(sl-ul), dr*(sr-ur)
    sm = (pr-pl + wl*ul-wr*ur)/(wl-wr)
    if sm >= 0:
        d,u,p,en,s = dl,ul,pl,el,sl
    else:
        d,u,p,en,s = dr,ur,pr,er,sr
    E = en + .5*u*u
    mass, mom, energy = d*u, d*u*u+p, u*(d*E+p)
    if sl < 0 < sr:
        ds = d*(s-u)/(s-sm)
        pstar = p+d*(s-u)*(sm-u)
        mass = ds*sm
        mom = mass*sm+pstar
        energy = sm*(ds*(E+(sm-u)*(sm+p/(d*(s-u))))+pstar)
    return mass, mom, energy


@jit
def terms(y, g, nu, beam, mode):
    # 0 production, 1 adiabatic, 2 isothermal, 3 hot-side saturation sensitivity.
    active = mode==0 or mode==3
    dx,af,vol,pot,pc,base,Tb = g
    n = len(dx)
    rho = np.exp(np.minimum(5.,np.maximum(-180.,y[:3*n:3])))
    u = y[1:3*n:3]*1e5
    T = np.exp(np.minimum(27.,np.maximum(4.,y[2:3*n:3])))
    th,ei,x,cv,erho = eos(rho,T)
    ne = rho*x/m_p
    # Hydrostatic extrapolation inside each cell, p/rho frozen across half-cell.
    dl = rho*np.exp(np.minimum(3.,(pc-pot[:-1])/th))
    dr = rho*np.exp(np.maximum(-3.,(pc-pot[1:])/th))
    heat,force,refl,trans,scatter,elastic_force = ray(rho,T,x,dx,nu,beam)
    elastic = elastic_force*u
    ff = np.zeros((n+1,3))
    q = np.zeros(n+1)
    for j in range(n+1):
        i = max(0,j-1)
        b = min(j,n-1)
        left,right = dr[i],dl[b]
        tl,tr = th[i],th[b]
        el,er = ei[i],ei[b]
        vl,vr = u[i],u[b]
        if j==0:
            left,tl,el = base,eos(base,Tb)[0],eos(base,Tb)[1]
            # Reservoir fixes face pressure and entropy; velocity extrapolates.
        if j==n:
            right,tr,er = left,tl,el
        mass,mom,energy = riemann(left,vl,left*tl,el,right,vr,right*tr,er)
        ff[j,0] = af[j]*mass
        ff[j,1] = af[j]*mom
        ff[j,2] = af[j]*(energy+pot[j]*mass)
        if active and j<n:
            tleft = Tb if j==0 else T[i]
            nleft = base*eos(base,Tb)[2]/m_p if j==0 else ne[i]
            dist = dx[b]/2 if j==0 else (dx[i]+dx[b])/2
            q[j] = af[j]*heatflux(tleft,T[b],nleft,ne[b],dist,mode==3)
    dy = np.zeros_like(y)
    radtotal = 0.
    # Assumed quiet open-tube heating, fixed in space and identical in the control.
    zface = R*pot/(BIND-pot)
    bg = 1000.*(np.exp(-zface[:-1]/R)-np.exp(-zface[1:]/R)) if active else np.zeros(n)
    for j in range(n):
        rad = ne[j]*rho[j]/m_p*loss(T[j])*vol[j] if active else 0.
        radtotal += rad
        md = (ff[j,0]-ff[j+1,0])/vol[j]
        pd = (ff[j,1]-ff[j+1,1]+th[j]*(af[j+1]*dr[j]-af[j]*dl[j])+force[j])/vol[j]
        ed = (ff[j,2]-ff[j+1,2]+q[j]-q[j+1]+heat[j]+elastic[j]+bg[j]-rad)/vol[j]
        dy[3*j] = md/rho[j]
        dy[3*j+1] = (pd-u[j]*md)/(rho[j]*1e5)
        if mode!=2:
            dy[3*j+2] = (ed-u[j]*pd-(ei[j]-.5*u[j]**2+pc[j]+erho[j])*md)/(rho[j]*cv[j]*T[j])
    ledger = np.array([np.sum(heat),refl,trans,scatter,radtotal,-q[0],ff[0,2],ff[-1,2],np.sum(elastic),np.sum(bg)])
    return dy, ledger, ff[:,0], heat


def energy(y,g):
    dx,af,vol,pot,pc,base,Tb = g
    rho,u,T = np.exp(y[::3]),1e5*y[1::3],np.exp(y[2::3])
    return vol*rho*(eos(rho,T)[1]+.5*u*u+pc)


@jit
def unpack(w, scale):
    n = len(scale)
    z = np.zeros(3*n)
    for j in range(n):
        # Continuation only for trial Newton iterates. Accepted states checked below.
        d = max(1e-12,w[3*j])
        rho = d*scale[j]
        u = min(300.,max(-300.,w[3*j+1]/d))
        target = max(1e6, (w[3*j+2]/d-.5*u*u)*1e10)
        low = max(50.,(target-CHI)/(3*KBM))
        high = max(low*1.00001,target/(1.5*KBM))
        temp = .5*(low+high)
        for it in range(64):
            th,ei,x,cv,er = eos(rho,temp)
            diff = ei-target
            if abs(diff) < 1e-12*target:
                break
            if diff>0:
                high=temp
            else:
                low=temp
            trial=temp-diff/cv
            temp=trial if low<trial<high and it%4!=3 else .5*(low+high)
        z[3*j] = np.log(rho)
        z[3*j+1] = u
        z[3*j+2] = np.log(temp)
    return z


@jit
def conserved_rhs(w,g,nu,flux,mode,scale,norm):
    n = len(scale)
    z = unpack(w,scale)
    dy,values,_,_ = terms(z,g,nu,flux,mode)
    out = np.empty_like(w)
    for j in range(n):
        d = np.exp(z[3*j])/scale[j]
        u = z[3*j+1]
        T = np.exp(z[3*j+2])
        theta,ei,x,cv,erho = eos(d*scale[j],T)
        md,ud,td = dy[3*j],dy[3*j+1],dy[3*j+2]
        out[3*j] = d*md
        out[3*j+1] = d*(ud+u*md)
        out[3*j+2] = d*((cv*T*td+(ei+erho)*md)/1e10+u*ud+.5*u*u*md)
    out[3*n:] = values/norm
    return out


@jit
def jacobian(w,g,nu,flux,mode,scale,norm):
    # Physically scaled differences also resolve the derivative at zero velocity.
    # Cumulative work is passive, so its columns are exactly zero.
    n = len(scale)
    out = np.zeros((len(w),len(w)))
    delta = w.copy()
    f0 = conserved_rhs(w,g,nu,flux,mode,scale,norm)
    for i in range(3*n):
        j = 3*(i//3)
        step = 2e-7*max(abs(w[i]), .01*abs(w[j]),1e-12)
        delta[i] += step
        out[:,i] = (conserved_rhs(delta,g,nu,flux,mode,scale,norm)-f0)/step
        delta[i] = w[i]
    return out


def run(n=72, expansion=1., ghz=.914, flux=1e5, end=1e5, mode=0,
        tol=2e-5, wall=180., sample=False, ramp=0., initial=None, focus=None):
    import time
    base_n = n
    g, y0 = grid(n,expansion,mode==2,focus)
    n = len(g[0])
    if initial is not None:
        y0 = np.asarray(initial).copy()
    nu = LASER if ghz==0 else ghz*1e9
    dx,af,vol,pot,pc,base,Tb = g
    initial_energy = energy(y0,g)
    norm = max(flux,1e3)*max(end,1.)
    m = len(y0)
    scale = np.exp(y0[::3])
    v = y0[1::3]
    temp = np.exp(y0[2::3])
    w0 = np.column_stack((np.ones(n),v,eos(scale,temp)[1]/1e10+.5*v*v)).flatten()
    def power(t):
        f = min(1.,t/ramp) if ramp else 1.
        return flux*f*f*(3-2*f)
    def rhs(t,w):
        return conserved_rhs(w,g,nu,power(t),mode,scale,norm)
    z0 = np.r_[w0,np.zeros(len(LEDGER))]
    rhs(0,z0)
    snapshots = []
    checkpoints = iter(np.geomspace(max(1e-12,end*1e-10),end,180))
    next_check = next(checkpoints)
    clock = time.monotonic()
    # Finite-difference Jacobian is dense because ray transfer couples distant cells.
    def jac(t,w):
        matrix = jacobian(w,g,nu,power(t),mode,scale,norm)
        return csc_matrix(matrix) if n>=96 else matrix
    with threadpool_limits(limits=1):
        solver = BDF(rhs,0.,z0,end,rtol=tol,
                     jac=jac,atol=np.r_[np.tile([tol*1e-4,tol*1e-5,tol*1e-6],n),
                                                       np.full(len(LEDGER),max(tol*.0001,1e-13))])
        reason = "end"
        steps = 0
        while solver.status=="running":
            msg = solver.step()
            steps += 1
            if solver.status=="failed":
                reason = str(msg)
                break
            z = unpack(solver.y,scale)
            if np.max(z[2::3]) > np.log(3e8) or np.max(abs(z[1::3]))>100:
                reason = "nonrelativistic closure limit"
                break
            if np.min(z[2::3]) < np.log(100.) or np.min(z[::3]) < -160:
                reason = "cold/vacuum closure limit"
                break
            if time.monotonic()-clock > wall:
                reason = "wall limit"
                break
            if solver.t>=next_check:
                interpolant = solver.dense_output()
                while next_check<=solver.t:
                    zz = unpack(interpolant(next_check),scale)
                    _,_,md,_ = terms(zz,g,nu,power(next_check),mode)
                    snapshots.append([next_check, md[-1], zz[-2]*1e5])
                    next_check = next(checkpoints,np.inf)
    z,t = unpack(solver.y,scale),solver.t
    dydt,ld,md,heat = terms(z,g,nu,power(t),mode)
    mean = solver.y[m:]*norm/max(t,1e-50)
    storage = np.sum(energy(z,g)-initial_energy)/max(t,1e-50)
    source = lambda a: a[0]+a[8]+a[9]-a[4]-a[5]+a[6]-a[7]
    balance = storage-source(mean)
    v,T,rho = z[-2]*1e5,np.exp(z[-1]),np.exp(z[-3])
    thermal = eos(rho,T)[0]
    ballistic = np.sqrt(max(0.,v*v-2*GM/(10*R)))
    adiabatic = np.sqrt(max(0.,v*v+5*thermal-2*GM/(10*R)))
    residence = np.sum(dx/np.maximum(1.,1e5*z[1::3]))
    sound_time = np.sum(dx/(np.abs(1e5*z[1::3])+np.sqrt(5/3*eos(np.exp(z[::3]),np.exp(z[2::3]))[0])))
    recent = [s for s in snapshots if s[0] >= .4*t]
    temporal = max([abs(s[1]-md[-1]) for s in recent]+[0.])/max(abs(md[-1]),1e-30)
    uniform = np.max(abs(md-md[-1]))/max(abs(md[-1]),1e-30)
    tv = max([abs(s[2]-v) for s in recent]+[0.])/max(abs(v),1.)
    closure = abs(balance)/max(abs(flux),max(abs(mean)),1.)
    result = dict(n=n, base_n=base_n, focus=focus, mode=mode, expansion=expansion, GHz=ghz, incident=flux, ramp_s=ramp, incident_final=power(t), t=t, stop=reason, steps=steps,
                  outer_mass=md[-1], base_mass=md[0], outer_v=v, outer_T=T,
                  ballistic_vinf=ballistic, adiabatic_vinf=adiabatic, mass_spread=uniform,
                  recent_speed_change=tv,recent_mass_change=temporal, flow_time=residence, signal_time=sound_time,
                  outer_mach=v/np.sqrt(5/3*thermal), max_T=np.max(np.exp(z[2::3])),
                  ledger_mean=dict(zip(LEDGER,mean)), ledger_final=dict(zip(LEDGER,ld)),
                  storage_mean=storage, ledger_error=closure, elapsed=time.monotonic()-clock,
                  min_T=np.min(np.exp(z[2::3])), thermal_scale_underresolved=bool(np.any((pc-pot[:-1])/eos(np.exp(z[::3]),np.exp(z[2::3]))[0]>3.)),
                  final_storage=source(ld), temporal_samples=recent,
                  peak_deposition_height=(np.cumsum(dx)-dx/2)[np.argmax(heat/dx)] if flux else None)
    if sample:
        return result,z,y0,g,md,heat
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name, default in [('n',72),('expansion',1.),('ghz',.914),('flux',1e5),('end',1e5),('wall',180.)]:
        parser.add_argument('--'+name,type=type(default),default=default)
    parser.add_argument('--output',type=Path)
    args = vars(parser.parse_args())
    path = args.pop('output')
    report = json.dumps(run(**args), indent=2)
    if path:
        path.write_text(report+'\n')
    else:
        print(report)
