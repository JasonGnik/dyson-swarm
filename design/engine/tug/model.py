"""E4 SI model. Run from any directory with the project interpreter."""
from dataclasses import dataclass
import json
from pathlib import Path

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq, minimize_scalar
import yaml

HERE = Path(__file__).resolve().parent
DESIGN = HERE.parents[1]
PARAM = yaml.safe_load((DESIGN / "params.yaml").read_text())
C = PARAM["constants"]
MU, R, G, AU = (float(C[k]) for k in ("GM_sun_m3_s2", "R_sun_m", "G_m3_kg_s2", "AU_m"))
MS = MU / G
MYR = 365.25 * 86400 * 1e6
J_SUN = 1.90e41  # Pijpers Eq. 28
WIND = float(PARAM["rf_lift"]["terminal_wind_speed_m_s"])
ETA_LIFT = PARAM["rf_lift"]["eta_delivered"]["central"]
WORK = MU / R + WIND**2 / 2
# Engineering trials from the E3 study. These conversions are unqualified.
ETA_RX, ETA_HEAD, FACE_FLUX = 0.35, 0.43, 4e4
DRIVE = ETA_RX * ETA_HEAD
HEAD_KG_PER_DC_W, FACE_KG_M2 = 0.001355, 2.25
CONE = np.deg2rad(5)
RETURN_CONE = np.deg2rad(0.25)
N_TUG = 24
P_LIMIT = 1e25


@dataclass(frozen=True)
class Ring:
    d: float = 10 * R
    f: float = 0.1  # z/d

    @property
    def pos(self):
        return np.array([self.d * np.sqrt(1 - self.f**2), 0, self.d * self.f])

    @property
    def g(self):
        return MU / self.d**2

    @property
    def omega(self):
        return np.sqrt(MU / self.d**3)

    def mass_for_pull(self, acceleration):
        return acceleration * self.d**2 / (G * self.f)


def ring_force(ring, mass, omega, acceleration=0):
    """Required non-gravitational force in rho, phi, z (includes capture)."""
    force = mass * (MU / ring.d**3) * ring.pos
    force[0] -= mass * omega**2 * ring.pos[0]
    force[2] += mass * acceleration
    return force


def cone_mean(angle):
    return (1 + np.cos(angle)) / 2


def operating_state(ring, speed, angle=CONE, inlet=None):
    """Per kg/s caught. Choose mean exhaust phi = 0 in the Sun frame."""
    vi = np.sqrt(WIND**2 + 2 * MU / ring.d) if inlet is None else inlet
    c_speed = cone_mean(angle) * speed
    v_free = ring.omega * ring.pos[0]

    def residual(w):
        vphi2 = v_free**2 * w / (w + ring.f * vi) if vi else v_free**2
        return w**2 + vphi2 - c_speed**2

    w = brentq(residual, 0, c_speed)
    vphi = np.sqrt(max(0, c_speed**2 - w**2))
    axis = np.array([0, -vphi, -w]) / c_speed
    return vi, w, vphi, axis, (w + ring.f * vi) / (ring.g * ring.f)


def cone_samples(axis, angle, order=8):
    """Normalized uniform solid-angle quadrature, symmetric around unit axis."""
    nodes, weights = leggauss(order)
    cos_theta = 1 - (1 - np.cos(angle)) * (1 - nodes) / 2
    phi = np.arange(4 * order) * (2 * np.pi / (4 * order))
    trial = np.eye(3)[np.argmin(abs(axis))]
    x = np.cross(axis, trial)
    x /= np.linalg.norm(x)
    y = np.cross(axis, x)
    rim = np.cos(phi)[:, None] * x + np.sin(phi)[:, None] * y
    rays = cos_theta[:, None, None] * axis + np.sqrt(1 - cos_theta**2)[:, None, None] * rim
    return rays.reshape(-1, 3), np.repeat(weights / (2 * len(phi)), len(phi))


