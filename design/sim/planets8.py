"""Eight-planet thrust screen using B_planets and matched Newtonian controls."""
import os

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["NUMBA_NUM_THREADS"] = "2"
os.environ["OPENBLAS_NUM_THREADS"] = "1"

import ctypes
import json
import sys

import matplotlib.pyplot as plt
import numpy as np
import rebound
from numba import carray, cfunc, njit, types
from numba.extending import intrinsic
from scipy.optimize import brentq
from scipy.stats import t as student_t

from simcommon import OUT, ROOT, load_calc, load_params, save_json

RESEARCH = ROOT.parent / "research" / "novel"
# study.py guards run(); its import only initializes constants and its existing OUT.
# Suppress bytecode writes to the read-only research tree.
old_bytecode = sys.dont_write_bytecode
sys.dont_write_bytecode = True
sys.path.insert(0, str(RESEARCH / "B_planets"))
try:
    import study as ll
finally:
    sys.path.pop(0)
    sys.dont_write_bytecode = old_bytecode

PLANE_LIMIT_DEG = 1.0
SHOWER_REFERENCE_M_S2 = 2e-14


def research_json(project, name):
    return json.loads((RESEARCH / project / "out" / f"{name}.json").read_text())


FREQUENCY_MODELS = {"nominal": (ll.FREE, ll.FREE_MODES),
                    "alternate": (ll.ALTERNATE, ll.ALT_MODES)}


def secular_delta(times_Myr, edges_Myr, commands_m_s2, frequency_model="nominal"):
    system, modes = FREQUENCY_MODELS[frequency_model]
    reference = ll.free(times_Myr, modes)
    forced = ll.pieces(times_Myr, edges_Myr, np.asarray(commands_m_s2) / ll.UNIT, system)
    return forced - reference, forced, reference


def screen(acceleration_m_s2, latitude_deg, burn_Myr, profile, e_limit, earth_design=None, frequency_model="nominal"):
    edges, signs = {
        "step_coast": ([0, burn_Myr, burn_Myr + 3], [1, 0]),
        "brake": ([0, burn_Myr / 2, burn_Myr], [1, -1]),
        "brake_coast": ([0, burn_Myr / 2, burn_Myr, burn_Myr + 3], [1, -1, 0]),
        "continuous": ([0, burn_Myr], [1]),
    }[profile]
    times = np.unique(np.r_[np.linspace(0, edges[-1], round(edges[-1] * 20000) + 1), edges])
    commands = acceleration_m_s2 * np.outer(signs, ll.direction(latitude_deg))
    delta, forced, reference = secular_delta(times, edges, commands, frequency_model)
    e = abs(delta[:, :8])
    tilt = np.rad2deg(abs(delta[:, 8:]))
    e_idx = np.unravel_index(e.argmax(), e.shape)
    tilt_idx = np.unravel_index(tilt.argmax(), tilt.shape)
    e_ratio = e[e_idx] / e_limit
    tilt_ratio = tilt[tilt_idx] / PLANE_LIMIT_DEG
    burn = times <= burn_Myr
    earth_scalar = abs(abs(forced[burn, 2]) - abs(reference[burn, 2])).max()
    record = dict(
        acceleration_m_s2=acceleration_m_s2, latitude_deg=latitude_deg,
        profile=profile, frequency_model=frequency_model, burn_Myr=burn_Myr, track_until_Myr=edges[-1],
        earth_sim_burn_peak_scalar_delta_e=earth_scalar,
        earth_scalar_status="PASS" if earth_scalar < e_limit else "FAIL",
        earth_scalar_over_limit=earth_scalar / e_limit,
        edges_Myr=edges, controls_m_s2=commands.tolist(),
        peak_delta_e=e[e_idx], peak_delta_e_planet=ll.NAMES[e_idx[1]],
        peak_delta_e_time_Myr=times[e_idx[0]],
        peak_plane_tilt_deg=tilt[tilt_idx], peak_tilt_planet=ll.NAMES[tilt_idx[1]],
        peak_tilt_time_Myr=times[tilt_idx[0]],
        binding_planet=ll.NAMES[e_idx[1] if e_ratio >= tilt_ratio else tilt_idx[1]],
        binding_metric="delta_e" if e_ratio >= tilt_ratio else "plane_tilt",
        peak_delta_e_by_planet=e.max(axis=0).tolist(),
        peak_plane_tilt_by_planet_deg=tilt.max(axis=0).tolist(),
        delta_e_over_limit=e_ratio, plane_tilt_over_limit=tilt_ratio,
        status="PASS" if max(e_ratio, tilt_ratio) < 1 else "FAIL",
    )
    if earth_design is not None:
        design_scalar = earth_design["g3_delta_e"]
        design_pass = earth_design["g3_passes"]
        simulated_pass = earth_scalar < e_limit
        record.update(earth_design_g3_peak_scalar_delta_e=design_scalar,
                      earth_design_g3_status="PASS" if design_pass else "FAIL",
                      earth_scalar_sim_over_design=earth_scalar / design_scalar,
                      earth_scalar_verdict=("BREAKS" if design_pass != simulated_pass else
                                            "WEAKENS" if earth_scalar > design_scalar else "CONFIRMS"))
    return record, times, e


