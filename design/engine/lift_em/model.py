"""E2 non-laser lift screen. SI throughout. Run this file to regenerate out/."""
from dataclasses import asdict, dataclass, replace
from functools import lru_cache
from pathlib import Path
import csv
import json
import math

import numpy as np
from scipy.constants import (astronomical_unit as AU, Boltzmann as K, c,
                             e, electron_mass as ME, epsilon_0, mu_0 as MU,
                             proton_mass as MP, Stefan_Boltzmann as SIGMA)
from scipy.special import lambertw
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parent
R, GM, L = 6.957e8, 1.3271244e20, 3.828e26
RB = R + 2.1e6
V = 4e5
WORK = GM / R + V**2 / 2
BUDGET = 1e25
KAPPA = 1e-11  # rounded project conductivity
NODES = 256


def plasma_frequency(n):
    return np.sqrt(n * e**2 / (ME * epsilon_0)) / (2 * np.pi)


def gyro(field, mass=ME):
    return e * field / (2 * np.pi * mass)


def annulus(radius, outer, fill):
    return 2 * np.pi * radius**2 * (np.cos(np.deg2rad(5)) - np.cos(np.deg2rad(outer))) * fill


def rtv(t):
    """RTV A1, cgs emissivity coefficient converted to W m^3."""
    t = np.asarray(t)
    if np.any((t < 10**4.3) | (t > 1e7)):
        raise ValueError("RTV outside fitted temperature range")
    return 1e-13 * np.select(
        [t < 10**4.6, t < 10**4.9, t < 10**5.4, t < 10**5.75, t < 10**6.3],
        [10**-21.85, 1e-31 * t**2, 10**-21.2, 10**-10.4 / t**2, 10**-21.94],
        default=10**-17.73 * t**(-2/3))


def parker(r, t):
    """Exact isothermal transonic radial velocity, fully ionized H."""
    cs = np.sqrt(2 * K * t / MP)
    x = np.asarray(r) / (GM / (2 * cs**2))
    y = -np.exp(3 - 4 * np.log(x) - 4 / x)
    mach2 = -lambertw(y, np.where(x <= 1, 0, -1)).real
    return cs * np.sqrt(np.where(np.abs(x - 1) < 1e-7, 1., mach2))


def ff(n, t, freq):
    return 0.018 * 100 * 10 * (n / 1e6)**2 / (t**1.5 * freq**2)


def absorb(tau):
    return -np.expm1(-tau)


@dataclass(frozen=True)
class Scenario:
    outer_deg: float
    open_fill: float
    incidence_deg: float
    field_t: float
    tr_depth_m: float
    conduction_length_m: float
    evaporation_fraction: float


SCENARIOS = {
    "low": Scenario(10, .05, 60, .0003, 1e6, 1e7, 0),
    "central": Scenario(20, .25, 30, .001, 2e5, 5e7, .1),
    "high": Scenario(40, .75, 0, .003, 5e4, 1e8, 1),
}


@lru_cache(maxsize=256)
def profile(th, nodes=NODES):
    """Subsonic Parker column and kinematic outer continuation for radio transfer."""
    cs = np.sqrt(2 * K * th / MP)
    rs = GM / (2 * cs**2)
    ub = parker(RB, th)
    sub = np.geomspace(RB, rs, nodes + 1)
    post = np.geomspace(rs, 50 * R, nodes + 1)
    edges = np.r_[sub, post[1:]]
    r = np.sqrt(edges[1:] * edges[:-1])
    u = np.r_[parker(r[:nodes], th),
              np.sqrt(cs**2 + (V**2 - cs**2) * (1 - rs / r[nodes:]))]
    return r, np.diff(edges), (RB / r)**2 * ub / u, ub, cs


def tr_cells(t0, th, depth, min_fraction=0., nodes=NODES):
    # log T linear in height. Square the quadrature coordinate at the turning point.
    edge = min_fraction + (1 - min_fraction) * np.linspace(0, 1, nodes + 1)**2
    mid = (edge[1:] + edge[:-1]) / 2
    return t0 * (th / t0)**mid, depth * np.diff(edge)


def ray_depth(opacity, width, g_inner, g_outer):
    # Integrate 1/sqrt(g) for piecewise-linear squared radial refractive index.
    # A cell cut by a turning surface contributes only its accessible outer part.
    positive_out = np.maximum(0., g_outer)
    positive_in = np.maximum(0., g_inner)
    fraction = np.ones_like(positive_out)
    crossed = (g_inner < 0) & (g_outer > 0)
    fraction[crossed] = g_outer[crossed] / (g_outer[crossed] - g_inner[crossed])
    den = np.sqrt(positive_out) + np.sqrt(positive_in)
    return np.divide(2 * opacity * width * fraction, den,
                     out=np.zeros_like(positive_out), where=den > 0)


