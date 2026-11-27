"""Eight-planet LL + uniform-force screen. Run with the project Python."""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.linalg import eig
from scipy.optimize import linprog, brentq
from scipy.spatial.transform import Rotation
from scipy.special import roots_legendre

OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)
NAMES = np.array("Mercury Venus Earth Mars Jupiter Saturn Uranus Neptune".split())
# JPL Approximate Positions, Table 1 constant rows. Angles in degrees.
ELEMENTS = np.array([
    [.38709927, .20563593, 7.00497902, 252.25032350, 77.45779628, 48.33076593],
    [.72333566, .00677672, 3.39467605, 181.97909950, 131.60246718, 76.67984255],
    [1.00000261, .01671123, -.00001531, 100.46457166, 102.93768193, 0.],
    [1.52371034, .09339410, 1.84969142, -4.55343205, -23.94362959, 49.55953891],
    [5.20288700, .04838624, 1.30439695, 34.39644051, 14.72847983, 100.47390909],
    [9.53667594, .05386179, 2.48599187, 49.95424423, 92.59887831, 113.66242448],
    [19.18916464, .04725744, .77263783, 313.23810451, 170.95427630, 74.01692503],
    [30.06992276, .00859048, 1.77004347, -55.12002969, 44.96476227, 131.78422574],
])
# JPL Astrodynamic Parameters, DE440 tables. IAU AU and Julian year.
GM = 1.32712440041279419e20
MASS = 1e9 / GM * np.array([22031.868551, 324858.592, 398600.435507 + 4902.800118,
                           42828.375816, 126712764.1, 37940584.8418, 5794556.4, 6836527.100580])
AU, YEAR, C = 149597870700., 365.25 * 86400, 299792458.
MYR = 1e6 * YEAR
UNIT = 1e-10
AXES, ECC, INC, LON, PERI, NODE = ELEMENTS.T
SPEED = np.sqrt(GM * (1 + MASS) / (AU * AXES))
K = 1.5 * UNIT * MYR / SPEED
D = np.diag(K)
Z0 = ECC * np.exp(1j * np.deg2rad(PERI))
W0 = -1j * np.deg2rad(INC) * np.exp(1j * np.deg2rad(NODE))
INITIAL = np.r_[Z0, W0]
LIMIT_I = np.deg2rad(1.)
# Longitude derived from Akeson et al. Table 9 barycenter and IAU 2006 obliquity.
RA = np.deg2rad(15 * (14 + 39/60 + 26.1413/3600))
DEC = -np.deg2rad(60 + 49/60 + 53.875/3600)
ECL = Rotation.from_rotvec([-np.deg2rad(84381.406/3600), 0, 0]).apply(
    [np.cos(DEC)*np.cos(RA), np.cos(DEC)*np.sin(RA), np.sin(DEC)])
LAMBDA = np.arctan2(ECL[1], ECL[0])
HORIZONTAL = np.array([np.cos(LAMBDA), np.sin(LAMBDA), 0.])
POLE = np.array([0., 0., 1.])


def direction(latitude):
    angle = np.deg2rad(latitude)
    return np.cos(angle)*HORIZONTAL + np.sin(angle)*POLE


def ll(order):
    x, weights = roots_legendre(order)
    phi = np.pi * (1 + x)
    a, b = np.zeros((8, 8)), np.zeros((8, 8))
    mean_motion = SPEED / (AU * AXES) * MYR
    for i in range(8):
        for j in range(8):
            if i == j:
                continue
            alpha = min(AXES[i], AXES[j])/max(AXES[i], AXES[j])
            factor = mean_motion[i]*MASS[j]*alpha/(4*(1+MASS[i]))
            if AXES[i] < AXES[j]:
                factor *= alpha
            kernel = weights / (1 - 2*alpha*np.cos(phi) + alpha**2)**1.5
            b[i, j] = factor * (kernel @ np.cos(phi))
            a[i, j] = -factor * (kernel @ np.cos(2*phi))
        a[i, i] = b[i].sum()
        b[i, i] = -b[i].sum()
    return a, b