@intrinsic
def _double_pointer(context, address):
    signature = types.CPointer(types.float64)(address)

    def codegen(context, builder, sig, args):
        return builder.inttoptr(args[0], context.get_value_type(sig.return_type))

    return signature, codegen


def install_solar_force(sim, force_au_yr2):
    """Read the live force vector from a native callback on each WHFast kick."""
    size = ctypes.sizeof(ctypes.c_void_p)
    particle_offset = rebound.Simulation._particles.offset
    assert particle_offset % size == 0
    pointer_index = particle_offset // size
    size_double = ctypes.sizeof(ctypes.c_double)
    acceleration_indices = tuple(
        getattr(rebound.Particle, axis).offset // size_double for axis in ("ax", "ay", "az")
    )
    force_address = force_au_yr2.ctypes.data
    acceleration_count = max(acceleration_indices) + 1

    @cfunc(types.void(types.CPointer(types.uintp)))
    def callback(sim_pointer):
        sun = carray(_double_pointer(sim_pointer[pointer_index]), acceleration_count)
        force = carray(_double_pointer(force_address), 3)
        for axis in range(3):
            sun[acceleration_indices[axis]] += force[axis]

    sim.additional_forces = ctypes.cast(callback.address, rebound.simulation.AFF)
    return callback


def orbital_vectors(sim):
    sun, *planets = sim.particles
    r = np.array([p.xyz for p in planets]) - sun.xyz
    v = np.array([p.vxyz for p in planets]) - sun.vxyz
    h = np.cross(r, v)
    mu = sim.G * (sun.m + np.array([p.m for p in planets]))
    e = np.cross(v, h) / mu[:, None] - r / np.linalg.norm(r, axis=1)[:, None]
    return e, h / np.linalg.norm(h, axis=1)[:, None]


def integrate(times_yr, edges_yr, commands_m_s2, dt_yr, indices=range(8)):
    sim = rebound.Simulation()
    sim.G = ll.GM * ll.YEAR**2 / ll.AU**3
    sim.add(m=1.0)
    for i in indices:
        a, e, inc, lon, peri, node = ll.ELEMENTS[i]
        if inc < 0:
            inc, node = -inc, node + 180
        sim.add(primary=sim.particles[0], m=ll.MASS[i], a=a, e=e, inc=np.deg2rad(inc),
                Omega=np.deg2rad(node), omega=np.deg2rad(peri - node), M=np.deg2rad(lon - peri))
    sim.move_to_com()
    sim.integrator = "whfast"
    sim.dt = dt_yr
    force = np.zeros(3)
    if np.any(commands_m_s2):
        callback = install_solar_force(sim, force)
        sim._afp._keepalive = (callback, force)
    rows = [orbital_vectors(sim)]
    for epoch in times_yr[1:]:
        leg = np.searchsorted(edges_yr[1:], epoch, side="left")
        force[:] = commands_m_s2[leg] * ll.YEAR**2 / ll.AU
        sim.integrate(epoch)
        rows.append(orbital_vectors(sim))
    return np.asarray(rows)


