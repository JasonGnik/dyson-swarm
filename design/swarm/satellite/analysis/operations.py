"""First-order checks at the spacecraft interfaces. Unsourced design inputs are ASSUMPTION."""
import math
import numpy as np
from scipy.constants import c,h,Stefan_Boltzmann as sigma
from scipy.optimize import brentq


# ASSUMPTION: 520 rad/s maximum speed; exclude hub/web from the inertia credit.
RIM_KG=math.pi*((.154/2)**2-(.140/2)**2)*.019*7800
RIM_I=.5*RIM_KG*((.154/2)**2+(.140/2)**2)
WHEEL_NMS=2*RIM_I*520/math.sqrt(3)

def boot_and_structure(mass, joint, power, cant_deg):
    # In-orbit restrained proof screen; the free-flying article sees no 1 g gravity load.
    # Limit 5 N quasi-static lateral handling force at the wing tip, 48 N tension trip.
    transverse_N=5.
    tip_m=25.
    moment=transverse_N*tip_m
    arm=joint['bearing_lug_offset_mm']*.001*2
    reaction=moment/arm+48.
    d=joint['pin_d_mm']*.001
    bearing=reaction/(d*joint['tongue_t_mm']*.001)
    shear=reaction/(2*math.pi*d*d/4)
    # 3.4 m longest unsupported hub strut; conservatively assign the entire
    # transverse and axial reaction to one compressive path. Direction cosine
    # is small for out-of-plane load; extreme moment carried by chord pair.
    strut_d=joint['strut_od_mm']*.001
    wall=joint['strut_wall_mm']*.001
    inertia=math.pi/64*(strut_d**4-(strut_d-2*wall)**4)
    euler=math.pi**2*75e9*inertia/(3.4**2)
    compression=moment/(.8)+48+transverse_N*3.4/.4
    wing_i=math.pi/64*(.100**4-.0984**4)
    beam_euler=math.pi**2*75e9*wing_i/(2*25)**2
    # The two opposed payout drums on each wing see the measured 12 N per rail.
    # First pair must power up before the first release has consumed this budget.
    travel_s=tip_m/.02
    battery_Wh=20*64*.925
    prep_Wh=180*30/60
    first_Wh=(180+4*10)*travel_s/3600
    # Free-flight balanced trim of 2 opposed wings. Use a conservative inertia
    # about the actual longitudinal hinge (width/2), then include tip hardware.
    wing_mass_bound=mass['generator_wet_kg']/4*1.18
    wing_I=wing_mass_bound*(3.125+1.)**2
    # End-loaded pair of actual CFRP tubes. Include a full all-reflecting
    # solar bound on 1/4 of the 625 m² PV plus 40 m² of fins.
    lateral_tip_bound=wing_mass_bound*.0004+2*3230/c*(625+40)/4
    wing_slope=math.degrees(lateral_tip_bound*25**2/(2*(2*75e9*wing_i)))
    speed=.0005
    wheel_allocation=WHEEL_NMS
    residual=wing_I*speed*.10
    # Full static root proof booked as a cant torque, even though the actual
    # 5 N lateral tip force primarily loads the transverse bearing axes.
    gear_tangent=moment/.240
    pinion_stress=1.5*gear_tangent/(.011*.003*.26)
    crown_stress=1.5*gear_tangent/(.011*.003*.30)
    return dict(assumed_cant_torque_proof_Nm=moment,cant_gear_tangent_N=gear_tangent,
        crown_factored_tooth_stress_MPa=crown_stress/1e6,pinion_factored_tooth_stress_MPa=pinion_stress/1e6,
        crown_static_margin=90e6/crown_stress,pinion_static_margin=160e6/pinion_stress,
        minimum_pinion_hold_Nm=moment/(10*.75),allowable_service_tip_cant_torque_Nm=5.*3.125,
        service_tip_N=transverse_N,root_bending_Nm=moment,direct_proof_tension_N=48.,bearing_couple_arm_m=arm,
        wing_factored_tip_side_force_N=lateral_tip_bound,wing_operation_elastic_tip_slope_deg=wing_slope,
        hinge_and_cassette_angle_allowance_deg=.10-wing_slope,one_joint_reaction_bound_N=reaction,pin_double_shear_MPa=shear/1e6,tongue_bearing_MPa=bearing/1e6,
        pin_shear_margin_ratio=100e6/shear,tongue_bearing_margin_ratio=100e6/bearing,
        ideal_strut_buckling_N=euler,strut_compression_bound_N=compression,knocked_down_strut_factor=.5*euler/compression,
        ideal_boom_buckling_N=beam_euler,knocked_down_boom_factor=.5*beam_euler/24.,
        thermal_stroke_mm=25*14e-6*160*1000,takeup_clearance_mm=80-25*14e-6*160*1000,
        transverse_proof_tip_deflection_m=transverse_N*25**3/(3*2*75e9*wing_i),clearance_qualification='fixture-only quasi-static proof, unloaded wings must recover',
        dark_safe_W=180.,battery_at_safe_bus_Wh=battery_Wh,blackout_h=battery_Wh/180.,
        three_pack_blackout_h=.75*battery_Wh/180.,payout_m_s=.02,payout_s=travel_s,drum_efficiency=.35,
        required_power_per_drum_W=12*.02/.35,allocated_per_drum_W=10.,first_pair_precheck_Wh=prep_Wh,
        first_pair_payout_Wh=first_Wh,three_pack_reserve_after_first_pair_Wh=.75*battery_Wh-first_Wh-prep_Wh,
        half_array_lower_source_W=power/2,wheel_capacity_Nms=wheel_allocation,steel_rim_mass_kg=RIM_KG,rim_only_inertia_kg_m2=RIM_I,
        pair_slew_rate_rad_s=speed,trim_slew_duration_s=math.radians(cant_deg)/speed,
        assumed_pair_rate_inertia_mismatch_fraction=.10,wing_one_side_inertia_bound_kg_m2=wing_I,
        paired_slew_residual_Nms=residual,abort_threshold_Nms=wheel_allocation*.70,
        opposite_motor_trip_energy_each_J=.5*wing_I*speed**2)


