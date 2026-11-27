"""Independent checks from published JSON. Fails on missing attribution or non-closed balances."""
import math
import hashlib
import json
from pathlib import Path
from scipy.constants import physical_constants
import model as prior
from round2 import write

BASE=Path(__file__).resolve().parents[1]
def read(name):return json.loads((BASE/'out'/name).read_bytes())
def verify():
    Q=prior.Q_
    b=read('parts.json');d=read('mercury_r2.json') if (BASE/'out/mercury_r2.json').exists() else read('mercury.json');r=read('replication.json')
    p=d['plant_recipe_per_100t'];rec=r['central'];tests={}
    def check(name,ok,**info):
        assert ok,(name,info)
        tests[name]=info or {'pass':True}
    def close(a,b):return math.isclose(a,b,rel_tol=1e-8,abs_tol=1e-6)
    check('seed mass',close(sum(x['count']*sum(z['kg_per_machine'] for z in x['children']) for x in b['seed_hardware']),100000))
    machine_wear=b['wear_by_SKU'];check('wear identities',len(set(x['kit'] for x in machine_wear.values()))==40)
    check('individual local mass',close(sum(x['count']*z['kg_per_machine'] for x in b['seed_hardware'] for z in x['children'] if z['material']!='P')/100000,b['eligible_local_mass_fraction']))
    for el,grade in prior.grade.items():
        accounted=p['mixed_tailings_by_element_kg'][el]+p['shop_input_kg'].get(el,0)+(p['electrolytic_O2_kg'] if el=='O' else 0)
        check('feed balance '+el,close(accounted,p['feed_kg']*grade))
    F=Q(physical_constants['Faraday constant'][0],'coulomb/mol')
    anodic=(Q(p['electrolytic_O2_kg'],'kg')/Q(.031998,'kg/mol')*4*F/.70).to('coulomb').magnitude
    current=(Q(anodic,'coulomb')/(Q(p['feed_kg'],'kg')/Q(130,'kg/hour'))).to('ampere').magnitude
    check('current shared',close(current,p['current_A_at_130kg_h']) and close(anodic,p['charge_C']),current_A=current)
    check('normalized captured oxygen',close(p['contained_O2_before_assay_kg']+p['uncollected_O2_kg'],p['electrolytic_O2_kg']))
    for name in ('normal','hot_contaminated','clear_ridge','LOG_85N_reference'):
        s=d['site'][name];avg=Q(sum(s['productive_hours_by_cycle_day'])/176/24*550,'kW').to('W').magnitude
        check('thermal dispatch '+name,abs(avg-s['mean_process_W'])<1 and min(s['productive_hours_by_cycle_day'])>=0)
    check('worst thermal sink',d['site']['hot_contaminated']['productive_h_yr']==0)
    boot=d['bootstrap']
    check('survival at doubled leakage',boot['tested_gap_days']<boot['double_leak_endurance_days'] and boot['remaining_usable_MJ_after_test']>0)
    for key in ('conditional_bootstrap','missed_second_rack'):
        f=d[key];check('startup '+key,sum(x['net_kg'] for x in f['manifest'])==f['landed_kg'] and close(sum(x['deferred_stock_kg'] for x in f['deferred_local_stock']),10000) and f['minimum_productive_h']<=f['available_h'])
    check('missing rack delays',d['missed_second_rack']['commission_year']>d['conditional_bootstrap']['commission_year'])
    for k,x in rec['stock_balance_by_SKU'].items():
        check('SKU '+k,x['received']==x['issued']+x['expired']+x['remaining'] and min(x.values())>=0)
    check('last receipt ceiling',max(map(int,rec['receipts_by_SKU']))==2109)
    accepts={e['factory']:e for e in rec['genealogy'] if e['event'].startswith('accepted') or e['event']=='seed ready'}
    check('parent chain',all(x['parent'] is None or accepts[x['parent']]['year']<x['year'] for x in accepts.values()) and 2 in accepts)
    check('assembly failure stops genealogy',r['failed_yield_test']['first_granddaughter_acceptance'] is None and r['missing_spindle_kit']['first_granddaughter_acceptance'] is None)
    check('subcritical recovery',d['feed_recovery_stress'][-1]['first_granddaughter'] is None)
    check('firm annual arrays',all(len(d[k])==len(d['calendar_year']) and not any(d[k]) for k in ['captured_fraction_L_sun','captured_power_W','collector_elements_produced_per_year','factory_mass_kg']))
    sunlight=Q(prior.LS,'W')
    for target in d['targets']:
        n=math.ceil((sunlight*target['capture_fraction']/Q(d['physical_inputs']['collector']['P_sun_intercepted_W'],'W')).to('').magnitude)
        check('geometry '+str(target['capture_fraction']),n==target['ideal_units'] and close(target['installed_kg'],n*d['generator_recipe']['mass_kg']))
    contract=d['target_product_boundaries']['industrial_targets']
    for target in d['industrial_targets']:
        n=math.ceil((sunlight*target['capture_fraction']/Q(contract['first_interception_W'],'W')).to('').magnitude)
        check('industrial geometry '+str(target['capture_fraction']),n==target['ideal_units'] and close(n*contract['installed_wet_kg'],target['installed_kg']))
    check('recharge at both latitudes',all(v['all_recharges_fit'] for v in d['bootstrap_cycles'].values()))
    e=d['dated_energy_and_manifests'];cs=d['owned_freight_terminal']['optional_manifest']
    check('paid orbital stock',all(v['receipt_kg']+rec['proposed_receipts_kg_by_year'].get(str(v['year']),0)<=10000+.001 for v in cs['annual']))
    check('matched load accounts',all(close(x['load_GWh']-x['accepted_total_cost_GWh'],x['net_GWh']) for x in [*e['surface_at_LOG_cost'],*e['orbital_at_LOG_cost']]))
    check('realized power bounded',d['qualified_mercury_to_ring_service_kg_yr']==0 and d['existing_field_preheater']['incremental_generated_GWh']==0)
    # Source-dependent digest dates are displayed rather than imposing a lock on peer writers.
    live={n:hashlib.sha256((BASE.parent/n).read_bytes()).hexdigest()==v for n,v in d['peer_document_sha256'].items()}
    result=dict(revision='r2',passed=len(tests),tests=tests,document_hash_current=live,physical_interface_sha256=d['physical_interface_sha256'])
    write('checks.json',result);return result
if __name__=='__main__':print(verify()['passed'],'checks passed')