A, B = ll(128)
assert max(np.max(abs(a-b)) for a,b in zip((A,B),ll(256))) < 1e-8
FREE = np.block([[A, np.zeros_like(A)], [np.zeros_like(B), B]])


def modes(matrix):
    values, basis = eig(matrix)
    assert max(abs(values.imag)) < 1e-8
    return values.real, basis, np.linalg.inv(basis)


FREE_MODES = modes(FREE)


def frequency_sensitivity():
    """Keep LL eigenvectors but substitute La2004 Table 3 frequencies."""
    arcsec_to_rad_myr = np.deg2rad(1/3600)*1e6
    values = [np.array([.673021,3.087951,4.257452,5.59,7.452,17.368,17.916,28.2450]),
              np.array([-26.347855,-18.850,-17.755,-7.05,-5.59,-2.9925259,-.691736,0.])]
    blocks = []
    for ll_matrix, observed in zip((A,B),values):
        nominal, basis, inverse = modes(ll_matrix)
        blocks.append(((basis[:,np.argsort(nominal)]*(observed*arcsec_to_rad_myr))
                       @ inverse[np.argsort(nominal)]).real)
    return np.block([[blocks[0],A*0],[A*0,blocks[1]]])


ALTERNATE = frequency_sensitivity()
ALT_MODES = modes(ALTERNATE)


def integral(freq, t):
    return t * np.exp(0.5j * freq*t) * np.sinc(freq*t/(2*np.pi))


def evolution(t, initial, modal, forcing):
    f, v, inv = modal
    t = np.asarray(t)[:, None]
    return (np.exp(1j*t*f)*(inv@initial) + integral(f,t)*(inv@forcing))@v.T


def pieces(times, edges, controls, system=FREE):
    states = np.empty((len(times), 16), complex)
    initial = INITIAL.copy()
    for index, sun in enumerate(controls):
        lo, hi = edges[index:index+2]
        use = (times >= lo) & (times <= hi)
        modal = modes(system + np.block([[D*0, -D*sun[2]], [-D*sun[2], D*0]]))
        forcing = 1j*np.r_[K*(sun[0]+1j*sun[1]), np.zeros(8)]
        values = evolution(np.r_[times[use]-lo, hi-lo], initial, modal, forcing)
        states[use] = values[:-1]
        initial = values[-1]
    return states


def free(times, modal=FREE_MODES):
    return evolution(times, INITIAL, modal, np.zeros(16))


def grids(duration, braking, points):
    edges = np.linspace(0, duration, 3 if braking else 2)
    grid = np.unique(np.concatenate([np.linspace(lo, hi, points)
                                     for lo, hi in zip(edges[:-1], edges[1:])]))
    return grid, edges


def report_peaks(states, reference):
    delta = abs(states - reference)
    e = delta[:, :8].max(axis=0)
    tilt = np.rad2deg(delta[:, 8:].max(axis=0))
    return dict(e=e.tolist(), tilt_deg=tilt.tolist(),
                scalar_e=abs(abs(states[:, :8])-abs(reference[:, :8])).max(axis=0).tolist(),
                scalar_i_deg=np.rad2deg(abs(abs(states[:, 8:])-abs(reference[:, 8:]))
                                        .max(axis=0)).tolist(),
                endpoint_e=delta[-1, :8].tolist(), endpoint_tilt_deg=np.rad2deg(delta[-1,8:]).tolist())


def limits(duration, latitude, braking, points, system=FREE, modal=FREE_MODES):
    t, edges = grids(duration, braking, points)
    ref = free(t,modal)
    u = direction(latitude)
    profile = np.array([u, -u]) if braking else np.array([u])
    def peaks(scale):
        delta = abs(pieces(t, edges, profile*scale,system) - ref)
        return delta[:, :8].max(axis=0), delta[:, 8:].max(axis=0)
    records = {}
    for bound in (.01, .05):
        def ratio(scale):
            e, i = peaks(scale)
            return max(e.max()/bound, i.max()/LIMIT_I)
        # Resolve the first crossing from zero. Add samples in the tighter bracket.
        lo, hi = 0., .025
        while ratio(hi) < 1:
            lo, hi = hi, hi*1.6
        xs = np.linspace(lo, hi, 5)
        first = next(j for j in range(1, len(xs)) if ratio(xs[j]) >= 1)
        scale = brentq(lambda trial: ratio(trial)-1, xs[first-1], xs[first], xtol=1e-8)
        e, i = peaks(scale)
        individual = np.r_[e/bound, i/LIMIT_I]
        j = individual.argmax()
        records[str(bound)] = [scale*UNIT, str(NAMES[j % 8]), "e" if j < 8 else "tilt"]
    return records