def layer_mass_flux(t0, th, ub):
    """Conserve mass and normal momentum through a thin subsonic TR (gravity neglected)."""
    cold_cs2, hot_cs2 = 2*K*t0/MP, 2*K*th/MP
    speed2 = ub**2
    term = hot_cs2 + speed2
    ratio = 2*cold_cs2 / (term + np.sqrt(term**2-4*speed2*cold_cs2))
    return ratio, ratio*ub


def layer_density_ratio(t, t0, u0):
    cs2 = 2*K*t/MP
    stress = 2*K*t0/MP + u0**2
    return (stress + np.sqrt(np.maximum(0.,stress**2-4*cs2*u0**2)))/(2*cs2)


def transfer(n0, t0, th, s, nodes=NODES, freq=None):
    """Incident power fractions. One inward pass ending at first turning surface."""
    freq = plasma_frequency(n0) if freq is None else freq
    critical = (freq/plasma_frequency(1))**2
    r, dr, ratio, ub, cs = profile(th, nodes)
    density_ratio,u0 = layer_mass_flux(t0,th,ub)
    nh = n0*density_ratio
    n = nh * ratio
    sin2 = np.sin(np.deg2rad(s.incidence_deg))**2
    edges = np.r_[RB, RB + np.cumsum(dr)]
    # The sonic point is a shared edge. Reconstruct edge densities from continuity.
    rs = GM/(2*cs**2)
    uedge = np.r_[parker(edges[:nodes+1], th),
                  np.sqrt(cs**2 + (V**2-cs**2)*(1-rs/edges[nodes+1:]))]
    g = 1 - nh*(RB/edges)**2*ub/uedge/critical - sin2*(RB/edges)**2
    dtau = ray_depth(ff(n, th, freq), dr, g[:-1], g[1:])
    tau_post = sum(dtau[nodes:])
    tau_hot = sum(dtau[:nodes])
    # Locally plane parallel in the thin TR. Cos(theta)^2 sets the turning density.
    turn_ratio = critical*(1-sin2)/n0
    stress = 2*K*t0/MP + u0**2
    # Density decreases outward. A ray turning in the corona never enters the TR.
    if turn_ratio <= density_ratio:
        start = 1.
    elif turn_ratio >= 1:
        start = 0.
    else:
        turn_temp = (stress/turn_ratio - (u0/turn_ratio)**2)*MP/(2*K)
        start = np.clip(np.log(turn_temp/t0) / np.log(th/t0), 0., 1.)
    temp, dz = tr_cells(t0, th, s.tr_depth_m, start, nodes)
    tr_n = n0 * layer_density_ratio(temp,t0,u0)
    if start == 1.:
        dtau_tr = np.zeros(nodes)
    else:
        # Evaluate the turning-point square-root integral at the edges.
        heights = np.r_[start, start + np.cumsum(dz)/s.tr_depth_m]
        gtr = 1 - sin2 - (n0/critical)*layer_density_ratio(t0*(th/t0)**heights,t0,u0)
        dtau_tr = ray_depth(ff(tr_n, temp, freq), dz, gtr[:-1], gtr[1:])
    trans = np.exp(-tau_post)
    hot = trans * absorb(tau_hot)
    incoming_tr = trans * np.exp(-tau_hot)
    fractions = (absorb(tau_post), hot, incoming_tr * absorb(sum(dtau_tr)),
                 incoming_tr * np.exp(-sum(dtau_tr)))
    # Density at 50% of absorbed energy, following the ray from outside inward.
    depths = np.r_[dtau[::-1], dtau_tr[::-1]]
    densities = np.r_[n[::-1], tr_n[::-1]]
    target = -np.log1p(-0.5 * (1 - fractions[-1]))
    mid_index = min(np.searchsorted(np.cumsum(depths), target), len(depths)-1)
    z_tr = RB - R - s.tr_depth_m + (np.cumsum(dz)-.5*dz + start*s.tr_depth_m)
    heights = np.r_[(r-R)[::-1], z_tr[::-1]]
    return fractions, densities[mid_index], heights[mid_index], trans * absorb(np.cumsum(dtau[:nodes][::-1])[::-1])


def minimum_flux(hot, warm, need, conduction, rad_tr, evap, enthalpy):
    """Two-layer inequalities. Conducted heat enters the TR exactly once."""
    def ratio(num, den):
        return float(max(0., num)) / float(den) if den > 0 else (0. if num <= 0 else math.inf)
    # Fwarm+C >= Rtr and Fhot+min(e*(Fwarm+C-Rtr), q*h) >= need+C.
    return max(ratio(rad_tr - conduction, warm),
               ratio(need + conduction - enthalpy, hot),
               ratio(need + conduction - evap*(conduction-rad_tr), hot + evap*warm))


