"""Adversarial sizing screens, analytic cross-checks and architecture trades."""
import math
import sys
sys.dont_write_bytecode=True
from interface import C, Q_, HERE, legacy_interface as interface
from physics import (AU, SIGMA, MATCH, CORE, BROAD, OFFSET, GUARDED, IDEAL, P,
                     area_product, energy, x_for, offset_energy)
from conversion import efficiency

def wired(load):
    c=P['alternatives']['local_cable']
    length=Q_(c['one_way_m'],'m')
    section=Q_(c['conductor_area_mm2'],'mm^2')
    amps=Q_(load,'W')/(Q_(c['line_to_line_V'],'V')*c['converter_eff'])
    r=2*length*Q_(c['hot_Al_resistivity_ohm_m'],'ohm*m')/section+Q_(c['terminal_contact_ohm_total'],'ohm')
    loss=(amps**2*r).to('W').magnitude
    metal=(2*section*length*Q_(c['Al_density_kg_m3'],'kg/m^3')).to('kg').magnitude
    return dict(load_W=load,load_side_line_current_A=amps.to('A').magnitude,
                cable_heat_W=loss,source_DC_W=load/c['converter_eff']+loss,conductor_kg=metal,
                harness_and_endpoint_allowance_kg=metal+2*c['one_way_m']*c['conductor_jacket_kg_m']+2*c['enclosure_kg_each'])

