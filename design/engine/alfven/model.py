"""Steady open-tube wind. SI units, radius in solar radii where noted.

Inner closure follows Chandran (2021), arXiv:2101.04156, sections 3.2–3.7.
Flux input is the full outward wave energy including pressure advection.
"""
from dataclasses import dataclass, replace
from pathlib import Path
import json
import math
from typing import NamedTuple

import numpy as np
from scipy.constants import Boltzmann as KB, proton_mass as MP, mu_0 as MU, au as AU
from scipy.optimize import brentq, least_squares
from scipy.special import roots_legendre

ROOT = Path(__file__).resolve().parent
R = 6.957e8
GM = 1.3271244e20
M = 1.98847e30
BIND = GM / R
RB = 1.005
CR = 1.549e-32  # Eq 3.52 converted from erg cm^3/s K^0.5
KAPPA = (1.84e-5 / 18.1) * 1e-5  # Eq 3.69 in W/m/K^3.5
I1 = math.sqrt(KAPPA * CR * MP / (4 * KB**3))
H = 2.5  # monatomic enthalpy / isothermal sound speed squared


class InnerState(NamedTuple):
    temperature: float
    yb: float
    yc: float
    cs2: float
    rho: float
    va: float
    ub: float
    mass_flux: float
    dv2: float
    uc: float
    rc: float
    conduction: float


@dataclass(frozen=True)
class Tube:
    expansion: float = 18.
    sigma: float = .15
    outer_field_T: float = 2.2e-9   # normalized to 1 AU
    length_R: float = .3
    expansion_end_R: float = 1.8
    coronal_radiation: bool = True
    quadrature: int = 36

    @property
    def field(self):
        return self.outer_field_T * self.expansion * (AU / (RB * R))**2

    def area(self, r):
        """Expansion completed below the wind critical point, smooth at both ends."""
        s = np.clip((r - RB) / (self.expansion_end_R - RB), 0, 1)
        f = 1 + (self.expansion - 1) * s**2 * (3 - 2*s)
        return (r / RB)**2 * f


def tr_flux(rho, cs, u):
    """Conduction into isobaric TR, eqs 3.75–3.83. Returns positive downward."""
    scale = I1 * rho * cs**3
    t = H*u/(I1*cs)
    if t < 1e-4:
        return scale*(1 + 2*t/3)
    a = 2*t*t
    w = brentq(lambda w: w - np.log1p(w) - a, 0., 2*(1+a))
    return scale*w/(2*t)


def heating_fraction(yb, y, sigma):
    """Integral of Q A dr / [rho dv^2 (vA + u)]_b A_b down to density y."""
    # 3.22, 3.40: dH / Fprop_b = -sigma (1+yb)^(1-sigma)/yb
    #                              * y (1+y)^(sigma-2) dy.
    def primitive(t):
        return t**sigma + sigma*t**(sigma-1)/(1-sigma)
    return (1+yb)**(1-sigma)/yb * (primitive(1+yb) - primitive(1+y))


def waves(y, yb, dv2, sigma):
    return dv2 * (y/yb) * ((1+yb)/(1+y))**(2-sigma)


def pressure_derivative(y, yb, dv2, sigma):
    """d(wave pressure)/d(rho) on the inner barotropic closure."""
    return waves(y, yb, dv2, sigma) * (3+(1+sigma)*y)/(4*(1+y))


def wave_potential(y, yb, dv2, sigma):
    t = 1 + y
    factor = -dv2*(1+yb)**(2-sigma)/(2*yb)
    return factor * ((1+sigma)/(1-sigma)*t**(sigma-1) + t**(sigma-2))


