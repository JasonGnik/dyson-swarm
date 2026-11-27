"""Stage actual component faces as reusable material meshes in native CAD coordinates."""
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import hashlib, json, sys
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
CAD = HERE.parent
sys.path.insert(0, str(CAD))
from components import spacecraft, hub, pod, tile, card, clevis, cassette, translate, Group, Definition
from geometry import DEFS, P, ROOT, YC, TIP, VANE_X, VANE_Y
from photonics import two_cells
from mesh import detail_exploded
from publication import section_pod
from equipment import make
OUT = Path('/tmp/dyson_satart')
OUT.mkdir(exist_ok=True)
I = np.eye(4)
C = translate(xyz=(-90,0,0))
C3 = C[:3,:3]

@lru_cache(None)
def tess(name):
    part=DEFS[name]
    v,f=part.body.tessellate(.24,.23)
    return np.array([p.toTuple() for p in v]), np.asarray(f)

def glass_faces(part, orientation):
    v,f=tess(part.name)
    extremum = v[:,2].max() if orientation == 1 else v[:,2].min()
    return v, f[np.max(np.abs(v[f,2]-extremum),axis=1)<1e-7]

class Stager:
    def __init__(self,name):
        self.scene=trimesh.Scene(); self.name=name; self.masters={}; self.occ=0

    def chunk(self, group, basis, override=None):
        key=(group.name,override)
        if key not in self.masters:
            shapes=defaultdict(list)
            def collect(gr,m):
                for part,xf in gr.items:
                    tr=m@xf
                    if isinstance(part,Group):
                        if override=='wide' and part.name in ('Radiating compute tile','Replaceable photovoltaic cassette'):
                            continue
                        if override=='tile' and part.name=='Populated grid card':continue
                        collect(part,tr);continue
                    if override=='pv':
                        if part.row not in ('Segmented cover slips','Rear dielectric emitter','Fold hinge tapes','Cassette strain relief and latch','Cassette edge jumper plug'):continue
                        if part.row=='Segmented cover slips':v,f=glass_faces(part,1)
                        elif part.row=='Rear dielectric emitter':v,f=glass_faces(part,-1)
                        else:v,f=tess(part.name)
                    elif override=='cut':
                        if any(k in part.name for k in ('Petal clamping','Pod radiator petals','Pod radiator coating','Pod solid spreader')):continue
                        v,f=tess(part.name)
                    elif override=='nocover' and part.name=='Bus thermal skin':continue
                    elif override=='card' and part.row=='Emitter finish and dielectric':continue
                    else:
                        v,f=tess(part.name)
                    finish=part.finish or part.mat
                    if part.row=='Rear dielectric emitter':finish='rear'
                    if part.row=='Segmented cover slips':finish='cellglass'
                    if part.row=='Bus thermal shield and emitter':finish='foil'
                    shapes[finish].append((v@tr[:3,:3].T+tr[:3,3],f))
            collect(group,I)
            keys=[]
            for mat,parts in shapes.items():
                vv=[];ff=[];offset=0
                for verts,faces in parts:
                    ff.append(faces+offset);vv.append(verts);offset+=len(verts)
                mesh=trimesh.Trimesh(np.vstack(vv)@C3.T*.001,np.vstack(ff),process=False)
                mesh.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=mat,doubleSided=True))
                n=f'{group.name} {override} {mat}';self.scene.geometry[n]=mesh;keys.append(n)
            self.masters[key]=keys
        tr=C@basis@C.T;tr[:3,3]*=.001
        self.occ+=1
        for i,k in enumerate(self.masters[key]):self.scene.graph.update(frame_to=f'{self.occ}-{i}',matrix=tr,geometry=k)

    def assembly(self,root):
        for part,xf in root.items:
            x,y,z=xf[:3,3];loc=xf.copy()
            if isinstance(part,Definition):continue
            if self.name=='exploded':
                if part.name.startswith('Roll-out wing'):loc[:3,3]+=(np.sign(x)*3400,np.sign(y)*1900,900)
                elif part.name.startswith('Compute and radiator leaf'):loc[:3,3]+=(0,np.sign(y)*7800,-700)
                elif part.name.startswith('Reflective trim vane'):loc[:3,3]+=(np.sign(x)*5000,np.sign(y)*2500,2300)
                elif part.name.startswith('Magnesium propulsion pod'):loc[:3,3]+=(0,0,np.sign(z)*2500)
            self.chunk(part,loc,'wide')
            for d,delta in part.items:
                if isinstance(d,Group) and d.name=='Replaceable photovoltaic cassette':self.chunk(d,loc@delta,'pv')
                if isinstance(d,Group) and d.name=='Radiating compute tile':self.chunk(d,loc@delta,'tile')
        # Root-level crosslinks, telescoping masts, outriggers and power harnesses.
        gt=Group('Root stock')
        gt.items=[(p,x) for p,x in root.items if isinstance(p,Definition)]
        self.chunk(gt,I)
    def save(self): (OUT/(self.name+'.glb')).write_bytes(self.scene.export(file_type='glb'))

