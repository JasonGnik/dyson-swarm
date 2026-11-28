"""Native STEP -> true-metre GPU instances and local inspection scenes with stable part IDs."""
import json
import subprocess
import sys
from collections import defaultdict
from functools import lru_cache
from tempfile import TemporaryDirectory
import numpy as np
import hardware as h
from core import pose
sys.path.insert(0,str(h.ROOT/'design/engine/exhibit/cad'))
from lod import Scene, metric, collector_web, decode
from exchange_caplan import save

class CaplanScene(Scene):
    def __init__(self, work, source_hash):
        from pathlib import Path
        self.work=Path(work)
        self.light=True
        self.meshes={}; self.mats={}; self.textures={}
        self.file=(self.work/'web.bin').open('wb')
        self.doc=dict(asset=dict(version='2.0',generator='Caplan ladder / build123d 0.13 + meshoptimizer',
                                 extras=dict(step_sha256=source_hash,length_unit='m',
                                             axes='Y up and away from Sun; local origin on station')),
                      extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],
                      nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],scenes=[],scene=0)

def main():
    bom=json.loads((h.EXPORT/'assembly.json').read_text())
    source=h.EXPORT/'caplan_station.step'
    root,solids,graph=decode(source)
    @lru_cache(None)
    def mass(n):
        if n in solids:return bom['parts'][n]['unit_mass_kg']
        return sum(mass(c) for _,c,_ in graph[n])
    h.station()
    def metadata(n,identifier):
        sub=(h.parts if n in solids else h.groups)[n].sub
        material=bom['parts'][n]['material'] if n in solids else 'multi-material assembly'
        return dict(id=identifier,subsystem=sub,material=material,mass_kg=mass(n),
                    function=(n+'. ' if n in solids else '')+h.FUNCTION[sub],readiness=h.READY[sub])
    def leaves(n,m):
        if n in solids:
            yield n,m
        else:
            for _,child,transform in graph[n]:
                yield from leaves(child,m@transform)
    for overall in (True,False):
        name='caplan_overall' if overall else 'caplan_modules'
        with TemporaryDirectory(dir=h.Path(__file__).resolve().parent,prefix='mesh-') as work:
            s=CaplanScene(work,bom['step_sha256'])
            def mesh(n):return s.mesh_body(n,solids[n],bom['parts'][n]['finish'])
            if overall:
                parent=s.scene(root,metadata(root,'station'))
                by_master=defaultdict(list)
                for n,m in leaves(root,pose()):by_master[n].append(m)
                for n,instances in by_master.items():
                    s.instances(parent,n,metadata(n,n),mesh(n),instances)
                from polar_field import add_field
                add_field(s,json.loads((h.EXPORT/'caplan_design.json').read_text()))
            else:
                unit=h.train()
                for key in ('reactor','primary','return','collector','separator','receiver','wing1','keel'):
                    n=unit.children[key].obj.name
                    parent=s.scene(n,metadata(n,key))
                    offsets=[]; visibility=[]
                    for label,leaf,m in graph[n]:
                        identifier=f'{key}/{label}'
                        mi,de,_=mesh(leaf)
                        s.attach(parent,s.node(leaf,metadata(leaf,identifier),metric(m)@de,mesh=mi))
                        if key=='reactor':
                            z=m[2,3]*.001
                            if label.startswith('head'):
                                delta=[0,0,6*np.sign(z)]
                            elif label.startswith('pickup'):delta=[0,0,8+2*int(label[6:])]
                            elif label in ('bias','hoop'):delta=[0,0,-26 if label=='hoop' else 26]
                            elif label=='liner':delta=[0,0,19]
                            elif label=='blanket':delta=[0,0,-19]
                            elif label.startswith('field'):delta=[0,0,2.6*z]
                            else:delta=[0,0,0]
                            if label in ('shell','blanket','bias','hoop') or label.startswith('field'):visibility.append(identifier)
                        elif key in ('primary','return'):
                            # Each stage travels along the bore; service ties move radially out.
                            z=m[2,3]*.001
                            if label.startswith('ring'):delta=[0,0,.85*z]
                            else:
                                xy=m[:2,3]*.001
                                delta=[*xy*.55,.85*z]
                        else:continue
                        offsets.append(dict(id=identifier,delta_m=list(delta)))
                    if offsets:
                        save('exploded_'+key+'.json',dict(scene=key,model='caplan_modules.glb',
                            source_step_sha256=bom['step_sha256'],frame='add to local node translation in STEP-aligned scene-parent axes (m), before scene Y-up transform',
                            interpolate='installed + t * delta_m, 0 <= t <= 1; keep rotation and scale',
                            hide_for_bore_inspection=visibility,parts=offsets))
            collector_web.pad(s.file)
            s.doc['buffers']=[{'byteLength':s.file.tell()}]
            s.file.close()
            from pathlib import Path
            (Path(work)/'web.json').write_text(json.dumps(s.doc,separators=(',',':')))
            dest=Path(work)/(name+'.glb')
            subprocess.run(['node',str(h.COLLECTOR/'pack.cjs'),work,str(dest)],check=True)
            for p in (dest,dest.with_name(name+'_validation.json')):p.replace(h.EXPORT/p.name)
            print(name,len(s.doc['meshes']),'mesh masters',flush=True)
if __name__=='__main__':main()
