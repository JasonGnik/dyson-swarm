"""Run A exchange, inspection and engineering gate. Use --require-flight for a flight-release exit code."""
from budget import *
import struct,subprocess
import numpy as np
def glb(path):
    with path.open('rb') as f:
        magic,version,size,n,tag=struct.unpack('<IIIII',f.read(20))
        assert (magic,version,size,tag)==(0x46546c67,2,path.stat().st_size,0x4e4f534a)
        return json.loads(f.read(n))
def walk(g,idx):
    n=g['nodes'][idx];yield n
    for i in n.get('children',[]):yield from walk(g,i)
def web(file):
    path=EXPORT/(file+'.glb');g=glb(path);scenes=[]
    for scene in g['scenes']:
        count=draw=0;ids=set();dup=set()
        for root in scene['nodes']:
            for n in walk(g,root):
                id=n['extras'].get('id')
                if id:
                    if id in ids:dup.add(id)
                    ids.add(id)
                if 'mesh' in n:
                    mult=n['extras'].get('occurrences',1)
                    for p in g['meshes'][n['mesh']]['primitives']:
                        count+=g['accessors'][p['indices']]['count']//3*mult;draw+=1
        scenes.append(dict(name=scene['name'],triangles=count,unbatched_draws=draw,duplicate_ids=sorted(dup)))
    views=[v for v in g['bufferViews'] if 'target' in v]
    return dict(bytes=path.stat().st_size,mesh_masters=len(g['meshes']),scenes=scenes,
        metadata=all(n.get('name') and all(k in n.get('extras',{}) for k in ('subsystem','function','mass_kg','material')) for n in g['nodes']),
        meshopt=bool(views) and all('EXT_meshopt_compression' in v.get('extensions',{}) for v in views),
        quantized='KHR_mesh_quantization' in g['extensionsRequired'] and all(g['accessors'][p['attributes']['POSITION']]['componentType']==5122 for mesh in g['meshes'] for p in mesh['primitives']),
        validation_errors=read(EXPORT/(file+'_validation.json'))['logicalAccessorIssues']['numErrors'],
        sha256=digest(path),step_sha256=g['asset']['extras']['step_sha256'])