def links():
    # Single active optical transmitter. Receive aperture clear diameter includes
    # obscuration; qualification must meet the stated background and sensitivity
    # together at the specified rate and angular offset.
    diameter=.104 # nominal 0.14 m terminal, stopped to clear bore
    optical_W=.10
    wavelength=1.55e-6
    divergence=.001
    pointing=.0002
    rate=1e6
    detected_efficiency=.15
    result=[]
    for r in [2000.,500000.]:
        beam=divergence*r
        # Lower bound: minimum Gaussian intensity over the entire pupil.
        signal=optical_W*2*(diameter/2)**2/beam**2*math.exp(-2*((pointing*r+diameter/2)/beam)**2)
        detected=signal*detected_efficiency/(h*c/wavelength)/rate
        result.append(dict(range_m=r,optical_rx_W=signal,detected_per_bit=detected,margin_dB=10*math.log10(detected/1000),
                           round_trip_ms=r*2/c*1000))
    return dict(clear_aperture_m=diameter,optical_out_W=optical_W,comms_bus_W=50.,wavelength_m=wavelength,
                gaussian_half_angle_rad=divergence,pointing_bound_rad=pointing,rate_bit_s=rate,detect_efficiency=detected_efficiency,
                assumed_required_detected_per_bit=1000.,max_background_counts_per_bit=100.,cases=result,round_trip_timing_uncertainty_s=50e-9,
                range_timing_bound_m=c*50e-9/2,acquisition_field_deg=.35,rx_dynamic_range_dB=10*math.log10(result[0]['optical_rx_W']/result[1]['optical_rx_W']))