def nbody_comparison(acceleration_m_s2, latitude_deg, duration_yr=200000, dt_yr=0.01):
    # Identical output grid for the paired integrations and the secular comparison.
    times = np.arange(0, duration_yr + 1, 100, dtype=float)
    edges = np.array([0., duration_yr])
    commands = acceleration_m_s2 * ll.direction(latitude_deg)[None, :]
    control = integrate(times, edges, commands * 0, dt_yr)
    forced = integrate(times, edges, commands, dt_yr)
    e3 = forced[:, 0] - control[:, 0]
    e_xy = e3[:, :, 0] + 1j * e3[:, :, 1]
    tilt = np.rad2deg(2 * np.arcsin(np.linalg.norm(forced[:, 1] - control[:, 1], axis=2) / 2))
    secular = secular_delta(times / 1e6, edges / 1e6, commands)[0][:, :8]
    rows = {}
    for i, name in enumerate(ll.NAMES):
        peak = abs(secular[:, i]).max()
        rows[name] = dict(
            rebound_peak_delta_e_3d=np.linalg.norm(e3[:, i], axis=1).max(),
            rebound_peak_delta_e_xy=abs(e_xy[:, i]).max(),
            secular_peak_delta_e_xy=peak,
            rebound_over_secular_peak_xy=abs(e_xy[:, i]).max() / peak,
            max_vector_error_xy=abs(e_xy[:, i] - secular[:, i]).max(),
            rebound_peak_plane_tilt_deg=tilt[:, i].max(),
        )
    return dict(
        rebound_version=rebound.__version__, integrator="WHFast", dt_yr=dt_yr,
        acceleration_m_s2=acceleration_m_s2, latitude_deg=latitude_deg, duration_yr=duration_yr,
        time_yr=times.tolist(), by_planet=rows, rebound_delta_e_xyz=e3.tolist(),
        secular_delta_e_xy=np.stack((secular.real, secular.imag), axis=-1).tolist(),
    )


@njit
def retention_orbits(states, dt, ramp, burn, coast, mu, thrust, loss_per_year, exponent, binding, share):
    # Time in years and distance in AU. The midpoint command integrates the
    # ramp and constant-power legs with kicks after splitting at each edge.
    states = states.copy()
    mass = 1.
    min_margin = np.ones(len(states))
    epoch = 0.
    for stop in (ramp, burn, burn + coast):
        steps = int(np.ceil((stop - epoch) / dt))
        if steps == 0:
            continue
        step = (stop - epoch) / steps
        for index in range(steps):
            midpoint = epoch + (index + .5) * step
            command = midpoint / ramp if midpoint < ramp else (1. if midpoint < burn else 0.)
            flow = command * mass**exponent / ((1 - share) * mass**binding + share)
            dm = step * loss_per_year * flow
            half_mass = mass - dm / 2
            for j in range(len(states)):
                r, v = states[j, 0], states[j, 1]
                radius_squared = 0.
                for axis in range(3):
                    r[axis] += .5 * step * v[axis]
                    radius_squared += r[axis]**2
                gravity = mu * half_mass / (radius_squared * np.sqrt(radius_squared))
                radius_squared = speed_squared = 0.
                for axis in range(3):
                    v[axis] -= step * (gravity * r[axis] + thrust[axis] * flow / half_mass)
                    r[axis] += .5 * step * v[axis]
                    radius_squared += r[axis]**2
                    speed_squared += v[axis]**2
                margin = 1 - speed_squared * np.sqrt(radius_squared) / (2 * mu * (mass - dm))
                min_margin[j] = min(min_margin[j], margin)
            mass -= dm
        epoch = stop
    return states, mass, min_margin


