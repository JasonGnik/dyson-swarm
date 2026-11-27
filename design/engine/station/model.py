"""E3 station screen. SI throughout. Run this file to regenerate the station outputs."""
from dataclasses import dataclass
from math import ceil, exp, hypot, log, pi, radians, sqrt, tan
from pathlib import Path

from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
AU, GM, RS, LS = 1.495978707e11, 1.3271244e20, 6.957e8, 3.828e26
MS, C, SIGMA = GM / 6.67430e-11, 299792458., 5.670374419e-8
MU, MP, E = 4e-7*pi, 1.67262192595e-27, 1.602176634e-19
R = .4*AU
G, SUN = GM/R**2, LS/(4*pi*R**2)
OPTIONS = ('electric', 'fusion', 'hybrid')


@dataclass(frozen=True)
class Design:
    arrival_m_s: float = 1e5
    reionized_fraction: float = 0.
    plume_deg: float = .5
    captured_fraction: float = 1.
    cell_radius_m: float = 1e4
    receiver_eff: float = .35
    incident_flux_W_m2: float = 4e4
    receiver_kg_m2: float = 2.25
    mpd_eff: float = .43
    mpd_kg_W: float = 263/2.5e6 + .00125
    return_margin: float = .20
    warm_K: float = 320.
    hot_K: float = 1000.
    emissivity: float = .85
    sky_fraction: float = .85
    solar_projection: float = .05
    absorptivity: float = .2
    plate_kg_m2: float = 5.
    fusion_coupling: float = .25
    helium_fraction: float = .25


def kinetic(flow, thrust):
    """Relativistic kinetic luminosity, rationalized for low velocities."""
    return thrust**2 / (hypot(flow, thrust/C) + flow) if thrust else 0.


def momentum(flow, power):
    return sqrt(power)*sqrt(2*flow+power/C**2)


def proper(v):
    return v/sqrt(1-(v/C)**2)


def velocity(u):
    return u/hypot(1., u/C)


def escaping(flow, thrust):
    """Subtract Newtonian potential from SR kinetic energy per unit rest mass."""
    return momentum(flow, max(0., kinetic(flow, thrust)-flow*GM/R))


def radiator_flux(T, d):
    flux = 2*d.emissivity*d.sky_fraction*SIGMA*T**4 - SUN*d.absorptivity*d.solar_projection
    if flux <= 0:
        raise ValueError('radiator has no net heat rejection')
    return flux


def intake(gross, d):
    q = gross*d.captured_fraction
    radius = R*tan(radians(d.plume_deg))*sqrt(d.captured_fraction)
    area = pi*radius**2
    a = d.cell_radius_m
    cells = ceil(area/(pi*a*a))
    ram = q*d.arrival_m_s/area
    field = sqrt(2*MU*ram)
    # Per-loop ampere turns. Half-center-field allowance at working boundary.
    ni = 4*a*field/MU
    b = .02*a
    length = 2*pi*a*cells*2  # two guide/brake loops per equivalent aperture
    tension = MU*ni**2/(4*pi)*(log(8*a/b)-1)
    conductor = length*(ni/1e8)*8500
    bands = length*tension*1560/1e9
    cryostat = length*2*pi*b
    leak = .1*cryostat
    cold_drive = leak / (.10*60/(350-60))
    arriving = q*proper(d.arrival_m_s)
    incoming_heat = kinetic(q, arriving)
    strike_area = .001*incoming_heat/1e6
    dump_area = .999*incoming_heat/1e6
    ionization = d.reionized_fraction*q*E/MP*((1-d.helium_fraction)*13.598433+d.helium_fraction/4*(24.587387+54.417760))
    mass = conductor+bands+cryostat*.5+(strike_area+dump_area)*20+.001*(cold_drive+ionization)
    return dict(captured_kg_s=q, radius_m=radius, area_m2=area, ram_Pa=ram,
                density_kg_m3=ram/d.arrival_m_s**2, field_T=field, ampere_turn_per_loop=ni,
                cell_count=cells, ring_tension_N=tension, conductor_kg=conductor,
                overband_kg=bands, refrigerator_kg=.001*cold_drive, cryostat_kg=cryostat*.5, liner_kg=strike_area*20,
                dump_area_m2=dump_area, dump_kg=dump_area*20, ionization_dc_W=ionization,
                strike_area_m2=strike_area, peak_self_field_T=MU*ni/(2*pi*b),
                he_gyroradius_m=2*MP*d.arrival_m_s/(E*field), cold_leak_W=leak,
                dc_W=cold_drive+ionization, incoming_N=arriving, incoming_heat_W=incoming_heat, mass_kg=mass)


