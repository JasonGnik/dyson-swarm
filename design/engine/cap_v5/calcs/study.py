"""Run from anywhere with the design interpreter and -B. Outputs live under out/."""
import json
from dataclasses import asdict,replace
from transport import Design, P, U, ROOT, L, C, G, GM, R, FLUX, FILL, LOAD, geometry, trim, state, np
from observer import observe

YEAR=(1*U.year).to("s").m
LY=C*YEAR
SUN=GM/G
LEGACY=Design(eps=tuple(P['emissivity']['audit']),aperture=1.,actual=False)
PREFERRED=Design(cant=P['selected_pair_deg'],vane=P['meridional_vane_fraction'],rim_bias=P['selected_rim_bias_deg'])  # Two of four equal vane leaves reserved for cross-axis actuation.

def dump(name,obj):
    path=ROOT/'out'/name
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,indent=2,allow_nan=False,default=lambda x:x.tolist())+'\n')
    tmp.replace(path)

def evaluate(d,*,m=17,n=64,seed=1127,az=96,neutral=False,detail=False,season=False):
    s,v=trim(d,n,m,seed,az,neutral)
    lo,z,h,_,_=geometry(d,n)
    area=2*np.pi*R**2*(1-lo)*FILL
    e=observe(d,v,s,nz=1024,naz=512)
    sol,ir=s['sol'],s['ir']
    stop=np.deg2rad(P['vane_stop_deg'])
    # Available change to the nearest stop for fixed illumination. For small
    # tilts a specular steering patch delivers sin(v) cos²(v) per physical area.
    lever=lambda a:np.sin(a)*np.cos(a)**2
    use=abs(lever(v))/lever(stop)
    row=dict(input=asdict(d),thrust_N=s['force'],acceleration_m_s2=s['force']/SUN,
             mass_kg=area*d.occupancy*s['load'].mean()/1000,tile_planform_area_m2=area*d.occupancy,
             nominal_coated_area_m2=area*d.occupancy*d.aperture,peak_K=ir['temperatures'].max(),
             min_K=ir['temperatures'].min(),shade_fraction=e['block_direct_fraction'],earth=e,
             no_sample_glint_north_of_deg=sol['max_spec_lat_deg'],direct_escape_L=sol['direct'],
             reflected_escape_L=sol['escaped'],IR_escape_L=ir['escape'],IR_to_sun_L=sol['ir_reaches_sun_L'],
             return_fraction=sol['returned']/max(1e-30,sol['returned']+sol['escaped']),solar_luminosity_L=sol['lum'].mean(),
             min_max_command_deg=np.rad2deg([min(v),max(v)]),min_vane_force_reserve=1-use.max(),
             max_lateral_residual_over_bare=abs(s['lat']).max(),
             peak_azimuthal_sampling_residual_over_bare=abs(np.array([d.aperture-d.vane,d.vane])@sol['rings'][:,3]).max(),
             momentum_check_L_over_c=s['force_closure_L_c'],energy_residual_L=s['energy_residual'],
             min_mean_max_loading_g_m2=[min(s['load']),np.mean(s['load']),max(s['load'])])
    assert abs(s['force_closure_L_c'])<3e-4 and abs(s['energy_residual'])<1e-10
    assert abs(e['direct_over_bare']*(1-row['shade_fraction'])+e['cap_ir_over_bare']-1)<1e-12
    if detail:
        # Nonlinear global end stops include the changed illumination and tilted IR exchange.
        minus,plus=[state(d,np.full(n,k*stop),m,seed,az)['lat'] for k in (-1,1)]
        assert np.all(plus>minus)
        balanced=2*np.minimum(plus,-minus)/(plus-minus)
        row['min_collective_stop_reserve']=balanced.min()
        row['rings_rim_to_pole']=dict(cos_colatitude=z,loading_g_m2=s['load'],
            force_reserve_fraction=1-use,collective_stop_reserve_fraction=balanced,vane_deg=np.rad2deg(v),
            residual_lateral_over_bare=s['lat'],minus_stop_over_bare=minus,plus_stop_over_bare=plus,
            solar_lateral_over_bare=np.array([d.aperture-d.vane,d.vane])@sol['rings'][:,2],
            IR_lateral_over_bare=np.array([d.aperture-d.vane,d.vane])@ir['pressure'][1],
            K_fixed=ir['temperatures'][0],K_steering=ir['temperatures'][1],
            ballast_kg=1000*s['load']-P['service']['dry_kg'])
    if season:
        angle=7.25 if d.rim==75 else 47.41
        row['earth_latitude_radius_grid']=[observe(d,v,s,float(lat),dist,nz=512,naz=256)
            for lat in np.linspace(-angle,angle,17) for dist in (.9833,1.,1.0167)]
    return row

