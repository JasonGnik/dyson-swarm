"""XCAF product graph. Never flatten an installed article into a list of solids."""
from service_node import *
from common import *
from core import Part
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.TopLoc import TopLoc_Location
from OCP.TCollection import TCollection_ExtendedString as Ext
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
from OCP.collections import Sequence_TDF_Label as Seq
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFApp import XCAFApp_Application
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.STEPCAFControl import STEPCAFControl_Writer,STEPCAFControl_Reader
from OCP.STEPControl import STEPControl_StepModelType
from OCP.IFSelect import IFSelect_ReturnStatus
from build123d import Compound
from functools import lru_cache
from collections import Counter
import yaml

def doc():
    app=XCAFApp_Application.GetApplication_s(); d=TDocStd_Document(Ext('XmlOcaf'))
    app.NewDocument(Ext('MDTV-XCAF'),d);app.InitDocument(d)
    return d
def name(label):
    attr=TDataStd_Name()
    return attr.Get().ToExtString() if label.FindAttribute(TDataStd_Name.GetID_s(),attr) else ''
def named(label,title):
    TDataStd_Name.Set_s(label,Ext(title));return label
def load(path):
    rd=STEPCAFControl_Reader()
    assert rd.ReadFile(str(path))==IFSelect_ReturnStatus.IFSelect_RetDone
    d=doc();assert rd.Transfer(d)
    tree=XCAFDoc_DocumentTool.ShapeTool_s(d.Main())
    roots=Seq();tree.GetFreeShapes(roots);assert roots.Length()==1
    return d,tree,roots.First()
def children(tree,label):
    seq=Seq();tree.GetComponents_s(label,seq)
    for child in seq:
        ref=TDF_Label();assert tree.GetReferredShape_s(child,ref)
        tr=tree.GetLocation_s(child).Transformation();xf=np.eye(4)
        xf[:3]=[[tr.Value(i,j) for j in range(1,5)] for i in range(1,4)]
        yield name(child),ref,xf
def product(tree,o,cache):
    if o.name in cache:return cache[o.name]
    label=named(tree.NewShape(),o.name);cache[o.name]=label
    if isinstance(o,Group):
        for i in o.children.values():
            named(tree.AddComponent(label,product(tree,i.obj,cache),loc(i.xf).wrapped),i.label)
    else:
        sh=o.solid.wrapped
        tree.SetShape(label,BRepBuilderAPI_Transform(sh.Located(TopLoc_Location()),sh.Location().Transformation(),True).Shape())
    return label
def save(d,path):
    tree=XCAFDoc_DocumentTool.ShapeTool_s(d.Main());tree.UpdateAssemblies()
    wr=STEPCAFControl_Writer();assert wr.Transfer(d,STEPControl_StepModelType.STEPControl_AsIs)
    tmp=path.with_suffix('.partial.step')
    assert wr.Write(str(tmp))==IFSelect_ReturnStatus.IFSelect_RetDone
    tmp.replace(path)
# Mirrored docking nodes terminate four local edge rails. Only the NE station carries a carriage.
def stations():
    for x,y in [(495000,500000),(-495000,500000),(495000,-500000),(-495000,-500000)]:
        yield ('North' if y>0 else 'South')+(' east' if x>0 else ' west'),pose(x=x,y=y,z=-800,rz=180 if y<0 else 0)

def latch_recipe(sign):
    return slab(8,36,12,0,((0,sign*12,4.2),))
def make_bay():
    d,t,root=load(LEGACY/'panel.step')
    mechanical=next(r for _,r,_ in children(t,root) if name(r)=='Ring-local mechanical assembly')
    s=station();cache={}
    # Original 4.2 mm pivot bore severs the 4 mm wide magazine fingers into two solids.
    # Retain the bore centre, gauge and pivot datum. Widen only the two finger blanks.
    visited=set()
    def repair(label):
        key=name(label)
        if key in visited:return
        visited.add(key)
        if key.startswith('Captive latch finger '):
            body,_=latch_recipe(int(key.split()[-1]))
            sh=body.wrapped
            t.SetShape(label,BRepBuilderAPI_Transform(sh.Located(TopLoc_Location()),sh.Location().Transformation(),True).Shape())
        elif t.IsAssembly_s(label):
            for _,child,_ in children(t,label):repair(child)
    repair(root)
    bare=Group('Unoccupied perimeter service truss','service truss')
    for i in s.children.values():
        if i.label!='carriage':bare.add(i.label,i.obj,i.xf)
    for i,(label,xf) in enumerate(stations()):
        named(t.AddComponent(mechanical,product(t,s if i==0 else bare,cache),loc(xf).wrapped),label+' service station')
    save(d,EXPORT/'bay.step')
def decode(path):
    d,t,root=load(path);solids={};graph={}
    def visit(r):
        key=name(r)
        if key not in graph and key not in solids:
            if t.IsAssembly_s(r):
                graph[key]=[(id,visit(ch),m) for id,ch,m in children(t,r)]
            else:
                solids[key]=Compound(t.GetShape_s(r))
        return key
    return visit(root),solids,graph