def column(n0, t0, th, s, nodes=NODES, freq=None):
    p = 2 * n0 * K * t0
    r, dr, ratio, ub, cs = profile(th, nodes)
    density_ratio,u0 = layer_mass_flux(t0,th,ub)
    nh = n0*density_ratio
    q = MP * nh * ub
    bg = MP * 1e14 * parker(RB, 1.2e6)
    rad_hot = np.sum((nh*ratio[:nodes])**2 * rtv(th) * dr[:nodes] * (r[:nodes]/RB)**2)
    tr_t, dz = tr_cells(t0, th, s.tr_depth_m, nodes=nodes)
    rad_tr = np.sum((n0*layer_density_ratio(tr_t,t0,u0))**2 * rtv(tr_t) * dz)
    classical = (2/7) * KAPPA * (th**3.5 - t0**3.5) / s.conduction_length_m
    conduction = min(classical, nh * K * th * np.sqrt(K*th/ME))
    (post, hot, warm, unused), median, height, sub_exterior = transfer(n0, t0, th, s, nodes, freq)
    # Bernoulli at the sonic point = cs^2 for gamma=5/3, rs=GM/(2cs^2).
    gap = max(0., V**2/2 - cs**2)
    enthalpy = q * 2.5 * cs**2
    free_transport = minimum_flux(hot + post, warm, q*WORK + rad_hot, conduction,
                                  rad_tr, s.evaporation_fraction, enthalpy)
    sub_flux = minimum_flux(hot, warm, q*(WORK-gap) + rad_hot, conduction,
                            rad_tr, s.evaporation_fraction, enthalpy)
    required = max(sub_flux, q*gap / post if gap else 0.)
    # Every subsonic shell exterior to r must power the rise in Bernoulli
    # energy from r to the critical point if longitudinal transport is negligible.
    radial_edges = np.geomspace(RB, GM/(2*cs**2), nodes + 1)[:-1]
    bernoulli = .5*parker(radial_edges,th)**2 + 2.5*cs**2 - GM/radial_edges
    shell_rad = (nh*ratio[:nodes])**2 * rtv(th) * dr[:nodes] * (r[:nodes]/RB)**2
    exterior_need = q*(cs**2-bernoulli) + np.cumsum(shell_rad[::-1])[::-1]
    with np.errstate(over="ignore"):
        shell_flux = np.divide(exterior_need, sub_exterior, out=np.full(nodes,np.inf),
                               where=sub_exterior > 0)
    shell_required = max(required, np.max(shell_flux))
    return dict(n_cut_m3=n0, t_cut_K=t0, t_hot_K=th, n_hot_m3=nh, freq_Hz=plasma_frequency(n0) if freq is None else freq,
                n_median_abs_m3=median, median_altitude_m=height, hot_base_speed_m_s=ub, pressure_Pa=p,
                beta=p/(s.field_t**2/(2*MU)), gross_flux_kg_m2_s=q,
                induced_flux_kg_m2_s=max(0., q-bg), rad_hot_W_m2=rad_hot,
                rad_tr_W_m2=rad_tr, conduct_W_m2=conduction, post_fraction=post,
                sub_fraction=hot, tr_fraction=warm, uncredited_fraction=unused,
                required_W_m2=required, shell_W_m2=shell_required, redistributed_W_m2=free_transport,
                sonic_extra_J_kg=gap, evap_fraction=s.evaporation_fraction, enthalpy_W_m2=enthalpy, cold_inflow_m_s=u0)


def operate(row, area, budget, flux_key):
    f = row[flux_key]
    used = min(area, budget / f) if np.isfinite(f) else 0.
    rate = used * row["induced_flux_kg_m2_s"]
    power = used*f if used else 0.
    deposited = power*(1-row["uncredited_fraction"])
    return dict(area_m2=used, power_W=power, deposited_W=deposited,
                eta_deposited=rate*WORK/deposited if deposited else 0., mdot_kg_s=rate,
                eta_on=row["induced_flux_kg_m2_s"]*WORK/f, eta_budget=rate*WORK/budget if budget else 0.)


def scan():
    summary, records = {}, []
    densities = np.r_[(2e8/plasma_frequency(1))**2, np.geomspace(1e15, 1e18, 25)]
    for name, s in SCENARIOS.items():
        area = annulus(RB, s.outer_deg, s.open_fill)
        rows = [column(n, t, th, s) for n in densities for t in (2e4, 1e5)
                if 2*n*K*t <= s.field_t**2/(2*MU) for th in np.linspace(1e6, 4.8e6, 39)]
        summary[name] = {}
        for mode, key in (("local", "required_W_m2"), ("redistributed", "redistributed_W_m2"),
                          ("shell", "shell_W_m2")):
            at_power = {}
            for budget in [1e22, 1e23, 1e24, BUDGET, 4e25]:
                pairs = [(r, operate(r, area, budget, key)) for r in rows]
                r, op = max(pairs, key=lambda pair: pair[1]["mdot_kg_s"])
                at_power[f"{budget:.0e}"] = dict(**r, **op)
                if budget == BUDGET:
                    for r, op in pairs:
                        records.append(dict(scenario=name, mode=mode, **r, **op))
                    floors = {}
                    for floor in [1e10, 1e11, 1e12, 1e13]:
                        candidates = [(r, op) for r, op in pairs if op["mdot_kg_s"] >= floor]
                        if candidates:
                            r, op = max(candidates, key=lambda pair: pair[1]["eta_on"])
                            floors[f"{floor:.0e}"] = dict(**r, **op)
                        else:
                            floors[f"{floor:.0e}"] = None
                    at_power["best_on_efficiency_above_flow_floor"] = floors
            summary[name][mode] = at_power
    return summary, records


