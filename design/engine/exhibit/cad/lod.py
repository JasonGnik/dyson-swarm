"""Stream named B-rep masters to per-axis quantized, meshopt-compressed glTF scenes."""
from exchange import *
from core import STYLE
from labels import service_function,bank_label
import web as collector_web
from scipy.spatial.transform import Rotation
import subprocess, tempfile
from types import SimpleNamespace
from collections import defaultdict
from tempfile import TemporaryDirectory

STYLE.update(oxide=('Protected aluminium front',(.80,.84,.92),.9,.18),
    vane=('Steering mirror',(.67,.75,.83),.85,.24),emitter=('Rear selective emitter',(.34,.24,.19),.24,.47),
    aramid=('Braided aramid',(.70,.45,.16),.08,.55),epoxy=('Bond line',(.36,.27,.16),.1,.54),
    cellcore=('Electrode winding',(.28,.23,.20),.3,.54),capcore=('Dielectric winding',(.34,.35,.38),.35,.42),
    ammonia=('Ammonia charge',(.32,.55,.61),.03,.25),Si=STYLE['silicon'])
UP=pose(rx=-90)
def meta(sub,mat,mass,fn,**extra):
    return dict(subsystem=sub,material=mat,mass_kg=float(mass),function=fn,**extra)
def metric(m):
    m=m.copy();m[:3,3]*=.001;return m
def matrix(m):return m.T.flatten().tolist()
class Scene(collector_web.Web):
    def __init__(self,work,step):
        self.work=Path(work);self.light=True;self.meshes={};self.mats={};self.textures={}
        self.file=(self.work/'web.bin').open('wb')
        self.doc=dict(asset=dict(version='2.0',generator='Case S exhibit / build123d and meshoptimizer',extras=dict(step_sha256=digest(EXPORT/step))),
            extensionsUsed=['KHR_mesh_quantization'],extensionsRequired=['KHR_mesh_quantization'],
            nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],scenes=[],scene=0)
    def node(self,name,md,xf=None,**fields):
        d=dict(name=name,extras=md,**fields)
        if xf is not None:d['matrix']=matrix(xf)
        return self.append('nodes',d)
    def scene(self,title,md):
        n=self.node(title,md,UP,children=[]);self.doc['scenes'].append(dict(name=title,nodes=[n]));return n
    def attach(self,parent,k):
        self.doc['nodes'][parent].setdefault('children',[]).append(k)
    def mesh_body(self,k,body,style):
        return self.mesh(SimpleNamespace(name=k,solid=body,style=style))
    def quad(self,k,w,h,z,style,top=True):
        if k not in self.meshes:
            # Single-sided true facet. Its paired emitter uses the reverse winding.
            q=np.array([[-32767,-32767,0],[32767,-32767,0],[32767,32767,0],[-32767,32767,0]],dtype='<i2')
            normals=np.tile([0.,0.,1. if top else -1.],(4,1)).astype('<f4')
            tri=[0,1,2,0,2,3] if top else [2,1,0,3,2,0]
            attr={'POSITION':self.access(q,'VEC3',5122,True,bounds=True),'NORMAL':self.access(normals,'VEC3',5126)}
            prim=dict(attributes=attr,indices=self.access(np.array(tri,dtype='<u2'),'SCALAR',5123,vertex=False),material=self.material(style))
            mi=self.append('meshes',dict(name=k,primitives=[prim]))
            decode=np.diag([w*.0005,h*.0005,1.,1.]);decode[2,3]=z*.001
            self.meshes[k]=(mi,decode,2)
        return self.meshes[k]
    def instances(self,parent,title,md,mesh,mats):
        mi,de,_=mesh
        if len(mats)==1:
            k=self.node(title,md,metric(mats[0])@de,mesh=mi)
        else:
            en='EXT_mesh_gpu_instancing'
            for key in ('extensionsUsed','extensionsRequired'):
                if en not in self.doc[key]:self.doc[key].append(en)
            mats=np.array([metric(m)@de for m in mats]);s=np.linalg.norm(mats[:,:3,:3],axis=1)
            quat=Rotation.from_matrix(mats[:,:3,:3]/s[:,None,:]).as_quat()
            att={key:self.access(arr.astype('<f4'),typ,5126,bounds=key=='TRANSLATION') for key,arr,typ in
                [('TRANSLATION',mats[:,:3,3],'VEC3'),('ROTATION',quat,'VEC4'),('SCALE',s,'VEC3')]}
            md=dict(md,occurrences=len(mats),mass_basis='per instance')
            k=self.node(title,md,mesh=mi,extensions={en:dict(attributes=att)})
        self.attach(parent,k);return k
    def finish(self,file):
        collector_web.pad(self.file);self.doc['buffers']=[{'byteLength':self.file.tell()}];self.file.close()
        publish(self.work/'web.json',self.doc)
        dest=self.work/file
        subprocess.run(['node',str(COLLECTOR/'pack.cjs'),str(self.work),str(dest)],check=True)
        for p in (dest,dest.with_name(dest.stem+'_validation.json')):p.replace(EXPORT/p.name)

