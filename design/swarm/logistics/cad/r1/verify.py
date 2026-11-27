"""Reopen delivered CAD, check positions/areas against LOG and validate the plates."""
from collections import Counter
import json,re
from math import pi
import numpy as np
from PIL import Image
from build123d import import_step
from detail import *
from geometry import xy
EXPECTED=['seed_transporter_hero','seed_transporter_exploded','seed_transporter_cutaway','fleet_lineup','trajectory_map','build_sequence','propulsion_detail','clearance_detail']

def center(shape):
    b=shape.bounding_box()
    return (np.array(tuple(b.min))+np.array(tuple(b.max)))/2000
def check():
    src=load(EXPORT/'cad_bom.json')
    assert src['inputs_sha256']==hashes(),'Source changed; rebuild and rerender.'
    stats={}
    for key,scope in [('seed_transporter',['bus','lander']),('lunar_ascent',['ascent'])]:
        assembly=import_step(EXPORT/(key+'.step')); solids=assembly.solids()
        assert len(solids)==src['step_reopen'][key]['solids'] and all(s.is_valid for s in solids)
        groups={g.label:g for g in assembly.children}
        # Labels in STEP may be sanitized with underscores by Open CASCADE.
        names=Counter()
        for group in groups.values():
            for item in group.children:
                n=re.sub(r'_\d+$','',item.label).replace('_',' ')
                names[n]+=1
        for name,record in ROWS.items():
            if record['stage'] in scope:
                assert names[name]==record['count'],(name,names[name])
        stats[key]={'reopened_valid_solids':len(solids),'step_subgroups':len(groups),'authoritative_line_counts_matched':sum(1 for r in ROWS.values() if r['stage'] in scope)}
        if key!='seed_transporter':continue
        for i,item in enumerate(groups['xenon'].children):
            # Second solid is the bottle. The first is its structural saddle.
            sphere=item.children[1]
            expected=xy(XE_RADIUS,i,7,2.55+(i//7)*2.12,pi/14+(i//7)*pi/7)
            assert np.allclose(center(sphere),expected,atol=.00001)
            assert np.allclose(np.array(tuple(sphere.bounding_box().size))/1000,XE_D,atol=.00001)
        for grp,z in [('fuel',LO),('oxid',HI)]:
            for i,part in enumerate(groups[grp].children):
                expected=((i%2-.5)*(TANK_D+.07),(i//2-.5)*(TANK_D+.07),z)
                assert np.allclose(center(part),expected,atol=.00001)
        for i,item in enumerate(groups['payload'].children):
            _,corner,size=RACK['box_placements_name_min_xyz_size_m'][i]
            assert np.allclose(center(item),np.array(corner)+np.array(size)/2+[-RACK_DIMS[0]/2,-RACK_DIMS[1]/2,PAY],atol=.00002)
        stats['tank_to_frame_clearance_m']={
            'Xe_to_nominal_spine_envelope':round(XE_RADIUS-XE_D/2-SPINE_D/2,4),
            'lander_to_vertical_post_inner_face':round(OUTER_POST_RADIUS-.083-(2**.5*(TANK_D+.07)/2+TANK_D/2),4)}
        assert min(stats['tank_to_frame_clearance_m'].values())>0
        rad_y=min(abs(center(part)[1]) for part in groups['radiators'].children)
        wing_edge=max(max(abs(part.bounding_box().min.Y),abs(part.bounding_box().max.Y))/1000 for part in groups['wings'].children)
        stats['radiator_centre_plane_outboard_of_wing_edge_m']=round(rad_y-wing_edge,4)
        assert rad_y-wing_edge>=.999
    files={}
    for suffix in EXPECTED:
        p=ROOT/'renders'/f'logistics_{suffix}.png'
        with Image.open(p) as im:
            assert im.size==(1920,1080) and im.mode=='RGB'
            im.verify()
        files[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
    stats['plate_sha256']=files
    stats['render_seconds']={}
    for key in ['hero','exploded','section','fleet','service']:
        txt=(WORK/(key+'.log')).read_text()
        m=re.search(r'Time: (\d+):(\d+(?:\.\d+)?) \(Saving:',txt)
        assert m and 'Blender quit' in txt
        stats['render_seconds'][key]=int(m[1])*60+float(m[2])
    stats['scope']='Static geometry, input provenance and LOG ledger checks. Deployment, thermal ray tracing and mission trajectory remain open.'
    (EXPORT/'verification.json').write_text(json.dumps(stats,indent=2)+'\n')
    return stats
if __name__=='__main__':print(check())
