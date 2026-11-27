"""Build the named STEP from CadQuery solids and reopen the STEP assembly tree for mass readback."""
from collections import Counter,defaultdict
from functools import lru_cache
import argparse
import hashlib
from OCP.gp import gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label,TDF_LabelSequence
from OCP.TDocStd import TDocStd_Document
from OCP.XCAFApp import XCAFApp_Application
from OCP.XCAFDoc import XCAFDoc_DocumentTool,XCAFDoc_ColorType
from OCP.STEPCAFControl import STEPCAFControl_Writer,STEPCAFControl_Reader
from OCP.STEPControl import STEPControl_StepModelType
from OCP.IFSelect import IFSelect_ReturnStatus
from OCP.TopLoc import TopLoc_Location
from components import *
from routes import routing

COLORS={"Al":"a5b3c4","Ti":"8999aa","steel":"586778","CFRP":"30404a","PI":"be8e53","Cu":"c57840","graphite":"303941","water":"44849d","silicon":"233f79","glass":"244678","coating":"d5dee0","epoxy":"7d6c65","tungsten":"737575","Mg":"b0bbc4","equipment":"6588a2","AZ410":"e4e9e7","ceramic":"dddac9","FR4":"2a6759","optic":"418aa4","cellglass":"204b87","cells":"254f91","foil":"b88036","dark":"28343d","radiator":"d8dde2","wire":"b17238","engine":"505866","mirror":"d9dfe2","billet":"aeb9c4","pcb":"336957"}
def color(d):
    h=COLORS[d.finish or d.mat]
    return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
def named(label,name):
    TDataStd_Name.Set_s(label,TCollection_ExtendedString(name));return label
def document():
    st=TCollection_ExtendedString
    app=XCAFApp_Application.GetApplication_s()
    doc=TDocStd_Document(st("XmlOcaf"))
    app.NewDocument(st("MDTV-XCAF"),doc);app.InitDocument(doc)
    return doc
def location(m):
    t=gp_Trsf();t.SetValues(*m[:3,:].flatten());return TopLoc_Location(t)
def write_step(root,path):
    doc=document();tree=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    cols=XCAFDoc_DocumentTool.ColorTool_s(doc.Main());defs={};groups={}
    def add(obj):
        if isinstance(obj,Definition):
            if obj.name not in defs:
                label=named(tree.NewShape(),obj.name)
                body=obj.body.wrapped
                baked=BRepBuilderAPI_Transform(body.Located(TopLoc_Location()),body.Location().Transformation(),True).Shape()
                tree.SetShape(label,baked)
                cols.SetColor(label,cq.Color(*color(obj)).wrapped,XCAFDoc_ColorType.XCAFDoc_ColorGen)
                defs[obj.name]=label
            return defs[obj.name]
        if obj.name not in groups:
            grp=named(tree.NewShape(),obj.name);groups[obj.name]=grp
            for idx,(child,m) in enumerate(obj.items):
                named(tree.AddComponent(grp,add(child),location(m)),f"{idx+1:03d} {child.name}")
        return groups[obj.name]
    add(root);tree.UpdateAssemblies()
    writer=STEPCAFControl_Writer();writer.SetNameMode(True);writer.SetColorMode(True)
    assert writer.Transfer(doc,STEPControl_StepModelType.STEPControl_AsIs)
    assert writer.Write(str(path))==IFSelect_ReturnStatus.IFSelect_RetDone
def labelname(label):
    a=TDataStd_Name();assert label.FindAttribute(TDataStd_Name.GetID_s(),a)
    return a.Get().ToExtString()