def helium_screen(power, field=20., temperature=1e9):
    """Optimistic beta=1, pure He, equal electron and ion temperatures."""
    kT = 1.380649e-23*temperature
    n = field**2/(2*MU)/(3*kT)
    density = 4*MP*n
    t9 = temperature/1e9
    # Fujibayashi et al. Eq. 9 uses g/cm3 and erg/g/s.
    specific = 5.1e4*(density/1000)**2*t9**-3*exp(-4.4/t9)
    return dict(temperature_K=temperature, field_T=field, density_kg_m3=density,
                specific_power_W_kg=specific, hot_inventory_kg=power/specific,
                lossless_energy_confinement_for_Q1_s=4.5*n*kT/(density*specific))


def separator(q, enabled, helium_fraction=.25):
    # Fully stripped H/He at 75/25 by mass. Ion density includes both species.
    mean_mass = MP/(1-helium_fraction+helium_fraction/4)
    throughput = 1e17*mean_mass*pi*5**2*1e4
    n = ceil(q/throughput) if enabled else 0
    return dict(unit_kg_s=throughput, units=n, mass_kg=n*1e4,
                dc_W=(q/mean_mass*100*E/.5 if enabled else 0.))


# Two-way 10 m flexible lines; all properties and hydraulic operating points
# below are sizing assumptions. Pump dissipation is put on the warm circuit.
def loop(cp, delta_T, density):
    heat_per_kg = cp*delta_T
    mass_per_W = 2*10/(3*heat_per_kg)*2  # fluid at 3 m/s plus equal dry hose mass
    pump_per_W = 1e5/(density*.6*heat_per_kg)
    return mass_per_W, pump_per_W


WARM_LINE, BW = loop(4180., 20., 1000.)
HOT_LINE, BH = loop(1250., 100., 800.)


def beam_budget(base_dc, warm_source, hot_source, d, installed_beam=None):
    """Solve pump and receiver losses simultaneously. Fixed aperture at part load."""
    sky_load = SUN*d.solar_projection*d.absorptivity/d.incident_flux_W_m2
    constant = (1-BW)*base_dc + BW*warm_source + BH*hot_source
    denom = (1-BW)*d.receiver_eff - BW*(1-d.receiver_eff)
    if installed_beam is None:
        beam = constant/(denom-BW*sky_load)
        installed_beam = beam
    else:
        beam = (constant + BW*sky_load*installed_beam)/denom
    solar_heat = sky_load*installed_beam
    pump = beam*d.receiver_eff-base_dc
    receiver_heat = (1-d.receiver_eff)*beam+solar_heat
    return dict(beam_W=beam, pump_W=pump, receiver_heat_W=receiver_heat,
                solar_heat_W=solar_heat, warm_W=warm_source+receiver_heat+pump,
                hot_W=hot_source)