def build():
    from local_views import sub, pod_view, board_stack, rack_detail
    root=spacecraft()
    pod_root=sub(root,'Magnesium propulsion pod')
    hub_root=sub(root,'Flight bus')
    leaf_root=sub(root,'Compute and radiator leaf')
    card_root=card()
    extras=[('rack',rack_detail(leaf_root)),('pipe',sub(pod_root,'Edge-on radiator petal'))]
    for name,obj in extras:
        st=Stager(name);st.chunk(obj,I);st.save()
    for name in ('deployed','exploded'):
        view=Stager(name);view.assembly(root);view.save()
    # Local hardware is rendered in its own correct component datum.
    for name,obj,mode in [('hub',hub_root,'nocover'),('section',pod_view(pod_root),None),
                            ('clevis',detail_exploded(),None),('tile',tile(),None),
                            ('board',board_stack(card_root),None),('optics',make('Crosslink transceiver with shutter','Crosslink transceiver with shutter',140.,140.,240.,1,'equipment'),None),
                            ('vane',make('Vane root azimuth and elevation set','Vane root azimuth and elevation set',220.,160.,120.,1,'equipment'),None),
                            ('tension',make('Spring takeup and load cell','Spring takeup and load cell',120.,70.,55.,1,'equipment'),None),
                            ('wheel',make('Wheel motor and rotor','Wheel motor and rotor',180.,180.,85.,1,'equipment'),None)]:
        st=Stager(name);st.chunk(obj,I,mode);st.save()
    cassette_view=Stager('cassette');cassette_view.chunk(cassette(),I,'pv');cassette_view.save()
    pair=two_cells()
    for name in ('circuit','layers'):
        st=Stager(name);g=Group(name)
        for d,loc in pair.items:
            q=loc.copy()
            if name=='circuit':
                if d.row in ('Blanket carrier','Rear dielectric emitter','Cell bond pads','Segmented cover slips'):continue
            else:
                q[2,3]+={'Segmented cover slips':32,'Diced active cells':17,'Cell bond pads':9,'Blanket carrier':2,'Rear dielectric emitter':-5,'Serpentine traces':-11,'Bypass dies with bonds':-11}.get(d.row,0)
            g.add(d,matrix=q)
        st.chunk(g,I);st.save()
    model=json.loads((CAD/'mass_properties.json').read_text())
    summary={k:model[k] for k in ('step_sha256','unique_definitions','solid_instances','extents_mm','bounds_mm')}
    summary.update(ROOT=ROOT,YC=YC,TIP=TIP,VANE_X=VANE_X,VANE_Y=VANE_Y,source_hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in CAD.glob('*.py')})
    (OUT/'stage.json').write_text(json.dumps(summary,indent=2))
if __name__=='__main__':build()