def sonic_solution(flux, tube, rad):
    """Solve internal energy, critical regularity and equal Bernoulli constants."""
    def state(logs):
        temp, yb, yc = np.exp(logs)
        cs2 = 2*KB*temp/MP
        # Q_b=R_b, using only the vA transport term in Q_b (eq 3.39).
        n = np.sqrt(flux/(1+1.5/yb) / (tube.length_R*R) * np.sqrt(temp)/CR)
        rho = n * MP
        va = tube.field / np.sqrt(MU*rho)
        ub = va/yb
        j = rho*ub
        dv2 = flux/(rho*(va+1.5*ub))
        uc = np.sqrt(cs2+pressure_derivative(yc, yb, dv2, tube.sigma))
        rc = BIND/(2*uc**2)
        q = tr_flux(rho, np.sqrt(cs2), ub)
        return InnerState(temp,yb,yc,cs2,rho,va,ub,j,dv2,uc,rc,q)

    def residual(logs):
        _,yb,yc,c2,_,_,ub,j,d,uc,rc,q = state(logs)
        heat = heating_fraction(yb, 1., tube.sigma)*j*d*(1+yb)
        # A=expansion*(rc/rb)^2 on the outer radial branch.
        mass = np.log(uc/ub * (yc/yb)**2 * tube.expansion * (rc/RB)**2)
        pot = wave_potential(yc,yb,d,tube.sigma)-wave_potential(yb,yb,d,tube.sigma)
        bern = (uc**2-ub**2)/2 + 2*c2*np.log(yc/yb)+BIND*(1/RB-1/rc)+pot
        return [(heat-q-rad-2*j*c2*np.log(yb))/flux, mass, bern/BIND]

    sol = least_squares(residual, np.log([1e6, 1000., 5.]),
                        bounds=(np.log([2e4, 2, .1]), np.log([5e7, 1e8, 1e5])),
                        xtol=2e-13, gtol=2e-13, ftol=2e-13)
    if max(abs(np.array(residual(sol.x)))) > 2e-8:
        raise ValueError("No converged transcritical solution")
    s = state(sol.x)
    if not (s.yb>s.yc>1 and s.rc>tube.expansion_end_R and s.ub<np.sqrt(s.cs2)):
        raise ValueError("Outside sub-Alfvenic critical-point closure")
    return s


def bisect_array(fn, low, high, steps=48):
    """Vector bisection, residual increasing through zero."""
    low, high = np.broadcast_arrays(low, high)
    if np.any(fn(low)>1e-8) or np.any(fn(high)<-1e-8):
        raise ValueError("Wind branch absent in specified tube geometry")
    for _ in range(steps):
        mid = .5*(low+high)
        positive = fn(mid)>0
        low, high = np.where(positive,low,mid), np.where(positive,mid,high)
    return .5*(low+high)


def inner_profile(r, s, tube):
    """Solve full barotropic Bernoulli equation on the accelerating branch."""
    _,yb,_,c2,_,_,ub,_,d,_,rc,_ = s
    a = tube.area(r)
    def u(y):
        return ub*(yb/y)**2 / a
    def bern(logy):
        y = np.exp(logy)
        return ((u(y)**2-ub**2)/2+2*c2*np.log(y/yb)+BIND*(1/RB-1/r)
                +wave_potential(y,yb,d,tube.sigma)-wave_potential(yb,yb,d,tube.sigma))/BIND

    lo = np.full_like(r,-6.)
    hi = np.full_like(r,np.log(yb)+2)
    mid = bisect_array(lambda ly: (c2+pressure_derivative(np.exp(ly),yb,d,tube.sigma)
                                   -u(np.exp(ly))**2)/BIND, lo,hi)
    inside = r<rc
    ly = bisect_array(lambda ly: np.where(inside,1.,-1.)*bern(ly),
                      np.where(inside,mid,lo),np.where(inside,hi,mid))
    y = np.exp(ly)
    return y,u(y)


def alfven_radius(s, tube):
    _,yb,_,c2,_,_,ub,_,d,_,rc,_ = s
    def residual(r):
        u = ub*yb**2 / tube.area(r)
        return ((u**2-ub**2)/2 - 2*c2*np.log(yb)+BIND*(1/RB-1/r)
                + wave_potential(1,yb,d,tube.sigma)-wave_potential(yb,yb,d,tube.sigma))
    moment = ub*yb**2*RB**2 / tube.expansion
    minimum = (2*moment**2/BIND)**(1/3)
    return brentq(residual, rc, minimum)


