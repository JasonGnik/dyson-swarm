"""Caplan ladder control volumes and Run B data. SI internally; see README for equations."""
from math import asin, acos, atan, ceil, cos, degrees, exp, hypot, pi, radians, sin, sqrt, tan
from pathlib import Path
import hashlib
import json
import sys
from scipy.optimize import brentq

BASE=Path(__file__).resolve().parents[1]
ROOT=BASE.parents[2]
EXPORT=BASE/'exports/run_A' if (BASE/'exports/run_A').is_dir() else BASE/'exports'
sys.path.insert(0,str(ROOT/'design/research/calcs'))
import breakthroughs as ref
C,GM,M,R,L,AU,YR,MYR,D=ref.C,ref.GM,ref.M,ref.R,ref.L,ref.AU,ref.YR,ref.MYR,ref.D
MU,SIG,B=ref.MU0,ref.SIGMA,ref.BIND
STAND=.4*AU
ELECTRON=1.602176634e-19
MP=1.67262192595e-27
BASIS='design/research/BREAKTHROUGHS.md §§1–7 and calcs/breakthroughs.py'
GEOM='exports/assembly.json from reopened caplan_station.step'
LEVEL='BREAKTHROUGH-NEEDED'
def read(path):return json.loads(Path(path).read_text())
def save(name,data):
    path=EXPORT/name; tmp=path.with_suffix(path.suffix+'.partial')
    tmp.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n');tmp.replace(path)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def historical_input(path):
    original=ROOT/path
    if EXPORT.name=='run_A':
        if original.parent==BASE/'exports':
            return EXPORT/original.name
        saved=EXPORT/'sources'/(original.name+'.txt')
        if saved.is_file():
            return saved
    return original

def mission(force,q,total_mass):
    """Positive scalar thrust. Analytic constant-mass clock and frozen-rate rocket sensitivity."""
    a=force/total_mass
    t=2*sqrt(D/a)
    U=force/q if q else None
    tvar=t-D/U if q else t
    x=1-q*tvar/total_mass
    return dict(thrust_N=force,acceleration_m_s2=a,inertial_mass_kg=total_mass,
                distance_m=D,clock_Myr=t/MYR,turn_s=t/2,arrival_s=t,peak_m_s=a*t/2,
                mass_flow_export_kg_s=q,mission_loss_kg=q*t,solar_loss_fraction=q*t/M,
                frozen_rate_variable_mass_Myr=tvar/MYR,
                variable_mass_turn_s=tvar/(1+sqrt(x)) if q else t/2,
                basis='Straight fixed ruler, equal full-thrust legs, no construction or turn delay. Variable-mass fields assume constant F and q.')
def environment(m):
    a=m['acceleration_m_s2']; x=1-m['solar_loss_fraction']
    return dict(adiabatic_orbit_ratio=1/x,relaxed_luminosity_ratio=x**3.5,
                relaxed_earth_flux_ratio=x**5.5,stark_saddle_AU=sqrt(GM/a)/AU,
                neptune_gravity_m_s2=GM/(30.1*AU)**2,
                alpha_direction_screen_ratio=a/2.3e-12,pole_screen_ratio=a/4.5e-11,
                outer_cloud_sensitivity_ratio=a/2e-14,
                provenance='Equilibrium sensitivity from Caplan Eq 7 and report §2. One-Myr directional delta-e screens in research/novel/B_planets; cloud in C_oort.')
def ideal_cases(m_planets):
    useful=.01*L
    u=sqrt(2*B);q=useful/(B+u*u/2);force=q*u*cos(radians(8))
    cold=dict(provenance=BASIS,readiness=LEVEL,intercept_W=.1*L,useful_W=useful,
        binding_J_kg=B,lift_W=q*B,terminal_kinetic_W=q*u*u/2,
        terminal_m_s=u,surface_m_s=hypot(u,u),gross_kg_s=q,cone_half_deg=8,
        axial_fraction=cos(radians(8)),footprint_m2=1e17,launch_field_T=sqrt(2*MU*q*hypot(u,u)/1e17),
        axial_N_per_intercept_W=force/(.1*L),sun=mission(force,q,M),
        live=mission(force,q,M+m_planets))
    qg=.1*L/B
    he=qg/4; h=qg-he
    v=sqrt(2*.25*ref.HE_ENERGY/(1+he/h))
    burn=he*ref.HE_ENERGY
    hot=dict(provenance=BASIS,readiness=LEVEL,lift_work_W=.1*L,gross_kg_s=qg,helium_kg_s=he,
        hydrogen_kg_s=h,primary_m_s=v,return_m_s=v*he/h,nuclear_W=burn,
        main_W=.5*he*v*v,return_W=.5*h*(he*v/h)**2,residual_W=.75*burn,
        emitter_m2_at_1000K=.75*burn/(.9*SIG*1000**4),impact_W=.5*h*(he*v/h)**2+h*(B-GM/STAND),
        sun=mission(he*v,he,M),live=mission(he*v,he,M+m_planets))
    for c in (cold,hot):c['environment']=environment(c['sun'])
    return cold,hot

