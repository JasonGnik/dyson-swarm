"""R3a design screens. All dimensional inputs are SI unless labeled otherwise."""
import csv
import json
from dataclasses import asdict, dataclass
from math import acos, cos, exp, hypot, log, pi, radians, sin, sqrt
from pathlib import Path

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import j1

HERE = Path(__file__).resolve().parent
PROFILE = HERE.parent / "alfven/out/profile_extra_0.csv"
PORT = HERE.parents[1] / "swarm/architecture/out/engine_interface.json"
R, GM, L_SUN = 6.957e8, 1.3271244e20, 3.828e26
MU, EPS, C = 4e-7*pi, 8.8541878128e-12, 299792458.
MP, ME, E, KB, SB = 1.672621924e-27, 9.1093837e-31, 1.602176634e-19, 1.380649e-23, 5.670374419e-8
F_CAP, CAP_PER_W, PUSH, WORK = 2.82e17, 2.41e-9, 1.37e-6, 0.843
BASE = 1.005


# Project design choices, UNVERIFIED as installed hardware or usable solar forcing.
@dataclass(frozen=True)
class Article:
    radius_Rsun: float = 6.
    separation_m: float = 20000.
    contact_radius_m: float = 3000.
    current_rms_A: float = 100.
    frequency_Hz: float = 0.01
    spine_section_m2: float = 0.01
    spoke_section_m2: float = 0.0001
    spokes_per_end: int = 24
    heads_per_spoke: int = 4
    contact_pair_drop_V: float = 40.
    converter_eff: float = 0.90
    receiver_eff: float = 0.30
    receiver_irradiance_W_m2: float = 11000.
    collector_utilization: float = 0.5
    cold_radiator_K: float = 300.
    cold_leak_W_m2: float = 50.
    inclination_deg: float = 82.
    polar_inner_deg: float = 5.
    polar_outer_deg: float = 30.


def alfven_speed(field, density):
    return abs(field) / np.sqrt(MU*density)


def conductance(speed):
    return 1/(MU*speed)


def irradiance(radius):
    return L_SUN/(4*pi*(radius*R)**2)


def beta(mass_per_area, optical_coefficient=2.):
    return optical_coefficient*L_SUN/(4*pi*C*GM*mass_per_area)


def resistance(resistivity, length, section):
    return resistivity*length/section


def equilibrium(heat_W, emitting_area_m2, emissivity):
    return (heat_W/(SB*emissivity*emitting_area_m2))**0.25


def disk_factor(separation, radius):
    """Two disjoint uniform circular current patches in an infinite transverse sheet."""
    if separation < 2*radius or radius <= 0:
        raise ValueError("current patches must be disjoint and have positive radius")
    return (log(separation/radius)+0.25)/pi


def wing_load(va, flow, geometry):
    if flow >= va or flow < 0:
        raise ValueError("two outgoing half-spaces require sub-Alfvenic radial outflow")
    yin = conductance(va-flow)
    yout = conductance(va+flow)
    return geometry/(yin+yout), yin/(yin+yout)


def passive_sheet(field, speed, length, width, va):
    # Low-Mach, complete-obstacle, two-wing normalization in the plasma frame.
    return 2*(field*speed)**2*conductance(va)*length*width


def band_fraction(length, radius, speed, carrier, low, high):
    """Random-phase AC, translating parallel to dipole. Fraction of time-integrated
    ideal shear-wave energy on plasma flux labels in both signs of the band."""
    if speed == 0:
        return float(low <= abs(carrier) <= high)
    factor = 2*pi*length/abs(speed)
    ratio = radius/length

    def spectrum(p):
        p = abs(p)
        if p == 0:
            return 0.
        def disk_filter(t):
            k = ratio*p/cos(t)
            return (2*j1(k)/k)**2
        # dq/(p²+q²) = dt/|p|. Both signs of transverse q.
        integral = quad(disk_filter, 0, pi/2, epsabs=2e-8, limit=100)[0]
        return 2*sin(p/2)**2*integral/(pi*pi*p)

    power = 0.
    for left, right in [(-high, -low), (low, high)]:
        lo, hi = factor*(left-carrier), factor*(right-carrier)
        power += quad(spectrum, lo, hi, points=[0] if lo < 0 < hi else [])[0]
    return power/disk_factor(length, radius)