def warm_box(incident, internal, external=0.):
    # Shield face lag and radiation to space. Insulated avionics and batteries
    # share a controlled warm compartment inside it; closed-loop thermostats
    # spend a portion of the already-booked power. Vacuum qualification is open.
    area=4.48; alpha=.18; emit=.84
    heat_to_shield=internal
    shield=((heat_to_shield+external+area*.12*alpha*incident)/(area*1.6*emit*sigma))**.25
    conductance=1.65
    mli_eps_area=.035
    def residual(t):
        return internal-conductance*(t-shield)-mli_eps_area*sigma*(t**4-shield**4)
    t=brentq(residual,shield,600)
    return dict(compartment_K=t,shield_K=shield,heat_to_shield_W=internal,residual_W=residual(t),strap_W_K=conductance,
                MLI_effective_emitting_m2=mli_eps_area,conditional_operating_limits_K=[253.,328.])


def steering(t, pos, grown, propellant_kg, cant_deg, reserve, drag_equiv, mass_wet):
    from r3_orbit import demand,rolling,GM,AU,R,PRESS
    cosine=math.cos(math.radians(cant_deg))
    # Mean SRP of the 40 new in-plane fins included with opposite sides balanced.
    # ASSUMPTION: the white coated fins reflect as Lambertian diffusers.
    # Actual broadband force and axis will be calibrated on orbit; hence use
    # the worst equivalent constant-force error specified in the operating envelope.
    pv=PRESS*625*cosine*(.86+.28*cosine**2)
    fins=PRESS*40*cosine*(1.+2/3*(1-.105)*cosine)
    mu=2**-.5;kir=2/3*(.72-.10)/(.72+.10)
    def nc(rho):return 2*rho*mu-kir*(1-rho)
    bias=PRESS*72*mu*((1-.82)+nc(.82)*mu)
    dc=pv+fins+bias+drag_equiv
    ve=1800*9.80665
    # A solar-pressure orbit issued when the unit enters service. The optical
    # setpoint must be updated as mass is consumed. Re-evaluate the drift if
    # the mass changes but neighbours insist on keeping the same slot.
    beta=dc/grown/(GM/(R*AU)**2)
    cases={}
    for name,live,albedo,phase,mis in [('healthy',1,.82,0,0),('one_pair_parked',.60,.65,0,-1),('phase90',.60,.65,math.pi/2,-1),
                                    ('phase180',.60,.65,math.pi,-1),('positive_bias',.60,.65,0,1),('uncalibrated',.60,.65,0,-10)]:
        actual=PRESS*72*live
        f45=actual*mu*((1-albedo)+nc(albedo)*mu)
        inward=f45;outward=actual*((1-albedo)+2*albedo-kir*(1-albedo))-f45
        side=actual*mu*nc(albedo)*mu
        acc=demand(t,pos,beta,phase)
        # ASSUMPTION: measured force-to-mass bias tolerated at ±10 µN effective
        # force on grown article, otherwise stop slot service and reissue lane.
        acc[:,0]-=(f45-bias+mis*1e-5)/grown
        effort=abs(acc[:,0])*grown/np.where(acc[:,0]<0,inward,outward)+np.abs(acc[:,1:]).sum(axis=1)*grown/side
        resid=acc*(1-1/np.maximum(effort,1))[:,None]
        d=rolling(np.linalg.norm(resid,axis=1),t)
        force=abs(resid)*grown
        # Time consumption for axial/transverse bursts, each followed by the
        # independently allocated unloading interval. Here the two modes run
        # sequentially, with signed radial thrust from one pod at a time.
        radial=2*.18*1200/(1800*9.80665)
        tangential=2*.65*radial
        side_force=np.linalg.norm(force[:,1:],axis=1)
        cycle_load=force[:,0]/radial*1.20 + side_force/tangential*3.60
        cases[name]=dict(stationkeeping_m_s=d,budget_m_s=35+reserve+1.25*d,
                         peak_required_N=float(np.linalg.norm(resid,axis=1).max()*grown),
                         peak_burn_and_unload_duty=float(cycle_load.max()))
    dv=.65*ve*(-math.log1p(-.90*propellant_kg/grown))
    radial_torque=dc*.05
    transverse_force=PRESS*625*cosine*.28*cosine*math.sin(math.radians(cant_deg))+PRESS*72*1.3+PRESS*40*1.
    roll_torque=transverse_force*.05
    actual_scale=.60*.65/.82
    desat_transverse=2*PRESS*9*.40*29.5*actual_scale
    desat_roll=2*PRESS*9*.25*9.8*actual_scale
    # Sequential axis unloading window with propulsion stopped; all remaining
    # vane authority goes to torque, so book a loss of feedforward time.
    fraction=radial_torque/desat_transverse+roll_torque/desat_roll
    return dict(cant_deg=cant_deg,beta=beta,reference_mass_kg=grown,physical_wet_mass_kg=mass_wet,PV_radial_N=pv,
            fin_radial_N=fins,mean_vane_radial_N=bias,other_surface_radial_assumption_N=drag_equiv,cases=cases,
            capacity_m_s=dv,clear_reserve_m_s=dv-max(z['budget_m_s'] for k,z in cases.items() if k!='uncalibrated'),
            peak_radial_force_pitch_yaw_disturbance_Nm=radial_torque,peak_lateral_force_roll_disturbance_Nm=roll_torque,
            degraded_full_desat_pitch_yaw_Nm=desat_transverse,degraded_full_desat_roll_Nm=desat_roll,
            desat_duty_for_constant_50mm_offset=fraction,departure_mass_beta=dc/mass_wet/(GM/(R*AU)**2),
            design_alignment_m=0.005,half_hour_momentum_at_5mm_Nms=(radial_torque+roll_torque)*.1*1800,
            fraction_of_worn_vane_capacity_to_trim_at_5mm=fraction*.1)


