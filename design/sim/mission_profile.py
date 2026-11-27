"""Thrust limits and displacement in the eight-planet LL+Stark screen."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path

import planets8 as p
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq
from scipy.fft import dct
from scipy.special import factorial

ll = p.ll
MARGIN = .7
LIMITS = np.repeat([.01, ll.LIMIT_I], 8)
LY = ll.C * ll.YEAR
OUT = Path(__file__).resolve().parent / "out"
ALPHA = ll.direction(-42.6)
POLE = ll.POLE
TARGET_LY = 4.37  # B_planets fixed displacement benchmark
AKESON_DISTANCE_LY = 1.3319 * (648000 / np.pi) * ll.AU / LY
CADENCE = .003  # Myr, corrected by the curvature bound
RAMP_STEP = .005
SEARCH_NODES = 3
VERIFY_NODES = (11, 17, 25)
VERIFY_RAMP_STEP = .001
WEIGHT = np.tile(np.sqrt(ll.A[0] / ll.A[:, 0]), 2)


@lru_cache(maxsize=None)
def frequency_cases(nodes, chebyshev=False):
    cases = []
    for name, (system, _) in p.FREQUENCY_MODELS.items():
        freq, basis, inverse = ll.modes(system[:8, :8])
        g8 = freq.argmin()
        period = 2 * np.pi / freq[g8]
        shifts = np.linspace(-.02, .02, nodes) if nodes > 1 else [0.]
        if chebyshev:
            shifts = .02 * np.cos(np.linspace(0, np.pi, nodes))
        for shift in shifts:
            perturbed = system.copy()
            perturbed[:8, :8] += shift * freq[g8] * np.outer(basis[:, g8], inverse[g8]).real
            cases.append((name, float(shift), period, perturbed, ll.modes(perturbed)))
    return cases


def ramp_value(t, burn, ramp, shape="linear"):
    """Dimensionless amplitude at local time t, with ramp in Myr per edge."""
    t = np.asarray(t)
    if ramp == 0:
        return ((t >= 0) & (t < burn)).astype(float)
    x = np.clip(np.minimum(t, burn - t) / ramp, 0., 1.)
    return x if shape == "linear" else .5 * (1 - np.cos(np.pi * x))


def pulse(start, burn, axis, ramp=0., shape="linear"):
    if not 0 <= ramp <= burn / 2:
        raise ValueError("Each ramp must fit inside half of the pulse")
    return (start, start + burn, np.asarray(axis), ramp, shape)


def legs(pulses, ramp_step=RAMP_STEP):
    """Constant vectors for the plateau and cell means for the ramps."""
    result = []
    stop = 0.
    for start, end, axis, ramp, shape in pulses:
        if start > stop + 1e-12:
            result.append((stop, start, np.zeros(3)))
        if ramp:
            steps = int(np.ceil(ramp / ramp_step))
            edges = np.unique(np.r_[np.linspace(start, start + ramp, steps + 1),
                                    np.linspace(end - ramp, end, steps + 1)])
        else:
            edges = [start, end]
        for lo, hi in zip(edges[:-1], edges[1:]):
            if hi - lo > 1e-12:
                value = ramp_value((lo + hi) / 2 - start, end - start, ramp, shape)
                if ramp and shape == "cosine" and (hi <= start + ramp + 1e-12 or lo >= end - ramp - 1e-12):
                    value = .5 + (value - .5) * np.sinc((hi - lo) / (2 * ramp))
                result.append((lo, hi, value * axis))
        stop = end
    return result


def propagate(times, initial, modal, force=None):
    freq, basis, inverse = modal
    angle = 1j * times[:, None] * freq
    state = np.exp(angle) * (inverse @ initial)
    if force is not None:
        integral = np.broadcast_to(times[:, None], angle.shape).astype(complex).copy()
        np.divide(np.expm1(angle), 1j * freq, out=integral, where=abs(freq) > 1e-13)
        state += integral * (inverse @ force)
    return state @ basis.T


def response(history, scale, system, free, cadence=CADENCE, coast=True, bounded=True, trace=False):
    """Peak by component, in native eccentricity and inclination units.

    scale is in B_planets units. Coast uses a modal triangle bound for all t.
    """
    initial = reference = ll.INITIAL.copy()
    peak = np.zeros(16)
    errors = np.zeros(16)
    traces = []
    free_f, free_basis, free_inv = free
    free_curvature = abs(free_basis) @ abs(free_f**2 * (free_inv @ reference))
    modal_cache = {}
    for start, stop, vector in history:
        ax, ay, az = vector * scale
        if az not in modal_cache:
            coupled = -ll.D * az
            modal_cache[az] = ll.modes(system + np.block([[ll.D*0, coupled], [coupled, ll.D*0]])) if az else free
        modal = modal_cache[az]
        force = 1j * np.r_[ll.K * (ax + 1j * ay), np.zeros(8)]
        duration = stop - start
        t = np.linspace(0, duration, int(np.ceil(duration / cadence)) + 1)
        forced = propagate(t, initial, modal, force if (ax or ay) else None)
        control = propagate(t, reference, free)
        delta = forced - control
        if trace:
            traces.append(delta)
        local = abs(delta).max(axis=0)
        if bounded:
            freq, basis, inverse = modal
            if not np.any(vector):
                curvature = abs(basis) @ abs(freq**2 * (inverse @ (initial - reference)))
            else:
                second = -freq**2 * (inverse @ initial) + 1j * freq * (inverse @ force)
                curvature = abs(basis) @ abs(second) + free_curvature
            error = curvature * (t[1] - t[0])**2 / 8
            errors = np.maximum(errors, error)
            local += error
        peak = np.maximum(peak, local)
        initial, reference = forced[-1], control[-1]
    if trace:
        return np.concatenate(traces), initial - reference, errors
    if coast:
        peak = np.maximum(peak, abs(free_basis) @ abs(free_inv @ (initial - reference)))
    return peak


def scenario_peaks(history, acceleration, poles=False, nodes=SEARCH_NODES, **kwargs):
    for name, shift, _, system, free in frequency_cases(nodes):
        for sign in ((1, -1) if poles else (1,)):
            directed = history if sign == 1 else [(lo, hi, -v) for lo, hi, v in history]
            yield name, shift, sign, response(directed, acceleration / ll.UNIT, system, free, **kwargs)


def normalized_peak(history, acceleration, **kwargs):
    """Peak as a fraction of either original planetary limit."""
    return max(np.max(peak / LIMITS) for _, _, _, peak in scenario_peaks(history, acceleration, **kwargs))


def angular_bound(values, projection=None):
    """Bound a Chebyshev interpolant via its curvature in angular coordinates."""
    order = len(values) - 1
    upper = np.zeros(16)
    for start in range(0, values.shape[1], 2048):
        chunk = values[:, start:start + 2048]
        coeff = dct(chunk, type=1, axis=0) / order
        coeff[[0, -1]] /= 2
        padded = np.zeros((2 * order + 1, *chunk.shape[1:]), complex)
        padded[:order + 1] = coeff / 2
        padded[0] = coeff[0]
        samples = abs(dct(padded, type=1, axis=0))
        curvature = np.einsum("g,gti->ti", np.arange(order + 1)**2, abs(coeff))
        if projection is not None:
            samples = samples @ projection.T
            curvature = curvature @ projection.T
        peak = samples.max(axis=0) + curvature * (np.pi / (2 * order))**2 / 8
        upper = np.maximum(upper, peak.max(axis=0))
    return upper


def frequency_interval_peaks(history, acceleration, poles):
    """Bound the continuous g8 interval for the midpoint ramp approximation."""
    duration = history[-1][1]
    nodes = VERIFY_NODES[0 if duration <= 10 else 1 if duration <= 25 else 2]
    scale = acceleration / ll.UNIT
    initial_size = np.linalg.norm(WEIGHT * ll.INITIAL)
    drive_size = np.linalg.norm(WEIGHT[:8] * ll.K)
    for name, _, period, system, (_, basis, inverse) in frequency_cases(1):
        weighted = WEIGHT[:, None] * system / WEIGHT
        np.testing.assert_allclose(weighted, weighted.T, atol=2e-12, rtol=0)
        q = .02 * 2 * np.pi / period
        for sign in ((1, -1) if poles else (1,)):
            directed = [(lo, hi, sign*v) for lo, hi, v in history]
            traces, terminals, errors = zip(*[
                response(directed, scale, perturbed, free, cadence=.0015, trace=True)
                for model, _, _, perturbed, free in frequency_cases(nodes, True) if model == name])
            drive = scale * drive_size * sum((hi-lo) * np.linalg.norm(v[:2]) for lo, hi, v in directed)
            # Duhamel derivative in the weighted unitary norm, times the
            # Lobatto node product bound. The free control has no drive.
            remainder = ((q * duration)**nodes / factorial(nodes)
                         * 2.**(2-nodes) * (2*initial_size + drive))
            burn = angular_bound(np.asarray(traces))
            burn += (2 + np.log(nodes)) * np.max(errors, axis=0) + remainder / WEIGHT
            terminal_modes = (np.asarray(terminals) @ inverse.T)[:, None, :]
            coast = angular_bound(terminal_modes, abs(basis))
            coast += remainder * (abs(basis) @ (abs(inverse) @ (1 / WEIGHT)))
            yield name, sign, np.maximum(burn, coast)


def ramp_error(pulses, acceleration):
    """Bound the smooth-to-cell-average error in the weighted unitary norm."""
    scale = acceleration / ll.UNIT
    coupling = np.block([[ll.D*0, -ll.D], [-ll.D, ll.D*0]])
    systems = [WEIGHT[:, None] * case[3] / WEIGHT for case in frequency_cases(3)]
    frequency_norm = max(np.linalg.norm(system, 2) for system in systems)
    commutator_norm = max(np.linalg.norm(system @ coupling - coupling @ system, 2)
                          for system in systems)
    impulse = sum((stop-start-ramp) * np.linalg.norm(axis[:2])
                  for start, stop, axis, ramp, _ in pulses)
    drive = np.linalg.norm(WEIGHT[:8] * ll.K)
    state = np.linalg.norm(WEIGHT * ll.INITIAL) + scale * drive * impulse
    accumulated, transient = 0., 0.
    for _, _, axis, ramp, shape in pulses:
        if ramp == 0:
            continue
        cells = int(np.ceil(ramp / VERIFY_RAMP_STEP))
        step = ramp / cells
        slope = (1 if shape == "linear" else np.pi / 2) / ramp
        polar = scale * abs(axis[2])
        horizontal = scale * np.linalg.norm(axis[:2]) * drive
        # The cell-averaged error has zero integral. Integration by parts
        # leaves the primitive times a commutator and the additive drive.
        forcing_size = polar * np.max(ll.K) * state + horizontal
        derivative = (polar * commutator_norm * state + frequency_norm * horizontal
                      + slope * step / 2 * polar * np.max(ll.K) * forcing_size)
        accumulated += 2 * cells * slope * step**3 / 12 * derivative
        transient = max(transient, slope * step**2 / 8 * forcing_size)
    return (accumulated + transient) / WEIGHT


def acceleration_cap(history, poles=False, nodes=SEARCH_NODES):
    """Numerically bracket the first crossing from small positive thrust."""
    def ratio(scale):
        return normalized_peak(history, scale * ll.UNIT, poles=poles, nodes=nodes) - MARGIN

    lo, hi = 0., .006
    while ratio(hi) < 0:
        lo, hi = hi, hi * 1.45
    return brentq(ratio, lo, hi, xtol=2e-7) * ll.UNIT


def kinematics(pulses, acceleration, horizon):
    """Integrate acceleration in SI; return vectors in m/s and ly."""
    impulse = np.zeros(3)
    displacement = np.zeros(3)
    # Gauss quadrature on each ramp/plateau, split at the observation epoch.
    nodes, weights = np.polynomial.legendre.leggauss(12)
    for start, stop, axis, ramp, shape in pulses:
        for lo, hi in zip([start, start + ramp, stop - ramp], [start + ramp, stop - ramp, stop]):
            hi = min(hi, horizon)
            if hi <= lo:
                continue
            t = (hi + lo + (hi - lo) * nodes) / 2
            da = weights * (hi - lo) / 2 * ramp_value(t - start, stop - start, ramp, shape)
            impulse += da.sum() * axis
            displacement += (da @ (horizon - t)) * axis
    return acceleration * ll.MYR * impulse, acceleration * ll.MYR**2 / LY * displacement


def brake(duration, ramp=0.):
    half = duration / 2
    return [pulse(0., half, ALPHA, ramp), pulse(half, half, -ALPHA, ramp)]


def period_train(horizon, period, on_periods, off_periods, ramp):
    on, off = on_periods * period, off_periods * period
    return [pulse(start, on, POLE, ramp)
            for start in np.arange(0, horizon, on + off)
            if horizon - start >= on]


def evaluate(pulses, *, poles=True, nodes=SEARCH_NODES, ramp_step=RAMP_STEP):
    return acceleration_cap(legs(pulses, ramp_step), poles=poles, nodes=nodes)


def record(pulses, acceleration, horizons=(1, 10, 100), poles=True, verify=False):
    results = {"a_max_m_s2": acceleration, "pulses": [
        {"start_Myr": start, "stop_Myr": end, "direction_xyz": axis.tolist(),
         "ramp_kyr": 1000 * ramp, "ramp_shape": shape}
        for start, end, axis, ramp, shape in pulses]}
    results["kinematics"] = []
    for t in horizons:
        v, d = kinematics(pulses, acceleration, t)
        results["kinematics"].append(dict(time_Myr=t, delta_v_m_s=float(np.linalg.norm(v)),
                                          distance_ly=float(np.linalg.norm(d))))
    if verify:
        history = legs(pulses, VERIFY_RAMP_STEP)
        samples = list(frequency_interval_peaks(history, acceleration, poles))
        peaks = np.max(np.stack([row[-1] for row in samples]), axis=0)
        error = ramp_error(pulses, acceleration)
        peaks += error
        results.update(peak_delta_e_bound=float(max(peaks[:8])),
                       peak_plane_deg_bound=float(np.rad2deg(max(peaks[8:]))),
                       worst_fraction_bound=float(max(peaks / LIMITS)),
                       binding_planet=str(ll.NAMES[np.argmax(peaks / LIMITS) % 8]),
                       binding_metric=("delta_e" if np.argmax(peaks / LIMITS) < 8 else "plane_change"),
                       worst_case=list(max(samples, key=lambda item: max(
                           (item[-1] + error) / LIMITS))[:2]))
    return results


def verified(pulses, cap, horizons=(1, 10, 100), poles=True):
    # Leave a small numerical reserve when converting the screen to a command cap.
    cap *= .995
    while True:
        result = record(pulses, cap, horizons, poles, verify=True)
        if result["worst_fraction_bound"] <= .7:
            return result
        cap *= .995 * .7 / result["worst_fraction_bound"]


def scan_duration(duration):
    variants = [(0., "linear"), (.01, "linear"), (min(.1, duration/2), "linear"),
                (min(.1, duration/2), "cosine")]
    profiles = [[pulse(0., duration, POLE, ramp, shape)] for ramp, shape in variants]
    rows = [verified(profile, evaluate(profile)) for profile in profiles]
    polar = dict(burn_Myr=duration, profiles=rows,
                 tested_shape_common_cap_m_s2=min(row["a_max_m_s2"] for row in rows))
    alpha = dict(burn_Myr=duration, profiles={
        label: [verified(profile, evaluate(profile, poles=False), poles=False) for profile in variants]
        for label, variants in {
            "straight_push": [[pulse(0., duration, ALPHA, r)] for r in (0., .01, min(.1, duration/2))],
            "straight_brake": [brake(duration, r) for r in (0., .01, min(.1, duration/4))],
        }.items()})
    return polar, alpha


def screen_train(trial):
    horizon, period, on, off, ramp = trial
    profile = period_train(horizon, period, on, off, ramp)
    cap = evaluate(profile)
    distance = np.linalg.norm(kinematics(profile, cap, horizon)[1])
    return distance, cap, on, off, ramp, profile


def verify_polar_profile(profile):
    return verified(profile, evaluate(profile))


def polar_search(polar, horizon, period, workers):
    standalone = [row for point in polar for row in point["profiles"]
                  if point["burn_Myr"] < horizon]
    best_single = max(standalone, key=lambda row: next(
        x["distance_ly"] for x in row["kinematics"] if x["time_Myr"] == horizon))
    if horizon == 10:
        continuous = polar[-1]["profiles"]
    else:
        variants = ([pulse(0., horizon, POLE, ramp, shape)] for ramp, shape in
                    ((0., "linear"), (.01, "linear"), (.1, "linear"), (.1, "cosine")))
        continuous = list(workers.map(verify_polar_profile, variants))
    trials = list(workers.map(screen_train, ((horizon, period, on, off, ramp)
                  for on in (.5, 1, 2) for off in (.5, 1, 2) for ramp in (0., .1))))

    def distance(row):
        return next(x["distance_ly"] for x in row["kinematics"] if x["time_Myr"] == horizon)

    best_pulse = None
    for upper, cap, on, off, ramp, profile in sorted(trials, key=lambda row: -row[0]):
        if best_pulse is not None and upper <= distance(best_pulse):
            break
        candidate = verified(profile, cap)
        candidate.update(on_periods=on, off_periods=off, nominal_period_Myr=period)
        if best_pulse is None or distance(candidate) > distance(best_pulse):
            best_pulse = candidate
    choices = {"single_burn": best_single, "continuous": max(continuous, key=distance),
               "period_timed_pulses": best_pulse}
    return dict(horizon_Myr=horizon, best_family=max(choices, key=lambda key: distance(choices[key])),
                choices=choices, continuous_variants=continuous,
                pulse_trials=[dict(screening_distance_ly=d, screening_cap_m_s2=a,
                                   on_periods=on, off_periods=off, ramp_kyr=1000*ramp)
                              for d, a, on, off, ramp, _ in trials])


def alpha_trips():
    straight = []
    for ramp in (0., .01, .1):
        def trip(t):
            profile = brake(t, ramp)
            unit_distance = np.linalg.norm(kinematics(profile, ll.UNIT, t)[1])
            return profile, ll.UNIT * TARGET_LY / unit_distance

        def excess(t, nodes=SEARCH_NODES):
            profile, amp = trip(t)
            return normalized_peak(legs(profile), amp, nodes=nodes) - .695

        grid = np.arange(8., 20.01, .1)
        hi = next(index for index, t in enumerate(grid) if excess(t) <= 0)
        t = brentq(excess, grid[hi - 1], grid[hi], xtol=2e-5)
        while True:
            profile, amp = trip(t)
            item = record(profile, amp, (t,), poles=False, verify=True)
            if item["worst_fraction_bound"] <= MARGIN:
                break
            t *= 1.002
        straight.append(item)

    source = p.research_json("B_planets", "secular")["control_robust"]["best"]
    original = source["duration_Myr"]
    controls = np.array(source["controls_m_s2"])
    peak_amp = np.linalg.norm(controls, axis=1).max()
    edges = np.array(source["edges_Myr"])

    def scaled(stretch, ramp):
        # Equal leg widths and identical symmetric ramps preserve the normalized
        # impulse and first moment, with the same area loss in every leg.
        width = (edges[1] - edges[0]) * stretch
        amplitude = peak_amp / (stretch**2 * (1 - ramp / width))
        return [pulse(lo * stretch, (hi - lo) * stretch, u / peak_amp, ramp)
                for lo, hi, u in zip(edges[:-1], edges[1:], controls)], amplitude

    steered = []
    for ramp in (0., .01, .1):
        def excess(stretch):
            profile, amp = scaled(stretch, ramp)
            return normalized_peak(legs(profile), amp) - .695

        grid = np.arange(1., 3.01, .025)
        hi = next(index for index, stretch in enumerate(grid) if excess(stretch) <= 0)
        stretch = brentq(excess, grid[hi - 1], grid[hi], xtol=2e-6)
        while True:
            profile, amp = scaled(stretch, ramp)
            item = record(profile, amp, (original * stretch,), poles=False, verify=True)
            if item["worst_fraction_bound"] <= MARGIN:
                break
            stretch *= 1.002
        item.update(time_stretch=stretch, source_duration_Myr=original,
                    source_peak_acceleration_m_s2=float(peak_amp))
        steered.append(item)
    return dict(distance_ly=TARGET_LY, straight=straight, steered=steered)


def pulses_from_record(row):
    return [pulse(item["start_Myr"], item["stop_Myr"] - item["start_Myr"],
                  item["direction_xyz"], item["ramp_kyr"]/1000, item["ramp_shape"])
            for item in row["pulses"]]


def screen_single_burn(trial):
    horizon, burn, ramp = trial
    profile = [pulse(0., burn, POLE, ramp)]
    cap = evaluate(profile)
    distance = np.linalg.norm(kinematics(profile, cap, horizon)[1])
    return distance, cap, profile


def add_single_burns(search, durations, ramps):
    horizon = search["horizon_Myr"]

    def distance(row):
        return next(x["distance_ly"] for x in row["kinematics"] if x["time_Myr"] == horizon)

    extra = []
    with ProcessPoolExecutor(max_workers=4) as workers:
        provisional = list(workers.map(screen_single_burn, (
            (horizon, burn, ramp) for burn in durations for ramp in ramps)))
    for upper, cap, profile in sorted(provisional, key=lambda row: -row[0]):
        trial = dict(screening_distance_ly=upper, screening_cap_m_s2=cap,
                     burn_Myr=profile[0][1], ramp_kyr=1000*profile[0][3])
        if upper > distance(search["choices"]["single_burn"]):
            candidate = verified(profile, cap)
            trial["verified"] = candidate
            if distance(candidate) > distance(search["choices"]["single_burn"]):
                search["choices"]["single_burn"] = candidate
        extra.append(trial)
    search.setdefault("intermediate_single_burn_trials", []).extend(extra)
    search["best_family"] = max(search["choices"], key=lambda key: distance(search["choices"][key]))


def refine_outputs(data):
    """Check extra burn durations and rescale both trips to the astrometric distance."""
    short, long = data["polar_distance_search"]
    add_single_burns(short, (8, 8.5, 9, 9.5), (0., .1))
    add_single_burns(long, (15, 25, 50, 75), (0., .1))
    add_single_burns(short, (8.75, 9.25), (0.,))
    add_single_burns(long, (65, 70, 80, 85, 90), (0.,))
    trips = data["alpha_cen"]
    present = {}
    for family in ("straight", "steered"):
        source = min(trips[family], key=lambda row: row["kinematics"][0]["time_Myr"])
        duration = source["kinematics"][0]["time_Myr"]
        cap = source["a_max_m_s2"] * AKESON_DISTANCE_LY / TARGET_LY
        present[family] = record(pulses_from_record(source), cap, (duration,), poles=False, verify=True)
        assert present[family]["worst_fraction_bound"] <= MARGIN
    trips["astrometric_distance_ly"] = AKESON_DISTANCE_LY
    trips["astrometric_distance_same_time"] = present

    recommended = data["recommended_v3"]
    profile = [pulse(0., recommended["burn_Myr"], POLE, recommended["ramp_kyr"]/1000)]
    recommended["screen"] = record(profile, recommended["a_max_m_s2"], verify=True)
    assert recommended["screen"]["worst_fraction_bound"] <= MARGIN
    data["pulse_vector_convention"] = (
        "direction_xyz is the J2000 ecliptic command vector per unit peak amplitude. "
        "Steered legs may have vector norm below 1. Gaps and post-burn coast have zero command.")


def plot(data):
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), layout="constrained")
    for i, label in enumerate(("Step", "10 kyr linear", "Up to 100 kyr linear", "Up to 100 kyr cosine")):
        axes[0, 0].loglog([row["burn_Myr"] for row in data["polar_caps"]],
                          [row["profiles"][i]["a_max_m_s2"] for row in data["polar_caps"]], label=label)
    for label, style in (("straight_push", "-"), ("straight_brake", "--")):
        for i, ramp in enumerate(("step", "10 kyr", "up to 100 kyr")):
            axes[0, 1].loglog([row["burn_Myr"] for row in data["alpha_caps"]],
                              [row["profiles"][label][i]["a_max_m_s2"] for row in data["alpha_caps"]],
                              style, label=f"{label.removeprefix('straight_')} · {ramp}")
    for ax, title in zip(axes[0], ("Polar acceleration caps", "Alpha Cen acceleration caps")):
        ax.set(title=title, xlabel="Total burn (Myr)", ylabel="Peak thrust acceleration (m/s²)")
        ax.legend(fontsize=8)
        ax.grid(alpha=.2)
    for ax, search in zip(axes[1], data["polar_distance_search"]):
        horizon = search["horizon_Myr"]
        times = np.linspace(0, horizon, 121)
        for label, row in search["choices"].items():
            profile = pulses_from_record(row)
            ax.plot(times, [np.linalg.norm(kinematics(profile, row["a_max_m_s2"], t)[1])
                            for t in times], label=label.replace("_", " "))
        ax.set(title=f"Polar distance · {horizon} Myr horizon", xlabel="Elapsed time (Myr)",
               ylabel="Displacement (ly)")
        ax.legend(fontsize=8)
        ax.grid(alpha=.2)
    fig.savefig(OUT / "mission_profile.png", dpi=165)
    plt.close(fig)


def save_outputs(data):
    (OUT / "mission_profile.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    plot(data)


def main():
    period = frequency_cases(1)[0][2]
    distances = []
    durations = np.unique(np.r_[np.geomspace(.1, 10, 17), 1.])
    with ProcessPoolExecutor(max_workers=4) as workers:
        trip_task = workers.submit(alpha_trips)
        polar, alpha = map(list, zip(*workers.map(scan_duration, durations)))
        print("Completed the 0.1–10 Myr acceleration sweep.", file=sys.stderr, flush=True)
        for horizon in (10, 100):
            distances.append(polar_search(polar, horizon, period, workers))
            print(f"Completed the {horizon} Myr polar distance search.", file=sys.stderr, flush=True)
        trips = trip_task.result()
    # Use the common cap across the tested 1 Myr ramp variants for the design reference.
    one = next(row for row in polar if row["burn_Myr"] == 1)
    amp = one["tested_shape_common_cap_m_s2"]
    recommendation = dict(direction="ecliptic_north", direction_xyz=POLE.tolist(),
                          a_max_m_s2=amp, burn_Myr=1., ramp_kyr=100., ramp_shape="linear",
                          coast=True, coast_acceleration_m_s2=0.,
                          formula="min(engine_m_s2,a_max_m_s2)*max(0,min(1,t/r,(burn-t)/r)); r=ramp_kyr/1000 and t in Myr",
                          kinematics=record([pulse(0., 1., POLE, .1)], amp)["kinematics"])
    data = dict(model="B_planets LL+Stark", margin_fraction=MARGIN, eccentricity_limit=.01,
                plane_limit_deg=1., g8_relative_uncertainty=.02,
                search_frequency_nodes_per_model=SEARCH_NODES,
                verification_frequency_nodes_per_model=VERIFY_NODES,
                verification_ramp_step_kyr=1000*VERIFY_RAMP_STEP, verification_time_grid_max_step_kyr=1.5,
                nominal_slow_period_Myr=period, polar_caps=polar, alpha_caps=alpha,
                polar_distance_search=distances, alpha_cen=trips, recommended_v3=recommendation)
    refine_outputs(data)
    save_outputs(data)
    print("Eight-planet LL+Stark screen uses 30% margin and both frequency models.")
    print(f"Recommended polar cap {amp:.4g} m/s² for 1 Myr with 100 kyr ramps, then coast.")
    for search in distances:
        row = search["choices"][search["best_family"]]
        t = search["horizon_Myr"]
        d = next(kin["distance_ly"] for kin in row["kinematics"] if kin["time_Myr"] == t)
        print(f"Best tested at {t} Myr: {d:.4g} ly, {search['best_family']}.")
    print("Alpha Cen straight trips (Myr): " + ", ".join(f"{r['kinematics'][0]['time_Myr']:.3f}" for r in trips["straight"]))
    print("Alpha Cen steered trips (Myr): " + ", ".join(f"{r['kinematics'][0]['time_Myr']:.3f}" for r in trips["steered"]))


if __name__ == "__main__":
    main()
