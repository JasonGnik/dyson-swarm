"""Render one physical ledger into paired CSV lines and a human-readable purchasing schedule."""
import csv
import io
import json
from collections import Counter
from ledger import BODIES,ELEMENTS


def csv_text(book):
    descriptors=['row_kind','scenario','article','subsystem','assembly','part','count_unit','unit_mass_kg','material','dimensions','source','energy_basis','source_body']
    measures=['articles','count','total_mass_kg','source_body_kg','elements_kg','unresolved_material_kg','elements_by_source_body_kg','production_energy_MJ']
    buf=io.StringIO(newline='')
    writer=csv.DictWriter(buf,fieldnames=descriptors+measures+[f'{col}_{k}' for col in ('qualified_today','reference') for k in measures])
    writer.writeheader()
    def write(desc,ref):
        q={k:('{}' if k.endswith('_kg') and k!='total_mass_kg' else 0) for k in measures}
        writer.writerow({**desc,**ref,**{'qualified_today_'+k:v for k,v in q.items()},**{'reference_'+k:v for k,v in ref.items()}})
    for key,c in book.cases.items():
        for row in c.get('unpriced_hardware',[]):
            desc={k:v for k,v in row.items() if k in descriptors}
            desc.update(scenario=key,article='Unpriced scope',row_kind='unpriced hardware',energy_basis='Hardware quantity or composition unavailable')
            write(desc,{k:row.get(k) for k in measures})
        if not c['article_counts']:
            write(dict(scenario=key,row_kind='zero procurement',article='(no articles)',part='No procured equipment',source='scenario boundary'),
                  {k:('{}' if k.endswith('_kg') and k!='total_mass_kg' else 0) for k in measures})
        for art,n in c['article_counts'].items():
            for r in book.catalog[art]:
                kg=n*r['total_mass_kg'];shares=r['source_body_mass_fraction'];mix=r['material_mass_fractions']
                joint=r.get('material_fraction_by_source_body',{body:{s:f*v for s,v in mix.items()} for body,f in shares.items()})
                desc={k:r[k] for k in descriptors if k in r}
                desc.update(scenario=key,row_kind='weighed line',article=art,source_body='+'.join(shares))
                energy=r['production_energy_MJ']
                write(desc,dict(articles=n,count=n*r['count'],total_mass_kg=kg,
                    source_body_kg=json.dumps({s:f*kg for s,f in shares.items()}),
                    elements_kg=json.dumps({s:f*kg for s,f in mix.items() if s in ELEMENTS}),
                    unresolved_material_kg=json.dumps({s:f*kg for s,f in mix.items() if s not in ELEMENTS}),
                    elements_by_source_body_kg=json.dumps({body:{s:f*kg for s,f in a.items() if s in ELEMENTS} for body,a in joint.items()}),
                    production_energy_MJ=None if energy is None else energy*n))
    return buf.getvalue()


def fmt(v):
    if v is None:return 'unpriced'
    if isinstance(v,int) and abs(v)<1e8:return f'{v:,}'
    if v==0:return '0'
    if abs(v)>=1e8 or abs(v)<.001:return f'{v:.5g}'
    return f'{v:,.4f}'.rstrip('0').rstrip('.')


