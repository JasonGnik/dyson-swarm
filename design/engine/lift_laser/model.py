"""E1 steady solar spot screen. SI throughout except explicitly labelled fields."""
from dataclasses import dataclass, asdict, replace
from functools import lru_cache
from pathlib import Path
import json
import os
from tempfile import TemporaryDirectory

import numpy as np
from scipy.constants import c, h, k, m_e, m_p, epsilon_0, e, sigma, physical_constants
from scipy.integrate import cumulative_trapezoid
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
GM, R, AU = 1.3271244e20, 6.957e8, 1.495978707e11
G = GM / R**2
BIND = GM / R
SUN_FLUX = 3.828e26 / (4 * np.pi * R**2)
X, GAMMA = 0.72, 5 / 3  # assumed H mass fraction, remaining mass treated as He
SIG_T = physical_constants["Thomson cross section"][0]
MU = 1 / (2 * X + 0.75 * (1 - X))
ES = (1 + X) / 2 * SIG_T / m_p
F_EDD = c * G / ES
LAMBDA = 1e-6


def critical_density(wavelength):
    return epsilon_0 * m_e * (2 * np.pi * c / wavelength / e)**2


def ion_ff(T, ne, nz2, wavelength=LAMBDA):
    """Thermal electron-ion absorption [m^-1], g_ff=1, Maxwellian."""
    nu = c / wavelength
    return 0.03692 * ne * nz2 * -np.expm1(-h * nu / (k * T)) / (np.sqrt(T) * nu**3)


def hminus(T, nH, ne, nm):
    """RH tabulated Geltman and Stilley/Callaway data in the 800-1100 nm band."""
    if not 800 <= nm <= 1100:
        raise ValueError("cold-opacity interpolation supports 800-1100 nm")
    cross = 1e-21 * np.interp(nm, np.arange(800, 1101, 50),
                               [3.92, 3.95, 3.93, 3.85, 3.73, 3.58, 3.38])
    nhminus = nH * ne / 4 * (h*h/(2*np.pi*m_e*k*T))**1.5 * np.exp(0.754*e/(k*T))
    bf = nhminus * cross * -np.expm1(-h*c/(nm*1e-9*k*T))
    coeffs = [
        [.210,.253,.293,.332,.369,.406,.441,.475,.508,.543,.576,.608,.640,.672,.703,.734],
        [.298,.359,.416,.470,.522,.573,.621,.668,.715,.760,.804,.847,.890,.932,.973,1.01],
        [.365,.439,.509,.575,.639,.700,.758,.815,.871,.925,.977,1.03,1.08,1.13,1.18,1.23],
        [.458,.550,.637,.721,.800,.876,.949,1.02,1.09,1.15,1.22,1.28,1.34,1.40,1.46,1.52]]
    anchors = [759.4, 911.3, 1013., 1139.]
    table = [np.interp(nm, anchors, col) for col in zip(*coeffs)]
    ff = nH * ne*k*T*1e-29 * np.interp(5040/T, np.linspace(.5, 2, 16), table)
    return bf, ff


@lru_cache
def atmosphere(nm=1000):
    rows = [line.split() for line in (HERE/"inputs/FALC_82.atmos").read_text().splitlines()]
    atm = np.array([r for r in rows if len(r) == 5 and not r[0].startswith("*")], float)
    pop = np.array([r for r in rows if len(r) == 6 and not r[0].startswith("*")], float) * 1e6
    col, T, ne = 10**atm[:, 0]*10, atm[:, 1], atm[:, 2]*1e6
    rho = pop.sum(axis=1)*m_p/X
    bf, ff = hminus(T, pop[:, 0], ne, nm)
    ion = ion_ff(T, ne, pop[:, -1], nm*1e-9)
    kap = (bf + ff + ion)/rho
    tau = cumulative_trapezoid(kap, col, initial=0)
    def at(values, t=1):
        return float(np.interp(t, tau, values))
    height = -cumulative_trapezoid(1/rho, col, initial=0)
    quiet = dict(column_kg_m2=at(col), T_K=at(T), rho_kg_m3=at(rho),
                 kappa_bf=at(bf/rho), kappa_hminus_ff=at(ff/rho),
                 kappa_ion_ff=at(ion/rho), kappa_es=at(SIG_T*ne/rho),
                 deposition_10_90_column_kg_m2=[at(col,-np.log(.9)), at(col,-np.log(.1))],
                 thickness_10_90_m=at(height,-np.log(.9))-at(height,-np.log(.1)))
    return quiet