class Tube:
    def __init__(self):
        self.rows = np.genfromtxt(PROFILE, delimiter=",", names=True)
        self.x = self.rows["r_Rsun"]
        self.bb = self.rows["vA_m_s"][0]*sqrt(MU*self.rows["rho_kg_m3"][0])

    def state(self, x):
        if np.any(np.asarray(x) < self.x[0]) or np.any(np.asarray(x) > self.x[-1]):
            raise ValueError("outside R2d profile")
        def interp(col):
            return np.exp(np.interp(np.log(x), np.log(self.x), np.log(self.rows[col])))
        area, rho = interp("A_over_Ab"), interp("rho_kg_m3")
        field = self.bb/area
        return area, rho, field, interp("u_m_s"), alfven_speed(field, rho), interp("T_K"), interp("dv_rms_m_s")

    def path(self, radius, damping_length_m=1e6):
        x = np.linspace(BASE, radius, 3001)
        area, _, _, u, va, _, dv = self.state(x)
        if np.any(va <= u):
            raise ValueError("sunward characteristic blocked")
        dt_dr = R/(va-u)
        tau = np.trapezoid(dt_dr*2*dv/(damping_length_m*np.sqrt(area)), x)
        return float(np.trapezoid(dt_dr, x)), float(tau), (1-u[-1]/va[-1])/(1-u[0]/va[0])


def environment(tube, radius, article):
    area, rho, field, u, va, temp, _ = tube.state(radius)
    n = rho/MP
    vk = sqrt(GM/(radius*R))
    # Rigid rotation illustration around a pole aligned with the axis, 15 deg off-pole.
    corot = 2*pi/(27*86400)*radius*R*sin(radians(15))
    geom = disk_factor(article.separation_m, article.contact_radius_m)
    rw, inward = wing_load(va, u, geom)
    travel, tau, wkb = tube.path(radius)
    return dict(r_Rsun=radius, area_over_base=area, B_T=field, n_m3=n,
                u_m_s=u, vA_m_s=va, Sigma_A_S=conductance(va), T_K=temp,
                orbital_m_s=vk, corotation_m_s=corot, solar_W_m2=irradiance(radius),
                orbital_Em_V_m=vk*field, stationary_Em_V_m=corot*field,
                orbital_sheet_W=passive_sheet(field,vk,article.separation_m,2*article.contact_radius_m,va),
                statite_sheet_W=passive_sheet(field,corot,article.separation_m,2*article.contact_radius_m,va),
                wing_R_ohm=rw, driven_both_W=rw*article.current_rms_A**2,
                driven_inward_W=rw*article.current_rms_A**2*inward,
                inward_fraction=inward, travel_s=travel, cascade_tau_1Mm=tau,
                inward_action_to_power_factor=wkb, ion_inertial_m=sqrt(MP/(MU*n*E**2)),
                fpe_Hz=sqrt(n*E**2/(ME*EPS))/(2*pi), fci_Hz=E*field/(2*pi*MP),
                fce_Hz=E*field/(2*pi*ME))


# Aged pure W wire, Forsythe & Watson table (see report). Interpolate only within bracket.
W_T = np.arange(1500., 2501., 100.)
W_RES = np.array([39.50,42.67,45.88,49.12,52.40,55.71,59.05,62.42,65.82,69.25,72.71])*1e-8
W_EPS = np.array([.192,.207,.222,.236,.248,.259,.269,.278,.286,.294,.301])


def hot_wire(flux, section, current):
    diameter = 2*sqrt(section/pi)
    def balance(temp):
        return (pi*diameter*SB*np.interp(temp,W_T,W_EPS)*temp**4
                - 0.40*flux*diameter - current**2*np.interp(temp,W_T,W_RES)/section)
    temp = brentq(balance, W_T[0], W_T[-1])
    return temp, np.interp(temp,W_T,W_RES)


def step_reflection(impedance_ratio):
    """Power reflection coefficient of a sharp, passive interface at rest."""
    return ((impedance_ratio-1)/(impedance_ratio+1))**2


def orbit_window(inclination_deg, inner_deg, outer_deg):
    """Fraction of a circular orbit in one annulus and mean absolute axial cosine."""
    tilt = sin(radians(inclination_deg))
    if tilt <= cos(radians(outer_deg)):
        return 0., 0.
    outer = acos(cos(radians(outer_deg))/tilt)
    inner = acos(min(1., cos(radians(inner_deg))/tilt))
    width = outer-inner
    return width/pi, tilt*(sin(outer)-sin(inner))/width


