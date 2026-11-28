"""Solar-anchored escape on the same bounded acceleration history as the station."""
from math import acos, cos, degrees, pi, prod, radians, sqrt
import ladder as l
import schedule
from aperture import collector_comparison


def regulated_outflow(trim):
    baseline=l.read(l.EXPORT/'caplan_design.json')
    sysmass=l.M+baseline['constants']['planet_mass_kg']
    force=sysmass*schedule.CAP
    # Count the full first and second ionization bill even for a coronal source.
    ion=(.75*13.5984+.25/4*(24.5874+54.4178))*l.ELECTRON/l.MP
    fixed=l.B+ion
    speed=sqrt(2*fixed)
    launch=sqrt(speed**2+2*l.B)
    cosine=cos(radians(8))
    flow=force/(speed*cosine)
    specific=fixed+speed**2/2
    footprint=1e16
    efficiency=(.30,.625,.8,2/3)
    net=prod(efficiency)
    # Keep 5% adjustable headroom against an imperfect radiation dipole.
    reserve=.05
    lift=l.power_link(flow*specific/(l.L*net),*efficiency)
    installed=l.power_link((1+reserve)*flow*specific/(l.L*net),*efficiency)
    trim_link=l.power_link(trim['sum_optical_rating_W']/(l.L*.5*.8*.85),.5,.8,.85,1.)
    links=dict(polar_outflow=lift,planetary_trim=trim_link)
    allocation={key:sum(v[key] for v in links.values()) for key in
                ('captured_W','laser_emitted_W','unique_aperture_m2')}
    max_light=installed['captured_W']+trim_link['captured_W']
    swarm=dict(customers=links,intercepted_W=allocation['captured_W'],
               beam_emitted_W=allocation['laser_emitted_W'],unique_area_m2=allocation['unique_aperture_m2'],
               installed_lift=installed,installed_total_sunlight_W=max_light,
               reserved_axial_force_N=reserve*force,radiation_dipole_allowance_N=.003*max_light/l.C,
               reference_orbit_AU=.65,earth_band_half_deg=8.,
               basis='Lift and trim have separate apertures. Full trim remains available during coast. A 5% lift reserve is installed and excluded from nominal consumption.')
    swarm['installed_unique_area_m2']=installed['unique_aperture_m2']+trim_link['unique_aperture_m2']
    swarm['collector_comparison']=collector_comparison(swarm['installed_unique_area_m2'])
    m=schedule.mission(force,flow,sysmass)
    m.update(reversal='Hand over to the prepared opposite solar polar source.',
             dispatch_model='Escaping flow is its reference rate times abs(a)/a_cap times the instantaneous system mass ratio.',
             full_power_reference_fraction=1/(1+reserve),
             initial_throttle_fraction=schedule.START/schedule.CAP/(1+reserve),
             terminal_throttle_fraction=m['end_inertial_mass_kg']/sysmass/(1+reserve))
    sun=1-m['solar_loss_fraction']
    solar_flux=l.L/(4*pi*l.AU**2)
    # Reuse the C source bounds. Charge the entire delivered lift illumination
    # to stellar brightening even though part actually leaves in the plume.
    bright=installed['received_W']/l.L
    sender=max_light*.04/l.L/(1-.65)**2
    tug_heat=trim['earth_tug_heat_and_spill_W_m2']/solar_flux
    climate=dict(engine_solar_mass_loss_kg=m['mission_loss_kg'],engine_solar_mass_loss_fraction=m['solar_loss_fraction'],
                 solar_mass_ratio_with_natural=sun-m['natural_loss_kg']/l.M,
                 relaxed_solar_luminosity_ratio=sun**3.5,trimmed_orbit_ratio=sun**(-1/3),
                 relaxed_earth_flux_ratio=sun**(3.5+2/3),untrimmed_earth_flux_ratio=sun**5.5,
                 worst_solar_brightening_fraction=bright,sender_IR_bound_fraction=sender,
                 tug_earth_heat_and_spill_fraction=tug_heat,direct_occultation_budget=.0005,
                 lower_increment_fraction=sun**5.5-1-.0005,
                 upper_increment_fraction=bright+sender+tug_heat+trim['optics']['direct_solar_glint_budget_fraction'],
                 assumed_broadband_envelope_fraction=.01,
                 scope='Annual bolometric delta relative to an undriven twin. Requires clean polar gas, bounded optical spill and equatorial leakage <=4% of isotropic. Solar response, spectrum, particle dose and magnetic transients require separate evidence.')
    return dict(readiness='FUTURE-TECH',mission=m,swarm=swarm,climate=climate,planetary_trim=trim,
                fuel_supply=dict(Jovian_D_mission_kg=0.),reactor_count=0,station_count=0,
                source='Two prepared, rooted polar sources with one active at a time. Count incremental escaping gas and Maxwell stresses at the stellar anchor. Zero net radiative thrust credited.',
                baseline_reference='electric.live',useful_energy_efficiency=net,
                escape=dict(terminal_m_s=speed,ballistic_surface_equivalent_m_s=launch,
                            maximum_axial_angle_deg=8.,axial_cosine=cosine,cone_basis='Worst-edge projection. Meter flow to net measured axial momentum.',
                            gross_escaping_kg_s=flow,binding_J_kg=l.B,ionization_J_kg=ion,
                            kinetic_at_infinity_J_kg=speed**2/2,useful_J_kg=specific,
                            energy_basis='Full departure solar binding at fixed radius is an upper allowance. Retune source work as the Sun loses mass to hold the terminal speed.',
                            footprint_m2=footprint,footprint_half_deg=degrees(acos(1-footprint/(2*pi*l.R**2))),
                            assumed_local_divergence_half_deg=3.,rated_incident_patch_W_m2=installed['received_W']/footprint,
                            launch_ram_field_T=sqrt(2*l.MU*(1+reserve)*flow*launch/footprint),
                            field_basis='Magnetic pressure equal to mean outgoing ram pressure at full installed rate. Topology, plasma loading, time-dependent detachment and angular tails remain assumed.'),
                evidence=dict(planets='planetary_screen.json#outflow_working',cloud='Same polar acceleration and epochs as future, with fixed solar GM in the restricted cloud model.',
                              technology='analysis/future_assumptions.json',audit='ASSUMPTIONS.md'))