def two_stream(tau_a, tau_s):
    """Normally incident discrete +/- rays with coherent isotropic scattering, vacuum boundaries.

    Solve dI/dtau at fixed albedo exactly. Return reflected, transmitted, absorbed.
    """
    if tau_a == 0:
        trans = 2/(2+tau_s)
        return 1-trans, trans, 0.
    eps = np.sqrt(tau_a / (tau_a+tau_s))
    x = np.sqrt(tau_a*(tau_a+tau_s))
    decay = np.exp(-x)
    one = -np.expm1(-x)
    den = 4*eps + (1-eps)**2 * (-np.expm1(-2*x))
    refl = (1-eps**2)*(-np.expm1(-2*x))/den
    trans = 4*eps*decay/den
    absorb = 2*eps*one/(1+eps + (1-eps)*decay)
    return refl, trans, absorb


def signed_acceleration(f_up, f_down, opacity=ES):
    return opacity*(f_up-f_down)/c


def tiring(power, v_inf=0.):
    return power/(BIND + v_inf**2/2)


def radial_tired_work(gamma_e, mass_tiring):
    """Outward-only cold spherical control. Result in units GM/R.
    
    L falls as exp[-gamma_e * mass_tiring * (1-R/r)] as it does work.
    mass_tiring = mdot GM/(R L0).
    """
    if mass_tiring == 0:
        return gamma_e
    return -np.expm1(-gamma_e*mass_tiring)/mass_tiring


def euler_gradient(v, theta, dlog_area, gravity_work, heat):
    """d ln v and d ln(p/rho) on an arbitrary radial coordinate."""
    dvlog = (GAMMA*theta*dlog_area + gravity_work - (GAMMA-1)*heat)/(v*v-GAMMA*theta)
    return dvlog, (GAMMA-1)*(heat/theta-dlog_area-dvlog)


def parker_mach(r, cs, gravity=GM):
    """Isothermal transonic spherical benchmark, u/c_s on the physical branch."""
    rc = gravity/(2*cs**2)
    y = r/rc
    rhs = 4*np.log(y) + 4/y - 3
    if abs(y-1) < 1e-10:
        return 1.
    logm = brentq(lambda s: np.exp(2*s)-2*s-rhs,
                  *([-rhs, 0] if y < 1 else [0, np.log(rhs+1)]))
    return np.exp(logm)


@dataclass(frozen=True)
class Case:
    name: str
    pressure_ram_fraction: float
    hot_depth_over_radius: float
    cooling_multiple: float
    lateral_slope: float
    inflow_mach: float
    mode: str
    # Fraction of the incident electron-scattering force left after outward re-emission.
    residual_inward: float
    wavelength_m: float = LAMBDA


LOW = Case("low", 0, .1, 10, 1., .1, "adiabatic", 1.)
CENTRAL = Case("central", 0, .3, 3, .7, .3, "adiabatic", 1.)
HIGH = Case("high", 1, 1., 1, .5, 1., "finite_isothermal", 0.)


@lru_cache
def nozzle(mode, n=128):
    """Steady area/Mach relation. Normalize u to sqrt(kT0/mu m_p), rho to rho0.

    Integrate in log b, where A/A0=b^2. Gravity on the short acceleration
    length is screened separately. Kinetic+enthalpy is conserved on the tail.
    """
    edges = np.geomspace(1, 1e4, n+1)
    b = np.sqrt(edges[:-1]*edges[1:])
    def iso_speed(b):
        return brentq(lambda u: (u*u-1)/2-np.log(u)-2*np.log(b), 1, 12)
    if mode == "adiabatic":
        u0 = np.sqrt(GAMMA)
        bt, ut = 1., u0
    elif mode == "finite_isothermal":
        u0 = 1.
        bt, ut = 2., iso_speed(2.)
    else:
        raise ValueError(mode)
    enthalpy = GAMMA/(GAMMA-1)
    energy = ut**2/2 + enthalpy
    vel, temp = [], []
    for width in b:
        if width < bt:
            v, t = iso_speed(width), 1.
        else:
            def residual(u):
                return u*u/2 + enthalpy*(ut/u*(bt/width)**2)**(GAMMA-1)-energy
            v = brentq(residual, ut, np.sqrt(2*energy))
            t = (ut/v*(bt/width)**2)**(GAMMA-1)
        vel.append(v)
        temp.append(t)
    return b, np.diff(edges), np.array(vel), np.array(temp), u0, energy


def feed(wavelength=LAMBDA):
    q = atmosphere(round(wavelength*1e9))
    cs = np.sqrt(GAMMA*k*q['T_K']/(1.3*m_p))  # cool neutral reservoir, assumed mu=1.3
    return q['column_kg_m2'], cs


