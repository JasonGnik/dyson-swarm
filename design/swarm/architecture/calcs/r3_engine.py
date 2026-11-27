"""Bound the two DS-7 ports using the installed generator and BEAM source ledgers."""
from math import acos, asin, ceil, cos, degrees, pi, radians, sin, sqrt
from scipy.special import j0, j1
from scipy.optimize import brentq
from r2_io import AU, C, DESIGN, HERE, L, Q_, SIGMA, SWARM, YEAR, digest, peer, read, save_json
import yaml


def config():
    return yaml.safe_load((HERE/'params.yaml').read_text())['r3']


def export(name, data):
    path = HERE/'out'/f'{name}.json'
    tmp = path.with_suffix('.part')
    save_json(tmp, {**data, 'revision':'r3'})
    tmp.replace(path)


def inputs():
    paths = ['collector/out/industrial_generator.json','beaming/out/beaming.json',
             'beaming/out/transmitter_spec.json','../engine/alfven_antenna/out/engine_interface.json',
             '../engine/alfven_antenna/out/results.json','../v3_STATUS.md']
    return {p:digest(SWARM/p) for p in paths}


def calculate():
    p = config()
    e = peer('collector/out/industrial_generator.json')
    parts = peer('beaming/out/beaming.json')['receiver_and_optional_source_BOM']
    owner = peer('../engine/alfven_antenna/out/engine_interface.json')
    plasma = peer('../engine/alfven_antenna/out/results.json')
    h = plasma['hardware']
    rs = C.R_sun.to('m').m
    m_mercury = C.mercury_mass.to('kg').m
    r = owner['radius_Rsun']*rs
    lane = p['earth_orbit_reference_lane_AU']*AU
    # A host at the equatorial quadrature to the article's meridian. Segment
    # transverse distance to either pole stays outside the reserved double cone.
    distance = sqrt(lane**2+r**2)
    diam = p['entrance_pupil_m']
    wave = owner['wavelength_m']
    area = h['receiver_m2']
    rho = sqrt(area/pi)
    # Radiance/etendue upper bound (on-axis ideal pupil, no aberrations).
    eta_max = (pi*diam**2/4)*area/(wave*distance)**2
    exit_w = parts['dedicated_optical_post_train_W']
    head_w = parts['dedicated_optical_source_DC_W']
    head_kg = parts['dedicated_optical_cost_floor_kg']
    heads_per_col = int(e['P_wired_bus_W']//head_w)
    wanted = owner['incident_W_per_article_on']
    duty = owner['one_pole_duty_ceiling']
    on_heads = ceil(wanted/(exit_w*eta_max))
    mult = pi*2e-6/wave  # manufacturer's lowest BPP, sensitivity only
    flux = L/(4*pi*r*r)
    shade = []
    for f in [flux, *map(float,p['near_sun_stress_W_m2'])]:
        shade.append(dict(incident_W_m2=f,shield_absorbed_W_m2=.16*f,
                   shield_equilibrium_K=(.16*f/(.85*SIGMA))**.25,
                   maximum_cold_leak_fraction_for_50W_m2=50/f,
                   full_receiver_unshaded_incident_solar_W=f*area))
    link = dict(host='Conditional industrial silicon generator at 0.65 AU; remove the compute rack and install independent R2 dedicated optical packages. No installed or qualified link.',
                receiver='R3a 6 solar radii, 82 degree inclination, southern colatitudes 150-175 deg (orbit reaches 172); projected circular-equivalent active area, face behind solar shield.',
                wavelength_required_m=wave,pupil_m=diam,commercial_center_nm=1074,commercial_half_range_nm=6,
                commercial_spectrum_matches_requested=False, required_change='Requalify a 1064 nm source at these ratings or obtain engine-owner acceptance of a new measured receiver spectrum.',
                representative_range_m=distance,distance_AU=distance/AU,
                range_triangle_bounds_AU=[(lane-r)/AU,(lane+r)/AU],
                segment_minimum_axis_angle_deg=20.,
                incidence_to_sun_direction_at_receiver_deg=degrees(acos(r/distance)),
                photosphere_angular_radius_deg=degrees(asin(rs/r)),limb_clearance_m=r*lane/distance-rs,
                receiver_area_m2=area,equivalent_receiver_diameter_m=2*rho,
                first_dark_radius_m=1.22*wave*distance/diam,
                ideal_pupil_capture_upper=eta_max,airy_small_disk_check=(1-j0(pi*diam*rho/(wave*distance))**2-j1(pi*diam*rho/(wave*distance))**2),
                core_small_disk_BPP_sensitivity=eta_max/mult**2,
                BEAM_centroid_over_receiver_radius_trial=.10,
                centroid_geometry_rad=.1*rho/distance,
                interpretation='The tiny-aperture angular registration convention is conservative. Broad-spot small-disk irradiance can tolerate offsets far larger than one receiver radius; the diffraction bound already grants perfect centering.',
                required_incident_on_W=wanted, duty_ceiling=duty, average_incident_W=wanted*duty,
                annual_incident_kWh=(Q_(wanted,'W')*duty*Q_(1,'yr')).to('kWh').m,
                annual_bus_kWh=(Q_(h['bus_W'],'W')*duty*Q_(1,'yr')).to('kWh').m,
                generator_bus_W=e['P_wired_bus_W'],source_DC_W=head_w,aperture_exit_W=exit_w,heat_per_head_W=parts['dedicated_optical_heat_W'],
                package_mass_kg=head_kg,heads_per_generator_electrical_ceiling=heads_per_col,
                single_head_incident_ceiling_W=eta_max*exit_w,single_host_incident_ceiling_W=heads_per_col*eta_max*exit_w,
                ideal_minimum_simultaneous_heads=on_heads,ideal_minimum_generators=ceil(on_heads/heads_per_col),
                minimum_source_mass_kg=on_heads*head_kg,minimum_on_source_DC_W=on_heads*head_w,
                minimum_annual_source_electric_kWh=on_heads*head_w/1000*duty*YEAR/3600,
                field_status='Laboratory-equivalent package mass floor; observing geometry, deck/radiator integration, spectrum and cold-side survival are unqualified. Decline flight service.',
                source_BOM=parts['dedicated_optical_cost_floor_parts'], receiver_hardware=h,
                receiver_shield_cases=shade,bare_solar_flux_at_2_6_10_Rsun_W_m2=[L/(4*pi*(z*rs)**2) for z in (2,6,10)],
                incident_beam_flux_W_m2=wanted/area,receiver_conversion_heat_W=wanted-h['bus_W'],
                qualified_annual_kWh=0.,firm_W=0.)
    offaxis = sqrt(lane**2+r**2-2*lane*r*sin(radians(30)))
    link['southern_pass_geometry'] = dict(orbit_inclination_deg=82,closest_pole_deg=8,
            representative_southern_colatitude_deg=160,plane='four azimuthal source sectors in the equatorial lane, full field per sector if sector redundancy is bought',
            pass_range_bounds_AU=[offaxis/AU,distance/AU],sector_spacing_deg=90,
            guaranteed_geometry='Nearest sector has nonnegative horizontal dot with article. Thus the entire segment stays at least the article polar angle from the axis. The upper range includes quadrature. Thermal baffle acceptance and continuous tracking untested.',
            four_fully_redundant_source_heads=4*on_heads)
    link['alternative_1064nm_R1_head'] = dict(source='beaming/notes/round1/transmitter_spec.json; historical unqualified comparator',
            launched_W=14000,DC_W=40000,mass_floor_kg_without_external_cooling=277,
            perfect_center_single_head_W=14000*eta_max,ideal_simultaneous_heads=ceil(wanted/(14000*eta_max)))
    # A local optical injection fixture avoids long-range propagation. All optics inside
    # the shaded laboratory enclosure; switches gate the experiment by orbital pass.
    fixture_eff=.75; modules=ceil(wanted/(exit_w*fixture_eff))
    fixture_dc=wanted/(exit_w/head_w*fixture_eff)
    reuse_per_col=heads_per_col
    equivalent_collectors=ceil(modules/reuse_per_col)
    light_input=fixture_dc*e['P_sun_intercepted_W']/e['P_wired_bus_W']
    link['local_enclosed_optical_injection_trade']=dict(status='Alternate science boundary, conditional design only. No interplanetary delivery or open-air high-flux pointing. Frequency-qualified source and high-temperature enclosure required.',
        host='shielded R3a laboratory, attached lateral optical input, inside a common shade at 6 solar radii and outside 5 degrees; local power would replace lane electricity',
        enclosed_optical_path_m_assumed=8,input_plane_m2=area,contained_transfer_fraction_assumed=fixture_eff,
        independent_BEAM_packages=modules,packages_mass_kg=modules*head_kg,
        conditioned_generator_bus_equivalents=equivalent_collectors,source_on_input_W=fixture_dc,
        internal_baffle_spill_W=wanted*(1/fixture_eff-1),source_and_transport_heat_W=fixture_dc-wanted,
        source_only_extra_radiator_m2_at_300K=(fixture_dc-wanted)/(.9*SIGMA*300**4-50),
        assumed_diluted_solar_input_on_W=light_input,minimum_admitted_sunlight_area_at_6R_m2=light_input/flux,
        nominal_generator_sunlight_density_W_m2=e['P_sun_intercepted_W']/e['area_m2'],
        source_electric_kWh_yr=fixture_dc*duty*YEAR/3.6e6,
        requirements='Diffuse admitted solar light over protected generator wings; actual shade area, rejection of PV heat, spectral acceptance, flight masses and support for 4–100 MW/m2 remain unsolved. The generator power equivalence does not license normal wings in direct sunlight.')
    planning = []
    f = p['link_capture_trial']
    for eta in p['eta_c']:
        bus = float(p['basal_planning_W'])/eta
        optical = bus/(h['bus_W']/wanted)
        rows = []
        for label,cap in [('lossless propagation floor',1.),('extended receivers, assumed 85 percent interception',f),
                          ('fixed 16.09 m2 receiver per independent footprint, ideal diffraction upper',eta_max)]:
            heads = ceil(optical/(exit_w*cap))
            count = (heads+heads_per_col-1)//heads_per_col
            mass = heads*head_kg+count*e.get('reference_mass_kg',e['mass_kg'])
            rows.append(dict(case=label,propagation_capture=cap,simultaneous_links=heads,
                dedicated_generators=count,head_mass_kg=heads*head_kg,generator_mass_kg=count*e.get('reference_mass_kg',e['mass_kg']),current_grade_generator_mass_kg=count*e['mass_kg'],
                TX_only_fraction_Mercury=heads*head_kg/m_mercury,TX_plus_generators_fraction_Mercury=mass/m_mercury,
                captured_sunlight_W=count*e['P_sun_intercepted_W'],
                additional_trim_incident_W=count*e.get('additional_solar_incident_on_trim_W',0),
                PV_and_trim_interception_fraction_Lsun=count*(e['P_sun_intercepted_W']+e.get('additional_solar_incident_on_trim_W',0))/L,captured_fraction_Lsun=count*e['P_sun_intercepted_W']/L,
                generator_bus_draw_W=heads*head_w,aperture_exit_W=heads*exit_w,
                escaped_or_spilled_W=heads*exit_w*(1-cap),generator_heat_and_optical_losses_W=count*e['P_sun_intercepted_W']-heads*exit_w,
                earliest_operational_reference_year=None))
        planning.append(dict(eta_electrical_to_basal=eta,basal_W=float(p['basal_planning_W']),antenna_bus_W=bus,
              bus_fraction_Lsun=bus/L,incident_optical_W=optical,incident_optical_fraction_Lsun=optical/L,
              receiver_conversion_heat_W=optical-bus,whole_cold_heat_if_scaled_like_article_W=bus*h['cold_heat_W']/h['bus_W'],
              receiver_field_fraction_of_6R_north_annulus=(optical/owner['incident_irradiance_W_m2'])/(2*pi*r*r*(cos(radians(5))-cos(radians(30)))),illuminated_area_at_article_flux_m2=optical/owner['incident_irradiance_W_m2'],
              minimum_simultaneous_article_bus_equivalents=ceil(bus/h['bus_W']),
              one_pole_duty_fleet_equivalents=ceil(bus/(h['bus_W']*duty)),cases=rows))
    d = read(HERE/'round2/engine_interface.json')
    d.update(status='v3 owner disposition: passive photon cap, 0 W firm. Historical active cases are demand sensitivities only.',
             input_sha256_r3=inputs(),engine_owner_revision='v3',firm_propulsion_demand_W=0.,
             v2_withdrawn_planning_option=dict(location='North, 5 < colatitude < 30 deg; 2–10 solar radii. Historical ideal axial estimate. Positive north recoil actually requires southern exhaust.',options=planning,
                receiver_flux_and_thermal=shade,assumed_delivered_optical_to_bus=h['bus_W']/wanted,
                required_ideal_85pct_receiver_diameter_m=2*brentq(lambda x:1-j0(x)**2-j1(x)**2-f,3.83,10)*wave*distance/(pi*diam),
                high_capture_first_dark_disk_diameter_m=2*link['first_dark_radius_m'],
                high_capture_note='An ideal circular pupil encloses only 83.8% inside its first dark ring. 85% requires a larger aperture; finite BPP widens it further. Field overlap and occultation unpriced.',
                open_flux_required_to_favorable_area=plasma['required_base_area_at_reference_m2']/plasma['favorable_base_area_m2'],
                annular_basal_limit_W=plasma['max_annular_basal_W'],break_even_optical_to_basal_range=sorted(plasma['break_even_optical_to_basal']),
                modeled_optical_to_basal=owner['conditional_single_pass_optical_to_outward_base'],
                passive_N_per_intercepted_W=2.41e-9,active_modeled_N_per_intercepted_W_range=[5.1e-14,1.3e-13],
                mechanism_status='No verified positive wave coupling; even the optimistic area and photon economics reject operation. No reference calendar date for either link.'),
             v3_optional_research_link=link)
    d['alfven_interface_v2']['superseded_by']='v2_withdrawn_planning_option (v3 disposition)'
    return d

if __name__=='__main__':
    export('engine_interface',calculate())
