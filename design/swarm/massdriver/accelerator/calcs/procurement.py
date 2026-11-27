"""Separate capital, flight consumables, the utility allocation, and unpriced work."""
import csv
import json
import math
from review import ROOT, SWARM, OUT, load, csvout, p

CAD=SWARM.parent/'cad/v4/massdriver/exports'

def parts(which):
    return json.loads((CAD/f'{which}_bom.json').read_text())

def grouped_local(b):
    return sum(x['total_kg'] for x in b['components'] if x['mercury_bulk_candidate'])

def main():
    service=load('massdriver/out/blk1_service.json')
    constrained=service['constrained_operation']
    ref=load('mercury/out/mercury.json')['reference']['customer_energy']['regional']
    integer=list(csv.DictReader((OUT/'integer_manifest.csv').open()))
    cooling=list(csv.DictReader((OUT/'radiator_design.csv').open()))
    panel=parts('radiator_cassette')
    pallet=parts('transfer_pallet')
    updated=[r for r in cooling if int(r['channels'])==p['cassette']['revised_channels']]
    fluid=float(updated[0]['coolant_inventory_kg'])
    skin=grouped_local(panel)
    purchased_dry=panel['geometric_kg']-skin
    unspecified=400-panel['geometric_kg']-fluid
    assert unspecified>0
    rows=[]
    for row in pallet['components']:
        for where in ('Mercury surface','Mercury parking berth'):
            rows.append(dict(account='8,344 t capital',location=where,part=row['part'],material=row['material'],
                             count=2*row['count'],unit_kg=row['unit_kg'],mass_kg=2*row['total_kg'],
                             earth_kg=0 if row['mercury_bulk_candidate'] else 2*row['total_kg']))
    footings=parts('surface_spreaders')
    for row in footings['components']:
        rows.append(dict(account='8,344 t capital',location='Mercury surface',part=row['part'],material=row['material'],
                         count=2*row['count'],unit_kg=row['unit_kg'],mass_kg=2*row['total_kg'],earth_kg=0))
    residual=service['inventory']['unitemized_procurement_kg']-sum(r['mass_kg'] for r in rows)
    rows.append(dict(account='8,344 t capital',location='unassigned',part='Unresolved balance',
                     material='unknown',count=1,unit_kg=residual,mass_kg=residual,earth_kg=None))
    csvout('capital_reconciliation.csv',rows)
    base=constrained['steady_annual_earth_product_t']/constrained['attempts_per_nonempty_service_age_yr']
    increases=0
    for new,old in zip(integer,ref['manifest_by_service_age'],strict=True):
        stage=float(new['drum_tare_total_kg'])+float(new['indivisible_stage_kg'])
        increases+=.5*(stage-old['stage_dry_kg'])+.1*(float(new['empty_rack_kg'])-old['packaging_kg'])
    per_four=base+increases/1000
    sensitivities=[]
    for frac in (0,1):
        earth=fluid+purchased_dry+frac*unspecified
        delta=(earth-40)*800/1000
        renewal=delta/constrained['port_replacement_period_yr']
        budget=constrained['available_for_products_earth_t']-renewal
        n=math.floor(budget/per_four)
        gross_per_set=sum(float(i['gross_kg']) for i in integer)/1000
        sensitivities.append(dict(other_panel_mass_earth_fraction=frac,earth_kg_each=earth,
            first_site_reclassified_local_to_import_t=delta,extra_renewal_t_yr=renewal,
            remaining_earth_product_t_yr=budget,whole_four_visit_sets=n,
            expected_new_pairs_yr=n*ref['manifest_by_service_age'][0]['acceptance'],
            annual_gross_t=n*gross_per_set))
        assert n*per_four <= budget < (n+1)*per_four
    fleet=[]
    for r in updated:
        cap=float(r['working_t_yr'])
        for key in ('first_district_t','R3_peak_t_per_district_year'):
            demand=service['port'][key]
            count=1+math.ceil(demand/cap) if cap else None
            fleet.append(dict(sink_K=r['sink_K'],fixed_regional_demand=key,t_yr=demand,
                              working_t_yr=cap,blocks_including_one_spare=count,
                              added_utility_t_vs_six=276*max(0,count-6) if count else None))
    csvout('site_fleet.csv',fleet)
    out=dict(pallet_kg=pallet['geometric_kg'],pallet_local_each_kg=grouped_local(pallet),
             ledger_itemized_kg=4*pallet['geometric_kg']+2*footings['geometric_kg'],ledger_unresolved_kg=residual,
             cassette_modeled_dry_kg=panel['geometric_kg'],cassette_bulk_local_kg=skin,
             imported_fluid_kg=fluid,remaining_panel_allocation_kg=unspecified,
             incremental_imported_dry_support_per_four_visits_kg=increases,
             old_import_t_per_four_visits=base,new_import_t_per_four_visits=per_four,
             constrained_cases=sensitivities)
    (OUT/'procurement.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))

if __name__=='__main__':
    main()