def cool_screen(flux, radius, tau_gray=1., mode="adiabatic"):
    # Gray Eddington surface relation with all incident power thermalized.
    T = (0.75*(tau_gray+2/3)*(flux+SUN_FLUX)/sigma)**.25
    # Give the gas the sonic kinetic energy and enthalpy of the idealized nozzle.
    energy = nozzle(mode)[-1]*k*T/(MU*m_p)
    # Integral of the on-axis flux of a Lambert disk, F*a^2/(a^2+z^2).
    work = ES/c*flux*np.pi*radius/2
    return dict(T_K=T, thermal_J_kg=energy, outward_work_upper_J_kg=work,
                favorable_work_over_binding=(energy+work)/BIND,
                incident_eddington_ratio=flux/F_EDD)


def hot_trial(T, flux, radius, scenario, n=128):
    b, db, vel, tr, u0, energy = nozzle(scenario.mode, n)
    ct = np.sqrt(k*T/(MU*m_p))
    v0 = u0*ct
    column, supply_cs = feed(scenario.wavelength_m)
    feed_limit = 2*column*supply_cs*scenario.inflow_mach/radius
    pressure = G*column + scenario.pressure_ram_fraction*flux/c
    rho = min(pressure/(ct*ct), feed_limit/v0)
    j = rho*v0
    ne = rho*(1+X)/(2*m_p)
    nz2 = rho/m_p
    length = radius/scenario.lateral_slope
    dz = db*length
    density_ratio = u0/vel/b**2
    # Constant ionization is an extinction stress in the cool outer tail.
    Tp = np.maximum(T*tr, 1e4)
    ff = ion_ff(Tp, ne*density_ratio, nz2*density_ratio,scenario.wavelength_m)
    tes = ES*rho*density_ratio
    tau_ff, tau_es = float(ff@dz), float(tes@dz)
    wr, wt, wa = two_stream(tau_ff, tau_es)
    depth = radius*scenario.hot_depth_over_radius
    slab_ff = ion_ff(T, ne, nz2,scenario.wavelength_m)*depth
    slab_es = ES*rho*depth
    sr, st, sa = two_stream(slab_ff, slab_es)
    # Multiple reflections between homogeneous plume and launch layer.
    hit = wt/(1-wr*sr)
    reflected = wr + hit*sr*wt
    through = hit*st
    layer_abs = hit*sa
    plume_abs = wa*(1+hit*sr)
    # Kirchhoff integral of thermal ff with constant Gaunt factor. Integrating
    # 4 pi alpha_nu B_nu dnu gives 8 pi h K/c^2 * kT/h.
    emiss = 8*np.pi*.03692*k/c**2 * ne*nz2*np.sqrt(T)
    # Planck-mean slab, two hemispheres, gray absorptance normalized to
    # thin emiss*d and thick 2 sigma T^4.
    planck_tau = emiss*depth/(2*sigma*T**4)
    cooling = 2*sigma*T**4 * two_stream(planck_tau, slab_es)[2]*scenario.cooling_multiple
    # Optically thin emitting nozzle; A/A0=b^2. The near-isothermal variant
    # includes heat needed for acceleration to b=2 in the energy factor above.
    plume_cool = (emiss*scenario.cooling_multiple
                  * np.sum(dz*b**2*density_ratio**2*np.sqrt(tr)))
    # Integrated first-law balance for the hot stream. Wind absorption is
    # credited only in the inner isothermal heating zone (else thermal re-emission).
    heated_tau = np.sum(ff[b < 2]*dz[b < 2]) if scenario.mode=="finite_isothermal" else 0.
    # Optical depth share is an optically thin estimate; apply external attenuation.
    useful_plume = min(plume_abs, np.exp(-(tau_es+tau_ff))*heated_tau)
    launch_work = energy*ct**2
    # Gas loses energy doing work against incoming light in the expanding beam footprint.
    # Include extinction by true absorption as a conservative full-path force.
    inward_work = flux/c*(scenario.residual_inward*ES*length
                          + np.sum(ff/(rho*density_ratio)*dz/b**2))
    residual = (layer_abs+useful_plume)*flux - cooling - plume_cool - j*launch_work
    bern = launch_work-BIND-inward_work
    return dict(T_K=float(T), residual_W_m2=float(residual), bernoulli_J_kg=float(bern),
                mass_flux_kg_m2_s=float(j), base_density_kg_m3=float(rho), base_speed_m_s=v0,
                pressure_Pa=rho*ct**2, wind_tau_ff=tau_ff, wind_tau_es=tau_es,
                layer_tau_ff=slab_ff, layer_tau_es=slab_es,
                base_ne_over_critical=ne/critical_density(scenario.wavelength_m),
                direct_wind_transmission=np.exp(-tau_ff-tau_es), reflected_fraction=reflected,
                cool_surface_fraction=through, layer_abs_fraction=layer_abs,
                wind_abs_fraction=plume_abs, wind_useful_fraction=useful_plume,
                layer_cooling_W_m2=cooling, plume_cooling_W_m2=plume_cool,
                launch_work_J_kg=launch_work, inward_work_J_kg=inward_work,
                trapping_ratio=3*(slab_es+planck_tau)*v0/c,
                light_escape_over_flow=(1+3*(slab_es+planck_tau))*v0/c,
                gravity_over_nozzle_accel=G*length/(ct*ct),
                inflow_m_s=j*radius/(2*column), lateral_time_s=radius/ct,
                layer_expansion_time_s=depth/v0,
                gray_thin_plume_tau=float(emiss/(2*sigma*T**4)*length))


