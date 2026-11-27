"""Render the Phase A physical and commercial quantities from their published ledger."""
from report import ROOT, read, insert


def table(head,rows):
    return '\n'.join(['| '+' | '.join(head)+' |','|'+'|'.join(['---']*len(head))+'|']+
                     ['| '+' | '.join(map(str,row))+' |' for row in rows])


def main():
    j=read('industrial');m=read('moon');c=j['process_per_campus']
    r2,r3=(j['phases'][k]['reference_design'] for k in ('phase_2','phase_3'))
    d=ROOT/'notes/design.md';cad=ROOT/'notes/cad_spec.md';it=ROOT/'notes/iterations.md'
    f=r2['freight'];big=r3['freight'];h=r2['process_hours_per_campus_yr'];stocks=j['copy_required_stock_kg']
    names={'cast_glass':'Cast ceramic stock before port assignment','PV_laminate':'Accepted silicon laminates, including covers',
           'refined_6N_Si_after_fab':'6N Si available after charging deposition sources','mixed_FeSi_stock':'Mixed Fe–Si foundry stock',
           'Fe_equivalent_in_cast_stock':'Fe content in accepted cast stock','Al_equivalent_ingot':'Al content in accepted ingots',
           'Ti_equivalent_in_sponge':'Ti content in accepted sponge','instrument_grade_O2':'Clean oxygen at shop header'}
    rows=[]
    def row(name,unit,qualified,a,b):rows.append((name,unit,qualified,f'{a:,.2f}',f'{b:,.2f}'))
    for key,name,unit,scale in [('surface_installed_hardware_kg','Total assigned surface hardware, retained Phase 1 included','t',.001),
                    ('site_total_generation_kW','Installed local reference DC, retained Phase 1 included','MW',.001),
                    ('industrial_storage_pack_kWh','Industrial storage nameplate','MWh',.001),
                    ('raw_feed_kg_yr','Raw feed including first articles','t/yr',.001),
                    ('industrial_power_while_producing_kW','All process trains at rated work','MW',.001),
                    ('good_cell_area_m2_yr','Electrically accepted laminate area','m²/yr',1),
                    ('PV_cell_nameplate_added_W_yr','Annual new laminate output at 8% AM0','kW/yr',.001)]:
        row(name,unit,0,r2[key]*scale,r3[key]*scale)
    for key,name in names.items():row(name,'t/yr',0,r2['product_before_freight_kg_yr'][key]/1000,r3['product_before_freight_kg_yr'][key]/1000)
    row('Cast ceramic retained at surface after tender','t/yr',0,r2['glass_remaining_surface_kg_yr']/1000,r3['glass_remaining_surface_kg_yr']/1000)
    row('Cargo accepted at proposed cislunar depot','t/yr',0,f['reference_received_kg_yr']/1000,big['reference_received_kg_yr']/1000)
    insert(d,'MATURE_TOTALS',table(['Measure','Unit','Qualified today on Moon','Phase 2 reference','Phase 3 reference'],rows))
    mass=j['hardware_mass_by_system_kg'];power=c['power_kW']
    stations=[('Mine','400 kg/h unscreened split among five routes'),('MRE',f"{c['mre_oxygen_evolved_kg_h']:.3f} kg O₂/h evolved, before cleanup"),
              ('Carbon',f"{c['carbon_oxygen_evolved_kg_h']:.3f} kg O-equivalent/h before recovery"),('FFC',f"{c['product_kg_h']['Ti_equivalent_in_sponge']:.3f} kg/h accepted Ti content"),
              ('Alumina',f"{c['product_kg_h']['Al_equivalent_ingot']:.3f} kg/h accepted Al content"),
              ('Silicon',f"{c['gross_refined_Si_kg_h']:.3f} kg/h accepted 6N before fab"),
              ('Glass','65.600 kg/h cast before fab blanks'),('Fab',f"{c['fab_good_m2_h']:.3f} m²/h after electrical test"),
              ('Gas',f"{c['product_kg_h']['instrument_grade_O2']:.3f} kg/h combined after cleanup"),('Machine','Proof and trim for castings and molds')]
    insert(d,'MATURE_PLANTS',table(['Plant per campus','Equipment t','Operating kW','Reference capacity at handoff','Qualified lunar output'],[(k,f'{mass[k]/1000:.2f}',f'{power[k]:.2f}',v,'0') for k,v in stations]))
    op=j['nominal_year_per_campus'];ad=j['stress_runs_per_campus']; port=m['mass_driver']
    insert(d,'MATURE_TESTS',table(['One-campus test','Productive h/yr','Cold starts','Missing essential kWh','Minimum internal usable kWh'],[(name,v['hours'].get('processing',0),v['starts'],f"{v['unserved_essential_kWh']:,.2f}",f"{v['minimum_internal_kWh']:,.2f}") for name,v in [('Nominal',op),('Whole pump station isolated (25% area)',ad['loss_of_two_radiator_strings']),('180 cold panels',ad['initial_cold_panels']),('60 packs, one failed, compound',ad['initial_storage_compound']),('72 packs, one failed, compound',ad['intermediate_storage_compound']),('78 packs, one failed, compound',ad['compound']),('Uncapped work request',ad['extended_output'])]]))
    insert(d,'MATURE_FREIGHT',f"Each campus tenders {f['surface_tender_kg_yr']/1000:g} t/year. At assumed 90% receipt, Phase 3 delivers {big['reference_received_kg_yr']/1000:g} t/year. Its departure work is {big['departure_kWh_yr']/1000:,.1f} MWh/year, including {big['departure_conversion_loss_kWh_yr']/1000:.1f} MWh/year of conversion heat. The ordinary orbital acceptance store additionally needs {big['post_rendezvous_energy_kWh_yr']/1000:.2f} MWh/year. Its {big['post_rendezvous_depot_hardware_kg']/1000:.2f} t of hardware is outside the surface inventory. Flight interception, orbit matching and transfer onward remain unpriced. At COL's {port['element_specific_electric_W_kg']:.2f} W/kg, the 1 PW/year generating-capacity claim needs {port['kg_per_yr_for_PW_added_electric_per_year']:.3e} kg/year of generators accepted at destination. That equals **{big['capacity_multiple_for_PW_generator_equivalent']/1e6:.2f} million Phase 3 freight services**, or {big['capacity_multiple_for_PW_full_named_load_equivalent']/1e6:.2f} million for the complete COL host at its 100 kW named load. At the same 90% receipt the device-only scenario would draw {j['power_for_PW_claim_received_GW']:,.1f} GW of average departure electricity. Glass freight lacks the active cells, buses, electronics and host needed to earn that power.")
    cases=big['PW_by_collector_boundary']
    industrial=cases['Industrial Si localized reference']
    pw_table=table(['COL hardware boundary','Generator DC W/kg','Mass for 1 PW added gross DC (kg/yr)','Mass for 1 PW added at named load (kg/yr)','Phase 3 multiples, generator / named load','Departure GW for generator'],
                  [(k,f"{v['generator_DC_W_per_kg']:.2f}",f"{v['received_generator_kg_year']:.3e}",f"{v['received_generator_plus_host_kg_year']:.3e}",
                    f"{v['generator_capacity_multiple']/1e6:.2f} M / {v['named_load_capacity_multiple']/1e6:.2f} M",f"{v['average_departure_electric_GW_for_generator_increment']:,.1f}") for k,v in cases.items()])
    insert(d,'INDUSTRIAL_PW',pw_table+"\n\nThe industrial article uses Si at 0.65 AU, plus photon vanes and Mg propulsion. For the localized build, use its heavier recipe and the published grown host mass. Retaining the lighter article’s gross DC on the same aperture is a reference assumption. The Phase 3 Moon factory makes 4.39 MW/year of candidate surface laminates on its own process specification. It manufactures zero complete industrial COL articles in either phase. [Industrial generator](../../collector/out/industrial_generator.json) · [Localized recipe and system mass](../../collector/out/industrial_localization.json)")
    over=r2['single_new_cell_cohort_service']
    growth=table(['Net incoming copy hardware per year','Local Al/Fe parts · commissioned years','Buy Al/Fe parts · commissioned years'],
                 [[f'{v/1000:g} t',*[
                     ', '.join(map(str,j['growth_cases_incremental_import_kg_year'][str(v)+k]['new_campus_commission_years_within_25'])) or 'none'
                     for k in ('_local_metals','_import_metal_parts')]] for v in (0,50000,150000,500000)])
    insert(d,'MATURE_GROWTH',f"The first campus adds {(r2['surface_installed_hardware_kg']-m['weighed_allocation_kg'])/1000:.2f} t of hardware to Phase 1. At maturity, eligible locally formed parts total {r2['mature_local_substitution_kg']/1000:.2f} t per new campus. Their formation requires {stocks['Al']/1000:.2f} t Al, {stocks['Fe']/1000:.2f} t Fe and {stocks['glass_ceramic']/1000:.2f} t glass stock after dimensional and proof losses. With 30% of surplus reserved for other users, the parent has only {j['available_annual_construction_stock_after_orders_kg']['Al']/1000:.2f} t Al/year for construction. Buying finished metal parts accelerates expansion when freight is abundant. The remaining recipe uses the parent’s glass shop.\n\n"+growth+f"\n\nThe reference industrial bus supplies {op['generated_kWh']/1e6:.3f} GWh/year per campus. One year's new cell area could supply up to {over['first_year_useful_kWh_upper_bound']/1e6:.3f} GWh in its first year and {over['ten_year_useful_kWh_upper_bound']/1e6:.2f} GWh over ten years to a new daytime workshop. This upper bound assumes an available load, new wired supports, similar illumination and 1% annual degradation. Those new customers own their mounting, distribution and heat rejection. The present accepted customer energy is zero. Pricing the initial industrial hardware as fully imported at the retained LOG dedicated-flight energy allocation costs {r2['earth_freight_screen_initial_GWh_all_import']/1000:.2f} TWh. The nominal surface glass remaining could avoid up to {r2['annual_gross_avoided_freight_energy_GWh_if_surface_glass_displaces_imports']/1000:.2f} TWh/year only if it replaces those same Earth freight bookings. Neither a speculative order nor a cancelled fraction of a shared flight is a realized energy return.")
    cohort=table(['Procurement for same 439 kW daytime customer','10 yr reference GWh','Charged input GWh','Imported kg/kW','Years to positive return'],
                 [(key.replace('_',' '),f"{v['ten_year_reference_customer_GWh']:.2f}",f"{v['charged_input_GWh']:,.1f}",f"{v['imported_kg_per_new_kW']:.1f}",'None within 10' if v['years_to_energy_parity_within_service_life'] is None else f"{v['years_to_energy_parity_within_service_life']:.1f}")
                  for key,v in sorted(j['cell_cohort_procurement_trades'].items(),key=lambda item:item[1]['charged_input_GWh'])])
    w=j['mre_insert_wear_cases_h']['1000']
    insert(d,'MATURE_RETURN',cohort+f"\n\nAll four cases sell the same hypothetical daytime electricity. At dedicated-flight LOG energy allocation, imported 25% laminates need fewer new supports than 8% local cells. The incremental local case charges its fab upkeep, process feed and proportional Si/glass line electricity while a separate buyer carries the rest of the operating factory. The existing-campus co-product case charges the entire annual operating campaign and upkeep to the cells. The first-campus case additionally charges the incoming industrial hardware. All use an assumed 150 MJ/kg manufacturing allowance for newly installed field hardware and the designated initial campus if applicable. New field batteries, long-term field replacement and uncommitted downstream receivers are excluded. Qualified energy and commissioned growth today are zero.\n\nReference makeup per operating year is {sum(r2['imported_process_makeup_kg_yr'].values())/1000:.2f} t/campus. Over and above that, average bought machinery, short-lived hot inserts and planned service replacements are {r2['annual_wear_and_capital_replacement_import_allowance_kg']/1000:.2f} t/year. At 1,000 hot hours per wetted insert, allow {w['changes_per_year_mean']:.0f} insert swaps/year and {w['gross_Ir_facing_kg_yr']:.1f} kg gross iridium coating handled. At 90% recovery the fresh Ir requirement is {w['fresh_Ir_if_90pct_reclaimed_kg_yr']:.1f} kg/year. A halved life doubles those quantities. These assumed lives and the ability to reclaim coatings require a funded vendor and endurance test. These upkeep imports are separate from incremental construction cash flows.")
    def rows_for_bom(parts):
        return [[r['system']+' · '+r['article'],r['per_campus'],r['per_campus']*10,r['size_m'],r['materials'],f"{r['kg_each']:g}",f"{r['conditional_local_kg_each']:g}"] for r in parts]
    insert(cad,'MATURE_BOM',table(['Article','Phase 2 count','Phase 3 count','Dimensions, m unless annotated','Materials or contents','kg/unit','Candidate local kg/unit'],rows_for_bom(j['parts_per_campus'])))
    insert(cad,'DEPOT_BOM',table(['Receiving article','Phase 2 count','Phase 3 count','Dimensions, m','Materials or contents','kg/unit','Lunar kg/unit'],rows_for_bom(j['depot_parts_per_campus'])))
    insert(it,'MATURE_RECORD',f"The final peak process requires {sum(power.values()):,.2f} kW/campus. Phase 2/3 assigned ground masses are {r2['surface_installed_hardware_kg']/1000:,.3f}/{r3['surface_installed_hardware_kg']/1000:,.3f} t. The final 78-rack compound case retains {ad['compound']['minimum_internal_kWh']:.1f} kWh with {ad['compound']['hours'].get('processing',0):,} productive hours. Current localized industrial COL and accepted-freight normalization gives {industrial['generator_capacity_multiple']:.3e} Phase 3 equivalents per added generator PW/year. [Calculated industrial release](../out/industrial.json)")


if __name__=='__main__':main()