def flow_balance(power,station_mass,scale=1.,axial_mean=1.,m_sys=M,photon_N=0):
    """Per-train power and local speeds. Solve jet kinetics and signed station F=ma together.
    scale = actual trains operating; all symmetry-related transverse components cancel.
    """
    qhe=power/ref.HE_ENERGY; qh=3*qhe
    qa=qhe*(1-ref.HE_ENERGY/C**2)
    vin=sqrt(2*GM/STAND); inlet=4*qhe*vin
    gravity=station_mass*GM/STAND**2
    cp,ch=.99,cos(radians(.25))
    def speeds(v):
        terminal=sqrt(max(0.,v*v-vin*vin))
        thrust=qa*terminal*cp
        common=-scale*axial_mean*thrust/m_sys
        w=(qa*v*cp+gravity-inlet-photon_N+station_mass*common)/(qh*ch)
        return terminal,w,thrust,common
    def residual(v):
        w=speeds(v)[1]
        return .5*(qa*v*v+qh*w*w)-.25*power
    if residual(vin)>=0:
        raise ValueError('Return support consumes the available jet budget before any ash escapes')
    v=brentq(residual,vin,sqrt(.5*power/qa))
    terminal,w,thrust,common=speeds(v)
    if w<=0:raise ValueError('This branch requires sunward hydrogen')
    fp,fh=qa*v*cp,qh*w*ch
    return dict(gross_kg_s=4*qhe,helium_kg_s=qhe,ash_kg_s=qa,hydrogen_kg_s=qh,
        mass_defect_kg_s=qhe-qa,inlet_m_s=vin,inlet_N=inlet,primary_local_m_s=v,
        primary_infinity_m_s=terminal,return_local_m_s=w,primary_cosine=cp,return_cosine=ch,
        external_axial_N=thrust,main_recoil_N=-fp,return_recoil_N=fh,weight_N=gravity,
        sunlight_N=photon_N,station_acceleration_m_s2=common,
        station_residual_N=fh-fp-gravity+inlet+photon_N-station_mass*common,
        main_W=.5*qa*v*v,return_W=.5*qh*w*w,inlet_thermal_W=.5*4*qhe*vin**2,
        solar_impact_W=qh*(w*w/2+B-GM/STAND),nuclear_W=power,hardware_residual_W=.75*power,
        loaded_mass_kg=station_mass,light_delay_s=STAND/C,
        return_flight_upper_s=(STAND-R)/w,disk_half_angle_deg=degrees(asin(R/STAND)))
def field(radii,zlength,flow,speed):
    """All four coaxial eight-turn rings driven at one current. Vacuum on-axis lower bound."""
    positions=[i*zlength/(len(radii)-1) for i in range(len(radii))]
    required=[];per_amp=[]
    for r,z in zip(radii,positions):
        required.append(sqrt(2*MU*flow*speed/(pi*r*r)))
        per_amp.append(sum(MU*8*(a+.079)**2/(2*((a+.079)**2+(z-b)**2)**1.5)
                           for a,b in zip(radii,positions)))
    amps=max(b/k for b,k in zip(required,per_amp))
    return dict(ring_bore_radii_m=radii,length_m=zlength,turns_per_ring=8,series_current_A=amps,
        required_pressure_field_T=required,vacuum_axis_field_T=[k*amps for k in per_amp],
        engineering_current_A_mm2=amps/(60*18),
        provenance='CAD bores and pancake centrelines; thin circular Biot-Savart loops, B²/(2 mu0) >= q v / (pi r²). Plasma closure, peak conductor field and detachment open.')
def return_flight(w):
    from scipy.integrate import quad
    return quad(lambda r:1/sqrt(w*w+2*GM*(1/r-1/STAND)),R,STAND)[0]

def irradiance_at_earth(heat,cap_deg,rings=24,sectors=48):
    """Two-sided Lambertian residual power, radial panels on an unobscured .4 AU cap.
    Flux on an Earth collector normal to each incoming pencil, before surface averaging.
    """
    import numpy as np
    mu=1-(np.arange(rings)+.5)/rings*(1-cos(radians(cap_deg)))
    phi=(np.arange(sectors)+.5)*2*pi/sectors
    nu,az=np.meshgrid(mu,phi)
    radial=np.column_stack((np.sqrt(1-nu.ravel()**2)*np.cos(az.ravel()),
                            np.sqrt(1-nu.ravel()**2)*np.sin(az.ravel()),nu.ravel()))
    tilt=acos(read(ROOT/'web/sim/data/parameters.json')['values']['solar_axis'][2])
    grid=[]
    for lat in np.linspace(-tilt,tilt,65):
        line=np.array([np.cos(lat),0,np.sin(lat)])*AU-radial*STAND
        dist=np.linalg.norm(line,axis=1)
        cosine=np.abs((line*radial).sum(axis=1))/dist
        grid.append(float(heat/(2*pi)*np.mean(cosine/dist**2)))
    return [min(grid),max(grid)]

