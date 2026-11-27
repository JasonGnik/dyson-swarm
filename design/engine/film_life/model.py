"""Rebuild FILM JSON using the design venv and no network, with numeric self-checks."""
import sys
sys.dont_write_bytecode = True
import gzip
import hashlib
import json
from math import ceil, cos, pi, radians
from pathlib import Path

import numpy as np
import pint
import yaml
from environment import AL_MOLAR_KG, YEAR, dust, solar_uv, wind
from optics import trace_cases

HERE=Path(__file__).resolve().parent
DESIGN=HERE.parents[1]
p=yaml.safe_load((DESIGN/'params.yaml').read_text())
cfg, k, industry=p['statite'],p['constants'],p['industry']
u=pint.UnitRegistry()
life_grid=[5,10,20,50]
horizon=10_000_000
mercury=k['M_mercury_kg']
ore_yield=industry['mirror_recovery']
availability=industry['availability']
al_density=k['aluminum_density_kg_m3']


def inventory(area, mass):
    stock=mass/availability
    initial=stock/ore_yield
    assert np.isclose(
        (stock*u.kg/(50*u.year)).to('kg/s').m,stock/(50*YEAR))
    tcap=float(industry['commissioning_sensitivity']['max_mirror_ore_kg_s'])*ore_yield
    rcap=tcap*industry['commissioning_sensitivity']['relaxed_mirror_ore_multiplier']
    rows=[]
    for life in life_grid:
        gross=stock/(life*YEAR)
        for eta in [.99,.998,.999]:
            collected=gross*eta
            makeup=gross*(1-eta)
            ore=makeup/ore_yield
            total=(initial+ore*YEAR*horizon)/mercury
            assert np.isclose(makeup+collected,gross)
            rows.append(dict(life_yr=life, net_recovery=eta, gross_replacement_kg_s=gross,
                recovered_usable_kg_s=collected, virgin_finished_makeup_kg_s=makeup,
                virgin_ore_kg_s=ore, gross_finished_Mercury_over_10Myr=gross*YEAR*horizon/mercury,
                recovered_finished_Mercury_over_10Myr=collected*YEAR*horizon/mercury,
                ore_Mercury_including_initial_10Myr=total, within_ore_budget=total<=1,
                tight_throughput_sufficient=gross<=tcap, relaxed_throughput_sufficient=gross<=rcap,
                min_net_recovery=1-(mercury-initial)/initial*life/horizon))
    return dict(active_area_m2=area, active_mass_kg=mass, stock_with_reserve_kg=stock,
        initial_ore_kg=initial, mercury_mass_kg=mercury, ore_yield=ore_yield, availability=availability,
        horizon_yr=horizon, initial_ore_Mercury=initial/mercury, rows=rows,
        throughput_floors_yr=dict(tight=stock/(tcap*YEAR),relaxed=stock/(rcap*YEAR)),
        min_life_at_999_yr=initial/(mercury-initial)*.001*horizon)


def dielectric():
    data=np.loadtxt(HERE/'data/whi.csv.gz',delimiter=',',skiprows=1)
    # Lossless, dispersion-free vacuum/H-L stack/vacuum. Numerical prototype, no material data fit.
    nH,nL=2.30,1.46
    periods=4
    lam0=550.
    phase=pi*lam0/(2*data[:,0])
    c,s=np.cos(phase),1j*np.sin(phase)
    admittance=np.ones_like(phase,dtype=complex)
    for index in [nL,nH]*periods:
        admittance=(index*s+c*admittance)/(c+s*admittance/index)
    refl=abs((1-admittance)/(1+admittance))**2
    assert np.all((refl>=0)&(refl<=1))
    avg=np.average(refl,weights=data[:,1])
    return dict(nH=nH,nL=nL,high_low_density_assumed_kg_m3=[4000,2200],pairs=periods,
        design_nm=lam0,peak_design_wavelength_R=((1-(nH/nL)**(2*periods))/(1+(nH/nL)**(2*periods)))**2,
        solar_R_over_WHI_0_2400nm=avg,
        stack_only_g_m2=periods*lam0*1e-9/4*(4000/nH+2200/nL)*1000)


