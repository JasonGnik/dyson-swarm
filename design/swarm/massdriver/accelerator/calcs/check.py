"""Independent readback of the published tables. Abort on disagreement."""
import csv
import hashlib
import json
import math
from pathlib import Path

import pint
import yaml
ROOT=Path(__file__).resolve().parents[1]
SWARM=ROOT.parents[1]; OUT=ROOT/'out'
u=pint.UnitRegistry()
def data(f):return json.loads((OUT/f).read_text())
def rows(f):return list(csv.DictReader((OUT/f).open()))
def near(a,b): assert math.isclose(a,b,rel_tol=1e-8,abs_tol=1e-8),(a,b)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def main():
    r=data('review.json');proc=data('procurement.json')
    for name,digest in r['input_sha256'].items():
        assert sha(SWARM/name)==digest,name
    m=rows('integer_manifest.csv')
    for x in m:
        net=sum(float(x[k]) for k in ('product_kg','empty_rack_kg','indivisible_stage_kg','drum_tare_total_kg','magnesium_kg'))
        near(net,float(x['gross_kg']))
        near(math.log(net/(net-float(x['magnesium_kg'])))*24,13)
    batches=rows('common_destination_batches.csv')
    by_age={int(x['age_yr']):sum(int(b['customers']) for b in batches if b['age_yr']==x['age_yr']) for x in m}
    assert set(by_age.values())=={18} and len(batches)==33
    h=r['thermal']
    near(45-45*.55-r['route']['parking_cargo_energy_MJ_kg'],h['unattributed_in_old_partition_MJ_kg'])
    cool=rows('radiator_design.csv')
    for row in cool:
        if int(row['sink_K'])==330:
            flow=float(row['flow_kg_s'])*u.kg/u.s
            near((flow*10*u.K*2000*u.J/u.kg/u.K).to('kW').magnitude,float(row['cassette_signed_kW']))
        if int(row['sink_K'])==400:
            assert float(row['cassette_signed_kW'])<0 and float(row['working_t_yr'])==0
    for x in rows('site_fleet.csv'):
        cap=float(x['working_t_yr']);demand=float(x['t_yr'])
        if cap:
            count=int(x['blocks_including_one_spare'])
            assert (count-2)*cap < demand <= (count-1)*cap
    capital=rows('capital_reconciliation.csv')
    near(sum(float(x['mass_kg']) for x in capital),8344000)
    near(sum(float(x['mass_kg']) for x in capital[:-1]),proc['ledger_itemized_kg'])
    near(sum(float(x['earth_kg']) for x in capital[:-1]),4*(proc['pallet_kg']-proc['pallet_local_each_kg']))
    near(proc['cassette_modeled_dry_kg']+proc['remaining_panel_allocation_kg']+proc['imported_fluid_kg'],400)
    for x in rows('moon_outages.csv'):
        near(float(x['received_during_outage_kg'])+float(x['held_upstream_kg']),36000)
    near(530*4.8,r['moon']['additional_tray_allowance_kg'])
    assert proc['constrained_cases'][0]['whole_four_visit_sets']==12
    assert proc['constrained_cases'][1]['whole_four_visit_sets']==11
    report=dict(status='PASS',inputs_matched=len(r['input_sha256']),four_visit_ages=list(by_age),
        tested_radiator_cases=len(cool),tested_fleet_cases=len(rows('site_fleet.csv')),
        itemized_capital_rows=len(capital)-1,common_destination_stages=len(batches),
        common_destination_gross_t=sum(float(x['gross_kg']) for x in batches)/1000,
        source_files={str(f.relative_to(ROOT)):sha(f) for f in [ROOT/'params.yaml',*sorted((ROOT/'calcs').glob('*.py'))]})
    (OUT/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['status'])
if __name__=='__main__':
    main()