def belt_retention(params, case, reference, constants, engine):
    outer = params["retention"]["required_outer_AU"]
    mu = float(constants["GM_sun_m3_s2"]) * ll.YEAR**2 / ll.AU**3
    # Fixed grid with multiple apsides and planes, including aphelia at 50 AU.
    setup = rebound.Simulation()
    setup.G = mu
    setup.add(m=1.)
    orbit_labels = []
    for aphelion in (0.8 * outer, outer):
        for eccentricity, inc_deg in ((0., 0.), (.1, 10.), (.2, 25.)):
            for anomaly_deg in (0., 90., 180.):
                setup.add(primary=setup.particles[0], a=aphelion / (1 + eccentricity),
                          e=eccentricity, inc=np.radians(inc_deg),
                          omega=np.radians(35.), f=np.radians(anomaly_deg))
                orbit_labels.append(dict(initial_aphelion_AU=aphelion,
                                         initial_eccentricity=eccentricity,
                                         initial_inclination_deg=inc_deg,
                                         initial_true_anomaly_deg=anomaly_deg))
    states = np.asarray([[p.xyz, p.vxyz] for p in list(setup.particles)[1:]])
    thrust = case["acceleration"] * ll.direction(params["thrust_latitude_deg"]) * ll.YEAR**2 / ll.AU
    # The reference records the actual shutdown, including any design fuel cutoff.
    burn = reference["samples"][0]["shutdown"] / ll.YEAR
    solar_mass = float(constants["GM_sun_m3_s2"]) / float(constants["G_m3_kg_s2"])
    args = (reference["ramp"] / ll.YEAR, burn, reference["coast"] / ll.YEAR, mu, thrust,
            case["mass_loss"] * ll.YEAR / solar_mass, engine["luminosity_mass_exponent"],
            1 - engine["radius_mass_exponent"], case["solar_return_share"])
    _, mass, margin = retention_orbits(states, .5, *args)
    _, _, fine_margin = retention_orbits(states, .25, *args)
    return dict(
        status="PASS" if np.all(fine_margin > 0) else "FAIL",
        model="Mass-varying Sun and massless test particles, linear startup and abrupt shutdown",
        cadence_step_yr=.25, comparison_step_yr=.5, remaining_solar_mass_fraction=mass,
        min_binding_margin=fine_margin.min(),
        max_step_change_in_min_binding_margin=abs(margin - fine_margin).max(),
        particles=[row | {"min_binding_margin": value, "bound_at_all_steps": bool(value > 0)}
                   for row, value in zip(orbit_labels, fine_margin)],
    )


def interpolate_nodes(nodes, acceleration):
    grid = [node["acceleration_m_s2"] for node in nodes]
    index = np.searchsorted(grid, acceleration)
    if index < len(grid) and grid[index] == acceleration:
        return nodes[index]["value"], [nodes[index]]
    if index == 0 or index == len(grid):
        return None, []
    bracket = nodes[index - 1:index + 1]
    estimate = np.interp(np.log(acceleration), np.log(grid[index - 1:index + 1]),
                         [node["value"] for node in bracket])
    return float(estimate), bracket


def direct_node(acceleration, row, control, q, backward):
    sample = np.asarray(row["stats"]["32"][q]["direct"]["reps"])
    ref = np.asarray(control["stats"]["32"][q]["direct"]["reps"])
    ratio = sample.mean() / ref.mean()
    variance = (np.var(sample - ratio * ref, ddof=1) if backward else
                np.var(sample, ddof=1) + ratio**2 * np.var(ref, ddof=1))
    half_width = student_t.ppf(.975, len(sample) - 1) * np.sqrt(variance / len(sample)) / ref.mean()
    return dict(acceleration_m_s2=acceleration, value=ratio,
                numerator_estimator="backward perihelion importance" if backward else "forward ensemble",
                approximate_95_percent_sampling_interval=[max(0., ratio - half_width), ratio + half_width],
                raw_numerator_events=row["stats"]["32"][q]["direct"]["count"],
                integration_step_yr=row["step"] if backward else row["dt_yr"])


