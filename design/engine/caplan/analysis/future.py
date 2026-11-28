"""Run C conditional engineering case. SI. All mission deltas refer to an unforced twin."""
from math import acos, asin, ceil, cos, degrees, exp, expm1, log1p, sin, tan, pi, radians, sqrt
import json
import sys

from scipy.optimize import brentq
import ladder as l
import schedule
from aperture import collector_comparison

EX = l.BASE/'exports'
A = EX/'run_A'
ACC = schedule.CAP  # Project's gentle exposure ceiling, also checked on the new history.
U = 1.66053906660e-27
MEV = 1e6*l.ELECTRON
SOLAR_FLUX = l.L/(4*pi*l.STAND**2)
G = l.GM/l.STAND**2
VIN = 60e3  # Missed bulk feed is ballistically bound.
CAP_BANK = 12
GROSS = 8.  # captured solar gas per active train, kg/s


def save(name, obj):
    path = EX/name
    tmp = path.with_suffix(path.suffix+'.partial')
    tmp.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
    tmp.replace(path)


def fusion():
    # NRL Formulary Maxwellian rates at 100 keV. D-D includes both branches.
    volume, main, sv3, svdd, svdt = 300.,34e9,1.6e-22,4.5e-23,8.5e-22
    temp = 100e3*l.ELECTRON
    n = sqrt(main/(volume*sv3*18.35*MEV))
    r3 = n*n*volume*sv3
    rn = rp = .25*n*n*volume*svdd
    rt = rp  # Steady burn of side-branch tritium and recycling of side-branch He3.
    nt = rt/(volume*n*svdt)
    ne = 3*n+nt
    pressure = (5*n+2*nt)*temp
    total = main+(rn*3.269+rp*4.033+rt*17.59)*MEV
    neutron = (2.45*rn+14.06*rt)*MEV
    # In addition to the leading nonrelativistic continuum, budget relativistic
    # corrections, e-e radiation and impurities via a 1.6 multiplier.
    brem = 1.69e-38*ne*(5*n+nt)*sqrt(1e5)*volume*1.6
    beta, core_field = .85,2.
    magnet = sqrt(2*l.MU*pressure/beta)
    theta = 100/511.
    sync_thin = 4/3*6.65246e-29*l.C*(core_field**2/(2*l.MU))*(3*theta+12*theta**2)*ne*volume
    synch = .15*sync_thin
    stored = 1.5*pressure*volume
    end_loss = stored/15.  # net nonradiative energy confinement time, s
    direct_input = total-neutron-brem-synch-end_loss
    dc = .80*direct_input
    aux = 1.6e9  # hot pump, separation, RF and magnet services
    jet = .94*(dc-aux)
    # Upper bound for the heat sink includes absorption of every primary neutron
    # and an additional capture gamma of up to 8 MeV per neutron.
    capture_gamma_max = (rn+rt)*8*MEV
    return dict(reaction='D + He3 -> He4 + p; D-D -> He3+n / T+p; D-T -> He4+n',
        temperature_keV=100.,volume_m3=volume,n_D_m3=n,n_He3_m3=n,n_T_m3=nt,n_e_m3=ne,
        He3_hot_kg=3*U*n*volume,D_hot_kg=2*U*n*volume,T_hot_kg=3*U*nt*volume,
        D_kg_s=2*U*(r3+2*(rn+rp)+rt),He3_kg_s=3*U*(r3-rn),
        rates_m3_s=dict(DHe3=sv3,DD=svdd,DT=svdt),main_reaction_W=main,nuclear_W=total,
        neutron_W=neutron,neutron_kg_s=(rn+rt)*U,capture_gamma_upper_W=capture_gamma_max,
        bremsstrahlung_W=brem,synchrotron_thin_W=sync_thin,net_synchrotron_W=synch,
        core_rms_B_T=core_field,cyclotron_reabsorption=.85,beta=beta,
        stored_plasma_J=stored,energy_confinement_s=15.,end_loss_W=end_loss,
        charged_converter_input_W=direct_input,direct_conversion=.80,dc_W=dc,auxiliary_W=aux,
        accelerator_efficiency=.94,fusion_to_jets_W=jet,net_jet_fraction=jet/total,
        waste_fraction=(total-jet)/total,thermal_upper_W=total-jet+capture_gamma_max,
        pressure_Pa=pressure,confining_field_T=magnet,coil_peak_design_T=1.25*magnet,
        magnet_hoop_stress_Pa=(1.25*magnet)**2/(2*l.MU)*4.54/.42,
        winding_current_density_A_mm2=magnet*sqrt(1+(2*4.42/10.8)**2)/(l.MU*.24)*1e-6,
        ash_proton_gyroradius_m=sqrt(2*l.MP*14.7*MEV)/(l.ELECTRON*magnet),
        blanket_basis='All prompt fusion energy charged to jet or heat. Additional capture gamma is an upper bound. Neutron retention, transmutation and spent absorber discharge to primary require transport analysis.')