def first_variation(times, start, stop, sun, modal_modes=FREE_MODES):
    """Unit pulse response, exact convolution with the LL reference."""
    f, v, inv = modal_modes
    t = times[:, None]
    u = np.maximum(0, np.minimum(t, stop)-start)
    forcing = 1j*np.r_[K*(sun[0]+1j*sun[1]), np.zeros(8)]
    mix = -1j*sun[2]*np.block([[D*0,D],[D,D*0]])
    harmonic = (inv@mix@v)*(inv@INITIAL)[None,:]
    modal = integral(-f,u)*(inv@forcing)*np.exp(-1j*f*start)
    freq = f[None,:]-f[:,None]
    modal += np.einsum("tij,ij->ti", integral(freq,u[:,:,None]),
                       harmonic*np.exp(1j*freq*start))
    return (modal*np.exp(1j*t*f))@v.T


def continuous_bound(times, edges, controls, system, modal):
    """Bound the missed peak via the error of piecewise linear interpolation."""
    nominal = free(times,modal)
    forced = pieces(times,edges,controls,system)
    worst = np.zeros(16)

    def curvature(modeset, initial, forcing):
        frequencies, basis, inverse = modeset
        second = -frequencies**2*(inverse@initial) + 1j*frequencies*(inverse@forcing)
        return abs(basis) @ abs(second)

    zero = np.zeros(16)
    reference = curvature(modal,INITIAL,zero)
    for start,stop,command in zip(edges[:-1],edges[1:],controls):
        use = (times >= start) & (times <= stop)
        changed = modes(system + np.block([[D*0,-D*command[2]],[-D*command[2],D*0]]))
        force = 1j*np.r_[K*(command[0]+1j*command[1]),np.zeros(8)]
        bound = curvature(changed,forced[use][0],force)+reference
        peak = abs(forced[use]-nominal[use]).max(axis=0)
        worst = np.maximum(worst,peak + bound*np.diff(times[use]).max()**2/8)
    return worst