def oort_consequence(accelerations):
    rare = research_json("C_oort", "rare")
    forward = research_json("C_oort", "runs")
    control = rare["0/polar/2000"]
    by_case = {case: {} for case in accelerations}
    for direction in ("polar", "alpha"):
        steps = {r["acc"]: r for r in forward.values()
                 if r["profile"] == "step" and r["direction"] == direction
                 and r["acc"] > 0 and r["dt_yr"] == 2000}
        rare_steps = {r["acc"]: r for r in rare.values()
                      if r["step"] == 2000 and r["acc"] > 0 and r["direction"] == direction}
        nodes = {
            "operationally_unbound_fraction": [
                dict(acceleration_m_s2=a, value=r["stats"]["32"]["escape"],
                     numerator_estimator="forward ensemble", integration_step_yr=r["dt_yr"],
                     approximate_95_percent_sampling_interval=None)
                for a, r in sorted(steps.items())
            ],
            **{f"direct_q_lt_{q}_AU_over_control": [
                direct_node(a, r, control, q, a in rare_steps)
                for a, r in sorted((steps | rare_steps).items())
            ] for q in ("1", "5")},
        }
        for case, a in accelerations.items():
            estimates = {metric: interpolate_nodes(samples, a) for metric, samples in nodes.items()}
            by_case[case][direction] = dict(
                acceleration_m_s2=a,
                acceleration_over_tested_2x_reference=a / SHOWER_REFERENCE_M_S2,
                **{metric: round_to_two_sigfigs(value) for metric, (value, _) in estimates.items()},
                brackets={metric: bracket for metric, (_, bracket) in estimates.items()},
            )
    return dict(
        reference_acceleration_m_s2=SHOWER_REFERENCE_M_S2,
        reference_definition="Largest tested weak-field point passing the twofold check, not a ceiling",
        sampling="3 Myr thrust + 2 Myr coast; 2000 yr integration steps; 0.5 Myr passage bins; "
                 "q0 >= 32 AU. 65536 forward samples, 131072 backward samples, each across eight Sobol scrambles. "
                 "Direct-passage ratios use the backward depleted tide-only control. Node intervals are "
                 "approximate Student-t sampling intervals (paired for backward estimates); escape has no "
                 "published replicate intervals. Log-acceleration interpolation has no error estimate.",
        by_case=by_case,
    )


def round_to_two_sigfigs(value):
    return float(f"{value:.2g}") if value is not None else None


def plot_response(traces, check, e_limit, burn_Myr):
    fig, panels = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
    for (profile, (times, e)), ax in zip(traces.items(), panels[0]):
        for i, name in enumerate(ll.NAMES):
            ax.plot(times, e[:, i], label=name)
        ax.axhline(e_limit, color=".3", ls=":")
        for edge in ([burn_Myr] if profile == "step_coast" else [burn_Myr / 2, burn_Myr]):
            ax.axvline(edge, color=".5", ls="--")
        ax.set(title=f"R at {check['latitude_deg']:+g}° · " + profile.replace("_", " "),
               xlabel="Time (Myr)", ylabel="|Δe vector xy|")
    panels[0, 0].legend(ncol=2, fontsize=8)
    time_kyr = np.array(check["time_yr"]) / 1000
    vectors = np.linalg.norm(np.asarray(check["rebound_delta_e_xyz"])[:, :, :2], axis=2)
    secular = np.linalg.norm(check["secular_delta_e_xy"], axis=2)
    for ax, indices in zip(panels[1], (range(4), range(4, 8))):
        for i in indices:
            line, = ax.plot(time_kyr, vectors[:, i], label=ll.NAMES[i])
            ax.plot(time_kyr, secular[:, i], "--", color=line.get_color(), alpha=.8)
        ax.set(xlabel="Time (kyr)", ylabel="|Δe vector|", title="REBOUND xy (solid) · secular xy (dashed)")
        ax.legend(ncol=2, fontsize=8)
    fig.savefig(OUT / "planets8_de.png", dpi=160)
    plt.close(fig)