def article_budget(spec, env):
    I, L, a, N = spec.current_rms_A, spec.separation_m, spec.contact_radius_m, spec.spokes_per_end
    heads = 2*N*spec.heads_per_spoke
    flux = env["solar_W_m2"]
    ts, rs = hot_wire(flux, spec.spine_section_m2, I)
    tt, rt = hot_wire(flux, spec.spoke_section_m2, I/N)
    metal_R = resistance(rs,L,spec.spine_section_m2) + 2*(8/15)*resistance(rt,a,N*spec.spoke_section_m2)
    wire_heat = I**2*metal_R
    contact_heat = 2*sqrt(2)/pi*I*spec.contact_pair_drop_V
    wave = env["driven_both_W"]
    period = 2*pi*sqrt((spec.radius_Rsun*R)**3/GM)
    duty, _ = orbit_window(spec.inclination_deg,spec.polar_inner_deg,spec.polar_outer_deg)
    speed = hypot(env["orbital_m_s"], env["corotation_m_s"])
    mean_abs_I = 2*sqrt(2)*I/pi
    # Opposite equal-y contacts can exchange bias energy. Use the full edge
    # voltage and charge 5% throughput loss at both segmented pads.
    edge_bias = speed*env["B_T"]*a
    bias_throughput = 2*edge_bias*mean_abs_I
    bias_storage = 2*edge_bias*sqrt(2)*I/(2*pi*spec.frequency_Hz)
    off_energy = 1000*(1-duty)*period
    recharge = off_energy/(0.85*duty*period)
    aux = 30*heads+1000.+recharge+0.05*bias_throughput  # keeper/heaters and controller when enabled
    bus = (wave+wire_heat+contact_heat)/spec.converter_eff + aux
    optical = bus/spec.receiver_eff
    jt = E*env["n_m3"]*sqrt(KB*env["T_K"]/(2*pi*ME))
    collecting_area = sqrt(2)*I/(spec.collector_utilization*jt)  # one receiving end per half-cycle
    pv = optical/spec.receiver_irradiance_W_m2
    # Conservatively assign even contact losses to cooling. Credit only the off-window
    # service energy as exported in time. Charge all storage losses during the pass.
    cold_heat = optical-wave-wire_heat-off_energy/(duty*period)
    rad = cold_heat/(0.9*SB*spec.cold_radiator_K**4-spec.cold_leak_W_m2)
    # Distributed cold collector backs may run warmer. A 50 W/m² parasitic load
    # on each collector is rejected on its own sky-facing area, independent of hub.
    shield = 1.2*(2*collecting_area + rad + pv)
    metal_density = 19300.  # rounded procurement assumption
    xenon = heads*1e-6/60/0.022414*0.1313  # 1 sccm per head at STP, assumed on-window
    masses = dict(tungsten_spine=metal_density*L*spec.spine_section_m2,
                  tungsten_spokes=metal_density*2*N*a*spec.spoke_section_m2,
                  molybdenum_collectors=2*collecting_area*1.03,  # 0.10 mm, nominal 10300 kg/m³
                  shield_and_baffles=16*shield, receiver_and_coldplate=4*pv,
                  radiator_pipes_and_pumps=6*rad, cathodes_feed_and_isolators=6*heads,
                  switchgear_and_control=500+(bus+bias_throughput)/500,
                  bias_energy_buffer=bias_storage/2000, off_window_battery=off_energy/360000, truss_and_insulators=105*(L+2*N*a),
                  xenon_one_year=xenon*duty*365.25*86400)
    mass = sum(masses.values())
    proj_area = 8*(L+2*N*a)+shield+2*sqrt(spec.spine_section_m2/pi)*L+2*N*a*2*sqrt(spec.spoke_section_m2/pi)
    b = beta(mass/proj_area)
    # Symmetric half-module root load screen. Exposed projected area is deliberately
    # summed without shadow overlap. 100 m truss depth; two compression chords.
    tide = 3*(2*pi/period)**2*(L/2+a)
    force_bound = 2*flux*proj_area/C + mass*tide + sqrt(2)*I*L*env["B_T"]
    chord_inertia = pi*(0.8**4-0.792**4)/64
    euler = pi**2*60e9*chord_inertia/20**2
    band = band_fraction(L,a,speed,spec.frequency_Hz,1/1800,1/20)
    return dict(chord_Euler_N=euler, symmetric_chord_load_N=0.5*force_bound*(L/2+a)/(2*100),
                bias_processed_W=bias_throughput, bias_edge_V=edge_bias, bias_buffer_J=bias_storage,
                off_window_J=off_energy, recharge_W=recharge, mass_kg=masses, total_kg=mass, bus_W=bus, optical_W=optical, both_wings_W=wave,
                inward_W=env["driven_inward_W"], wire_heat_W=wire_heat, wire_R_ohm=metal_R,
                spine_K=ts, spoke_max_K=tt, contact_heat_W=contact_heat, aux_W=aux,
                converter_loss_W=bus-aux-wave-wire_heat-contact_heat,
                collector_thermal_J_A_m2=jt, one_collector_m2=collecting_area,
                collector_footprint_fill=collecting_area/(pi*a*a), receiver_m2=pv,
                cold_heat_W=cold_heat, radiator_m2=rad, shield_m2=shield,
                shield_K=equilibrium(.16*flux,1,.85), projected_area_m2=proj_area,
                beta_upper=b, hover_loading_kg_m2=beta(1.), orbital_period_s=period, geometric_duty=duty,
                Xe_kg_s_on=xenon, tube_crossing_s=(L+2*a)/speed, band_fraction=band,
                band_fraction_1mHz_to_1Hz=band_fraction(L,a,speed,spec.frequency_Hz,.001,1.),
                one_period_track_m=speed/spec.frequency_Hz, laser_force_N=optical/C,
                fail_periapsis_m=spec.radius_Rsun*R*(1-b)/(1+b),
                lorentz_peak_N=sqrt(2)*I*L*env["B_T"], worst_emf_V=speed*env["B_T"]*L,
                solar_force_upper_N=2*flux*proj_area/C, tidal_accel_m_s2=3*(2*pi/period)**2*(L/2+a),
                eta_local_both=wave/bus, eta_local_inward=env["driven_inward_W"]/bus)


