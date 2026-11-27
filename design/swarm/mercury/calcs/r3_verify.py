"""Independent dimensional and flow checks of the two published R3 columns."""
import hashlib
import math
from pathlib import Path
import json
from round3 import BASE,write
from model import C,Q_
def verify():
    def load(name):return json.loads((BASE/'out'/name).read_bytes())
    doc=load('mercury.json');hist=load('reference_history.json')['annual'];r=doc['reference'];q=doc['qualified_today'];p=r['reference_parameters']
    results={}
    def test(name,passed,detail=None):
        if not passed:raise AssertionError((name,detail))
        results[name]=detail if detail is not None else True
    def eq(a,b):return math.isclose(a,b,rel_tol=2e-10,abs_tol=1e-6)
    path=BASE/'out'/q['archive'];old=json.loads(path.read_bytes())
    test('frozen bytes and R2 results',hashlib.sha256(path.read_bytes()).hexdigest()==q['sha256'] and old['firm']==q['accepted'] and old['dated_energy_and_manifests']==q['earth_freighted_r2'])
    test('qualified capture',not any(q['accepted']['captured_power_W']) and all(v is None for v in q['qualified_timeline'].values()))
    test('published boundaries',doc['revision']=='r3' and all(x in doc for x in ['reference','qualified_today']) and 'factory_mass_kg' not in doc)
    support=sum(x['count_per_group']*x['each_kg'] for x in r['base_district']['support_parts'])
    a=r['article'];pack=a['package_source'];pkg_per=pack['packaging_kg']/pack['rack_count']
    test('rack static gross',all(1.18*mass/count+pkg_per<=pack['shipping_mass_limit_kg_per_rack'] for mass,count in [(a['industrial_generator_wet_kg'],a['reference_generator_racks']),(a['host_kg'],a['reference_host_racks'])]))
    test('rack total',eq(pack['gross_cargo_mass_kg'],pack['packaging_kg']+a['industrial_generator_wet_kg']+a['host_kg']) and a['certified_acceleration_limit'] is None)
    for c,f in r['selected_districts'].items():
        mass=900*100000+100*support+f['power_park_count']*sum(qty*m for _,qty,m,*_ in f['power_park_parts'])+f.get('clean_works_kg',0)
        test(c+' district inventory',eq(mass,f['district_kg']) and eq(f['local_content_kg']+f['nonlocal_kg'],mass) and f['local_fraction']>=old['local_replica_mass_closure'])
    sigma=C.sigma_SB;tr=r['terminal']
    flux=(.88*sigma*(Q_(380,'K')**4-Q_(270,'K')**4)).to('W/m^2').magnitude
    area=(Q_(tr['operating_heat_MW'],'MW')/Q_(flux,'W/m^2')).to('m^2').magnitude
    test('ground heat',eq(area,tr['required_one_sided_port_m2']) and 0<area<tr['dedicated_installed_one_sided_m2'])
    annual=(Q_(tr['annual_cargo_kg'],'kg')*Q_(tr['terminal_price_MJ_kg'],'MJ/kg')).to('MWh').magnitude
    test('terminal annual bus',eq(annual,tr['annual_bus_MWh']))
    for c,s in {**r['customer_energy'],**r['transport_trades']}.items():
        for v in s['manifest_by_service_age']:
            x=v['article'];age=v['age_yr'];pref=c+' '+str(age)
            test(pref+' mass',eq(sum(x['chemistry_kg'].values()),x['mass_kg']) and eq(x['local_kg']+x['regional_kg'],x['mass_kg']) and eq(v['surface_departure_cargo_kg'],x['mass_kg']+v['stage_dry_kg']+v['packaging_kg']+v['cruise_propellant_kg']))
            exhaust=Q_(32 if s['transfer_propellant']=='Xe' else 24,'km/s')
            ep=(.5*Q_(v['cruise_propellant_kg'],'kg')*exhaust**2/(.6 if s['transfer_propellant']=='Xe' else .40)).to('MJ').magnitude
            test(pref+' deep-space electric',eq(ep,v['SEP_MJ']))
            cost=(Q_(v['local_factory_and_terminal_MJ']+v['specialty_and_gas_production_MJ']+v['regional_delivery_MJ']+ep,'MJ')/v['acceptance']).to('GWh').magnitude
            test(pref+' all-in input',eq(cost,v['expected_total_GWh']))
        out=sum(x['delivered_GWh'] for x in s['age_history']);total=sum(v['expected_total_GWh'] for v in s['manifest_by_service_age'])
        test(c+' customer account',eq(out-total,s['lifetime_net_GWh']))
        test(c+' cruise energy in a steady portfolio',sum(x['SEP_MJ']/x['acceptance'] for x in s['manifest_by_service_age'])<=s['cruise_available_MJ_per_new_accepted_start'])
    for m in r['milestones']:
        n=math.ceil((m['fraction']*C.L_sun/Q_(a['intercept_W'],'W')).to('').magnitude)
        test('aperture '+str(m['fraction']),n==m['active_pairs_required'] and eq((n*Q_(a['industrial_generator_wet_kg'],'kg')/C.mercury_mass).to('').magnitude,m['generator_fraction_Mercury']))
    for c,runs in r['growth'].items():
        for tag,g in runs.items():
            rows=hist[c+'_'+tag];peak=max(x['captured_fraction'] for x in rows)
            test(c+' feasibility '+tag,g['minimum_relative_resource_slack']>=-1e-9 and eq(peak,g['peak_capture']))
            test(c+' finite cohorts '+tag,all(x['active_pairs']>=0 and eq(x['active_pairs']*a['intercept_W'],x['captured_power_W']) for x in rows))
            if g['land_and_ore_caps']:
                reserve=old['material_inventory']['planning_accessible_ore_kg']
                test(c+' finite reserve '+tag,max(x['processed_ore_kg'] for x in rows)<=reserve*(1+1e-10) and max(x['districts'] for x in rows)<=g['max_developed_sites']+1e-5)
            for frac,yr in g['dates'].items():
                actual=next((x['year'] for x in rows if x['captured_fraction']>=float(frac)),None)
                test(c+' first crossing '+tag+' '+frac,actual==yr)
        g=runs[str(r['selected_doubling_years'][c])+'yr_unconstrained']
        test(c+' growing fleet returns',eq(g['calendar_mean_load_GWh_per_current_annual_start']-g['calendar_service_inputs_GWh_per_current_annual_start']-g['reinvestment_GWh_per_new_service_pair'],g['contemporaneous_fleet_net_GWh_per_current_annual_start']) and g['contemporaneous_fleet_net_GWh_per_current_annual_start']>0)
    hashes={f:(hashlib.sha256((BASE.parent/f).read_bytes()).hexdigest()==v) for f,v in doc['input_sha256'].items()}
    out=dict(revision='r3',checks_passed=len(results),results=results,current_peer_bytes=hashes,adopted_physical_SHA256=r['source_contract_fingerprint'])
    write('r3_checks.json',out);return out
if __name__=='__main__':print(verify()['checks_passed'],'R3 checks passed')