def open_bay():
    root,solids,graph=decode(EXPORT/'bay.step');native=read(EXPORT/'native.json')
    assert native['step_sha256']==digest(EXPORT/'bay.step')
    return root,solids,graph,native['parts']

class Bay:
    def __init__(self,scene,data):
        self.s=scene;self.root,self.solids,self.g,self.rows=data
    @lru_cache(None)
    def mass(self,n):
        if n in self.rows:return self.rows[n]['mass_kg']
        return sum(self.mass(k) for _,k,_ in self.g[n])
    def label(self,n):
        if n in self.rows:
            r=self.rows[n];return meta(r['subsystem'],r['material'],r['mass_kg'],service_function(n) if r['function']==n else r['function'],definition=n)
        return meta('hardware assembly','mixed',self.mass(n),n,definition=n)
    def detail(self,parent,n,xf=None,id=None):
        md=self.label(n);md['id']=id or n
        if n in self.rows:
            m=self.s.mesh_body(n,self.solids[n],self.rows[n]['material'])
            self.s.instances(parent,n,md,m,[pose() if xf is None else xf]);return
        k=self.s.node(n,md,None if xf is None else metric(xf));self.s.attach(parent,k)
        for j,(tag,ch,m) in enumerate(self.g[n]):
            self.detail(k,ch,m,md['id']+'/'+(tag if tag and not tag.isnumeric() else str(j)))
    def near(self):
        group='Ring-local mechanical assembly'
        _,tilt=next((ch,m) for _,ch,m in self.g[self.root] if ch==group)
        root=self.s.scene('One kilometre mirror tile',self.label(self.root));poses=[]
        assets=read(LEGACY/'stock.json')['stock']
        for i,(tag,n,m) in enumerate(self.g[group]):
            category='Service carriage station' if 'service truss' in n else n
            md=self.label(n);md['id']=tag if 'service truss' in n else n
            # Occurrence names from legacy files are numeric. New station names are meaningful.
            if 'service truss' in n:category=md['id']
            if n.startswith('V') and n.endswith('pitched bank'):category=bank_label(n.split()[0])
            k=self.s.node(category,md,metric(tilt@m));self.s.attach(root,k)
            poses.append(dict(id=md['id'],installed_matrix=matrix(metric(tilt@m)),offset_m=[0.,0.,float(50 if 'pitched bank' in n else -60 if 'hardware' in md['subsystem'] and ('reaction frame' in n or 'truss' in n) else 0)]))
            items=defaultdict(list);real={}
            def visit(ch,t):
                if ch.startswith('Tear-stop bay'):
                    for _,layer,x in self.g[ch]:
                        if not layer.startswith(('Front dielectric','Back selective emitter')):continue
                        w,h,th=assets[layer]['dimensions_mm'];front=layer.startswith('Front');style=('vane' if n.startswith('V') else 'oxide') if front else 'emitter'
                        key=layer+' / '+style
                        real[key]=(self.s.quad(key,w,h,(1 if front else -1)*th/2,style,front),self.label(layer))
                        items[key].append(t@x)
                elif ch in self.g:
                    # Sub-pixel hardware is inspected in a dedicated local scene.
                    if ch.startswith(('Captive optical','Interlaced cable','Aft grid knot','Boom service node','Journal housing','60 to one geared','Flight control hub','Stationary pedestal','Compliant capture','Captive repair')):return
                    for _,child,x in self.g[ch]:visit(child,t@x)
                elif ch.startswith(('Diagonal compression boom','Edge compression boom','Segmented vane torque','Vane edge spar','Perimeter diagonal stay','Deep boom spreader','Aft grid warp','Aft grid weft','Tapered lattice chord','Carriage running rail')):
                    # Use a four-sided envelope for slender tubes at kilometre scale.
                    if ch not in real:
                        bb=self.solids[ch].bounding_box()
                        rr=(bb.max.X-bb.min.X)/2;length=bb.max.Z-bb.min.Z
                        pts=[(rr,0,-length/2),(0,rr,-length/2),(-rr,0,-length/2),(0,-rr,-length/2)]
                        body=Solid.extrude(Face(Wire.make_polygon(pts,close=True)),(0,0,length))
                        real[ch]=(self.s.mesh_body(ch+' envelope',body,self.rows[ch]['material']),self.label(ch))
                    items[ch].append(t)
            visit(n,pose())
            if not items:
                self.s.doc['nodes'][k]['extras']['detailAsset']='engine_detail.glb'
            for key,mats in items.items():
                mesh,info=real[key];self.s.instances(k,key,info,mesh,mats)
        # Hub silhouette from its actual mounted deck, radiators and PV wings.
        hardware='Central service and adopted sparse reaction frame';idx=next(x for x in self.s.doc['nodes'][root]['children'] if self.s.doc['nodes'][x]['name']==hardware)
        hub=next((c,x) for _,c,x in self.g[hardware] if c.startswith('Flight control hub'))
        def overview(n,m):
            if n in self.g:
                for _,ch,xf in self.g[n]:overview(ch,m@xf)
            elif n.startswith(('Hub ','Radiator face','PV substrate','Flight deck','Rear radiator','Rail beam','Control PV carrier')):
                self.s.instances(idx,n,self.label(n),self.s.mesh_body(n,self.solids[n],self.rows[n]['material']),[m])
        overview(*hub)
        return poses
