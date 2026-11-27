"""Independent checks on the published files and the five live interfaces."""
import math
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'calcs'))
from swarm_common import Q_,load_params
from model import peers,publish
from report import read


def main():
    m=read('moon'); b=read('balances'); t=read('trades'); parts=read('parts')
    op=b['nominal'];p=load_params(ROOT/'params.yaml');f=b['faults'];hw=b['hardware']
    metrics={}
    def close(name,a,b,absolute=1e-6):
        assert math.isclose(a,b,abs_tol=absolute,rel_tol=1e-10),(name,a,b)
        metrics[name]={'recomputed':a,'published_or_expected':b}
    def holds(name,expected):
        assert expected,name
        metrics[name]=True
    close('pilot kg',sum(x['count']*x['kg_each'] for x in parts['parts'])+m['unassigned_mass_margin_kg'],m['seed_mass_kg'])
    close('robust prospector kg',sum(x['count']*x['kg_each'] for x in parts['prospector_parts']),14159)
    close('freight manifest kg',m['seed_mass_kg'],m['peer_inputs']['logistics']['fields']['earth_to_moon']['pilot']['net_t']*1000)
    flow=b['annual_products']
    close('raw feed and films kg',sum(flow['outputs_kg_yr'].values()),flow['raw_feed_kg_yr']+flow['imported_film_kg'])
    close('accepted products kg',sum(x['unit_kg']*x['accepted_units_if_tests_pass'] for x in flow['local_buyer'].values()),
          flow['conditional_displaced_landed_kg_yr'])
    close('bus energy kWh',sum(op['loads_kWh'].values())+op['curtailed_kWh'],op['generated_kWh'])
    close('initial to final battery kWh',9*140*.85*.80+op['loads_kWh']['pack_charge_input']*.94-op['critical_from_battery_kWh']/.95,op['end_pack_kWh'])
    close('served science kWh',(Q_(8,'kW')*Q_(op['customer_h'],'h')).to('kWh').magnitude,op['loads_kWh']['accepted_assay_bus'])
    close('pressure shell kg',(4*math.pi/3*(Q_(.805,'m')**3-Q_(.8,'m')**3)*Q_(2700,'kg/m^3')).to('kg').magnitude,hw['gas_vessel']['wall_kg'])
    oxygen=(Q_(50,'A')*Q_(.031998,'kg/mol')*.45*.88/(4*Q_(96485.33,'C/mol'))).to('kg/h')
    close('instrument oxygen kg',(oxygen*Q_(op['productive_h'],'h')).to('kg').magnitude,flow['outputs_kg_yr']['measured_O2_at_instrument'])
    close('MRE short gap voltage V',(Q_(25,'A')*Q_(.008,'m')/(Q_(15,'S/m')*Q_(.008,'m^2'))+Q_(2.95,'V')).to('V').magnitude,hw['mre']['voltage_by_S_m']['15'])
    for name in ('cold','warm'):
        holds(name+' failed tile capacity exceeds peak',hw['thermal'][name]['failed_tile_capacity_kW']>op[name+'_peak_kW'])
    holds('off-axis cap light forces instrument hold',b['review_checks']['cap_offaxis_failed_cold_tile_capacity_kW']<8)
    holds('three battery variants distinguish failure, near-empty and retained reserve',
          f['retired_seven_rack_design']['essential_unserved_kWh']>0 and
          f['retired_eight_rack_design']['minimum_pack_kWh']<10 and f['compound_Nminus1']['minimum_pack_kWh']>100)
    holds('black start must earn recovery',f['blackstart_required']['first_loss_h'] is not None and
          f['blackstart_required']['productive_h']<f['supervised_restart']['productive_h'] and f['supervised_restart']['supervised_recoveries']>0)
    close('no funded daughter additions',sum(len(v['confirmed_commissioned_years']) for v in t['daughter_closure']),0)
    holds('finite assembly time after receipt',all((not v['hypothetical_10t_yr_funded_commission_years']) or
          v['hypothetical_10t_yr_funded_commission_years'][0]>=math.ceil(v['required_import_kg']/10000)+math.ceil(v['required_robot_h']/450)
          for v in t['daughter_closure']))
    holds('all phases zero external purchases and freighting',all(v['phased_external_power_purchased_W']==0 and sum(v['confirmed_delivered_kg_yr'].values())==0 for v in m['phases']))
    ranks={v['case']:v for v in m['service_rankings'] if v['years']==20}
    r=ranks['process pilot'];d=m['pilot_incremental_freight']
    close('phase and rank import totals kg',sum(sum(v['recurring_imports_kg_yr'].values())+v['incremental_hardware_from_Earth_kg'] for v in m['phases']),r['landed_imports_kg'])
    close('phase 20y service kWh',sum(v['named_wired_load_kWh_yr'] for v in m['phases']),r['conditional_lifetime_useful_kWh'])
    close('lifetime input/output ratio check',r['conditional_lifetime_useful_kWh']*3.6/(r['landed_imports_kg']*(p['procurement']['embodied_MJ_kg']+d['LOG_allocated_MJ_per_landed_kg'])),r['EROI_with_freight'])
    close('comparative lifetime mass kg',sum(sum(v['conditional_local_receipt_by_product_kg_yr'].values()) for v in m['phases'])-r['landed_imports_kg']+ranks['prospector']['landed_imports_kg'],-d['net_imported_kg_after_displacement'])
    driver=m['mass_driver'];sp=m['peer_inputs']['collector']['fields']['specific_power_W_kg']
    close('annual mass for PW kg/year',(Q_(1,'PW')/Q_(sp,'W/kg')/Q_(1,'yr')).to('kg/yr').magnitude,driver['kg_per_yr_for_PW_added_electric_per_year'])
    holds('current peer fingerprints',m['peer_inputs']==peers())
    holds('five versioned physical supplier interfaces',len(m['peer_inputs'])==5 and all(v['revision'] for v in m['peer_inputs'].values()))
    mature=read('industrial');proc=mature['process_per_campus'];ops=mature['nominal_year_per_campus']
    holds('reference interface revision',m['revision']==mature['revision']=='r3')
    holds('five disjoint feeds',len(proc['feed_kg_h'])==5 and sum(proc['feed_kg_h'].values())==400)
    close('hourly industrial mass balance kg',sum(proc['feed_kg_h'].values())+sum(proc['imported_makeup_kg_h'].values()),sum(proc['product_kg_h'].values())+sum(proc['waste_kg_h'].values()))
    oxy=(Q_(proc['mre_A'],'A')*proc['mre_FE']*Q_(.031998,'kg/mol')/(4*Q_(96485.33,'C/mol'))).to('kg/h').magnitude
    close('mature MRE Faraday gas kg per hour',oxy,proc['mre_oxygen_evolved_kg_h'])
    holds('normal industrial currents and voltage within design',proc['mre_cell_A']<=250 and proc['mre_cell_V']<=8)
    holds('mature baseline and compound case fit',
          ops['hours']['processing']==p['mature']['operating_hours_target'] and mature['stress_runs_per_campus']['compound']['unserved_essential_kWh']<1e-6)
    holds('undersized radiator and rack cases rejected',mature['stress_runs_per_campus']['initial_cold_panels']['hours'].get('processing',0)==0 and mature['stress_runs_per_campus']['initial_storage_compound']['unserved_essential_kWh']>0)
    for name,case in mature['phases'].items():
        ref=case['reference_design'];qual=case['qualified_today'];n=ref['campuses']
        close(name+' total hardware kg',m['weighed_allocation_kg']+sum(r['per_campus']*r['kg_each'] for r in mature['parts_per_campus'])*n,ref['surface_installed_hardware_kg'])
        close(name+' produced glass kg',ref['glass_remaining_surface_kg_yr']+ref['freight']['surface_tender_kg_yr'],ref['product_before_freight_kg_yr']['cast_glass'])
        close(name+' freight energy reserved kWh',(Q_(.5,'')*Q_(2500,'m/s')**2*Q_(ref['freight']['surface_tender_kg_yr'],'kg')*1.15/.65).to('kWh').magnitude,ops['energy_kWh']['freight_service']*n)
        holds(name+' hardware within envelope',ref['surface_installed_hardware_kg']<ref['surface_budget_kg'])
        holds(name+' qualification isolated',qual['delivered_freight_kg_yr']==0 and all(x==0 for x in qual['product_before_freight_kg_yr'].values()))
        close(name+' receiver-normalized PW gap',1e15/sp/ref['freight']['reference_received_kg_yr'],ref['freight']['capacity_multiple_for_PW_generator_equivalent'])
    
    hot=proc['process_warm_kW'];cold=proc['process_cold_kW']
    close('plant electricity split kW',hot+cold,sum(proc['power_kW'].values()))
    for name,case in mature['phases'].items():
        ref=case['reference_design'];n=ref['campuses']
        close(name+' yearly landed process makeup and ore kg',ref['raw_feed_kg_yr']+sum(ref['imported_process_makeup_kg_yr'].values()),
              sum(ref['product_before_freight_kg_yr'].values())+ref['first_article_quarantine_kg_yr']+sum(ref['annual_waste_including_witness_kg'].values()))
        close(name+' depot dry kg',sum(v['kg_each']*v['per_campus'] for v in mature['depot_parts_per_campus'])*n,ref['freight']['post_rendezvous_depot_hardware_kg'])
        close(name+' qualified warehouse throughput kg',case['qualified_today']['delivered_freight_kg_yr'],0)
        close(name+' local hardware allocations kg',sum(mature['copy_finished_local_kg'].values())*n,ref['mature_local_substitution_kg'])
        holds(name+' reception capacity is sufficient',ref['freight']['post_rendezvous_inspection_capacity_kg_yr']>=ref['freight']['surface_tender_kg_yr'])
    holds('complete radiator station loss stress',mature['stress_runs_per_campus']['loss_of_two_radiator_strings']['hours']['processing']==p['mature']['operating_hours_target'])
    holds('bad current efficiency forces derating',0<mature['bad_melt_max_feed_fraction']<1)
    holds('receiver power compared at equal customer service',len({v['ten_year_reference_customer_GWh'] for v in mature['cell_cohort_procurement_trades'].values()})==1)
    holds('all growth needs procurement and parent acceptance',all(not v['new_campus_commission_years_within_25'] for k,v in mature['growth_cases_incremental_import_kg_year'].items() if k.startswith('0_')))
    close('replacement iridium 500 vs 1000 hot hours',mature['mre_insert_wear_cases_h']['500']['fresh_Ir_if_90pct_reclaimed_kg_yr'],
          2*mature['mre_insert_wear_cases_h']['1000']['fresh_Ir_if_90pct_reclaimed_kg_yr'])
    from mature import collector_versions
    industrial_inputs,versions=collector_versions(m['peer_inputs']['collector']['fields'])
    holds('current industrial Si and localization physical fields',industrial_inputs==mature['current_COL_industrial_readback'])
    choices=m['industrial_reference']['phases']['phase_3']['reference_design']['freight']['PW_by_collector_boundary']
    for label,(rated,customer) in versions.items():
        close(label+' generator GW mass conversion',choices[label]['received_generator_kg_year'],(Q_(1,'PW')/Q_(rated,'W/kg')).to('kg').magnitude)
        close(label+' host and generator mass conversion',choices[label]['received_generator_plus_host_kg_year'],(Q_(1,'PW')/Q_(customer,'W/kg')).to('kg').magnitude)
    publish('verification.json',{'revision':'r3','checks_passed':len(metrics),'checks':metrics,
                               'boundary':'Design and scenario calculations. No hardware qualification or signed service.'})
    print(len(metrics),'independent release checks passed')


if __name__=='__main__':
    main()