def hyperbola(pos, velocities):
    """Outgoing infinity vectors and closest *future* radii for unbound particles."""
    vel = np.atleast_2d(velocities)
    d = np.linalg.norm(pos)
    vinf2 = (vel * vel).sum(axis=1) - 2 * MU / d
    if np.any(vinf2 <= 0):
        raise ValueError("bound plume member")
    h = np.cross(pos, vel)
    evec = np.cross(vel, h) / MU - pos / d
    e = np.linalg.norm(evec, axis=1)
    p = evec / e[:, None]
    # Valid also for outward radial motion (h=0).
    outgoing = -p / e[:, None] + np.cross(h, p) * (np.sqrt(vinf2) / (MU * e))[:, None]
    rp = (h * h).sum(axis=1) / (MU * (1 + e))
    return outgoing * np.sqrt(vinf2)[:, None], np.where(vel @ pos >= 0, d, rp)


def shell_crossing(pos, velocities, shell):
    """Position on the outbound branch at a larger heliocentric sphere."""
    if shell <= np.linalg.norm(pos):
        raise ValueError("shell must enclose the release")
    h = np.cross(pos, velocities)
    hnorm = np.linalg.norm(h, axis=1)
    evec = np.cross(velocities, h)/MU - pos/np.linalg.norm(pos)
    e = np.linalg.norm(evec, axis=1)
    p = evec / e[:, None]
    t = np.cross(h / hnorm[:, None], p)
    cos_nu = (hnorm**2 / (MU*shell) - 1) / e
    return shell * (cos_nu[:, None]*p + np.sqrt(1-cos_nu**2)[:, None]*t)


def cone_certificate(pos, orbital_v, axis, u, angle, cut):
    """Sufficient all-ray energy and exclusion-sphere tests using velocity-ball bounds."""
    d = np.linalg.norm(pos)
    v0 = orbital_v + u * axis
    dv = 2 * u * np.sin(angle / 2)
    vo = np.linalg.norm(orbital_v)
    psi = np.arccos(np.clip(orbital_v @ axis / vo, -1, 1)) if vo else 0.
    vmin2 = vo**2 + u**2 + 2*vo*u*np.cos(min(np.pi, psi+angle))
    vmax2 = vo**2 + u**2 + 2*vo*u*np.cos(max(0., psi-angle))
    hmin = max(0, np.linalg.norm(np.cross(pos, v0)) - d * dv)
    vmax2_at_cut = vmax2 + 2 * MU * (1 / cut - 1 / d)
    return bool(d > cut and vmin2 > 2 * MU / d
                and hmin**2 > cut**2 * vmax2_at_cut)


def ring_case(ring, u, angle=CONE, order=8):
    vi, w, vphi, axis, mass_per_flow = operating_state(ring, u, angle)
    orbit = np.array([0, vphi, 0])
    dirs, weights = cone_samples(axis, angle, order)
    velocities = orbit + u * dirs
    infinity, closest = hyperbola(ring.pos, velocities)
    recoil = -weights @ infinity[:, 2]
    beam_work = u**2 / (2 * DRIVE)
    brake = (vi**2 + vphi**2) / 2
    h = np.cross(ring.pos, velocities)
    shell = float(PARAM["statite"]["radius_AU"]) * AU
    at_cap = shell_crossing(ring.pos, velocities, shell)
    return dict(u_km_s=u / 1e3, vi_km_s=vi / 1e3, vphi_km_s=vphi / 1e3,
                nozzle_cant_deg=np.rad2deg(np.arccos(-axis[2])),
                mass_per_flow_s=mass_per_flow, mean_local_south_m_s=w,
                escape_north_N_per_kg_s=recoil, mean_hz_m2_s=weights @ h[:, 2],
                closest_sample_R=min(closest) / R,
                cap_shell_colat_min_deg=np.rad2deg(np.arccos(np.max(at_cap[:, 2])/shell)),
                cap_shell_colat_max_deg=np.rad2deg(np.arccos(np.min(at_cap[:, 2])/shell)),
                max_asymptote_from_south_deg=np.rad2deg(np.arccos(
                    np.min(-infinity[:, 2] / np.linalg.norm(infinity, axis=1)))),
                all_clear_3R=cone_certificate(ring.pos, orbit, axis, u, angle, 3 * R),
                all_clear_5R=cone_certificate(ring.pos, orbit, axis, u, angle, 5 * R),
                fraction_scalar_exhaust_at_infinity=recoil / u,
                beam_J_per_kg=beam_work, lift_J_per_kg=WORK / ETA_LIFT,
                brake_heat_J_per_kg=brake, station_N_W=recoil / beam_work,
                combined_N_W=recoil / (beam_work + WORK / ETA_LIFT))


