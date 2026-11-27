"""Build review STEP (mm Z up), STL (mm Z up), GLB (m Y up), plus render assets."""
import argparse
from collections import Counter
import json
import struct
import os
from pathlib import Path
import numpy as np
import trimesh
from design import HERE, OWNER, reference_layout, site_index, external_assets, service_sets
from geometry import sized_asset
from step_instances import export_site
from reopen import reopened

EXP=HERE/'exports'
YUP=trimesh.transformations.rotation_matrix(-np.pi/2,(1,0,0))

def savej(path,data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')

def build_stl(path,models,placement):
    # STL has no instancing. Stream one mesh at a time to keep memory bounded.
    dtype=trimesh.exchange.stl._stl_dtype
    blocks={}
    for name in placement:
        meshes=list(models[name][1].values())
        tri=sum(len(mesh.faces) for mesh in meshes)
        rec=np.zeros(tri,dtype=dtype)
        i=0
        for mesh in meshes:
            n=len(mesh.faces)
            rec['normals'][i:i+n]=mesh.face_normals
            rec['vertices'][i:i+n]=mesh.triangles*1000
            i+=n
        blocks[name]=rec
    count=sum(len(blocks[k])*len(ps) for k,ps in placement.items())
    with path.open('wb') as f:
        f.write(b'CAD2 | millimetres | ENU Z up'.ljust(80,b' ')+struct.pack('<I',count))
        for k,points in placement.items():
            for p in points:
                rec=blocks[k].copy()
                rec['vertices']+=np.array(p)*1000
                rec.tofile(f)
    assert path.stat().st_size==84+50*count
    return count

def release(key,placements,models):
    base=EXP/key
    scenes=trimesh.Scene(base_frame='world')
    layout=[(k,p) for k,points in placements.items() for p in points]
    expected={}
    for k,points in placements.items():
        solid,groups=models[k]
        expected[k]=len(solid.children)
        for (layer,mat),mesh in groups.items():
            part_name=f'{k}~{layer}~{mat}'
            m=mesh.copy();m.apply_transform(YUP)
            scenes.geometry[part_name]=m
            for i,xyz in enumerate(points):
                pose=np.eye(4)
                pose[:3,3]=YUP[:3,:3]@xyz
                scenes.graph.update(frame_to=f'{k}.{i+1:04d}~{layer}~{mat}',matrix=pose,geometry=part_name)
    scenes.export(str(base)+'.glb')
    export_site({k:models[k][0] for k in placements},layout,base.with_suffix('.step'))
    actual=reopened(base.with_suffix('.step'),layout,expected)
    facets=build_stl(base.with_suffix('.stl'),models,placements)
    print(key,'placements',len(layout),'reopened solids',actual,'STL facets',facets,flush=True)
    return dict(placements={k:len(v) for k,v in placements.items()},step_solids=actual,
                stl_triangles=facets,glb_meshes=len(scenes.geometry),glb_instances=len(scenes.graph.nodes_geometry),
                bounds_m_Y_up=scenes.bounds.tolist())

def main(work,keys):
    EXP.mkdir(exist_ok=True)
    work.mkdir(parents=True,exist_ok=True)
    assets,loc=reference_layout()
    assets.update(external_assets())
    sets=service_sets(loc)
    from reference import pilot_catalog
    from layout import pilot
    if 'pilot' in keys:
        pilot_assets,bindings=pilot_catalog()
        assets.update(pilot_assets)
        pilot_places={}
        for name,xyz in pilot(bindings):
            pilot_places.setdefault(name,[]).append(xyz)
        sets['pilot']=pilot_places
    index,sets['district']=site_index(loc)
    assets.update(index)
    need={k for key in keys for k in sets[key]}
    models={k:sized_asset(assets[k]) for k in sorted(need)}
    for key in keys:
        record=release(key,sets[key],models)
        savej(work/(key+'_export.json'),record)
    if 'campus' in keys:
        # Import only one prototype per material group in Blender.
        view_assets={**{k:models[k] for k in loc},
                     **{k:sized_asset(a) for k,a in external_assets().items()}}
        library=trimesh.Scene()
        for key,(_,groups) in view_assets.items():
            for (layer,mat),mesh in groups.items():
                mesh=mesh.copy();mesh.apply_transform(YUP)
                name=f'{key}~{layer}~{mat}'
                library.add_geometry(mesh,node_name=name,geom_name=name)
        library.export(work/'modules.glb')
        savej(work/'locations.json',sets)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work',type=Path)
    parser.add_argument('products',nargs='+',choices=['pilot','campus','district','landing','freight_yard','pv_sector','cartridge','carbon_train'])
    args=parser.parse_args()
    main(args.work,args.products)
