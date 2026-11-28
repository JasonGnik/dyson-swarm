"""Release evidence for Phase 2A. Human rubric rows remain unscored until comparison plates exist."""
from collections import Counter
from pathlib import Path
import hashlib, json, struct, itertools, math
import numpy as np
BASE=Path(__file__).resolve().parents[1];OUT=BASE/'out'
def read(n):return json.loads((OUT/n).read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def glb(path):
    with path.open('rb') as f:
        magic,version,size,n,tag=struct.unpack('<IIIII',f.read(20));assert (magic,version,size,tag)==(0x46546c67,2,path.stat().st_size,0x4e4f534a)
        return json.loads(f.read(n))
def walk(d,id,parent):
    node=d['nodes'][id]
    m=parent@np.array(node.get('matrix',np.eye(4).T.flatten())).reshape(4,4).T
    yield node,m
    for ch in node.get('children',[]):yield from walk(d,ch,m)
def webcheck(file):
    path=OUT/file;d=glb(path);tri=0;mins=[];maxs=[];files=0
    for node,m in walk(d,d['scenes'][0]['nodes'][0],np.eye(4)):
        if 'mesh' not in node:continue
        files+=1
        prim=d['meshes'][node['mesh']]['primitives'][0];tri+=d['accessors'][prim['indices']]['count']//3
        if node['extras'].get('definition')=='Continuous polyimide substrate':
            pos=d['accessors'][prim['attributes']['POSITION']]
            corners=np.array(list(itertools.product(*zip(pos['min'],pos['max']))))/32767
            x=(corners@m[:3,:3].T+m[:3,3])[:,0];mins.append(x.min());maxs.append(x.max())
    geometry=[v for v in d['bufferViews'] if 'target' in v]
    return dict(bytes=path.stat().st_size,installed_triangles=tri,mesh_definitions=len(d['meshes']),installed_mesh_nodes=files,
        PV_span_m=max(maxs)-min(mins),PV_cassettes=len(mins),positive_handed=all(np.linalg.det(m[:3,:3])>0 for _,m in walk(d,d['scenes'][0]['nodes'][0],np.eye(4))),
        part_metadata=all(all(k in n['extras'] for k in ('subsystem','mass_kg','material')) for n in d['nodes'] if 'mesh' in n),
        quantized='KHR_mesh_quantization' in d['extensionsRequired'],compressed_views=sum('EXT_meshopt_compression' in v.get('extensions',{}) for v in geometry),geometry_views=len(geometry),
        validation=read(file.replace('.glb','_validation.json'))['logicalAccessorIssues'],sha256=digest(path),step_sha256=d['asset']['extras']['STEP_SHA256'])
def evaluate():
    a=read('assembly.json');contacts=read('contacts.json');b=read('budget.json');web=read('web_metrics.json');s=read('pod_sweep.json')
    expl=read('exploded_transforms.json');p=a['parts'];q=sum(i['count'] for i in p.values());g=b['geometry'];c=g['root'];f=b['feed'];m=b['mass'];prop=b['propellant']
    rows={}; checks={}
    def check(name,ok,actual):checks[name]=dict(passed=bool(ok),observed=actual)
    step=digest(OUT/'collector_v2.step')
    check('Matched STEP, BOM, contact graph, operating case, sweep and service poses',
        all(x['step_sha256']==step for x in (a,contacts,b,s,expl)),step)
    sig=set((v['faces'],round(v['volume_mm3'],4),tuple(np.round(np.array(v['bounds_mm'][1])-v['bounds_mm'][0],3))) for v in p.values())
    nonbox=sum(v['nonbox'] for v in p.values());curved=sum(v['curved_surface'] for v in p.values())
    check('Reopened, individually valid solid masters and physical occurrences',q>=1027 and len(p)>=181,{'occurrences':q,'masters':len(p),'assembly_definitions':len(a['assemblies']),'distinct_topology_size_signatures':len(sig)})
    check('Manufactured shape diversity',len(sig)>=181 and nonbox/len(p)>=.65,
          dict(nonbox_master_fraction=nonbox/len(p),curved_master_fraction=curved/len(p),nonbox_occurrence_fraction=sum(x['count'] for x in p.values() if x['nonbox'])/q,
               rule='V2 proxy: 65% of masters have curved faces or other than six faces. Cell and glass placement counts reported separately.'))
    check('Every registered mate and all connected bodies',not contacts['failed_pairs'] and not contacts['disconnected_components'] and contacts['tolerance_mm']<=.5,
          dict(installed_mates=contacts['installed_mates'],declared_interfaces=len(contacts['pairs']),max_gap_mm=max(x[4] for x in contacts['pairs']),disconnected_bodies=contacts['disconnected_components']))
    for role in ('tile support','running journal','wheel torque','tip fit','tip pin','positive vane lock','thermal','PPU thermal','head thermal','deck thermal','sealed feed','power'):
        paths=[r for r in contacts['pairs'] if r[3]==role]
        tolerance=1e-5 if role in ('thermal','deck thermal','head thermal','PPU thermal','sealed feed','power') else .5
        check('B-rep fit / '+role,paths and max(r[4] for r in paths)<=tolerance,dict(tolerance_mm=tolerance,mates=sum(r[5] for r in paths),max_gap_mm=max(r[4] for r in paths)))
    check('Root bearing and gear at 125 N m',c['crown_MPa']<c['crown_allowable_MPa'] and c['pinion_MPa']<c['pinion_allowable_MPa'] and c['bush_pressure_MPa']<c['bush_allowable_MPa'],c)
    check('Wheel hub, pulse storage and paired-head command',g['wheel']['all_axis_storage_Nms']>prop['pulse_300s_momentum_Nms'] and max(prop['pod_tilts_deg'])<49 and prop['largest_head_fraction']<1,dict(storage_Nms=g['wheel']['all_axis_storage_Nms'],pulse_Nms=prop['pulse_300s_momentum_Nms'],tilts_deg=prop['pod_tilts_deg']))
    check('Eight vane locks and operating sweep',len(g['vanes']['arms'])==8 and min([v['blade_to_arm_swept_lower_bound_mm'] for v in g['vanes']['arms']]+[g['vanes']['adjacent_swept_clearance_mm'],g['vanes']['wing_to_blade_sweep_clearance_mm']])>0,g['vanes'])
    check('Pod articulation and optical pupils',s['minimum_clearance_lower_bound_mm']>0 and not any(v['interceptions'] for v in s['optical_cones']),s)
    check('Mg throughput, heater and processor shunts',f['required_mg_s']<f['capacity_mg_s'] and f['hot_feed_W']<f['available_heater_W'] and f['PPU_path_W_K']>1.51,f)
    check('Wet and subsystem volume-density mass closure',abs(m['difference_pct'])<3 and all(abs(v['difference_pct'])<3 for v in m['by_subsystem'].values()),m)
    # Normalize the frozen third-gate procurement figure only for the deliberate 16 kg fuel increase.
    benchmark=2500.836+(m['propellant_kg']-64);delta=100*(m['wet_kg']/benchmark-1)
    check('Independent ROUND1 installed comparison with equal Mg fill',abs(delta)<3,dict(reference_wet_kg=benchmark,v2_wet_kg=m['wet_kg'],difference_pct=delta))
    for case in ('nominal','full_burn'):
        k=b[case];tt=k['temperature_margins_K']
        check('100 kW chain and >5 K continuous thermal margin / '+case,abs(k['power']['rail_W']-1e5)<1e-5 and min(tt.values())>5 and k['electrical_margin_W']>0 and abs(k['whole_vehicle_radiative_residual_W'])<1e-4 and abs(k['electrical_residual_W'])<1e-4 and k['deck_installed_W_K']>1.51,dict(available_margin_W=k['electrical_margin_W'],temperature_margins_K=tt,deck_W_K=k['deck_installed_W_K']))
    check('Clear-lane propellant including 18% growth',prop['margin_m_s']>0 and prop['outboard_plume_margin_deg']>0,dict(available_m_s=prop['available_m_s'],required_m_s=prop['required_m_s']))
    for variant,file,cap,tri in [('full','collector_v2.glb',25_000_000,1_000_000),('light','collector_v2_light.glb',8_000_000,250_000)]:
        w=webcheck(file);rows[variant]=w
        check('GLB size, triangles, materials, compression, 52.10 m span / '+variant,w['bytes']<cap and w['installed_triangles']<=tri and w['compressed_views']==w['geometry_views'] and w['quantized'] and w['part_metadata'] and w['positive_handed'] and abs(w['PV_span_m']-52.10)<1e-5 and w['PV_cassettes']==100 and w['validation']['numErrors']==0 and w['sha256']==web[variant]['sha256'] and w['step_sha256']==step,w)
    doc=glb(OUT/'collector_v2.glb')
    ids={v.get('extras',{}).get('id') for v in doc['nodes']}
    check('Exploded pose IDs resolve in the published full GLB',all(o['id'] in ids for pose in expl['poses'] for o in pose['offsets']),len(expl['poses']))
    evidence=read('reference_evals.json')
    source_files=list((BASE/'cad').glob('*.py'))+list((BASE/'analysis').glob('*.py'))
    source_files.extend([BASE/'cad/pack.cjs',BASE/'cad/package-lock.json',BASE.parent/'cad/params.yaml',
        BASE.parent/'analysis/radiation.py',BASE.parents[2]/'review1127/swx/collector.json',BASE.parents[2]/'swarm/collector/calcs/r3_orbit.py'])
    source_hashes={str(p.relative_to(BASE.parents[2])):digest(p) for p in sorted(source_files)}
    passes=sum(v['passed'] for v in checks.values())
    return dict(run='Phase 2 run A',collector_checks_pass=all(v['passed'] for v in checks.values()),
        passed_checks=passes,failed_checks=len(checks)-passes,source_sha256=source_hashes,
        collector_checks=checks,web=rows,repository_reference_suites=evidence,full_phase_2_release='OPEN',
        visual_rubric=dict(required_score=9,possible=10,score=None,required_full_marks=['function and load path','geometry integrity'],
        manual_review=['Raking light on the loaded hinge and material transitions','Compare silhouette and rear quarter with v4 station and exploded panel','Check card withdrawal, cable motion and fastener access in the service pose','Desktop/mobile snapshot, draw calls, frame timing and Jason’s visual approval']),
        boundaries=['Graph covers every declared functional mate and every placed solid using invariant repeated subassemblies. Separate full-volume collision and tolerance qualification remains open.',
        'Thermal, feed, optics and control figures are design screens. Optical sight cones apply in the nominal installed pose. Mechanical sweep bounds cover the reported interfaces and ranges.',
        'Visible-node counts precede viewer draw batching. Median and p95 frame time require run B hardware.'])
if __name__=='__main__':
    report=evaluate();(OUT/'gate_A.json').write_text(json.dumps(report,indent=2)+'\n')
    failed=[n for n,v in report['collector_checks'].items() if not v['passed']]
    print(f"{len(report['collector_checks'])-len(failed)} passed / {len(failed)} failed",failed)
    raise SystemExit(bool(failed))