def radiator(power, temperature, emissivity=.9):
    return power / (emissivity * SIGMA * temperature**4)  # emitting face area


def near_sun(radius):
    flux = L / (4*np.pi*radius**2)
    return dict(irradiance_W_m2=flux, black_one_face_K=(flux/SIGMA)**.25,
                shield_two_faces_K=(.01*flux/(2*.9*SIGMA))**.25,
                cold_77K_allowed_absorptance=.9*SIGMA*77**4 / flux,
                carnot_work_per_cold_W=600/77-1)


def ring(field, recovery=.99, radius=1.1*R):
    # Prescribe axial field at the solar pole, not the vacuum center field.
    current = 2 * field * (radius**2 + R**2)**1.5 / (MU*radius**2)
    length = 2*np.pi*radius
    tape_count = math.ceil(current/55)
    solid_area = tape_count * .004 * 95e-6
    bundle = max(np.sqrt(solid_area/(.5*np.pi)), MU*current/(2*np.pi*1.))
    inductance = MU*radius*(np.log(8*radius/bundle)-2)
    stored = .5*inductance*current**2
    tension = MU*current**2/(4*np.pi)*(np.log(8*radius/bundle)-1)
    stroke = .01*R
    period = 2*np.sqrt(2*stroke/(GM/radius**2))  # ballistic in/out, no angular momentum
    field_work = field**2/(2*MU)*annulus(RB,20,.25)*stroke
    switch_loss = (1-recovery)*stored/period
    return dict(polar_field_T=field, ampere_turn=current, bundle_radius_m=bundle,
                tape_mass_kg=length*solid_area*8500, tape_count=tape_count,
                hoop_tension_N=tension, hoop_support_kg=tension/5e8*length*8000,
                inductance_H=inductance, stored_J=stored, stroke_m=stroke, period_s=period,
                recovery=recovery, switching_loss_W=switch_loss, ideal_PdV_W=field_work/period,
                tape_orbit_reset_J=length*solid_area*8500*GM*(1/(radius-stroke)-1/radius),
                support_orbit_reset_J=tension/5e8*length*8000*GM*(1/(radius-stroke)-1/radius),
                electric_field_V_m=R/2*field/(period/2),  # uniform flux disk estimate
                shield_projected_m2=2*bundle*length,
                dump_voltage_V=inductance*current/(period/2))


def coupling(z_ratio):
    return 4 * z_ratio / (1+z_ratio)**2


def wave(field, n, area, amplitude, z_ratio, useful, budget=BUDGET, direction=.5):
    rho = n*MP
    va = field/np.sqrt(MU*rho)
    launch_flux = (amplitude*field)**2 * va/MU
    capacity = area*launch_flux  # power in populated MHD modes, both directions
    bus_to_wave = .8*.8*coupling(z_ratio)  # receiver, inverter, impedance match
    wave_power = min(budget*bus_to_wave, capacity)
    mechanical = wave_power*direction*useful
    # Packing ideal adjacent loops with area pi*a^2. Delta B is RMS at their centers.
    tile_radius = 1e5
    current = 2*tile_radius*amplitude*field/MU
    tape_mass = (area/(np.pi*tile_radius**2) * 2*np.pi*tile_radius
                 * math.ceil(current/55) * .004 * 95e-6 * 8500)
    operating_power = wave_power/bus_to_wave
    return dict(vA_m_s=va, alfven_ohm=MU*va, flux_W_m2=launch_flux, area_m2=area,
                max_mode_W=capacity, rf_or_dc_bus_to_mode=bus_to_wave,
                power_W=operating_power, eta_on=bus_to_wave*direction*useful,
                eta_budget=mechanical/budget, energy_only_mdot_kg_s=mechanical/WORK,
                local_current_A_turn=current, local_tape_mass_kg=tape_mass,
                tile_count=area/(np.pi*tile_radius**2), wavelength_m_at_0p01Hz=va/.01)


