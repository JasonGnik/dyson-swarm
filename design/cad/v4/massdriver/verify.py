"""Reopen the three exchange formats. Check frame transformations, actual solids and specific fits."""
import json
import math
from pathlib import Path
import build123d as b
import numpy as np
import trimesh
from PIL import Image

HERE=Path(__file__).resolve().parent
OUT=HERE/'exports'
def check():
    reports={}
    for bom in sorted(OUT.glob('*_bom.json')):
        j=json.loads(bom.read_text())
        n=j['name']
        step=b.import_step(OUT/f'{n}.step')
        count=len(step.solids())
        assert count==j['modeled_solids'] and step.is_valid, n
        stl=trimesh.load_mesh(OUT/f'{n}.stl',process=False)
        glb=trimesh.load_scene(OUT/f'{n}.glb').to_geometry()
        # glTF metres Y up; STEP/STL millimetres Z up.
        box=step.bounding_box()
        step_bounds=np.array([list(box.min),list(box.max)])
        gv=glb.vertices[:,[0,2,1]]*np.array([1000,-1000,1000])
        glb_bounds=np.array([gv.min(axis=0),gv.max(axis=0)])
        err=max(abs(step_bounds-stl.bounds).max(),abs(step_bounds-glb_bounds).max())
        assert err<.6 and np.isfinite(gv).all(),(n,err)
        assert len(stl.faces)>0 and len(glb.faces)==len(stl.faces),(n,len(glb.faces),len(stl.faces))
        reports[n]=dict(valid_STEP=True,solids=count,triangles=len(stl.faces),worst_bound_difference_mm=err)
    tray=reports['lunar_tray']
    tray_b=json.loads((OUT/'lunar_tray_bom.json').read_text())
    assert np.allclose(tray_b['bounds_mm'],[480,330,290])
    assert 4*480<2400 and 4*330<1600 and 13*54.8<=750<14*54.8
    assert 480<1300 and 330<800 and 290<1500
    assert tray_b['geometric_kg']<4.8
    assert all(Image.open(p).size==(1920,1080) for p in (HERE/'renders').glob('*.png'))
    assert len(list((HERE/'renders').glob('*.png')))==3
    (OUT/'verification.json').write_text(json.dumps(reports,indent=2)+'\n')
    print(json.dumps(reports,indent=2))

if __name__=='__main__':
    check()
