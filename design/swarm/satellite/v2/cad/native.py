"""XCAF writer and independent STEP reader; names, quantities, local transforms and volume are checked."""
from collections import Counter,defaultdict
from functools import lru_cache
import sys,hashlib
from collector import collector
from core import *
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFApp import XCAFApp_Application
from OCP.XCAFDoc import XCAFDoc_DocumentTool
from OCP.STEPCAFControl import STEPCAFControl_Writer,STEPCAFControl_Reader
from OCP.STEPControl import STEPControl_StepModelType
from OCP.IFSelect import IFSelect_ReturnStatus
from OCP.Quantity import Quantity_Color,Quantity_TypeOfColor
from OCP.XCAFDoc import XCAFDoc_ColorType
from OCP.BRepCheck import BRepCheck_Analyzer
from build123d import Compound
STEP=OUT/'collector_v2.step'
def document():
    ext=TCollection_ExtendedString
    app=XCAFApp_Application.GetApplication_s(); doc=TDocStd_Document(ext('XmlOcaf'))
    app.NewDocument(ext('MDTV-XCAF'),doc);app.InitDocument(doc)
    return doc
def named(label,name):
    TDataStd_Name.Set_s(label,TCollection_ExtendedString(name))
    return label
def labelname(label):
    a=TDataStd_Name();assert label.FindAttribute(TDataStd_Name.GetID_s(),a)
    return a.Get().ToExtString()
def step(root):
    doc=document();tree=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    colors=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
    @lru_cache(None)
    def add(o):
        label=named(tree.NewShape(),o.name)
        if isinstance(o,Part):
            sh=o.solid.wrapped
            sh=BRepBuilderAPI_Transform(sh.Located(TopLoc_Location()),sh.Location().Transformation(),True).Shape()
            tree.SetShape(label,sh)
            colors.SetColor(label,Quantity_Color(*STYLE[o.style][1],Quantity_TypeOfColor.Quantity_TOC_RGB),XCAFDoc_ColorType.XCAFDoc_ColorGen)
        else:
            for i in o.children.values():
                named(tree.AddComponent(label,add(i.obj),loc(i.xf).wrapped),i.label)
        return label
    add(root);tree.UpdateAssemblies()
    wr=STEPCAFControl_Writer();wr.SetNameMode(True);wr.SetColorMode(True)
    assert wr.Transfer(doc,STEPControl_StepModelType.STEPControl_AsIs)
    assert wr.Write(str(STEP))==IFSelect_ReturnStatus.IFSelect_RetDone
def reopen(root):
    rd=STEPCAFControl_Reader();assert rd.ReadFile(str(STEP))==IFSelect_ReturnStatus.IFSelect_RetDone
    doc=document();assert rd.Transfer(doc)
    tree=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main());roots=TDF_LabelSequence();tree.GetFreeShapes(roots)
    seen=set()
    def walk(label,o):
        name=labelname(label)
        # STEP exporters use ASCII transliteration inconsistently; all product IDs use ASCII.
        assert name==o.name,(name,o.name)
        if name in seen:return
        seen.add(name)
        if isinstance(o,Part):
            body=Compound(tree.GetShape_s(label))
            solids=body.solids()
            assert len(solids)==1 and BRepCheck_Analyzer(solids[0].wrapped).IsValid(),name
            assert math.isclose(o.solid.volume,solids[0].volume,rel_tol=.00015,abs_tol=.0001),name
            o.solid=solids[0]
        else:
            seq=TDF_LabelSequence();tree.GetComponents_s(label,seq)
            assert seq.Length()==len(o.children),(name,seq.Length(),len(o.children))
            for labelchild,item in zip(seq,o.children.values()):
                key=labelname(labelchild);assert key==item.label,(key,item.label)
                ref=TDF_Label();assert tree.GetReferredShape_s(labelchild,ref)
                tf=tree.GetLocation_s(labelchild).Transformation()
                m=np.eye(4);m[:3]=[[tf.Value(r,c) for c in range(1,5)] for r in range(1,4)]
                assert np.max(abs(m-item.xf))<1e-5,(key,m,item.xf)
                item.xf=m;walk(ref,item.obj)
    assert roots.Length()==1
    walk(roots.First(),root)
    assert seen==set(parts)|set(groups)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def counts(root):
    @lru_cache(None)
    def visit(n):
        total=Counter({n.name:1})
        if isinstance(n,Group):
            for i in n.children.values():total.update(visit(i.obj))
        return total
    return visit(root)
def inspect(root,final):
    occurrences=counts(root); cache={};rows=[]; islands=[]
    for g in groups.values():
        neighbors={k:set() for k in g.children}
        for a,b,role in g.mates:
            p,m=g.reach(a);q,n=g.reach(b)
            rel=np.linalg.inv(m)@n
            key=(p.name,q.name,tuple(np.round(rel[:3].flatten(),7)))
            if key not in cache:cache[key]=p.solid.distance_to(q.solid.moved(loc(rel)))
            gap=cache[key]; ok=gap<=.500000001
            rows.append([g.name,a,b,role,round(gap,9),occurrences[g.name]])
            if ok:
                x,y=a.split('/')[0],b.split('/')[0];neighbors[x].add(y);neighbors[y].add(x)
        components=[]
        while neighbors:
            stack=[next(iter(neighbors))];component=[]
            while stack:
                x=stack.pop()
                if x in neighbors:
                    component.append(x);stack.extend(neighbors.pop(x))
            components.append(component)
        if len(components)>1:islands.append([g.name,sorted(components,key=len)[:-1]])
    bad=[r for r in rows if r[4]>.5]
    report=dict(tolerance_mm=.5,source='reopened STEP' if final else 'design B-rep',step_sha256=sha(STEP) if final else None,
        columns=['assembly','from','to','interface','gap_mm','installed_multiplicity'],pairs=rows,
        installed_mates=sum(r[-1] for r in rows),failed_pairs=bad,disconnected_components=islands)
    write('contacts.json',report)
    print('Failed fits',len(bad),'islands',len(islands),flush=True)
    for r in bad[:35]:print(*r[:5])
    print('islands',str(islands)[:3000],flush=True)
    if final:
        definitions={}
        for p in parts.values():
            v=p.solid.volume
            if v<=0:raise ValueError(p.name)
            faces=p.solid.faces()
            curved=any(f.geom_type.name!='PLANE' for f in faces)
            definitions[p.name]=dict(subsystem=p.sub,material=p.material,finish=p.style,density_kg_m3=DENS[p.material],
                volume_mm3=v,drawing_volume_mm3=p.stock_mm3,unit_mass_kg=v*1e-9*DENS[p.material],
                bounds_mm=[list(p.solid.bounding_box().min),list(p.solid.bounding_box().max)],center_mm=list(p.solid.center()),count=occurrences[p.name],faces=len(faces),curved_surface=curved,nonbox=curved or len(faces)!=6)
        tree={g.name:[dict(id=i.label,definition=i.obj.name,transform_mm=i.xf[:3].round(10).tolist()) for i in g.children.values()] for g in groups.values()}
        write('assembly.json',dict(step_sha256=sha(STEP),root=root.name,units='mm, right handed, +Z sunward',parts=definitions,assemblies=tree,occurrences=dict(occurrences)))
    if bad or islands:raise ValueError('Native contact audit failed; see contacts.json')
if __name__=='__main__':
    r=collector()
    if 'step' in sys.argv:step(r)
    if 'reopen' in sys.argv:reopen(r)
    inspect(r,'reopen' in sys.argv)