def mechanisms():
    rings, waves, pumps = {}, {}, {}
    for (name,s), recovery, amplitude, z_ratio, useful, escaping in zip(
            SCENARIOS.items(), [.9,.99,.999], [.03,.1,.3], [.01,.1,1],
            [0., .25, .75], [0.,.1,1.]):
        a = annulus(1.1*R, s.outer_deg, s.open_fill)
        waves[name] = wave(s.field_t, 1e14, a, amplitude, z_ratio, useful)
        ring_case = ring(s.field_t, recovery)
        rings[name] = ring_case
        # One swept polar area across cases, as specified in ring(); bus receives 80%.
        cap = min(max(0., .8*BUDGET - ring_case["switching_loss_W"]), ring_case["ideal_PdV_W"])
        input_w = (cap + ring_case["switching_loss_W"])/.8
        mechanical = escaping*cap
        pumps[name] = dict(power_W=input_w, eta_on=mechanical/input_w,
                           eta_budget=mechanical/BUDGET, energy_only_mdot_kg_s=mechanical/WORK)
    ions = {}
    for (name, s), resonance, escape in zip(SCENARIOS.items(), [0.,.3,1.], [0.,.25,1.]):
        w = waves[name]
        # V3 supply speed, not a guaranteed rise in mass flux. Counts all material
        # crossing the driven aperture, so this is an upper limit on induced flow.
        mass_supply = MP*1e14*5e3*w["area_m2"]
        w["throughput_5km_s_kg_s"] = mass_supply
        w["required_flow_speed_m_s"] = w["energy_only_mdot_kg_s"]/(MP*1e14*w["area_m2"])
        w["supply_capped_kg_s"] = min(mass_supply,w["energy_only_mdot_kg_s"])
        w["supply_capped_eta_on"] = w["supply_capped_kg_s"]*WORK/w["power_W"]
        # Separate localized ion-resonant converter trial at the same feed aperture.
        # Input is a design load, not a measured ion-cyclotron antenna impedance.
        trial_power = w["power_W"]
        mech_fraction = .8*.8*resonance*escape
        rate = min(trial_power*mech_fraction/WORK, mass_supply)
        ions[name] = dict(power_W=trial_power, mode_and_escape_eta=mech_fraction,
                          supply_capped_kg_s=rate, eta_on=rate*WORK/trial_power,
                          eta_budget=rate*WORK/BUDGET, proton_resonance_Hz=gyro(s.field_t,MP))
    return dict(rings=rings, waves=waves, pumps=pumps, ions=ions,
                near_sun={str(rr):near_sun(rr*R) for rr in (1.1,2)},
                receiver_at_budget=dict(area_m2=BUDGET/1e6, areal_mass_kg=BUDGET/1e6*2,
                    waste_W=.2*BUDGET, radiator_600K_m2=radiator(.2*BUDGET,600)),
                cyclotron={str(n):dict(freq_Hz=plasma_frequency(n),
                    ECR_min_B_T=plasma_frequency(n)/gyro(1.),
                    proton_min_B_T=plasma_frequency(n)/gyro(1.,MP)) for n in (1e15,1e16,1e17,1e18)})


def initial_column(freq):
    """Upper bound on cold-start transmission into T<20 kK. Fontenla 1990 table 2."""
    # Truncated measured-model interval; assume a transparent corona above it.
    z_km = np.array([2110.03,2106.01,2102.18,2099.27,2097.31,2095.88,2094.45])
    ne = 1e6*np.array([6.167e9,6.914e9,8.077e9,9.802e9,1.263e10,1.747e10,2.429e10])
    t = np.array([102600.,90640.,75770.,60010.,45260.,31990.,20270.])
    nc = (freq/plasma_frequency(1.))**2
    if nc <= max(ne):
        return 0.  # turning before the lower boundary
    dt = ray_depth(ff(np.sqrt(ne[1:]*ne[:-1]), np.sqrt(t[1:]*t[:-1]), freq),
                   -np.diff(z_km)*1000, 1-ne[1:]/nc, 1-ne[:-1]/nc)
    return np.exp(-sum(dt))


def min_transport_depth(t0, th, available, stream, nodes=NODES):
    """Necessary layer thickness wherever the free-stream cap exceeds heat available."""
    edges = np.geomspace(t0,th,nodes+1)
    segments = (2/7)*KAPPA*np.diff(edges**3.5)
    return np.sum(segments[stream > available])/available


