"""Refresh calculated tables in the Moon handoff after running model.py."""
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT/'out'/(name+'.json')).read_text())


def insert(path,tag,body):
    begin=f'<!-- {tag} -->'
    end=f'<!-- /{tag} -->'
    source=path.read_text()
    assert source.count(begin)==1
    section=begin+'\n\n'+body.strip()+'\n\n'+end
    path.write_text(re.sub(re.escape(begin)+'(?:.*?'+re.escape(end)+')?',lambda _:section,source,count=1,flags=re.S))


def main():
    m=read('moon');t=read('trades');b=read('balances');parts=read('parts')['parts']
    design=ROOT/'notes/design.md';cad=ROOT/'notes/cad_spec.md';iteration=ROOT/'notes/iterations.md'
    order=['prospector','process pilot','100t reference','eight-block district','four-rack prospector (fault failed)']
    costs={r['case']:r for r in m['service_rankings'] if r['years']==20}
    rank=['| Case | Conditional 20-year load MWh | Lifetime landed t | Imported kg per commissioned kW | Delivered/input energy | Years to positive full energy return | Commissioned growth |',
          '|---|---:|---:|---:|---:|---|---:|']
    for name in order:
        r=costs[name]
        rank.append(f"| {name} | {r['conditional_lifetime_useful_kWh']/1000:,.0f} | {r['landed_imports_kg']/1000:,.2f} | {r['imports_kg_per_commissioned_kW']:,.0f} | {r['EROI_with_freight']:.6f} | None within 20 yr | 0/yr |")
    d=m['pilot_incremental_freight'];net=-d['net_imported_kg_after_displacement'];lab=costs['process pilot']
    rank+=['',f"The dedicated LOG pilot estimates {d['LOG_pilot_launches']} launches at {d['LOG_inputs_GWh_per_launch']:.2f} GWh input each for {d['LOG_pilot_landed_t']:g} t landed. That allocates {d['LOG_allocated_MJ_per_landed_kg']:,.0f} MJ/kg. Even with free freight, electricity-only parity for the process pilot requires manufacturing below {lab['maximum_embodied_plus_freight_MJ_kg_for_parity']:.1f} MJ/kg. Five- and ten-year runs, including the initial half year, are in the trade ledger.",
           '',f"Compared with the seven-rack prospector, the process pilot imports an additional {d['extra_pilot_landed_kg']/1000:.2f} t through year 20. The test workload needs at least **{d['required_receipts_kg_per_full_operating_year']:,.0f} kg/year** of accepted displacement for landed-mass parity. The full order gives {d['received_parts_kg_if_all_gates_pass']/1000:.2f} t of replacements, earning {net/1000:.2f} t net avoided imports. First positive cumulative displacement occurs in year {d['first_positive_year']}, sustained through retirement from year {d['sustained_positive_from_year_through_20']}. These are avoided kilograms. They are excluded from electricity return. Buying only half the order leaves an import premium of {(d['extra_pilot_landed_kg']-.5*d['received_parts_kg_if_all_gates_pass'])/1000:.2f} t. An existing 24-paver working surface cannot establish a 72-paver annual order. An expanding surface customer or measured replacement demand is necessary."]
    insert(design,'RANK','\n'.join(rank))
    stock=['| Target share of eligible stock | Ballast material | Whole accepted local t / 100 t daughter | Required imported t | Robot h before checkout | Commission years at hypothetical 10 t/year | Funded copies |',
           '|---:|---|---:|---:|---:|---|---:|']
    for r in t['daughter_closure']:
        years=', '.join(map(str,r['hypothetical_10t_yr_funded_commission_years'])) or 'none'
        stock.append(f"| {r['target_fraction_of_eligible']:.0%} | {r['ballast_design']} | {100*r['all_daughter_mass_fraction']:.3f} | {r['required_import_kg']/1000:.3f} | {r['required_robot_h']:,.1f} | {years} | 0 |")
    stock+=['','This independent 25-year expansion sensitivity buys surge operation, keeps one parent workshop supplied and extends its service through year 25. Its hypothetical 10 t/year is earmarked exclusively for daughter components. The 20-year selected pilot retires with zero daughters. A future operator must separately procure parent life extension and maintenance.']
    insert(design,'CLOSURE','\n'.join(stock))
    f=m['mass_driver']
    insert(design,'PW',f"At the current COL generator DC rating of **{f['element_specific_electric_W_kg']:.2f} W/kg**, adding 1 PW/year requires **{f['kg_per_yr_for_PW_added_electric_per_year']:.3e} kg/year** of generators. That is {f['capacity_multiples_for_PW']/1e6:.2f} million times the 120 t/year comparison and **{f['grid_GW_mean_for_PW_rate']:.1f} GW** average departure electricity. At the collector and host's 100 kW named-load interface the required complete delivered hardware rises to **{f['complete_generator_and_host_kg_per_yr_for_PW_at_named_load']:.3e} kg/year**. The lunar plant has zero qualified orbital cargo. Momentum transfer, assembly losses, lifetime replacements and transport to the operating location would add requirements.")
    schedule=['| Assembly and article | Qty | Dimensions in m unless stated | Material or contents | kg each | kg total |','|---|---:|---|---|---:|---:|']
    for r in parts:
        schedule.append(f"| {r['assembly']} · {r['part']} | {r['count']} | {r['dimensions_m']} | {r['material_or_contents']} | {r['kg_each']:g} | {r['kg_total']:g} |")
    schedule+=['',f"Total allocated hardware **{sum(r['kg_total'] for r in parts):,.0f} kg**. The 28 t landing allowance includes 1,623 kg reserve. [Site drawing](../out/layout.png) · [Cell section](../out/plant_section.png)"]
    insert(cad,'BOM','\n'.join(schedule))
    if m['revision']=='r2' and '<!-- RELEASE -->' in iteration.read_text():
        insert(iteration,'RELEASE',f"The final same-load downselect charges {d['LOG_allocated_MJ_per_landed_kg']:,.0f} MJ/kg on the dedicated flight allocation, gives {net/1000:.2f} t net avoided landed cargo only at full customer uptake, and needs {d['required_receipts_kg_per_full_operating_year']:,.0f} kg/year to match the seven-rack prospector. Current COL is {f['element_specific_electric_W_kg']:.2f} W/kg, corresponding to {f['kg_per_yr_for_PW_added_electric_per_year']:.3e} kg for each added PW. All five supplying interfaces reported r2. Normalized consumed-field digests, phase manifests and separate qualified quantities are in the [release](../out/moon.json).")


if __name__=='__main__':
    main()
    if read('moon')['revision']=='r3':
        from mature_report import main as render_mature
        render_mature()
