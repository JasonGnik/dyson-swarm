"""Verify cross-file results and expose a compact, self-contained evaluation interface."""
import hashlib
from study import ROOT, P, np, json, dump
from transport import DESIGN

def load(path):
    return json.loads(path.read_text())

def main():
    out=ROOT/'out'
    optical=load(out/'optical_study.json')
    thrust=load(out/'planet_screen.json')
    grav=load(out/'distributed_gravity.json')
    glint=load(out/'glint.json')
    v3=load(DESIGN/'calcs/out/03_cases.json')['cases']['S']
    reference=load(DESIGN/'calcs/out/01_mirrors.json')
    film=load(DESIGN/'engine/film_life/out/film_life.json')
    v=optical['cases']
    service=optical['service']
    fresh,aged=v['fresh'],v['aged']
    assert abs(v['v3_neutral']['thrust_N']/v3['thrust']['value']-1)<.001
    assert abs(v['v3_neutral']['shade_fraction']-reference['earth_sunshade']['blocking_fraction'])<.0001
    assert abs(service['skin_processed_kg_s']/film['maintenance']['mixed_skin_service_kg_s']-1)<1e-9
    for d in (fresh,aged,v['narrow_fresh'],v['narrow_aged']):
        ring=d['rings_rim_to_pole']
        level=np.array(ring['residual_lateral_over_bare'])
        assert len(level)==P['rings']
        assert np.max(abs(level-ring['solar_lateral_over_bare']-np.array(ring['IR_lateral_over_bare'])))<1e-14
        assert np.max(abs(level))<2e-5 and min(ring['collective_stop_reserve_fraction'])>=P['reserve_required']
        assert np.min(ring['ballast_kg'])>0 and d['peak_K']<P['limit_K']
        assert abs(d['mass_kg']/d['tile_planform_area_m2']*1000-np.mean(ring['loading_g_m2']))<1e-12
    for label,row in glint['cases'].items():
        if label.startswith('previous'):
            assert not row['Mercury']['core_excluded']
        else:
            assert all(x['core_excluded'] for x in row.values())
    assert all(y['sampled_pass'] for y in grav['results'].values())
    assert grav['results']['solar_spin_100_Myr']['eccentricity_binding']=='Mercury'
    assert thrust['fine_25_nodes_1000yr']['ecliptic_100_Myr']['eccentricity_binding']=='Neptune'
    assert all(s['peak_K']<400 and s['min_vane_force_reserve']>.5 for s in optical['stages'])
    assert len(optical['stages'])==22
    assert service['total_ore_Mercury']<1<service['total_at_999_skin_yield_Mercury']
    for endpoint in ('fresh','aged'):
        assert 0<optical['mission'][endpoint]['ideal_4_37_ly_brake_time_Myr']<54.3
    # Load transfer budget for a 1 km² tile; do not charge the same ballast twice.
    bridge_tiles=4
    allowable=bridge_tiles*(.99*service['min_dry_gate_with_headroom_kg']-P['service']['dry_kg'])
    service.update(four_tile_borne_mass_with_1pct_uniform_shadow_and_headroom_kg=allowable,
                   proposed_borne_kg=110.,four_tile_demo_static_margin_kg=allowable-110.)
    assert allowable>110
    for key,s in [('fresh',fresh),('aged',aged)]:
        grid=s['earth_latitude_radius_grid']
        s['solar_north_shade_fraction_grid_min_max']=[min(x['block_direct_fraction'] for x in grid),
                                                      max(x['block_direct_fraction'] for x in grid)]
    refs=['optical_study.json','planet_screen.json','distributed_gravity.json','glint.json']
    extra=['thrust_N','acceleration_m_s2','mass_kg','peak_K','shade_fraction','min_collective_stop_reserve']
    release=dict(schema_version=1,tag='ENG',decision='ADOPT_V5_CONDITIONAL_MODEL_REFERENCE',
        qualified_design=False,blockers=['dry mass and dynamic control','five-year optics and fifty-year structure',
            'surface process yield and net in-service loss','deployment, servicing and physical reversal'],
        nominal_axis='solar rotation north; equatorial Earth comparison at circular 1 AU',
        **{key:fresh[key] for key in extra},ring_count=P['rings'],polar=fresh,aged=aged,
        narrow_rim_fresh=v['narrow_fresh'],narrow_rim_aged=v['narrow_aged'],
        mission=optical['mission'],service=service,
        single_neutral_leaf_aged_reserve=optical['facet_trade']['one_meridional_leaf_aged']['min_collective_stop_reserve'],
        thrust_only_planet_screen=thrust['fine_25_nodes_1000yr'],with_cap_gravity=grav['results'],
        core_glint_screens=glint['cases'],commissioning= [{k:s[k] for k in ['input','min_mean_max_loading_g_m2',
              'min_vane_force_reserve','min_max_command_deg','peak_K']} for s in optical['stages']],
        reference_v3=dict(thrust_N=v3['thrust']['value'],acceleration_m_s2=v3['acceleration']['value'],
            mass_kg=v3['mass']['value'],peak_K=v3['peak_temperature']['value'],
            shade_fraction=reference['earth_sunshade']['blocking_fraction'],
            originally_in_lateral_equilibrium=False,estimated_reserve_after_trim=v['v3_retrim']['min_collective_stop_reserve']),
        model_checks='PASS',material_and_control_evidence='UNVERIFIED',
        intermediate_sha256={name:hashlib.sha256((out/name).read_bytes()).hexdigest() for name in refs})
    dump('cap_v5.json',release)
    check=load(out/'cap_v5.json')
    assert check['polar']['thrust_N']==fresh['thrust_N'] and not check['qualified_design']

if __name__=='__main__':
    main()