def near(data,s):
    b=Bay(s,data);poses=b.near()
    publish(EXPORT/'exploded_bay.json',dict(asset='engine_bay.glb',scene=0,space='parent-local metres before the scene-root axis rotation',method='Add offset_m × slider to translation of installed_matrix; restore the stored matrix at zero.',nodes=poses))
def details(data,s):
    b=Bay(s,data)
    names=['Tear-stop bay 9960 by 9960 phase 1','Compliant capture head','Tapered perimeter service truss','Captive repair carriage','60 to one geared and braked vane drive','Flight control hub and four magazine tracks']
    titles=['Ten metre opposed-fold cell','Edge latch and compliant coupling','Perimeter truss and parked carriage','Repair carriage and ten metre pickup head','Steering drive and angle encoder','Hub, power and removable ballast']
    for n,title in zip(names,titles):
        p=s.scene(title,b.label(n));b.detail(p,n,id='detail')
    n=names[1];rows=[]
    for j,(tag,ch,m) in enumerate(b.g[n]):
        offset=[0.,0.,0.]
        if tag in ('cap','nose','bell','bush','pin'):offset[2]={'bell':.04,'nose':.10,'cap':.15,'bush':.19,'pin':.24}[tag]
        if tag.startswith(('hook','cheek','axle')):offset[0]=float(np.sign(m[0,3]))*(.055 if tag.startswith('cheek') else .10)
        rows.append(dict(id='detail/'+tag,installed_matrix=matrix(metric(m)@s.mesh_body(ch,b.solids[ch],b.rows[ch]['material'])[1]),offset_m=offset))
    publish(EXPORT/'exploded_edge_joint.json',dict(asset='engine_detail.glb',scene=1,space='parent-local metres',method='Add slider × offset_m to the installed matrix translation.',nodes=rows))