def review(data,receiver,geometry,route,parent,host):
    w=P['alternatives']['comparison_export_W']
    compare=[]
    for count in [1,2,3,4]:
        # End-to-start recursion pays for every converter and each illuminated receiver.
        target=w
        rec_mass=0.
        heads=0
        for _ in range(count):
            rd=area_product(interface()['wavelength_m'],AU/count)/interface()['aperture_m']
            rec=receiver('optical_space',target,rd)
            target=rec['incident_W']/(MATCH*interface()['dc_to_beam_efficiency'])
            heads+=math.ceil(target/interface()['dc_nameplate_W'])
            rec_mass+=rec['installed_tile_mass_kg']
        compare.append(dict(hops=count,source_DC_W=target,receiver_tiles_kg=rec_mass,total_active_heads=heads,
                            receiver_and_terminals_kg=rec_mass+heads*interface()['installed_mass_kg']))
    one_au_disk=area_product(interface()['wavelength_m'],AU)/interface()['aperture_m']
    idle_cases=[]
    for idle in [0.,.0005,.005,.05]:
        rec=receiver('optical_space',w,one_au_disk,idle_override=idle)
        idle_cases.append(dict(idle_W_m2=idle,source_DC_W=rec['incident_W']/(MATCH*interface()['dc_to_beam_efficiency']),
                               mean_flux_W_m2=rec['mean_flux_W_m2'],optical_conversion=rec['mean_conversion_efficiency'],
                               receiver_mass_kg=rec['installed_tile_mass_kg']))
    sunlight= (C.L_sun/(4*math.pi*Q_(data['collector']['radius_AU']*AU,'m')**2)).to('W/m^2').magnitude
    wired_case=wired(w)
    thermal={}
    for kind,ref in data['receivers_per_1MW_net'].items():
        eta,peak,idle,ext,sink,ev,limit,_=P['receivers']['kinds'][kind]
        worst_temp=((ref['envelope_peak_W_m2']+ext+idle)/(ev*SIGMA)+sink**4)**.25
        thermal[kind]=dict(open_circuit_full_flux_skin_K=worst_temp,
                           open_circuit_full_launch_intercept_skin_K=((ref['envelope_peak_W_m2']/MATCH+ext+idle)/(ev*SIGMA)+sink**4)**.25,
                           solar_leakage_or_added_heat_margin_at_open_circuit_W_m2=ev*SIGMA*(limit**4-sink**4)-ext-idle-ref['envelope_peak_W_m2'])
    radius=x_for(MATCH/CORE)/(1-OFFSET)
    jitter=[dict(offset_over_radius=u,capture=CORE*offset_energy(radius,u*radius)) for u in [0,.1,.2,.4,.7]]
    # Warm site hot ground in previously clear field of view, abs/ems 0.85.
    hot_ground=.25*.85*SIGMA*(700**4-250**4)
    rx=data['receivers_per_1MW_net']['rf_mercury']
    mercury_hot=(250**4+(hot_ground+30+rx['envelope_peak_W_m2']*(1-rx['mean_conversion_efficiency']*.96)+.05)/(.68*SIGMA))**.25
    col=data['collector']
    inner_outer={}
    for r in [.23,.30,.48,.68,.80,.94]:
        inner_outer[str(r)]={k:geometry(r,k,parent) for k in ('mercury','moon','earth','station_demo')}
    # Near-side selectable elements, regional generation and locally powered gateways.
    local={}
    for remote in data['links']:
        name=remote['destination']
        near=remote['geometry']['range_min_AU']
        geom=dict(remote['geometry'],design_range_AU=near)
        sh=route(name,remote['requested_net_load_W'],geom,host) if near>0 else None
        local[name]=dict(near_side_source_DC_W=sh['source_DC_W'] if sh else None,
                         near_side_optical_square_m=sh['optical_receiver']['projected_square_side_m'] if sh else None,
                         dc_at_local_rf_gateway_or_direct_load_W=remote.get('gateway',{}).get('dc_input_W',remote['requested_net_load_W']))
    cold=P['gateway']['protected_sink_K']
    terminal_skin=2*.88*.85*SIGMA*(310**4-cold**4)
    panel_area=interface()['waste_heat_W']/terminal_skin
    return dict(homogeneous_equal_length_1AU_relay_trade_for_1MW=compare,
                one_AU_one_MW_receiver_standby_sensitivity=idle_cases,
                passive_capture_face_only_at_0p1_kg_m2=0.1*math.pi*(one_au_disk/2)**2,
                orbit_envelopes_AU=inner_outer,destination_source_trade=local,low_flux_comparison=[
                dict(flux_W_m2=f,optical=efficiency('optical_space',f),rectenna=efficiency('rf_space',f),earth=efficiency('rf_earth',f))
                for f in [.001,.01,.1,1.,15.,300.,32000.]],
                one_MW_short_feeder=wired_case,local_PV_sunlit_area_m2=wired_case['source_DC_W']/(sunlight*P['alternatives']['direct_local_pv_to_user']),
                jitter=jitter,thermal_stress=thermal,mercury_hot_ground_added_W_m2=hot_ground,
                mercury_hot_ground_trial_peak_K=mercury_hot,
                earth_solar_absorptance_0p2_added_W_m2=.2*(C.L_sun/(4*math.pi*C.AU**2)).to('W/m^2').magnitude,
                terminal_protected_radiator_minimum_m2=panel_area,terminal_kg_per_launched_W=interface()['mass_per_launched_W_kg_W'],
                terminal_full_load_heat_W=interface()['waste_heat_W'],band_comparison={'equal_aperture_power_area_multiplier_S_over_IR':(data['modes']['rows'][0]['wavelength_m']/interface()['wavelength_m'])**2},
                checks=dict(
                    aperture_fraction=bool(abs(CORE*energy(radius*(1-OFFSET))-MATCH)<1e-12),
                    jitter_monotone=all(a['capture']>=b['capture'] for a,b in zip(jitter,jitter[1:])),
                    unit_terminal_energy_balance=math.isclose(interface()['dc_nameplate_W'],interface()['launched_W']+interface()['waste_heat_W']),
                    mass_sum=math.isclose(sum(row['count']*row['unit_kg'] for row in interface()['cad_parts']),interface()['installed_mass_kg']),
                    each_route_conserves_energy=all(abs(row['energy_residual_W'])<1e-10*row['source_DC_W'] for row in data['links']),
                    each_receiver_passes_nominal_hot_limit=all(r['equilibrium_hot_skin_K']<r['limit_skin_K'] for r in data['receivers_per_1MW_net'].values()),
                    hot_mercury_challenge_exceeds_limit=mercury_hot>rx['limit_skin_K'],
                    shaded_mercury_full_intercept_open_circuit_below_cap=thermal['rf_mercury']['open_circuit_full_launch_intercept_skin_K']<rx['limit_skin_K'],
                    earth_peak_all_intercept_screen=data['receivers_per_1MW_net']['rf_earth']['envelope_peak_W_m2']/MATCH<=P['network']['trial_surface_earth_peak_W_m2'],
                    coronal_full_shell_fails=data['rf_driver']['required_area_over_full_shell']>1,
                    solar_power_inputs_nonnegative=sunlight>0 and col['host_terminal_DC_for_sizing_W']>0))