def service_ledger(fresh,aged,stages):
    p=P['service']
    # Conservative: process the entire tile footprint for surface service, independent of
    # aperture classification. Charge full all-up stock retirement including reusable ballast.
    area=fresh['tile_planform_area_m2']
    stock=fresh['mass_kg']/p['availability']
    initial=stock
    retire=stock/(p['structure_years']*YEAR)
    extra=area/YEAR*(1/p['skin_years']-1/p['structure_years'])
    layer=p['aluminum_nm']*1e-9*p['aluminum_density_kg_m3']
    alu=layer*extra
    skin=extra*(layer+p['dielectric_kg_m2'])
    fleet=np.ceil(area/(p['skin_years']*YEAR*p['robot_width_m']*p['robot_speed_m_s']*p['robot_duty']))
    robots=fleet*p['robot_kg']
    robot_retire=robots/(p['robot_years']*YEAR)
    horizon=p['horizon_yr']*YEAR
    ore_budget=p['ore_product_fraction']*3.3011e23
    base=(initial+retire*horizon*(1-p['panel_recovery']))/ore_budget
    recoats=skin*horizon*(1-p['skin_recovery'])/ore_budget
    robot_ore=(robots+robot_retire*horizon*(1-p['panel_recovery']))/ore_budget
    per_nm=area*p['aluminum_density_kg_m3']*1e-9*p['horizon_yr']/ore_budget
    max_nm=(1-base-recoats-robot_ore)/per_nm
    target=p['loss_target_nm_yr']
    gross=retire+skin+robot_retire
    target_loss=(area*U.m**2*target*U.nm/U.year*p['aluminum_density_kg_m3']*U.kg/U.m**3).to("kg/s").m
    assert abs(target_loss*horizon/ore_budget-target*per_nm)<1e-12
    assert abs(retire*p['panel_recovery']+retire*(1-p['panel_recovery'])-retire)<1e-4
    worst=min(x['min_mean_max_loading_g_m2'][0] for x in stages)
    radial=p['radial_headroom']
    return dict(stock_kg=stock,inventory_Mercury=base,skin_process_Mercury=recoats,robots_Mercury=robot_ore,
        in_service_Mercury=target*per_nm,total_ore_Mercury=base+recoats+robot_ore+target*per_nm,
        total_at_999_skin_yield_Mercury=base+10*recoats+robot_ore+target*per_nm,
        maximum_all_source_loss_nm_Al_equivalent_yr=max_nm,target_loss_kg_s=target_loss,
        max_loss_kg_s=target_loss*max_nm/target,Al_stripped_kg_s=alu,skin_processed_kg_s=skin,
        panel_retirement_kg_s=retire,robot_retirement_kg_s=robot_retire,gross_processing_kg_s=gross,
        full_retirement_at_five_years_kg_s=10*retire,
        throughput_headroom_kg_s=p['throughput_kg_s']-gross,robots=fleet,
        min_static_tile_kg=worst*1000,min_dry_gate_with_headroom_kg=1000*worst*(1-radial),
        max_externally_carried_load_with_headroom_kg=1000*worst*(1-radial)-p['dry_kg'],
        max_fraction_eclipsed_isolated_dry_plus_headroom=1-p['dry_kg']/(1000*worst*(1-radial)),
        stock_mass_includes_ballast=True,service_area_charged_is_full_footprint=True)

def mission(polar,narrow):
    a=polar['acceleration_m_s2']*U.m/U.s**2
    alpha=narrow['acceleration_m_s2']*U.m/U.s**2
    dist=[(.5*a*(x*1e6*U.year)**2).to("m").m/LY for x in (1,10,100)]
    t=(2*(4.37*LY*U.m/alpha)**.5).to("year").m/1e6
    assert abs(alpha.m*(t*YEAR*1e6)**2/4/(4.37*LY)-1)<1e-12
    return dict(polar_one_way_distance_ly=dict(zip(['1_Myr','10_Myr','100_Myr'],dist)),
                narrow_rim_deg=narrow['input']['rim'],narrow_force_N=narrow['thrust_N'],
                ideal_4_37_ly_brake_time_Myr=t)

