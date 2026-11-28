"""Independent 3-D STEP screen for the inner 75% of all three local plasma bores."""
from itertools import product
import json
import math
from pathlib import Path
import sys
import numpy as np
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'cad'))
import hardware as h
sys.path.insert(0,str(h.ROOT/'design/engine/exhibit/cad'))
from exchange import decode
from core import loc,pose
from build123d import Solid,Plane
from exchange_caplan import save

def audit():
    root,solids,tree=decode(h.EXPORT/'caplan_station.step')
    native=json.loads((h.EXPORT/'assembly.json').read_text())
    def leaves(n,m,path):
        if n in solids:
            lo,hi=native['parts'][n]['bounds_mm']
            corners=np.array(list(product(*zip(lo,hi))))
            pos=corners@m[:3,:3].T+m[:3,3]
            yield path,n,m,pos.min(0),pos.max(0)
        else:
            for k,c,xf in tree[n]:yield from leaves(c,m@xf,path+'/'+k)
    stock=list(leaves(tree[root][0][1],pose(),'train'))
    rows=[]
    for label,x,z,sign,length,radii in [
            ('intake',-32000,-2412,-1,26000,[3140,7200,13800,22000]),
            ('outward',0,6217,1,18000,[3120,4150,5900,8400]),
            ('sunward',216000 if h.FUTURE else 32000,-2412,-1,13200,[1750,2300,3200,4550])]:
        checks=0; gaps=[]; fouls=set()
        for j,(a,b) in enumerate(zip(radii,radii[1:])):
            start=z+sign*length*j/3
            core=Solid.make_cone(.75*a,.75*b,length/3,Plane(origin=(x,0,start),z_dir=(0,0,sign)))
            bounds=core.bounding_box()
            for path,n,m,lo,hi in stock:
                if np.any(hi<tuple(bounds.min)) or np.any(lo>tuple(bounds.max)):continue
                checks+=1
                gap=core.distance_to(solids[n].moved(loc(m)))
                gaps.append(gap)
                if gap<.5:fouls.add(path)
        rows.append(dict(bore=label,candidate_solid_checks=checks,minimum_tested_gap_mm=min(gaps) if gaps else None,
                         obstructions=sorted(fouls)))
    if h.FUTURE:
        # The new upstream funnel is screened in three additional sections.
        for j,(z0,z1,r0,r1) in enumerate(zip([26,52,114],[52,114,230],[22,50,105],[50,105,201])):
            core=Solid.make_cone(750*r0,750*r1,1000*(z1-z0),
                Plane(origin=(-32000,0,-2412-z0*1000),z_dir=(0,0,-1)))
            bb=core.bounding_box()
            candidates=[(path,solids[n].moved(loc(m))) for path,n,m,lo,hi in stock
                        if not(np.any(hi<tuple(bb.min)) or np.any(lo>tuple(bb.max)))]
            gaps=[(path,core.distance_to(shape)) for path,shape in candidates]
            rows.append(dict(bore=f'guide stage {j+1}',candidate_solid_checks=len(gaps),
                minimum_tested_gap_mm=min(d for _,d in gaps),obstructions=[k for k,d in gaps if d<.5]))
    data=dict(source_step_sha256=native['step_sha256'],radius_fraction=.75,minimum_gap_mm=.5,bores=rows,
              boundary='Interior mechanical clearance from first to last coil plane in one invariant train. Finite field, external plumes and all-part interference require additional checks.')
    save('bore_clearance.json',data)
    print(rows)
    return data
if __name__=='__main__':
    raise SystemExit(any(r['obstructions'] for r in audit()['bores']))