def radiative_integral(s, tube, nodes, weights):
    ra = alfven_radius(s,tube)
    # Quadrature in log r for resolution of the dense low corona.
    edges = [RB,tube.expansion_end_R,s.rc,ra]
    total = 0.
    for left,right in zip(edges,edges[1:]):
        half = np.log(right/left)/2
        r = left*np.exp((nodes+1)*half)
        y,_ = inner_profile(r,s,tube)
        n = s.rho/MP*(y/s.yb)**2
        total += half*R*np.dot(weights, r*tube.area(r)*n**2*CR/np.sqrt(s.temperature))
    return total


def wind(flux, tube=Tube()):
    if flux<=0 or not 0<=tube.sigma<1 or tube.expansion<1 or tube.expansion_end_R<=RB:
        raise ValueError("Invalid forcing or tube")
    nodes,weights = roots_legendre(tube.quadrature)
    def imbalance(rad):
        s = sonic_solution(flux,tube,rad)
        return radiative_integral(s,tube,nodes,weights)-rad
    rad = 0.
    if tube.coronal_radiation:
        # Follow the low-loss physical branch. Avoid extrapolating the wind
        # solution to an arbitrary trial where almost all input is radiated.
        rad0 = imbalance(0.)
        high = rad0
        while imbalance(high)>0:
            high *= 1.3
        rad = brentq(imbalance,0.,high,xtol=2e-11)
    s = sonic_solution(flux,tube,rad)
    temp,yb,yc,c2,rho,va,ub,j,d,uc,rc,q = s
    ra = alfven_radius(s,tube)
    h = H*c2
    tr_rad = q-j*h
    vinf = np.sqrt(ub**2+2*(h-BIND/RB+(flux-q-rad)/j))
    if not np.isfinite(vinf) or tr_rad<0:
        raise ValueError("No escaping positive-loss wind")
    heat = heating_fraction(yb,1,tube.sigma)*j*d*(1+yb)
    # Gradient of ln rho from eq 3.86, area derivative 2/r at rb.
    slope = (2*ub**2/RB-BIND/RB**2)/(c2+pressure_derivative(yb,yb,d,tube.sigma)-ub**2)/R
    lperp = 1e6  # illustrative perpendicular correlation length, metres
    zminus = -tube.sigma*(va+ub)*lperp*.5*slope*yb/(1+yb)
    ratio = zminus/(2*np.sqrt(d))
    return dict(flux=flux,T_K=temp,yb=yb,yc=yc,rho=rho,ub=ub,va=va,dv2=d,
                j=j,vinf=vinf,rc_R=rc,uc=uc,ra_R=ra,cond=q,rad_tr=tr_rad,
                rad_corona=rad,heat_inner=heat,heat_subsonic=heating_fraction(yb,yc,tube.sigma)*j*d*(1+yb),
                action_survival=((1+1)/(1+yb))**tube.sigma,
                reflected_flux_ratio_at_base=ratio**2*(va-ub)/(va+ub),
                imbalance_amplitude_ratio=ratio,
                work=j*(BIND+vinf**2/2),momentum=j*vinf,
                j_1AU=j/(tube.expansion*(AU/(RB*R))**2),
                rms_dB_over_B=np.sqrt(d)/va),s


def difference(on, off):
    df = on['flux']-off['flux']
    return dict(extra_flux=df,delta_j=on['j']-off['j'],delta_momentum=on['momentum']-off['momentum'],
                eta_wave=(on['work']-off['work'])/df if df else None,
                push_per_W=(on['momentum']-off['momentum'])/df if df else None)