def polar_case(u=5e6, theta_deg=6., d=10*R, safe_rp=3*R, angle=CONE):
    """Fix a polar lane and fallback periapsis, solve inlet + nozzle force vector."""
    ring = Ring(d, np.cos(np.deg2rad(theta_deg)))
    vphi = np.sqrt(2*MU*safe_rp/(d*(d+safe_rp)))
    orbit = np.array([0, vphi, 0])
    inlet = np.sqrt(WIND**2+2*MU/d) * ring.pos/d
    accel = ring_force(ring, 1., vphi/ring.pos[0])
    # mean outlet = inlet - (m/q)*accel = orbit + C*u*axis
    rel = inlet - orbit
    cu = cone_mean(angle)*u
    coeff = [accel@accel, -2*(rel@accel), rel@rel-cu**2]
    candidates = np.roots(coeff)
    roots = [b.real for b in candidates if np.isreal(b) and b.real>0
             and (inlet-b.real*accel)[2]<0]
    if not roots:
        return dict(feasible=False, u_km_s=u/1000)
    loading = max(roots)
    axis = (rel-loading*accel)/cu
    dirs, weights = cone_samples(axis, angle)
    velocities = orbit+u*dirs
    infinity, closest = hyperbola(ring.pos, velocities)
    shell = float(PARAM["statite"]["radius_AU"])*AU
    cap_z = shell_crossing(ring.pos, velocities, shell)[:, 2]/shell
    recoil = -weights@infinity[:, 2]
    return dict(feasible=True, u_km_s=u/1000, colatitude_deg=theta_deg,
                vphi_km_s=vphi/1000, cap_shell_colat_min_deg=np.rad2deg(np.arccos(max(cap_z))),
                cap_shell_colat_max_deg=np.rad2deg(np.arccos(min(cap_z))),
                directed_axis=axis.tolist(), force_rho_z_m_s2=accel[[0, 2]].tolist(),
                mass_per_flow_s=loading, mass_at_a_1e_minus11_kg=MS*1e-11*loading/recoil,
                all_clear_3R=cone_certificate(ring.pos,orbit,axis,u,angle,3*R),
                fallback_peri_R=fallback_apsides(d,vphi)[0]/R, closest_sample_R=min(closest)/R,
                escape_north_N_per_kg_s=recoil, station_N_W=recoil/(u**2/(2*DRIVE)),
                combined_N_W=recoil/(u**2/(2*DRIVE)+WORK/ETA_LIFT))


def hover_case(u, angle=CONE):
    """Light-frame south-pole comparator. Equal local speeds, split for exact balance."""
    d = 0.4 * AU
    vi = np.sqrt(WIND**2 + 2 * MU / d)
    p = (vi / u + cone_mean(RETURN_CONE)) / (cone_mean(angle) + cone_mean(RETURN_CONE))
    if p > 1:
        return dict(u_km_s=u / 1e3, feasible=False, reason="inlet exceeds outward primary")
    dirs, weights = cone_samples(np.array([0., 0., -1.]), angle)
    asym, _ = hyperbola(np.array([0., 0., -d]), u * dirs)
    recoil = -p * (weights @ asym[:, 2])
    work = u**2 / (2 * DRIVE)
    # At a prescribed return speed, the light-frame force equation fixes the split.
    def adjustable_return(vr):
        share = (vi + cone_mean(RETURN_CONE)*vr)/(cone_mean(angle)*u + cone_mean(RETURN_CONE)*vr)
        drive_work = (share*u**2 + (1-share)*vr**2)/(2*DRIVE)
        return share*(recoil/p)/(WORK/ETA_LIFT + drive_work)

    best = minimize_scalar(lambda vr: -adjustable_return(vr), bounds=(0, 5e6), method="bounded")
    return dict(u_km_s=u / 1e3, feasible=True, primary_fraction=p,
                best_adjustable_return_km_s=best.x/1000, best_adjustable_return_N_W=-best.fun,
                return_fraction=1-p, return_kinetic_J_kg=(1-p)*u**2/2,
                return_all_hit=bool(d*np.sin(RETURN_CONE) < R),
                escape_north_N_per_kg_s=recoil, station_N_W=recoil / work,
                combined_N_W=recoil / (work + WORK / ETA_LIFT))


