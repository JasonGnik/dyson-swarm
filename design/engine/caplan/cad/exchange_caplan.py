"""Reopen the XCAF assembly and measure dimensioned stock and every registered mate."""
import json
import sys
from pathlib import Path
import hardware as h
import native
from core import groups, parts
from functools import lru_cache
from collections import defaultdict

def save(name, data):
    path=h.EXPORT/name
    tmp=path.with_suffix(path.suffix+'.partial')
    tmp.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
    tmp.replace(path)

def main():
    root=h.station()
    file=h.EXPORT/'caplan_station.step'
    native.STEP=file
    native.write=save
    if '--reuse' not in sys.argv:
        native.STEP=file.with_suffix('.partial.step')
        native.step(root)
        native.STEP.replace(file)
        native.STEP=file
    native.reopen(root)
    native.inspect(root,True)
    # Reference helper uses numeric bounds correctly, but its coordinate legend is for the collector.
    path=h.EXPORT/'assembly.json'; data=json.loads(path.read_text())
    data['units']='mm, right handed, +Z away from Sun'
    save(path.name,data)
    bom=defaultdict(lambda:dict(cad_kg=0., stock_kg=0.))
    for p in data['parts'].values():
        bucket=bom[p['subsystem']]
        for field,v in [('cad_kg','volume_mm3'),('stock_kg','drawing_volume_mm3')]:
            bucket[field]+=p[v]*p['count']*1e-9*p['density_kg_m3']
    save('mass_budget.json',dict(source_step_sha256=data['step_sha256'],by_subsystem=bom,
        cad_kg=sum(q['cad_kg'] for q in bom.values()),stock_kg=sum(q['stock_kg'] for q in bom.values()),
        basis=('Installed dry material, including directly wetted tube walls and absorber sleeves. Operating lithium and plant allowances are added in the future design case.' if h.FUTURE else
               'Installed dry material including converter blanket and liquid wick charge. Dimensioned net stock versus reopened solid volume at equal density.')))
    print('Station kg:',sum(q['cad_kg'] for q in bom.values()))
if __name__=='__main__':
    main()
