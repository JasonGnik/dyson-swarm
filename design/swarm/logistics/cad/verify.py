"""Check delivered R2 solids, mission mass closure, model positions and drawings."""
from collections import Counter
import numpy as np
from PIL import Image
from build123d import import_step
import sys
from detail import *
from geometry import STATION_Z,STAGE_R,LAND_R
sys.path.insert(0,str(ROOT/'calcs'))
sys.dont_write_bytecode=True
from swarm_common import Q_
PLATES=['seed_transporter_hero','seed_transporter_exploded','seed_transporter_cutaway','landed_workshop','power_service_hero','propulsion_detail','local_feeder','standoff_feeder','fleet_lineup','trajectory_map','build_sequence','export_port_option','clearance_detail']
def assert_close(a,b,tol=1e-5):assert np.allclose(a,b,rtol=0,atol=tol),(a,b,tol)
def center(s):
    b=s.bounding_box()
    return (np.array(tuple(b.max))+np.array(tuple(b.min)))/2000
def validate():
    b=load(EXPORT/'cad_bom.json')
    assert b['revision']=='r2' and b['status']==STATUS
    assert b['generation']==D['generation'] and b['inputs_sha256']==hashes()
    results={}; verified=[]
    for name,old in b['step_reopen'].items():
        st=import_step(EXPORT/(name+'.step'));ss=st.solids()
        assert len(ss)==old['solids'] and all(s.is_valid for s in ss)
        assert_close(np.array(tuple(st.bounding_box().size))/1000,old['size_m'],.00006)
        results[name]={'valid_STEP_solids':len(ss),'xyz_m':old['size_m'],'STEP_sha256':hashlib.sha256((EXPORT/(name+'.step')).read_bytes()).hexdigest(),
                       'GLB_sha256':hashlib.sha256((EXPORT/(name+'.glb')).read_bytes()).hexdigest()}
        groups={g.label:g for g in st.children}
        if name=='seed_transporter':
            for i,s in enumerate(STAGES[:-1]):
                parts=groups[f's{i+1}'].children
                pods=[p for p in parts if 'tandem_pod' in p.label]
                engines=[p for p in parts if 'engine_island' in p.label]
                assert len(pods)==s['tank_pairs'] and len(engines)==s['engines']
                # The first sphere in every pod contains LOX or MON-3.
                coords=[center(p.children[0]) for p in pods]
                min_pitch=min(np.linalg.norm(a-b) for j,a in enumerate(coords) for b in coords[:j])
                assert_close(min_pitch,HY_P if i<3 else ST_P)
                verified.append(dict(stage=i+1,pairs=len(pods),engines=len(engines),minimum_pitch_m=float(min_pitch)))
            assert len(groups['landtank'].children)==STAGES[-1]['tank_pairs']
            assert len(groups['landengine'].children)==STAGES[-1]['engines']
            for pod in groups['landtank'].children:
                c=center(pod.children[0])
                assert_close(np.linalg.norm(c[:2]),LAND_R)
            assert len(groups['drawers'].children)==count('dark battery drawers')
            parts=groups['cargo'].children
            assert len(parts)==len(CARGO['useful_equipment_layout'])
            for part,row in zip(parts,CARGO['useful_equipment_layout']):
                # Test the first solid of each article. It shares the manifest's xyz center.
                expected=np.array(row['corner_m'])+np.array(row['size_m'])/2+[-CARGO['hold_m'][0]/2,-CARGO['hold_m'][1]/2,STATION_Z[-1]+FLOOR+.2]
                assert_close(center(part.children[0]),expected)
        if name=='paired_freight':assert_close(old['size_m'],CARGO['paired_flight_pack_m'])
        if name=='lane_service_unit':
            assert len([p for p in groups['solar'].children if 'PV_cassette' in p.label])==100
            assert len([p for p in groups['cards'].children if 'replaceable_compute_card' in p.label])==96
            assert len([p for p in groups['customer'].children if 'compute_bay' in p.label])==24
        if name=='staging_station':
            assert len(groups['stationpv'].children)==sum(s['tank_pairs'] for s in STAGES[:3])
    upper=Q_(STAGES[-1]['downstream_t'],'t')
    for row in reversed(STAGES):
        assert_close(upper.m_as('t'),row['downstream_t'])
        assert_close(sum(row['component_t'].values()),row['stage_dry_t'])
        upper+=Q_(row['stage_dry_t']+row['prop_t'],'t')
        assert_close(upper.m_as('t'),row['wet_stack_t'])
    assert_close(upper.m_as('t'),S['LEO_t'])
    work=sum(row['total_kg'] for row in MAN['net_industrial'])
    surface=sum(row['total_kg'] for row in MAN['landers_own'])
    assert_close(upper.m_as('kg'),b['departure_kg'])
    assert_close(work+surface,STAGES[-1]['downstream_t']*1000)
    assert_close(sum(x['kg'] for x in CARGO['useful_equipment_layout']),work)
    boxes=CARGO['useful_equipment_layout']
    for i,r in enumerate(boxes):
        lo=np.array(r['corner_m']);hi=lo+r['size_m']
        assert min(lo)>=0 and np.all(hi<=np.array(CARGO['hold_m'])+1e-9)
        for other in boxes[:i]:
            p=np.array(other['corner_m']);assert min(np.minimum(hi,p+other['size_m'])-np.maximum(lo,p))<=1e-8
    # Deliberately retain owner-level energy and thermal budgets with their failure cases.
    energy=D['surface_acceptance']
    assert_close(energy['usable_dark_Wh']-energy['worst_111d_draw_Wh'],energy['margin_Wh'])
    assert_close(INNER['lifetime_useful_GWh']-INNER['expected_total_input_GWh'],INNER['net_useful_less_input_GWh'])
    assert D['thermal_LEGACY_SEP'][0]['failed_one_panel_kW']<0
    assert_close(S['assembly']['cold_power_kW'],sum(s['tank_pairs'] for s in STAGES[:3])*P['r2']['zero_boiloff_power_per_hydro_pod_kW'])
    # Conservative circumradius for chord corners and closest inward point on
    # each 15-degree diagonal segment, relative to its own spherical envelope.
    support={}
    for family,diam in [('hydrolox',HY_D),('storable',ST_D)]:
        r=diam/2
        chord=(r+.088)-math.sqrt(2)*.05-r
        brace=(r+.088)*math.cos(math.pi/24)-.028-r
        assert min(chord,brace)>0
        support[family]={'post_to_own_sphere_lower_bound_mm':round(1000*chord,3),
                         'brace_to_own_sphere_lower_bound_mm':round(1000*brace,3)}
    plates={}
    for n in PLATES:
        p=ROOT/'renders'/('logistics_'+n+'.png')
        with Image.open(p) as im:
            assert im.size==(1920,1080) and im.mode=='RGB';im.verify()
        plates[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
    times={}
    for k in ('hero','exploded','section','workshop','power','service','pilot','feeder','fleet','legacy','port','rack'):
        log=(WORK/(k+'.log')).read_text()
        m=re.search(r'Time: (\d+):(\d+\.\d+) \(Saving:',log)
        assert m and 'Blender quit' in log
        times[k]=round(int(m[1])*60+float(m[2]),2)
    report={'revision':'r2','generation':D['generation'],'assemblies':results,'burn_layers':verified,
            'landed_stage':{'pairs':STAGES[-1]['tank_pairs'],'engines':STAGES[-1]['engines'],'tank_center_radius_m':LAND_R},
            'mass':{'departure_wet_kg':upper.m_as('kg'),'customer_kg':work,'bootstrap_kg':surface},
            'pod_support_local_clearance':support,'cargo_boxes_verified':len(boxes),'window_propagation':load(WORK/'map_check.json'),
            'thermal_and_electrical':{'station_cold_load_kW':S['assembly']['cold_power_kW'],'dark_margin_Wh':energy['margin_Wh'],'ten_year_net_inner_GWh':INNER['net_useful_less_input_GWh']},
            'render_seconds':times,'plates':plates,'geometry_scope':'Static drawing and nominal envelopes. Structural loads, flight closeout, deployment, thermal shadowing and plume qualification remain open.'}
    (EXPORT/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print(len(results),'assemblies;',sum(v['valid_STEP_solids'] for v in results.values()),'solids;',len(plates),'plates; stack:',upper)
if __name__=='__main__':validate()
