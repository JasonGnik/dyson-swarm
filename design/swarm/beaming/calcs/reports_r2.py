"""Regenerate current design and CAD tables from the published R2 files."""
from pathlib import Path
import json
import math
from PIL import Image, ImageDraw, ImageFont
from interface import HERE
MARK='<!-- R2 calculated tables -->'

def table(head,rows):
    def cell(v):
        if v is None:return '—'
        if isinstance(v,float):return f'{v:,.4g}'
        return str(v)
    return '\n'.join('| '+' | '.join(map(cell,row))+' |' for row in [head,['---']*len(head),*rows])

def section(title,head,rows):
    return '### '+title+'\n\n'+table(head,rows)

def append(file,blocks):
    path=HERE/'notes'/file
    base=path.read_text().split(MARK)[0].rstrip()
    path.write_text(base+'\n\n'+MARK+'\n\n'+'\n\n'.join(blocks)+'\n')

def report(x):
    d=x['destinations'];s=x['system'];rc=x['receiver_and_optional_source_BOM'];h=x['versioned_routes']
    blocks=['## Current operating points',
        f"The {s['selected_PV']} generator at {s['orbit_AU']:.3g} AU weighs {s['generator_kg']:.2f} kg and produces {s['gross_available_W']/1000:.2f} kW gross or {s['wired_available_W']/1000:.2f} kW at the internal bus. Its gross specific power is {s['generator_specific_W_kg']:.2f} W/kg. The earlier SYS reference was 322 kW. The 100 m feed table retains both loads. Wiring and cassettes weigh 355.81 kg including truss, with 49.78 kg of first-fill imported parts. Its optional rejector is priced separately."]
    blocks.append(section('100 m isolated feed', ['Source kW','Meter kW','Cable heat kW','Contact W','Converter heat kW','Jacket K','Extra radiator kg'],[(r['source_W']/1000,r['conditioned_user_W']/1000,r['conductor_heat_W']/1000,r['joint_heat_W'],r['converter_heat_W']/1000,r['jacket_case_K'],r['additional_endpoint_cooling_kg']) for r in x['feeder_operating_points']]))
    selected=s['primary_candidate']
    blocks.append(f"The selected customer stack uses {s['selected_host']['mass_kg']:,.2f} kg of COL host, including its four-metre electrical root and its own heat rejection. ARCH's {selected['site']} case leads the joint 20-year ledger. It delivers {selected['lifetime_useful_GWh']:.3f} GWh, consumes {selected['lifetime_input_GWh']:.3f} GWh and first goes positive {selected['build_to_positive_yr']:.2f} years from build. Conditional commissioning requires {selected['imports_kg_per_commissioned_nameplate_kW']:.2f} kg of imports per nameplate kW. Realized orbital growth is zero.")
    blocks.append(section('Selected four-metre connection, owner-priced transport and operating regime',['Site','Life yr','Useful GWh','Input GWh','Net GWh','Years from build','Imported kg/conditional kW','Realized growth/y'],[(r['site'],r['operating_yr'],r['lifetime_useful_GWh'],r['lifetime_input_GWh'],r['net_GWh'],r['build_to_positive_yr'],r['imports_kg_per_commissioned_nameplate_kW'],r['realized_orbital_growth_per_yr']) for r in s['primary_site_rank'] if (r['operating_yr']==20 and ('cap-on' not in r['site'])) or r['site']==selected['site']]))
    blocks.append(section('Alternative ARCH rack, 100 kW electronics meter, common cost sensitivity', ['Option','Installed kg','First-fill imported kg/kW¹','20 y useful GWh','20 y input GWh','Net GWh','First positive yr²','Firm growth kW/y'],
      [(r['option'],r['installed_kg'],r['initial_import_kg_per_conditional_peak_kW'],z['lifetime_named_GWh'],z['through_life_input_GWh'],z['net_GWh'],z['first_payback_from_commission_yr'],0) for r in x['service_rank'] for z in r['results'] if z['life_years']==20 and z['intensity_kWh_kg']==300]))
    blocks.append('¹ Denominator is conditional peak electronics kW. No unit has actually commissioned, so the corresponding measured kg/kW is undefined. In the near-Earth case all hardware is imported from Earth. The other cases use the component-level precision import fractions. ² From commissioning. Assume 5% spare mass, 0.5% annual throughput decline and component exchanges at their scheduled ages. The central hypothetical factory-plus-transport intensity is 300 kWh/kg. LEO uses the ARCH orbit duty; ring cases use 80%. Regional scaling presumes disjoint receiving cells with independent terminals and assumes their existing host supports are available. It is an optimistic cost floor. Full 5/10/20-year and intensity sweeps are in the output.')
    if s['LOG_near_Earth_freight']:
        blocks.append(section('LOG launch campaign, actual near-Earth comparator',['Route','Life yr','Load GWh','Launch + manufacture + recovery GWh','Net GWh','Positive yr from dispatch','Imported kg/average kW'],[(name,z['service_life_yr'],z['lifetime_useful_GWh'],z['expected_total_input_GWh'],z['net_useful_less_input_GWh'],z['first_positive_years_from_dispatch'],z['imported_kg_per_commissioned_average_kW']) for name,rows in s['LOG_near_Earth_freight'].items() for z in rows]))
        blocks.append(section('ARCH meter with LOG transport-class energy sensitivity',['Site','Life yr','Load GWh','Input GWh','Net GWh'],[(z['site'],z['life_yr'],z['load_GWh'],z['LOG_near_Earth_class_cost_GWh'],z['net_GWh']) for z in s['LOG_cost_stress']]))
        blocks.append('These are distinct procurement and dispatch scenarios. Dawn–dusk injection cost and inclination-specific availability remain unpriced in the combined stress. The LOG import denominator is average commissioned kW. ARCH uses nameplate kW. LOG’s dated pilot growth and the zero qualified rate are recorded separately in the JSON.')
    blocks.append(section('Mission-specific freight and production, MERC campaign', ['Orbit / transport','Generator kg in campaign','Imported kg/conditional kW','20 y useful GWh','20 y input GWh','Net GWh','First positive yr from build'],[(r['option'],r['generator_wet_kg'],r['source_kg_per_commissioned_kW'],r['energy'][-1]['lifetime_meter_GWh'],r['energy'][-1]['through_life_input_GWh'],r['energy'][-1]['net_GWh'],r['energy'][-1]['expected_time_to_positive_from_build_yr']) for r in s['owner_campaign']]))
    blocks.append(f"MERC’s own conditional founder-to-granddaughter growth is {s['owner_growth']['net_factory_growth_pct_yr_to_granddaughter']:.3g}% per year in its dated scenario. BEAM books 0 commissioned kW/year and no receipt against that scenario. Positive energy in a flat transport-cost comparison cannot finance an unavailable freight path.")
    blocks.append(section('Equal transmitter watts and physical receiver area at 5.8 GHz',['km','Geometry','Fill','Peak W/m²','Capture','Signed net W','Live area fraction'],[(r['range_km'],r['configuration'],r['fill'],r['center_core_W_m2'],r['absolute_capture'],r['available_net_W']-r['standby_deficit_W'],r['active_fraction']) for r in x['regional']]))
    blocks.append(section('Fixed RF layout challenge, including intercepted sidelobes',['km','Physical layout','Actual span m','Captured fraction','Signed net W','201/401-grid change W'],[(r['range_km'],r['configuration'],r['span_m'],r['capture'],r['signed_receiver_W'],r['net_grid_delta_W']) for r in x['fixed_regional_layout']]))
    blocks.append('The fill-factor model deliberately assigns no credit to sidelobes. An independent fixed passive mask model integrates the actual interfering lobes from four equal windows across the same field, including static phase dispersion and center-to-plane Fresnel curvature. At 1 km it recovers appreciable sidelobe power from the sparse geometry. The connected face leads both models. At longer distances the fields cannot pay even standby. The regional rack mass table uses the lower, core-only watts for sizing.')
    blocks.append(section('Separated instrument meter, conditional incremental comparison',['Service','Source draw kW','Meter W','Useful GWh/20 y','Net GWh/20 y','Imported kg/kW¹','First positive yr'],[(r['option'],r['source_draw_W']/1000,r['customer_W'],r['lifetime_useful_GWh'],r['net_GWh'],r['imported_kg_per_conditional_kW'],r['payback_after_install_yr']) for r in x['small_customer_rank']]))
    blocks.append('For these instrument cases assume existing hosts, 80% duty, a 50% purchased mass share, marginal upstream generation at 150 W/kg, a 15 kg local 1 kW kit, 5% commissioning spares and two 30% refits at years 8 and 16. Local generation occupies approximately 5 m² at 200 W/m² net in sunlight. The 50 m optical receiver has 25 bays. Cabin spectral matching, packaging, heat delivery and low-flux IV can reduce every remote estimate to zero. The free-space optical case is at 14,960 km.')
    blocks.append(section('One AU from source to 1 MW load, virtual warm optical receiver', ['Hops','Width/hop km','Extraction','Capture','Source GW','Absolute spill GW','Tile + optics Mt'],[(r['hops'],r['side_m']/1000,r['mode'],r['capture'],r['source_DC_W']/1e9,r['sum_spill_W']/1e9,r['tile_and_optics_kg']/1e9) for r in x['optical_area_and_hop_trade'] if (r['hops']==1 and r['scale'] in (.1,.25,1)) or (r['hops']>1 and r['scale']==1 and r['mode']=='sleep')]))
    blocks.append(section('Hardware limits against absolute irradiance',['R1 reference','Launch per source W','Nominal peak W/m²','Single aperture bound','Coincident coherent bound','Accepted W'],[(r['name'],r['launch_W'],r['nominal_peak_W_m2'],r['scalar_single_ceiling_W_m2'],r['two_coherent_same_tile_W_m2'],0) for r in h['irradiance_faults']]))
    blocks.append(section('17 m receiver, coupled tile temperatures and electronics', ['External heat W/m²','Conversion gain','Signed output W','Coldest K','Hottest K','Live area fraction'],[(r['environment_W_m2'],r['gain'],r['export_W'],r['min_K'],r['max_K'],r['live_fraction']) for r in x['receiver_thermal']['rows']]))
    th=x['receiver_thermal']
    blocks.append(f"A dark tile at 45 W/m² reaches {th['dark_45W_equilibrium_K']:.2f} K. Holding 300 K needs {th['dark_300K_required_W_m2']:.2f} W/m². Under 55 W/m² total absorbed, a separate {th['projected_aux_absorber_m2_at_1AU']:.2f} m² absorber supplies {th['absorbed_increment_W']/1000:.2f} kW of heat over the field. The dark 1,800 s eclipse drops to {th['eclipse_1800s_dark_K']:.2f} K; the ideal heat input to return to 285 K is {th['restart_to_285K_from_eclipse_kWh']:.2f} kWh before losses. A full 1 kW service interruption also requires 0.50 kWh at the customer. Thermal and electrical reserves are separate.")
    blocks.append(section('Planetary surface contact comparison over the 35-day test',['Meter','Process W','Dark W','Horizon slant km','All masks, all-angle fraction','Mean available W','Mean served W','Storage loss kWh','Firm W'],[(p['name'],d[p['name']]['customer_W'],d[p['name']]['survival_W'],p['slant_horizon_m']/1000,p['terrain_and_first_hop_fraction'],p['mean_before_storage_W'],p['served_mean_W'],p['storage_loss_Wh']/1000,0) for p in x['surface_passes']]))
    blocks.append(section('Owner workload sensitivity, 30 s steps and alternative horizon masks',['Site','Clearance deg','Coincident receiving fraction','Mean demand W','Mean served W','Battery loss kWh'],[(r['name'],r['terrain_clearance_deg'],r['terrain_and_first_hop_fraction'],r['demand_mean_W'],r['served_mean_W'],r['storage_loss_Wh']/1000) for r in x['owner_schedule_and_clearance_passes']]))
    blocks.append('For this second replay, MERC supplies productive hours by solar-cycle day. MOON supplies assay hours per month, divided over calendar days. The test places them early in each day and does not claim an exact observed job sequence. The lunar horizon uses the tallest sampled split-field LOLA horizon in each azimuth bin, plus the indicated minimum clearance. Mercury uses an unsurveyed angular clearance sensitivity.')
    m=d['Mercury']['local_rank'][0];l=d['Moon'];g=d['Earth']
    blocks.append(f"Moon local generation is {l['installed_local_PV_W']/1000:.2f} kW. The assay meter is {l['customer_W']/1000:.2f} kW, the separately listed steady process increment is {l['production_increment_W']/1000:.2f} kW, site peak including recharge/ramp is {l['peak_including_parallel_ramp_W']/1000:.2f} kW, and survival is {l['survival_W']/1000:.2f} kW. Mercury's customer requests {d['Mercury']['customer_W']/1000:.0f} kW. MERC’s {m['W']/1000:.2f} kW locally made silicon supply option yields {m['results'][0]['net_GWh']:+.3f} GWh net at five years and {m['results'][-1]['net_GWh']:+.3f} GWh net at twenty years. Its first payback occurs after {m['results'][0]['payback_year_from_feeder_install']:.2f} years. The owners’ complete local alternatives and the factory-specific boundaries are in the JSON.")
    blocks.append(f"The GEO receiver needs {g['ground_area_m2']/1e6:.3f} km² or {math.ceil(g['ground_area_m2']/100):,} bays. At assumed parcel/EPC rates of $8, $30, $100 and $22 per square metre for land, civil works, hardware and wiring respectively, plus $1.5M fixed, the site costs ${g['total_site_USD']/1e6:,.1f}M (0.5–2× range). The assumed chain needs at least {g['minimum_GEO_DC_W']/1e6:.2f} MW of GEO source DC and {g['GEO_24h_reserve_Wh']/1e6:.2f} MWh stored for 24 h loss. The selected Earth route has zero active links.")
    blocks.append(section('Spectral comparison, 85% capture and ideal reference product',['Mode','Wavelength m','DC→beam','Intercept→DC','Conditional DC→DC','Ideal DₜDᵣ at 1 AU m²','90% coherence rms path m','Equivalent time s'],[(r['mode'],r['wavelength_m'],r['dc_to_launched'],r['aperture_intercept_to_dc'],r['conditioned_dc_over_tx_dc'],r['aperture_product'][-2]['ideal_m2'],r['path_rms_for_90pct_coherent_gain_m'],r['equivalent_delay_s']) for r in x['spectrum']['rows']]))
    blocks.append('S, C, Ka and W correspond to 2.45, 5.8, 35 and 94 GHz. The Goubau parameter for circular areas is τ = √(AₜAᵣ)/(λL) = πDₜDᵣ/(4λL). The ideal uniform circular pupil gives DₜDᵣ = 3.00021 λL at 85%, τ = 2.3564. The broadened and displaced guard gives 5.33028 λL. At 5.8 GHz the ideal 100 km and 1 AU products are 15,508 m² and 2.32 × 10¹⁰ m². The JSON contains the full 0.01–1.5 AU grid. Constant-efficiency spectral comparisons exclude housekeeping, weather and measured device curves.')
    return blocks