def overview_sector(s,title,row,r):
    # Decimate each revolved STEP face to two chords. Vertex colours keep all four
    # bands in a single draw call and distinguish the two optical faces.
    from cap import section
    verts=[];normals=[];colors=[]
    inner,outer=row['inner_deg'],row['outer_deg'];dt=outer-inner;step=360/row['sectors']
    a=inner+.016*dt if inner else 0.;b=outer-.016*dt
    for aa,bb,start,width,offset,front,back in [
        (a,b,.018,.475,0,(222,232,244),(125,101,89)),(a,b,.507,.475,0,(185,203,224),(146,122,105)),
        (b-.055*dt,b,.018,.964,.008,(75,98,108),(75,98,108)),(a,b,.491,.018,.008,(80,118,130),(80,118,130))]:
        for side in (-1,1):
            # STEP relief is 8 scaled mm. Front is sunward.
            for j in range(2):
                ph=(start+width*j/2)*step
                pts=[section(t,p,r+offset+(-.008 if side<0 else 0)) for t,p in [(aa,ph),(bb,ph),(bb,ph+width*step/2),(aa,ph+width*step/2)]]
                for ids in ((0,1,2),(0,2,3)):
                    tri=np.array([pts[k] for k in (ids if side>0 else ids[::-1])])
                    nor=np.cross(tri[1]-tri[0],tri[2]-tri[0]);mag=np.linalg.norm(nor)
                    if mag<1e-15:continue
                    verts.extend(tri);normals.extend([nor/mag]*3);colors.extend([(*((front if side<0 else back)),255)]*3)
    v=np.array(verts);centre=(v.max(0)+v.min(0))/2;scale=(v.max(0)-v.min(0))/2
    q=np.rint((v-centre)/scale*32767).astype('<i2')
    n=np.array(normals)*scale;n/=np.linalg.norm(n,axis=1)[:,None]
    attr={'POSITION':s.access(q,'VEC3',5122,True,bounds=True),'NORMAL':s.access(n.astype('<f4'),'VEC3',5126),
        'COLOR_0':s.access(np.array(colors,dtype='u1'),'VEC4',5121,True)}
    ix=s.access(np.arange(len(v),dtype='<u2'),'SCALAR',5123,vertex=False)
    mi=s.append('meshes',dict(name=title,primitives=[dict(attributes=attr,indices=ix,material=s.material('oxide'))]))
    de=np.diag([*scale,1]);de[:3,3]=centre
    return mi,de,len(v)//3
def far(s):
    root,solids,g=decode(EXPORT/'cap.step')
    l=read(EXPORT/'rings.json');physics=read(EXPORT/'optical_cases.json')['fresh']
    parent=s.scene('Solar north cap',meta('cap','protected foil and sparse frame',physics['mass_supported_kg'],'Deflect sunlight south to push the Sun north',physical_m_per_model_m=1e9))
    for i,(_,ring,_) in enumerate(g[root]):
        row=l['rings'][i];n=row['sectors']
        mass=physics['physical_tile_equivalents']/64*physics['rings']['equilibrium_tile_kg'][i]
        seg=g[ring];assert len(seg)==n and len(g[seg[0][1]])==4
        md=meta('ring','protected aluminium, rear emitter and carbon frame',mass/n,
            'Weighted optical sector with radial and circumferential chords',ring=i+1,cos_colatitude=physics['rings']['cos_colatitude'][i],detailAsset='engine_ring.glb',mass_basis='per aggregate sector')
        mesh=overview_sector(s,ring,row,l['radius_m']*l['model_m_per_physical_m'])
        s.instances(parent,ring,md,mesh,[x for _,_,x in seg])
