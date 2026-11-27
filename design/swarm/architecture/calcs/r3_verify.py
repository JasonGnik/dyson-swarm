"""Independent analytical, unit, photon and data-handoff regressions for the R3 release."""
import math
from scipy.special import ndtr
from r3_engine import export
from r2_io import HERE, SWARM, Q_, C, L, YEAR, digest, peer, read

def verify():
    def get(k):return read(HERE/'out'/f'{k}.json')
    results={}
    def check(k,ok):
        results[k]=bool(ok)
    def near(k,a,b,tol=2e-10):
        check(k,abs(a-b)<=tol*max(1,abs(a),abs(b)))
    c=get('capture_calendar'); eng=get('engine_interface');opt=eng['v2_withdrawn_planning_option'];r=eng['v3_optional_research_link']
    gen=peer('collector/out/industrial_generator.json');mer=peer('mercury/out/mercury.json')
    for p,s in c['input_sha256'].items():check('live owner '+p,digest(SWARM/p)==s)
    for name in ['dense_reference','dense_reference_current_cap']:
        d=get(name);s=d['first_sunlight_Sankey_W'];N=d['pairs']
        near(name+' mass',d['installed_generator_and_compute_kg'],N*(gen['reference_mass_kg']+gen['host_incremental_kg']))
        near(name+' independently sum radial rings',sum(x['occupied_slots'] for x in d['bands']),N)
        check(name+' unique 10% within sampling and discretization tolerance',abs(d['first_photospheric_fraction']-.1)<.0015)
        check(name+' unique first-solar <= unique any <= multiple visits',d['first_photospheric_fraction']<=d['first_any_fraction']<=d['mean_all_encounters'])
        check(name+' cap-only control',abs(d['control_cap_only_MC_N']-d['cap_only_baseline_N'])<5*d['control_cap_only_MC_sigma_N'])
        check(name+' positive signed recoil exceeds sampling error',d['delta_north_N']>3*d['delta_se_N'])
        near(name+' spectral crossings',d['earth_mixed_all'],d['earth_mixed_shortwave']+d['earth_mixed_longwave'])
        near(name+' source',s['photospheric_first_W'],s['absorbed_W']+s['reflected_SW_W'])
        near(name+' conversion',s['absorbed_W'],s['dispatched_cell_W']+s['PV_heat_and_curtailment_W'])
        near(name+' wiring',s['dispatched_cell_W'],s['regulated_bus_W']+s['generation_distribution_loss_W'])
        near(name+' rack',s['regulated_bus_W'],s['compute_online_W']+s['hotel_feeder_conversion_W'])
        check(name+' nonnegative edges',min(s.values())>=0)
        check(name+' all secondary exposure finite',all(x['secondary_rack_W_m2']>=0 and math.isfinite(x['open_K']) for x in d['layers']))
        check(name+' per-body thermal residual',max(x['first_law_residual_per_pair_W'] for x in d['layers'])<1e-5)
        check(name+' frame fits along track',all(x['along_pitch_m']>28 for x in d['bands']))
        sigma=d['one_expected_inward_tail_per_day_year_sigma_per_asset_m']
        near(name+' independent tail events',N*365.25*ndtr(-d['nominal_radial_surface_clearance_m']/(math.sqrt(2)*sigma)),1.)
    for a in opt['options']:
        near('basal '+str(a['eta_electrical_to_basal']),a['antenna_bus_W']*a['eta_electrical_to_basal'],a['basal_W'])
        near('receiver '+str(a['eta_electrical_to_basal']),a['receiver_conversion_heat_W']+a['antenna_bus_W'],a['incident_optical_W'])
        for x in a['cases']:
            tag=str(a['eta_electrical_to_basal'])+' '+x['case']
            near(tag+' emitter duty',x['aperture_exit_W']*x['propagation_capture'],a['incident_optical_W'])
            near(tag+' mass',x['TX_plus_generators_fraction_Mercury']*C.mercury_mass.to('kg').m,x['head_mass_kg']+x['generator_mass_kg'])
            check(tag+' no operational date',x['earliest_operational_reference_year'] is None)
    pupil=math.pi*(r['pupil_m']/2)**2;cap=pupil*r['receiver_area_m2']/(r['wavelength_required_m']*r['representative_range_m'])**2
    near('research optical gain from etendue',cap,r['ideal_pupil_capture_upper'])
    check('ideal small-disk Airy cross-check',abs(1-r['airy_small_disk_check']/cap)<1e-6)
    near('research annual energy Pint',(Q_(r['average_incident_W'],'W')*Q_(1,'yr')).to('kWh').m,r['annual_incident_kWh'])
    check('research native spectral rejection',abs(r['commercial_center_nm']-r['wavelength_required_m']*1e9)>r['commercial_half_range_nm'])
    near('research conversion heat',r['receiver_conversion_heat_W']+r['receiver_hardware']['bus_W'],r['required_incident_on_W'])
    check('research budget',r['ideal_minimum_simultaneous_heads']*r['single_head_incident_ceiling_W']>=r['required_incident_on_W'])
    check('v3 no commissioned propulsion',eng['firm_propulsion_demand_W']==0 and r['qualified_annual_kWh']==0)
    check('qualified horizon',all(all(val==0 for val in row['qualified_today'].values()) for row in c['annual']))
    check('ordered calendar',all(a['year']<b['year'] for a,b in zip(c['annual'],c['annual'][1:])))
    check('named meter cap',all(0<=x['reference']['compute_mean_W']<=x['reference']['compute_peak_W']+1. for x in c['annual']))
    check('no factory return energy or active propulsion',all(x['reference']['factory_swarm_W']==x['reference']['engine_swarm_W']==0 for x in c['annual']))
    growth=mer['reference']['growth']['regional'][f"{c['selected_requested_doubling_yr']}yr_bounded"]
    check('calendar growth flow positive',growth['contemporaneous_fleet_net_GWh_per_current_annual_start']>0)
    near('peak directly against MERC',c['peak']['reference']['owner_raw_unshadowed_fraction_Lsun']*L,growth['peak_capture']*L)
    for name in ['design','cad_spec','engine_interface']:
        import re
        doc=HERE/'notes'/f'{name}.md';body=doc.read_text().split('\n---\n')[0]
        links=re.findall(r'\]\(([^)]+)\)',body)
        check('all local references '+name,all((doc.parent/x).exists() for x in links if not x.startswith('http')))
    bad=[k for k,passed in results.items() if not passed]
    report=read(HERE/'round2/checks.json')
    report.update(r2_scope='Frozen R2 diagnostics in metrics. Round 3 physical checks recorded separately.',round3_tests=results,
                  round3_count=len(results),round3_failed=bad,round3_passed=not bad)
    export('checks',report)
    if bad:raise AssertionError(bad)
    print(f'{len(results)} Round 3 checks passed')
if __name__=='__main__':verify()