def service(ledger, wind_cases, recoat_nm):
    area=ledger['active_area_m2']
    # Keep legacy stock as a conservative mass cap for this trade. Service operating optical surface.
    base=ledger['rows'][-1]['ore_Mercury_including_initial_10Myr']
    dry={'Al_foil_including_refinishable_face':.25*2.7,'protective_face':.010*3.0,
         'IR_back_coating':.08,'grid_controls_vanes_seams':.50}
    changed_skin=recoat_nm*1e-9*al_density+.010*3./1000 # kg/m², Al and dielectric stripped/refreshed
    fresh_years=5
    panel_years=50
    extra_per_year=1/fresh_years-1/panel_years
    area_rate=area*extra_per_year/YEAR
    max_area_rate=area/(fresh_years*YEAR)
    speed,width,duty=.1,10.,.70
    nrobots=ceil(max_area_rate/(speed*width*duty))
    robot_mass=100.
    robot_life=10
    robots_ore=nrobots*robot_mass*(1+horizon/robot_life*(1-.999))/(ore_yield*mercury)
    al_rate=area_rate*recoat_nm*1e-9*al_density
    surface_rate=area_rate*changed_skin
    # Shroud mass balance. Target end-to-end usable yield includes strip and refill,
    # captured overspray is an internal recirculation, not automatically wasted.
    eta_strip=.99995
    first_pass=.95
    overspray_capture=.9995
    effective_deposition_eff=first_pass/(1-(1-first_pass)*overspray_capture)
    strip_plus_deposition_loss=(1-eta_strip)+(1/effective_deposition_eff-1)
    loss_budget=1e-4
    assert strip_plus_deposition_loss < loss_budget
    kg_per_nm_yr=area*al_density*1e-9
    unit_cost=kg_per_nm_yr*horizon/(ore_yield*mercury)
    # Conservative summed losses. Apply process-loss fractions to intact mass even when
    # some of it has already escaped. A fully net bookkeeping row must not add this twice.
    surface_ore=surface_rate*YEAR*horizon*loss_budget/(ore_yield*mercury)
    subtotal=base+surface_ore+robots_ore
    min_max_rate=(1-subtotal)/unit_cost
    target_rate=.01
    head_Al=width*speed*recoat_nm*1e-9*al_density
    sublimation=329700/AL_MOLAR_KG
    heat_eff=.50
    head_W=head_Al/first_pass*sublimation/heat_eff
    radiator_eps=.85
    rad_T=350.
    finished_processing=(ledger["stock_with_reserve_kg"]/(panel_years*YEAR)+surface_rate
                         +nrobots*robot_mass/(robot_life*YEAR))
    return dict(recoat_Al_nm=recoat_nm,finished_processing_kg_s=finished_processing,
        assumption=True,dry_allocations_g_m2=dry, dry_total_g_m2=sum(dry.values()),
        panel_area_m2=cfg['side_m']**2, refurbishment_life_yr=fresh_years, whole_stock_life_yr=panel_years,
        service_only_rate_m2_s=area_rate, all_5yr_events_area_rate_m2_s=max_area_rate,
        Al_surface_service_kg_s=al_rate, mixed_skin_service_kg_s=surface_rate,
        skin_kg_per_panel=changed_skin*cfg['side_m']**2, width_m=width,speed_m_s=speed,duty=duty,
        robots=nrobots, robot_kg=robot_mass, robot_life_yr=robot_life, robot_recovery=.999,
        robots_stock_kg=nrobots*robot_mass, robot_Mercury_ore=robots_ore,
        full_panel_productive_days=cfg['side_m']**2/(width*speed)/86400,
        panel_replacements_s=area/(availability*cfg['side_m']**2*panel_years*YEAR),
        panel_service_events_s=area_rate/cfg['side_m']**2,
        per_head_draw_Al_g_s=head_Al/first_pass*1000,per_head_Al_evap_electrical_W=head_W,
        head_radiator_m2_if_all_power_waste=head_W/(radiator_eps*k['sigma_SB']*rad_T**4),
        aggregate_Al_evap_power_W=al_rate/first_pass*sublimation/heat_eff,
        shroud_assumptions=dict(strip_usable=eta_strip,first_pass_deposit=first_pass,
            overspray_capture=overspray_capture,end_to_end_loss_alloc=loss_budget,
            strip_plus_deposition_loss=strip_plus_deposition_loss),
        stock_retirement_Mercury_ore=base, extra_surface_Mercury_ore=surface_ore,
        extra_surface_Mercury_ore_at_999=surface_ore*10,
        virgin_ore_Mercury_per_nm_yr_of_escaped_Al_equivalent=unit_cost,
        max_net_loss_nm_yr_before_any_replacement=(1-ledger['initial_ore_Mercury'])/unit_cost,
        max_escaped_equivalent_after_processes_nm_yr=min_max_rate,
        assumed_target_all_in_service_escape_Al_equiv_nm_yr=target_rate,
        escaped_target_kg_s=target_rate*kg_per_nm_yr/YEAR,
        conditional_10Myr_Mercury_ore=subtotal+target_rate*unit_cost,
        exposed_Al_proxy_cases={name:dict(erosion_only_Mercury=w['exposed_Al_erosion_proxy_nm_yr']*unit_cost,
            total_Mercury=subtotal+w['exposed_Al_erosion_proxy_nm_yr']*unit_cost,
            min_suppression_or_effective_recapture=1-min_max_rate/w['exposed_Al_erosion_proxy_nm_yr'],
            years_to_lose_20nm=20/w['exposed_Al_erosion_proxy_nm_yr'])
            for name,w in wind_cases.items()})