def evaluate(gross, allocation, mode='electric', d=Design(), *, electric_command=None):
    if mode not in OPTIONS or not (gross > 0 and allocation >= 0 and
            0 <= d.reionized_fraction <= 1 and 0 < d.captured_fraction <= 1 and 0 < d.arrival_m_s < C and 0 < d.plume_deg < 90):
        raise ValueError('invalid operating point')
    inlet = intake(gross, d)
    q, incoming = inlet['captured_kg_s'], inlet['incoming_N']
    sep = separator(q, mode != 'electric', d.helium_fraction)
    hotel = 1e3*inlet['cell_count']
    fixed = inlet['dc_W']+sep['dc_W']+hotel
    warm = fixed+inlet['cold_leak_W']
    fusion = fusion_jet = 0.
    ash = q*d.helium_fraction
    if mode != 'electric':
        specific = kinetic(1., proper(.004*C))
        ash /= 1+specific/(C*C*d.fusion_coupling)
        fusion_jet = ash*specific
        fusion = fusion_jet/d.fusion_coupling
    hot = inlet['incoming_heat_W']+fusion-fusion_jet

    def power(elec, installed=None):
        return beam_budget(fixed+elec, warm+(1-d.mpd_eff)*elec, hot, d, installed)

    base_beam = power(0.)['beam_W']
    # Peak input is affine in accelerator DC, including the extra coolant pumping.
    dc_limit = (allocation-base_beam)/(power(1e24)['beam_W']/1e24-base_beam/1e24)
    min_thrust = max(incoming, ash*proper(.004*C) if fusion else 0.)
    q_available = q-fusion/C**2

    def split(fp):
        fr = fp-incoming
        if fusion:
            return ash, q*(1-d.helium_fraction)
        if fr <= 0:
            return q, 0.
        # Minimize peak kinetic power at fixed *local* primary momentum.
        # Convex perspective of K; solve equality of marginal mass costs.
        def marginal(x):
            up, ur = fp/(q*x), fr/(q*(1-x))
            def slope(u):
                gamma = hypot(1., u/C)
                return (u/C)**2/(gamma*(1+gamma))
            return slope(up)-(1+d.return_margin)*slope(ur)
        x = brentq(marginal, 1e-14, 1-1e-14) if fr/fp > 1e-12 else 1-1e-12
        return x*q, (1-x)*q

    def jets(fp):
        qp, qr = split(fp)
        fr = fp-incoming
        pdc = 0. if mode == 'fusion' else max(0., kinetic(qp, fp)-fusion_jet)/d.mpd_eff
        rdc = kinetic(qr, fr)/d.mpd_eff
        return pdc, rdc, qp, qr

    def demand(fp):
        pdc, rdc, _, _ = jets(fp)
        return pdc+(1+d.return_margin)*rdc

    result = dict(mode=mode, gross_kg_s=gross, station_allocation_W=allocation,
                  captured_kg_s=q, minimum_reference_beam_W=power(demand(min_thrust))['beam_W'])
    if electric_command is None:
        if mode == 'fusion' and ash*proper(.004*C)<incoming:
            return dict(result, status='incoming momentum exceeds fixed primary in light-frame reference')
        if demand(min_thrust) > dc_limit:
            return dict(result, status='insufficient peak power for full-flow light-frame command')
        fp = min_thrust
        if mode != 'fusion' and dc_limit > demand(fp):
            upper = momentum(q_available, dc_limit*d.mpd_eff+fusion_jet)+incoming
            fp = brentq(lambda f: demand(f)-dc_limit, fp, upper, rtol=1e-12)
        pdc, rdc, qp, qr = jets(fp)
        fr = fp-incoming
    else:
        x, vp, vr = electric_command
        if mode != 'electric' or not (0 < x < 1 and 0 <= min(vp,vr) <= max(vp,vr) < C):
            raise ValueError('invalid electric command')
        qp, qr = x*q, (1-x)*q
        fp, fr = qp*proper(vp), qr*proper(vr)
        pdc, rdc = kinetic(qp,fp)/d.mpd_eff, kinetic(qr,fr)/d.mpd_eff
    peak = power(pdc+(1+d.return_margin)*rdc)
    nominal = power(pdc+rdc, peak['beam_W'])
    receiver_area = peak['beam_W']/d.incident_flux_W_m2
    aw = peak['warm_W']/radiator_flux(d.warm_K, d)
    ah = hot/radiator_flux(d.hot_K, d)
    # Opposed heads transmit their local jet loads over a 100 m bay.
    installed_return = momentum(qr, (1+d.return_margin)*rdc*d.mpd_eff)
    truss = (incoming+fp+installed_return)*100*1560/1e9
    masses = dict(intake=inlet['mass_kg'], separator=sep['mass_kg'],
                  primary_accelerators=pdc*d.mpd_kg_W,
                  return_accelerators=(1+d.return_margin)*rdc*d.mpd_kg_W,
                  receiver=receiver_area*d.receiver_kg_m2,
                  warm_radiators=aw*d.plate_kg_m2, hot_radiators=ah*d.plate_kg_m2,
                  fluid_and_lines=WARM_LINE*peak['warm_W']+HOT_LINE*hot,
                  pumps=.001*peak['pump_W'], thrust_frame=truss, control_and_backup=inlet['cell_count']*100.)
    total = sum(masses.values())
    required = fp+G*total-incoming
    budget_bound = installed_return
    vprim = velocity(fp/qp)
    thrust = escaping(qp, fp)
    cap_distance = (.688-.4)*AU
    cap_hole = inlet['radius_m']+cap_distance*tan(radians(1.)+.001)
    # Architecture-wide upper bound, even allowing any mass split/throttle
    # at this captured rate. Strip away all hardware except intake, minimum
    # ram-heat radiator and return drive. Give all captured mass to return.
    # sup_F [F-k K(q,F)] with k=g*alpha/eta. Rationalized Legendre transform.
    k = G*d.mpd_kg_W/d.mpd_eff
    if k*C <= 1:
        net_return = float('inf')
    else:
        net_return = q/(k*(1+sqrt(1-1/(k*C)**2)))
    unavoidable = inlet['mass_kg']+inlet['incoming_heat_W']/radiator_flux(d.hot_K,d)*d.plate_kg_m2
    trim = budget_bound-fr
    coast_s = 3600.
    # Upper trim acceleration with intake and nominal primary restored.
    trim_accel = trim/total
    fault = dict(active_pairs=10, spare_returns=2, trip_skew_s=.001,
                 local_light_path_limit_m=C*.001, radial_efold_days=sqrt(R**3/(2*GM))/86400,
                 return_trim_N=trim, trim_m_s2=trim_accel,
                 one_pair_skew_delta_v_m_s=fr*.001/(10*total),
                 both_off_intake_off_coast_1h_m=.5*G*coast_s**2,
                 min_trim_time_after_1h_s=G*coast_s/trim_accel if trim_accel>0 else None,
                 safety_battery_J=hotel*coast_s)
    sub = dict(intake=dict(dc_W=inlet['dc_W'], warm_W=inlet['dc_W']+inlet['cold_leak_W'],
                           hot_W=inlet['incoming_heat_W']),
               separator=dict(dc_W=sep['dc_W'], warm_W=sep['dc_W']),
               primary_drive=dict(dc_W=pdc, warm_W=(1-d.mpd_eff)*pdc),
               return_drive=dict(dc_W=rdc, warm_W=(1-d.mpd_eff)*rdc),
               fusion_core=dict(released_W=fusion, hot_W=fusion-fusion_jet,
                                mass_kg=None if fusion else 0.),
               receiver=dict(dc_out_W=d.receiver_eff*nominal['beam_W'], warm_W=nominal['receiver_heat_W']),
               cooling=dict(dc_W=nominal['pump_W'], warm_W=nominal['pump_W']),
               controls=dict(dc_W=hotel, warm_W=hotel))
    return dict(result, status='conditional command; hardware closure required',
                axial_residual_N=incoming+fr-fp-G*total,
                intake=inlet, separator=sep, fault=fault, nominal=nominal, peak=peak, subsystems=sub, mass_kg=masses,
                sized_mass_kg=total, fusion_core_unsized=bool(fusion),
                primary_kg_s=qp, return_kg_s=qr, primary_local_N=fp, return_reference_N=fr,
                primary_m_s=vprim, return_m_s=velocity(fr/qr) if qr else 0.,
                primary_kinetic_W=kinetic(qp,fp), return_kinetic_W=kinetic(qr,fr),
                fusion_W=fusion, helium_burn_kg_s=fusion/(5.84e13),
                escaping_N=thrust, acceleration_north_m_s2=-thrust/MS,
                N_per_nominal_beam_W=thrust/nominal['beam_W'], N_per_allocated_W=thrust/allocation,
                mass_loaded_return_required_N=required, return_upper_at_peak_N=budget_bound,
                mass_loaded_force_deficit_N=max(0., required-budget_bound),
                max_local_primary_any_split_N=incoming+net_return-G*unavoidable,
                return_required_kinetic_W=kinetic(qr,required) if qr and required >= 0 else None,
                minimum_lift_work_W=gross*(GM/RS-GM/R+kinetic(1.,proper(d.arrival_m_s))),
                bypass_escaping_N=escaping(q,incoming),
                receiver_area_m2=receiver_area, receiver_equivalent_radius_m=sqrt(receiver_area/pi),
                warm_radiator_area_m2=aw, hot_radiator_area_m2=ah,
                cap_hole_radius_m=cap_hole, primary_proton_equivalent_V=kinetic(qp,fp)/qp*MP/E,
                return_proton_equivalent_V=kinetic(qr,fr)/qr*MP/E if qr else 0.)


