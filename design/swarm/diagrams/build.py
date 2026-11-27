"""Render and verify the full round-three set before publishing the PNGs."""
import argparse
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE=Path(__file__).resolve().parent
os.environ.setdefault('MPLCONFIGDIR',str(HERE/'.mpl'))
from PIL import Image
from data import Release, ROOT, DESIGN, RENDERS, digest
import style
from element import element
from engine_options import engine_options
from flows import material_flow,power_flow
from maps import hero,topdown
from program import growth,timeline
from snapshot import save_archive
from story import story,story_assets

FIGURES={
    'swarm_architecture':hero, 'swarm_architecture_topdown':topdown,
    'diagram_build_sequence':timeline,'diagram_power_flow':power_flow,'diagram_material_flow':material_flow,
    'diagram_growth':growth,'diagram_one_element':element,'diagram_engine_options':engine_options,'diagram_story':story,
}
def resolve_source(key):
    anchor,rel=key.split('/',1)
    return {'design':DESIGN,'research':DESIGN.parent/'research','diagrams':HERE,'swarm':ROOT}[anchor]/rel

def build(directory,preview):
    d=Release()
    style.RENDERS=directory
    d.story_assets=story_assets()
    for name in d.story_assets.values():
        key='swarm/renders/'+name+'.png'
        d.sources[key]=digest(resolve_source(key).read_bytes())
    for key in ['design/cad/v3/swarm_blender.py','design/cad/v3/exports/station_v3.glb']:
        d.sources[key]=digest(resolve_source(key).read_bytes())
    report={}
    for name,draw in FIGURES.items():
        draw(d)
        f=directory/(name+'.png')
        with Image.open(f) as im:
            want={'diagram_engine_options':(3000,2190),'diagram_story':(3270,1635)}.get(name,(2160,1476))
            assert im.size==want,(name,im.size,want)
            im.verify()
        report[f.name]=digest(f.read_bytes())
    sync=json.loads((HERE/'sync_r3.json').read_bytes())
    if preview:return
    if not (sync['complete'] or sync['timed_out']):raise ValueError('Round-three receipts pending')
    latest=Release()
    if latest.figure_hashes!=d.figure_hashes or any(digest(resolve_source(k).read_bytes())!=v for k,v in d.sources.items()):
        raise RuntimeError('A producer file changed during the build; rerun.')
    save_archive(directory,ROOT,d.figure_hashes)
    release=dict(generated=datetime.now(timezone.utc).isoformat(),sync=sync,inventory=d.hashes,
                 figure_inputs=d.figure_hashes,context_sources=d.sources,figures=report,
                 signed_input_archive='r3_figure_inputs.zip',integrated_r3_bom=d.bom is not None,
                 engine_rate_basis=d.engine_rates,early_aligned_ceiling_N_W=d.early_aligned_bounds,checks=dict(
                    power_balance_W=d.g['P_sun_intercepted_W']-d.heat-d.reflected-d.electric,
                    installed_mass_residual_kg=d.g['mass_kg']-sum(r['mass_kg'] for r in d.g['parts']),
                    localized_sourcing_residual_kg=d.local['mass_kg']-sum(r['earth_kg']+r['mercury_kg'] for r in d.local['parts']),
                    rack_heat_residual_W=d.op['rack_residual_W']))
    (directory/'release.json').write_text(json.dumps(release,indent=2,allow_nan=False)+'\n')
    for f in report:(directory/f).replace(RENDERS/f)
    for f in ('r3_figure_inputs.zip','release.json'):(directory/f).replace(HERE/f)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview',action='store_true')
    args=parser.parse_args()
    if args.preview:
        path=HERE/'.preview';path.mkdir(exist_ok=True);build(path,True)
    else:
        with tempfile.TemporaryDirectory(dir=HERE) as work:build(Path(work),False)
