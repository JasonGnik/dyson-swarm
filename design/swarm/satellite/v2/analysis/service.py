"""Reversible parent-space transforms for the two inspectors and lifted wing cassette."""
from pathlib import Path
import json
BASE=Path(__file__).resolve().parents[1];OUT=BASE/'out'
def make():
    bom=json.loads((OUT/'assembly.json').read_text())
    poses=[]
    def add(scene,root,bom_name,deltas,pivot,steps):
        children={c['id'] for c in bom['assemblies'][bom_name]}
        assert set(deltas)<=children
        poses.append(dict(scene=scene,root_id=root,assembly=bom_name,pivot_local_m=pivot,
            offsets=[dict(id=root+'/'+id,delta_parent_m=vec) for id,vec in deltas.items()],sequence=steps))
    h='Wing deployment clevis and cant journal'
    add('Hinge inspection','Hinge inspection',h,{
        'pin':[0,0,.17],'head':[0,0,-.13],'keeper':[0,0,.21],'upper':[0,0,.085],'upper-liner':[0,0,.10],
        'lower':[0,0,-.085],'lower-liner':[0,0,-.10],'tongue':[.072,0,0],'inner-bush':[-.095,0,0],
        'outer-bush':[.105,0,0],'inner-thrust':[-.115,0,0],'outer-thrust':[.125,0,0],'shaft':[.21,0,0],
        'collar':[.24,0,0],'flange':[.28,0,0],'crown':[-.19,0,0],'pinion':[-.19,.04,0]},
        [-.330,0,0],['Isolate and support the wing.','Release the keeper and withdraw the shoulder pin.','Separate the cheeks, journal sleeves and torque flange.'])
    name='Removable one-square-metre compute tile';items=bom['assemblies'][name]
    d={i['id']:[0,0,.11] for i in items if i['id'].startswith(('contact','rail','edge'))}
    for i in items:
        if i['id'].startswith('card-'):d[i['id']]=[0,0,.20 if i['id']=='card-2-2' else .065]
        if i['id'].startswith('bolt'):d[i['id']]=[0,0,.085]
        if i['id'].startswith('post'):d[i['id']]=[0,0,-.070]
    add('Compute tile inspection','Compute tile inspection',name,d,[0,0,0],['Disable the local rail.','Withdraw both spring-contact combs.','Lift the service card normal to the cold plate.'])
    card='Withdrawable four-package compute card'
    add('Compute tile inspection','Compute tile inspection/card-2-2',card,{
        'board':[0,0,.065],'package0':[0,0,.043],'tim0':[0,0,.026],'land0':[0,0,.014],
        'blade-1':[0,0,.065],'blade1':[0,0,.065]},[0,0,0],['Follow the separated ceramic lid, interface pad and copper spreader toward the emitter.'])
    ll='Six-column compute radiator leaf'
    add('Installed collector','article/leaf1',ll,{'tile-3-02':[0,0,.95],'tile-4-02':[0,0,.43]},[0,0,-.048],
        ['Isolate the host, release the tile plugs and four captive screws.','Lift the two tile assemblies to expose their cross section and support rails.'])
    add('Installed collector','article/wing11','Roll-out wing with five lattice bays',
        {'cassette-1-3':[0,0,1.25],'cassette-1-2':[0,0,.55]},[0,0,0],
        ['Look from the rear quarter. Lift the inner cassette to reveal the bay diagonals, edge pickups and payout drum.'])
    data=dict(step_sha256=bom['step_sha256'],units='metres',applicability='full GLB',
        convention='Add t * delta_parent_m to the original node local translation, 0 <= t <= 1. Preserve the linear transform, including any mesh dequantization. Parent frames are the GLB node frames. Restore saved matrices at t=0.',
        poses=poses)
    (OUT/'exploded_transforms.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':make()