def mid(data,s):
    b=Bay(s,data);r=read(EXPORT/'rings.json')['radius_m'];p=read(EXPORT/'optical_cases.json')['fresh']
    md=meta('ring sample','protected mirror tiles',p['rings']['equilibrium_tile_kg'][0],'Inspect the physical pitch inside any selected ring',ring_default=1,tangent_origin='rim-most ring centre, azimuth zero',detailAsset='engine_bay.glb')
    root=s.scene('Local patch of a cap ring',dict(md,mass_kg=16*md['mass_kg']))
    # Tangent basis follows the sphere at each tile. Positive Z points toward the Sun.
    tileposes=[]
    for x in (-1650,-550,550,1650):
        for y in (-1650,-550,550,1650):
            distance=math.hypot(x,y);theta=distance/r;direction=np.array([x,y,0.])/distance
            m=pose();m[:3,:3]=Rotation.from_rotvec(np.cross(direction,[0,0,1])*theta).as_matrix()
            m[:3,3]=1000*(r*math.sin(theta)*direction+np.array([0,0,2*r*math.sin(theta/2)**2]))
            tileposes.append(m)
    # Occupied strips use the optical layout's four leaves and central open hub. Cross-slot gaps remain open.
    sys.path.insert(0,str(LEGACY));from layout import bank
    batches=defaultdict(list)
    for i in range(100):
        j=0
        while j<100:
            own=bank(i,j);end=j+1
            while end<100 and bank(i,end)==own:end+=1
            if own!='hub':
                key=('Steering strip' if own!='fixed' else 'Fixed mirror strip',end-j)
                m=pose(x=(i-49.5)*10000,y=((end+j)/2-50)*10000)
                batches[key].extend(t@m for t in tileposes)
            j=end
    for (kind,count),mats in batches.items():
        area=9960*(10000*count-40)*1e-6
        mesh=s.quad(kind+str(count),9960,10000*count-40,0,'vane' if kind.startswith('Steering') else 'oxide')
        # Same neutral sheet seen from rear: split pickable surfaces.
        s.instances(root,kind,meta('optical field','protected aluminium',area*.000785,'Ten metre inspection strips; cross seams suppressed'),mesh,mats)
        back=s.quad('rear '+str(count),9960,10000*count-40,-.0003,'emitter',False)
        s.instances(root,'Rear emitter',meta('thermal','selective emitter',0,'Reverse side of same strip; mass included on front'),back,mats)
    # Explorable four-tile service pose with a tension-only bridle. Lines point at actual captured spindles.
    scene=s.scene('Four point service study',meta('service study','mixed',0,'Externally supported illustrative pose; see carriage.json'))
    _,solids,g,_=data
    anchor_name='Compliant capture head'
    cable_end=b.g[anchor_name];pin=next(m for label,_,m in cable_end if label=='pin')
    for ix,sx in enumerate((-1,1)):
        for iy,sy in enumerate((-1,1)):
            head=pose(x=sx*55000,y=sy*50000,z=-800,rz=180 if sy>0 else 0)@pose(y=550,rx=-90)
            b.detail(scene,anchor_name,head,id=f'Capture head {ix+1}-{iy+1}')
            a=(head@pin@np.array([0,0,17,1]))[:3]
            end=np.array([sx*235,sy*137,18400-33])
            xf,length=along(a,end);rod=ann(2,length)
            key=f'Service lead {ix+1}-{iy+1}'
            s.instances(scene,key,meta('service bridle','aramid',rod[1]*1.44e-6,'Temporary load line from terminal to carriage axle; connection hardware unqualified'),s.mesh_body(key,rod[0],'aramid'),[xf])
    b.detail(scene,'Captive repair carriage',pose(z=18400,ry=180),id='Suspended carriage')
    for x,y in ((-550,-550),(-550,550),(550,-550),(550,550)):
        # Tile corner context only: film stops 50 m from either centreline.
        s.instances(scene,'Neighbour tile corner',meta('optical context','protected foil',0,'100 m × 100 m crop of a neighbouring tile'),s.quad('Neighbour corner',100000,100000,0,'oxide'),[pose(x=np.sign(x)*100000,y=np.sign(y)*100000)])
    # Docked pair, same two terminal definitions and transforms as the auxiliary STEP.
    eroot,ebody,egraph=decode(EXPORT/'edge_link.step')
    edge=read(EXPORT/'edge_link.json')
    assert edge['step_sha256']==digest(EXPORT/'edge_link.step')
    link=Bay(s,(eroot,ebody,egraph,edge['parts']))
    scene=s.scene('Neighbouring tiles joined across the slot',link.label(eroot))
    link.detail(scene,eroot,id='pair')
def run(mode):
    file={'far':'engine_cap','mid':'engine_ring','near':'engine_bay','detail':'engine_detail'}[mode]
    with TemporaryDirectory(prefix='mesh-',dir=BASE/'cad') as work:
        s=Scene(work,'cap.step' if mode=='far' else 'bay.step')
        if mode=='far':far(s)
        else:{'mid':mid,'near':near,'detail':details}[mode](open_bay(),s)
        s.finish(file+'.glb')
if __name__=='__main__':run(sys.argv[1])