def outer_state(r, w, tube):
    """Appendix A5–A13, continuation to r >= rA. Conserve full luminosity."""
    from scipy.special import hyp2f1
    ra = w['ra_R']
    ua = w['ub'] * w['yb']**2 / tube.area(ra)
    da = waves(1., w['yb'], w['dv2'], tube.sigma)
    ca2 = 2*KB*w['T_K']/MP
    def primitive(y):
        return 1.5*y**(2/3)*hyp2f1(1.,2/3,5/3,-y)
    def state(u):
        y = np.sqrt(ua/u)*ra/r
        c2 = y**(4/3)*(ca2+(8/3)*da*(primitive(1.)-primitive(y)))
        d = 4*da*y**2/(1+y)**2
        return y,c2,d
    def energy(u):
        y,c2,d = state(u)
        return u**2/2+H*c2-BIND/r+d*(1.5+y)-w['vinf']**2/2
    # y=1 at the lower endpoint. A second, slow branch can be present.
    if abs(r/ra-1)<1e-12:
        return ua,1.,ca2,da
    grid = np.geomspace(ua*(ra/r)**2, 2*max(w['vinf'],ua), 180)
    residuals = energy(grid)
    idx = np.flatnonzero((residuals[:-1]<=0)&(residuals[1:]>0))
    if not len(idx):
        raise ValueError("No super-Alfvenic wind branch")
    i = idx[-1]
    u = brentq(energy,grid[i],grid[i+1])
    return u,*state(u)


def diagnostics(w, s, tube):
    from scipy.integrate import quad
    temp,yb,_,c2,rho,_,ub,j,d,*_ = s
    inv_grad = lambda x: KAPPA*(x*temp)**2.5*temp/tr_flux(rho/x,np.sqrt(c2*x),ub*x)
    width = quad(inv_grad, 1e4/temp, 1)[0]
    ra = w['ra_R']
    da = waves(1.,yb,d,tube.sigma)
    # Integral of rho dv^2 z-/L over the super-Alfvenic domain, A4.
    total_heat = w['heat_inner']+4*j*da*(1-np.log(2))
    y,u = inner_profile(np.array([1.44]),s,tube)
    survival = j*waves(y[0],yb,d,tube.sigma)*(1.5+y[0])/w['flux']
    ua = ub*yb**2/tube.area(ra)
    l_ra = j*(ua**2/2+H*c2-BIND/ra+2.5*da)
    v_au,*_ = outer_state(AU/R,w,tube)
    # Reconstruct the heat flux required by the local energy equation. How
    # much would T have to rise if classical conduction alone carried it?
    from scipy.integrate import cumulative_trapezoid
    r_inner = np.linspace(RB,1.05,250)
    yi,_ = inner_profile(r_inner,s,tube)
    area = tube.area(r_inner)
    radiation = (rho/MP*(yi/yb)**2)**2*CR/np.sqrt(temp)
    lost = cumulative_trapezoid(radiation*area*R, r_inner, initial=0.)
    if not tube.coronal_radiation:
        lost *= 0.
    heated = heating_fraction(yb,yi,tube.sigma)*j*d*(1+yb)
    q_out = (heated-lost-2*j*c2*np.log(yb/yi)-w['cond'])/area
    rise = -3.5*np.trapezoid(q_out*R,r_inner)/(KAPPA*temp**3.5)
    required_T_ratio = (1+rise)**(2/7)
    return dict(tr_width_above_10k_m=width,heat_total=total_heat,
                wave_pressure_work=w['flux']-total_heat, wave_power_fraction_1p44R=survival,
                T_ratio_required_at_1p05R=required_T_ratio, v_1AU=v_au,energy_mismatch_at_ra=l_ra-j*w['vinf']**2/2)


