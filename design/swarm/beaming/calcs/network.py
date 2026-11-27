"""Build the per-user service ledger. Aperture and material bounds apply at one contact."""
import hashlib
import json
import math
import sys
sys.dont_write_bytecode = True
import numpy as np
from review import review, face_map, compute_block
from scipy.optimize import brentq
from conversion import efficiency
from interface import HERE, Q_, legacy_interface as interface, load_params, save_json
from physics import AU, C_M_S, MATCH, P, SIGMA, area_product, trade, coronal
ROOT = HERE.parent

def read_json(path):
    return json.loads(path.read_text())

def rows_bom(rows):
    return [dict(name=name, material=material, dimensions_m=dims, count=n, unit_kg=m, total_kg=n*m)
            for name, material, dims, n, m in rows]

def receiver(kind, load, min_diameter, idle_override=None, external_override=None, setpoint_override=None):
    settings=P['receivers']
    eta, peak, idle, external, sink, emiss_view, limit, mount=settings['kinds'][kind]
    if idle_override is not None:
        idle=idle_override
    if external_override is not None:
        external=external_override
    bus=settings['bus_efficiency']
    mean_max=peak/settings['peak_over_face_mean']
    # Receiver is a contiguous square containing the specified capture disk.
    # Heat-limited area pays its own DC housekeeping before exporting power.
    side=math.ceil(max(min_diameter, math.sqrt(load/(mean_max*efficiency(kind,mean_max)*bus-idle))))
    area=side**2
    housekeeping=area*idle
    required_density=(load+housekeeping)/area
    mean=brentq(lambda f:f*efficiency(kind,f)*bus-required_density,0,mean_max*(1+1e-10),xtol=1e-14)
    eta=efficiency(kind,mean)
    eta_bus=eta*bus
    incident=mean*area
    heat=incident-load
    max_heat=mean*settings['peak_over_face_mean']*(1-eta_bus)+idle+external
    temp=(sink**4+max_heat/(emiss_view*SIGMA))**.25
    avg=(sink**4+(heat/area+external)/(emiss_view*SIGMA))**.25
    actual_view=emiss_view
    heat_to_hold_setpoint=0.
    if mount=='space':
        setpoint=setpoint_override or P['low_flux']['passive_opening_setpoint_K']
        needed=(heat/area+external)/(SIGMA*(setpoint**4-sink**4))
        front=P['low_flux']['fixed_front_emissivity_view_space']
        lowest_view=front+P['low_flux']['regulated_back_emit_view_min']
        actual_view=max(lowest_view,min(needed,emiss_view+front))
        heat_to_hold_setpoint=max(0.,(lowest_view*SIGMA*(setpoint**4-sink**4)-heat/area-external)*area)
        avg=(sink**4+(heat/area+external)/(actual_view*SIGMA))**.25
        hot_view=max(lowest_view,min(max_heat/(SIGMA*(setpoint**4-sink**4)),emiss_view+front))
        temp=(sink**4+max_heat/(hot_view*SIGMA))**.25
    parts=rows_bom(settings['common_parts']+settings['optical_parts' if kind=='optical_space' else 'rf_parts']+
                   settings['mounts'][mount])
    tile_mass=sum(row['total_kg'] for row in parts)
    assert math.isclose(incident*eta_bus-housekeeping,load,rel_tol=5e-9)
    assert math.isclose(heat,(1-eta)*incident+eta*(1-settings['bus_efficiency'])*incident+housekeeping)
    assert mean<=mean_max and temp<limit
    return dict(type=kind,required_output_W=load,incident_W=incident,housekeeping_W=housekeeping,
                conversion_heat_including_housekeeping_W=heat,mean_flux_W_m2=mean,mean_conversion_efficiency=eta,model_effective_emissivity_view=actual_view,
                thermal_hold_setpoint_K=setpoint_override or 270,incremental_thermal_W_to_hold_setpoint_if_required=heat_to_hold_setpoint,
                envelope_peak_W_m2=mean*settings['peak_over_face_mean'],projected_square_side_m=side,
                minimum_diffraction_disk_diameter_m=min_diameter, tile_count=area,face_area_m2=area,
                back_radiator_area_m2=area,environment_heat_W=area*external,
                equilibrium_mean_skin_K=avg,equilibrium_hot_skin_K=temp,limit_skin_K=limit,
                qualified_peak_W_m2=None, assumed_cap_W_m2=peak, unit_tile_mass_kg=tile_mass,
                installed_tile_mass_kg=area*tile_mass,area_limited_by='diffraction' if min_diameter>side-1 else 'flux',
                tile_parts=parts)