def fallback_apsides(d, v):
    x = v**2 * d / MU
    if not 0 < x < 2:
        raise ValueError("expected bound tangential release")
    a = d / (2 - x)
    return min(d, a * x), 2*np.pi*np.sqrt(a**3 / MU)


def integrate_fault(ring, v, periods=12, count=N_TUG):
    rp, period = fallback_apsides(ring.d, v)
    rho, _, z = ring.pos
    omega = v / rho
    initial = np.r_[ring.pos, [0, v, 0]]

    def acceleration(_, state):
        r = state[:3]
        return np.r_[state[3:], -MU*r/np.linalg.norm(r)**3]

    def peri(_, state):
        return state[:3] @ state[3:]

    peri.direction = 1
    sol = solve_ivp(acceleration, [0, periods * period], initial, method="DOP853",
                    rtol=2e-12, atol=1e-6, events=peri, dense_output=True, max_step=period/60)
    if not sol.success:
        raise RuntimeError(sol.message)
    times = np.linspace(0, periods*period, periods*700+1)
    track = sol.sol(times)[:3].T
    phases = 2*np.pi*np.arange(1, count)/count

    def distance2(t, phase):
        az = omega*t + phase
        return np.sum((sol.sol(t)[:3] - [rho*np.cos(az), rho*np.sin(az), z])**2)

    closest = (np.inf, 0, 0)
    first_overlap = np.inf
    exclusion = 2 * 0.001 * ring.d  # two trial intake radii
    for slot, phase in enumerate(phases, start=1):
        az = omega*times + phase
        distances = (track[:, 0]-rho*np.cos(az))**2 + (track[:, 1]-rho*np.sin(az))**2 + (track[:, 2]-z)**2
        entries = np.flatnonzero((distances[:-1] > exclusion**2) & (distances[1:] <= exclusion**2))
        if entries.size:
            i = entries[0]
            enter = brentq(lambda t: distance2(t,phase)-exclusion**2, times[i], times[i+1])
            first_overlap = min(first_overlap, enter)
        local = np.where((distances[1:-1] <= distances[:-2]) &
                         (distances[1:-1] <= distances[2:]))[0]+1
        # Refine the best sampled basin per slot plus both endpoints.
        for j in [0, len(times)-1, *(local[np.argsort(distances[local])[:3]])]:
            lo, hi = times[max(0, j-1)], times[min(len(times)-1, j+1)]
            opt = minimize_scalar(distance2, args=(phase,), bounds=(lo, hi), method="bounded")
            closest = min(closest, (np.sqrt(opt.fun), opt.x, slot),
                          (np.sqrt(distances[j]), times[j], slot))
    return dict(analytic_rp_R=rp/R, integrated_rp_R=np.linalg.norm(sol.y_events[0][0, :3])/R,
                time_to_peri_days=sol.t_events[0][0]/86400, period_days=period/86400,
                screened_periods=periods, first_sample_bracketed_exclusion_entry_day=(
                    first_overlap/86400 if np.isfinite(first_overlap) else None),
                closest_other_center_km=closest[0]/1000,
                encounter_day=closest[1]/86400, other_slot=int(closest[2]),
                tangential_retrograde_delta_v_for_solar_graze_km_s=(
                    v-np.sqrt(2*MU*R/(ring.d*(ring.d+R))))/1000), track