def thrust_allocation(flight, cg_mm, mass_kg):
    """Steady and pulsed moments about measured CG, using ±5 m gimbal pivots."""
    cg=np.array(cg_mm)*.001
    available=2*.18*1200/(1800*9.80665)
    usable=2*available*.65
    # Solve barycentric shares. Both thrust lines intersect a point on a line
    # through CG parallel to the requested resultant (+X). The equal and opposite
    # axial forces prevent net radial thrust. Correct x and y centre offsets by
    # tilting each thrust vector rather than relying on wheel accumulation.
    top=(5+cg[2])/10
    bottom=1-top
    fz=available*.63
    def vectors(request):
        z=np.array([0,0,1.])
        seek=np.array([request,0.,0.])
        # Choose x,y components such that resultant acts through the actual CG.
        # For transverse thrust along x, roll about z from cy is impossible to
        # cancel with any forces at two collinear z-axis pivots. Book residual.
        return top*seek+fz*z,bottom*seek-fz*z
    ft,fb=vectors(usable)
    tq=np.cross(np.array([0.,0.,5.])-cg,ft)+np.cross(np.array([0.,0.,-5.])-cg,fb)
    rated_angular=max(math.degrees(math.atan2(np.linalg.norm(f[:2]),abs(f[2]))) for f in (ft,fb))
    off_axis=max(math.hypot(cg[0],cg[1]),.008)
    # Reorient body roll about the Sun vector or use vane desaturation for the
    # irreducible axial moment cy*Fx. Use the true horizontal CG norm for all
    # target bearings. Dispersion adds 0.5% independent lateral thrust mismatch.
    yaw_error=.005*usable*5+2*5*available*math.radians(.01)
    roll_error=off_axis*usable
    firing_torque=yaw_error+roll_error
    pulse_s=300.
    H=firing_torque*pulse_s
    max_demand=max(v['peak_required_N'] for v in flight['cases'].values())
    # One pod on its own outward for signed radial acceleration; its gimbal
    # aims the thrust line through the measured CG, compensating horizontal offsets.
    angle_radial=math.degrees(math.atan2(off_axis,5-abs(cg[2])))
    # Trim the centre of *solar pressure* in x,y by differential paired vanes.
    # The z-CG offset does not couple the primary radial Sun force into attitude.
    # Lateral vane force *does* create pitch/yaw. Its maximum at the specified
    # solar model is 0.5 mN, a conservative bound on the six live sails.
    pitch=flight['PV_radial_N']+flight['fin_radial_N']+flight['mean_vane_radial_N']+flight['other_surface_radial_assumption_N']
    # Assume flight balancing by paired vane control leaves 5mm lateral solar
    # line error. For acquired stationkeeping, nonzero lateral thrust is known
    # to controls; budget the *entire* 0.5mN force at measured CG lever arm.
    tp=pitch*.005+abs(cg[2])*.0005
    tr=flight['peak_lateral_force_roll_disturbance_Nm']*.1
    vp=flight['degraded_full_desat_pitch_yaw_Nm']
    vr=flight['degraded_full_desat_roll_Nm']
    # The stationkeeping demand is evaluated with 60% authority. With six
    # operative vanes 75% is live; (75-60)/60=25% of tabulated worn capacity
    # remains for pointing. Count simultaneous axis loads against that reserve.
    share=tp/vp+tr/vr
    # A control cycle alternates thrust and pointing. Keep worst residual
    # wheel-momentum margin positive; inhibit a follow-on pulse until its
    # residual is observed and removed. The sign of the error may persist.
    # Balancing may reduce transverse thrust slightly to maintain head rating.
    # Spend independent time on the two axes. A force mismatch about the axial
    # mast creates a transverse torque. Only the lateral CG miss produces roll.
    remaining=max(0.,1.-share)
    lateral_unload=pulse_s*(yaw_error/vp+roll_error/vr)/remaining
    radial_error=available*((5+abs(cg[2]))*math.radians(.01)+.002)
    radial_unload=pulse_s*radial_error/(vp*remaining)
    return dict(cg_m=cg.tolist(),ideal_head_vectors_N=[ft.tolist(),fb.tolist()],
        norm_per_head_N=[float(np.linalg.norm(ft)),float(np.linalg.norm(fb))],
        max_raw_per_head_N=available,gimbal_command_max_deg=rated_angular,
        signed_radial_gimbal_command_deg=angle_radial,commanded_lateral_N=usable,
        commanded_radial_single_head_N=available,paired_ideal_moment_Nm=tq.tolist(),
        gimbal_max_command_deg=49.,measured_plume_half_angle_requirement_deg=38.,
        outward_halfspace_margin_deg=90.-49.-38.,timed_burn_s=pulse_s,
        worst_error_torque_Nm=firing_torque,conservative_pulse_momentum_Nms=H,
        wheel_capacity_Nms=WHEEL_NMS,radial_available_to_required_ratio=available/max_demand,
        transverse_available_to_required_ratio=usable/max_demand,solar_pitch_yaw_torque_Nm=tp,
        solar_roll_torque_Nm=tr,worn_axis_torque_duty=share,worn_available_trim_duty=.25,
        impulse_unload_s=lateral_unload,radial_unload_s=radial_unload,
        full_transverse_pulse_and_unload_time_factor=1+lateral_unload/pulse_s,
        full_radial_pulse_and_unload_time_factor=1+radial_unload/pulse_s,
        assumed_gimbal_error_deg=.01,assumed_throttle_mismatch=.005,
        thrust_per_grown_mass_m_s2=usable/mass_kg)