def report(doc):
    c=doc['scenarios'];p=doc['capture_calendar']['peak'];cases=doc['capture_milestones']
    first=cases[0]['reference'];gen=c['one_industrial_generator'];cur=c['one_current_grade_generator']
    cal=doc['capture_calendar'];mr=doc['mercury']['reference'];e=doc['engine_interface']['reference'];link=e['v3_research']
    md=[];out=md.append
    def heading(v):out('\n## '+v+'\n')
    def table(headers,rows):
        out('')
        out('| '+' | '.join(headers)+' |');out('| '+' | '.join('---' for h in headers)+' |')
        for row in rows:out('| '+' | '.join(str(v).replace('|','\\|').replace('\n',' ') for v in row)+' |')
    out('# Round 3 whole-project bill of materials\n')
    out(f"No project generator, industrial surface plant or long-distance power link has been accepted. The reference design would install a {fmt(gen['total_mass_kg'])} kg solar generator next to its customer. Its first capture target would take {first['active_pairs_required']:,} of these generators. Supplying the complete first group of customers would consume at least {first['first_fill_min_shallow_reserves']:.1f} times the assumed shallow ore inventory on Mercury. The model with finite land and ore reaches none of the four targets. [Collector design](../collector/notes/design.md) · [Mercury factory](../mercury/notes/design.md) · [Architecture calendar](../architecture/out/capture_calendar.json)")
    out('\n[Complete part and scenario extensions (CSV)](out/bom.csv) · [Full-precision accounts, source fingerprints and calendar (JSON)](out/bom.json) · [Preserved Round 2 release](inputs/round2-release.zip)')
    phase = c['moon_phase_3_annual_products']['total_mass_kg']/1000
    out(f"\nThe reviewed ten-campus annual product account is {phase:,.3f} t, including 93.083 t of accepted Fe equivalent in a separate casting stream. Estimated imports are 104.863 t of process makeup plus 449.761 t of wear and capital replacements. The depot expects 450 t of freight. [Lunar material balance](../moon/out/industrial.json)")
    out('\nThe November review prices critical parts as Earth deliveries and includes the workshop-to-district build. It requires 63,096 t landed through the first port procurement gate. The regional R3 tables below use a separate supplier assumption. [Reviewed procurement and cadence](BLK1_precision_supply.md) · [Itemized purchases](out/blk1_purchases.csv)')
    heading('What the two columns measure')
    out('Qualified today counts project hardware accepted at its destination and service actually delivered. Reference quantities are engineering requirements, modeled shipments or conditional inventories. Zero accepted mass leaves a design requirement outstanding. An unpriced field denotes missing supplier data. Counts, kg and estimated production MJ appear at part level. Annual flows, one-time purchases, cumulative freight and installed stock have separate scenario names. Adding all scenarios would count the same hardware several times.')
    heading('Generator, pilot and customer')
    table(['Article or service','Qualified today','Reference'],[
        ['Mercury current-grade configuration','0 installed',fmt(cur['total_mass_kg'])+' kg, '+fmt(cur['mass_by_source_body_kg']['Earth'])+' kg Earth-designated'],
        ['Mercury localized flight article','0 installed',fmt(gen['total_mass_kg'])+' kg, '+fmt(gen['mass_by_source_body_kg']['Earth'])+' kg Earth-designated'],
        ['Flight control consumable','0 kg commissioned',fmt(doc['one_collector']['reference_propellant_kg'])+' kg Mg on localized article, eight tip vanes and two backup pods'],
        ['Near-Earth pilot','0 accepted',fmt(c['one_earth_pilot']['total_mass_kg'])+' kg Earth-built, including '+fmt(c['one_earth_pilot']['element_kg'].get('Xe',0))+' kg Xe'],
        ['Localized generator plus compute buyer','0 W delivered',fmt(c['regional_active_pair']['total_mass_kg'])+' kg installed, 100 kW customer when operating'],
        ['Remote service to the factories, engine and Earth','0 W','0 W dispatched in bounded reference calendar']])
    out('\nThe 625 m² industrial article supplies its co-located customer by cable. Additional transmitters, receiver bays and independently powered receiver buses are priced as optional articles below. Bare sunlight intercepted, electric bus output, customer work and externally beamed power each use a different meter. [Power ports](../architecture/notes/design.md) · [Beaming equipment](../beaming/notes/design.md)')
    proc=doc['industrial_process']['reference']
    table(['Per generator','Qualified units / production MJ','Reference treated feed kg','Reference ore treatment MJ','Reduction and purification MJ','Fabrication MJ','Precision imports MJ','Total production proxy MJ'],
          [[label,'0 / 0',*[fmt(proc[k][f]) for f in ('single_feed_kg','ore_treatment_MJ','reduction_and_purification_MJ','fabrication_MJ','precision_import_MJ','aggregate_proxy_MJ')]]
           for k,label in [('current_estimate','Current grade'),('reference_estimate','Localized')]])
    out('\nThese estimates exclude precision-fab capital, freight and unqualified purification steps. The first-fill energy of regional pairs uses MERC’s separate customer cost model. Its purchased semiconductors and locally finished cells carry their own energy charges.')
    heading('Capture and production calendar')
    table(['Gross aperture target (L☉)','Qualified units / date','Reference generators','Generator kg','Installed pair kg','Known route ore / Mercury','Bounded year','Uncapped nominal year, regional / all-local'],[
        [x['fraction'],'0 / none',f"{x['reference']['active_pairs_required']:,}",fmt(x['reference']['generator_kg']),
         fmt(c[x['scenario']+'_with_loads']['total_mass_kg']),fmt(x['reference']['first_fill_known_ore_fraction_Mercury']),
         x['reference']['bounded_year'] or 'none',str(x['reference']['uncapped_years']['regional'])+' / '+str(x['reference']['uncapped_years']['all_local'])] for x in cases])
    out(f"\nThe bounded regional peak in {p['year']} is {fmt(p['reference']['live_elements'])} live pair equivalents and {fmt(p['reference']['first_sunlight_fraction_Lsun'])} L☉ of first sunlight, supplying {p['reference']['compute_mean_W']/1e12:.3f} TW mean compute power. ARCH begins with a complete funded district in 2150 by assumption. Uncapped nominal years ignore site and ore limits. The detailed calendar applies overlap, service life and availability. The CSV extends stock by integer quantities. A fractional simulation cohort is rounded up only in the separately labeled peak procurement case.")
    table(['Reference target','Qualified mass / ore','Generators / Mercury mass','Route ore / shallow planning inventory','Generator production MJ','Districts for continuous turnover¹'],[
        [x['fraction'],'0 / 0',fmt(x['reference']['generator_fraction_Mercury']),fmt(x['reference']['first_fill_min_shallow_reserves']),
         fmt(x['reference']['generator_only_process_MJ']),fmt(x['reference']['turnover_districts'])] for x in cases])
    out('\n¹ Sensitivity at each district’s first operating-year accepted dispatch rate and a uniform 20-year fleet turnover. Port capital is included once per district. The capped calendar uses its own resource-constrained annual dynamics. Capture cases with loads use the regional specialty supply assumption. Gross first-fill cases represent one shipment attempt per installed pair and exclude replacement shipments and acceptance losses. MERC’s route ore screen includes first-fill acceptance losses and excludes unassayed specialty ore. [Owner growth and resource models](../mercury/out/mercury.json)')
    table(['Conditional first-fill project','Qualified kg','Reference identified kg','Mercury hardware and flows kg','Unassigned supplier kg','Full procurement kg'],
          [[x['fraction'],'0',fmt(c[x['scenario']+'_project_first_fill']['total_mass_kg']),
            fmt(c[x['scenario']+'_project_first_fill']['mass_by_source_body_kg']['Mercury']),
            fmt(c[x['scenario']+'_project_first_fill']['mass_by_source_body_kg']['unassigned']),'open'] for x in cases])
    out('\nThese integrated cases combine one regional transfer kit per active pair, the Mercury works and ports at the turnover sensitivity, and one Phase 3 lunar plant with its receiving depots. The first lunar campus is imported and the other nine use eligible local parts. Initial industrial delivery, unitemized lunar departure hardware, losses and the build sequence keep full procurement open. The dated R2 campaign and optional remote links have separate bills.')
    heading('Moon and Mercury industrial chain')
    table(['Industrial boundary','Qualified today','Reference'],[
        [k.replace('_',' '),'0 kg',fmt(v['total_mass_kg'])+' kg'] for k,v in c.items()
        if k in ('moon_pilot','moon_phase_2','moon_phase_2_depot','moon_phase_3','moon_phase_3_depot','mercury_seed_freight',
                 'mercury_regional_district','mercury_all_local_district','mercury_regional_district_with_port','mercury_all_local_district_with_port','regional_first_dispatch')])
    for name,v in doc['moon_phases'].items():
        r=v['reference'];f=r['freight']
        out(f"\n{name.replace('_',' ').title()} budgets {fmt(r['surface_budget_kg'])} kg. One retained pilot is included in surface mass. The resulting sites have {r['site_total_generation_kW']/1000:.2f} MW local generation. The annual reference tender is {fmt(f['surface_tender_kg_yr'])} kg, of which {fmt(f['reference_received_kg_yr'])} kg reaches the receiving depot. Accepted freight today is zero. The external departure and orbit-matching hardware masses are unpriced. [Lunar phase inputs and product yields](../moon/out/industrial.json)")
    s=mr['customer_energy']['regional']['manifest_by_service_age'][0]
    out(f"\nEach mature Mercury district separately budgets {fmt(c['mercury_regional_district_with_port']['total_mass_kg']-c['mercury_regional_district']['total_mass_kg'])} kg port capital. The first regional shipment carries {fmt(s['packaging_kg'])} kg of racks, {fmt(s['stage_dry_kg'])} kg of stage and {fmt(s['cruise_propellant_kg'])} kg of transfer Mg in addition to the installed pair. The owner’s joint manufacturing/transfer acceptance is {s['acceptance']:.1%}. Stage and packaging are consumed per attempt. The JSON includes recurring shipment ages and lifecycle energy from the owner. The all-local supplier case assumes even specialty works can operate on Mercury.")
    out('\nFirst-campus procurement assumes Earth supplies the industrial machinery. Mature local substitution is an alternative procurement case. The phase-three founder case imports the first campus and makes eligible parts for the next nine on the Moon. No lunar freight to Mercury has a signed launch manifest.')
    audit=doc.get('freight_service')
    if audit:
        a=audit['reference'];mrport=a['mercury']
        out(f"\nThe separate freight audit reports {audit['qualified_today']['moon_received_kg_yr']} kg/year of qualified lunar receipts and {audit['qualified_today']['mercury_surface_to_lane_t']} t delivered to the Mercury customer lane. Phase 3 lunar departures draw {a['moon']['departure_bus_MWh_yr']:.1f} MWh/year, and the post-rendezvous depot draws {a['moon']['depot_power_MWh_yr']:.2f} MWh/year. The regional Mercury freight service draws {mrport['bus_GWh_yr']:.1f} GWh/year and budgets {mrport['ground_heat_GWh_yr']:.1f} GWh/year of ground heat. The installed launcher mass remains unspecified. The depot and Mercury factory support hardware already appear in the part schedules. [Freight service audit](../massdriver/out/massdriver.json)")
    table(['Customer energy from dispatch','Qualified delivered / invested GWh','Reference lifetime useful GWh','Reference input GWh','Payback years'],
          [[mode,'0 / 0',fmt(v['lifetime_delivered_GWh']),fmt(v['lifetime_cost_GWh']),fmt(v['payback_from_dispatch_years'])]
           for mode,v in mr['customer_energy'].items()])
    heading('Fleet, receivers and engine supply')
    out(f"The inherited logistics case schedules {c['dated_program']['total_launches']} provider flight events, {fmt(c['campaign_fluids']['total_mass_kg'])} kg of campaign fluids and {fmt(c['dated_program']['total_mass_kg'])} kg of identified procurement. The provider has supplied no unique-hull counts. The dated ledger retains the pilot hardware configuration and source fuels for which LOG calculated trajectories. [Logistics manifest](../logistics/out/logistics.json)")
    table(['Engine boundary','Qualified today','Reference'],[
        ['Passive Shkadov cap','0 kg / 0 W external','0 kg swarm-supplied baseline'],
        ['Withdrawn v2 Alfvén option','0 W awarded',fmt(e['v2_withdrawn'][0]['basal_W'])+' W basal reference, no operating year'],
        ['v3 research article illumination','0 W delivered',fmt(link['required_incident_on_W'])+' W during illumination, '+fmt(link['average_incident_W'])+' W time-average'],
        ['v3 source-head lower bound','0 kg',fmt(link['minimum_source_mass_kg'])+' kg across '+f"{link['ideal_minimum_simultaneous_heads']:,}"+' source packages'],
        ['v3 dedicated generator lower bound','0 installed',f"{link['ideal_minimum_generators']:,}"+' generators; integration unpriced'],
        ['External engine-owner receiver','0 procured',fmt(e['external_receiver_kg'])+' kg, external to swarm-supplied stock']])
    out('\nThe reference link has no operational date. The mass floor excludes installation support and the receiver. The receiver is shown in a separate external case. [Engine interface and alternative demands](../architecture/out/engine_interface.json)')
    heading('Source bodies, elements and scarce materials')
    out('The next table uses the smallest capture target. The JSON supplies the same body-by-element accounts and reserve comparisons for every case. Unassigned is a supplier with no identified source body. Mixtures without an assay retain their mass under the material name. World reserves are economic benchmarks, with no allocation to this project.')
    small=c[cases[0]['scenario']]
    risk=doc['scarcity'];checks=risk['by_case'][cases[0]['scenario']]['reference']
    table(['Earth element','Qualified demand kg','Reference identified kg','World reserve kg','Demand / reserve'],[
        [el,'0',fmt(v['identified_demand_kg']),fmt(v.get('available_reserve_kg') or v.get('reserve_lower_bound_kg')),
         ('≤ ' if 'ratio_upper_bound' in v else '')+fmt(v.get('reserve_ratio') or v.get('ratio_upper_bound'))]
        for el in risk['earth_references'] for v in checks if v['source_body']=='Earth' and v['element']==el])
    for k,v in risk['earth_references'].items():out('\n'+v['basis']+'. [USGS '+k+']('+v['source']+')')
    for label in ('Moon','Mercury','asteroid'):out('\n'+risk['body_qualification'][label]+' [Primary source]('+risk['other_sources'][label]+')')
    table(['Identified element, first target (COL sourcing)','Qualified total kg','Reference total kg','Mercury kg','Earth kg'],
          [[s,'0',fmt(v),fmt(small['element_by_source_body_kg']['Mercury'].get(s,0)),fmt(small['element_by_source_body_kg']['Earth'].get(s,0))]
           for s,v in sorted(small['element_kg'].items())])
    heading('Interface mismatches')
    for issue in doc['interface_mismatches']:out('\n- '+issue)
    out('\nThe two highest aperture targets also expose floating-point rounding in the owner counts. At 0.01 and 0.1 L☉ the published counts exceed the decimal ceiling by two and 24 units respectively. The BOM retains the owner counts for procurement reconciliation.')
    heading('Scenario procurement totals')
    out('The legacy moon_reference and moon_district rows retain the earlier 100 t plant family. Current industrial phases use moon_phase_2 and moon_phase_3. mercury_grown retains the earlier contracted serial experiment. Regional and all-local district cases describe R3 industrial growth. Each row stands alone. Quantities for reference scenarios named as annual flows cover one modeled year. Earth, Moon, Mercury, asteroid and unassigned columns give reference source mass in kg. Qualified project quantities for every source and element are zero. The known energy subtotal covers priced lines only. The final column shows mass with missing energy estimates.\n')
    table(['Scenario','Qualified kg / MJ','Reference total kg',*BODIES,'Known reference MJ','Unpriced kg'],[
        [name,'0 / 0',fmt(s['total_mass_kg']),*[fmt(s['mass_by_source_body_kg'].get(body,0)) for body in BODIES],
         fmt(s['known_production_energy_MJ']),fmt(s['unknown_production_energy_mass_kg'])] for name,s in c.items()])
    heading('Open hardware quantities')
    table(['Boundary','Part or provider role','Qualified pieces','Reference pieces','Known unit mass kg','Reference total kg'],
          [[k,r['part'],'0','unassigned',fmt(r['unit_mass_kg']),'unpriced']
           for k in ('moon_phase_2_freight_system','dated_program') for r in c[k]['unpriced_hardware']])
    out('\nThe CSV includes these lines with a blank reference mass. Priced totals cover the identified part schedules. The complete end-to-end mass and energy remain open.')
    heading('Physical part schedules')
    out('Each schedule lists one copy of an article or one explicitly named lot. Scenario multipliers and source-specific elemental masses are provided in the CSV. Source percentages refer to piece mass. All kg and MJ are design values. COL production energy includes ore treatment, purification, fabrication and precision imports at its assumed yields. MERC’s customer service-energy model separately charges specialty goods, transport, losses and replacements. Production energy for other unmeasured hardware uses the labeled MOON or LOG mass-based trial. A blank estimate in CSV is unknown.\n')
    for name,rows in doc['article_catalog'].items():
        out('\n### '+name+'\n')
        table(['Subsystem / assembly','Part and material','Qualified pieces / kg','Reference pieces','kg each','Total kg','Source by mass','Production MJ'],[
            [r['subsystem']+' / '+r['assembly'],r['part']+' ('+r['material']+')','0 / 0',fmt(r['count']),fmt(r['unit_mass_kg']),
             fmt(r['total_mass_kg']),', '.join(k+' '+fmt(v*100)+'%' for k,v in r['source_body_mass_fraction'].items()),
             fmt(r['production_energy_MJ'])] for r in rows])
    out('\nBuild and independently check from the swarm root with the design interpreter using `-B bom/calcs/bom.py` and `-B bom/calcs/verify.py`. Each owner JSON and design-note fingerprint is recorded for the final build.')
    return '\n'.join(md)+'\n'
