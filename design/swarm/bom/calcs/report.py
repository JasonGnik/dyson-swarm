"""Render the same scenario extensions used for the JSON totals to CSV and Markdown."""
import csv
import io
import json

from industry import IND, PILOT, LUNA, LP, MERC, BEAM
from ledger import BODIES, P


def csv_text(book):
    buf=io.StringIO(newline='')
    fields=['scenario','article','articles','subsystem','assembly','part','count','count_unit','unit_mass_kg','total_mass_kg','material',
            'source_body','source_body_kg','elements_kg','unresolved_material_kg','production_energy_MJ','energy_basis','dimensions','source']
    writer=csv.DictWriter(buf,fieldnames=fields)
    writer.writeheader()
    from ledger import ELEMENTS
    for key,c in book.cases.items():
        for art,n in c['article_counts'].items():
            for r in book.catalog[art]:
                mass=n*r['total_mass_kg']
                ext={k:r[k] for k in ['subsystem','assembly','part','count_unit','unit_mass_kg','material','energy_basis','dimensions','source']}
                elements={k:f*mass for k,f in r['material_mass_fractions'].items() if k in ELEMENTS}
                unknown={k:f*mass for k,f in r['material_mass_fractions'].items() if k not in ELEMENTS}
                body={k:f*mass for k,f in r['source_body_mass_fraction'].items()}
                writer.writerow(dict(**ext,scenario=key,article=art,articles=n,count=n*r['count'],total_mass_kg=mass,
                                     source_body='+'.join(body),source_body_kg=json.dumps(body),elements_kg=json.dumps(elements),
                                     unresolved_material_kg=json.dumps(unknown),
                                     production_energy_MJ=None if r['production_energy_MJ'] is None else n*r['production_energy_MJ']))
    return buf.getvalue()


def fmt(n):
    if n is None:return 'unknown'
    if n==0:return '0'
    if abs(n)>=1e8 or abs(n)<.1:return f'{n:.5g}'
    return f'{n:,.3f}'.rstrip('0').rstrip('.')