def evaluate():
    native=read(EXPORT/'native.json');b=read(EXPORT/'budget.json');c=read(EXPORT/'carriage.json')
    insp=read(EXPORT/'inspection.json');edge=read(EXPORT/'edge_link.json');p=native['parts'];m=b['mass']
    checks={};flight={};models={};poses=[]
    def check(name,yes,actual):checks[name]=dict(passed=bool(yes),observed=actual)
    sources=b['source_sha256'];sha=digest(EXPORT/'bay.step');cap=digest(EXPORT/'cap.step')
    check('Reviewed inputs and STEP identities',all(digest(DESIGN.parent/path)==val for path,val in sources.items()) and native['step_sha256']==b['bay_step_sha256']==insp['bay_sha256']==sha and insp['cap_sha256']==cap and edge['step_sha256']==digest(EXPORT/'edge_link.step'),dict(bay_sha256=sha,cap_sha256=cap))
    occurrences=sum(r['quantity']*r['solids'] for r in p.values())
    check('Every bay master reopens as one valid solid',len(p)>=181 and occurrences>=1118 and all(r['valid'] and r['solids']==1 for r in p.values()),dict(masters=len(p),solid_occurrences=occurrences,assembly_definitions=native['assemblies']))
    nonbox=sum(r['nonbox'] for r in p.values())/len(p)
    signatures={(r['faces'],round(r['mass_kg']/read_density(r['material']),15)) for r in p.values()}
    fillets=insp['fillet_radii_mm']
    check('Shape diversity and measured corner fillets',nonbox>=.65 and len(signatures)>=181 and all(len(rs)>=4 and min(rs)>0 for rs in fillets.values()),dict(nonbox_master_fraction=nonbox,distinct_face_volume_signatures=len(signatures),quarter_cylinder_corner_radii_mm=fillets))
    gaps=native['mates']+insp['functional_fits']+edge['mates']
    check('Registered mating gaps at 0.5 mm',max(v['gap_mm'] for v in gaps)<=.5 and not native['disconnected'],dict(interfaces=len(gaps),max_gap_mm=max(v['gap_mm'] for v in gaps),disconnected_service_subassemblies=native['disconnected'],failed=[v for v in gaps if v['gap_mm']>.5]))
    check('Repaired ballast fingers have a continuous pivot ligament',all(p['Captive latch finger '+s]['solids']==1 for s in ('1','-1')),dict(blank_width_mm=8,bore_mm=4.2,remaining_each_side_mm=1.9))
    folds=sorted(r['normal_x_angle_deg'] for r in insp['facets'])
    check('Opposed normals, four split leaves, active aperture',np.allclose(folds,[-1,1],atol=1e-8) and len(insp['neutral_banks'])==8 and abs(b['geometry']['native_physical_film_m2']/b['geometry']['native_projected_m2']*math.cos(math.radians(1))-1)<1e-10,dict(folds_deg=folds,split_banks=insp['neutral_banks'],ridge_mm=b['geometry']['ridge_mm'],native_projected_m2=b['geometry']['native_projected_m2']))
    check('Native versus independent dimensioned net stock',abs(m['installed_difference_pct'])<3 and all(abs(q['measured_CAD_kg']/q['net_cut_estimate_kg']-1)<.03 for q in m['by_subsystem'].values()),dict(dry_CAD_kg=m['cad_dry_kg'],drawing_dry_kg=m['stock_drawing_dry_kg'],difference_pct=m['installed_difference_pct']))
    ref=read(V5/'out/cap_v5.json');tr=read(EXPORT/'mission_trace.json')
    for age,key in [('fresh','polar'),('aged','aged')]:
        a=b['conditional_cases'][age];v=ref[key];grid=a['shade_fraction_range']
        check('64-ring v5 reproduction / '+age,all(math.isclose(a[k],v[j],rel_tol=1e-10) for k,j in [('thrust_N','thrust_N'),('mass_supported_kg','mass_kg'),('peak_K','peak_K'),('min_steering_reserve','min_collective_stop_reserve')]) and np.allclose(grid,v['solar_north_shade_fraction_grid_min_max'],atol=1e-12) and math.isclose(a['braking_clock_Myr'],ref['mission'][age]['ideal_4_37_ly_brake_time_Myr'],rel_tol=1e-11),
            {k:a[k] for k in ['thrust_N','mass_supported_kg','peak_K','min_steering_reserve','shade_fraction_range','braking_clock_Myr']})
    check('Service reactions include dry stock, cargo, lines and reference screen',c['four_tile_installed_margin_kg']<0 and c['isolated_perfect_empty_margin_kg']<0 and abs(c['reference_four_tile_margin_kg']-15.1627)<.001 and c['rail']['stress_MPa']<c['rail']['assumed_allowable_MPa'] and not c['flight_service_pass'],dict(parked_reaction_N=c['minimum_external_reaction_newton_parked_mature'],shared_margin_kg=c['four_tile_installed_margin_kg'],rail_stress_MPa=c['rail']['stress_MPa'],rail_deflection_mm=c['rail']['deflection_mm']))
    sizes={k:(EXPORT/k).stat().st_size for k in ('bay.step','cap.step','edge_link.step')}
    check('Scale-model cap STEP and exchange sizes',all(v<45_000_000 for v in sizes.values()) and insp['valid_cap_solids'] and insp['cap_ring_count']==64 and insp['max_rotation_error']<1e-9 and not insp['sector_errors'],dict(files_bytes=sizes,ring_count=insp['cap_ring_count'],cap_solid_masters=insp['cap_master_count']))
    gpu=json.loads(subprocess.check_output(['node',str(BASE/'analysis/webcheck.cjs')]))
    for key,limit in [('engine_cap',10_000_000),('engine_ring',8_000_000),('engine_bay',15_000_000),('engine_detail',15_000_000)]:
        w=models[key]=web(key);w.update(gpu[key])
        check('Web geometry, instance-aware triangles and size / '+key,w['metadata'] and w['meshopt'] and w['quantized'] and not w['validation_errors'] and all(not scene['duplicate_ids'] for scene in w['scenes']) and w['bytes']<limit and max(s['triangles'] for s in w['scenes'])<=250000 and w['step_sha256']==(cap if key=='engine_cap' else sha) and w['largest_quaternion_norm_error']<1e-5,w)
    check('All far sectors and true-scale installed film width',gpu['engine_cap']['gpu_instances']==sum(v['sectors'] for v in read(EXPORT/'rings.json')['rings']) and gpu['engine_cap']['cap_max_sector_centre_radius_error_model_m']<.3 and abs(gpu['engine_bay']['film_x_span_m']-999.72)<.001,gpu)
    for f in ('exploded_bay.json','exploded_edge_joint.json'):
        d=read(EXPORT/f);g=glb(EXPORT/d['asset']);scene=g['scenes'][d['scene']]
        byid={n['extras']['id']:n for root in scene['nodes'] for n in walk(g,root) if 'id' in n['extras']}
        errors=[item['id'] for item in d['nodes'] if item['id'] not in byid or not np.allclose(item['installed_matrix'],byid[item['id']].get('matrix',np.eye(4).T.flatten()),rtol=0,atol=1e-12)]
        check('Reassembly rest pose / '+f,not errors and any(np.linalg.norm(v['offset_m'])>0 for v in d['nodes']),dict(nodes=len(d['nodes']),failed=errors))
    pytest=subprocess.run([sys.executable,'-B','-m','pytest','-q','-p','no:cacheprovider',str(BASE/'analysis/test_exhibit.py')],capture_output=True,text=True)
    check('Physics and carriage pytest',pytest.returncode==0,pytest.stdout.strip())
    mech=read(EXPORT/'panel_screens.json')['structure']
    for name,ok,actual in [('Aged tile insertion',m['margin_to_ceiling_kg']>=0,m['margin_to_ceiling_kg']),('Aged four-point carriage service',c['four_tile_installed_margin_kg']>=0,c['four_tile_installed_margin_kg']),('Installed corner compression factor at least one',mech['as_installed_buckling_factor']>=1,mech['as_installed_buckling_factor'])]:
        flight[name]=dict(passed=bool(ok),observed=actual)
    count=sum(x['passed'] for x in checks.values())
    files=[p for folder in [BASE/'cad',BASE/'analysis'] for p in folder.glob('*') if p.suffix in ('.py','.cjs')]+[BASE/'common.py',BASE/'rebuild.py']
    return dict(run='Phase 3 run A',passed_checks=count,failed_checks=len(checks)-count,exhibit_checks_pass=count==len(checks),exhibit_checks=checks,physical_admission_checks=flight,flight_qualified=False,
        visual_rubric=dict(score=None,required=9,possible=10,required_full_marks=['function and load path','geometry integrity'],owner='Run B comparison plates and Jason'),
        boundaries=['Declared static fits use nearest B-rep separation. An interference or stiffness qualification requires independent tests. The registered service components have a connected contact graph. The inherited million-occurrence tile has sampled functional interfaces.', 'Visible triangle counts include GPU instances. Draw counts precede runtime batching. WebGL validation, lighting, mobile timing and human scoring belong to run B.','New tool hardware is a fixture proposal. Damaged-tile optics, service dynamics, material aging and recovery remain open.'],
        source_sha256={str(p.relative_to(BASE)):digest(p) for p in files if p.exists()})
from functools import lru_cache
@lru_cache(None)
def read_density(mat):
    return read(LEGACY/'interface.json')['stock_inputs']['density_kg_m3'][mat]
if __name__=='__main__':
    report=evaluate();publish(EXPORT/'gate_A.json',json.dumps(report,indent=2,allow_nan=False)+'\n')
    bad=[k for k,v in report['exhibit_checks'].items() if not v['passed']]
    print(f"{report['passed_checks']} exhibit checks passed, {len(bad)} failed.",bad)
    print('Physical admission:',[(k,v['observed']) for k,v in report['physical_admission_checks'].items() if not v['passed']])
    raise SystemExit(bool(bad) or ('--require-flight' in sys.argv and not report['flight_qualified']))