def equilibrium(flux, radius, scenario, n=128):
    # An escaping ideal-gas solution needs at least this T even with zero inward work.
    tmin = BIND*MU*m_p/(k*nozzle(scenario.mode,n)[-1])
    def resid(T):
        return hot_trial(T, flux, radius, scenario,n)['residual_W_m2']
    # Find the hot, cooling-stable crossing; below the escape threshold no
    # solar mass is booked. Range includes optically thin ff thermal equilibrium.
    temps = np.geomspace(tmin, 1e8, 20)
    last = resid(temps[0])
    roots = []
    for ta,tb in zip(temps,temps[1:]):
        y = resid(tb)
        if last >= 0 and y < 0:
            roots.append(brentq(resid,ta,tb))
        last = y
    for root in reversed(roots):
        q = hot_trial(root,flux,radius,scenario,n)
        if q['bernoulli_J_kg'] > 0 and q['base_ne_over_critical'] < 1:
            return q
    return None


def solve(flux, radius, nspots, scenario):
    power = nspots*np.pi*radius**2*flux
    eq = equilibrium(flux,radius,scenario)
    cool = cool_screen(flux,radius,mode=scenario.mode)
    if cool['favorable_work_over_binding'] >= 1:
        raise ValueError("thermal surface escape requires a separate loaded continuum solution")
    v = np.sqrt(2*eq['bernoulli_J_kg']) if eq else None
    mdot = eq['mass_flux_kg_m2_s']*power/flux if eq else 0.
    eta_bind = mdot*BIND/power
    eta = mdot*(BIND+(v or 0.)**2/2)/power
    # At zero wind, optically thick LTE surface boundary re-emits the incident power.
    # Reflection is counted separately on the hot solution.
    reflected = eq['reflected_fraction'] if eq else 0.
    return dict(flux_W_m2=flux, radius_m=radius, spots=nspots, power_W=power,
                mdot_kg_s=mdot, v_inf_m_s=v, eta=eta, eta_bind=eta_bind,
                reradiated_fraction=1-eta-reflected, reflected_fraction=reflected,
                cool=cool, hot=eq)


def stress(flux, radius, power, T=1e6, speed=1e5, slope=.7):
    # Counterfactual eta=.10, coasting isothermal opacity column. Analytic
    # integrals of rho ~ (1+z/l)^-2 and rho^2. Not an escape solution.
    target_v = 4e5
    j = .1*flux/(BIND+target_v**2/2)
    rho = j/speed
    ne = rho*(1+X)/(2*m_p)
    length = radius/slope
    ts = ES*rho*length
    tf = ion_ff(T,ne,rho/m_p)*length/3
    col,cs = feed()
    return dict(demand_eta=.1, target_v_inf_m_s=target_v, trial_plume_speed_m_s=speed,
                trial_temperature_K=T, slope=slope, mass_flux_kg_m2_s=j, mdot_kg_s=j*power/flux,
                base_rho_kg_m3=rho, ne_over_critical=ne/critical_density(LAMBDA),
                inflow_m_s=j*radius/(2*col), inflow_mach=j*radius/(2*col*cs),
                reservoir_depletion_s=col/j, tau_es=ts,tau_ff=tf,
                unscattered_fraction=np.exp(-ts-tf), absorption_fraction=two_stream(tf,ts)[2])


def write(name, obj):
    (OUT/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+"\n")