def quantities(root,graph):
    @lru_cache(None)
    def walk(n):
        total=Counter({n:1})
        for _,c,_ in graph.get(n,[]):total.update(walk(c))
        return total
    return walk(root)
def audit():
    from OCP.BRepCheck import BRepCheck_Analyzer
    sys.path.insert(0,str(V5/'panel/materials'))
    from component import attributes, volume
    root,solids,graph=decode(EXPORT/'bay.step')
    station();q=quantities(root,graph);stock=read(LEGACY/'stock.json')['stock']
    dens=read(LEGACY/'interface.json')['stock_inputs']['density_kg_m3']
    rows={};mates=[]
    for key,body in solids.items():
        if key in parts:
            p=parts[key];mat=p.material;sub=p.sub;drawing=p.stock_mm3;fn=key
        else:
            s=stock[key];mat=s['material'];f=attributes(key,mat);sub=f['subsystem'];fn=f['interface'];drawing=volume(s)
            assert q[key]==s['quantity'],key
            if key.startswith('Captive latch finger '):drawing=latch_recipe(int(key.split()[-1]))[1]
        solids_in=body.solids()
        valid=bool(solids_in) and all(BRepCheck_Analyzer(s.wrapped).IsValid() for s in solids_in)
        vol=sum(s.volume for s in solids_in);faces=body.faces();curved=any(f.geom_type.name!='PLANE' for f in faces)
        rows[key]=dict(valid=valid,solids=len(solids_in),material=mat,subsystem=sub,function=fn,quantity=q[key],mass_kg=vol*1e-9*dens[mat],stock_kg=drawing*1e-9*dens[mat],faces=len(faces),nonbox=curved or len(faces)!=6,curved=curved)
    def measured(k,path):
        m=pose()
        for id in path.split('/'):
            _,k,xf=next(v for v in graph[k] if v[0]==id);m=m@xf
        return solids[k].moved(loc(m))
    for g in groups.values():
        for a,b,role in g.mates:
            gap=measured(g.name,a).distance_to(measured(g.name,b))
            mates.append(dict(assembly=g.name,a=a,b=b,role=role,gap_mm=gap))
    # Actual parent perimeter member to the bonded docking sleeves, in neutral tile coordinates.
    def first(k,prefix):
        return next((n,m) for _,n,m in graph[k] if n.startswith(prefix))
    hardware='Central service and adopted sparse reaction frame'
    segments=[(beam,pm@bm) for _,per,pm in graph[hardware] if per.startswith('Perimeter guyed boom assembly')
              for _,beam,bm in graph[per] if beam.startswith('Edge compression boom')]
    for label,station_name,sm in graph['Ring-local mechanical assembly']:
        if 'perimeter service truss' not in station_name.lower():continue
        beam,bm=min(segments,key=lambda v:np.linalg.norm(v[1][:3,3]-sm[:3,3]))
        for i in range(5):
            sleeve=measured(station_name,f'saddle{i}').moved(loc(sm))
            mates.append(dict(assembly=label,a=beam,b=f'saddle{i}',role='sleeve on installed boom',gap_mm=sleeve.distance_to(solids[beam].moved(loc(bm)))))
    # Inherited production fits, remeasured on the published assembly.
    for group,a,b in [('60 to one geared and braked vane drive','Armature shaft','Armature pinion'),('Journal housing and retained split bush','Fixed journal ring','Journal running bush'),('Tear-stop bay 9960 by 9960 phase 1','Structural aluminium','Renewable aluminium'),('Tear-stop bay 9960 by 9960 phase 1','Renewable aluminium','Front dielectric'),('Tear-stop bay 9960 by 9960 phase 1','Structural aluminium','Back selective emitter')]:
        n,m=first(group,a);k,h=first(group,b)
        mates.append(dict(assembly=group,a=n,b=k,role='inherited interface',gap_mm=solids[n].moved(loc(m)).distance_to(solids[k].moved(loc(h)))))
    islands={}
    for g in groups.values():
        ids=set(g.children);seen=set();stack=[next(iter(ids))]
        adjacency={x:set() for x in ids}
        for m in mates:
            if m['assembly']==g.name and m['gap_mm']<=.5:
                a,b=(m[k].split('/')[0] for k in ('a','b'));adjacency[a].add(b);adjacency[b].add(a)
        while stack:
            a=stack.pop()
            if a not in seen:seen.add(a);stack.extend(adjacency[a]-seen)
        if seen!=ids:islands[g.name]=sorted(ids-seen)
    publish(EXPORT/'native.json',dict(step_sha256=digest(EXPORT/'bay.step'),parts=rows,root=root,assemblies=len(graph),mates=mates,disconnected=islands))
    print('parts',len(rows),'issues',[(m['a'],m['b'],m['gap_mm']) for m in mates if m['gap_mm']>.5],islands,flush=True)
if __name__=='__main__':
    {'bay':make_bay,'audit':audit}[sys.argv[1]]()