def power_link(f,eta_pv,eta_laser,eta_link,eta_work):
    capture=f*L; dc=capture*eta_pv; beam=dc*eta_laser; recv=beam*eta_link; useful=recv*eta_work
    aperture=4*pi*(.65*AU)**2*f
    return dict(unique_fraction=f,unique_aperture_m2=aperture,captured_W=capture,dc_W=dc,
        laser_emitted_W=beam,emitted_Lsun=beam/L,received_W=recv,useful_W=useful,
        efficiencies=dict(sun_to_DC=eta_pv,DC_to_light=eta_laser,intercepted_beam=eta_link,absorbed_to_work=eta_work),
        sender_heat_or_reflection_W=capture-dc+dc-beam,spill_W=beam-recv,receiver_loss_W=recv-useful,
        collector_100kW_equivalents=dc/1e5,beamer_count_100kW_DC=ceil(dc/1e5),
        equivalent_sun_aperture_per_beamer_m2=aperture/(dc/1e5),
        gross_target_fraction_Lsun=useful/L)

def calculate():
    live=read(ROOT/'web/sim/data/parameters.json')['values']
    planet_mass=sum(i['gm_km3_s2']*1e9/ref.G for i in live['planets'])
    inert=M+planet_mass
    cold,ideal=ideal_cases(planet_mass)
    native=read(EXPORT/'assembly.json'); bom=read(EXPORT/'mass_budget.json')
    items=native['parts']; ntrain=native['occurrences']['One terawatt process train']
    def area(name,thickness_mm):
        p=items[name]
        return p['volume_mm3']/thickness_mm*1e-6*p['count']/ntrain
    hot_area=area('Radiating carbon-carbon spreader lamina',.64)
    cold_area=area('Selective cold radiator paddle',1.2)
    pv_area=area('Laser matched junction tile',.28)
    solar=L/(4*pi*STAND**2)
    rating=1e12; service=40e6
    thermal=dict(temperature_K=1800,emissivity=.85,view_factor=.82,absorptance=.3,
        hot_planform_m2=hot_area,cold_planform_m2=cold_area,receiver_active_m2=pv_area,
        cold_temperature_K=500,cold_view_factor=.82,cold_emissivity=.9,cold_absorptance=.10,
        service_received_W=service,service_dc_W=service*.5)
    t=thermal
    hot_flux=2*t['emissivity']*SIG*t['temperature_K']**4*t['view_factor']-t['absorptance']*solar
    t['hot_net_capacity_W']=hot_flux*hot_area
    t['cold_net_capacity_W']=cold_area*(2*.9*.82*SIG*500**4-.10*solar)-pv_area*.10*solar
    t['hot_area_all_thermalized_ref_emitting_m2']=2*ideal['residual_W']/hot_flux
    dry=bom['cad_kg']/ntrain
    # 20% carried allowance for drives, insulation, controls, working inventory and spares.
    # Count sunlight on major opaque projected areas, unit momentum coefficient; other photon
    # anisotropy is excluded from external thrust and must be measured.
    loaded=dry*1.2; light=solar*(hot_area+cold_area+pv_area)/C
    qhe=rating/ref.HE_ENERGY; qg=4*qhe
    ionization=(.75*13.5984+.25/4*(24.5874+54.4178))*ELECTRON/MP
    feed_cost=B+ionization
    trains=ideal['lift_work_W']/(qg*feed_cost)
    cell_area=500*2240
    packing=.65; cap_angle=5.
    cap_area=2*pi*STAND**2*(1-cos(radians(cap_angle)))
    packed_banks=int(cap_area*packing/(ntrain*cell_area))
    active=packed_banks*ntrain; mean_cos=(1+cos(radians(cap_angle)))/2
    local=flow_balance(rating,loaded,active,mean_cos,inert,light)
    t['required_hot_planform_m2']=(local['hardware_residual_W']+local['inlet_thermal_W'])/hot_flux
    t['hot_headroom_W']=t['hot_net_capacity_W']-local['hardware_residual_W']-local['inlet_thermal_W']
    t['cold_headroom_W']=t['cold_net_capacity_W']-service
    # Two thin-walled 620 mm OD hot trunks; effective heat flux and hypothetical mass flux.
    transport_area=2*pi*.306**2
    t.update(trunk_flow_area_m2=transport_area,trunk_heat_flux_W_m2=(.75*rating+local['inlet_thermal_W'])/transport_area,
        wing_root_latent_J_kg_assumption=2e7,required_circulation_kg_s=(.75*rating+local['inlet_thermal_W'])/2e7,
        fin_half_span_m=9.975,fin_gauge_m=.00064,assumed_inplane_k_W_mK=650,
        one_dimensional_solid_fin_drop_K=(.75*rating/hot_area)*9.975**2/(2*650*.00064))
    # Add service light as an independent customer. Pair lateral links for zero net axial recoil.
    r2link=power_link(.1,.30,.625,.8,2/3)
    eta3=.5*.8*.9*.7
    r3link=power_link(.1/eta3,.5,.8,.9,.7)
    aux=power_link(service*trains/(L*.5*.8*.9),.5,.8,.9,.5)
    loaded_full=flow_balance(rating,loaded,trains,1.,inert,light)
    def fleet(f,q,ct,k):
        m=mission(f*ct*k,q*ct,inert)
        return dict(trains=ct,banks=ct/ntrain,mean_axial_cosine=k,mission=m,environment=environment(m),
                    gross_lift_kg_s=qg*ct,returned_H_kg_s=3*qhe*ct,
                    loaded_station_mass_kg=loaded*ct,nuclear_W=rating*ct,
                    main_W=(local if ct==active else loaded_full)['main_W']*ct,
                    return_W=(local if ct==active else loaded_full)['return_W']*ct)
    full=fleet(loaded_full['external_axial_N'],qhe,trains,1.)
    polar=fleet(local['external_axial_N'],qhe,active,mean_cos)
    fj=local['primary_local_m_s']; hj=local['return_local_m_s']; vin=local['inlet_m_s']
    chamber_vol=pi*3.928**2*11.76
    fields=dict(intake=field([3.14,7.2,13.8,22],26,qg,vin),
                main=field([3.12,4.15,5.9,8.4],18,local['ash_kg_s'],fj),
                hydrogen=field([1.75,2.3,3.2,4.55],13.2,3*qhe,hj))
    gas=dict(helium_mass_fraction=.25,hydrogen_mass_fraction=.75,ionization_J_kg=ionization,
        specific_lift_to_station_J_kg=B-GM/STAND,arrival_kinetic_J_kg=GM/STAND,
        total_feed_work_J_kg=feed_cost,assumed_capture_fraction=1.,
        mouth_area_per_train_m2=pi*22**2,mouth_flux_kg_m2_s=qg/(pi*22**2),
        aperture_fill_fraction=pi*22**2/cell_area,
        gas_density_at_mouth_kg_m3=qg/(pi*22**2*vin),
        natural_wind_all_sky_kg_s=ref.WIND,natural_wind_mass_flux_kg_m2_s=ref.WIND/(4*pi*STAND**2),
        required_wind_enhancement_full=qg*trains/ref.WIND,separator_T=.01,
        separator_proton_Hz=ELECTRON*.01/(2*pi*MP),separator_alpha_Hz=ELECTRON*.01/(4*pi*MP),
        assumed_helium_burn_fraction=1.,net_nuclear_to_jets=.25,helium_release_J_kg=ref.HE_ENERGY,
        chamber_clear_volume_m3=chamber_vol,required_nuclear_W_m3=rating/chamber_vol,
        receiver_W_m2=service/pv_area,aux_dc_J_per_kg=.5*service/qg,
        return_divergence_deg=.25,return_pointing_allowance_deg=.10,
        inlet_half_angle_if_single_mouth_deg=degrees(atan(22/(STAND-R))))
    forcing=dict(reference_axis='solar north J2000 ecliptic',outward_axis_ecliptic=live['solar_axis'],
        first_leg_Sun_unit_vector=[-x for x in live['solar_axis']],second_leg_Sun_unit_vector=live['solar_axis'],
        free_fall_s=pi/2*sqrt(STAND**3/(2*GM)),
        both_off_initial_gravity_m_s2=GM/STAND**2,
        return_only_loss_initial_inward_m_s2=(local['return_recoil_N']/loaded),
        return_trip_slip_m_at_1s=.5*local['return_recoil_N']/loaded,
        maximum_matched_trip_s_for_10m=sqrt(20*loaded/local['return_recoil_N']),
        local_normal_control='Neighbouring trains reverse x offsets; opposing pitch moments cancel over each pair. Shut both jets locally; reserve orbital recovery before shutdown.',
        direct_return_hit_clearance_deg=local['disk_half_angle_deg']-.25-.10)
    packed_fraction=active/trains
    layout=dict(per_train_cell_m2=cell_area,cell_pack_fraction=packing,cap_half_angle_deg=cap_angle,
        max_one_pole_banks=packed_banks,active_fraction_of_full_feed=packed_fraction,
        full_footprint_m2=trains*cell_area/packing,polar_cap_area_m2=cap_area,
        full_required_spherical_half_angle_deg=degrees(acos(1-trains*cell_area/(packing*2*pi*STAND**2))),
        active_pole_loaded_mass_kg=active*loaded,two_pole_installed_mass_kg=2*active*loaded,
        return_strategy='Radial local axes converge on Sun. Antipodal reserve bank for braking; inactive loaded statites require separate support or orbital staging.')
    thermal['local_thermal_path_qualified']=False
    stress=dict(assumed_chord_allowable_Pa=1.5e8,chord_area_m2=pi*(.350**2-.344**2),
        truss_depth_m=6,return_lever_m=32,
        return_moment_Nm=32*local['return_recoil_N'],
        two_chord_couple_stress_Pa=32*local['return_recoil_N']/(2*6*pi*(.350**2-.344**2)),
        reaction_foot_area_m2=pi*(.17**2-.16**2))
    impact=local['solar_impact_W']*active
    climate=dict(earth_reference_W_m2=L/(4*pi*AU**2),
        full_reference_residual_isotropic_flux_ratio=ideal['residual_W']/L,
        packed_residual_isotropic_flux_ratio_at_1AU=.75*rating*active/L,
        packed_solar_impact_Lsun=impact/L,full_loaded_impact_Lsun=loaded_full['solar_impact_W']*trains/L,
        electric_intercept_isotropic_screen_fraction=.1,full_fusion_intercept_screen_fraction=r3link['unique_fraction']+aux['unique_fraction'],
        cap_travel_existing_direct_shade_fraction_range=[.00068,.02628],
        pole_ecliptic_latitude_deg=degrees(asin(live['solar_axis'][2])),
        outward_core_half_angle_deg=degrees(acos(.99)),
        axis_to_ecliptic_plane_clearance_deg=degrees(asin(live['solar_axis'][2]))-cap_angle-degrees(acos(.99)),
        hypothesis='Far-field isotropic-equivalent residual at 1 AU; evaluator must integrate finite distance, emitting normals, shadows, spectra and Earth atmosphere. Main cone is a design envelope; mean cosine alone cannot bound the tails.')
    mirrors=read(ROOT/'design/engine/exhibit/exports/mission_trace.json')['series']
    cap={k:dict(force_N=mirrors[k+'_brake']['force_N'],readiness='CONDITIONAL',
        sun=mission(mirrors[k+'_brake']['force_N'],0,M),live=mission(mirrors[k+'_brake']['force_N'],0,inert))
        for k in ('fresh','aged')}
    swarm=dict(schema='caplan.swarm.v1',provenance=BASIS,design_orbit_AU=.65,
        service='Dedicated propulsion collectors only; do not divert the 100 kW v2 compute load twice.',
        wavelength_m=1e-6,transmit_aperture_m=10,rf_comparison_wavelength_m=.03,rf_comparison_diameter_m=1000,
        nominal_lift_link_m=.65*AU,station_link_min_m=.25*AU,station_link_max_m=1.05*AU,
        laser_null_radius_at_lift_m=1.22e-6*.65*AU/10,
        laser_null_radius_at_far_station_m=1.22e-6*1.05*AU/10,
        microwave_null_radius_at_far_station_m=1.22*.03*1.05*AU/1000,
        electric=r2link,full_fusion_lift=r3link,full_fusion_service=aux,packed_fraction=packed_fraction,
        packed_lift=power_link(r3link['unique_fraction']*packed_fraction,.5,.8,.9,.7),
        packed_service=power_link(aux['unique_fraction']*packed_fraction,.5,.8,.9,.5),
        lift_footprint_m2=1e17,layout=layout,project_v2_projected_m2=live['pv_projected_m2'],
        example_lane_radius_AU=[.60,.70],earth_corridor_half_width_deg=8,
        dispatch='Sample circular inclined lanes around 0.65 AU, mask Earth illumination and jet corridors, horizon-test solar target; weight unique nonoverlapping projected area per active beamer. Discount mutual shading, eclipses and duty. Solar north/south handover is a separate event.')
    # Design instead uses direct service from a phase-locked cluster. Area/phase requirements
    # are much larger than the independent 10 m apertures used to light the extended footprint.
    service_D=20000.; maxspot=1.22e-6*1.05*AU/service_D
    swarm.update(service_receiver_design='Direct 20 km filled-equivalent service pupil shared by 384 simultaneous receivers, each with a 40 m deck. Ten-metre individual optics serve the extended solar patch.',
        service_coherent_diameter_m=service_D,service_far_first_null_radius_m=maxspot,
        service_receiver_half_width_m=19.5,far_link_pointing_budget_rad=(19.5-maxspot)/(1.05*AU),
        service_hubs_full=ceil(trains/384),service_hubs_packed=ceil(active/384),service_receivers_per_hub=384,
        service_beam_capture=.9,service_pupil_note='90% link target includes spill. Airy encircled energy, finite aperture, pointing and obliquity need a link test.')
    from scipy.special import j0,j1
    # Guaranteed radius inscribed in the projected receiver; normal incidence benchmark.
    airy_x=pi*service_D*19.5/(1e-6*1.05*AU)
    swarm.update(service_airy_fraction_normal_incidence=1-j0(airy_x)**2-j1(airy_x)**2,
        service_hub_physical_pupil_m2=pi*(service_D/2)**2,
        full_simultaneous_service_pupil_m2=ceil(trains/384)*pi*(service_D/2)**2,
        service_hub_dc_W=384*service/(.9*.8),service_100kW_feeds_per_hub=ceil(384*service/(.9*.8*1e5)),
        ideal_uniform_fill_limit=1.,earth_mask_solid_angle_fraction=sin(radians(8)),
        half_sky_minus_half_earth_band_fraction=(1-sin(radians(8)))/2,
        local_v2_rail_W=live.get('collector_rail_W',1e5),
        service_pointing_basis='First-null geometric margin only. At oblique incidence the projected inradius falls; measure capture >=0.90 with pointing and phase errors.',
        full_pupil_over_065AU_sphere=ceil(trains/384)*pi*(service_D/2)**2/(4*pi*(.65*AU)**2))
    inc=radians(60)
    service_range=-STAND*cos(inc)+sqrt((.65*AU)**2-(STAND*sin(inc))**2)
    x90=brentq(lambda x:1-j0(x)**2-j1(x)**2-.90,5,8)
    swarm.update(service_max_incidence_deg=60,service_allowed_range_max_m=service_range,
        projected_receiver_inradius_at_limit_m=19.5*cos(inc),
        service_90pct_airy_radius_m=x90*1e-6*service_range/(pi*service_D),
        service_90pct_pointing_limit_rad=(19.5*cos(inc)-x90*1e-6*service_range/(pi*service_D))/service_range,
        service_visible_sending_cap_sphere_fraction=(1-(STAND+service_range*cos(inc))/(.65*AU))/2,
        active_duty_assumption=1.,gated_duty_clock_multiplier='1/sqrt(measured duty) at fixed on-thrust',
        sparse_reference='3,072 tracers in 48 planes in design/sim/live/README.md; a tracer carries a population weight, never a second point mass.')
    for link in (r2link,r3link,aux,swarm['packed_lift'],swarm['packed_service']):
        link['projected_v2_area_equivalents']=link['unique_aperture_m2']/live['pv_projected_m2']
    for customer in (r2link,r3link,swarm['packed_lift']):
        customer.update(collector_dc_rating_W=1e5,feeds_per_lift_beamer=64,
            lift_beamer_dc_rating_W=6.4e6,lift_beamer_count=ceil(customer['dc_W']/6.4e6),
            physical_emitting_pupil_m2=ceil(customer['dc_W']/6.4e6)*pi*5**2)
    swarm['full_active_pupils_plus_collection_sphere_fraction']=(
        r3link['unique_fraction']+aux['unique_fraction']+swarm['full_pupil_over_065AU_sphere']
        +r3link['physical_emitting_pupil_m2']/(4*pi*(.65*AU)**2))
    t.update(allowable_spreading_drop_K=150.,
        maximum_solid_fin_channel_pitch_m=2*sqrt(2*650*.00064*150/(.75*rating/hot_area)),
        solid_fin_heat_limit_W=hot_area*2*650*.00064*150/9.975**2,
        max_hot_to_cold_coupling_fraction=t['cold_headroom_W']/(.75*rating),
        local_cold_geometry='Receiver and hot lamina midplanes are coplanar. Edge view, warping, thermal plume and mutual illumination remain unqualified.')
    gas.update(packed_diffuse_capture_fraction=packing*pi*22**2/cell_area,
        separator_reference='Closed-charge interpretation (fully stripped H+ and He++). Real heavy ions can overlap; product recovery is a target.',
        local_plume_overlap_distance_m=64000e-3/tan(radians(.25)),
        maximum_loaded_mass_for_escape_kg=(sqrt(2*3*qhe*(.25*rating-.5*local['ash_kg_s']*vin**2))*cos(radians(.25))+qg*vin+light-local['ash_kg_s']*vin*.99)/(GM/STAND**2))
    # Published stellar triple-alpha fit, pure He. This optimistic full-volume
    # continuous thermal screen omits radiation pressure, cooling and He dilution.
    T9=1.
    eps_coeff=5.1e8*1e-4*exp(-4.4027/T9)/T9**3  # W/kg at rho = 1 g/cm3
    rho=1000*(rating/(chamber_vol*1000*eps_coeff))**(1/3)
    pgas=3*(rho/(4*MP))*1.380649e-23*T9*1e9
    inventory=rho*chamber_vol
    gas.update(thermal_screen_temperature_K=T9*1e9,thermal_screen_density_kg_m3=rho,
        thermal_helium_inventory_kg=inventory,thermal_residence_s=inventory/qhe,
        ideal_gas_pressure_Pa=pgas,magnetic_pressure_equivalent_T=sqrt(2*MU*pgas),
        minimum_loaded_mass_full_bore_kg=dry+inventory,
        thermal_bore_hover_margin_kg=gas['maximum_loaded_mass_for_escape_kg']-dry-inventory,
        reaction_rate_source='Schleicher et al. 2013 (doi:10.1051/0004-6361/201321949), triple-alpha rate. Homogeneous pure He at 1 GK; gas pressure only. A gamma-coupled plant and confinement remain unqualified.')
    for key,mass_per_charge,velocity in [('intake',2*MP,vin),('main',2*MP,fj),('hydrogen',MP,hj)]:
        f=fields[key]
        f['full_transverse_speed_gyroradius_at_throat_m']=mass_per_charge*velocity/(ELECTRON*f['vacuum_axis_field_T'][0])
    forcing.update(in_flight_return_kg_per_train=3*qhe*return_flight(local['return_local_m_s']))
    cold.update(polar_cap_half_angle_deg=degrees(acos(1-1e17/(2*pi*R**2))),
        incident_beam_flux_W_m2=r2link['received_W']/1e17,
        native_solar_flux_W_m2=L/(4*pi*R**2),if_one_percent_captured_useful_Myr=cold['sun']['clock_Myr']*sqrt(10))
    for m in (cold['sun'],ideal['sun'],full['mission'],polar['mission']):
        m['additional_natural_loss_fraction_at_current_rate']=(L/C**2+ref.WIND)*m['arrival_s']/M
    climate.update(earth_flux_equivalent_packed_residual_W_m2=climate['packed_residual_isotropic_flux_ratio_at_1AU']*climate['earth_reference_W_m2'],
        packed_received_lift_W_m2=swarm['packed_lift']['received_W']/1e17,
        full_received_lift_W_m2=r3link['received_W']/1e17,
        solar_thermal_relaxation_yr=ref.G*M**2/(R*L*YR),
        cloud_gentle_comparison_Myr=2*sqrt(D/2e-14)/MYR,
        neptune_closed_lobe_m_s2=(sqrt(1.5)-1)**2*GM/(30.1*AU)**2)
    forcing.update(circular_recovery_delta_v_m_s=sqrt(GM/STAND),
        predicted_vacuum_impact_after_full_shutdown='radial free fall; reserve must supply orbital insertion or replacement support',
        return_flight_ballistic_s=return_flight(local['return_local_m_s']))
    climate['packed_two_face_residual_earth_flux_range_W_m2']=irradiance_at_earth(.75*rating*active,cap_angle)
    climate['packed_lambertian_basis']='Equal heat on both radial faces, 24 by 48 equal-solid-angle patches, Earth at 1 AU and 65 solar latitude samples. Fusion residual only; unclipped line of sight.'
    provenance_by_section={
        'mirror':'design/engine/exhibit/exports/mission_trace.json, fresh_brake and aged_brake',
        'electric and helium_ideal':BASIS,
        'train and loaded cases':'Signed inlet, two local kinetic terms, stellar weight and escaping ash in analysis/ladder.py flow_balance; CAD mass and 20% design allowance.',
        'fuel':'Caplan rounded H/He split; NIST Handbook H I and He I/II ionization energies; adopted 1 TW requirement and CAD inner bore. Ground-state nuclei approximated by multiples of proton mass.',
        'field_arrays':'build123d ring bores and pancake dimensions; SI vacuum loop fields and momentum-flux balance.',
        'thermal_per_train':'STEP lamina and receiver volumes divided by drawing gauge; Stefan-Boltzmann exchange, assumed optical properties, conductivity and view factors.',
        'layout and control':'0.4 AU from Caplan; 5 degree half-angle and 65 percent packing are Run A assumptions. Native cell dimensions, radial ballistic H flight, two-body free fall.',
        'climate and environment':'BREAKTHROUGHS sections 2 and 3; live solar axis and planetary masses; research/novel/B_planets and C_oort case studies. Directional and isotropic sensitivities only.',
        'swarm':'0.65 AU project reference, dedicated 100 kW equivalent power feeds and hypothesized laser conversion chains; circular Airy pupil and finite projected receiver.',
        'structure':'Net annular chord density and dimensions from CAD, 32 m offset and two-chord force couple. All allowable stresses and service allowances are assumptions.'}
    return dict(provenance_by_section=provenance_by_section,schema='caplan.design.v1',unit_convention='SI; key suffixes give units. Ratios, cosines, efficiencies and counts are dimensionless.',
        provenance=dict(reference=BASIS,inputs='analysis/ladder.py and cad/hardware.py; design choices and milestones in DESIGN.md',
            mass=GEOM,solar_constants='IAU 2015 B3 and CODATA, project report convention M=GM/G',
            comparison='research/papers/caplan2019.pdf §§3.1–3.3; research/caplan_jet_error.md; Svoronos 2020 doi:10.1016/j.actaastro.2020.07.005'),
        constants=dict(L_sun_W=L,R_sun_m=R,GM_sun_m3_s2=GM,M_sun_kg=M,planet_mass_kg=planet_mass,AU_m=AU,c_m_s=C,year_s=YR),
        mirror=cap,electric=cold,helium_ideal=ideal,train=local,full_loaded_per_train=loaded_full,
        working_bank=dict(trains=ntrain,standoff_m=STAND,dry_kg=bom['cad_kg'],carried_allowance_fraction=.2,
            loaded_kg=loaded*ntrain,nuclear_W=rating*ntrain,external_N=ntrain*local['external_axial_N'],
            component_budget=bom['by_subsystem'],source_step_sha256=bom['source_step_sha256']),
        fuel=gas,field_arrays=fields,thermal_per_train=t,structure=stress,control=forcing,layout=layout,
        loaded_parallel_ceiling=full,packed_polar_case=polar,climate=climate),swarm