def tail_audit(point, scenario=HIGH):
    """Independent outward Euler integration past b=2 at the fitted boundary state.

    Drop the implicit redistribution of heat at large height. Use local
    absorption/cooling, Newtonian gravity and a thin unscattered incident stream.
    This is a sensitivity at fixed inlet, not another independently fitted mass rate.
    """
    from scipy.integrate import solve_ivp
    q = point["hot"]
    T0, rho0 = q["T_K"], q["base_density_kg_m3"]
    flux, radius = point["flux_W_m2"], point["radius_m"]
    length = radius/scenario.lateral_slope
    ct2 = k*T0/(MU*m_p)
    b, _, vel, tr, u0, _ = nozzle(scenario.mode, 2048)
    v2 = np.interp(2.,b,vel)*np.sqrt(ct2)
    theta2 = np.interp(2.,b,tr)*ct2
    j = rho0*u0*np.sqrt(ct2)
    # Two extreme direct intensities bracket the optically thin input column.
    outcomes = []
    for beam_fraction in [q["direct_wind_transmission"], 1.]:
        def rhs(x, y):
            width = np.exp(x)
            dzdx = length*width
            r = R + length*(width-1)
            v, theta = np.exp(y[:2])
            T = theta*MU*m_p/k
            rho = j/(v*width**2)
            ne, nz2 = rho*(1+X)/(2*m_p), rho/m_p
            alpha = ion_ff(T,ne,nz2,scenario.wavelength_m)
            beam = flux*beam_fraction/width**2
            cooling = 8*np.pi*.03692*k/c**2*ne*nz2*np.sqrt(T)*scenario.cooling_multiple
            heat = (alpha*beam-cooling)*dzdx/(rho*v)
            force_work = -(scenario.residual_inward*ES+alpha/rho)*beam*dzdx/c
            dvlog,dthetalog = euler_gradient(v,theta,2.,-GM/r**2*dzdx+force_work,heat)
            return dvlog, dthetalog, alpha*dzdx, ES*rho*dzdx, heat, force_work
        def cool_edge(x,y):
            return y[1]-np.log(k*1e5/(MU*m_p))
        def sonic_edge(x,y):
            return 2*y[0]-y[1]-np.log(GAMMA*1.005)
        cool_edge.terminal = sonic_edge.terminal = True
        cool_edge.direction = sonic_edge.direction = -1
        sol = solve_ivp(rhs,(np.log(2.),np.log(1e4)),
                        [np.log(v2),np.log(theta2),0.,0.,0.,0.],
                        method="Radau",events=[cool_edge,sonic_edge],
                        rtol=2e-6,atol=[2e-7,2e-7,1e-9,1e-9,10.,10.])
        v,theta = np.exp(sol.y[:2,-1])
        r = R+length*(np.exp(sol.t[-1])-1)
        B = v*v/2+GAMMA/(GAMMA-1)*theta-GM/r
        B2 = v2*v2/2+GAMMA/(GAMMA-1)*theta2-GM/(R+length)
        success = sol.success and len(sol.t_events[1])==0
        outcomes.append(dict(beam_fraction=beam_fraction, integrated=bool(success),
                             stopped_at_100kK=bool(len(sol.t_events[0])), end_radius_over_R=r/R,
                             outer_tau_ff=sol.y[2,-1], outer_tau_es=sol.y[3,-1],
                             heat_J_kg=sol.y[4,-1], radiation_work_J_kg=sol.y[5,-1],
                             fractional_energy_error=(B-B2-sum(sol.y[4:,-1]))/BIND,
                             ballistic_v_inf_m_s=np.sqrt(max(0,v*v-2*GM/r)) if success else None,
                             adiabatic_v_inf_m_s=np.sqrt(max(0,2*B)) if success else None))
    return outcomes