def station(f, budget, assembly):
    dry = budget['cad_kg']/12
    # Wetted volume derived from reopened U-tube volume and section ratio.
    part=assembly['parts']['Directly wetted radiating U tube']
    metal=part['volume_mm3']*1e-9*part['count']/12
    ri,ro=.0588,.060
    length=metal/(pi*(ro**2-ri**2))
    hot_area=2*pi*ro*length
    # Four 480 m header bores, four <=75 m trunks plus plant heat exchanger.
    coolant_volume=pi*ri**2*length+4*480*pi*.704**2+4*75*pi*.878**2+250
    rho, cp = 430.,4050.
    buffer=300.
    carried=dict(dry_reopened_kg=dry,liquid_charge_kg=coolant_volume*rho,
                 engineering_reserve_kg=.20*dry,blanket_and_heat_exchanger_kg=500000.,
                 H_buffer_kg=.75*GROSS*buffer,He_buffer_kg=.25*GROSS*buffer,
                 D_buffer_kg=86400*f['D_kg_s'],hot_plasma_kg=sum(f[k] for k in ('He3_hot_kg','D_hot_kg','T_hot_kg')))
    mass=sum(carried.values())
    # Material balance assigns captured neutron/absorber bleed and charged products
    # to the primary. Solar He3 is already in captured He. D arrives at matched
    # station speed. Escaping neutron mass is a small thrust uncertainty.
    defect=f['nuclear_W']/l.C**2
    qa=.25*GROSS+f['D_kg_s']-defect
    qh=.75*GROSS
    cpjet,ch=.99,cos(radians(.25))
    inlet=GROSS*VIN
    kinetic=.5*GROSS*VIN**2
    inlet_dc=.72*kinetic
    jet=f['fusion_to_jets_W']+.94*inlet_dc
    # Normally incident sunlight on the projected cylinder silhouettes, deck
    # and conservative extra structure. Radio/beam recoil trimmed locally.
    light_area=hot_area/pi+16000
    light=SOLAR_FLUX*light_area/l.C
    def ret(v):
        return (qa*v*cpjet+mass*(G-ACC)-inlet-light)/(qh*ch)
    vesc=sqrt(2*l.GM/l.STAND)
    def residual(v):
        return .5*(qa*v*v+qh*ret(v)**2)-jet
    v=brentq(residual,vesc,sqrt(2*jet/qa))
    w=ret(v)
    if w<=0: raise ValueError('Sunward return branch lost')
    terminal=sqrt(v*v-vesc**2)
    force=qa*terminal*cpjet
    max_mass=(qh*ch*sqrt((2*jet-qa*vesc**2)/qh)+inlet+light-qa*vesc*cpjet)/(G-ACC)
    # Worst solar ionization energy becomes radiation/heat; neutralization on the
    # Sun would make this an overestimate at the station.
    ion=l.read(A/'caplan_design.json')['fuel']['ionization_J_kg']
    hit=.5 # kg/s of bound bypass gas allowed to strike & re-emit per train
    heat=f['thermal_upper_W']+kinetic-.94*inlet_dc+GROSS*ion+hit*(.5*VIN**2+ion)
    # All cold service power is carried independently using the Run A receiver.
    hot_wall_K,cold_liquid_K,hot_liquid_K=1600.,1620.,1890.
    emiss,view=.85,.78
    flux=emiss*view*l.SIG*hot_wall_K**4-.30*SOLAR_FLUX/pi
    qli=heat/(cp*(hot_liquid_K-cold_liquid_K))
    velocity=qli/(rho*640*pi*ri**2)
    trunk_v=qli/(rho*2*pi*.878**2)
    header_v=qli/(rho*4*pi*.704**2)
    dp=(.018*803/(2*ri)+4)*rho*velocity**2/2
    dp+=(.018*150/1.756+6)*rho*trunk_v**2/2+(.018*480/1.408+4)*rho*header_v**2/2
    # Hot pump takes suction at the plant outlet. Its discharge head is
    # confined to the large radiator circuit. Charge a separate 0.35 MPa
    # allowance across parallel microchannel cassettes and process branches.
    dp+=.35e6
    thermal=dict(hot_load_W=heat,rated_heat_capacity_W=flux*hot_area,
                 emitting_surface_m2=hot_area,required_surface_m2=heat/flux,bank_surface_m2=12*hot_area,
                 bank_required_surface_m2=12*heat/flux,bank_hot_load_W=12*heat,
                 coolant_volume_m3=coolant_volume,coolant_cp_J_kg_K=cp,coolant_density_kg_m3=rho,
                 hot_inlet_K=hot_liquid_K,cold_outlet_K=cold_liquid_K,min_emitting_wall_K=hot_wall_K,
                 emissivity=emiss,sky_factor=view,net_surface_flux_W_m2=flux,
                 tube_wall_drop_K=heat/hot_area*.0012/70,liquid_film_drop_K=heat/hot_area/45000,
                 circulation_kg_s=qli,tube_velocity_m_s=velocity,trunk_velocity_m_s=trunk_v,
                 max_loop_pressure_drop_Pa=dp,pump_electric_W=dp*qli/rho/.8,
                 cold_end_pressure_Pa=1.5e6,max_pressure_Pa=1.5e6+dp,
                 tube_hoop_stress_Pa=(1.5e6+dp)*ri/.0012,
                 header_hoop_stress_Pa=(1.5e6+dp)*.704/.016,
                 hot_lithium_vapor_pressure_bound_Pa=1e6,Mo_melting_K=2896.,
                 assumed_Mo_membrane_allowable_Pa=600e6,thermal_conductivity_W_mK=70.,
                 cold_service_W=40e6,cold_capacity_W=l.read(A/'caplan_design.json')['thermal_per_train']['cold_net_capacity_W'],
                 max_hot_to_cold_fraction=(l.read(A/'caplan_design.json')['thermal_per_train']['cold_net_capacity_W']-40e6)/heat)
    standby_w=.98*VIN
    standby_q=(mass*G-light)/(VIN+standby_w*ch)
    # Signed axial moment of separated stream forces; two opposite trains react
    # through the paired truss. Conservative absolute-load combination.
    moment=216*qh*w+32*inlet
    A_chord=pi*(.35**2-.31**2)
    ion_work=l.B-l.GM/l.STAND+.5*VIN**2+ion
    # Worst hot-face temperature if all plant heat lands on the inner W sleeve.
    # All other deposited energy enters the intake or pump cooling circuits.
    wall_flux=1.4*f['thermal_upper_W']/(2*pi*3.928*11.62)
    thermal.update(absorber_peak_flux_W_m2=wall_flux,absorber_film_target_W_m2K=2e5,
        core_pressure_max_Pa=1.85e6,core_barrel_hoop_Pa=1.85e6*3.986/.014,
        first_wall_support_pitch_m=.0012,local_W_plate_stress_Pa=.75*1.85e6*(.0012/.0003)**2,
        active_cassette_flow_area_m2=20.,cassette_max_velocity_m_s=qli/rho/20.,
        absorber_face_upper_K=hot_liquid_K+wall_flux*(.0003/90+1/2e5),
        tungsten_melt_K=3695.,process_balance='Separate prompt and capture power. Full ion recombination charged as heat. Effective exposed emissivity regulated below full capacity to achieve equilibrium.',
        cold_coupling_target=1e-4,cooled_magnet_K=300.,magnet_refrigeration_electric_budget_W=8e6)
    heat_leak=thermal['cold_coupling_target']*heat
    thermal['cold_parasitic_W']=heat_leak
    thermal['magnet_pump_work_W']=heat_leak*(500/300-1)/.5
    thermal['cold_total_conservative_W']=40e6+heat_leak+thermal['magnet_pump_work_W']
    max_guide_length=sqrt(116**2+96**2)
    spar_euler=pi**2*180e9*pi/4*(.75**4-.73**4)/max_guide_length**2
    return dict(outer_guide_spar_euler_N=spar_euler,outer_guide_spar_load_N=inlet*max_guide_length/(8*116),
                mass=carried,loaded_kg=mass,max_loaded_for_escape_kg=max_mass,
                hover_margin_kg=max_mass-mass,standoff_m=l.STAND,gravity_m_s2=G,weight_N=mass*G,
                gross_solar_kg_s=GROSS,primary_kg_s=qa,return_H_kg_s=qh,mass_defect_kg_s=defect,
                captured_inlet_m_s=VIN,primary_local_m_s=v,primary_infinity_m_s=terminal,return_local_m_s=w,
                primary_cosine=cpjet,return_cosine=ch,incident_light_N=light,inlet_N=inlet,
                common_acceleration_m_s2=-ACC,return_recoil_N=qh*w*ch,primary_recoil_N=-qa*v*cpjet,
                external_axial_N=force,primary_W=.5*qa*v*v,return_W=.5*qh*w*w,available_jet_W=jet,
                intake_recovered_dc_W=inlet_dc,inlet_kinetic_W=kinetic,ionization_J_kg=ion,
                surface_to_mouth_J_kg=ion_work,return_solar_heat_W=qh*(.5*w*w+l.B-l.GM/l.STAND),
                hot_loop=thermal,station_pitch_moment_Nm=moment,chord_stress_Pa=moment/(6*2*A_chord),
                chord_pinned_buckle_Pa=pi**2*180e9*(pi/4*(.35**4-.31**4))/(25**2*A_chord),
                local_truss_limit_Pa=900e6,standby=dict(captured_kg_s=standby_q,return_kg_s=standby_q,
                    return_m_s=standby_w,heat_upper_W=standby_q*(.5*(VIN**2-standby_w**2)+ion),
                    solar_impact_W=standby_q*(.5*standby_w**2+l.B-l.GM/l.STAND),
                    mode='Elastic magnetic turn of bound feed; neutralize and return all species. Reactor off; measure spill and zero net axial radiation.'),
                field_arrays=dict(intake=l.field([3.14,7.2,13.8,22],26,GROSS,VIN),
                    main=l.field([3.12,4.15,5.9,8.4],18,qa,v),
                    hydrogen=l.field([1.75,2.3,3.2,4.55],13.2,qh,w)))