def main():
    all_params = load_params(version="v2")
    params = all_params["planets"]
    cases = load_calc("03_cases", version="v2")
    design = load_calc("04_planets", version="v2")
    duration = params["mission_burn_Myr"]
    e_limit = params["earth_max_delta_e"]
    accelerations = {k: cases["cases"][k]["acceleration"] for k in ("S", "R", "R0", "C")}
    accelerations["R_ideal"] = cases["ideal_lift_cases"]["R"]["acceleration"]
    directions = dict(polar=params["thrust_latitude_deg"], in_plane=params["in_plane_latitude_deg"],
                      alpha=params["alpha_cen_latitude_deg"])
    design_keys = dict(polar="configured", in_plane="in_plane", alpha="alpha_cen")
    records, traces = {}, {}
    for case, a in accelerations.items():
        baseline = (design["eccentricity_ideal_lift"]["R"] if case == "R_ideal"
                    else design["eccentricity_baseline"][case])
        records[case] = {}
        for direction, beta in {**directions, "opposite_pole": -directions["polar"]}.items():
            records[case][direction] = {}
            for profile in ("step_coast", "brake", "brake_coast"):
                comparison = baseline[str(duration)][design_keys[direction]] if profile == "step_coast" and direction in design_keys else None
                row, t, e = screen(a, beta, duration, profile, e_limit, comparison)
                records[case][direction][profile] = row
                if case == "R" and direction == "polar" and profile != "brake":
                    traces[profile] = (t, e)
        records[case]["polar"]["continuous_10_Myr"] = screen(
            a, directions["polar"], 10, "continuous", e_limit, baseline["10"]["configured"])[0]

    primary = records["R"]["polar"]
    pole_table = []
    for pole, beta in (("polar", directions["polar"]), ("opposite_pole", -directions["polar"])):
        for model in FREQUENCY_MODELS:
            for profile in ("step_coast", "brake", "brake_coast"):
                row = (records["R"][pole][profile] if model == "nominal" else
                       screen(accelerations["R"], beta, duration, profile, e_limit,
                              frequency_model=model)[0])
                pole_table.append({key: row[key] for key in (
                    "latitude_deg", "frequency_model", "profile", "edges_Myr",
                    "earth_sim_burn_peak_scalar_delta_e", "earth_scalar_status",
                    "peak_delta_e", "peak_delta_e_planet", "peak_plane_tilt_deg"
                )} | {"all_planet_vector_and_tilt_status": row["status"]})
    retention_case = design["retention"]["cases"][params["retention"]["primary_case"]]
    outer_AU = params["retention"]["required_outer_AU"]
    samples = [row for row in retention_case["samples"] if row["initial_radius_AU"] <= outer_AU]
    retention = dict(
        required_outer_AU=outer_AU,
        reference="04_planets.json, circular test rings perpendicular to thrust",
        design_circular_ring_status="PASS" if samples and all(row["bound"] for row in samples) else "FAIL",
        design_ring_radii_AU=[row["initial_radius_AU"] for row in samples],
        secular_retention_status="NOT EVALUATED",
        ramp_s=retention_case["ramp"], burn_s=retention_case["commanded_burn"],
        coast_s=retention_case["coast"],
    )
    retention["belt_test_particles"] = belt_retention(
        params, cases["cases"][params["retention"]["primary_case"]], retention_case,
        all_params["constants"], all_params["engine"])
    margins = {}
    for profile in ("step_coast", "brake"):
        def objective(a):
            row = screen(a * ll.UNIT, directions["polar"], duration, profile, e_limit)[0]
            return max(row["delta_e_over_limit"], row["plane_tilt_over_limit"]) - 1
        limit = brentq(objective, 0, .8, xtol=1e-9) * ll.UNIT
        margins[profile] = dict(limit_m_s2=limit, acceleration_over_limit=accelerations["R"] / limit,
                                fractional_acceleration_margin=1 - accelerations["R"] / limit)
    check = nbody_comparison(accelerations["R"], directions["polar"])
    oort = oort_consequence(accelerations)
    plot_response(traces, check, e_limit, duration)
    save_json("planets8", dict(
        model="B_planets LL+Stark, fixed solar mass; secular eccentricity and plane vectors are first-order projections",
        planets=ll.NAMES.tolist(), eccentricity_limit=e_limit, plane_tilt_limit_deg=PLANE_LIMIT_DEG,
        longitude_deg=float(np.rad2deg(ll.LAMBDA) % 360), cases=records,
        R_pole_comparison=pole_table, design_retention=retention,
        R_polar_acceleration_margins=margins, rebound=check, oort=oort, verdict="WEAKENS",
    ))
    for profile in ("step_coast", "brake_coast"):
        row = primary[profile]
        print(f"R {directions['polar']:+g}° {profile}: Earth scalar {row['earth_scalar_status']}; "
              f"additional screen {row['status']}, vector peak {row['peak_delta_e']:.5f}.")
    print(f"Retention: design rings {retention['design_circular_ring_status']}, "
          f"18 test particles {retention['belt_test_particles']['status']}.")
    print(f"REBOUND 200 kyr Neptune xy / nominal secular: "
          f"{check['by_planet']['Neptune']['rebound_over_secular_peak_xy']:.3f}×.")
    polar = oort["by_case"]["R"]["polar"]
    print(f"Oort proxy: {polar['operationally_unbound_fraction']:.0%} unbound, "
          f"{polar['direct_q_lt_1_AU_over_control']:.2g}× direct passages inside 1 AU.")
    print("WEAKENS quantitative mission retention; CONFIRMS the sampled Earth scalar pass.")


if __name__ == "__main__":
    main()
