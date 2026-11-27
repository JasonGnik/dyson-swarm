"""Extend the documented design with reproducible flight, CAD, route and fault tables."""
from r2_publish import *
def tbl(cols,rows):
    return '\n|'+'|'.join(cols)+'|\n|'+'|'.join('---' for _ in cols)+'|\n'+''.join('|'+'|'.join(str(c) for c in r)+'|\n' for r in rows)+'\n'
def fig(x,d=2):return '—' if x is None else f'{x:,.{d}f}'
def dynamic(name,title,body):
    p=ROOT/'notes'/name
    tag='\n<!-- r2 calculated tables -->\n'
    previous=p.read_text()
    r3_tail=''
    if name=='iterations.md' and '<!-- COL industrial R3 -->' in previous:
        previous,r3=previous.split('<!-- COL industrial R3 -->',1)
        r3_tail='\n<!-- COL industrial R3 -->'+r3
    base=previous.split(tag)[0].rstrip()
    p.write_text(base+'\n'+tag+'\n## '+title+'\n\n'+body.strip()+'\n'+r3_tail)
def route(peers,s):
    L=peers['LOG']
    annual=s['annual']
    # LOG publishes full-F9 conditional debit including acceptance. Take the actual number from that boundary.
    lg=L['near_Earth_dawn_dusk_peer']['annual']
    extra=lg[0]['all_input_plus_full_F9_GWh']-lg[0]['all_input_GWh']
    cases={}
    for label in ['one_extra_dedicated_launch','every_visit_separate_dedicated_flight']:
        count=1;series=[];cross=None
        for i,y in enumerate(annual):
            if label.startswith('every') and (y['repair_visit'] or (i>0 and i%2==0)):count+=1
            spent=y['input_GWh']+count*extra
            prev=annual[i-1]['load_GWh'] if i else 0
            if cross is None and y['load_GWh']>=spent:
                cross=.4+i+(spent-prev)/(y['load_GWh']-prev)
            series.append(dict(year=i+1,all_input_GWh=spent,load_GWh=y['load_GWh'],net_GWh=y['load_GWh']-spent,
              EROI=y['load_GWh']/spent,positive_year_from_build=cross,whole_flights_added=count))
        cases[label]=[series[i-1] for i in [5,10,20,25]]
    d={'shared_allocation':s['years'],'LOG_additional_full_accepted_launch_GWh':extra,'launch_sensitivity':cases,
      'full_launch_equivalents_affordable_above_shared_at_20y':annual[19]['net_GWh']/extra,'LOG_conditional_dated_Earth_to_inner_lane':{
      yr:{k:x[k] for k in ['origin','year','stacks','useful_load_kW','lifetime_useful_GWh','expected_total_input_GWh','net_useful_less_input_GWh','first_positive_years_from_dispatch','accepted_flight_kg','delivered_by_model']} for yr,x in L['inner_lane'].items() if yr in ['5','10','20']},
      'MERC_seed_and_support':peers['MERC']['full_campaign_surface_energy'],'matched_arch_LOG_20yr_record':lg[19],
      'actual_receipts_kg':L['firm_receipts_kg'],'dated_firm_commissioning_year':None,
      'datums':'20-year COL ledger uses its own dispatch & visit availability. LOG/ARCH projection uses seasonal dispatch. Dated Earth -> inner lane is a different host and two-unit campaign.'}
    put('route_ledger',d);return d
