"""Rebuild changed stages with bounded memory. Run with the project's build123d interpreter and -B."""
from pathlib import Path
import argparse,fcntl,os,sys,subprocess
from tempfile import TemporaryDirectory
from common import *
CAD=BASE/'cad'; A=BASE/'analysis'
nodes=['gltf-validator','meshoptimizer']
web_inputs=[CAD/'labels.py',COLLECTOR/'web.py',COLLECTOR/'pack.cjs',COLLECTOR/'package-lock.json',*[COLLECTOR/'node_modules'/n/'package.json' for n in nodes],CAD/'lod.py']
geometry=[CAD/'exchange.py',CAD/'service_node.py',COLLECTOR/'core.py']
refs=[V5/'params.yaml',DESIGN/'params.yaml',V5/'out/cap_v5.json']
stages=[]
def stage(name,cmd,inputs,outputs):
    stages.append((name,cmd,[BASE/'common.py',*inputs],[EXPORT/p for p in outputs]))
stage('optics',[A/'optics.py'],[A/'optics.py',*refs,*[V5/'calcs'/n for n in ['transport.py','observer.py']]],['optical_cases.json','photon_flow.json'])
stage('bay',[CAD/'exchange.py','bay'],[*geometry,LEGACY/'panel.step'],['bay.step'])
stage('native',[CAD/'exchange.py','audit'],[*geometry,LEGACY/'interface.json',LEGACY/'stock.json',V5/'panel/materials/component.py',EXPORT/'bay.step'],['native.json'])
stage('cap',[CAD/'cap.py'],[*geometry,CAD/'cap.py',*refs[:2]],['cap.step','rings.json'])
stage('edge',[CAD/'edge_link.py'],[*geometry,CAD/'edge_link.py',LEGACY/'interface.json'],['edge_link.step','edge_link.json'])
stage('budget',[A/'budget.py'],[A/'budget.py',*refs,LEGACY/'interface.json',LEGACY/'mass_properties.json',EXPORT/'native.json',EXPORT/'optical_cases.json',V5/'panel/analysis/mechanics.py',V5/'panel/analysis/thermal.py',V5/'out/optical_study.json',LEGACY/'panel.step',LEGACY/'stock.json',V5/'notes/method.md',DESIGN/'review1127/ENG.md',*[V5/'calcs'/f for f in ('release.py','study.py','transport.py','observer.py')]],['budget.json','budget.md','panel_screens.json','mission_trace.json','carriage.json'])
for mode,key in [('far','cap'),('near','bay'),('mid','ring'),('detail','detail')]:
    extra={'far':[CAD/'cap.py',EXPORT/'cap.step',EXPORT/'rings.json',EXPORT/'optical_cases.json'],
        'near':[LEGACY/'stock.json'],'mid':[LEGACY/'layout.py',LEGACY/'params.yaml',EXPORT/'edge_link.step',EXPORT/'edge_link.json',EXPORT/'rings.json',EXPORT/'optical_cases.json'],'detail':[]}[mode]
    poses={'near':['exploded_bay.json'],'detail':['exploded_edge_joint.json']}.get(mode,[])
    stage(mode,[CAD/'lod.py',mode],[*geometry,*web_inputs,*extra,*([EXPORT/'native.json',EXPORT/'bay.step'] if mode!='far' else [])],[f'engine_{key}.glb',f'engine_{key}_validation.json',*poses])
stage('inspection',[CAD/'inspection.py'],[*geometry,CAD/'inspection.py',LEGACY/'interface.json',*[EXPORT/x for x in ['bay.step','cap.step','native.json','rings.json','optical_cases.json']]],['lod.json','inspection.json'])
def fingerprint(paths):
    return {str(p.relative_to(DESIGN)):digest(p) for p in paths}
def run(runtime):
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--force',action='store_true');args=parser.parse_args()
    state=CAD/'checkpoints.json';records=read(state) if state.exists() else {}
    if hasattr(os,'sched_getaffinity'):os.sched_setaffinity(0,sorted(os.sched_getaffinity(0))[:8])
    env=dict(os.environ,OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1',XDG_CACHE_HOME=str(runtime),TMPDIR=str(runtime))
    for name,cmd,inputs,outputs in stages:
        key=fingerprint(inputs)
        if not args.force and records.get(name,{}).get('inputs')==key and all(p.is_file() for p in outputs) and records[name]['outputs']==fingerprint(outputs):
            print('Verified checkpoint',name,flush=True);continue
        print('Running',name,flush=True)
        subprocess.run([sys.executable,'-B',*cmd],env=env,check=True)
        records[name]=dict(inputs=key,outputs=fingerprint(outputs));publish(state,records)
    subprocess.run([sys.executable,'-B',A/'gate.py'],env=env,check=True)
if __name__=='__main__':
    with open(__file__) as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        with TemporaryDirectory(prefix='runtime-',dir=CAD) as runtime:run(runtime)