def orbital_trim(case='future'):
    sys.path.insert(0,str(l.ROOT/'design/engine/cap_v5/calcs'))
    import planet_screen as ll
    # Rated vector acceleration at each planet. Differential duty on an array
    # of gravity tractors; link recoil returned to the retained system.
    original=[5e-12,8e-13,8e-13,8e-13,5e-14,1e-13,1e-13,1e-13]
    # Independently specified ratings, rounded up from the larger of the two
    # model demands. The gate replays both solutions and requires >=50% reserve.
    limits={'future':[3e-12,2.5e-13,2e-13,6e-13,2e-15,1e-13,6e-15,1e-15],
            'outflow_working':[5e-13,2.5e-14,8e-15,6e-15,3e-16,2e-16,1.3e-16,1e-16]}[case]
    radii_km=[2439.7,6051.8,6371.,3389.5,69911.,58232.,25362.,24622.]
    # Two equal beams at opposite azimuths clear the planet on both incident
    # and reflected paths. Rate at Fc (including optical operating reserve).
    incidence=45.
    absorbed=2e-5
    coefficient=1.
    rows={}
    for name,cap,previous_cap,gm,r in zip(ll.NAMES,limits,original,ll.gm,radii_km):
        distance=10*r*1e3
        force=gm*1e9/l.ref.G*cap
        power=force*l.C/coefficient
        surface=power/1e8
        # Mean axial gravity on a uniform circular sheet in its tangent plane.
        edge=sqrt(1+surface/(pi*distance**2))
        disk_factor=2/(edge*(1+edge))
        mass=cap*distance**2/(l.ref.G*disk_factor)
        rows[name]=dict(rated_acceleration_m_s2=cap,planet_force_N=force,
            separation_m=distance,active_tug_mass_kg=mass,finite_disk_gravity_factor=disk_factor,minimum_axial_projection=1/edge,
            collecting_surface_m2=surface,available_mass_per_surface_kg_m2=mass/surface,
            ray_center_clearance_planet_radii=distance*sin(radians(incidence))/(r*1e3),
            ray_bundle_inner_edge_planet_radii=(distance*sin(radians(incidence))-sqrt(surface/pi))/(r*1e3),
            previous_acceleration_rating_m_s2=previous_cap,previous_optical_rating_W=2*gm*1e9/l.ref.G*previous_cap*l.C,
            delivered_optical_W=power)
    earth=rows['EMB']
    radius=6371e3
    # Worst full heat to a Lambertian face at the closest planetary surface.
    # Bound on the Earth-disk mean for direct optical tails uses the disk area.
    local_heat=absorbed*earth['delivered_optical_W']+6*earth['collecting_surface_m2']*1450*.05
    earth_flux=local_heat/(pi*(earth['separation_m']-radius)**2)+earth['delivered_optical_W']*1e-8/(pi*radius**2)
    return dict(planets=rows,sum_optical_rating_W=sum(r['delivered_optical_W'] for r in rows.values()),
        pre_audit_optical_rating_W=sum(r['previous_optical_rating_W'] for r in rows.values()),
        sizing='Independent mission-specific simultaneous ratings. Both offline secular histories must fit with at least 50% acceleration reserve above the largest sampled demand.',
        control='Maintain a/a_free=(M/M_free)^(-1/3) with tangential trim, then cancel 98% of modeled differential apsidal and nodal rates via radial and normal first harmonics. Power allocation is simultaneous full rating, including coast hold.',
        momentum='The oppositely directed reflected beams are intercepted by retained relays. Their recoil, orbital energy and angular momentum exchange must close with the rest of the system. Route final dissipation to the distant sender-radiation budget.',
        optics=dict(incidence_deg=incidence,specular_reflectivity=1-absorbed,
                    available_normal_momentum_per_P_over_c=(2-absorbed)*cos(radians(incidence)),
                    rated_normal_momentum_per_P_over_c=coefficient,
                    previous_rating_per_P_over_c=.5,
                    max_incident_W_m2_surface=1e8,assumed_reflector_areal_kg_m2=.1,
                    heat_W_m2_at_rating=absorbed*1e8,solar_heat_upper_W_m2=16000.,
                    backing_emissivity=.5,silica_strain_point_K=893+273.15,equilibrium_temperature_upper_K=((absorbed*1e8+16000)/(.5*l.SIG))**.25,
                    broadband_solar_absorptance_upper=.05,near_Earth_solar_flux_upper_W_m2=1450.,
                    illuminated_Earth_arrays=6,direct_solar_glint_budget_fraction=.0005,
                    geometry='Individually controlled facets occupy the disk. Local normals follow local gravity. Symmetric incident pairs and specular returns use offset relays. Meter incident power to command the force. Rating includes control reserve; finite spots and sidelobes require route qualification.'),
        optical_heat_fraction=absorbed,Earth_intercept_fraction_limit=1e-8,earth_tug_heat_and_spill_W_m2=earth_flux)