def balanced_column(n0,t0,freq,s):
    """Solve T_hot and incident flux from both zone budgets at prescribed pressure."""
    def balance(th):
        r = column(n0,t0,th,s,freq=freq)
        q, gap = r["gross_flux_kg_m2_s"], r["sonic_extra_J_kg"]
        f = q*gap/r["post_fraction"]
        tr_net = r["tr_fraction"]*f + r["conduct_W_m2"]-r["rad_tr_W_m2"]
        recycled = min(r["evap_fraction"]*max(0.,tr_net),r["enthalpy_W_m2"])
        excess = (r["sub_fraction"]*f + recycled - r["conduct_W_m2"] - r["rad_hot_W_m2"]
                  - q*(WORK-gap))
        return excess,tr_net,f,r
    temps = np.linspace(1e6,4.8e6,15)
    residuals = [balance(t)[0] for t in temps]
    roots = []
    for i,(lo,hi) in enumerate(zip(temps[:-1],temps[1:])):
        if residuals[i]*residuals[i+1] >= 0:
            continue
        th = brentq(lambda temp: balance(temp)[0], lo, hi)
        excess,tr_net,f,r = balance(th)
        if tr_net < 0:
            continue
        # Conductive redistribution needed to supply each exterior subsonic shell.
        rad, dr, density, ub, cs = profile(th)
        edges = np.geomspace(RB, GM/(2*cs**2), NODES+1)[:-1]
        b = .5*parker(edges,th)**2 + 2.5*cs**2 - GM/edges
        shell_rad = (r["n_hot_m3"]*density[:NODES])**2*rtv(th)*dr[:NODES]*(rad[:NODES]/RB)**2
        outside = np.cumsum(shell_rad[::-1])[::-1]+r["gross_flux_kg_m2_s"]*(cs**2-b)
        *_, exterior_abs = transfer(n0,t0,th,s,freq=freq)
        transport = (outside-f*exterior_abs)*(RB/edges)**2
        gradient = -transport/(KAPPA*th**2.5)
        delta = np.r_[0., np.cumsum(gradient*dr[:NODES])]
        free_stream = r["n_hot_m3"]*density[:NODES]*K*th*np.sqrt(K*th/ME)
        other_tr_sink = tr_net - min(s.evaporation_fraction*tr_net,r["enthalpy_W_m2"])
        stream_bottom = n0*K*t0*np.sqrt(K*t0/ME)
        classical_bottom = KAPPA*t0**3.5*np.log(th/t0)/s.tr_depth_m
        # Integrating the steady energy equation down from the top gives
        # Fcond(z) <= Ctop + Htr when upward advected energy increases with z.
        # Radiation only lowers this ceiling. Allow zero thickness in saturated cells.
        temps_mid = np.geomspace(t0,th,NODES+1)
        temps_mid = np.sqrt(temps_mid[1:]*temps_mid[:-1])
        density_mid = n0*layer_density_ratio(temps_mid,t0,r["cold_inflow_m_s"])
        stream = density_mid*K*temps_mid*np.sqrt(K*temps_mid/ME)
        available = r["conduct_W_m2"] + f*r["tr_fraction"]
        lower_depth = min_transport_depth(t0,th,available,stream)
        r.update(min_TR_depth_m=lower_depth, min_TR_depth_over_trial=lower_depth/s.tr_depth_m,
                 other_TR_sink_W_m2=other_tr_sink, bottom_stream_W_m2=stream_bottom,
                 bottom_classical_W_m2=classical_bottom,
                 cold_sink_over_stream=other_tr_sink/stream_bottom,
                 cold_sink_over_classical=other_tr_sink/classical_bottom, balance_W_m2=f, sub_residual_W_m2=excess, tr_net_W_m2=tr_net,
                 implied_temperature_span_over_Th=np.ptp(delta)/th,
                 max_transport_over_free_stream=np.max(abs(transport)/free_stream))
        roots.append(dict(**r, **operate(r,annulus(RB,s.outer_deg,s.open_fill),
                                         BUDGET,"balance_W_m2")))
    return roots


def balanced_search(out):
    fields = ("n_cut_m3","t_cut_K","n_hot_m3","t_hot_K","freq_Hz","power_W",
              "deposited_W","mdot_kg_s","eta_on","eta_budget","median_altitude_m",
              "implied_temperature_span_over_Th","max_transport_over_free_stream",
              "cold_sink_over_stream","cold_sink_over_classical","other_TR_sink_W_m2",
              "min_TR_depth_m","min_TR_depth_over_trial")
    retained = {}
    with (out/"energy_roots.csv").open("w",newline="") as file:
        writer = csv.DictWriter(file,fieldnames=("scenario", *fields))
        writer.writeheader()
        for name,s in SCENARIOS.items():
            rows = []
            for n in np.geomspace(1e15,1e18,13):
                for t0 in [2e4,1e5]:
                    if 2*n*K*t0 > s.field_t**2/(2*MU):
                        continue
                    for ghz in [.284,.705,1.4,2.45,3.28,5.8,8.98]:
                        for r in balanced_column(n,t0,ghz*1e9,s):
                            entry = {k:r[k] for k in fields}
                            rows.append(entry)
                            writer.writerow(dict(scenario=name,**entry))
            eligible = [r for r in rows if r["eta_on"] >= .1 and r["mdot_kg_s"] >= 1e10]
            best = {}
            for span in [.1,.3,1.,float("inf")]:
                subset = [r for r in eligible if r["implied_temperature_span_over_Th"] <= span
                          and r["max_transport_over_free_stream"] <= 1]
                best[str(span)] = max(subset,key=lambda r:r["mdot_kg_s"],default=None)
            cold_checks = {}
            for which in ["cold_sink_over_stream","cold_sink_over_classical"]:
                candidates = [r for r in rows if r["implied_temperature_span_over_Th"] <= .3
                              and r["max_transport_over_free_stream"] <= 1 and r[which] <= 1]
                cold_checks[which] = dict(count=len(candidates), best_at_eta_0p1=max(
                    (r for r in candidates if r["eta_on"]>=.1),
                    key=lambda r:r["mdot_kg_s"],default=None))
            retained[name] = dict(cold_checks=cold_checks, roots=len(rows), passing_energy_and_rate=len(eligible),
                                  largest_rate_by_allowed_relative_temperature_span=best)
    return retained