def generate(peers):
    e=read(OUT/'element.json');b=e['operating_point'];h=read(OUT/'hosts.json');p=read(OUT/'assembly_details.json');w=read(OUT/'wireless_host.json')
    x=read(OUT/'verification.json');sel=read(OUT/'selection.json');s=sel['selected'];f=read(OUT/'belt_fields.json');c=read(OUT/'conversion_trade.json')
    orbit=read(OUT/'orbit_trade.json');ind=read(ROOT/'round2/out/industrial_generator.json') if (ROOT/'round2/out/industrial_generator.json').exists() else read(OUT/'industrial_generator.json');ledger=route(peers,s);tc=peers['traffic']
    summary=tbl(['Flight boundary','Quantity'],[
        ['Generator wet / including growth',f"{e['mass_kg']:.2f} / {e['wet_with_growth_kg']:.2f} kg"],
        ['Blanket / whole generator',f"{e['blanket_areal_density_kg_m2']:.3f} / {e['areal_density_kg_m2']:.3f} kg/m²"],
        ['Physical area / intercepted / gross / available bus',f"625 m² / {b['PV_direct_incident_W']/1000:.1f} / {b['max_MPP_gross_W']/1000:.1f} / {b['max_MPP_bus_W']/1000:.1f} kW"],
        ['Actual cell / source bus / compute rails',f"{b['dispatched_gross_W']/1000:.2f} / {b['bus_W']/1000:.2f} / {b['rail_W']/1000:.2f} kW"],
        ['Generator gross W/kg / whole installed load W/kg',f"{e['specific_power_W_kg']:.2f} / {1e5/h['installed_including_generator_kg']:.2f}"],
        ['Host / whole wet / grown whole',f"{h['host_increment_kg']:.2f} / {h['installed_including_generator_kg']:.2f} / {h['installed_with_growth_kg']:.2f} kg"],
        ['Launch racks / grown dispatch mass',f"{p['packaging_kg']:.2f} / {p['design_gross_kg']:.2f} kg"],
        ['PV loaded / open, compute plate / junction, endpoint case',f"{b['PV_K']:.1f} / {b['open_K']:.1f}, {b['plate_K']:.1f} / {b['junction_K']:.1f}, {b['endpoint_fin_K']:.1f} K"],
        ['Industrial silicon bus at 0.65 AU',f"{ind['P_wired_bus_W']/1000:.1f} kW at {ind['operating_point']['cant_deg']:.1f}° control cant"],
        ['SRC-to-rail electrical / PV / radiator residuals',f"{x['DC_residual_W']:.2g} / {b['panel_residual_W']:.2g} / {b['rack_residual_W']:.2g} W"]])
    summary+='The SYS trial target allowed 938 kg *including* growth. The flight inventory alone passes 938 kg. Including reserve exceeds it by '+fig(e['wet_with_growth_kg']-938,1)+' kg. The 322 kW source target also exceeds the near-Earth pilot output. The named load sets the chosen operating point.\n'
    summary+=tbl(['Subsystem','Flight kg','kg/m²'],[[k,fig(v),fig(v/625,3)] for k,v in e['mass_by_subsystem_kg'].items()])
    summary+='### Rank at a common 100 kW customer\n\nRows show the best ranked exchange policy for each route/technology. Commissioned kW in the import denominator is conditional clear-sun nameplate. The last column gives the arithmetic kW/yr ceiling if 10 t of imports are externally supplied each year and all 20-year service costs are booked. Zero commissioned kW/yr is the current result for every row.\n'
    seen=set();rr=[]
    for row in sel['ranked']:
        key=(row['option'],row['r_AU'],row['tech'])
        if key in seen:continue
        seen.add(key);k=row['years'][2];rr.append([row['option'],row['tech'],row['r_AU'],fig(k['load_GWh']),fig(k['input_GWh']),fig(k['net_GWh']),fig(k['first_positive_yr_from_build']),fig(row['imported_kg_per_commissioned_kW']),fig(row['imports_limited_kW_yr_with_full_20yr_service_booked']['10'],1)])
    summary+=tbl(['Route','Cell','AU','Delivered GWh','Accepted input GWh','Net GWh','First positive from build, yr','Import kg/kW','Conditional kW/yr'],rr)
    summary+=tbl(['Service years','Delivered GWh','All shared-route inputs GWh','Net GWh','EROI','Net with one additional dedicated launch GWh','Net if visits require separate flights GWh'],[[a['year'],fig(a['load_GWh']),fig(a['input_GWh']),fig(a['net_GWh']),fig(a['EROI']),fig(o['net_GWh']),fig(wc['net_GWh'])] for a,o,wc in zip(s['years'],*ledger['launch_sensitivity'].values())])
    extra=ledger['launch_sensitivity']['one_extra_dedicated_launch'][2]
    ln=ledger['LOG_conditional_dated_Earth_to_inner_lane']['20']
    summary+=f"The dedicated-launch stress adds {ledger['LOG_additional_full_accepted_launch_GWh']:.3f} GWh to the full shared-route ledger. It pays back {extra['positive_year_from_build']:.2f} years from build. Beyond {ledger['full_launch_equivalents_affordable_above_shared_at_20y']:.2f} extra full-launch equivalents the twenty-year return changes sign. LOG's independent two-stack Earth-built {ln['year']} inner-lane case supplies {ln['lifetime_useful_GWh']:.2f} GWh against {ln['expected_total_input_GWh']:.2f} GWh at a different two-host boundary. Accepted flight freight is {ln['accepted_flight_kg']:.0f} kg. Mercury-surface origin and Earth origin must retain separate dates, costs and induction energy. [Launch and seed sensitivities](../out/route_ledger.json)\n\n"
    summary+='### Conversion, orbit, structure and fault results\n'
    summary+=tbl(['Converter at 0.65 AU, age 10','Packaged PV kg/m²','Generator kg','Hot V/string','Load kW','Eligible'],[[o['tech'],fig(o['blanket_kg_m2'],3),fig(o['gen_kg'],1),fig(o['hot_voltage_V'],1),fig(o['rail_W']/1000,1),o['eligible']] for o in c['direct']])
    summary+=tbl(['Source','Gross kW','Extra condenser m²','Source + condenser kg (excludes shared equipment)'],[[a['type'],fig(a['gross_W']/1000,1),fig(a['extra_condenser_m2'],1),fig(a['converter_plus_condenser_kg'],1)] for a in c['alternatives'] if 'extra_condenser_m2' in a])
    summary+=tbl(['Equivalent side, m','Generator kg','EO20 rack kW across units','Standalone continuous-boom mode, Hz'],[[v['side_m'],fig(v['generator_estimate_kg'],1),fig(v['EOL_single_or_aggregate_rail_kW'],1),fig(v['monolithic_twin_boom_mode_Hz'],6)] for v in orbit['aperture_sweep']])
    summary+='At 100 m and above the table sums replaceable 25 m units. The extrapolated monolithic mode falls with span squared before adding joint compliance. A voltage/radiator redesign would be required for a single 100 m to 10 km article. A 0.1 kg/m² installed generator would allow only 62.5 kg, below the active semiconductor plus part of the cover alone.\n'
    summary+=tbl(['Recovered historical or new optical mixture','Albedo','Eight-shell average / minimum wired kW','Joint stress average / minimum wired kW','Own R1 aperture mean / min, kW'],[[k,v['albedo'],f"{v['mean_wired_W'][0]/1000:.1f} / {v['minimum_wired_W'][0]/1000:.1f}",f"{v['mean_wired_W'][1]/1000:.1f} / {v['minimum_wired_W'][1]/1000:.1f}",(f"{v['own_legacy_aperture_weighted_mean_W'][0]/1000:.1f} / {v['own_legacy_aperture_min_W'][0]/1000:.1f}" if k.startswith('v1') else '—')] for k,v in f['cases'].items()])
    summary+='640,000 scattering histories per mixture leave appreciable shot noise in individual thin shells. R1 9/10 beats R1 11/8 on fleet mean again. The two new albedos bracket an uncertain optical boundary. Detailed cap phases and inlet fluxes are in the JSON tables.\n'
    summary+=tbl(['Fault screen','Eligible kW','PV / open K','Junction K','Endpoint K'],[[y['test'],fig(y['eligible_load_W']/1000,1),f"{y['PV_K']:.1f} / {y['open_K']:.1f}",fig(y['junction_K'],1),fig(y['endpoint_fin_K'],1)] for y in x['faults']])
    z=x['structure'];bb=x['dark_and_propulsion'];dense=next((k['first_slot_boundary_s'] for k in tc['formation_faults'] if k['case']=='power_and_attitude_loss'),None)
    summary+=f"At 0.55 AU the radial solar force bound is {z['radial_pressure_force_055_N']:.4f} N, β = {z['heliocentric_beta_055_upper']:.6f} at grown mass. A single asymmetric cant produces {z['transverse_torque_Nm']:.4f} N m transverse torque; the independent axial asymmetry bound is {z['axial_asymmetry_torque_bound_Nm']:.4f} N m. This consumes at most {(z['transverse_torque_Nm']+z['axial_asymmetry_torque_bound_Nm'])*35:.2f} N m s over 35 s against {z['available_skew_wheel_Nms']:.2f} available. A jam defeats the thermal response in {x['time_from_loaded_to_447K_at_055_s']:.1f} s. The reference twin-boom first mode is {z['wing_mode_Hz']:.3f} Hz; membrane fundamental {z['first_membrane_mode_Hz']:.3f} Hz. Thermal take-up is {1000*z['eclipse_thermal_strain_stroke_m']:.0f} mm within the 80 mm stroke. Center-hub full EP draws {bb['head_current_A']:.2f} A and drops {48-bb['remote_voltage_V']:.2f} V. Dark hold is {bb['dark_hold_h']:.2f} h. ARCH's sampled total power-and-attitude loss crosses the trial slot boundary at {fig(dense/3600 if dense else None)} h. A complete power loss defeats even an adequately sized battery. Only a separately powered body or neighbor evacuation could clear that fault. No rescue is booked.\n"
    dynamic('design.md','Calculated flight and mission ledgers',summary)
    def lines(parts):
        return tbl(['Part','Subsystem','Material recipe','Drawing dimensions','Count','Each kg','Installed kg','Import fraction'],[[r['name'],r['subsystem'],r['material'],r['dims'],r['count'],f"{r['unit_mass_kg']:.7g}",fig(r['mass_kg'],4),r['import_fraction']] for r in parts])
    cad=f"Generator {e['mass_kg']:.3f} kg wet, host {h['host_increment_kg']:.3f} kg, packaging {p['packaging_kg']:.3f} kg. Earth articles are purchased in full. Import fractions below are the assumed Mercury sourcing case; the cell and whole electronics require actual supplier qualification.\n\n### Generator\n"+lines(e['parts'])+'\n### Compute leaves, converters and wiring\n'+lines(h['parts'])+'\n### Stowage and restraints\n'+lines(p['packaging_parts'])+'\n### Optional electrically isolated service instrument\n'+lines(w['parts'])
    cad+='\n### Industrial silicon changes\n\nUse the complete industrial generator extension for the silicon article. Substitutions relative to the published pilot below retain the 625 m² planform and cassette seating datums.\n'
    cad+=lines([r for r,q in zip(ind['parts'],e['parts']) if r['material']!=q['material'] or r['count']!=q['count'] or abs(r['mass_kg']-q['mass_kg'])>1e-7])
    cad+='\n### Material takeoff, kg\n'+tbl(['Element or purchased compound','Pilot generator','Compute host','Three shipping racks','Wireless experiment'],[[k,*[fig(v.get(k,0),3) for v in (e['materials_by_mass_kg'],h['materials_by_mass_kg'],p['packaging_materials_by_mass_kg'],w['materials_by_mass_kg'])]] for k in sorted(set(e['materials_by_mass_kg'])|set(h['materials_by_mass_kg'])|set(p['packaging_materials_by_mass_kg'])|set(w['materials_by_mass_kg']))])
    cad+=f"Gross design loads per rack, in G/U1/U2 order, are {', '.join(fig(v,1) for v in x['packing']['grown_rack_kg'])} kg. At 30 g with one restraint pin out, double-shear stress is {x['packing']['one_pin_out_shear_MPa']:.1f} MPa and longeron stress is {x['packing']['base_longeron_compression_MPa']:.1f} MPa. The shipping envelope is a design proposal. Release depends on vibration, nonuniform load sharing and local buckling tests.\n"
    dynamic('cad_spec.md','Part schedule and material takeoff',cad)
    q=s['years'][2];rec=ledger['matched_arch_LOG_20yr_record']
    it=f"**R2.8, final synchronized release.** Selected {s['tech']}, {s['option']}. Wet generator {e['mass_kg']:.2f} kg, grown {e['wet_with_growth_kg']:.2f} kg; variance against the 938 kg target {e['wet_with_growth_kg']-938:+.2f} kg. Source specific power {e['specific_power_W_kg']:.1f} W/kg; complete installed rails {1e5/h['installed_including_generator_kg']:.1f} W/kg. Twenty-year rails {q['load_GWh']:.3f} GWh, accepted cost {q['input_GWh']:.3f} GWh, first positive {q['first_positive_yr_from_build']:.2f} years from build. LOG/ARCH seasonal projection gives {rec['useful_GWh']:.3f} GWh under its separate annual dispatch. Additional dedicated launch leaves {extra['net_GWh']:.2f} GWh net. Separate dedicated flights for every modeled visit leave {ledger['launch_sensitivity']['every_visit_separate_dedicated_flight'][2]['net_GWh']:.2f} GWh. No accepted installation or actual orbital growth. The full CAD, SKU schedule, optical trade and nonqualifying fault cases are released against the [frozen r2 inputs](../out/peer_reconciliation.json)."
    dynamic('iterations.md','Final independent recomputation',it)