def replay(case,axis):
    m=case['mission']
    e=case['escape']
    links=case['swarm']['customers']
    history=m['acceleration_events_SI']
    events=[]
    for (time,acc),label in zip(history,('commission','cruise','antipodal swap','stop')):
        ratio=schedule.mass_ratio(time,history,m['mass_decay_k_s'],m['background_b'])
        dispatch=abs(acc)/schedule.CAP*ratio
        events.append(dict(t_s=time,act=label,signed_acceleration_m_s2=acc,
            signed_force_N=acc*m['inertial_mass_kg']*ratio,primary_export_kg_s=e['gross_escaping_kg_s']*dispatch,
            beam_power_upper_W=links['planetary_trim']['laser_emitted_W']+links['polar_outflow']['laser_emitted_W']*dispatch))
    return dict(parameter_source='outflow_working',readiness=case['readiness'],mission=m,
                hardware_model=None,module_model=None,working_design_profile=True,actuator='rooted solar outflow',
                primary_infinity_m_s=e['terminal_m_s'],escaping_material_kg_s=e['gross_escaping_kg_s'],
                return_H_kg_s=0.,standoff_m=None,swarm_emitted_beam_W=case['swarm']['beam_emitted_W'],
                first_leg_sun_direction=[-x for x in axis],second_leg_sun_direction=axis,
                time_unit='s',events=events,planetary_trim=case['planetary_trim'],
                thrust_interpolation='Hold signed acceleration until the next event. Multiply by instantaneous mass. Apply the sign once along the first-leg axis.',
                flow_interpolation=m['dispatch_model'],cutoff='Stop incremental polar lift and retain the trim allocation through coast.',
                safety_evidence=case['evidence'])