def loop_screen(tube, radius, loop_radius=1e5, section=0.01, resistivity=5.571e-7):
    # Optimistic magnetic coupling into one loop-sized basal patch. Dipole orientation
    # favorable modulus, although pure axial delta B parallel to radial B does not launch shear.
    distance = (radius-BASE)*R
    relative_field = (1+(distance/loop_radius)**2)**-1.5
    db_per_amp = MU/(2*loop_radius)*relative_field
    va = tube.state(BASE)[4]
    radiation_R = pi*loop_radius**2*db_per_amp**2*va/MU
    metal_loss_R = resistance(resistivity,2*pi*loop_radius,section)
    return dict(radius_Rsun=radius, field_fraction=relative_field, wave_equiv_ohm=radiation_R,
                metal_ohm=metal_loss_R, patch_eff=radiation_R/(radiation_R+metal_loss_R),
                # Giving the central field to an entire disk of stand-off radius.
                broad_patch_scale=radiation_R*max(1,(distance/loop_radius)**2)/metal_loss_R)


def beam_screen(tube, radius):
    _, rho, _, _, va, _, _ = tube.state(radius)
    intensity, beam_eV = 11000., 1e4
    vb = sqrt(2*beam_eV*E/MP)
    x = np.linspace(BASE,radius,4001)
    column = np.trapezoid(tube.state(x)[1]/MP, x)*R
    return dict(radiation_stress_wave_per_W=4*intensity/(C*C*rho*va),
                base_stress_wave_per_W=4*intensity/(C*C*tube.state(BASE)[1]*tube.state(BASE)[4]),
                neutral_eV=beam_eV, neutral_speed_m_s=vb, neutral_kg_s_per_W=2/vb**2,
                neutral_momentum_N_per_W=2/vb, column_m2=column,
                cross_section_for_unit_depth_m2=1/column,
                charge_exchange_1s_tau_at_fixed_10keV=7.89e-20*column,
                neutral_transmission_trial={str(s):exp(-s*column) for s in (1e-23,1e-21,1e-19)})


def mission(eta_bus, receiver, projection=1.):
    eta_opt = receiver*eta_bus
    k = PUSH*eta_opt*projection
    return dict(eta_c_basal_bus=eta_bus, eta_optical_basal=eta_opt,
                escape_work_per_bus_W=WORK*eta_bus, escape_work_per_optical_W=WORK*eta_opt,
                unprojected_N_per_bus_W=PUSH*eta_bus, unprojected_N_per_optical_W=PUSH*eta_opt,
                axial_N_per_bus_W=PUSH*eta_bus*projection, axial_N_per_optical_W=k,
                N_per_sunlight_W=[k*f for f in (.10,.25)],
                double_cap_optical_W=F_CAP/k if k>0 else None,
                double_cap_bus_W=F_CAP/(PUSH*eta_bus*projection) if eta_bus*projection>0 else None)