def read_step(path):
    reader=STEPCAFControl_Reader();reader.SetNameMode(True)
    assert reader.ReadFile(str(path))==IFSelect_ReturnStatus.IFSelect_RetDone
    doc=document();assert reader.Transfer(doc)
    tree=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    roots=TDF_LabelSequence();tree.GetFreeShapes(roots);assert roots.Length()==1
    groups={};parts={};counts=Counter()
    def decode(label):
        name=labelname(label)
        if name in groups or name in parts:return name
        if tree.IsAssembly_s(label):
            children=TDF_LabelSequence();tree.GetComponents_s(label,children);groups[name]=[]
            for c in children:
                target=TDF_Label();assert tree.GetReferredShape_s(c,target)
                xf=tree.GetLocation_s(c).Transformation()
                m=np.eye(4);m[:3,:]=[[xf.Value(r,k) for k in range(1,5)] for r in range(1,4)]
                groups[name].append((decode(target),m))
        else:
            sh=cq.Shape.cast(tree.GetShape_s(label));assert sh.isValid(),name
            bb=sh.BoundingBox();verts=np.array([[x,y,z,1.] for x in [bb.xmin,bb.xmax] for y in [bb.ymin,bb.ymax] for z in [bb.zmin,bb.zmax]]).T
            parts[name]={"shape":sh,"corners":verts,"center":np.array([*sh.Center().toTuple(),1.])}
        return name
    root=decode(roots.First());points=[];mass_moment=np.zeros(3);physical_total=0.; instance_count=0
    for name,p in parts.items():
        d=DEFS[name];v=p["shape"].Volume()
        assert abs(d.body.Volume()-v)<max(1e-3,abs(v)*1e-4),(name,d.body.Volume(),v)
        p["volume"]=v;p["unit_mass"]=v*1e-9*DENSITY[d.mat] if d.mat in DENSITY else d.allowance*ROWS[d.row]["unit_mass_kg"]
    @lru_cache(None)
    def aggregate(n):
        if n in parts:
            p=parts[n]
            return (Counter({n:1}),p["unit_mass"],p["center"][:3]*p["unit_mass"],p["corners"],len(p["shape"].Solids()))
        counter=Counter();total=0.;moment=np.zeros(3);boxes=[];solids=0
        for child,l in groups[n]:
            cn,cm,cj,bb,ns=aggregate(child)
            counter.update(cn);total+=cm;moment+=l[:3,:3]@cj+l[:3,3]*cm
            boxes.append((l@bb)[:3,:]);solids+=ns
        bb=np.concatenate(boxes,axis=1)
        mn=bb.min(axis=1);mx=bb.max(axis=1)
        bounds=np.array([[x,y,z,1.] for x in [mn[0],mx[0]] for y in [mn[1],mx[1]] for z in [mn[2],mx[2]]]).T
        return counter,total,moment,bounds,solids
    counts,physical_total,mass_moment,bb,instance_count=aggregate(root);bounds=bb[:3].T
    defs=[];by_sub=defaultdict(lambda:defaultdict(float));by_row=defaultdict(float)
    for name,item in sorted(parts.items()):
        d=DEFS[name];q=counts[name];geo=d.mat in DENSITY;mass=item["unit_mass"]*q
        subsys=ROWS[d.row]["subsystem"];by_sub[subsys]["b_rep_kg" if geo else "equipment_allowance_kg"]+=mass
        defs.append(dict(name=name,qty=q,volume_mm3=item["volume"],density_kg_m3=DENSITY.get(d.mat),material=d.mat,subsystem=subsys,budget_row=d.row,source="b_rep" if geo else "vendor_allowance",mass_kg=mass))
        by_row[d.row]+=mass
    for row,r in ROWS.items():
        by_sub[r["subsystem"]]["budget_kg"]+=r["mass_kg"]
    for v in by_sub.values():
        v["estimate_kg"]=v["b_rep_kg"]+v["equipment_allowance_kg"]
        v["difference_percent"]=100*(v["estimate_kg"]/v["budget_kg"]-1)
    bmin,bmax=bounds.min(axis=0),bounds.max(axis=0)
    return dict(configuration="Industrial Si generator, Mg loaded, attached 48 V compute host with branch routing additions",native_unit="mm",
         length_definition="AABB of transformed leaf boxes; bounds certified separately against the extremal guide rails",
         solid_instances=instance_count,unique_definitions=len(defs),extents_mm=(bmax-bmin).tolist(),bounds_mm=[bmin.tolist(),bmax.tolist()],
         center_of_mass_mm=(mass_moment/physical_total).tolist(),mass_kg=physical_total,material_geometry_kg=sum(v["b_rep_kg"] for v in by_sub.values()),
         equipment_allowance_kg=sum(v["equipment_allowance_kg"] for v in by_sub.values()),
         subsystems=by_sub,rows={k:dict(cad_kg=by_row[k],budget_kg=v["mass_kg"]) for k,v in ROWS.items()},definitions=defs)