def study():
    cases={}
    for label,d,neutral in [
        ('v3_neutral',replace(LEGACY,cant=0),True),('v3_retrim',replace(LEGACY,cant=0),False),
        ('AUD_pair',LEGACY,False),('symmetric_CAD',replace(LEGACY,actual=True,aperture=P['aperture']),False),
        ('symmetric_graded_bias',replace(LEGACY,actual=True,aperture=P['aperture'],rim_bias=.22),False)]:
        cases[label]=evaluate(d,m=19,az=128,neutral=neutral,detail=True)
    trade={}
    for label,d in [(f'cant_{a:g}',replace(PREFERRED,cant=a)) for a in (.45,.6,.7,.75,.8,1,1.25,1.5)]+[
        ('grade_pole_0.8_rim_1',replace(PREFERRED,cant=.8,rim_cant=1)),
        ('grade_pole_1_rim_0.8',replace(PREFERRED,rim_cant=.8)),
        ('grade_meridional_bias',replace(PREFERRED,rim_bias=.10)),
        ('protected_all_vanes',Design()),('unbiased_orthogonal',replace(PREFERRED,rim_bias=0)),
        ('larger_bias_one_leaf_sparse',replace(PREFERRED,rim_bias=.03,vane=.025,occupancy=0)),
        ('legacy_narrow_protected',replace(PREFERRED,rim=P['legacy_mission_rim_deg'])),
        ('unbiased_one_leaf_aged',replace(PREFERRED,rim_bias=0,vane=.025,rho=.87)),
        ('one_meridional_leaf_aged',replace(PREFERRED,vane=.025,rho=.87)),
        ('one_meridional_leaf_sparse',replace(PREFERRED,vane=.025,occupancy=0)),
        ('mixed_age_1pct_slots_out',replace(PREFERRED,alternating_age=True,occupancy=.99)),
        ('slope_3_cant_0.7',replace(PREFERRED,cant=.7,slope=3)),
        ('slope_3_cant_1',replace(PREFERRED,slope=3)),('slope_4_cant_1',replace(PREFERRED,slope=4)),
        ('front_emitter',Design(eps=(.42,.03),rim_bias=.22))]:
        trade[label]=evaluate(d,detail=label.startswith("one_meridional") or d.alternating_age or label in ("legacy_narrow_protected","larger_bias_one_leaf_sparse"))
    for label,d in [('fresh',PREFERRED),('aged',replace(PREFERRED,rho=.87)),
                    ('narrow_fresh',replace(PREFERRED,rim=P['mission_rim_deg'])),
                    ('narrow_aged',replace(PREFERRED,rim=P['mission_rim_deg'],rho=.87))]:
        cases[label]=evaluate(d,m=19,az=192,detail=True,season=True)
    cases['narrow_v3']=evaluate(replace(LEGACY,cant=0,rim=P['legacy_mission_rim_deg']),m=19,neutral=True)
    cases['narrow_AUD_pair']=evaluate(replace(LEGACY,rim=P['legacy_mission_rim_deg']),m=19)
    stages=[]
    for rho in (.90,.87):
        for occ in np.linspace(0,1,11):
            d=replace(PREFERRED,rho=rho,occupancy=float(occ))
            stages.append(evaluate(d,m=16))
    refine=[evaluate(PREFERRED,n=n,m=m,seed=seed,az=az,detail=True)
            for n,m,seed,az in [(64,18,81,96),(96,20,24,256)]]
    missions={k:mission(cases[k],cases[nk]) for k,nk in [
        ('v3_neutral','narrow_v3'),('AUD_pair','narrow_AUD_pair'),('fresh','narrow_fresh'),('aged','narrow_aged')]}
    for key in ('fresh','aged','narrow_fresh','narrow_aged'):
        r=cases[key]
        assert min(r['min_collective_stop_reserve'],r['min_vane_force_reserve'])>.50
        assert r['peak_K']<P['limit_K'] and r['max_lateral_residual_over_bare']<2e-5
    assert abs(cases['v3_neutral']['thrust_N']/3.86526144e17-1)<.005
    assert abs(cases['AUD_pair']['thrust_N']/4.7264e17-1)<.001
    assert all(abs(r['thrust_N']/cases['fresh']['thrust_N']-1)<1e-4 for r in refine)
    service=service_ledger(cases['fresh'],cases['aged'],stages)
    assert service['maximum_all_source_loss_nm_Al_equivalent_yr']>.01
    assert service['gross_processing_kg_s']<1e11<service['full_retirement_at_five_years_kg_s']
    result=dict(schema_version=1,tag="ENG",decision="adopt_v5_as_conditional_model_reference",
        qualified_design=False,baseline_axis="75-degree cap over solar north; ecliptic-axis and equatorial flux given for comparison",
        selected='fresh',cases=cases,facet_trade=trade,mission=missions,service=service,stages=stages,
        refinement=refine,numerical_checks='PASS',deployment_and_life='BLOCKING_OPEN')
    dump('optical_study.json',result)

if __name__=='__main__':
    study()