def late_intake_isolation(ring, vphi, mass_per_flow, delay=3600):
    """No nozzle, but a tracking stream still sticks for delay seconds, then bypasses."""
    initial = np.r_[ring.pos, [0, vphi, 0]]
    def coast(t, state):
        r, v = state[:3], state[3:]
        d = np.linalg.norm(r)
        inlet = np.sqrt(WIND**2 + 2*MU/d)*r/d
        return np.r_[v, -MU*r/d**3 + (inlet-v)/(mass_per_flow+t)]

    sol = solve_ivp(coast, [0, delay], initial, rtol=2e-12, atol=1e-6, method="DOP853")
    if not sol.success:
        raise RuntimeError(sol.message)
    pos, vel = sol.y[:3,-1], sol.y[3:,-1]
    h = np.cross(pos, vel)
    e = np.linalg.norm(np.cross(vel,h)/MU - pos/np.linalg.norm(pos))
    return dict(delay_s=delay, accumulated_mass_fraction=delay/mass_per_flow,
                release_d_R=np.linalg.norm(pos)/R,
                osculating_peri_R=(h@h)/(MU*(1+e)*R),
                angular_momentum_ratio=(mass_per_flow+delay)*h[2]/(mass_per_flow*ring.pos[0]*vphi))


def design_point(ring, row, a=1e-11):
    q = MS*a/row["escape_north_N_per_kg_s"]
    mass = q*row["mass_per_flow_s"]
    power = q*row["beam_J_per_kg"]
    vi, vphi = row["vi_km_s"]*1000, row["vphi_km_s"]*1000
    # Ideal feed delivered in individually tracked spots. Area normal to radial flow.
    rad = 0.001 * ring.d  # trial angular capture radius 1 mrad
    aperture = np.pi*rad**2
    density = (q/N_TUG)/(vi*aperture)
    ram = density*(vi**2+vphi**2)
    field = np.sqrt(2*1.25663706e-6*ram)
    receiver_area = power / FACE_FLUX
    head_mass = power*ETA_RX*HEAD_KG_PER_DC_W
    heat = power*(1-DRIVE) + q*row["brake_heat_J_per_kg"]
    # Optimistically all waste can be rejected at 1500 K to unobstructed cold sky.
    rad_area = heat / (2*.9*float(C["sigma_SB"])*1500**4)
    flight = quad(lambda d: 1/np.sqrt(WIND**2+2*MU/d), R, ring.d)[0]
    return dict(target_a_m_s2=a, radial_feed_flight_hours=flight/3600,
                feed_lead_deg=np.rad2deg(flight*vphi/ring.pos[0]),
                intake_time_error_radius_s=rad/vphi,
                max_specific_mass_heads_only_kg_per_dc_W=mass/(power*ETA_RX), q_kg_s=q, retained_kg=mass, per_tug_kg=mass/N_TUG,
                per_tug_gravity_z_N=mass*ring.g*ring.f/N_TUG,
                per_tug_scalar_nozzle_N=q*row["u_km_s"]*1000/N_TUG,
                per_tug_incident_W=power/N_TUG, engine_incident_W=power,
                surface_incident_W=q*WORK/ETA_LIFT, combined_W=q*(row["beam_J_per_kg"]+WORK/ETA_LIFT),
                aperture_radius_km=rad/1000, inlet_density_kg_m3=density,
                magnetic_pressure_Pa=ram, pressure_balance_T=field,
                relative_speed_km_s=np.hypot(vi,vphi)/1000,
                receiver_planform_m2=receiver_area, receiver_kg=receiver_area*FACE_KG_M2,
                head_and_processor_kg=head_mass, head_mass_over_available=head_mass/mass,
                waste_W=heat, hot_radiator_lower_area_m2=rad_area,
                solar_incident_flux_W_m2=float(C["L_sun_W"])/(4*np.pi*ring.d**2),
                inlet_aperture_total_m2=N_TUG*aperture,
                mean_filling_of_shell=N_TUG*aperture/(4*np.pi*ring.d**2))