def radial_profile(w,s,tube):
    ri = np.unique(np.r_[np.geomspace(RB,w['ra_R'],140),w['rc_R']])
    y,u = inner_profile(ri,s,tube)
    outer = np.geomspace(w['ra_R'],AU/R,100)[1:]
    uo,yo,c2o,do = np.array([outer_state(r,w,tube) for r in outer]).T
    y = np.r_[y,yo]
    u = np.r_[u,uo]
    r = np.r_[ri,outer]
    temp = np.r_[np.full_like(ri,w['T_K']), c2o*MP/(2*KB)]
    dv = np.sqrt(np.r_[waves(y[:len(ri)],w['yb'],w['dv2'],tube.sigma),do])
    return np.column_stack((r,tube.area(r),w['rho']*(y/w['yb'])**2,u,y*u,temp,dv))


def illuminated_area(fraction, flux_Wb, tube, angle_deg=180.):
    """Non-overlapping open-tube area ceilings at the coronal base."""
    sphere = 4*np.pi*(RB*R)**2
    cone_fraction = np.sin(np.deg2rad(angle_deg)/2)**2
    return min(fraction*sphere, flux_Wb/tube.field, sphere*cone_fraction/tube.expansion)


def polar_projection(area,tube):
    """Uniform centered polar patch, mapped into a cone at large radius."""
    frac = area*tube.expansion/(4*np.pi*(RB*R)**2)
    return 1-frac, np.rad2deg(2*np.arcsin(np.sqrt(frac)))


def matching(z):
    return 4*z/(1+z)**2


def launcher(w, area, incident_flux, coupling):
    from scipy.constants import c, epsilon_0, electron_mass, elementary_charge, sigma
    freq, radius = .01, 1e5
    # Equivalent RMS transverse, one traveling AW. Small-u field limit.
    db = np.sqrt(MU*coupling*incident_flux/w['va'])
    amp_turn_peak = np.sqrt(2)*2*radius*db/MU
    count = area/(np.pi*radius**2)
    tape_one = 2*np.pi*radius*amp_turn_peak/55*.004*95e-6*8500
    incident = incident_flux*area
    hot_waste = incident*(1-.5*.8*matching(.1))  # assume mismatched power is dumped
    solar_flux = 3.828e26/(4*np.pi*(RB*R)**2)
    return dict(frequency_Hz=freq,radius_m=radius,tiles_equivalent=count,
                delta_B_rms_T=db,peak_amp_turns_per_tile=amp_turn_peak,
                bare_tape_kg_per_tile=tape_one,bare_tape_total_kg=count*tape_one,
                thermal_case_incident_W=incident,thermal_case_bus_W=.5*incident,
                thermal_case_hot_waste_W=hot_waste,
                thermal_case_radiator_m2=hot_waste/(.9*sigma*600**4),
                mechanical_impedance=w['rho']*w['va'],wave_impedance_ohm=MU*w['va'],
                parallel_wavelength_m=w['va']/freq,
                plasma_frequency_Hz=np.sqrt(w['rho']/MP*elementary_charge**2/(epsilon_0*electron_mass))/(2*np.pi),
                tile_transit_s=2*radius/np.sqrt(BIND/RB),
                solar_flux_W_m2=solar_flux,passive_leakage_fraction_77K=.9*sigma*77**4/solar_flux,
                shield_equilibrium_K=(.01*solar_flux/(2*.9*sigma))**.25,
                stress_only_ceiling_at_1kW=4*incident_flux/(c**2*w['rho']*w['va']),
                coil_field_ratio_from_1p1R=(1+((1.1-RB)*R/radius)**2)**-1.5)