def leaf_structure(host_kg, root_pitch_m=.88):
    """Two-leaf service/load path with externally supported handling before latch."""
    factor=2.
    acceleration=.0002*factor
    # Includes margin over a uniformly distributed share of the entire host.
    tile_mass=20.
    tile_force=tile_mass*acceleration
    axial_stop_force=tile_force/3  # one of four mounts unavailable
    transverse_span=2.94
    E=75e9
    def tube_inertia(d,t):return math.pi*(d**4-(d-2*t)**4)/64
    Icross=tube_inertia(.028,.0007)
    Iback=tube_inertia(.070,.001)
    half=host_kg/2
    # Refer edgewise 0.5 tile from both adjacent column strips to each crossrail.
    line_load=tile_force # per metre of rail
    moment=line_load*transverse_span**2/8
    delta=5*line_load*transverse_span**4/(384*E*Icross)
    longitudinal_load=half*acceleration
    # Pessimistic entire service inertia at the leaf tip on one backbone.
    # All three booms carry load in the nominal arrangement.
    long_moment=longitudinal_load*14
    flex=longitudinal_load*14**3/(3*E*Iback)
    stand_I=tube_inertia(.009,(.009-.0043)/2)
    stand_len=.114
    stand_bend=axial_stop_force*stand_len
    bolt_shear=axial_stop_force/(math.pi*.00314**2/4)
    first_mode=(3*E*Iback/(14**3*half))**.5/(2*math.pi)
    return dict(half_leaf_design_mass_kg=half,tile_mass_screen_kg=tile_mass,
                commanded_lateral_m_s2=.0002,load_factor=factor,factored_m_s2=acceleration,
                single_tile_factored_N=tile_force,post_one_out_standoff_load_N=axial_stop_force,
                standoff_bending_stress_Pa=stand_bend*.0045/stand_I,bolt_minor_shear_Pa=bolt_shear,
                crossrail_span_m=transverse_span,crossrail_inertia_m4=Icross,crossrail_tip_stress_Pa=moment*.014/Icross,
                crossrail_deflection_m=delta,backbone_inertia_m4=Iback,root_moment_Nm=long_moment,
                single_longeron_tip_bound_m=flex,single_longeron_stress_Pa=long_moment*.035/Iback,
                hinge_couple_pitch_m=root_pitch_m,hinge_pair_force_bound_N=long_moment/root_pitch_m+longitudinal_load,
                single_longeron_tip_mass_mode_Hz=first_mode,closed_loop_crossover_ceiling_Hz=first_mode/10,
                thermal_contact_proof='separate fixture checks pin seat, load transfer and post-release shape')


