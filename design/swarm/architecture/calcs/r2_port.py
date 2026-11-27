"""Issue the selected port separately from physically different historical alternatives."""
from r2_io import *

def port():
    v1=old('engine_interface')
    path=DESIGN/'engine/lift_em/out/engine_interface.json'
    consumer=read(path)
    topology='wired-local-load/no-stellar-transmitter'
    original=v1['installed_relay_field_capacity']
    former={k:original[k] for k in ('optical_incident_W','station_DC_W','coronal_RF_W')}
    request=[1e20,1e21]
    article_path=DESIGN/'engine/alfven_antenna/out/engine_interface.json'
    article=read(article_path) if article_path.exists() else {}
    results_path=article_path.with_name('results.json')
    antenna=read(results_path) if results_path.exists() else {}
    ack=article.get('port_id')=='ARCH-r2-wired-local-v1' and article.get('topology')==topology
    wave=2.1e23
    alfven=[]
    for eta in [0.,.1,.5,1.]:
        bus=wave/eta if eta else None
        incident=bus/.35 if bus else None
        alfven.append(dict(antenna_coupling=eta,antenna_bus_W=bus,incident_shaded_optical_W=incident,
           receiver_heat_W=(incident-bus) if bus else None,minimum_dedicated_solar_fraction=incident/(L*.16*.35) if bus else None,
           bus_over_historical_relay_capacity=bus/former['station_DC_W'] if bus else None,selected_available_W=0.))
    return dict(antenna_article=dict(consumer_port=article,firm_remote_W=0.,receiver_heat_W=article.get('incident_W_per_article_on',0)-article.get('station_DC_W_per_article_on',0),
                model_cases={k:{n:v.get(n) for n in ('eta_c_basal_bus','double_cap_optical_W','double_cap_bus_W','kg_per_basal_W_on')} for k,v in antenna.get('cases',{}).items()},
                status='R3a engineering sensitivity with an external shaded receiver. No installed transmitter.'),alfven_interface_v2=dict(requested_injected_wave_W=wave,source='design/v3_STATUS.md v2 and engine/alfven/out/results.json',firm_W=0,
          ports=alfven,assumptions='Optional shaded optical receiver 35% incident-to-DC; hypothetical 16% PV, 35% DC-to-optical with perfect path capture. No installed antenna, optical route, or thermal receiver. Zero coupling has no finite solution.',
          external_request_v1_status='Superseded. Earlier RF cases retained for the requested sensitivity.'),topology_id=topology,port_id='ARCH-r2-wired-local-v1',
        status='Current candidate has no stellar transmitter. No positive-power mission allocation.',
        ports={k:dict(firm_W=0.,instantaneous_ceiling_W=0.,duty_weighted_ceiling_W=0.,boundary=b)
               for k,b in [('optical','incident at distant station'),('RF','incident at corona'),('station_bus','DC at active station bus')]},
        R_RF=v1['R_RF'],S=v1['S'],targets_demand_only=[{k:v for k,v in row.items() if k!='mechanisms'}|
             {'mechanisms':{key:{k:v for k,v in mech.items() if k in ('required_target_W','finite_solution','steady_delivered_W','external_peak_delivered_W','external_reserve_DC_W','lift_over_L','lift_W','terminal_W','total_delivered_W','target_over_L','total_external_delivered_steady_W','total_external_delivered_if_peak_reserve_W','external_reserve_DC_W','central_column_shells_at_reference_flux')} for key,mech in row['mechanisms'].items()}}
             for row in v1['targets']], target_source='round1/engine_interface.json contains the complete demand and legacy-route columns; no finite selected element count for positive beam targets',
        capacity_if_dedicated={'station_DC_W':0.,'RF_W':0.,'direct_optical_target_W':0.},
        station_worker_comparison=v1['station_worker_comparison'],station=v1['station'],
        legacy_relay=dict(duty_weighted=former,instant_RF_upper_before_receiver_and_path_W=original['service_host_count']*10000*.35*.5*.8,
                         firm_W=0.,status='R1 counterfactual, field cannot be sustained'),
        redesigned_hardware={'r1_all_angle_optical_incident_W':v1['direct_steerable_comparison']['capacity_if_dedicated']['direct_optical_target_W'],
          'dedicated_RF_incident_W_at_1e_minus_6_capture':1e-6*L*.16*.5*.8,
          'dedicated_capture_fractions_for_demo':[v/(L*.16*.5*.8) for v in request],
          'status':'different BOMs, 16% then 50% then 80% unqualified RF screen, no installed hardware'},
        installed_relay_field_capacity=dict(optical_incident_W=0.,station_DC_W=0.,coronal_RF_W=0.,collector_count=0,service_host_count=0,sun_to_incident_RF=0.,sun_to_station_bus=0.),
        legacy_consumer_migration="Select legacy_relay explicitly to study v1. For the wired topology skip positive-flux inversions when available RF equals zero.",
        requested_RF_W=request,requested_band_Hz=consumer['recommended_test_band_Hz'],firm_induced_lift_kg_s=0.,
        legacy_200MHz_efficiency=[0,.1125,.53],acknowledgement=dict(required_revision='r2',required_topology_id=topology,
           reported_revision=consumer.get('ds10_revision'),reported_topology=consumer.get('topology_id'),
           acknowledged=ack or (consumer.get('ds10_revision')=='r2' and consumer.get('topology_id')==topology),
           antenna_port=article.get('port_id'),antenna_topology=article.get('topology'),antenna_acknowledged=ack,legacy_RF_consumer_acknowledged=consumer.get('ds10_revision')=='r2' and consumer.get('topology_id')==topology,
           parent_status_mentions_r1_relay='5.37e17' in (DESIGN/'v3_STATUS.md').read_text(),consumer_sha256=digest(path)))
if __name__=='__main__':
    put('engine_interface',port())