def matched_boundary():
    """Tune carrier until the required TR sink equals conduction at its cold edge."""
    rows = []
    for name in ["central","high"]:
        s = SCENARIOS[name]
        for n in [1e16,2e16,10**16.5,10**16.75,1e17,10**17.5,1e18]:
            if 2*n*K*1e5 > s.field_t**2/(2*MU):
                continue
            def state(ghz):
                return balanced_column(n,1e5,ghz*1e9,s)
            previous = None
            for ghz in [.284,.4,.55,.705,.9,1.4,2.45,3.28,5.8,8.98]:
                roots = state(ghz)
                if len(roots) != 1:
                    previous = None
                    continue
                residual = roots[0]["cold_sink_over_classical"] - 1
                if previous and residual*previous[1] < 0:
                    f = brentq(lambda hz: state(hz)[0]["cold_sink_over_classical"]-1,
                               previous[0],ghz)
                    r = state(f)[0]
                    top_classical = KAPPA*r["t_hot_K"]**3.5*np.log(r["t_hot_K"]/1e5)/s.tr_depth_m
                    r.update(scenario=name, top_profile_classical_W_m2=top_classical,
                             top_profile_stream_W_m2=r["n_hot_m3"]*K*r["t_hot_K"]*
                             np.sqrt(K*r["t_hot_K"]/ME))
                    rows.append(r)
                previous = (ghz,residual)
    return rows


def diagnostics():
    s = SCENARIOS["central"]
    points = {}
    # First two are pressure anchors from Fontenla et al. 1990, Table 2.
    for name, n0, t0, th, angle in [
        ("published_TR_pressure", 6.167e15, 1.026e5, 2e6, 30),
        ("published_upper_chrom_pressure", 2.429e16, 2.027e4, 2e6, 30),
        ("candidate", 10**17.125, 1e5, 3.5e6, 30),
        ("candidate_grazing", 10**17.125, 1e5, 3.5e6, 75),
        ("candidate_at_2MK", 10**17.125, 1e5, 2e6, 30),
    ]:
        col = column(n0, t0, th, replace(s, incidence_deg=angle))
        points[name] = dict(**col, **operate(col, annulus(RB,s.outer_deg,s.open_fill),
                                            BUDGET, "shell_W_m2"))
    # Direct RF payload reference at the provisional 0.4 AU test distance.
    trial = points["candidate"]
    collector_flux = L/(4*np.pi*(.4*AU)**2)
    area = trial["area_m2"]
    bands = {}
    for ghz in [.2, .284, .705, 1.4, 2.45, 3.278775356044445, 5.8, 8.98]:
        col = column(trial["n_cut_m3"],1e5,3.5e6,s,freq=ghz*1e9)
        op = operate(col,area,BUDGET,"shell_W_m2")
        bands[f"{ghz:.4g}"] = dict(**{k:col[k] for k in ["post_fraction","sub_fraction",
            "tr_fraction","uncredited_fraction","n_median_abs_m3","median_altitude_m"]}, **op,
            cold_start_transmission_upper=initial_column(ghz*1e9))
    best_band = column(trial["n_cut_m3"],1e5,3.5e6,s,freq=2.45e9)
    op = operate(best_band,area,BUDGET,"shell_W_m2")
    points["candidate_2p45"] = dict(**best_band,**op)
    for row in points.values():
        f = row["shell_W_m2"]
        q = row["gross_flux_kg_m2_s"]
        c_down = row["conduct_W_m2"]
        net_tr = f*row["tr_fraction"] + c_down - row["rad_tr_W_m2"]
        returned = min(max(0., net_tr)*s.evaporation_fraction,row["enthalpy_W_m2"])
        row["other_TR_sink_W_m2"] = net_tr - returned
        row["excess_subsonic_W_m2"] = (f*row["sub_fraction"] + returned
            - c_down - row["rad_hot_W_m2"] - q*(WORK - row["sonic_extra_J_kg"]))
        row["excess_supersonic_W_m2"] = f*row["post_fraction"] - q*row["sonic_extra_J_kg"]
    f,p = best_band["freq_Hz"],op["power_W"]
    footprint = 2.44*(c/f)*(.4*AU)/5000
    return dict(points=points, fixed_atmosphere_GHz=bands, energy_balanced={
        "published_pressure_2p45":balanced_column(6.167e15,1.026e5,2.45e9,s),
        "central_1p4":balanced_column(10**16.5,1e5,1.4e9,s),
        "candidate_2p45":balanced_column(trial["n_cut_m3"],1e5,2.45e9,s),
        "candidate_3p28":balanced_column(trial["n_cut_m3"],1e5,trial["freq_Hz"],s)}, interface=dict(freq_Hz=f, spot_diameter_m=footprint,
        pointing_0p1radius_rad=.05*footprint/(.4*AU), patch_flux_W_m2=p/area,
        incident_beam_normal_W_m2=p/area/np.cos(np.deg2rad(30)),
        collector_m2_at_chain_0p10=p/(.1*collector_flux),
        collector_m2_at_chain_0p25=p/(.25*collector_flux),
        intercepted_solar_W_low=p/.25,intercepted_solar_W_high=p/.1))