def pod_feed(cfg, pipe_cases):
    """One pod at full discharge. Geometry from the installed feed schedule."""
    R=8.314462618
    molar_mass=.024305
    T=cfg['evaporator_temperature_K']
    assert T==851.
    pressure=70.32  # pure solid magnesium, Moser et al., Table 4 (Pa at 851 K)
    source=.90*pressure
    head_pressure=5.  # ASSUMPTION: maximum static head inlet pressure at rated flow
    flow=2*.18*1200/(1800*9.80665)**2
    factor=math.sqrt(molar_mass/(2*math.pi*R*T))
    def molecular(d,l):
        # Standard long-tube transmission 4D/3L matched to the orifice limit.
        return math.pi*d*d/4*factor/(1+3*l/(4*d))
    diam=cfg['vapor_bore_mm']*.001
    length=cfg['vapor_line_length_limit_mm']*.001
    aperture=cfg['throat_id_mm']*.001
    port_l=cfg['throat_length_mm']*.001
    conductance=1/(1/molecular(diam,length)+1/molecular(aperture,port_l))
    capacity=.60*conductance*(source-head_pressure)
    # Independent isothermal laminar continuum screen in series, incl. 50%
    # loss in elbows and bellows. Mg viscosity is an assumption; transition
    # conditions make the measured hot pressure/flow map controlling.
    continuum=.50*math.pi*molar_mass*(source**2-head_pressure**2)/(256*4e-5*R*T*(length/diam**4+port_l/aperture**4))
    enthalpy=(147100+2.5*R*(T-298.15))/molar_mass
    sublimation=flow*enthalpy
    wall_K=871.
    # Fixed tube alone has 6 vacuum radiation screens. Treat the actual
    # exposed triangular bellows convolutions and evaporator face separately.
    corrugations=cfg['bellows_convolutions']
    pitch=cfg['bellows_free_length_mm']*.001/corrugations
    bellows_area=2*math.pi*(diam/2+.002)*2*corrugations*math.hypot(.004,pitch/2)
    exposed=bellows_area+.023
    fixed=cfg['hot_surface_area_limit_m2']-exposed
    # ASSUMPTIONS: effective screened emissivity includes end effects. Bare
    # titanium emissivity must be measured after hot Mg exposure and cycling.
    shield_eps=.02
    surface_eps=.25
    hot_flux=sigma*(wall_K**4-320**4)
    radiation=(fixed*shield_eps+exposed*surface_eps)*hot_flux
    break_area=math.pi/4*(cfg['ceramic_break_od_mm']**2-cfg['ceramic_break_id_mm']**2)*1e-6
    conduction=2.5*break_area/(cfg['ceramic_break_length_mm']*.001)*(wall_K-320)
    heater=sublimation+radiation+conduction+5.
    ppu=80.
    headheat=984.-ppu-heater
    hot_rejection=984.-ppu
    k=900.  # ASSUMPTION effective axial conductivity incl packing
    strap_w,strap_h=cfg['ppu_strap_section_mm']
    cold_R=cfg['ppu_strap_length_limit_mm']*.001/(k*strap_w*strap_h*1e-6)+.02
    hot_R=cfg['hot_strap_length_limit_mm']*.001/(k*math.pi*(cfg['hot_strap_d_mm']*.001)**2/4)
    # The installed PPU shoe touches the cold hoop at azimuth -31 degrees.
    # Bound the peak-to-nearest-cold-saddles drop on the hoop by optimistically
    # clamping BOTH flanking petals to the pipe inlet temperatures. Additional
    # sheet spreading between saddle elevations/thermal joints increases R.
    radius=(.455+.438)/4
    ring_section=(.455-.438)/2*.006
    # The collector landing spans 65 x 76 mm. Credit 50 mm of ideal
    # circumferential contact on either side, so the result is a LOWER bound.
    angle=math.atan2(115.,192.)
    paths=[max(.001,radius*x-.050) for x in (angle,math.pi/2-angle)]
    lower_R=1/sum(160*ring_section/l for l in paths)
    results=[]
    for entry in pipe_cases:
        live=entry['live']; cold=entry['hot_case_K']
        cp=cold+ppu*(cold_R+lower_R)
        ideal_head=cold+hot_rejection/live*(hot_R+.04)
        results.append(dict(live_petals=live,ideal_pipe_root_K=cold,PPU_case_conduction_only_K=cp,
                            PPU_limit_through_counted_path_W=max(0.,(410.-cold)/(cold_R+lower_R)),
                            head_mount_K_ideal_shared_pipes=ideal_head,
                            admissible_sustained_full_burn=False))
    max_eps=max(0.,((150-5.-sublimation-conduction)/hot_flux-fixed*shield_eps)/exposed)
    assert abs((216+ppu+heater+headheat)-1200)<1e-8
    return dict(geometry=cfg,hot_bulk_K=T,wall_minimum_K=wall_K,source_tabulated_Pa=pressure,source_debited_Pa=source,
                maximum_head_pressure_Pa=head_pressure,factored_molecular_capacity_mg_s=capacity*1e6,
                factored_continuum_capacity_mg_s=continuum*1e6,required_magnesium_mg_s=flow*1e6,
                gas_enthalpy_W=sublimation,shield_radiation_W=radiation,thermal_break_loss_W=conduction,
                bellows_unshielded_m2=bellows_area,evaporator_unshielded_m2=.023,fixed_shielded_m2=fixed,
                assumed_fixed_emittance=shield_eps,assumed_unshielded_emittance=surface_eps,
                required_max_unshielded_emittance_for_standby=max_eps,hoop_optimistic_parallel_K_W=lower_R,
                warm_standby_rated=False,credited_sustained_thrust_N=0.,credited_pulsed_impulse_N_s=0.,
                adiabatic_300s_PPU_energy_above_optimistic_path_J=300*max(0.,ppu-results[0]['PPU_limit_through_counted_path_W']),
                thermal_evidence='No fitted bellows heater, equalizing pipe headers or measured pulse thermal capacitance. Inhibit firing.',
                heater_and_feed_W=heater,standby_input_limit_W=150.,hot_standby_left_W=150.-heater,
                PPU_W=ppu,discharge_and_cathode_loss_W=headheat,jet_W=216.,waste_to_petals_upper_W=984.,
                outlet_specific_energy_J_kg=enthalpy,PPU_path_K_W=cold_R,
                one_hot_strap_K_W=hot_R,cases=results,head_mount_limit_K=730.,PPU_limit_K=410.,
                cold_qualification='Sweep Knudsen transition, chip/oxide clogging and condensation over full travel before rating',
                flow_geometry_screens_pass=bool(min(capacity,continuum)>flow),thermal_screens_pass=False)