def run():
    ring = Ring()
    speeds = [250, 450, 618, 1200, 5000]
    ring_rows = [ring_case(ring, u*1000) for u in speeds]
    hover = [hover_case(u*1000) for u in speeds]
    ref = ring_rows[speeds.index(618)]
    target = design_point(ring, ref)
    legacy_v = ring.omega*ring.pos[0]
    dry, dry_track = integrate_fault(ring, legacy_v)
    loaded, track = integrate_fault(ring, ref["vphi_km_s"]*1000)
    q_old = 1.45e14  # rounded alternatives-survey example
    j = ring.pos[0]*legacy_v
    ds = json.loads((DESIGN/"swarm/architecture/out/engine_interface.json").read_text())
    route = ds["routes"]
    belt = ds["full_belt_collected_W"]
    # Use dedicated optical-target route as an optimistic proxy for tug interception.
    belt_q = belt/(ref["beam_J_per_kg"]/route["requested_optical_target_per_collected_W"]
                   + (WORK/ETA_LIFT)/route["optical_gateway_RF_at_column_per_collected_W"])
    summary = dict(units="SI unless key specifies otherwise", ring=ring_rows, hover=hover,
                   design_target=target, reference_dry_fault=dry, fed_fault=loaded,
                   mass_axial_kg=Ring(f=1).mass_for_pull(1e-11),
                   mass_displaced_pull_kg=ring.mass_for_pull(1e-11),
                   specific_orbital_h_z_m2_s=j, legacy_spins_per_Myr=q_old*j*MYR/J_SUN,
                   legacy_q_kg_s=q_old, design_uncompensated_spins_per_Myr=(
                       target["q_kg_s"]*ring.pos[0]*ref["vphi_km_s"]*1000*MYR/J_SUN),
                   fleet_insertion_spins=target["retained_kg"]*ring.pos[0]*ref["vphi_km_s"]*1000/J_SUN,
                   full_belt_split_proxy_q_kg_s=belt_q, full_belt_split_proxy_a=belt_q*ref["escape_north_N_per_kg_s"]/MS,
                   case_1e25_kg_s=P_LIMIT/(ref["beam_J_per_kg"]+WORK/ETA_LIFT),
                   case_1e25_a=P_LIMIT*ref["combined_N_W"]/MS)
    summary["polar_lane"] = [polar_case(u) for u in (618e3, 1200e3, 5000e3)]
    summary["nozzle_off_intake_still_on_1h"] = late_intake_isolation(
        ring, ref["vphi_km_s"]*1000, ref["mass_per_flow_s"])
    polar = summary["polar_lane"][-1]
    polar_orbit = Ring(10*R, np.cos(np.deg2rad(polar["colatitude_deg"])))
    summary["polar_fault"], _ = integrate_fault(polar_orbit, polar["vphi_km_s"]*1000)
    for key in ("ring", "hover"):
        def negative_yield(speed_km_s):
            row = (ring_case(ring, speed_km_s*1000) if key=="ring" else hover_case(speed_km_s*1000))
            return -row["combined_N_W"]
        optimum = minimize_scalar(negative_yield, bounds=(410, 5000), method="bounded")
        summary[key+"_best_over_410_to_5000_km_s"] = dict(u_km_s=optimum.x, combined_N_W=-optimum.fun)
    summary["capture_min_for_north"] = ring.f*WIND/(ref["escape_north_N_per_kg_s"]+ring.f*WIND)
    summary["supply"] = []
    for gross in (1e9, 6.154702013e9, 1e10, 1e11, 1e12, 1e13, 1e14):
        for capture in (0.1, 1.0):
            powered = min(gross, P_LIMIT/(WORK/ETA_LIFT + capture*ref["beam_J_per_kg"]))
            thrust = powered*(capture*ref["escape_north_N_per_kg_s"]-(1-capture)*ring.f*WIND)
            summary["supply"].append(dict(available_kg_s=gross, capture=capture, lifted_kg_s=powered,
                                          delivered_W=powered*(WORK/ETA_LIFT + capture*ref["beam_J_per_kg"]),
                                          signed_north_a_m_s2=thrust/MS))
    out = HERE/"out"
    out.mkdir(exist_ok=True)
    (out/"ledger.json").write_text(json.dumps(summary, indent=2, allow_nan=False)+"\n")
    make_figure(ring, track, dry_track, summary)
    make_geometry_figure(ring, polar)


