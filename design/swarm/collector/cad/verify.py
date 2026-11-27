"""Release check of independently reopened assets, source hashes and finished plates."""
import re,sys
from pathlib import Path
import numpy as np
import trimesh
from build123d import import_step
from PIL import Image
from detail import *
from views import CAM

def main(work):
    bom=read(EXPORT/'collector_bom.json')
    assert bom['input_sha256']==digest()==read(work/'inputs.json')
    report={'source_sha256':digest(),'assemblies':{},'plates':{},'render_seconds':{}}
    for name,row in bom['assemblies'].items():
        step=import_step(EXPORT/(name+'.step'));solids=step.solids()
        assert len(solids)==row['reopened_solids']==row['expected_solids']
        assert all(s.volume>0 for s in solids)
        mesh=trimesh.load_scene(EXPORT/(name+'.glb'))
        assert len(mesh.geometry)==row['glb_mesh_groups']
        report['assemblies'][name]={'reopened_solids':len(solids),'metre_extents_xyz':row['glb_extents_native_xyz_m']}
    for key in ['hero','exploded','cutaway_pv_stack','detail_radiator','detail_transmitter','detail_bus_avionics_propulsion','stowed','family_lineup','compute_host','swarm_patch']:
        path=ROOT/'renders'/('collector_'+key+'.png')
        with Image.open(path) as im:
            im.load();assert im.size==(1920,1080) and im.mode=='RGB'
        report['plates'][key]=hashlib.sha256(path.read_bytes()).hexdigest()
    for key in CAM:
        txt=(work/(key+'.log')).read_text()
        match=re.search(r'Time: (\d+):([0-9.]+) \(Saving',txt);assert match,key
        elapsed=int(match[1])*60+float(match[2]);assert elapsed<=300,(key,elapsed)
        report['render_seconds'][key]=elapsed
    report['selected_checks']={'pv_area_m2':4*L*W,'diced_cells':int(round(4*L*W/PITCH**2)),
        'wet_generator_kg':I['mass_kg'],'host_kg':H['host_increment_kg'],
        'industrial_xenon_kg':I['materials_by_mass_kg'].get('Xe',0),
        'industrial_mg_kg':I['propellant_kg'],'rack_envelope_m':RACK,
        'pv_balance_residual_W':I['operating_point']['panel_residual_W'],
        'host_balance_residual_W':I['operating_point']['rack_residual_W'],
        'trial_grid_centres_m':TRIAL_PITCH,'patch_instances':18*16}
    (EXPORT/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f"{len(report['assemblies'])} STEP/GLB pairs, {len(report['plates'])} final plates, longest Cycles exposure {max(report['render_seconds'].values()):.2f} s")
if __name__=='__main__':main(Path(sys.argv[1]))