def cad(x,spec):
    h=x['receiver_and_optional_source_BOM'];f=spec['feeder_parts']
    blocks=[section('100 m carrier and feeder kit',['Part','Material','Dimensions / stock','Count','Unit kg','Installed kg','First import fraction','Life yr'],
                    [(r['name'],r['material'],r['dimensions_m'],r['count'],r['unit_kg'],r['installed_kg'],r['import_fraction'],r['life_years']) for r in f])]
    for k in ['regional_fixed_source_parts','dedicated_optical_cost_floor_parts','independent_bay_extra_parts']:
        blocks.append(section(k.replace('_',' ').capitalize(),['Package','Material','Dimensions / stock','Count','Unit kg','Installed kg'],[(r['name'],r['material'],r['dimensions_m'],r['count'],r['unit_kg'],r['total_kg']) for r in h[k]]))
    for k,b in h['bays'].items():
        blocks.append(section(k.replace('_',' ').capitalize()+' · one 10 m bay', ['Part','Material','Dimensions / stock','Count','Unit kg','Installed kg','Spare count','Exchanges before retirement'],[(r['name'],r['material'],r['dimensions_m'],r['count'],r['unit_kg'],r['total_kg'],r['spares_count'],r['replacement_count_through_20yr']) for r in b['parts']]))
        blocks.append(f"Bay installed {b['mass_kg']:,.3f} kg. First-fill precision imports {b['first_fill_import_kg']:,.2f} kg. Through 20 years, gross factory input {b['factory_feed_through_20yr_kg']:,.1f} kg, delivered hardware plus packaging {b['logistics_mass_through_20yr_kg']:,.1f} kg, assembly {b['assembly_hours_through_20yr']:,.0f} person-hours, retirement {b['retirement_mass_kg']:,.1f} kg. Supplied as locally mounted equipment; independent flight services are additional.")
    b=h['bays']['optical_space']
    blocks.append(f"One optical bay has 92.16 m² of active material, {b['InGaAs_first_fill_kg']:.3f} kg epitaxial alloy and {b['indium_inventory_first_fill_kg']:.3f} kg installed indium. At 70% yield the purchase is {b['indium_feed_first_fill_kg']:.3f} kg In per first fill. The separate GaAs carrier is {b['GaAs_carrier_first_fill_kg']:.2f} kg installed, {b['GaAs_carrier_gross_feed_kg']:.2f} kg gross, or {b['GaAs_carrier_net_feed_with_half_scrap_recovery_kg']:.2f} kg net fresh input if half the rejected substrate mass can be recovered. These masses subdivide the submodules.")
    return blocks