def run():
    spec, tube = Article(), Tube()
    rows = [environment(tube,r,spec) for r in (1.5,2,3,4,5,6,8,9.86,10)]
    env = next(row for row in rows if row["r_Rsun"]==spec.radius_Rsun)
    hw = article_budget(spec,env)
    # Sharp, static, constant-B pressure-balanced interface to a trial 10,000 K layer.
    contrast = sqrt(tube.state(BASE)[5]/1e4)
    reflection = step_reflection(contrast)
    inward = hw["eta_local_inward"]
    eta = inward*hw["band_fraction"]*env["inward_action_to_power_factor"]*reflection
    _, projection = orbit_window(spec.inclination_deg,spec.polar_inner_deg,spec.polar_outer_deg)
    cases = {k:mission(value,spec.receiver_eff,projection) for k,value in {
        "no_useful_return":0, "ideal_handoff_and_lossless_return":inward,
        "single_pass_step_no_cascade":eta,
        "single_pass_step_100Mm_cascade":eta*exp(-env["cascade_tau_1Mm"]/100),
        "single_pass_step_10Mm_cascade":eta*exp(-env["cascade_tau_1Mm"]/10),
        "single_pass_step_1Mm_cascade":eta*exp(-env["cascade_tau_1Mm"])}.items()}
    base_area=1.3790186157750826e17  # R2d favorable one-polarity area
    for case in cases.values():
        useful = case["eta_c_basal_bus"]*hw["bus_W"]
        case["outward_basal_W_per_unit_on"] = useful
        case["kg_per_basal_W_on"] = hw["total_kg"]/useful if useful else None
        case["kg_per_basal_W_orbit_mean"] = hw["total_kg"]/(useful*hw["geometric_duty"]) if useful else None
    port=json.loads(PORT.read_text())
    exit_area = 2*pi*(cos(radians(spec.polar_inner_deg))-cos(radians(spec.polar_outer_deg)))*(BASE*R)**2/18
    summary=dict(exit_annulus_base_area_m2=exit_area, max_annular_basal_W=18000*exit_area,
                 article=asdict(spec), hardware=hw, geometry_projection=projection,
                 kg_per_both_wing_W_on=hw["total_kg"]/hw["both_wings_W"],
                 kg_per_sunward_W_on=hw["total_kg"]/hw["inward_W"],
                 status="All nonzero hardware, transfer and thrust cases are UNVERIFIED design sensitivities.",
                 single_pass_footprint_base_flux_W_m2=(eta*hw["bus_W"]*env["area_over_base"]/
                                                        (pi*spec.contact_radius_m**2)),
                 bare_axis_break_even_bus_if_chain_ends_at_bus=[CAP_PER_W/(PUSH*f) for f in (.10,.25)],
                 reflection_trial=reflection, cases=cases, loops=[loop_screen(tube,r) for r in (1.5,6,10)],
                 beams=beam_screen(tube,spec.radius_Rsun), base_fpe_Hz=sqrt(tube.state(BASE)[1]/MP*E**2/(EPS*ME))/(2*pi),
                 critical_Rsun=brentq(lambda r:tube.state(r)[4]-tube.state(r)[3],10,15),
                 required_basal_W_ideal_axis=F_CAP/PUSH, favorable_base_area_m2=base_area,
                 required_base_area_at_reference_m2=F_CAP/(PUSH*1000),
                 tested_max_basal_W=18000*base_area,
                 break_even_optical_to_basal=[CAP_PER_W/(PUSH*f) for f in (.10,.25)],
                 break_even_bus_to_basal=[CAP_PER_W/(PUSH*f*spec.receiver_eff) for f in (.10,.25)],
                 break_even_bus_with_projection=[CAP_PER_W/(PUSH*f*spec.receiver_eff*projection) for f in (.10,.25)])
    interface=dict(port_id=port["port_id"], topology=port["topology_id"], current_ports=port["ports"],
                   firm_requested_W=0, positive_north_exhaust="south", axial_corridor_deg=5,
                   radius_Rsun=spec.radius_Rsun, wavelength_m=1.064e-6, incident_W_per_article_on=hw["optical_W"],
                   station_DC_W_per_article_on=hw["bus_W"], incident_irradiance_W_m2=spec.receiver_irradiance_W_m2,
                   bus_to_local_sunward=hw["eta_local_inward"], conditional_single_pass_bus_to_outward_base=eta,
                   conditional_single_pass_optical_to_outward_base=eta*spec.receiver_eff,
                   verified_nonzero_coupling=False, current_active_thrust_credit_N=0.,
                   one_pole_duty_ceiling=hw["geometric_duty"], hypothetical_optical_ceiling_W=1e25,
                   status="Proposed experiment, UNVERIFIED. No transmitter on published route.")
    out=HERE/"out"
    out.mkdir(exist_ok=True)
    for file, data in [("results.json",summary),("engine_interface.json",interface)]:
        (out/file).write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")
    with (out/"radial_sweep.csv").open("w") as f:
        writer=csv.DictWriter(f,fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)


if __name__=="__main__":
    run()
