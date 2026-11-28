"""Verify Run A exchange, numerical reproduction and physical admission independently."""
from collections import Counter
import json
import math
import struct
import subprocess
import sys
import ladder as l

def gltf(path):
    with path.open('rb') as f:
        magic,version,size,length,tag=struct.unpack('<5I',f.read(20))
        assert (magic,version,size,tag)==(0x46546c67,2,path.stat().st_size,0x4e4f534a)
        return json.loads(f.read(length))

def evaluate():
    ex=l.EXPORT
    get=lambda n:l.read(ex/n)
    cad=get('assembly.json');parts=cad['parts'];contacts=get('contacts.json')
    budget=get('mass_budget.json');d=get('caplan_design.json');s=get('swarm_requirements.json')
    sim=get('sim_params.json');bore=get('bore_clearance.json');standalone=get('module_exchange.json')
    checks={};report={}
    def check(name,ok,**observed):
        checks[name]=dict(passed=bool(ok),observed=observed)
    digest=l.sha(ex/'caplan_station.step')
    check('Matched reopened STEP, mass, fits, bore and module files',all(x==digest for x in
          (cad['step_sha256'],contacts['step_sha256'],budget['source_step_sha256'],d['working_bank']['source_step_sha256'],
           standalone['source_step_sha256'],bore['source_step_sha256'])),sha256=digest)
    native_total=sum(p['count'] for p in parts.values())
    check('Valid named STEP products and distinct stock dimensions',
          native_total>=1027 and len(parts)>=181 and all(p['volume_mm3']>0 for p in parts.values()),
          masters=len(parts),occurrences=native_total,assemblies=len(cad['assemblies']),
          evidence='native.reopen checks one valid solid per master, same volumes, all XCAF placements and names before publication')
    shapes={(p['faces'],round(p['volume_mm3'],3)) for p in parts.values()}
    nonbox=sum(p['nonbox'] for p in parts.values())/len(parts)
    check('Anti-Lego shape diversity and material transitions',len(shapes)>=181 and nonbox>=.65 and
          len(set(p['material'] for p in parts.values()))>=10,
          distinct_topology_volume_signatures=len(shapes),nonbox_fraction=nonbox,
          material_count=len(set(p['material'] for p in parts.values())))
    roles=Counter(r[3] for r in contacts['pairs'])
    # Recompute connectivity from measured edges rather than relying only on the published failed list.
    isolated=[]
    for name,children in cad['assemblies'].items():
        ids={c['id'] for c in children}; graph={k:set() for k in ids}
        for group,a,b,role,gap,mult in contacts['pairs']:
            if group==name and gap<=.5:
                x,y=a.split('/')[0],b.split('/')[0];graph[x].add(y);graph[y].add(x)
        visited=set();stack=[next(iter(ids))]
        while stack:
            k=stack.pop()
            if k not in visited:visited.add(k);stack.extend(graph[k]-visited)
        if ids-visited:isolated.append(name)
    check('Every installed solid connected through reopened mates',
          not isolated and not contacts['failed_pairs'] and not contacts['disconnected_components'] and
          max(r[4] for r in contacts['pairs'])<=.5,
          installed_mates=contacts['installed_mates'],declared=len(contacts['pairs']),isolated=isolated,
          max_gap_mm=max(r[4] for r in contacts['pairs']),tolerance_mm=.5)
    check('Interface coverage across mechanical, cryogenic, power and heat paths',
          all(roles[k] for k in ('gas path','thermal saddle','power','winding seat','vacuum seal','thread envelope','frame','continuous splice')),
          roles=dict(roles))
    check('Interior 75 percent of the three graded bores clears the structure',
          len(bore['bores'])==3 and all(v['candidate_solid_checks']>0 and not v['obstructions'] for v in bore['bores']),bores=bore['bores'])
    diffs={k:100*(v['cad_kg']/v['stock_kg']-1) for k,v in budget['by_subsystem'].items()}
    diff=100*(budget['cad_kg']/budget['stock_kg']-1)
    check('Independent net stock and CAD density mass closure',max(abs(v) for v in [diff,*diffs.values()])<3,
          cad_kg=budget['cad_kg'],stock_kg=budget['stock_kg'],difference_pct=diff,subsystem_difference_pct=diffs)
    check('Matched standalone STEP products within byte limits',len(standalone['modules'])==7 and
          all(l.sha(ex/k)==v['sha256'] and (ex/k).stat().st_size<45000000 for k,v in standalone['modules'].items())
          and (ex/'caplan_station.step').stat().st_size<45000000,station_bytes=(ex/'caplan_station.step').stat().st_size,
          modules=standalone['modules'])
    for name,limit in [('caplan_overall',10000000),('caplan_modules',15000000)]:
        file=ex/(name+'.glb');g=gltf(file)
        valid=get(name+'_validation.json')
        issue=valid['logicalAccessorIssues']
        measured=dict(bytes=file.stat().st_size,scenes=[sc['name'] for sc in g['scenes']],meshes=len(g['meshes']),
                      decoded_views=valid['decodedMeshoptViews'],errors=issue['numErrors'],warnings=issue['numWarnings'],sha256=l.sha(file))
        annotated=all(node.get('name') and all(k in node['extras'] for k in ('subsystem','material','mass_kg','function','readiness','id')) for node in g['nodes'])
        compressed=all('EXT_meshopt_compression' in v.get('extensions',{}) for v in g['bufferViews'])
        check('GLB compression, provenance, metadata and size / '+name,
              measured['bytes']<limit and annotated and compressed and not measured['errors'] and
              'KHR_mesh_quantization' in g['extensionsRequired'] and g['asset']['extras']['step_sha256']==digest,**measured)
    gpu=json.loads(subprocess.check_output(['node',str(l.BASE/'analysis/instances.cjs'),str(ex)]))
    check('GPU instance inventory, right-handed placement and native metre span',
          gpu['counts']=={k:v['count'] for k,v in parts.items()} and abs(gpu['span_m']-6000)<.001 and
          gpu['normError']<1e-5 and abs(gpu['fieldBanks']-d['layout']['max_one_pole_banks'])<1,
          installed_count=sum(gpu['counts'].values()),span_m=gpu['span_m'],quaternion_error=gpu['normError'],
          weighted_polar_field_banks=gpu['fieldBanks'])
    ids={n['extras']['id'] for n in gltf(ex/'caplan_modules.glb')['nodes']}
    for k in ('reactor','primary','return'):
        pose=get('exploded_'+k+'.json')
        offsets={p['id'] for p in pose['parts']}
        check('Exploded transforms cover the published subtree / '+k,
              offsets=={i for i in ids if i.startswith(k+'/')} and len(offsets)==len(pose['parts']) and
              any(math.hypot(*p['delta_m'])>0 for p in pose['parts']) and pose['source_step_sha256']==digest,
              parts=len(offsets))
    expected,sw=l.calculate()
    check('Engineering and simulator exports replay from source',all(expected[k]==v for k,v in d.items() if k in expected) and
          sw==s and l.simulation(expected,sw)==sim and all(l.sha(l.historical_input(k))==v for k,v in d['source_sha256'].items()),
          profiles=list(sim['profiles']),source_files=len(d['source_sha256']))
    secular=get('planetary_screen.json')
    branches=secular['cases']
    check('Orbit-screen evidence covers both legs and both secular models',
          secular==d['planetary_screen'] and all(set(v)=={'nominal','tuned'} for v in branches.values())
          and all(v['peak_delta_e'][-1]>.01 for v in branches['helium_ideal'].values())
          and all(v['within_30pct_margin'] for v in branches['electric'].values()),
          helium_Neptune_peak_delta_e=[v['peak_delta_e'][-1] for v in branches['helium_ideal'].values()],
          outflow_Neptune_peak_delta_e=[v['peak_delta_e'][-1] for v in branches['electric'].values()])
    test=subprocess.run([sys.executable,'-B','-m','pytest','-q','-p','no:cacheprovider',
                         str(l.BASE/'analysis/test_ladder.py')],capture_output=True,text=True)
    check('Numerical regression suite',test.returncode==0,pytest=test.stdout.strip().splitlines()[-1] if test.stdout else test.stderr)
    t=d['thermal_per_train'];f=d['fuel']
    report['physical_admission']={
        'net_active_flight_thrust_admitted_N':0,'flight_qualified':False,
        'hot_emitting_area':dict(passed=t['hot_headroom_W']>0,conditional_margin_W=t['hot_headroom_W']),
        'solid_fin_transport':dict(passed=t['solid_fin_heat_limit_W']>=d['train']['hardware_residual_W'],maximum_W_for_150K_drop=t['solid_fin_heat_limit_W'],required_W=d['train']['hardware_residual_W']),
        'full_bore_burning_inventory_hover':dict(passed=f['thermal_bore_hover_margin_kg']>0,margin_kg=f['thermal_bore_hover_margin_kg']),
        'open_measurements':['incremental Sun-coupled escape','dense-plume capture','net triple-alpha plant','correlated paired shutdown and polar handover','stellar spectra, Earth forcing, Neptune and cloud response']}
    report.update(run='A',exchange_passed=all(v['passed'] for v in checks.values()),
                  passed_checks=sum(v['passed'] for v in checks.values()),failed_checks=sum(not v['passed'] for v in checks.values()),
                  checks=checks,human_visual_rubric=dict(score=None,threshold='9/10 including full function and geometry marks',review='Run B renders and Jason sign-off'),
                  coverage='Registered B-rep mates and central bores. Contact distance alone admits intersecting joints. Contact area, preload, all-part collisions, deformed shapes and creep require further qualification.')
    return report
if __name__=='__main__':
    result=evaluate()
    if l.EXPORT.name!='run_A':l.save('gate_A.json',result)
    print(result['passed_checks'],'passed,',result['failed_checks'],'failed',
          [k for k,v in result['checks'].items() if not v['passed']])
    raise SystemExit(not result['exchange_passed'])