def face_map():
    """Numerical receiver check on one displaced spot in its enclosing square."""
    import numpy as np
    from scipy.special import j1
    n=401
    z=(np.arange(n)+.5)*2/n-1
    x,y=np.meshgrid(z,z)
    scaled=np.hypot(x-OFFSET,y)*x_for(MATCH/CORE)/(1-OFFSET)
    pattern=(2*j1(scaled)/scaled)**2
    relative=pattern/pattern.mean()
    # Apply measured-frequency response sensitivity assuming independent local power extraction.
    sample=np.geomspace(1e-10,1e4,1200)
    cases=[]
    for kind,mean in [('optical_space',.29),('optical_space',15.),('rf_earth',.02)]:
        e=np.array([efficiency(kind,float(f)) for f in sample])
        irradiance=relative*mean
        eff_grid=np.interp(np.log(irradiance),np.log(sample),e)
        cases.append(dict(kind=kind,mean_W_m2=mean,
                          homogeneous_eff=efficiency(kind,mean),pixelwise_independent_eff=float(np.mean(irradiance*eff_grid)/mean)))
    return dict(samples_on_side=n,peak_over_square_mean=float(relative.max()),
                assumed_profile='single guarded core, halo ignored, 0.1 radius offset; independent tile loads',cases=cases)

