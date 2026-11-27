"""Refresh human-readable engineering and CAD tables from the published numerical ledger."""
import json
import sys
from pathlib import Path
sys.dont_write_bytecode=True
from diagram import draw_network
from interface import HERE, legacy_interface as interface, load_params

def table(headers,rows):
    return '\n'.join(['| '+' | '.join(map(str,row))+' |' for row in [headers,['---']*len(headers),*rows]])

def add(path,generated):
    marker='<!-- BEGIN CALCULATED TABLES -->'
    prose=path.read_text().split(marker)[0].rstrip()
    path.write_text(prose+'\n\n'+marker+'\n\n'+generated.strip()+'\n')

def section(title, headers, rows):
    return '### '+title+'\n\n'+table(headers,rows)

def fmt(v):
    return f'{v:.4g}'

def inventory(title,rows):
    return section(title,['Part','Material','Envelope or stock (m)','Count','kg each','kg subtotal'],
                   [(a,b,c,n,fmt(m),fmt(n*m)) for a,b,c,n,m in rows])

def legacy_main():
    p=load_params(HERE/'params.yaml')
    d=json.loads((HERE/'out/beaming.json').read_text())
    tx=interface()
    text=['## Calculated trade and service tables']
    c=d['collector']
    text.append(f"The current COL case has a {c['radius_AU']:.3g} AU orbit, {c['installed_heads']} installed heads, "
                f"{c['host_terminal_DC_for_sizing_W']/1e6:.4g} MW available at the terminals and "
                f"{c['reconciled_beam_W']/1e6:.4g} MW launched per element. The net-load cases use the current seed "
                "peak buses at Mercury and the Moon, and assumed 1 MW blocks at the other endpoints. "
                "Terminal counts allow equal host-head loading. Hashes in the JSON identify the exact peer inputs.")
    local=d['local_compute_block']
    lr=local['receiver']
    text.append("### Reference local service block for a separated compute user")
    text.append(f"A single independent head uses {local['source_DC_W']/1000:.2f} kW DC and launches "
                f"{local['launched_W']/1000:.3f} kW across 0.0001 AU (about 14,960 km). A "
                f"{lr['projected_square_side_m']} × {lr['projected_square_side_m']} m face intercepts {lr['incident_W']/1000:.3f} kW and exports 1.000 kW DC. "
                f"The tile and local field hardware weigh {local['tile_and_field_kg']:,.1f} kg. "
                f"The 48 V backbone draws {local['bus_current_A']:.2f} A with {local['spatial_map_total_wire_loss_W']:.2f} W of conductor loss in the resolved field map "
                f"within {local['conditioning_loss_allocated_W']:.2f} W of total conditioning loss. This example requires an independently supplied "
                f"{local['solar_thermal_input_W']/1000:.3f} kW of absorbed environmental heat on the backing to stabilize the face at 300 K "
                f"({local['required_absorbed_fraction_of_local_normal_sun']:.2%} of local normal solar irradiance). The receiver thermal boundary assumes "
                "that controlled sunlight or suitable external heat is actually available. It is excluded from the optical DC efficiency. "
                f"Starting at 300 K and losing both heat sources for 30 minutes with the louver promptly closed gives {local['blackout_end_K']:.1f} K "
                "for the trial 2,800 J m⁻² K⁻¹ heat capacity. Bridging the user needs at least 1.8 MJ. "
                "The receiver needs a measured part-load IV curve, spectral heat input, surge limits and actual contact availability. "
                "A generator located on the rack remains preferable for a steady sunlit load.")
    modes=d['modes']['rows']
    text.append(section('Projected diameter product required for 85% vacuum capture',
                        ['Band','0.01 AU (m²)','0.1 AU (m²)','1 AU (m²)','1.5 AU (m²)','DC→beam / intercepted→DC','Conditioned DC / source DC at trial efficiencies'],
                        [(m['mode'],*[fmt(m['aperture_product'][i]['guarded_m2']) for i in [0,2,5,6]],
                          f"{m['dc_to_launched']:.0%} / {m['aperture_intercept_to_dc']:.0%}",f"{m['conditioned_dc_over_tx_dc']:.2%}") for m in modes]))
    text.append("Band labels S, C, Ka and W refer to 2.45, 5.8, 35 and 94 GHz. IR comparison is 1.000 µm, green is 0.500 µm and selected IR is 1.064 µm. The product has units of square metres. For two equal circular apertures take its square root to get each diameter. "
                "For the selected 5 m pupil at 1 AU, the guarded receiving diameter is 169.7 km. The right column includes 85% capture and 96% conditioning. It uses the trial efficiencies before flux and housekeeping corrections. The service ledger below includes those corrections.")
    routes=d['links']
    draw_network(d,HERE/'out/network.png')
    text.append(section('From a representative collector to each destination during contact',
                 ['Destination','Min–max heliocentric chord (AU)','Sized chord (AU)','User MW','Source MW DC','Active optical links','Active hosts','Optical receiver side (km)','Net DC/DC'],
                 [(r['destination'],f"{r['geometry']['range_min_AU']:.4g}–{r['geometry']['range_max_AU']:.4g}",fmt(r['geometry']['design_range_AU']),
                   fmt(r['requested_net_load_W']/1e6),fmt(r['source_DC_W']/1e6),f"{r['simultaneous_independent_optical_links']:,}",
                   f"{r['active_collector_equivalents_rounded']:,}",fmt(r['optical_receiver']['projected_square_side_m']/1000),
                   f"{100*r['useful_DC_over_source_DC']:.4g}%") for r in routes]))
    text.append(section('Last-hop hardware for the same contacts',
                ['User','RF hop (km)','Gateway DC (MW)','RF launched (MW)','250 kW packs','RF face at load (km side)','RF face mean (W/m²)','Gateway pack + RF aperture (t)'],
                [(r['destination'],fmt(r['final_hop_m']/1000),fmt(r['gateway']['dc_input_W']/1e6),fmt(r['gateway']['launched_rf_W']/1e6),
                  r['gateway']['pack_count'],fmt(r['surface_or_station_receiver']['projected_square_side_m']/1000),
                  fmt(r['surface_or_station_receiver']['mean_flux_W_m2']),fmt(r['gateway']['installed_pack_and_rf_aperture_kg']/1000)) for r in routes if 'gateway' in r]))
    if d['architecture_belt_contacts']:
        text.append(section('ARCH sampled inclined-belt contacts',
                    ['Destination','Clear with cap','Max sampled chord (AU)','Source at that range (MW DC)','Optical face side (km)'],
                    [(k,f"{v['with_cap_clear']:.2%}",fmt(v['max_distance_AU']),fmt(v['source_DC_W']/1e6),fmt(v['optical_square_m']/1000))
                     for k,v in d['architecture_belt_contacts'].items()]))
    review=d['design_review']
    text.append(section('Source-location trade at the same user output',
                ['Destination','Closest-ring contact source (MW DC)','Farthest screened ring contact (MW DC)','DC required if generated at last gateway or user (MW)'],
                [(r['destination'],fmt(review['destination_source_trade'][r['destination']]['near_side_source_DC_W']/1e6),fmt(r['source_DC_W']/1e6),
                  fmt(review['destination_source_trade'][r['destination']]['dc_at_local_rf_gateway_or_direct_load_W']/1e6)) for r in routes]))
    text.append(section('Reference receiver fields for 1 MW net during contact',
                 ['Receiver type','Area = rear skin (m²)','Incident / idle (MW)','Mean / peak (W/m²)','η at mean','Mean / peak skin (K)','Tile kg/m²','Installed tonnes'],
                 [(k,f"{r['face_area_m2']:,}",f"{r['incident_W']/1e6:.3g} / {r['housekeeping_W']/1e6:.3g}",
                   f"{r['mean_flux_W_m2']:.3g} / {r['envelope_peak_W_m2']:.3g}",f"{r['mean_conversion_efficiency']:.2%}",
                   f"{r['equilibrium_mean_skin_K']:.1f} / {r['equilibrium_hot_skin_K']:.1f}",fmt(r['unit_tile_mass_kg']),fmt(r['installed_tile_mass_kg']/1000))
                   for k,r in d['receivers_per_1MW_net'].items()]))
    text.append("These reference fields use the flux constraint only. The route tables impose diffraction as well. Mercury and lunar mounted masses include locally cast anchor blocks; Earth masses include civil ballast. The optical and RF faces must each meet their own heat rejection limits. The one-metre tile census excludes kilometre-scale supports and export cables.")
    text.append(section('Equal segments spanning 1 AU to deliver 1 MW',
                ['Optical hops','Source DC (GW)','Receiver material (Mt)','All active heads','Receiver + terminal material (Mt)'],
                [(v['hops'],fmt(v['source_DC_W']/1e9),fmt(v['receiver_tiles_kg']/1e9),f"{v['total_active_heads']:,}",fmt(v['receiver_and_terminals_kg']/1e9))
                 for v in review['homogeneous_equal_length_1AU_relay_trade_for_1MW']]))
    text.append("One hop minimizes source power in this trade. Two reduce priced material; at three and four, serial conversion and the flux required at upstream repeaters dominate. Even with zero receiver idle draw a 1 AU optical hop takes 188 MW DC for 1 MW output in the assumed low-light device model. At 0.0005, 0.005 and 0.05 W/m² idle draw the costs rise to 0.776, 3.80 and 27.8 GW. A purely passive 0.10 kg/m² intercepting disk would still weigh 2.26 billion kg before support, delivery to converters or rejection of stray solar energy. At the reference compute load, a 100 m two-wire feeder takes 1.040 MW, with 19.6 kW in conductors and contacts, 20.4 kW converter heat, and 319 kg of harness and endpoint allowance. An attached user can eliminate the wireless conversion stages. Load distance, isolation and thermal management determine where a cable is practical.")
    station=d.get('station_peer_comparison')
    if station:
        a=station['beam_optical_face_for_same_bus']
        text.append("### Dedicated station interface from the engine worker")
        text.append(f"The newer E3 reference enters {station['engine_peak_incident_W']:.3g} W of optical radiation at the station and "
                    f"assumes {station['peer_face_to_bus']:.0%} face-to-bus conversion. Its published normal face area is "
                    f"{station['peer_face_m2']:.3g} m² with a {station['peer_design_peak_flux_W_m2']:,.0f} W/m² flux allowance. "
                    f"To supply the same {station['implied_bus_W']:.3g} W bus using BEAM's 15 W/m² mean qualification target "
                    f"would require {a['face_area_m2']:.3g} m² and {a['incident_W']:.3g} W intercepted. The difference in flux and conversion "
                    "assumptions prevents exchanging receiver hardware between these two estimates. Both are engineering-scale screens. "
                    "[E3 comparison in the live engine interface](../../architecture/out/engine_interface.json)")
    rf=d['rf_driver']
    text.append(section('200 MHz column sensitivity, axial vacuum path to the 1.1-solar-radius shell',
                 ['Source radius (AU)','Path (AU)','Solar kW/m²','Shield K','Required filled diameter (km), 2 Mm column','20 Mm column','200 Mm column'],
                 [(v['source_radius_AU'],fmt(v['axial_path_AU']),fmt(v['incident_sun_W_m2']/1000),fmt(v['shield_equilibrium_K']),
                   *[fmt(z['guarded_tx_m']/1000) for z in v['apertures']]) for v in rf['rows']]))
    text.append(f"For the current COL case the optical-fed VHF upper-end trial gives {rf['sunlight_to_column_via_optical_gateway_trial']:.3%} incident RF per intercepted solar watt before gateway idle power, temperature derating and contact losses. The native-VHF trial gives 10% and requires a different spacecraft. The zero/central/high lift-work factors apply only after RF arrives at the column.")
    add(HERE/'notes/design.md','\n\n'.join(text))
    parts=p['receivers']
    cad=[inventory('One optical transmitting terminal',p['terminal']['parts']),f"Terminal assembly subtotal **{tx['installed_mass_kg']:.0f} kg**. Cold plate, local fluid and lines are included.",
         inventory('One square metre of receiver, common parts',parts['common_parts']),
         inventory('Optical face additions per tile',parts['optical_parts']),
         inventory('RF face additions per tile',parts['rf_parts'])]
    for k,v in parts['mounts'].items():
        cad.append(inventory('Mount additions per '+k+' tile',v))
    cad.append(inventory('Local 1 kW receiver field backbone, added to the 289 optical tiles',local['field_parts']))
    gw=routes[-1]['gateway']
    cad.append(inventory('One gateway pack including its radiator inventory',
        [(v['name'],v['material'],v['dimensions_m'],v['count'],v['unit_kg']) for v in gw['pack_parts']]))
    cad.append("RF aperture panel allowance per square metre is 3.5 kg of mesh and CFRP frame within 1 × 1 × 0.08 m. The area-equivalent edge panels require panelization at detailed design. The pack is 1,048 kg including radiator panels. The optical receiver field and the RF aperture are priced separately.")
    cad.append(section('Instance counts for each independent reference contact',
        ['Site','Source heads active','Optical tiles','RF tiles at user','Gateway packs','RF aperture panels','Receiver + gateway mass (kg)'],
        [(r['destination'],f"{r['simultaneous_independent_optical_links']:,}",f"{r['optical_receiver']['tile_count']:,}",
         f"{r.get('surface_or_station_receiver',{}).get('tile_count',0):,}",r.get('gateway',{}).get('pack_count',0),
         f"{r.get('gateway',{}).get('aperture_panel_count_area_equivalent',0):,}",
         fmt(r['optical_receiver']['installed_tile_mass_kg']+r.get('surface_or_station_receiver',{}).get('installed_tile_mass_kg',0)+r.get('gateway',{}).get('installed_pack_and_rf_aperture_kg',0))) for r in routes]))
    add(HERE/'notes/cad_spec.md','\n\n'.join(cad))

def main():
    from reports_r2 import main as current
    return current()

if __name__=='__main__':
    main()