def report(book,data,doc):
    g,p,m,moon=data[IND],data[PILOT],data[MERC],data[LUNA]
    s=book.cases
    low=next(iter(doc['milestones']))
    first=s[low]
    prog=s['dated_program']
    out=[]
    def par(line):out.extend([line,''])
    def table(header,rows):
        out.append('| '+' | '.join(header)+' |')
        out.append('| '+' | '.join(['---']*len(header))+' |')
        for row in rows:
            out.append('| '+' | '.join(str(x).replace('|',' / ').replace('\n',' ') for x in row)+' |')
        out.append('')
    par('# Stellar power swarm — bill of materials')
    par(f"The Mercury-built silicon generator weighs **{fmt(g['mass_kg'])} kg**. One unit intercepts **{fmt(g['P_sun_intercepted_W']/1e6)} MW** of sunlight at {g['orbit_radius_AU']} AU. Capturing one millionth of the Sun’s output would take at least **{first['generator_count']:,}** of these generators and **{fmt(first['ore_first_fill_kg'])} kg** of treated Mercury rock, about **{fmt(first['ore_over_planning_inventory'])} times** the shallow mining inventory assumed by the factory designers. Its xenon fill alone exceeds Earth’s atmospheric xenon inventory by about **{first['element_kg']['Xe']/2e12:,.0f} times**. The six designs support a wired pilot and surface workshops as engineering proposals. They have booked no working industrial swarm, external power beam or engine power delivery. [NASA xenon inventory]({P['other_sources']['Xe']})")
    par(f"**Release status.** {doc['sync']['description']} The JSON contains {len(book.catalog)} reusable article bills and {len(book.cases)} independently totaled scenarios. The spreadsheet expands each published part or purchased assembly by scenario. Filter its first column before summing. Import large counts as text in spreadsheets to preserve their digits. [Machine bill](out/bom.json) · [Part extensions](out/bom.csv) · [Synchronization record](out/synchronization.json)")
    par('## Flight equipment and capture milestones')
    table(['Flight boundary','Photovoltaic material','Radius, AU','Wet kg','Gross available kW','Available wired kW','Beam kW'],
          [(label,x['baseline_PV'],x['orbit_radius_AU'],fmt(x['mass_kg']),fmt(x['P_electric_W']/1000),fmt(x['P_wired_bus_W']/1000),fmt(x['P_beamed_W']/1000)) for label,x in [('Industrial production',g),('Earth pilot',p)]])
    par(f"One industrial generator contains {fmt(g['dry_mass_kg'])} kg dry hardware and {fmt(g['propellant_kg'])} kg of xenon. The Mercury factory's flight-grade rules leave {fmt(doc['industrial_process']['purchase_kg'])} kg to buy on Earth. Its local Al and glass require {fmt(doc['industrial_process']['feed_kg'])} kg of ore and {fmt(doc['industrial_process']['process_electric_MJ'])} MJ of factory electricity per attempted unit. The attached compute host, interchangeable host, shipping racks and optional stand-off feeder have independent part lists. [Industrial generator](../collector/out/industrial_generator.json) · [Pilot](../collector/out/element.json) · [Factory process](../mercury/calcs/r2_energy.py)")
    table(['Fraction of solar luminosity','Minimum generators','Installed kg','Earth kg installed','Mercury kg installed','Treated ore kg¹','Ore / Mercury mass','Ore / shallow inventory','Units / reference-band slots'],
          [(f"{s[k]['target_fraction']:g}",f"{s[k]['generator_count']:,}",fmt(s[k]['total_mass_kg']),fmt(s[k]['mass_by_source_body_kg']['Earth']),fmt(s[k]['mass_by_source_body_kg']['Mercury']),fmt(s[k]['ore_first_fill_kg']),fmt(s[k]['ore_over_mercury']),fmt(s[k]['ore_over_planning_inventory']),fmt(s[k]['generator_count_over_reference_slots'])) for k in doc['milestones']])
    par(f"¹ Count is the ceiling of target incident watts divided by the clear operating-point sunlight intercepted by one canted wing assembly. It assumes independent unshadowed projected areas. First-fill ore and purchases include the factory model’s {100*doc['industrial_process']['accepted_fraction']:g}% acceptance factor. All installed-stock columns are net of losses. The modeled {g['orbit_radius_AU']} AU lane has a geometric capture of {fmt(first['geometric_capture_at_reference_band_capacity'])} solar luminosities at full occupancy and {first['qualified_dense_admission']} admitted dense assets. An occupied orbit, customer, cooling system, transit fleet and replacement supply would all be needed for service. [Architecture capacity](../architecture/out/architecture.json)")
    table(['Fraction','Installed / Mercury mass','Mercury-origin finished / Mercury mass','External purchases¹ kg','Replacement kg/year','Minimum productive cells²','Local processing¹ MJ'],
          [(f"{s[k]['target_fraction']:g}",fmt(s[k]['installed_over_mercury']),fmt(s[k]['mercury_finished_over_planet']),fmt(s[k]['first_fill_purchases_with_losses_kg']),fmt(s[k]['full_replacement_kg_yr']),fmt(max(s[k]['reference_factory_count_by_replacement_constraint'].values())),fmt(s[k]['first_fill_local_process_electricity_with_losses_MJ'])) for k in doc['milestones']])
    par(f"² Each cell repeats the Mercury daughter bill. The separate surface-capacity sensitivity assumes full replacement every {g['lifetime_yr']} years and divides yearly material flow by the published mine, electrolysis-feed and local-forming capacities. It assumes continuous operation at those design rates, external precision imports and a fully equipped factory at time zero. The factory construction ore, transfer fleet, storage and service loads require separate sizing. A total for a buildable full-scale program remains undetermined. [Factory capacity](../mercury/out/mercury.json)")
    par('## Surface works, transport, receivers and engine')
    table(['Procurement or stock boundary','Net kg','Earth kg','Moon kg','Mercury kg','Known production MJ³'],
          [(s[k]['description'],fmt(s[k]['total_mass_kg']),*(fmt(s[k]['mass_by_source_body_kg'][b]) for b in BODIES[:3]),fmt(s[k]['known_production_energy_MJ'])) for k in
           ['one_industrial_generator','one_earth_pilot','earth_pilot_with_compute','stand_off_feeder','regional_space_example','wireless_baseline','engine_interface','moon_prospector','moon_pilot','moon_lifetime_procurement','moon_reference','moon_district','mercury_seed_freight','mercury_commissioned_founder','mercury_one_daughter','mercury_grown','mercury_firm','logistics_near','logistics_inner','campaign_fluids','dated_program']])
    par(f"³ The dated campaign includes {prog['total_launches']} launch events. The table adds actual itemized cargo and loaded fluids at each boundary. The pilot’s {fmt(data[LP]['mass_margin_kg'])} kg mass allowance and LOG’s {fmt(prog['unitemized_expansion_payload_kg'])} kg expansion capacity have no assigned parts. Lunar orbital fluid procurement includes the loaded fill, residual stock and transfer losses. Provider fleet dry manufacture is unitemized. LOG gives {fmt(prog['provider_mass_proxies']['earth_pad_kerolox_upper_bound_kg'])} kg as an upper bound on the two Falcon-family pad loads. The separate full-cargo envelope prices the unassigned lunar allowances if filled. Reusable vehicles have flight counts only. The conditional Mercury factory campaign is a separate alternative to four independent freighted workcells. [Flight mass and propellant](../logistics/out/logistics.json) · [Seed manifest](../logistics/out/seed_manifest.json)")
    table(['Dated launch role','Flights'],[(k,v) for k,v in prog['launch_roles'].items()])
    par('### Lunar operating phases')
    table(['Year from landing','Installed machines kg','New Earth hardware budget kg','Earth upkeep kg','Conditional Moon products kg','Local customer kWh'],
          [(x['start_year'],fmt(x['plant_mass_kg']),fmt(x['incremental_hardware_from_Earth_kg']),fmt(sum(x['recurring_imports_kg_yr'].values())),fmt(sum(x['conditional_local_receipt_by_product_kg_yr'].values())),fmt(x['named_wired_load_kWh_yr'])) for x in moon['phases']])
    par('The first pilot and each year of added material have separate part extensions. For locally cast lunar glass only, BOM assumes the product retains the bulk feed’s cation and oxygen ratios from the lunar model. One percent uncharacterized oxides and every unassayed bought assembly remain unresolved. Installed hardware is carried forward during operation. Local workshop receipts are hypothetical inspected parts. The 100 t reference and eight-block district are procurement alternatives. [Lunar phase ledger](../moon/out/moon.json) · [Lunar article weights](../moon/out/parts.json)')
    par(f"**Mercury.** Startup cargo includes {fmt(s['mercury_seed_freight']['total_mass_kg'])} kg from Earth. The founder retains its boot rack and finishes {fmt(book.catalog['mercury_deferred_stock'] and sum(x['total_mass_kg'] for x in book.catalog['mercury_deferred_stock']))} kg of local machine stock. The grown snapshot has {fmt(s['mercury_grown']['productive_mass_kg'])} productive kg, with {fmt(s['mercury_grown']['civil_moved_kg_separate'])} kg of excavation and thermal-store earthwork shown separately. Its purchasing contract is hypothetical. [Factory genealogy](../mercury/out/replication.json)")
    par(f"**Power network.** The selected host includes a four-metre electrical connection. The stand-off feeder weighs {fmt(s['stand_off_feeder']['total_mass_kg'])} kg. Receiver bays for Earth, Moon, Mercury and space, extra spacecraft buses and two candidate sources have first-fill bills in the catalog. No active wireless links or relays are assigned. The passive cap uses its own control power. The external station and coronal ports carry zero firm watts, and all conditional engine emitter and receiver hardware is uncommissioned. [Wireless hardware](../beaming/out/beaming.json) · [Engine demarcation](../architecture/out/engine_interface.json)")
    if 'pallet_witness' in s:
        w=s['pallet_witness']
        par(f"The newest COL option adds a {fmt(w['source_increment_kg'])} kg diffuse optical emitter and a {fmt(w['receiver_increment_kg'])} kg matched sensor receiver to an existing service pallet. It emits {fmt(w['emitted_W'])} W over a short fixed gap and has {fmt(w['commissioned_W'])} W commissioned. The industrial generator receives zero transmitter mass from this option. [Optional witness](../collector/out/wireless_host.json)")
    par('## Materials and resource constraints')
    par('These totals identify elements where the owner specifies weight fractions. The residual column preserves the full weight of unassayed polymers, electrolyte, electronics and purchased assemblies. Alloy and supplier certificates would be needed to finish these allocations. A zero entry for asteroid source mass means the design assigns it no material. All scenarios include four source-body accounts and element-by-body inventories in JSON.')
    names=['one_industrial_generator','one_earth_pilot','moon_pilot','mercury_one_daughter','dated_program',low]
    table(['Element or unresolved mass, kg',*names],[(el,*[fmt(s[k]['element_kg'].get(el,0)) for k in names]) for el in sorted(set.union(*(set(s[k]['element_kg']) for k in names)))]+[('Unresolved mass',*[fmt(sum(s[k]['unresolved_material_kg'].values())) for k in names])])
    refs=doc['scarcity']['earth_references']
    table(['Earth benchmark','Identified Earth demand at smallest milestone, kg','World reserve, kg','Demand / reserve','Evidence'],
          [(k,fmt(first['element_by_source_body_kg']['Earth'].get(k,0)),('> ' if 'lower_bound_reserve_kg' in v else '')+fmt(v.get('earth_reserve_kg',v.get('lower_bound_reserve_kg'))),('< ' if 'lower_bound_reserve_kg' in v else '')+fmt(first['element_by_source_body_kg']['Earth'].get(k,0)/v.get('earth_reserve_kg',v.get('lower_bound_reserve_kg'))),f"[USGS 2026 {v['chapter']}]({v['source']})") for k,v in refs.items()])
    par(f"Xenon in the smallest industrial first fill alone totals {fmt(first['element_kg'].get('Xe',0))} kg. At the historical {53000:,} kg/year worldwide output cited by NASA this is {fmt(first['element_kg'].get('Xe',0)/53000)} production-years. NASA estimates the entire atmosphere contains about 2 × 10¹² kg of xenon. The identified demand is **{fmt(first['element_kg'].get('Xe',0)/2e12)} times that inventory**, even before procurement losses. Byproduct Ga and In have production and capacity series without a comparable reserve denominator here. The III–V pilot uses both. [NASA xenon acquisition study]({P['other_sources']['Xe']}) · [USGS gallium]({P['other_sources']['Ga']}) · [USGS indium]({P['other_sources']['In']})")
    par(f"Mercury's shallow scenario contains {fmt(m['material_inventory']['planning_accessible_ore_kg'])} kg of ore. Its recoverable element estimates multiply that ore by assumed grade and recovery. Orbital spectroscopy measures surface chemistry. Connecting Ridge exploration has yet to delineate a project reserve. OSIRIS-REx sampled one asteroid and the project has chosen no asteroid supplier. Reserve denominators for these bodies remain unknown. [MESSENGER elemental measurements]({P['other_sources']['Mercury']}) · [USGS lunar resource assessment]({P['other_sources']['Moon']}) · [NASA returned samples]({P['other_sources']['asteroid']})")
    par(f"LOG’s dry module composition is itemized where its drawings provide materials. For storable propellant, the element ledger uses the dated LOG fluid split and molecular mass fractions. Hardware with undisclosed alloys, liners or chip content retains an unresolved mass. For a mixed-body optional assembly, the body split applies proportionally to each constituent unless the part supplier specifies a more detailed allocation. [LOG stage bill](../logistics/notes/cad_spec.md) · [NIST fuel chemistry]({P['other_sources']['MMH']}) · [NASA oxidizer grade]({P['other_sources']['MON']})")
    par('## Interface mismatches')
    table(['Interface','Upstream figure or boundary','Other figure or boundary','BOM treatment'],[(r['interface'],r['left'],r['right'],r['disposition']) for r in doc['interface_mismatches']])
    if doc['stale_peer_pins']:
        table(['Consumer','Input with different bytes','Pinned SHA-256 prefix','Read SHA-256 prefix'],[(p['consumer'],p['path'],p['consumer_sha256'][:12],p['read_sha256'][:12]) for p in doc['stale_peer_pins']])
        par('A fingerprint change can affect documentation or an unrelated field. Numeric comparisons above identify known engineering differences.')
    par('## Energy, verification and reproducibility')
    unit=s['one_industrial_generator']
    par(f"For one Mercury industrial generator, the model prices {fmt(unit['known_production_energy_MJ'])} MJ of production. The open procurement-energy line is {fmt(unit['unknown_production_energy_mass_kg'])} kg of xenon. Applying LOG’s generic 400 MJ/kg to this last line yields {fmt(unit['production_MJ_if_unpriced_mass_at_LOG_generic_rate'])} MJ for comparison. At the same boundary {fmt(sum(unit['unresolved_material_kg'].values()))} kg remains in unassayed material classes. These figures apply to one accepted design article before freight or rejection losses.")
    par('Purchased hardware uses the LOG 400 MJ/kg manufacturing trial. Lunar articles use the MOON 150 MJ/kg trial. Mercury local Al/glass and machine parts use the published process model, allocated per finished local kg while purchased material retains the Earth rate. Fluid production is an explicit sensitivity in params.yaml. Air-separation energy attributable to xenon is unknown. Its mass receives a null energy entry and causes the complete-case energy field to be null. Known-energy subtotals remain available. A separate sensitivity prices the missing mass at the same 400 MJ/kg generic procurement rate. Fuel combustion, electricity at the user, sunlight and mission propulsion energy use separate meters. Unknown composition carries its full mass in every balance. [Assumptions](params.yaml) · [Lunar process](../moon/notes/design.md) · [Logistics energy accounting](../logistics/calcs/services.py)')
    par('Run from the swarm directory with the project interpreter. The builder validates part extensions, material and source closure, stage loaded masses, counted launches, both generators’ projected irradiance and independent panel/rack heat balances. The archived input set preserves the final R2 owner files and their SHA-256 fingerprints. The live lunar interface advanced to R3 while COL was finishing. The archived lunar R2 interface matches the final COL peer copy and the previously recorded R2 SHA-256 exactly. The build uses the industrial and pilot R2 bills. Historical and diagnostic outputs remain in the input archive for comparison. [Final R2 inputs](inputs/round2.zip)')
    par('''```sh
../.venv-dyson/bin/python -B bom/calcs/bom.py
../.venv-dyson/bin/python -B bom/calcs/verify.py
```''')
    par('## Article index')
    table(['Article template','Rows','Unit assembly kg','Owner data'],[(k,len(rows),fmt(sum(r['total_mass_kg'] for r in rows)),', '.join(sorted({r['source'].split('#')[0] for r in rows}))) for k,rows in book.catalog.items()])
    par('The CSV supplies the part-by-part schedule, quantities in every scenario, materials, resolved element masses, source-body splits and production-energy extensions. Assemblies reused in two scenarios describe the same design under different purchasing boundaries. [Part schedule](out/bom.csv)')
    par('## Detailed parts by article')
    par('Each disclosure lists one copy of an article. Counts for complete milestones and procurement campaigns are extended in the CSV. Source percentages allocate the mass of the finished part. A blank drawing or supplier chemistry remains an open procurement field.')
    for key,rows in book.catalog.items():
        if not rows:continue
        par(f'<details><summary>{key} · {len(rows)} rows</summary>')
        table(['Subsystem / assembly','Part','Count','Unit kg','Total kg','Material','Origin by mass','Production MJ'],
              [(r['subsystem']+' / '+r['assembly'],r['part'],f"{r['count']:,} {r['count_unit']}",fmt(r['unit_mass_kg']),
                fmt(r['total_mass_kg']),r['material'],', '.join(f"{body} {frac:.2%}" for body,frac in r['source_body_mass_fraction'].items()),
                fmt(r['production_energy_MJ'])) for r in rows])
        par('</details>')
    return '\n'.join(out)