def plot_response(out, sweep):
    import os
    from tempfile import TemporaryDirectory
    with TemporaryDirectory(dir=out) as cache:
        os.environ.setdefault("MPLCONFIGDIR", cache)
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.ticker import NullFormatter, ScalarFormatter
        fig, axes = plt.subplots(2,2,figsize=(10.2,7.3),layout='constrained')
        natural, driven = sweep[0], sweep[4]
        colors = ['#255d76','#ba532d']
        for row,label,color in zip([natural,driven],['Control','+1 kW/m²'],colors):
            r,_,_,u,va,_,_ = np.loadtxt(out/f"profile_extra_{int(row['extra_flux'])}.csv",
                                         delimiter=',',skiprows=1).T
            axes[0,0].plot(r,u/1000,label=label,color=color)
            axes[0,0].scatter(row['rc_R'],row['uc']/1e3,color=color,s=26)
            k=np.argmin(abs(r-row['ra_R']))
            axes[0,0].scatter(r[k],va[k]/1e3,color=color,s=26,marker='s')
        a=axes[0,0]
        a.set(xscale='log',xlabel='Radius (solar radii)',ylabel='Wind speed (km/s)',
              title='Circles mark sonic points, squares Alfvén points')
        a.legend(frameon=False)
        f=np.array([w['flux']/1000 for w in sweep])
        for ax,key,scale,ylabel in [(axes[0,1],'j',1e9,'Basal mass flux (10⁻⁹ kg/m²/s)'),
                                    (axes[1,0],'vinf',.001,'Terminal speed (km/s)')]:
            ax.plot(f,[w[key]*scale for w in sweep],'.-',color=colors[0])
            ax.set(xscale='log',xlabel='Total basal wave flux (kW/m²)',ylabel=ylabel)
            ax.set_xticks([2,3,6,10,20])
            ax.xaxis.set_major_formatter(ScalarFormatter())
            ax.xaxis.set_minor_formatter(NullFormatter())
        a=axes[1,1]
        bottom=np.zeros(2)
        for label,values,color in [
                ('Escaping mass',[(w['work']-w['j']*(BIND*(1-1/RB)+w['ub']**2/2))/w['flux']
                                  for w in [natural,driven]],colors[0]),
                ('Coronal radiation',[w['rad_corona']/w['flux'] for w in [natural,driven]],colors[1]),
                ('TR radiation',[w['rad_tr']/w['flux'] for w in [natural,driven]],'#d8ad6c')]:
            a.bar(['Control','+1 kW/m²'],values,bottom=bottom,label=label,color=color,width=.50)
            bottom+=values
        a.set(ylabel='Fraction of basal wave power',ylim=(0,1.02))
        a.legend(frameon=True,fontsize=8,loc='center right',facecolor='white',
                 bbox_to_anchor=(1.02,.3),labelcolor='black',framealpha=.95)
        for ax in axes.flat:
            ax.spines[['right','top']].set_visible(False)
        fig.savefig(out/'wind_response.png',dpi=155)
        plt.close(fig)