def compute_block(receiver,host_dc,heads,orbit):
    """Matched-size, solar-tempered local receiver and short DC backbone."""
    from scipy.integrate import solve_ivp
    b=P['compute_block']
    t=interface()
    span=P['network']['compute_separation_AU']*AU
    min_side=area_product(t['wavelength_m'],span)/t['aperture_m']
    rx=receiver('optical_space',b['net_load_W'],min_side,external_override=b['environment_absorbed_W_m2'],
                setpoint_override=b['regulated_K'])
    side=rx['projected_square_side_m']
    current=b['net_load_W']/b['bus_V']
    rho=Q_(b['aluminum_hot_resistivity_ohm_m'],'ohm*m')
    dens=Q_(b['aluminum_density_kg_m3'],'kg/m^3')
    branch=Q_(b['branch_mm2'],'mm^2')
    main=Q_(b['main_mm2'],'mm^2')
    row_length=Q_(side,'m')
    trunk=Q_(b['main_one_way_m'],'m')
    wire_loss=(Q_(current,'A')**2*2*rho*(row_length/(side*branch)+trunk/main)).to('W').magnitude
    # A receiving-side numerical power map allocates the 48 V load among tiles.
    # Feed each row from its left edge and take power at the bottom of a vertical spine.
    import numpy as np
    from scipy.special import j1
    mesh=24
    coordinate=(np.arange(side*mesh)+.5)*2/(side*mesh)-1
    xx,yy=np.meshgrid(coordinate,coordinate)
    radius=np.hypot(xx-OFFSET, yy)*x_for(MATCH/CORE)/(1-OFFSET)*side/min_side
    profile=(2*j1(radius)/radius)**2
    flux=profile/profile.mean()*rx['mean_flux_W_m2']
    fgrid=np.geomspace(1e-10,1e4,800)
    egrid=[efficiency('optical_space',float(v)) for v in fgrid]
    power=flux*np.interp(np.log(flux),np.log(fgrid),egrid)
    weights=power.reshape(side,mesh,side,mesh).sum(axis=(1,3))
    currents=current*weights/weights.sum()
    row_segments=np.cumsum(currents[:,::-1],axis=1)[:,::-1]
    spine_segments=np.cumsum(currents.sum(axis=1)[::-1])[::-1]
    spine=Q_(70,'mm^2')
    row_I2=float(np.sum(row_segments**2))
    spine_I2=float(np.sum(spine_segments**2))
    mapped_loss=(Q_(2,'m')*rho*(Q_(row_I2,'A^2')/branch+Q_(spine_I2,'A^2')/spine)
                 +2*trunk*rho*Q_(current,'A')**2/main).to('W').magnitude
    spine_mass=(row_length*spine*dens).to('kg').magnitude
    branch_mass=(row_length*branch*dens).to('kg').magnitude
    trunk_mass=(trunk*main*dens).to('kg').magnitude
    rails=1+side
    parts=[
        ['row conductors','insulated Al',f'{side} m x {b["branch_mm2"]} mm²',2*side,branch_mass+.018*side],
        ['vertical spine conductor','insulated Al',f'{side} m x 70 mm²',2,spine_mass+.10*side],
        ['load leads','insulated Al',f'{trunk.magnitude} m x {b["main_mm2"]} mm²',2,trunk_mass+.06*trunk.magnitude],
        ['field perimeter and row tubes','CFRP',f'{side} m OD0.06 wall0.001',rails*2,side*math.pi*(.03**2-.029**2)*1600],
        ['grid node fitting','Ti alloy','0.06 x 0.06 x 0.03 hollow',rails**2,.035],
        ['rack feed disconnect','Cu ceramic Al','0.20 x 0.14 x 0.08',2,1.1]]
    def cool(_,y):
        # During loss of sunlight and received optical energy the louver closes at the setpoint.
        effective=.10+P['low_flux']['regulated_back_emit_view_min']
        return [-effective*SIGMA*(y[0]**4-120**4)/b['heat_capacity_J_m2_K']]
    gap=solve_ivp(cool,(0,b['warm_sun_gap_s']),[b['regulated_K']],rtol=1e-9,atol=1e-8)
    source=rx['incident_W']/(MATCH*t['dc_to_beam_efficiency'])
    available=rx['incident_W']*rx['mean_conversion_efficiency']*(1-P['link']['bus_eff'])
    sun=(C.L_sun/(4*math.pi*Q_(orbit*AU,'m')**2)).to('W/m^2').magnitude
    assert mapped_loss<available and wire_loss<available and rx['equilibrium_mean_skin_K']>=b['regulated_K']-.01
    return dict(net_user_W=b['net_load_W'],range_AU=span/AU,source_DC_W=source,
                launched_W=source*t['dc_to_beam_efficiency'],head_count=math.ceil(source/(host_dc/heads if heads else t['dc_nameplate_W'])),
                receiver=rx,solar_thermal_input_W=b['environment_absorbed_W_m2']*side**2,
                required_absorbed_fraction_of_local_normal_sun=b['environment_absorbed_W_m2']/sun,
                field_parts=parts,field_kg=sum(k*m for _,_,_,k,m in parts),tile_and_field_kg=rx['installed_tile_mass_kg']+sum(k*m for _,_,_,k,m in parts),
                bus_current_A=current,uniform_row_and_short_leads_loss_bound_without_spine_W=wire_loss,spatial_map_total_wire_loss_W=mapped_loss,
                peak_row_current_A=float(row_segments.max()),conditioning_loss_allocated_W=available,
                branch_current_A=current/side,blackout_end_K=float(gap.y[0,-1]),blackout_s=b['warm_sun_gap_s'],
                one_blackout_user_energy_J=b['net_load_W']*b['warm_sun_gap_s'],status='candidate separated local load; thermal absorption and end-to-end qualification required')