def gateway(dc,diameter):
    g=P['gateway']
    n=math.ceil(dc/g['pack_dc_in_W'])
    heat_pack=g['pack_dc_in_W']*(1-g['dc_to_rf'])
    flux=2*g['effective_emissivity_each_side']*SIGMA*(g['radiator_K']**4-g['protected_sink_K']**4)
    material,dimensions,area,mass=g['radiator_panel']
    panels=math.ceil(heat_pack/(area*flux*g['max_utilization']))
    rows=rows_bom(g['pack_parts']+[['radiator panel',material,dimensions,panels,mass]])
    panel=g['aperture_panel']
    tiles=math.ceil(math.pi*(diameter/2)**2/panel[2])
    assert panels*area*flux*g['max_utilization']>=heat_pack
    return dict(dc_input_W=dc,launched_rf_W=dc*g['dc_to_rf'],RF_conversion_heat_W=dc*(1-g['dc_to_rf']),
                pack_count=n,nameplate_dc_per_pack_W=g['pack_dc_in_W'],pack_parts=rows,
                aperture_diameter_m=diameter,aperture_panel_count_area_equivalent=tiles,
                aperture_panel_material=panel[0],aperture_panel_dimensions_m=panel[1],aperture_panel_unit_kg=panel[3],
                nominal_radiator_K=g['radiator_K'],radiator_planform_m2=n*panels*area,
                installed_pack_and_rf_aperture_kg=n*sum(x['total_kg'] for x in rows)+tiles*panel[3])

def geometry(r,target,parent):
    n=P['network']
    if target=='compute':
        d=n['compute_separation_AU']
        return dict(range_min_AU=d,range_max_AU=d,design_range_AU=d,solar_mask_visible_fraction=1.)
    if target=='station_demo':
        d=math.hypot(r,parent['engine']['radius_AU'])
        return dict(range_min_AU=d,range_max_AU=d,design_range_AU=d,solar_mask_visible_fraction=1.)
    other=n['mercury_AU'] if target=='mercury' else 1.
    # Circular coplanar heliocentric approximation. Moon shares Earth's guiding centre.
    angles=np.arange(14400)*(2*math.pi/14400)
    dx=other*np.cos(angles)-r
    dy=other*np.sin(angles)
    dist=np.hypot(dx,dy)
    t=np.clip(-r*dx/np.maximum(dist**2,1e-30),0,1)
    clear=np.hypot(r+t*dx,t*dy)>n['solar_clearance_AU']
    return dict(range_min_AU=abs(r-other),range_max_AU=r+other,design_range_AU=float(max(dist[clear])),
                solar_mask_visible_fraction=float(np.mean(clear)), phase_samples=len(angles))