def compute():
    from dataclasses import asdict
    import csv
    out = ROOT/'out'
    out.mkdir(exist_ok=True)
    interface = json.loads((out/'interface_snapshot.json').read_text())
    service = interface['installed_relay_field_capacity']
    power = service['coronal_RF_W']
    tube = Tube()
    control,s = wind(2000.,tube)
    control.update(diagnostics(control,s,tube))
    sweep = []
    for extra in [0,20,100,500,1000,2000,4000,8000,18000]:
        w,state = wind(2000.+extra,tube)
        w.update(diagnostics(w,state,tube))
        sweep.append(w | difference(w,control))
        if extra in [0,1000]:
            profile = radial_profile(w,state,tube)
            np.savetxt(out/f'profile_extra_{extra}.csv',profile,delimiter=',',comments='',
                       header='r_Rsun,A_over_Ab,rho_kg_m3,u_m_s,vA_m_s,T_K,dv_rms_m_s')
    sensitivities = []
    for name,t in [('lower reflection',replace(tube,sigma=.12)),('higher reflection',replace(tube,sigma=.20)),
                   ('expansion 10',replace(tube,expansion=10)),('expansion 30',replace(tube,expansion=30)),
                   ('omit coronal radiation',replace(tube,coronal_radiation=False))]:
        off,so = wind(2000,t)
        on,sn = wind(3000,t)
        sensitivities.append(dict(case=name,control=off,driven=on,change=difference(on,off),
                                  control_TR_width_m=diagnostics(off,so,t)['tr_width_above_10k_m']))
    incident_flux = 1000.
    area = power/incident_flux
    proj,angle = polar_projection(area,tube)
    cap_a = 1.41e-13
    conditional_chi = .5*.8*matching(.1)*.5*.5
    relay=[]
    for chi in [0.,.01,conditional_chi,.1,1.]:
        on,_ = wind(control['flux']+chi*incident_flux,tube)
        change = difference(on,control)
        axial = proj*area*change['delta_momentum']
        relay.append(dict(coupling=chi,delta_mass_kg_s=area*change['delta_j'],
                          terminal_speed_m_s=on['vinf'],axial_force_magnitude_N=axial,
                          north_accel_south_exhaust=axial/M,north_accel_north_exhaust=-axial/M,
                          cap_ratio=axial/(M*cap_a),push_axial_per_RF_W=axial/power,
                          eta_del=(on['work']-control['work'])*area/power))
    areas=[]
    for fraction in [.05,.10,.20]:
        for phi in [2e14,5e14]:
            for angle_max in [5.,90.,180.]:
                # A single-polarity polar patch can use at most half the
                # total unsigned flux of a divergence-free whole-Sun field.
                usable_flux = phi/2 if angle_max <= 90. else phi
                available=illuminated_area(fraction,usable_flux,tube,angle_max)
                p,edge=polar_projection(available,tube)
                areas.append(dict(hole_fraction=fraction,global_unsigned_flux_Wb=phi,open_flux_budget_Wb=usable_flux,cone_half_angle_deg=angle_max,
                                  base_area_m2=available,area_only_m2=fraction*4*np.pi*(RB*R)**2,
                                  equivalent_filled_cone_deg=edge,mean_projection=p,
                                  wave_power_extra_1000_W=available*1000,
                                  delta_mass_at_extra_1000_kg_s=available*sweep[4]['delta_j'],
                                  best_axial_force_at_extra_1000_N=p*available*sweep[4]['delta_momentum']))
    result=dict(interface_revision=interface['revision'],relay_RF_W=power,
                relay_optical_W=service['optical_incident_W'],sun_to_incident_RF=service['sun_to_incident_RF'],
                firm_propulsion_W=0,baseline_cap_m_s2=cap_a,gas="fully ionized H",parameters=asdict(tube),
                base_field_T=tube.field,control=control,sweep=sweep,sensitivities=sensitivities,
                relay_area_m2=area,relay_cone_half_angle_deg=angle,relay_projection=proj,relay=relay,
                areas=areas,launcher=launcher(control,area,incident_flux,conditional_chi),
                fresh_mass_ideal_relay_max_N=power/np.sqrt(2*BIND))
    result['current_DS10'] = {
        'revision': interface['superseding_revision'], 'topology_id': interface['superseding_topology_id'],
        'port_id': interface['superseding_port_id'], 'ports': interface['superseding_ports'],
        'additional_wave_power_W': 0., 'delta_mass_kg_s': 0., 'delta_material_force_N': 0.,
        'eta_del': None, 'push_per_RF_W': None,
    }
    result['units'] = {
        'flux,extra_flux,work,cond,rad_tr,rad_corona,heat_inner,heat_subsonic,heat_total,wave_pressure_work,energy_mismatch_at_ra': 'W/m² at tube base',
        'j,delta_j,j_1AU': 'kg/m²/s at indicated radius (base unless specified)',
        'momentum,delta_momentum': 'N/m² at tube base, using asymptotic mass momentum',
        'rho': 'kg/m³', 'ub,uc,va,vinf,v_1AU': 'm/s', 'dv2': 'm²/s²',
        'push_per_W': 'N per W of extra basal wave power',
        'reflected_flux_ratio_at_base': 'inward/outward propagating wave power at rb+, for Lperp=1 Mm',
    }
    (out/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    with (out/'sweep.csv').open('w') as f:
        writer=csv.DictWriter(f,fieldnames=list(sweep[0]))
        writer.writeheader()
        writer.writerows(sweep)
    plot_response(out,sweep)
    return result


if __name__ == '__main__':
    compute()