def make_figure(ring, fed, dry, data):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (ax, eff) = plt.subplots(1, 2, figsize=(11, 4.2), layout="constrained")
    for path, label, color in [(dry, "Axial support only", "#34769d"), (fed, "With radial wind capture", "#b65d24")]:
        ax.plot(np.hypot(path[:, 0],path[:, 1])/R, path[:, 2]/R, color=color, lw=2, label=label)
    ax.set(xlabel="Distance from polar axis  [solar radii]", ylabel="North z  [solar radii]", aspect="equal",
           title="Tug path after thrust and capture stop")
    ax.plot(ring.pos[0]/R, ring.pos[2]/R, "ko", ms=4)
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    for key, label, color in [("ring","Tug ring","#b65d24"),("hover","Light hover, south side","#34769d")]:
        rows = [r for r in data[key] if r.get("feasible",True)]
        grid = np.geomspace(rows[0]["u_km_s"], rows[-1]["u_km_s"], 85)
        curve = [ring_case(ring, speed*1000) if key == "ring" else hover_case(speed*1000)
                 for speed in grid]
        eff.plot(grid, [r["combined_N_W"]*1e6 for r in curve], label=label, color=color)
        eff.scatter([r["u_km_s"] for r in rows], [r["combined_N_W"]*1e6 for r in rows],
                    color=color, s=20)
    eff.set(xscale="log", xlabel="Nozzle speed relative to hardware  [km/s]",
            ylabel="Escaping axial thrust  [µN/delivered W]", title="Same mixed propellant and shared lift bill")
    eff.set_xticks([250, 450, 618, 1200, 5000], ["250", "450", "618", "1,200", "5,000"])
    eff.tick_params(axis="x", which="minor", labelbottom=False)
    eff.legend(frameon=False)
    fig.savefig(HERE/"out/tug_trade.png", dpi=170)
    plt.close(fig)


def make_geometry_figure(ring, polar):
    """Plot centerline trajectories in a meridional section at two different scales."""
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.8), layout="constrained")
    low_v = operating_state(ring, 618e3)
    high = Ring(10*R, np.cos(np.deg2rad(polar["colatitude_deg"])))
    cap_radius = float(PARAM["statite"]["radius_AU"])*AU
    colat = np.deg2rad(np.linspace(5,75,200))
    for ax in axes:
        ax.axhline(0, lw=.7, color="gray")
        ax.add_patch(plt.Circle((0,0), 1, color="#f4bb43"))
        ax.set_aspect("equal")
        ax.set_xlabel("Distance from polar axis  [solar radii]")
    axes[0].set_ylabel("North z  [solar radii]")
    axes[0].set(xlim=(-1.5,17), ylim=(-6,12), title="Launch geometry")
    axes[1].set(xlim=(-6,155), ylim=(-150,157), title="Passage through the cap sphere")
    axes[1].plot(cap_radius*np.sin(colat)/R,cap_radius*np.cos(colat)/R,
                 color="#333333", lw=3, label="North cap, 5°–75°")
    for geometry, vphi, axis, u, label, color in [
        (ring,low_v[2],low_v[3],618e3,"Low-latitude tug","#b65d24"),
        (high,polar["vphi_km_s"]*1000,np.array(polar["directed_axis"]),5e6,"Near-polar tug","#34769d")
    ]:
        initial = np.r_[geometry.pos, np.array([0,vphi,0])+u*axis]
        def rhs(_, state):
            return np.r_[state[3:], -MU*state[:3]/np.linalg.norm(state[:3])**3]
        def at_cap(_, state):
            return np.linalg.norm(state[:3])-cap_radius
        at_cap.terminal = True
        sol = solve_ivp(rhs,[0,1e6],initial,events=at_cap,rtol=1e-10,atol=1e-5,
                        dense_output=True,method="DOP853")
        if not sol.success or len(sol.t_events[0]) != 1:
            raise RuntimeError("plume centerline did not reach cap sphere")
        track = sol.sol(np.linspace(0,sol.t_events[0][0],500))
        rho = np.hypot(track[0],track[1])/R
        for ax in axes:
            ax.plot(rho,track[2]/R,color=color,lw=1.8,label=label)
            ax.plot(rho[0], track[2,0]/R,"o",color=color,ms=5)
        axes[1].plot(rho[-1],track[2,-1]/R,"x",color=color,ms=6)
    axes[0].annotate("Sun",(0,0),(2,1))
    axes[0].legend(loc="lower left",frameon=False,fontsize=8)
    axes[1].legend(loc="lower right",frameon=False,fontsize=8)
    fig.savefig(HERE/"out/ring_geometry.png",dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    run()