def main():
    optics=trace_cases(p)
    base=optics['baseline']
    radius=cfg['radius_AU']
    area=2*pi*(radius*k['AU_m'])**2*(1-cos(radians(cfg['max_rim_deg'])))*(cfg['side_m']/cfg['slot_pitch_m'])**2
    mass=(area*u.m**2*base['loading_min_mean_max_g_m2'][1]*u.g/u.m**2).to('kg').m
    ledger=inventory(area,mass)
    w=wind(radius,area,al_density,life_grid)
    gains=base['ring_illum_min_mean_max']
    uv=solar_uv(radius,gains[1],gains[2],life_grid)
    solar_bare=(k['L_sun_W']*u.W/(4*pi*(radius*k['AU_m']*u.m)**2)).to('W/m^2').m
    uv.update(direct_bolometric_W_m2=solar_bare,ring_bolometric_W_m2=[solar_bare*g for g in gains])
    initial_service=service(ledger,w,100)
    maintenance=service(ledger,w,50)
    repeat={seed:trace_cases(p,seed,{"protected_offset_aged","baseline"}) for seed in (43,97)}
    margin_by_seed={seed:r["protected_offset_aged"]["thrust_N"]/r["baseline"]["thrust_N"]-1
                    for seed,r in {6:optics,**repeat}.items()}
    normal_cases={}
    cost=maintenance['virgin_ore_Mercury_per_nm_yr_of_escaped_Al_equivalent']
    escape_limit=maintenance['max_escaped_equivalent_after_processes_nm_yr']
    process_cost=1-cost*escape_limit
    for state, plasma in w.items():
        normal_cases[state]={}
        for material, surface in plasma['normal_incidence_room_temp_screen'].items():
            rate=surface['Al_equivalent_nm_yr']
            normal_cases[state][material]=dict(
                partial_H_only=surface['partial_H_only'], ejected_mass_as_Al_nm_yr=rate,
                all_escape_10Myr_ore_Mercury=process_cost+rate*cost,
                min_suppression_or_usable_recapture=max(0.,1-escape_limit/rate))
    maintenance['normal_incidence_all_escape_cases']=normal_cases
    db=dielectric()
    candidate_names=['Al_CP1','Al_Kapton','Al_Mylar','Al_carbon_mesh_or_graphene','bare_graphene',
                     'all_metal_Al','dielectric_stack','self_healing_polymer','UV_released_Al','protected_metal_target']
    candidates={name:dict(qualified_cap_life_yr=None) for name in candidate_names}
    for name in ['Al_CP1','Al_Kapton','Al_Mylar','Al_carbon_mesh_or_graphene','all_metal_Al','UV_released_Al']:
        candidates[name].update(exposed_Al_time_to_20nm_loss_proxy_yr=
            [x['years_to_lose_20nm'] for x in maintenance['exposed_Al_proxy_cases'].values()],
            DLR_coupon_fluence_equivalent_polar_yr=w['polar']['years_to_DLR_test_INCIDENT_fluence'],
            endpoint_is_failure=False)
    candidates['Al_CP1']['heritage_substrate_only_g_m2']=2.5*1.54
    candidates['Al_CP1']['qualification_evidence']='MISSE-13 metallized CP1 LEO wake, 0.44 yr, no significant embrittlement.'
    candidates['Al_Mylar']['qualification_evidence']='Loaded 2 um coupons, 50 keV electrons. First metallized Mylar failure at 4.9 Grad, 5000 psi.'
    candidates['Al_Kapton']['concept_substrate_only_g_m2']=5*1.42   # project density approximation
    candidates['Al_Mylar']['test_substrate_only_g_m2']=2*1.39     # assumed PET density
    for name in ('Al_CP1','Al_Kapton','Al_Mylar'):
        candidates[name]['specified_heritage_gauge_qualifying_service_yr']=0
    candidates['bare_graphene']['as_designed_qualifying_service_yr']=0
    candidates['all_metal_Al']['uncoated_shiny_case_qualifying_service_yr']=0 if optics['bare_shiny_metal']['temperature_min_max_K'][1]>400 else None
    candidates['dielectric_stack'].update(illustrative_design=db,as_designed_qualifying_service_yr=0)
    candidates['self_healing_polymer']['cap_spectral_repair_demonstrated']=False
    candidates['protected_metal_target']['service_targets_only_yr']=[5,50]
    candidates['UV_released_Al']['max_single_use_discarded_carrier_nm_at_50yr_using_entire_budget']=(
        (mercury*ore_yield-ledger['stock_with_reserve_kg'])/(area/availability*(1+horizon/50)*1400)*1e9)
    maintenance['qualification_gates']=dict(aged_min_specular_R_assumed=.87,
        assumed_effective_facet_slope_mrad=3., structural_target_yr=50, optical_service_target_yr=5,
        as_built_optical_performance_verified=False, protected_loss_rate_verified=False,
        recovery_process_verified=False, robot_fleet_verified=False, directional_dust_flux_verified=False)
    # Check the re-trace and inventory against saved baseline outputs only after computing them.
    b=json.loads((DESIGN/'calcs/out/07_build.json').read_text())['replacement_inventory']
    trace=json.loads((DESIGN/'sim/out/statite_cap_v3.json').read_text())['local']
    assert np.isclose(mass,b['stock']['value']*availability,rtol=1e-9)
    assert np.isclose((area*u.m**2*(.01*u.nm/u.year)*(al_density*u.kg/u.m**3)).to('kg/s').m,
                      maintenance['escaped_target_kg_s'])
    assert np.isclose(base['thrust_N'],trace['thrust_N'],rtol=1e-9)
    assert np.isclose(base['temperature_min_max_K'][1],trace['peak_panel_K'],rtol=1e-9)
    assert abs(ledger['rows'][-1]['min_net_recovery']-b['minimum_recycle_at_required_life'])<1e-10
    assert len(ledger['rows'])==12 and sum(r['within_ore_budget'] for r in ledger['rows'])==1
    assert ledger['rows'][-1]['within_ore_budget']
    assert maintenance['dry_total_g_m2']<optics['protected_metal_target']['trimmed_bare_loading_g_m2']
    tight=float(industry['commissioning_sensitivity']['max_mirror_ore_kg_s'])*ore_yield
    assert maintenance['finished_processing_kg_s'] < tight < initial_service['finished_processing_kg_s']
    assert all(v>0 for v in margin_by_seed.values())
    assert 0 < maintenance['max_escaped_equivalent_after_processes_nm_yr']
    assert maintenance['conditional_10Myr_Mercury_ore'] < 1 < maintenance['exposed_Al_proxy_cases']['polar']['total_Mercury']
    assert hashlib.sha256(gzip.decompress((HERE/'data/whi.csv.gz').read_bytes())).hexdigest()==uv['original_sha256']
    sources=dict(
        wind='https://nnp.ucsd.edu/the_mhd_muddle/pdf/mccomas_2000_ulysses_firstpolar.pdf',
        spectrum=uv['source'],
        reflectance_reanalysis='https://elib.dlr.de/221623/1/1-s2.0-S0273117725014887-main.pdf',
        MISSE='https://ntrs.nasa.gov/citations/20250003725',
        oxide_yields='https://pure.mpg.de/rest/items/item_3741483_2/component/file_3741515/content',
        evaluated_normal_incidence_fits='https://amdis.iaea.org/media/db/ORNL/ORNL-Red_Book_-_3.pdf',
        oblique_Al_yield='https://doi.org/10.1029/2023EA003004',
        beta_dust='https://arxiv.org/abs/2104.08217',
        large_dust='https://esabase2.net/wp-content/uploads/2024/05/ESABASE2-Debris-Technical-Description.pdf',
        Al_enthalpy='https://webbook.nist.gov/cgi/cbook.cgi?ID=C7429905&Mask=205')
    output=dict(sources=sources,schema_version=1,tag='FILM',status='BLOCKING_OPEN',qualified_design=False,
        scope='10 Myr continuous full-cap operation. Numerical assumptions and test gates in review1127/FILM.md.',
        baseline_inventory=ledger, solar=uv, wind=w, dust=dust(radius,cfg['side_m']**2,life_grid),
        optical_thermal_cases=optics, materials=candidates, maintenance=maintenance, previous_100nm_service=initial_service,
        aged_thrust_fraction_above_same_seed_baseline=margin_by_seed,
        automated_checks='PASS: spectrum checksum and bins, Pint units, species current, mass and thermal balances, baseline re-trace, budget grid, conditional gates')
    out=HERE/'out/film_life.json'
    out.parent.mkdir(exist_ok=True)
    temp=out.with_suffix('.tmp')
    temp.write_text(json.dumps(output,default=lambda scalar: scalar.item(),allow_nan=False,indent=2)+'\n')
    temp.replace(out)


if __name__=='__main__':
    main()