def simulation(d,s):
    axis=d['control']['outward_axis_ecliptic']
    travel=read(ROOT/'web/sim/data/parameters.json')['values']['mission_axis']
    base=dict(schema='caplan.sim.v1',length_unit='m',time_unit='s',velocity_unit='m/s',force_unit='N',
        coordinate_frame='J2000 ecliptic, heliocentric local states; displacement relative to unforced barycentre',
        planetary_screen_file='planetary_screen.json',case_policy='Mutually exclusive. All cases use ideal reversal; permission to thrust in a physical-admission mode is false.',
        active_flight_admitted=False,axis_convention='outward jet points along polar axis; Sun acceleration has opposite sign',
        profiles={},hardware=d['working_bank'],station=d['train'],standoff_m=STAND,
        control=d['control'],solar_constants=d['constants'],provenance='analysis/ladder.py, caplan_design.json, swarm_requirements.json; mirror from exhibit mission_trace.json',
        hardware_model='caplan_overall.glb',module_model='caplan_modules.glb',swarm_source='swarm_requirements.json')
    def add(name,m,source,qg,qh,v,w,beam,pole,description,mass_out=None):
        base['profiles'][name]=dict(mission=m,case_description=description,parameter_source=source,
            gross_lift_kg_s=qg,return_H_kg_s=qh,escaping_material_kg_s=qg-qh if mass_out is None else mass_out,
            primary_infinity_m_s=v,return_station_m_s=w,swarm_emitted_beam_W=beam,
            first_leg_sun_direction=[-x for x in axis] if pole else travel,
            second_leg_sun_direction=axis if pole else [-x for x in travel],
            axes_source='existing live travel target' if not pole else 'solar spin axis; antipodal braking',
            events=[dict(t_s=0,act='start',signed_force_N=m['thrust_N']),
                    dict(t_s=m['turn_s'],act='reverse',signed_force_N=-m['thrust_N']),
                    dict(t_s=m['arrival_s'],act='stop',signed_force_N=0)],
            displacement_axis='positive along first-leg Sun direction',duty=1.)
    for k in ('fresh','aged'):
        add('mirror_'+k,d['mirror'][k]['live'],'mirror.'+k,0,0,0,0,0,False,'Existing 34.25 degree optical case.')
    e=d['electric'];h=d['helium_ideal'];tr=d['train']
    add('electric_outflow',e['live'],'electric.live',e['gross_kg_s'],0,e['terminal_m_s'],0,s['electric']['laser_emitted_W'],True,'Report polar cold-gas case, includes 8 degree collimation.')
    add('helium_report',h['live'],'helium_ideal.live',h['gross_kg_s'],h['hydrogen_kg_s'],h['primary_m_s'],h['return_m_s'],
        s['full_fusion_lift']['laser_emitted_W'],True,'Massless station reference; beam for gross lift only. Jet energy comes from helium.')
    for key,link,service,td in [('loaded_parallel_ceiling','full_fusion_lift','full_fusion_service',d['full_loaded_per_train']),
                                ('packed_polar_case','packed_lift','packed_service',tr)]:
        c=d[key];add(key,c['mission'],key,c['gross_lift_kg_s'],c['returned_H_kg_s'],td['primary_infinity_m_s'],td['return_local_m_s'],
            s[link]['laser_emitted_W']+s[service]['laser_emitted_W'],True,
            'Loaded conditional projection. Radiator transport, fusion, control and climate admission open.',c['trains']*td['ash_kg_s'])
    return base

def produce():
    d,s=calculate()
    d['readiness']=read(BASE/'analysis/readiness.json')
    from planetary import screen
    planet_results=screen(d)
    save('planetary_screen.json',planet_results)
    d['planetary_screen']=planet_results
    sources=['design/research/BREAKTHROUGHS.md','design/research/BREAKTHROUGHS_SOURCES.md',
             'design/research/calcs/breakthroughs.py','research/papers/caplan2019.pdf',
             'design/engine/cap_v5/calcs/planet_screen.py','design/engine/caplan/analysis/planetary.py',
             'research/caplan_jet_error.md','research/RESEARCH.md','design/engine/exhibit/exports/mission_trace.json',
             'web/sim/data/parameters.json','design/engine/caplan/analysis/ladder.py',
             'design/engine/caplan/analysis/readiness.json','design/engine/caplan/cad/hardware.py',
             'design/engine/caplan/exports/assembly.json','design/engine/caplan/exports/mass_budget.json']
    d['source_sha256']={p:sha(historical_input(p)) for p in sources}
    save('caplan_design.json',d);save('swarm_requirements.json',s);save('sim_params.json',simulation(d,s))
if __name__=='__main__':produce()