def balance_at_epoch(station, mission, time, acceleration):
    """Track the same primary speed at infinity as the Sun's potential changes."""
    s=station
    system_ratio=schedule.mass_ratio(time,mission['acceleration_events_SI'],
                                     mission['mass_decay_k_s'],mission['background_b'])
    natural=mission['natural_loss_kg']*time/mission['arrival_s']
    expelled=mission['inertial_mass_kg']*(1-system_ratio)-natural
    solar_fraction=1-(natural+expelled*mission['solar_loss_fraction']*l.M/mission['mission_loss_kg'])/l.M
    v=sqrt(s['primary_infinity_m_s']**2+2*l.GM*solar_fraction/l.STAND)
    w=(s['loaded_kg']*(G*solar_fraction-abs(acceleration))
       +s['primary_kg_s']*v*s['primary_cosine']-s['inlet_N']-s['incident_light_N'])/(s['return_H_kg_s']*s['return_cosine'])
    kinetic=.5*(s['primary_kg_s']*v*v+s['return_H_kg_s']*w*w)
    # Opposite pole sees outward common acceleration. This ceiling also serves
    # the handful of standby trains on the producing side.
    sb=s['standby']
    standby=(s['loaded_kg']*(G*solar_fraction+abs(acceleration))-s['incident_light_N'])/(VIN+sb['return_m_s']*s['return_cosine'])
    return dict(solar_mass_ratio=solar_fraction,gravity_m_s2=G*solar_fraction,
                primary_local_m_s=v,active_H_local_m_s=w,standby_captured_upper_kg_s=standby,
                jet_power_surplus_to_hot_W=s['available_jet_W']-kinetic)