def balanced_electric_commands(gross, d=Design()):
    """Find the balancing flow split at each pair of trial exit speeds.

    At fixed exit speeds, power, masses and forces are affine in the split.
    Enumerate feasible commands once, then dispatch under any peak power cap.
    """
    import numpy as np
    candidates = []
    v_escape = sqrt(2*GM/R)
    for vp in np.geomspace(1.005*v_escape, 1e6, 45):
        for vr in np.geomspace(1e3, 5e4, 23):
            def command(x):
                return evaluate(gross, 1e25, d=d, electric_command=(x, vp, vr))
            lo, hi = .0000001, .9999999
            fa, fb = command(lo)['axial_residual_N'], command(hi)['axial_residual_N']
            if fa*fb >= 0:
                continue
            x = lo+(hi-lo)*fa/(fa-fb)
            row = command(x)
            row['status'] = 'steady axial balance only; hardware and fault response unqualified'
            candidates.append(row)
    return candidates


def dispatch(candidates, allocation):
    allowed = (r for r in candidates if r['peak']['beam_W'] <= allocation)
    best = max(allowed, key=lambda r: r['escaping_N'], default=None)
    if best is None:
        return None
    return dict(best, station_allocation_W=allocation,
                N_per_allocated_W=best['escaping_N']/allocation)


if __name__ == '__main__':
    from outputs import generate
    generate()