def trajectory(distance, robust=False):
    """Local direct transcription in the target meridian, with a thrust ball."""
    segments = 16
    target = direction(-42.6)
    maximum = 1.59e-9 / UNIT
    displacement = distance*C*YEAR/(UNIT*MYR**2)
    physical_min = 2*np.sqrt(displacement/maximum)
    fixed_amp = lambda t: 4*displacement/t**2

    def fixed_peak(t):
        grid, edges = grids(t, True, 801)
        return abs((pieces(grid, edges, fixed_amp(t)*np.array([target,-target]))
                    - free(grid))[:,:8]).max()

    # Bracket the first feasible constant-amplitude, two-leg reference.
    lo, hi = physical_min, physical_min*1.005
    while fixed_peak(hi) > .01:
        lo, hi = hi, hi*1.005
    fixed = brentq(lambda t: fixed_peak(t)-.01, lo, hi, xtol=1e-7)

    def solve(time):
        edges = np.linspace(0,time,segments+1)
        grid = np.linspace(0,time,segments*16+1)
        responses = [np.stack([first_variation(grid,start,stop,axis,modal)
                               for start,stop in zip(edges[:-1],edges[1:])
                               for axis in (HORIZONTAL, POLE)],axis=-1)
                     for modal in ([FREE_MODES,ALT_MODES] if robust else [FREE_MODES])]
        response = np.concatenate(responses,axis=0)
        angles = np.arange(12)*2*np.pi/12
        normals = np.exp(-1j*angles)
        shrink = np.cos(np.pi/len(angles))
        e_rows = (response[:,:8,None,:]*normals[None,None,:,None]).real.reshape(-1,2*segments)
        i_rows = (response[:,8:,None,:]*normals[None,None,:,None]).real.reshape(-1,2*segments)
        cap_rows = np.kron(np.eye(segments), np.c_[normals.real,-normals.imag])
        dt = np.diff(edges)
        lever = dt*(time-(edges[1:]+edges[:-1])/2)
        equality = np.vstack([np.kron(dt,np.eye(2)), np.kron(lever,np.eye(2))])
        rhs = np.r_[0.,0.,displacement*np.array([target@HORIZONTAL,target[2]])]
        # Minimize command variation among feasible controls to suppress spikes.
        differences = np.kron(np.diff(np.eye(segments),axis=0),np.eye(2))
        envelope = np.eye(len(differences))
        rows = np.vstack([e_rows,i_rows,cap_rows])
        inequalities = np.block([[rows, np.zeros((len(rows),len(differences)))],
                                 [differences,-envelope],[-differences,-envelope]])
        upper = np.repeat([.0094*shrink, .97*LIMIT_I*shrink, maximum*shrink,0.],
                          [len(e_rows),len(i_rows),len(cap_rows),2*len(differences)])
        result = linprog(np.r_[np.zeros(2*segments),np.ones(len(differences))],
                         A_ub=inequalities, b_ub=upper,
                         A_eq=np.c_[equality,np.zeros((4,len(differences)))], b_eq=rhs,
                         bounds=[(None,None)]*(2*segments)+[(0,None)]*len(differences), method="highs")
        if not result.success:
            return None
        commands = result.x[:2*segments].reshape(-1,2)
        controls = commands[:,0,None]*HORIZONTAL + commands[:,1,None]*POLE
        dense = np.unique(np.r_[edges, np.linspace(0,time,12001)])
        peak = report_peaks(pieces(dense,edges,controls),free(dense))
        upper = continuous_bound(dense,edges,controls,FREE,FREE_MODES)
        if max(upper[:8]) >= .01 or max(upper[8:]) >= LIMIT_I:
            return None
        alternate = report_peaks(pieces(dense,edges,controls,ALTERNATE), free(dense,ALT_MODES))
        alternate_upper = continuous_bound(dense,edges,controls,ALTERNATE,ALT_MODES)
        if robust and (max(alternate_upper[:8]) >= .01 or max(alternate_upper[8:]) >= LIMIT_I):
            return None
        return dict(duration_Myr=time, edges_Myr=edges.tolist(), controls_m_s2=(controls*UNIT).tolist(),
                    peak=peak, alternate_peak=alternate, continuous_upper=upper.tolist(),
                    alternate_continuous_upper=alternate_upper.tolist(),
                    velocity_residual_m_s=(dt@controls*UNIT*MYR).tolist(),
                    displacement_residual_ly=((lever@controls-displacement*target)*UNIT*MYR**2/(C*YEAR)).tolist())

    trials = []
    best = None
    for time in np.linspace(physical_min, fixed*1.08, 13):
        candidate = solve(time)
        trials.append([time,candidate is not None])
        if candidate is not None:
            best = candidate
            break
    if best is not None and len(trials) > 1:
        lo, hi = trials[-2][0], best["duration_Myr"]
        for _ in range(6):
            mid = (lo+hi)/2
            candidate = solve(mid)
            trials.append([mid,candidate is not None])
            if candidate is None:
                lo = mid
            else:
                hi, best = mid, candidate
    if best is not None:
        fig, panels = plt.subplots(2,1,figsize=(8,6),layout="constrained",sharex=True)
        edges = np.array(best["edges_Myr"])
        controls = np.array(best["controls_m_s2"])
        for axis, name in ((HORIZONTAL,"In-plane"),(POLE,"Polar")):
            panels[0].stairs(controls@axis/UNIT,edges,label=name)
        panels[0].legend()
        panels[0].set_ylabel("Sun acceleration (10⁻¹⁰ m/s²)")
        grid = np.unique(np.r_[edges,np.linspace(0,edges[-1],2401)])
        delta = abs(pieces(grid,edges,controls/UNIT)-free(grid))
        for index in (2,6,7):
            panels[1].plot(grid,delta[:,index],label=NAMES[index])
        panels[1].legend()
        panels[1].set(xlabel="Time (Myr)",ylabel="|Δe vector|")
        panels[1].axhline(.01,color=".5",ls=":")
        fig.savefig(OUT/("control_robust.png" if robust else "control.png"),dpi=165)
        plt.close(fig)
    return dict(fixed_Myr=fixed, fixed_acceleration=fixed_amp(fixed)*UNIT, ballistic_Myr=physical_min,
                best=best, trials=trials, speedup=None if best is None else fixed/best["duration_Myr"])


