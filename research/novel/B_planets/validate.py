"""Unaveraged Newtonian controls and secular Stark identities."""
import json

import matplotlib.pyplot as plt
import numpy as np
import rebound
from scipy.integrate import solve_ivp
from scipy.spatial.transform import Rotation

from study import (AU, YEAR, MYR, GM, AXES, MASS, SPEED, NAMES, ELEMENTS,
                   OUT, UNIT, direction, pieces, free, grids, report_peaks)


def add_planet(sim, index):
    a, e, inc, lon, peri, node = ELEMENTS[index]
    if inc < 0:
        inc, node = -inc, node + 180
    sim.add(primary=sim.particles[0], m=MASS[index], a=a, e=e, inc=np.deg2rad(inc),
            Omega=np.deg2rad(node), omega=np.deg2rad(peri-node), M=np.deg2rad(lon-peri))


def vectors(sim):
    sun = sim.particles[0]
    rows = []
    for planet in list(sim.particles)[1:]:
        r = np.array(planet.xyz)-sun.xyz
        v = np.array(planet.vxyz)-sun.vxyz
        h = np.cross(r,v)
        mu = sim.G*(sun.m+planet.m)
        eccentricity = np.cross(v,h)/mu-r/np.linalg.norm(r)
        normal = h/np.linalg.norm(h)
        j = normal*np.sqrt(1-eccentricity@eccentricity)
        rows.append(np.stack([eccentricity,j]))
    return np.array(rows)


def integrate(indices, times, edges, controls, step):
    sim = rebound.Simulation()
    sim.G = GM*YEAR**2/AU**3
    sim.add(m=1.)
    for index in indices:
        add_planet(sim,index)
    sim.move_to_com()
    sim.integrator = "whfast"
    sim.dt = step
    # A uniform acceleration of the Sun alone yields -a for each planet
    # in heliocentric relative coordinates.
    force = np.zeros(3)

    def apply(pointer):
        sun = pointer.contents.particles[0]
        sun.ax += force[0]
        sun.ay += force[1]
        sun.az += force[2]

    sim.additional_forces = apply
    rows = [vectors(sim)]
    for target in times[1:]:
        index = np.searchsorted(edges[1:],target,side="left")
        force[:] = controls[index]*YEAR**2/AU
        sim.integrate(target)
        rows.append(vectors(sim))
    return np.array(rows)


def rotate(state, dv, speed):
    rotation = Rotation.from_rotvec(-1.5*dv/speed)
    e, j = state
    plus = rotation.apply(j+e)
    minus = rotation.inv().apply(j-e)
    return np.stack([(plus-minus)/2,(plus+minus)/2])


def exact_profile(state,times,edges,controls,speed):
    rows = []
    for index, acceleration in enumerate(controls):
        lo,hi = edges[index:index+2]
        use = (times >= lo) & ((times < hi) if index < len(controls)-1 else (times <= hi))
        rows.extend(rotate(state,acceleration*(t-lo)*YEAR,speed) for t in times[use])
        state = rotate(state,acceleration*(hi-lo)*YEAR,speed)
    return np.array(rows)


def as_complex(history):
    xy = history[...,0]+1j*history[...,1]
    normal = history[:,:,1,:]
    tilt = np.arccos(np.clip(normal[:,:,2]/np.linalg.norm(normal,axis=-1),-1,1))
    return np.concatenate([xy[:,:,0],tilt*np.exp(1j*np.angle(xy[:,:,1]))],axis=1)