def plot_screen(rows, diagnostics, out):
    import os
    import tempfile
    # Keep font-cache writes inside the assigned directory, including on first use.
    with tempfile.TemporaryDirectory(dir=out) as cache:
        os.environ["MPLCONFIGDIR"] = cache
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), layout="constrained")
        ax = axes[0]
        for name, color in zip(SCENARIOS, ["#546577", "#176781", "#ae4d13"]):
            best = {}
            for row in rows:
                if row["mode"] == "shell" and row["scenario"] == name:
                    n = row["n_cut_m3"]
                    best[n] = max(best.get(n,0),row["mdot_kg_s"])
            ax.loglog(list(best), list(best.values()), ".-", label=name, color=color)
        ax.axhspan(1e10,1e13,color="#b7c4a4",alpha=.20)
        ax.set(xlabel="Assumed cutoff-layer electron density (m⁻³)",
               ylabel="Maximum incremental wind (kg/s)", title="Power ceiling 10²⁵ W • finite open area")
        ax.legend(frameon=False)
        ax = axes[1]
        bands = diagnostics["fixed_atmosphere_GHz"]
        freq = [float(k) for k in bands]
        for key,label,color in [("post_fraction","Above sonic point","#604785"),
                                ("sub_fraction","Subsonic corona","#176781"),
                                ("tr_fraction","Transition region","#ae4d13")]:
            ax.semilogx(freq,[v[key] for v in bands.values()],"o-",label=label,color=color)
        ax.set(xlabel="Incident frequency (GHz)",ylabel="Fraction of incident power absorbed",
               ylim=(-.03,1.03),title="Fixed 3.5 MK wind • 30° incidence")
        ax.legend(frameon=False)
        for ax in axes:
            ax.grid(alpha=.18,which="both")
        fig.savefig(out/"rf_screen.png",dpi=170)
        plt.close(fig)


def handoff(roots):
    # Pinned integrated DS-10 snapshot. The parallel architecture task can revise its file.
    gateway = 0.0006783992314390768
    sunlight = 9.156097499999999e24
    r = min(roots, key=lambda row: abs(row["freq_Hz"]-914e6))
    power = 1e10*WORK/r["eta_on"]
    angle = 2.44*c/r["freq_Hz"]/5000
    return dict(status="UNVERIFIED test load only; thin-layer transport check fails",
                credited_station_feed_kg_s=0, axis="ecliptic north", clear_half_angle_deg=5,
                cap_AU=.688, station_AU=.4, reference_work_J_kg=WORK,
                recommended_test_band_Hz=[.7e9,1.4e9],
                illustrative_frequency_Hz=r["freq_Hz"], incident_RF_flux_W_m2=r["balance_W_m2"],
                incident_power_for_1e10_kg_s_W=power, open_area_for_1e10_kg_s_m2=power/r["balance_W_m2"],
                illustrative_aperture_m=5000, first_null_diameter_at_0p4_AU_m=angle*.4*AU,
                pointing_0p1_spot_radius_rad=.05*angle, illustrative_incidence_deg=0,
                capture_fraction=None, receiver="solar plasma",
                ds10_revision="2 integrated", ds10_interface_sha256=
                "f58028ccea23d0ed0cf404bcc27f5a7b7c1d326c235c839ce6c4ef892d616365",
                gateway_RF_per_collected_W=gateway, full_belt_collected_W=sunlight,
                conditional_gateway_W=gateway*sunlight, conditional_native_RF_W=.1*sunlight,
                native_payload_installed=False, firm_engine_service_W=0,
                collected_W_via_gateway=power/gateway,
                collected_W_alternative_0p25_to_0p10=[power/.25,power/.1])


def main():
    out = ROOT / "out"
    out.mkdir(exist_ok=True)
    cases, rows = scan()
    # CSV with a modest number of significant digits for the full parameter sweep.
    with (out / "wind_grid.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        for row in rows:
            writer.writerow({k:format(v, ".8g") if isinstance(v, float) else v for k,v in row.items()})
    data = dict(scenarios={k:asdict(v) for k,v in SCENARIOS.items()}, rf=cases,
                specific_work_J_kg=WORK, diagnostics=diagnostics(), hardware=mechanisms(),
                balanced_scan=balanced_search(out), cold_boundary_roots=matched_boundary())
    (out / "engine_interface.json").write_text(json.dumps(handoff(data["cold_boundary_roots"]),
                                                        indent=2,allow_nan=False) + "\n")
    plot_screen(rows, data["diagnostics"], out)
    (out / "results.json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