def route(name,load,geom,host_input,host_heads=None):
    term=interface()
    g=P['gateway']
    geo=geom['design_range_AU']*AU
    opt_disk=area_product(term['wavelength_m'],geo)/term['aperture_m']
    chain={}
    rf_spill=rf_air=rf_heat=rf_rx_heat=0.
    need=load
    if name in g['hop']:
        diameter,dist,kind=g['hop'][name]
        path=P['network']['earth_atmospheric_transmission_trial'] if name=='earth' else 1.
        rf_disk=area_product(C_M_S/2.45e9,dist)/diameter
        rx=receiver(kind,load,rf_disk)
        launched=rx['incident_W']/(MATCH*path)
        need=launched/g['dc_to_rf']
        gw=gateway(need,diameter)
        rf_heat=gw['RF_conversion_heat_W']
        rf_air=launched*(1-path)
        rf_spill=launched*path*(1-MATCH)
        rf_rx_heat=rx['conversion_heat_including_housekeeping_W']
        chain=dict(final_hop_m=dist,surface_or_station_receiver=rx,gateway=gw,rf_atmosphere_W=rf_air,
                   rf_spill_W=rf_spill,geometric_horizon_upper_fraction_single_overhead_plane=
                   math.acos((2439700 if name=='mercury' else 1737400)/((2439700 if name=='mercury' else 1737400)+dist))/math.pi
                   if name in ('moon','mercury') else None)
    optical=receiver('optical_space',need,opt_disk)
    launched=optical['incident_W']/MATCH
    source=launched/term['dc_to_beam_efficiency']
    per_head=min(term['dc_nameplate_W'],host_input/host_heads) if host_heads else term['dc_nameplate_W']
    n=math.ceil(source/per_head)
    host_count=math.ceil(source/host_input)
    losses=dict(source_heat_W=source-launched,optical_spill_W=launched-optical['incident_W'],
                optical_rx_heat_W=optical['conversion_heat_including_housekeeping_W'],rf_conversion_heat_W=rf_heat,
                rf_path_absorbed_or_scattered_W=rf_air,rf_spill_W=rf_spill,final_rectenna_heat_W=rf_rx_heat)
    residual=source-sum(losses.values())-load
    assert abs(residual) < 1e-10*source
    assert source<=n*term['dc_nameplate_W'] and source<=host_count*host_input
    geom=dict(geom,one_way_light_time_s=geo/C_M_S)
    return dict(destination=name,geometry=geom,requested_net_load_W=load,service_basis='during favorable simultaneous contact; conditional',
                committed_firm_W=0,number_of_hops=1+int(bool(chain)),source_DC_W=source,source_launched_W=launched,
                simultaneous_independent_optical_links=n,active_collector_equivalents_rounded=host_count,
                equivalent_host_basis_dc_W=host_input,operating_DC_per_head_W=per_head,optical_receiver=optical,**chain,
                useful_DC_over_source_DC=load/source,losses=losses,energy_residual_W=residual,
                effective_storage_1h_outage_J=(Q_(load,'W')*Q_(1,'hour')).to('J').magnitude)