def diagram(x):
    img=Image.new('RGB',(1600,870),'#f5f4ef');d=ImageDraw.Draw(img)
    fonts=Path('/usr/share/fonts/truetype/dejavu')
    def txt(at,value,size=22,color='#253c37',bold=False):
        f=ImageFont.truetype(str(fonts/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')),size)
        d.text(at,value,font=f,fill=color)
    txt((46,26),'Power delivery at the customer meter',42,bold=True)
    txt((48,90),'Round 2   /   Nominal wired service and uncommissioned alternatives',24)
    def box(x0,y0,width,title,sub,tint):
        d.rounded_rectangle((x0,y0,x0+width,y0+100),radius=11,fill=tint,outline='#a9b5ab',width=2)
        txt((x0+16,y0+14),title,23,bold=True);txt((x0+16,y0+57),sub,20)
    def link(y,dash):
        for x0,x1 in [(440,565),(1005,1125)]:
            if dash:
                for p in range(x0,x1,19):d.line((p,y,min(x1,p+10),y),fill='#9a6940',width=4)
            else:d.line((x0,y,x1,y),fill='#335d4d',width=4)
            d.polygon([(x1-8,y-6),(x1,y),(x1-8,y+6)],fill='#476852')
    cases=[('Compute solar wings',f"{x['system']['wired_available_W']/1000:.1f} kW at generator bus",'Four-metre wired root','100 m feeder priced separately','Compute electronics','100 kW design load'),
      ('Surface solar generation','Separate local plants','Local store and wiring','Factory-owned charge / discharge','Assay / preheater','Moon 8 kW   ·   Mercury 150 kW'),
      ('Fixed regional RF test','1 kW launched at 5.8 GHz','1 km broad illumination','40 × 40 m receiving field','Instrument electronics','235 W conditional, warm'),
      ('Dedicated space optical test','20.83 kW source DC','14,960 km free-space path','50 × 50 m receiving field','Instrument electronics','Up to 1 kW conditional'),
      ('GEO site comparison','7.87 MW minimum source DC','35,786 km to ground','3.50 km² receiving parcel','Terrestrial grid','1 MW test, zero firm')]
    for i,(t,u,v,w,p,q) in enumerate(cases):
        y=155+i*125;fill='#e0ede3' if i<2 else '#eee6db'
        box(45,y,395,t,u,fill);box(565,y,440,v,w,fill);box(1125,y,430,p,q,fill);link(y+50,i>=2)
    txt((48,805),'Passive Shkadov cap   ·   0 W external propulsion demand',26,bold=True)
    img.save(HERE/'out/network.png')

def main():
    x=json.loads((HERE/'out/beaming.json').read_text());spec=json.loads((HERE/'out/transmitter_spec.json').read_text())
    assert x['revision']==spec['revision']=='r2'
    append('design.md',report(x));append('cad_spec.md',cad(x,spec));diagram(x)

if __name__=='__main__': main()