def sweep():
    """Requested grid with integer equal spots and explicit power feasibility."""
    from scipy.optimize import minimize_scalar
    radii = np.geomspace(1e5,5e6,15)
    fluxes = np.geomspace(1e12,1e15,37)
    budgets = [1e23,3e23,1e24,3e24,1e25,2e25,4e25]
    rows, peaks = [], {}
    for P in budgets:
        configs = set()
        max_n = int(P/(np.pi*1e10*1e12))
        for f in fluxes:
            for a in radii:
                n = max(1,round(P/(np.pi*f*a*a)))
                actual = np.sqrt(P/(np.pi*f*n))
                if 1e5 <= actual <= 5e6:
                    configs.add((float(f),n))
        # Include active radius boundaries. The broad grid covers large arrays.
        for n in range(1,min(12,max_n)+1):
            upper = min(1e15,P/(np.pi*n*1e10))
            if upper >= 1e12:
                configs.add((upper,n))
                def ranking(logflux):
                    f = np.exp(logflux)
                    a = np.sqrt(P/(np.pi*n*f))
                    return -solve(f,a,n,HIGH)['eta']
                # Refine around the largest sampled efficiency on each small-N curve.
                fs = np.geomspace(1e12,upper,18)
                vals = [ranking(np.log(f)) for f in fs]
                j = int(np.argmin(vals))
                if vals[j] < 0:
                    fit = minimize_scalar(ranking,bounds=np.log([fs[max(0,j-1)],fs[min(17,j+1)]]),
                                          method='bounded',options=dict(xatol=2e-5))
                    configs.add((float(np.exp(fit.x)),n))
        best = None
        for f,n in sorted(configs):
            a = np.sqrt(P/(np.pi*f*n))
            results = [solve(f,a,n,s) for s in [LOW,CENTRAL,HIGH]]
            row = dict(power_W=P,flux_W_m2=f,radius_m=a,spots=n,
                       favorable_cool_work_over_binding=results[2]['cool']['favorable_work_over_binding'])
            for s,q in zip([LOW,CENTRAL,HIGH],results):
                row[s.name] = {k:q[k] for k in ['mdot_kg_s','v_inf_m_s','eta','eta_bind',
                                                  'reflected_fraction','reradiated_fraction']}
            rows.append(row)
            if best is None or results[2]['eta'] > best[2]['eta']:
                best=results
        peaks[str(P)] = best
    write("sweep.json",dict(requested_flux_W_m2=fluxes.tolist(),requested_radius_m=radii.tolist(),
                            powers_W=budgets,grid="radius seeds mapped to nearest integer spot count at exact power; infeasible skipped; small-N extrema refined",rows=rows))
    return rows,peaks


def plot_results(rows, summary):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import Normalize
    fig,ax = plt.subplots(1,2,figsize=(11.2,4.4),layout="constrained")
    f = np.geomspace(1e12,1e15)
    for P,color in [(1e23,"#878787"),(1e25,"#157390"),(4e25,"#b85b14")]:
        limit = np.sqrt(P/(np.pi*f))/1e3
        ax[0].plot(f,limit,label=f'{P:.0e} W • one spot',color=color)
    ax[0].axhspan(30,100,color="#eeeeee")
    ax[0].axvline(F_EDD,ls=':',color='black',label='Electron Eddington flux')
    ax[0].set(xscale='log',yscale='log',ylim=(30,5100),xlabel='Incident flux (W m⁻²)',
              ylabel='Spot radius (km)',title='Power limits spot size')
    ax[0].legend(fontsize=8)
    rr = [x for x in rows if x["power_W"]==1e25]
    sc=ax[1].scatter([x['flux_W_m2'] for x in rr],[x['radius_m']/1e3 for x in rr],
                      c=[100*x['high']['eta'] for x in rr],s=19,cmap='viridis',norm=Normalize(0,.55))
    ax[1].set(xscale='log',yscale='log',xlabel='Incident flux (W m⁻²)',
              ylabel='Spot radius (km)',title='Conditional hot layer at 10²⁵ W')
    fig.colorbar(sc,ax=ax[1],label='Mechanical efficiency (%)')
    fig.savefig(OUT/"operating_map.png",dpi=170)
    plt.close(fig)
    fig,ax=plt.subplots(1,2,figsize=(10.8,4.3),layout="constrained")
    q=summary['interface']['scenarios'][2]
    b,db,v,t,u0,_=nozzle(HIGH.mode)
    th=q['hot']; T=th['T_K']; rho=th['base_density_kg_m3']*u0/v/b**2
    dz=q['radius_m']/HIGH.lateral_slope*db
    ne=rho*(1+X)/(2*m_p)
    ff=ion_ff(np.maximum(1e4,t*T),ne,rho/m_p)
    select=b<100
    ax[0].loglog(b[select],(T*t)[select],color='#157390',label='Gas temperature')
    ax[0].set(xlabel='Plume radius / launch radius',ylabel='Temperature (K)',title='Expanding hot branch')
    for name,arr in [('Electron scattering',ES*rho),('Inverse bremsstrahlung',ff)]:
        ax[1].loglog(b[select],np.cumsum((dz*arr)[::-1])[::-1][select],label=name)
    ax[1].set(xlabel='Plume radius / launch radius',ylabel='Optical depth to space',title='Foreground at 1 μm')
    ax[1].legend()
    for a in ax:a.grid(which='major',alpha=.2)
    fig.savefig(OUT/"plume.png",dpi=170)
    plt.close(fig)


