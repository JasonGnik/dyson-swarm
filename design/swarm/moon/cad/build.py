"""Build complete R3 campus, retained pilot and orbital warehouse as independent assets."""
import argparse
from collections import Counter
from math import pi
from pathlib import Path
import numpy as np
import trimesh
from geometry import sized_asset
from source import BASE,PARTS,PILOT,ROWS,PHASE,DEPOT,IND,CENTERS,TOWERS,hashes,validate,save_json
from reference import catalog,pilot_catalog,depot_catalog
from layout import campus,pilot,depot
from step_instances import export_site
from reopen import reopened
from district import write_district

EXP=BASE/'exports'
YUP=trimesh.transformations.rotation_matrix(-pi/2,(1,0,0))
def main(work):
    validate();work.mkdir(exist_ok=True,parents=True);EXP.mkdir(exist_ok=True)
    names,industrial,bindings=catalog()
    pilot_assets,pilot_bindings=pilot_catalog()
    depot_assets=depot_catalog()
    products=[('moon_base',industrial,campus(names)),('moon_pilot',pilot_assets,pilot(pilot_bindings)),('moon_depot',depot_assets,depot(depot_assets))]
    library=trimesh.Scene();inventory={};layouts={}
    for fn,assets,layout in products:
        scene=trimesh.Scene();solids={};counts={};by_asset={};batch={}
        for n,a in assets.items():
            solids[n],meshes=sized_asset(a)
            counts[n]=len(solids[n].children);batch[n]=[]
            by_asset[n]={'installed':sum(name==n for name,_ in layout),'solids_per_unit':counts[n],'subcomponents':[{'part':label,'finish':mat,'in_STEP':main,'count':num} for (label,mat,main),num in Counter((it.name,it.mat,it.main) for it in a.items).items()]}
            for (layer,mat),mesh in meshes.items():
                key=f'{n}~{layer}~{mat}';mesh.apply_transform(YUP)
                library.add_geometry(mesh,geom_name=key,node_name=key)
                scene.geometry[key]=mesh;batch[n].append(key)
        for i,(n,p) in enumerate(layout):
            matrix=np.eye(4);matrix[:3,3]=YUP[:3,:3]@p
            for key in batch[n]:scene.graph.update(frame_to=f'{i}~{key}',matrix=matrix,geometry=key)
        export_site(solids,layout,EXP/(fn+'.step'))
        scene.export(EXP/(fn+'.glb'))
        total=reopened(EXP/(fn+'.step'),layout,counts)
        back=trimesh.load(EXP/(fn+'.glb'),force='scene',process=False)
        assert len(scene.graph.nodes_geometry)==len(back.graph.nodes_geometry) and np.allclose(scene.bounds,back.bounds,atol=.0001)
        inventory[fn]={'reopened_solids':total,'placements':len(layout),'glb_nodes':len(back.graph.nodes_geometry),'glb_meshes':len(back.geometry),'bounds_m_Y_up':back.bounds.tolist(),'equipment':by_asset}
        layouts[fn]=layout
        print(fn,total,len(layout),flush=True)
    write_district(EXP)
    library.export(work/'modules.glb')
    save_json(work/'placement.json',{'layout':layouts,'centers':CENTERS,'field':TOWERS,'inputs':hashes()})
    save_json(EXP/'moon_bom.json',{'revision':'r3','inputs_sha256':hashes(),'export_audit':inventory,'surface_per_campus':bindings,'depot_articles':dict(zip(depot_assets,DEPOT)),'retained_pilot':PILOT['parts'],'pilot_geometry_rows':pilot_bindings,'pilot_assigned_kg':PILOT['seed_total_kg'],'pilot_margin_kg':PILOT['mass_margin_kg'],'phases':PHASE,'scope':'Repeat the campus ten times for Phase 3 and retain one pilot. Depot is separate. Transport hardware and unassigned margins have no surface solids.'})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('work',type=Path);main(p.parse_args().work)