def legacy_main():
    peer_paths=sorted((ROOT/'architecture/out').glob('*.json'))
    peer_paths += [ROOT/s for s in ['collector/out/element.json','moon/out/moon.json','mercury/out/mercury.json']]
    snapshots={str(p.relative_to(ROOT)):p.read_bytes() for p in peer_paths if p.exists()}
    peers={k:json.loads(raw) for k,raw in snapshots.items()}
    col=peers.get('collector/out/element.json',{})
    parent=load_params(ROOT.parent/'params.yaml')
    engine=read_json(ROOT.parent/'v3/out/lift_compare.json')
    cfg=P['network']
    orbit=col.get('orbit_radius_AU',cfg['placeholder_collector_radius_AU'])
    host_dc=col.get('P_tx_input_W',cfg['placeholder_collector_terminal_input_W'])
    # A reported host may carry partially loaded heads. Beam budget must obey both ledgers.
    host_dc=min(host_dc,col.get('P_beamed_W',float('inf'))/interface()['dc_to_beam_efficiency'])
    if host_dc<=0:
        raise ValueError('COL exports no power; routes need a separate hypothetical source.')
    loads=dict(cfg['loads_W'])
    moon=peers.get('moon/out/moon.json',{})
    loads['moon']=moon.get('power_peak_dc_W',moon.get('power_peak_dc_target_W',loads['moon']))
    mercury=peers.get('mercury/out/mercury.json',{})
    plant=mercury.get('scenarios',{}).get('central',{}).get('summary',{}).get('plant',{})
    loads['mercury']=plant.get('peak_bus_W',loads['mercury'])
    geom={k:geometry(orbit,k,parent) for k in loads}
    routes=[route(k,v,geom[k],host_dc,col.get('transmitter_count')) for k,v in loads.items()]
    reference={kind:receiver(kind,1e6,0.) for kind in P['receivers']['kinds']}
    arch=peers.get('architecture/out/engine_interface.json',{})
    rf=coronal(parent,engine)
    rf['architecture_scenarios']=arch.get('R_RF',[])
    rf['sunlight_to_column_via_optical_gateway_trial']=(host_dc/col['P_sun_intercepted_W']*rf['optical_gateway_txDC_to_column_before_parasitics']
                                                  if 'P_sun_intercepted_W' in col else None)
    stations={str(p):receiver('rf_space',p,0.) for p in [1e18,1e20,1.4e25]}
    # Lower bound for normal-incidence aperture at a cap support site on rim/pole.
    cap_r=parent['statite']['radius_AU']
    cap_bounds=[math.sqrt(orbit**2+cap_r**2-2*orbit*cap_r*math.sin(math.radians(lat)))
                for lat in (75,0,-75)]
    data=dict(status='engineering feasibility screen; net loads and simultaneous contact are scenarios; baseline firm external delivery zero',
              provenance={k:dict(sha256=hashlib.sha256(snapshots[k]).hexdigest(),
                            revision=v.get('revision',v.get('status','see source'))) for k,v in peers.items()},
              collector=dict(radius_AU=orbit,installed_heads=col.get('transmitter_count'),host_terminal_DC_for_sizing_W=host_dc,
                             reported_P_electric_W=col.get('P_electric_W'),reported_P_beamed_W=col.get('P_beamed_W'),
                             reported_tx_DC_W=col.get('P_tx_input_W'),reconciled_beam_W=host_dc*interface()['dc_to_beam_efficiency'],
                             intercepted_solar_W=col.get('P_sun_intercepted_W')),
              modes=trade(),receivers_per_1MW_net=reference,links=routes,conditional_station_rectennas=stations,
              cap=dict(radius_AU=cap_r,rim_near_pole_rim_far_AU=cap_bounds,baseline_propulsion_feed_W=0,
                       service='passive photon thrust; a local maintenance node may use compute-type service'),
              rf_driver=rf)
    architecture=peers.get('architecture/out/architecture.json',{})
    belt={}
    for name,key in dict(station_demo='engine',mercury='Mercury',moon='Moon',earth='Earth',compute='compute').items():
        survey=architecture.get('routes',{}).get(key)
        if not survey or 'max_distance_AU' not in survey:
            continue
        route_at_edge=route(name,loads[name],{'design_range_AU':survey['max_distance_AU']},host_dc,col.get('transmitter_count'))
        belt[name]=dict(**survey,source_DC_W=route_at_edge['source_DC_W'],
                        optical_square_m=route_at_edge['optical_receiver']['projected_square_side_m'],
                        min_collector_count=route_at_edge['active_collector_equivalents_rounded'],
                        optical_links=route_at_edge['simultaneous_independent_optical_links'])
    data['architecture_belt_contacts']=belt
    data['architecture_belt_basis']='ARCH sampled maximum range and cap line-of-sight probability. Upper-end contact sizing, without a duty-cycle credit.'
    station=arch.get('station_worker_comparison',{})
    if station and station.get('reference_peak_incident_W') and station.get('face_to_bus_efficiency'):
        useful=station['reference_peak_incident_W']*station['face_to_bus_efficiency']
        trial=receiver('optical_space',useful,0.)
        data['station_peer_comparison']=dict(engine_peak_incident_W=station['reference_peak_incident_W'],
            peer_design_peak_flux_W_m2=station.get('peak_incident_flux_W_m2'),peer_face_to_bus=station['face_to_bus_efficiency'],
            peer_face_m2=station.get('reference_area_m2'),implied_bus_W=useful,
            beam_optical_face_for_same_bus=trial,scope='parallel alternative at E3 bus power; flux-limited lower bound without long-span distribution')
    data['design_review']=review(data,receiver,geometry,route,parent,host_dc)
    data['design_review']['receiver_spatial_check']=face_map()
    data['local_compute_block']=compute_block(receiver,host_dc,col.get('transmitter_count'),orbit)
    assert data['design_review']['receiver_spatial_check']['peak_over_square_mean']<P['receivers']['peak_over_face_mean']
    assert all(data['design_review']['checks'].values())
    temp=HERE/'out/beaming.json.part'
    save_json(temp,data)
    temp.replace(HERE/'out/beaming.json')

def main():
    from service_r2 import main as current
    return current()

if __name__=='__main__':
    main()