def main():
    rows,peaks = sweep()
    # Equal opposite-longitude spots outside the reserved five-degree jet corridor.
    paired = max((r for r in rows if r["power_W"] == 1e25 and r["spots"] % 2 == 0),
                 key=lambda r:r["high"]["eta"])
    selected = [solve(paired["flux_W_m2"],paired["radius_m"],paired["spots"],s)
                for s in (LOW,CENTRAL,HIGH)]
    q = selected[2]
    a,f = q['radius_m'],q['flux_W_m2']
    best = max((p[2] for p in peaks.values()),key=lambda p:p['eta'])
    # Continuous local spot power can be replicated in equal, opposing pairs.
    from scipy.optimize import differential_evolution
    def local_score(logparams):
        flux, radius = np.exp(logparams)
        P = 2*np.pi*radius**2*flux
        if not 1e23 <= P <= 4e25:
            return 1.
        return -solve(flux,radius,2,HIGH)["eta"]
    bounds = np.log([[1e12,1e15],[1e5,np.sqrt(4e25/(2*np.pi*1e12))]])
    peak = differential_evolution(local_score,bounds,seed=41,popsize=12,tol=1e-7,
                                  x0=np.log([6e14,1.01e5]))
    local_f, local_a = np.exp(peak.x)
    best_pair = solve(local_f,local_a,2,HIGH)
    front_momentum = 1+q["reflected_fraction"]-q["hot"]["cool_surface_fraction"]
    perturbations = dict(quiet_pressure=dict(pressure_ram_fraction=0),
                         laser_momentum_removed_above_surface=dict(pressure_ram_fraction=front_momentum),
                         three_times_ff_cooling=dict(cooling_multiple=3),
                         adiabatic=dict(mode="adiabatic"),full_inward_es=dict(residual_inward=1),
                         shorter_absorber=dict(hot_depth_over_radius=.3),
                         slower_supply=dict(inflow_mach=.3))
    no_slip = np.cos(np.deg2rad(8))*np.cos(np.deg2rad(7.25))
    D = .4*AU-R
    cs = np.sqrt(k*q['hot']['T_K']/(MU*m_p))
    cool = q["cool"]
    t_escape = (BIND-cool["outward_work_upper_J_kg"])*MU*m_p/(nozzle(HIGH.mode)[-1]*k)
    opacity_critical = (BIND-cool["thermal_J_kg"])*c/(f*np.pi*a/2)
    cold_q = atmosphere()
    cool_d = cold_q["thickness_10_90_m"]
    cold_column = cold_q["column_kg_m2"]
    hot_column = []
    for temperature in (1e5,3e5,1e6,5e6):
        # Plane, isothermal, fully ionized hydrostatic diagnostic only.
        kappa_per_density = ion_ff(temperature,(1+X)/(2*m_p),1/m_p)
        col = np.sqrt(2*k*temperature/(MU*m_p*G*kappa_per_density))
        hot_column.append(dict(T_K=temperature,true_ff_tau1_column_kg_m2=col,
                               scattering_tau_at_column=ES*col))
    # Snapshot from DS-10 architecture/out/engine_interface.json, revision 2 integrated.
    # Embedded to keep the E1 result reproducible as the parallel design evolves.
    ds10_collected = 9.156097499999999e24
    ds10_chain = 0.007108732689113993
    ds10_power = ds10_chain*ds10_collected
    ds10_scenarios = [replace(s,wavelength_m=1.064e-6) for s in (LOW,CENTRAL,HIGH)]
    ds10 = dict(source="../../swarm/architecture/out/engine_interface.json",
                revision="2 integrated", wavelength_m=1.064e-6, collected_full_belt_W=ds10_collected,
                delivered_per_collected=ds10_chain, available_optical_W=ds10_power,
                nominal_demand_over_capacity=1e25/ds10_power,
                sunlight_needed_for_request_W=1e25/ds10_chain,
                available_power_solutions=[solve(ds10_power/(2*np.pi*a*a),a,2,s) for s in ds10_scenarios],
                hypothetical_nominal_power_solutions=[solve(f,a,2,s) for s in ds10_scenarios],
                power_note="generously assumes full ARCH direct-target capacity reaches the E1 paired footprints")
    summary = dict(ds10_revision2=ds10,scenarios=[asdict(s) for s in [LOW,CENTRAL,HIGH]],
                   wavelength_m=LAMBDA, kappa_es_m2_kg=ES,F_edd_W_m2=F_EDD,
                   binding_J_kg=BIND,critical_ne_m3=critical_density(LAMBDA),
                   quiet_atmosphere_by_nm={w:atmosphere(w) for w in [800,1000,1064,1100]},
                   number_feasible_points=len(rows),
                   hypothetical_ionized_static_columns=hot_column,
                   cool_branch_thresholds=dict(required_gray_tau_at_unit_laser_absorption=
                                               4*sigma*t_escape**4/(3*(f+SUN_FLUX))-2/3,
                                               outward_opacity_for_escape_m2_kg=opacity_critical,
                                               gray_tau1_light_escape_s=4*cool_d/c,
                                               grey_layer_heat_time_s=cold_column*2.5*k*cool['T_K']/(MU*m_p*f)),
                   ten_percent_feedback_trials=[stress(f,a,1e25,T,v) for T in (1e6,5e6)
                                                for v in (1e5,4e5)],
                   central_marginal_launch=hot_trial(BIND*MU*m_p/(k*nozzle(CENTRAL.mode)[-1]),
                                                     f,a,CENTRAL),
                   atomic_cooling_comparisons=[dict(log10_T_K=lt,log10_Lambda_N_cgs=lc,
                        source="Schure et al. 2009 Table 2",ratio_to_ff=10**lc*1e-13*X/
                        (8*np.pi*.03692*k/c**2*10**(.5*lt))) for lt,lc in
                        ((6.56,-22.4282),(6.84,-22.4134))],
                   min_flux_eta_above_0p1={s.name:min((r['flux_W_m2'] for r in rows if r[s.name]['eta']>.1),default=None)
                                           for s in [LOW,CENTRAL,HIGH]},
                   max_eta_by_scenario={s.name:max(r[s.name]['eta'] for r in rows) for s in [LOW,CENTRAL,HIGH]},
                   best_high_by_power={p:result[2] for p,result in peaks.items()},
                   best_high_on_grid=best, continuous_best_pair=best_pair,
                   foreground_downward_laser_stress_Pa=front_momentum*f/c,
                   hot_opacity=[dict(T_K=T,rho_kg_m3=rho,kappa_ion_ff_m2_kg=
                                     ion_ff(T,rho*(1+X)/(2*m_p),rho/m_p)/rho,
                                     kappa_es_m2_kg=ES) for T in (1e5,3e5,1e6,5e6)
                               for rho in (1e-6,1e-5,2.6e-4)],
                   high_sensitivity_eta={name:solve(f,a,q['spots'],replace(HIGH,**change))['eta']
                                         for name,change in perturbations.items()}, max_cold_work_over_binding=max(r['favorable_cool_work_over_binding'] for r in rows),
                   interface=dict(scenarios=selected,target="opposing longitudes, ecliptic colatitude 8 deg, footprint radial rays; station and jet axis ecliptic north",
                                  azimuth_relative_to_solar_spin_pole_deg=[90,270],
                                  achieved_cold_surface_optical_power_W=q['power_W']*q['hot']['cool_surface_fraction'],
                                  per_spot_power_W=q['power_W']/q['spots'],
                                  power_boundary="power crossing the foreground in the geometric footprint in vacuum",
                                  collection_W=[1e25/.25,1e25/.1],research_only=True,
                                  range_m=D, first_null_aperture_m=1.22*LAMBDA*D/a,
                                  angular_radius_rad=a/D, light_time_s=D/c,
                                  polar_material_drift_m_s=2*np.pi*R*np.sqrt(1-no_slip**2)/(36*86400),
                                  trial_spread_angle_deg=np.rad2deg(np.arctan(HIGH.lateral_slope)),
                                  footprint_radius_station_m=a+HIGH.lateral_slope*D,
                                  sonic_lateral_speed_m_s=cs),
                   demanded_10pct=stress(f,a,1e25), independent_outer_euler=tail_audit(q),
                   best_high_outer_euler=tail_audit(best_pair))
    write("summary.json",summary)
    with TemporaryDirectory(dir=OUT) as plot_cache:
        original = os.environ.get("MPLCONFIGDIR")
        os.environ["MPLCONFIGDIR"] = plot_cache
        try:
            plot_results(rows,summary)
        finally:
            if original is None:
                del os.environ["MPLCONFIGDIR"]
            else:
                os.environ["MPLCONFIGDIR"] = original
    print("Screened",len(rows),"feasible layouts. Interface",f,a,q['eta'])


if __name__=="__main__":
    main()