def map_screen():
    duration = np.geomspace(.001, 3., 25)
    latitude = np.unique(np.r_[np.linspace(-90,90,19),-42.6])
    records = []
    fig, panels = plt.subplots(2,2,figsize=(11,7),layout="constrained",sharex=True,sharey=True)
    for row, braking in enumerate((False,True)):
        matrix = np.zeros((len(latitude),len(duration),2))
        for j,beta in enumerate(latitude):
            for k,time in enumerate(duration):
                points = max(81,int(time*520/(1+braking)))
                result = limits(time,beta,braking,points)
                for l, threshold in enumerate((.01,.05)):
                    matrix[j,k,l] = result[str(threshold)][0]
                records.append(dict(braking=braking, beta_deg=beta, duration_Myr=time, limits=result))
        for l,threshold in enumerate((.01,.05)):
            ax = panels[row,l]
            plotted = ax.pcolormesh(duration,latitude,np.log10(matrix[:,:,l]),shading="nearest",
                                    vmin=-12.2,vmax=-6.9,cmap="viridis")
            ax.set(xscale="log",title=f"{'Accelerate + brake' if braking else 'Single burn'}, Δe < {threshold}")
            ax.axhline(-42.6,color="white",ls=":",lw=1)
    fig.supxlabel("Total burn duration (Myr)")
    fig.supylabel("Sun thrust latitude (deg)")
    fig.colorbar(plotted,ax=panels,label="log₁₀ acceleration (m/s²)")
    fig.savefig(OUT/"safe_map.png",dpi=165)
    plt.close(fig)
    return records


def rederive_project_tiers():
    """Initial thrust over solar mass, using the project's propulsion inputs."""
    # IAU 2015 B3 nominal solar radius/luminosity. CODATA G.
    luminosity, radius, gravity_constant = 3.828e26, 6.957e8, 6.67430e-11
    solar_mass = GM / gravity_constant
    lift = GM / radius
    full_capture_flow = luminosity / lift
    jet, helium_fraction, capture = .004*C, .25, .1
    return_speed = jet*helium_fraction/(1-helium_fraction)
    return_cost = .5*(1-helium_fraction)*return_speed**2
    return {
        "baseline": capture*luminosity/(lift+return_cost)*helium_fraction*jet/solar_mass,
        "Caplan Eq. 7": full_capture_flow*jet/solar_mass,
        # Specific momenta from speedup/out/speedup.json, cases therein.
        "fastest plausible": capture*full_capture_flow*helium_fraction*4680881.952435792/solar_mass,
        "stretch": capture*full_capture_flow*15717069.880248304/solar_mass,
        "model ceiling": full_capture_flow*31461410.00419957/solar_mass,
    }