def compare_basis(m):
    doc=json.loads((HERE.parent/"materials/procurement_basis.json").read_text())
    by_name={r["id"].split("/",1)[1]:r for r in doc["parts"]}
    assert m["rows"].keys()==by_name.keys()
    buckets=defaultdict(lambda:defaultdict(float))
    for n,r in m["rows"].items():
        budget=by_name[n];r["budget_kg"]=budget["mass_kg"]
        buckets[budget["subsystem"]]["budget_kg"]+=r["budget_kg"]
    for d in m["definitions"]:
        sub=by_name[d["budget_row"]]["subsystem"];d["subsystem"]=sub
        buckets[sub]["b_rep_kg" if d["source"]=="b_rep" else "equipment_allowance_kg"]+=d["mass_kg"]
    for v in buckets.values():
        v["estimate_kg"]=v["b_rep_kg"]+v["equipment_allowance_kg"]
        v["difference_percent"]=100*(v["estimate_kg"]/v["budget_kg"]-1)
    m["subsystems"]=buckets
    return sum(x["budget_kg"] for x in buckets.values())
def mass_gate(m):
    budget=compare_basis(m);failures=[]
    for n,v in m["subsystems"].items():
        if abs(v["difference_percent"])>5:failures.append(f"{n}: {v['difference_percent']:+.2f}%")
    if abs(m["mass_kg"]/budget-1)>.02:failures.append("installed pair diverges by >2%")
    return dict(passes=not failures,full_pair_tolerance_pct=2,subsystem_tolerance_pct=5,independent_procurement_kg=budget,findings=failures)
def source_hashes():
    files=[HERE/n for n in ("geometry.py","components.py","equipment.py","photonics.py","station.py","routes.py","saddles.py","leaf_support.py","bus_support.py","params.yaml","build.py")]
    files.extend([DESIGN/"params.yaml",COL/"out/industrial_generator.json",COL/"out/hosts.json",COL/"notes/cad_spec.md"])
    return {str(p.relative_to(DESIGN)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
def main():
    parser=argparse.ArgumentParser();parser.add_argument("--step",action="store_true");parser.add_argument("--mesh",action="store_true");args=parser.parse_args()
    root=spacecraft()
    import saddles
    (HERE/"saddles.json").write_text(json.dumps(saddles.finish(),indent=2,default=float)+"\n")
    (HERE/"routing.json").write_text(json.dumps(dict(units="Coordinates mm; kg, ohm and m as labelled",routes=routing()),indent=2)+"\n")
    print("geometry frozen", len(DEFS), flush=True)
    if args.step:
        write_step(root,HERE/"pair.step")
        m=read_step(HERE/"pair.step");m["gate"]=mass_gate(m)
        m["source_sha256"]=source_hashes()
        m["step_sha256"]=hashlib.sha256((HERE/"pair.step").read_bytes()).hexdigest()
        (HERE/"mass_properties.json").write_text(json.dumps(m,indent=2)+"\n")
        (HERE/"routing.json").write_text(json.dumps(dict(units="path coordinates mm; one signed pole per record; length m, mass kg, resistance ohm",routes=routing()),indent=2)+"\n")
        print(m["mass_kg"],m["gate"],flush=True)
    if args.mesh:
        from mesh import stage
        stage(root)
    if args.step and not m["gate"]["passes"]:raise SystemExit(2)
if __name__=="__main__":main()