def design():
    old=l.read(A/'caplan_design.json')
    f=fusion()
    budget=l.read(EX/'mass_budget.json')
    tr=station(f,budget,l.read(EX/'assembly.json'))
    sysmass=l.M+old['constants']['planet_mass_kg']
    force=sysmass*ACC
    # A single contiguous polar farm with 500 x 950 m cells at 80% fill.
    # Banks point radially. Enclosing angle and mean thrust direction depend on count.
    cell=500*950/.8
    single=tr['external_axial_N']
    n=ceil(1.05*force/single/12)*12
    for _ in range(4):
        mu=1-n*cell/(2*pi*l.STAND**2)
        n=ceil(1.05*force/(single*(1+mu)/2)/12)*12
    mu=1-n*cell/(2*pi*l.STAND**2)
    axial=(1+mu)/2
    duty=force/(single*n*axial)
    # Sub-resolution bank dispatch: every train is continuously held either in
    # producing mode or reflecting-fountain mode. Dispatch scales with mass;
    # hardware and active thrust per operating train stay fixed.
    active=n*duty
    missfraction=.04  # final diverter target on the *enriched stream*
    geometric=pi*190**2/cell
    # Flux at each local aperture is enriched 3.5x vs the farm mean; cap at unity.
    capture=geometric*3.5*(1-missfraction)
    standby=tr['standby']
    standby_initial=2*n-active
    captured=GROSS*active+standby['captured_kg_s']*standby_initial
    launch=captured/capture
    he3_supply=GROSS*.25*(3/4)*4.64e-4*.8
    # D plant locally returns depleted Jovian gas; only separated isotope leaves.
    Dfrac=2*2.1e-5*.73
    feed_j=f['D_kg_s']/(Dfrac*.80)
    reservoir=1.898e27*Dfrac
    D_upper=f['D_kg_s']*active*2*sqrt(l.D/ACC)
    end_raw_rate=active*feed_j/(1-D_upper/reservoir)
    D_service=end_raw_rate*5e5+active*f['D_kg_s']*4e9
    trim=orbital_trim()
    links={k:l.power_link(W/(l.L*e1*e2*e3*e4),e1,e2,e3,e4)
           for k,W,e1,e2,e3,e4 in [('lift',launch*tr['surface_to_mouth_J_kg'],.5,.8,.9,.7),
                                    ('station_service',2*n*20e6,.5,.8,.9,.5),
                                    ('deuterium_supply',D_service,.5,.8,.85,.60),
                                    ('planetary_trim',trim['sum_optical_rating_W'],.5,.8,.85,1.)]}
    swarm=dict(customers=links,beam_emitted_W=sum(r['laser_emitted_W'] for r in links.values()),
               intercepted_W=sum(r['captured_W'] for r in links.values()),
               unique_area_m2=sum(r['unique_aperture_m2'] for r in links.values()),active_poles=1,
               service_decks=2*n,standby_fountain_included=True,
               service_hubs=ceil(2*n/384),service_pupil_diameter_m=20000.,
               lift_pupils=ceil(links['lift']['dc_W']/6.4e6),lift_pupil_diameter_m=10.,
               wavelength_m=1e-6,solar_footprint_m2=1e17,incidence_limit_deg=60.,
               reference_orbit_AU=.65,service_max_distance_m=l.read(A/'swarm_requirements.json')['service_allowed_range_max_m'],
               beam_r90_m=l.read(A/'swarm_requirements.json')['service_90pct_airy_radius_m'],
               Jovian_link='Distributed orbital collection and isotropic-equivalent 0.65 AU area; broad local Jovian customer or relays. Procurement power includes 0.5 MJ/kg raw and 4 GJ/kg delivered D.',
               earth_band_half_deg=8.,duty_assumption='Continuous service under constellation handover; net radiation axial dipole actively balanced across antipodes.')
    m=schedule.mission(force,active*(tr['primary_kg_s']+tr['mass_defect_kg_s']),sysmass)
    time=m['arrival_s']
    on_seconds=m['effective_full_rate_seconds']
    natural=m['natural_loss_kg']/time
    solar_loss=GROSS*.25*active*on_seconds
    sun_ratio=1-solar_loss/l.M
    m.update(solar_loss_fraction=solar_loss/l.M,full_power_reference_fraction=duty,
             initial_throttle_fraction=duty*schedule.START/ACC,
             terminal_throttle_fraction=duty*m['end_inertial_mass_kg']/sysmass,
             reversal='pre-supported antipodal banks exchange roles',
             dispatch_model='Active train count is the full-reference count times abs(a)/a_cap times the propagated mass ratio.')
    tr['end_of_braking_balance']=balance_at_epoch(tr,m,time,-ACC)
    max_theta=degrees(acos(mu))
    # Non-radial gas must be cooled/collimated before entering a converging
    # magnetic field. Use the worst local field (near the small bore).
    guide_B=sqrt(2*l.MU*GROSS*VIN/(pi*190**2))
    loss_cone=degrees(asin(sqrt(guide_B/max(tr['field_arrays']['intake']['vacuum_axis_field_T']))))
    swarm['collector_comparison']=collector_comparison(swarm['unique_area_m2'])
    swarm.update(dipole_error_budget_N=.003*swarm['intercepted_W']/l.C,
        reserve_positive_force_N=n*single*axial-force,
        installed_sun_aperture_at_010_kg_m2_kg=swarm['unique_area_m2']*.10,
        Mercury_mass_kg=3.30e23,service_90pct_pointing_budget_rad=l.read(A/'swarm_requirements.json')['service_90pct_pointing_limit_rad'])
    feed=dict(capture_fraction=capture,macro_bore_radius_m=201.,usable_radius_m=190.,mouth_radius_m=22.,
              effective_cell_m2=cell,uniform_geometric_fill=geometric,
              necessary_aperture_flux_enrichment=3.5,transmission=.96,
              gross_launch_kg_s=launch,captured_both_poles_kg_s=captured,ballistic_fallback_kg_s=launch-captured,
              fallback_aphelion_AU=1/(1/l.STAND-VIN**2/(2*l.GM))/l.AU,
              local_mouth_density_kg_m3=GROSS/(pi*22**2*VIN),
              guide_mouth_B_T=sqrt(2*l.MU*GROSS*VIN/(pi*190**2)),
              outer_coil_ampere_turns=2*201*sqrt(2*l.MU*GROSS*VIN/(pi*190**2))/l.MU,
              guiding_loss_cone_half_deg=loss_cone,assumed_pitch_half_deg=5.,guide_compression_area=(190/22)**2,local_wind_flux_multiple=GROSS/(pi*22**2)/(l.ref.WIND/(4*pi*l.STAND**2)),
              solar_patch_B_T=sqrt(2*l.MU*launch*sqrt(2*(l.B-l.GM/l.STAND)+VIN**2)/1e17),
              cap_half_angle_deg=max_theta,farm_radius_m=l.STAND*sqrt(1-mu*mu),
              H_nozzle_offset_from_guide_m=248.,H_core_clearance_at_forecoil_m=248-201-4.55-230*tan(radians(.35)),
              H_solar_disk_margin_deg=degrees(asin(l.R/l.STAND))-.35,
              max_bypass_deposited_kg_s_per_train=.5,
              delivery='Solar source anchored to open flux, broad column guided over contiguous farm. Required 3.5x local enhancement into 380 m acceptance disks. Uncaptured bound flow must bypass hardware and fall back. Thermal pitch angle and neutral fraction are acceptance conditions.')
    fuel=dict(He3_deliverable_kg_s_per_train=he3_supply,Jovian_raw_kg_s=feed_j*active,
              Jovian_D_fraction_raw=Dfrac,Jovian_D_mission_kg=f['D_kg_s']*active*on_seconds,
              modeled_Jovian_D_inventory_kg=1.898e27*Dfrac,Jovian_raw_processed_mission_kg=-1.898e27/.8*log1p(-f['D_kg_s']*active*on_seconds/reservoir),
              peak_Jovian_raw_kg_s=end_raw_rate,
              proxy='Adopt D/H=2.1e-5 by number in Jovian H; 73% H by mass and 80% isotope recovery. Solar He3/He4=4.64e-4 by number with 80% recovery.')
    # Earth annual broadband envelope relative to an unforced twin. Costs the
    # whole received lift beam as prompt isotropic sunlight (includes fallback).
    # A 4% equator leakage factor against isotropic luminosity for sender losses
    # is an angular design requirement; handle direct disk occultation separately.
    s0=l.L/(4*pi*l.AU**2)
    hot=active*tr['hot_loop']['hot_load_W']+standby_initial*standby['heat_upper_W']
    returned_kin=active*tr['return_W']+.5*standby_initial*standby['captured_kg_s']*standby['return_m_s']**2
    bright=(links['lift']['received_W']+returned_kin)/l.L
    station_ir=2*(hot+40e6*2*n)/(4*pi*(l.AU-l.STAND)**2)/s0
    sender=swarm['intercepted_W']*.04/l.L/(1-.65)**2
    tug_flux=trim['earth_tug_heat_and_spill_W_m2']/s0
    climate=dict(earth_reference_W_m2=s0,engine_solar_mass_loss_kg=solar_loss,engine_solar_mass_loss_fraction=1-sun_ratio,
        relaxed_solar_luminosity_ratio=sun_ratio**3.5,adiabatic_earth_orbit_ratio=1/sun_ratio,
        untrimmed_earth_flux_ratio=sun_ratio**5.5,trimmed_orbit_ratio=sun_ratio**(-1/3),
        relaxed_earth_flux_ratio=sun_ratio**(3.5+2/3),solar_mass_ratio_with_natural= sun_ratio-natural*time/l.M,
        solar_return_impact_W=active*tr['return_solar_heat_W']+standby_initial*standby['solar_impact_W'],
        worst_solar_brightening_fraction=bright,station_IR_bound_fraction=station_ir,
        equator_sender_leak_relative_isotropic=.04,sender_IR_bound_fraction=sender,
        direct_occultation_budget=.0005,tug_earth_heat_and_spill_fraction=tug_flux,
        upper_increment_fraction=bright+station_ir+sender+tug_flux+trim['optics']['direct_solar_glint_budget_fraction'],
        lower_increment_fraction=sun_ratio**5.5-1-.0005,assumed_broadband_envelope_fraction=.010,
        scope='Broadband annual bolometric allocation relative to unforced Sun. Lift illumination, returned jet work charged to isotropic stellar emission; polar stations two-face Lambert upper bound. Excludes spectral response, secular stellar brightening, activity and absolute biological dose.')
    # If every neutron transmuted one previously unexposed heavy nucleus, the
    # stock consequence would be substantial. Optical depth, transport and
    # actual loss of usable material need separate treatment.
    neutron_target_ceiling=184*f['neutron_kg_s']*active*on_seconds
    climate['prompt_neutron_unattenuated_bound_W_m2']=active*f['neutron_W']/(4*pi*(l.AU-l.STAND)**2)
    climate['neutron_bound_basis']='Point-source minimum distance, isotropic emission, zero shielding and zero decay. Particle spectrum, escaped fraction and atmospheric dose unqualified.'
    tractor_stock=sum(r['active_tug_mass_kg'] for r in trim['planets'].values())
    factory_stock=6*tractor_stock+5*swarm['installed_sun_aperture_at_010_kg_m2_kg']+2*n*tr['loaded_kg']
    cycles=time/(100*l.YR)
    factory=dict(installed_stock_sensitivity_kg=factory_stock,collector_areal_kg_m2=.10,
                 all_swarm_to_collector_mass_factor=5.,replacement_interval_yr=100.,
                 assumed_mass_recovery=.9999999,cycles=cycles,installed_tug_mass_allowance_kg=6*tractor_stock,
                 neutron_heavy_target_turnover_upper_kg=neutron_target_ceiling,
                 net_stock_including_replacement_kg=factory_stock*(1+cycles*1e-7),
                 installed_lithium_kg=2*n*tr['mass']['liquid_charge_kg'],
                 scope='Sensitivity at assigned efficiencies. Requires elemental inventories, suitable ore yields, clearance, maintenance capacity and closed recycling.')
    return dict(evidence=dict(planet_screen='planetary_screen.json#future',gate='gate_C.json',
                    startup_flux='startup_cloud_flux_1.8e-14_15_1000.json',
                    mission_flux='working_cloud_flux_2e-14_14_2000.json',
                    stripping='working_cloud_forward.json'),manufacturing=factory,readiness='FUTURE-TECH',assumptions=l.read(l.BASE/'analysis/future_assumptions.json'),fusion=f,station=tr,feed=feed,fuel_supply=fuel,
                fleet=dict(active_bank_capacity=n//12,installed_antipodal_banks=2*n//12,trains_per_bank=12,
                    reactors_per_train=1,active_equivalent_trains=active,capacity_trains_per_pole=n,
                    total_installed_reactors=2*n,loaded_mass_both_poles_kg=2*n*tr['loaded_kg'],
                    cap_area_m2=cell*n,cap_mean_axial_cosine=axial,cruise_reference_force_N=force,initial_system_force_N=force*schedule.START/ACC),
                mission=m,climate=climate,planetary_trim=trim,swarm=swarm,source_step_sha256=budget['source_step_sha256'],
                ideal_reference_Myr=old['helium_ideal']['live']['clock_Myr'])