def run():
    records = map_screen()
    distance = 4.37  # project displacement benchmark, not an ephemeris rendezvous
    tiers = {}
    for label,acc in [("baseline",2.30e-11),("fastest plausible",1.18e-10),
                      ("Caplan Eq. 7",1.21e-9),("stretch",1.59e-9),("model ceiling",3.18e-8)]:
        time = 2*np.sqrt(distance*C*YEAR/acc)/MYR
        t, edges = grids(time,True,max(1001,int(time*1250)))
        tiers[label] = dict(acceleration=acc, duration_Myr=time)
        for beta in (-90.,-42.6):
            axis = direction(beta)
            tiers[label][str(beta)] = report_peaks(
                pieces(t,edges,acc/UNIT*np.array([axis,-axis])),free(t))
    rederived = rederive_project_tiers()
    assert all(abs(rederived[label]/tier["acceleration"]-1)<.004 for label,tier in tiers.items())
    g, V, inverse = modes(A)
    order = np.argsort(g)
    s = np.sort(modes(B)[0])
    forcing = inverse@K
    contributions = V*(forcing/g)[None,:]
    # Numerical finite-difference verification of the analytic response kernel.
    t, edges = grids(.37,True,581)
    scale = 1e-5
    u = direction(-42.6)
    linear = first_variation(t,0,edges[1],u)-first_variation(t,edges[1],edges[2],u)
    central = (pieces(t,edges,scale*np.array([u,-u]))-
               pieces(t,edges,-scale*np.array([u,-u])))/(2*scale)
    error = np.max(abs(central-linear))
    assert error < 1e-7
    checks = []
    for time in (.003,.1,1.,3.):
        for beta in (-42.6,-90.):
            for braking in (False,True):
                checks.append(dict(duration_Myr=time,latitude=beta,braking=braking,
                                   coarse=limits(time,beta,braking,max(81,int(time*520/(1+braking)))),
                                   fine=limits(time,beta,braking,max(324,int(time*2080/(1+braking)))),
                                   alternate=limits(time,beta,braking,
                                                    max(324,int(time*2080/(1+braking))),
                                                    ALTERNATE,ALT_MODES)))
    result = dict(planets=NAMES.tolist(), longitude_deg=np.rad2deg(LAMBDA)%360,
                  sourced_position_latitude_deg=np.rad2deg(np.arcsin(ECL[2])),
                  speed_km_s=(SPEED/1000).tolist(), g_arcsec_yr=(np.rad2deg(g[order])*3600/1e6).tolist(),
                  s_arcsec_yr=(np.rad2deg(s)*3600/1e6).tolist(),
                  unit_static_horizontal_by_mode=contributions[:,order].tolist(),
                  one_mode_earth_reversal_factor_per_unit=4*K[2]*abs(np.cos(np.deg2rad(-42.6)))/
                                                         (np.deg2rad(17.368/3600)*1e6),
                  crossing_scale_for_halfburn_equal_1_over_g_m_s2=
                      (distance*C*YEAR*(g[order]/MYR)**2).tolist(),
                  earth_inplane_001_dv_m_s=np.arcsin(.01)*SPEED[2]/1.5,
                  earth_radial_dv_km_s=np.pi*SPEED[2]/3000,
                  kernel_check=error, checks=checks, tiers=tiers, rederived_tiers_m_s2=rederived, map=records,
                  control=trajectory(distance), control_robust=trajectory(distance,robust=True))
    (OUT/"secular.json").write_text(json.dumps(result,indent=2)+"\n")
    lines = ["# Fixed direction limits at Alpha Cen latitude", "",
             "| Myr | Single, 0.01 | Single, 0.05 | Brake, 0.01 | Brake, 0.05 |",
             "|---:|---|---|---|---|"]
    single = [x for x in records if not x["braking"] and x["beta_deg"]==-42.6]
    brake = [x for x in records if x["braking"] and x["beta_deg"]==-42.6]
    for a,b in zip(single,brake):
        cells = [f"{x['duration_Myr']:.4g}" for x in [a]]
        for x in (a,b):
            cells.extend(f"{v[0]:.3g} ({v[1]}, {v[2]})" for v in x["limits"].values())
        lines.append("| "+" | ".join(cells)+" |")
    lines += ["", "# 4.37 ly accelerate and brake","",
              "| Tier | Direction | Myr | max Δe | max Δi (deg) | Earth Δe |",
              "|---|---|---:|---|---|---:|"]
    for label,tier in tiers.items():
        for beta in ("-90.0","-42.6"):
            p = tier[beta]
            e, i = np.array(p["e"]), np.array(p["tilt_deg"])
            lines.append(f"| {label} | {beta}° | {tier['duration_Myr']:.4f} | "
                         f"{e.max():.4g} ({NAMES[e.argmax()]}) | {i.max():.4g} ({NAMES[i.argmax()]}) | {e[2]:.4g} |")
    (OUT/"tables.md").write_text("\n".join(lines)+"\n")


if __name__ == "__main__":
    run()