def run():
    acceleration = 1e-8
    axis = direction(-42.6)
    t, edges = grids(.004,True,161)
    commands = acceleration*np.array([axis,-axis])
    step = .012
    planets = range(8)
    cart_zero = integrate(planets,t*1e6,edges*1e6,commands*0,step)
    cart_fired = integrate(planets,t*1e6,edges*1e6,commands,step)
    nbody_zero, nbody_fired = map(as_complex,(cart_zero,cart_fired))
    numerical = nbody_fired-nbody_zero
    secular = pieces(t,edges,commands/UNIT)-free(t)
    error = abs(numerical-secular)
    peak_n, peak_s = abs(numerical).max(axis=0), abs(secular).max(axis=0)
    fine_zero = as_complex(integrate(planets,t*1e6,edges*1e6,commands*0,step/2))
    fine_fired = as_complex(integrate(planets,t*1e6,edges*1e6,commands,step/2))
    fine_delta = fine_fired-fine_zero
    step_difference = abs(fine_delta-numerical).max(axis=0)
    print("Step-halving peak differences:", step_difference, flush=True)
    fig, panels = plt.subplots(2,2,figsize=(10,7),sharex=True,layout="constrained")
    for column, planet in enumerate([2,7]):
        for row in (0,1):
            idx = planet+8*row
            fac = 1 if row==0 else 180/np.pi
            ax = panels[row,column]
            ax.plot(t*1000,abs(numerical[:,idx])*fac,label="REBOUND",lw=2)
            ax.plot(t*1000,abs(secular[:,idx])*fac,"--",label="LL + Stark")
            ax.axvline(edges[1]*1000,color=".6",ls=":")
            ax.set(title=NAMES[planet],ylabel="|Δe vector|" if row==0 else "Plane change (deg)")
    panels[0,0].legend()
    fig.supxlabel("Elapsed time (kyr)")
    fig.savefig(OUT/"nbody.png",dpi=170)
    plt.close(fig)

    # Equal net impulses, a different amplitude history, and a signed reversal.
    t_year = np.linspace(0.,4000.,201)
    edges_year = np.array([0.,2000.,4000.])
    profiles = dict(flat=acceleration*np.array([axis,axis]),
                    frontloaded=acceleration*np.array([1.5*axis,.5*axis]),
                    echo=acceleration*np.array([axis,-axis]))
    isolated = {}
    fig, ax = plt.subplots(figsize=(8,4),layout="constrained")
    for label, profile in profiles.items():
        observed = integrate([7],t_year,edges_year,profile,.15)[:,0]
        initial = observed[0]
        exact = exact_profile(initial,t_year,edges_year,profile,SPEED[7])
        isolated[label] = dict(peak_e_error=np.linalg.norm(observed[:,0]-exact[:,0],axis=1).max(),
                               peak_j_error=np.linalg.norm(observed[:,1]-exact[:,1],axis=1).max(),
                               endpoint_e=observed[-1,0].tolist(),
                               endpoint_j=observed[-1,1].tolist(),
                               endpoint_e_error=np.linalg.norm(observed[-1,0]-exact[-1,0]),
                               theoretical_peak_e_change=np.linalg.norm(exact[:,0]-initial[0],axis=1).max(),
                               theoretical_endpoint=exact[-1].tolist(),
                               nbody_endpoint_e_change=np.linalg.norm(observed[-1,0]-initial[0]))
        line, = ax.plot(t_year/1000,np.linalg.norm(exact[:,0]-initial[0],axis=1),label=label)
        ax.plot(t_year[::8]/1000,np.linalg.norm(observed[::8,0]-initial[0],axis=1),
                ".",color=line.get_color(),ms=3)
    ax.axvline(2,color=".6",ls=":")
    ax.set(xlabel="Elapsed time (kyr)",ylabel="|Δe vector|, isolated Neptune")
    ax.legend(title="Exact secular curves, REBOUND dots")
    fig.savefig(OUT/"echo.png",dpi=170)
    plt.close(fig)
    equality = np.linalg.norm(np.subtract(isolated["flat"]["theoretical_endpoint"],
                                          isolated["frontloaded"]["theoretical_endpoint"]))
    assert equality < 1e-13
    echo_roundoff = np.linalg.norm(np.subtract(isolated["echo"]["theoretical_endpoint"],
                                               vectors_for_initial()))
    assert echo_roundoff < 1e-13
    assert max(x["peak_e_error"] for x in isolated.values()) < .004
    state = vectors_for_initial()
    loop = []
    for eps in (.04,.02,.01,.005):
        a, b = eps*direction(0), eps*direction(90)
        final = state.copy()
        for phase in (a,b,-a,-b):
            final = rotate(final,phase*SPEED[7]/1.5,SPEED[7])
        delta = final-state
        predicted = np.cross(np.cross(b,a),state)
        loop.append(dict(angle_per_leg=eps, e_residual=np.linalg.norm(delta[0]),
                         j_residual=np.linalg.norm(delta[1]), leading_e=np.linalg.norm(predicted[0]),
                         leading_j=np.linalg.norm(predicted[1]),
                         expansion_error=np.linalg.norm(delta-predicted)))
    # Independent ODE integration of the two vector equations.
    def rhs(_, values):
        e,j = values.reshape(2,3)
        return np.r_[-np.cross(axis,j),-np.cross(axis,e)]
    ode = solve_ivp(rhs,[0,.2],state.ravel(),rtol=1e-11,atol=1e-13).y[:,-1].reshape(2,3)
    rotation_error = np.max(abs(ode-rotate(state,axis*.2*SPEED[7]/1.5,SPEED[7])))
    assert rotation_error < 1e-10
    # Near-threshold test over one of Earth's faster apsidal cycles.
    longer_t, longer_edges = grids(.08,True,201)
    longer_commands = 3.2e-11*np.array([axis,-axis])
    longer_base = as_complex(integrate(planets,longer_t*1e6,longer_edges*1e6,longer_commands*0,.02))
    longer_forced = as_complex(integrate(planets,longer_t*1e6,longer_edges*1e6,longer_commands,.02))
    longer_model = pieces(longer_t,longer_edges,longer_commands/UNIT)
    longer_ref = free(longer_t)
    longer_error = abs((longer_forced-longer_base)-(longer_model-longer_ref))
    longer = dict(duration_kyr=80, acceleration=3.2e-11, step_yr=.02,
                  nbody=report_peaks(longer_forced,longer_base),
                  secular=report_peaks(longer_model,longer_ref),
                  max_error=longer_error.max(axis=0).tolist())
    result = dict(rebound_version=rebound.__version__, acceleration=acceleration, step_yr=step,
                  isolated=isolated, equal_impulse_secular_endpoint_error=equality,
                  equal_impulse_nbody_e_endpoint_difference=np.linalg.norm(
                      np.subtract(isolated["flat"]["endpoint_e"],isolated["frontloaded"]["endpoint_e"])),
                  exact_echo_roundoff=echo_roundoff, noncollinear_loop=loop, rotation_ode_error=rotation_error,
                  nbody_peak=report_peaks(nbody_fired,nbody_zero),
                  secular_peak=report_peaks(secular,np.zeros_like(secular)),
                  peak_abs_error=error.max(axis=0).tolist(),
                  rms_error=np.sqrt(np.mean(error**2,axis=0)).tolist(), longer=longer,
                  peak_nbody_step_halving_error=step_difference.tolist(),
                  nbody_peak_e_epoch_kyr=(1000*t[np.argmax(abs(numerical[:,:8]),axis=0)]).tolist(),
                  secular_peak_e_epoch_kyr=(1000*t[np.argmax(abs(secular[:,:8]),axis=0)]).tolist())
    (OUT/"validation.json").write_text(json.dumps(result,indent=2)+"\n")
    lines = ["| Planet | Peak Δe N-body | Peak Δe LL | Max vector e error | "
             "Peak tilt N-body | Peak tilt LL | Max tilt vector error |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for j,name in enumerate(NAMES):
        lines.append(f"| {name} | {peak_n[j]:.5g} | {peak_s[j]:.5g} | {error[:,j].max():.4g} | "
                     f"{np.rad2deg(peak_n[j+8]):.4g}° | {np.rad2deg(peak_s[j+8]):.4g}° | "
                     f"{np.rad2deg(error[:,j+8].max()):.4g}° |")
    (OUT/"validation.md").write_text("\n".join(lines)+"\n")


def vectors_for_initial():
    sim = rebound.Simulation()
    sim.G = GM*YEAR**2/AU**3
    sim.add(m=1)
    add_planet(sim,7)
    return vectors(sim)[0]


if __name__ == "__main__":
    run()