def publish():
    case=design()
    d=l.read(A/'caplan_design.json')
    sw=l.read(A/'swarm_requirements.json')
    sim=l.read(A/'sim_params.json')
    from outflow import regulated_outflow, replay
    outflow=regulated_outflow(orbital_trim('outflow_working'))
    d.update(future=case,outflow_working=outflow,as_drawn_today=dict(run='A',archive='run_A/caplan_design.json',
             geometry='run_A/caplan_station.step',gate='gate_A.json',admitted_active_thrust_N=0))
    d['run_A_provenance']='Historical top-level Run A values and fingerprints correspond to files archived under run_A/. The future case uses the current exchange files.'
    sw['future']=case['swarm']
    sw['outflow_working']=outflow['swarm']
    for p in sim['profiles'].values():
        p['hardware_model']='run_A/caplan_overall.glb'
        p['module_model']='run_A/caplan_modules.glb'
    m,tr,fleet=case['mission'],case['station'],case['fleet']
    n=fleet['active_equivalent_trains']
    axis=d['control']['outward_axis_ecliptic']
    p=dict(mission=m,case_description='Run C conditional design, quantified planet and cloud screens.',
           parameter_source='future',hardware_model='caplan_overall.glb',module_model='caplan_modules.glb',
           hardware=fleet,station=tr,standoff_m=l.STAND,readiness='FUTURE-TECH',
           gross_lift_kg_s=case['feed']['gross_launch_kg_s'],return_H_kg_s=n*tr['return_H_kg_s'],
           escaping_material_kg_s=n*tr['primary_kg_s'],primary_infinity_m_s=tr['primary_infinity_m_s'],
           primary_local_m_s=tr['primary_local_m_s'],return_station_m_s=tr['return_local_m_s'],
           standby=tr['standby'],planetary_trim=case['planetary_trim'],swarm_emitted_beam_W=case['swarm']['beam_emitted_W'],
           first_leg_sun_direction=[-x for x in axis],second_leg_sun_direction=axis,
           acceleration_cap_m_s2=ACC,events=[],time_unit='s',thrust_interpolation='Hold signed acceleration to the next event. Force = signed acceleration times instantaneous mass; signed_force_N is its boundary value.',
           flow_interpolation='Active equivalent count = cruise-reference active count times abs(a)/a_cap times M(t)/M0; all remaining installed trains use standby flow. Recompute lift and service from both poles.',
           mission_safety='Conditional on the selected acceleration ceilings, operating trim and environmental assumptions.')
    events=schedule.profile()
    for (time,acc),action in zip(events,('commission','cruise','antipodal swap','stop')):
        ratio=schedule.mass_ratio(time,events,m['mass_decay_k_s'],m['background_b'])
        on=n*abs(acc)/ACC*ratio
        station_state=balance_at_epoch(tr,m,time,acc)
        standby_count=fleet['total_installed_reactors']-on
        launched=(on*tr['gross_solar_kg_s']+standby_count*station_state['standby_captured_upper_kg_s'])/case['feed']['capture_fraction']
        lift=case['swarm']['customers']['lift']
        other=case['swarm']['beam_emitted_W']-lift['laser_emitted_W']
        p['events'].append(dict(t_s=time,act=action,signed_force_N=acc*m['inertial_mass_kg']*ratio,
            signed_acceleration_m_s2=acc,station_balance=station_state,active_trains=on,standby_trains=standby_count,
            gross_solar_lift_kg_s=launched,return_H_active_kg_s=on*tr['return_H_kg_s'],
            primary_export_kg_s=on*tr['primary_kg_s'],standby_return_kg_s=standby_count*station_state['standby_captured_upper_kg_s'],
            beam_power_upper_W=other+lift['laser_emitted_W']*launched/case['feed']['gross_launch_kg_s']))
    p['rate_basis']='Top-level profile rates are cruise ratings at departure mass. Events carry actual rates at each transition.'
    p['cutoff']='After arrival both poles switch to support-only fountains pending orbital demobilization; zero external thrust.'
    p['working_design_profile']=True
    p['construction_and_operational_assumptions']='analysis/future_assumptions.json'
    p['safety_evidence']=['planetary_screen.json','startup_cloud_flux_1.8e-14_14_2000.json','working_cloud_flux_2e-14_14_2000.json','working_cloud_forward.json','gate_C.json']
    sim['profiles']['future']=p
    sim['profiles']['outflow_working']=replay(outflow,axis)
    sim['case_policy']='Per-profile hardware and data. Run A profiles use the archived geometry. Run C feedback uses signed acceleration and changing mass. Flight qualification pending.'
    sim['default_research_profile']='future'
    sim['hardware_model']='run_A/caplan_overall.glb'
    sim['module_model']='run_A/caplan_modules.glb'
    # Regenerating a historical case must preserve the active mission branch.
    if (EX/'caplan_design.json').exists() and (EX/'sim_params.json').exists():
        existing=l.read(EX/'caplan_design.json')
        profiles=l.read(EX/'sim_params.json')['profiles']
        if 'active' in existing:
            d['active']=existing['active']
        if 'active' in profiles:
            sim['profiles']['active']=profiles['active']
    save('caplan_design.json',d)
    save('swarm_requirements.json',sw)
    save('sim_params.json',sim)


if __name__=='__main__':
    publish()
