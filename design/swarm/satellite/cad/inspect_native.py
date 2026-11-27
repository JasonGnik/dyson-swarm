"""Independent readback of the STEP assembly, including finite optical cones and rotating contacts."""
from collections import Counter
import json
from build import *

def inspect():
    manifest=json.loads((HERE/"mass_properties.json").read_text());path=HERE/"pair.step"
    assert hashlib.sha256(path.read_bytes()).hexdigest()==manifest["step_sha256"]
    rd=STEPCAFControl_Reader();rd.SetNameMode(True);assert rd.ReadFile(str(path))==IFSelect_ReturnStatus.IFSelect_RetDone
    doc=document();assert rd.Transfer(doc);tree=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    roots=TDF_LabelSequence();tree.GetFreeShapes(roots);groups={};defs={};bounds={}
    def decode(l):
        n=labelname(l)
        if n in bounds:return n
        if tree.IsAssembly_s(l):
            ch=TDF_LabelSequence();tree.GetComponents_s(l,ch);groups[n]=[];bb=[]
            for c in ch:
                t=TDF_Label();assert tree.GetReferredShape_s(c,t)
                a=tree.GetLocation_s(c).Transformation();m=np.eye(4)
                m[:3,:]=[[a.Value(k,j) for j in range(1,5)] for k in range(1,4)]
                d=decode(t);groups[n].append((d,m));bb.append((m@bounds[d])[:3])
            pts=np.concatenate(bb,axis=1);mn,mx=pts.min(axis=1),pts.max(axis=1)
        else:
            defs[n]=cq.Shape.cast(tree.GetShape_s(l));b=defs[n].BoundingBox()
            mn,mx=[b.xmin,b.ymin,b.zmin],[b.xmax,b.ymax,b.zmax]
        bounds[n]=np.array([[x,y,z,1] for x in [mn[0],mx[0]] for y in [mn[1],mx[1]] for z in [mn[2],mx[2]]]).T
        return n
    root=decode(roots.First())
    def placed(n,m):
        return cq.Shape.cast(defs[n].wrapped.Moved(location(m)))
    powers={}
    for s in (-1,1):
        x0=s*1060;z0=200;r0=70;length=33000.;angle=.35
        cone=cq.Solid.makeCone(r0,r0+length*math.tan(math.radians(angle)),length,cq.Vector(x0+s*.01,0,z0),cq.Vector(s,0,0))
        collisions=[];narrow=[]
        def check(n,m):
            pts=(m@bounds[n])[:3];lo,hi=pts.min(axis=1),pts.max(axis=1)
            xf=hi[0] if s>0 else lo[0];distance=s*(xf-x0)
            if distance<=.01:return
            rad=r0+distance*math.tan(math.radians(angle))
            dy=max(lo[1],0,-hi[1]);dz=max(lo[2]-z0,0,z0-hi[2])
            if math.hypot(dy,dz)>rad:return
            if n in defs:
                narrow.append(n);vol=placed(n,m).intersect(cone).Volume()
                if vol>1e-3:collisions.append([n,vol])
            else:
                for d,q in groups[n]:check(d,m@q)
        check(root,np.eye(4))
        powers[str(s)]=dict(start_mm=[x0,0,z0],half_angle_deg=angle,aperture_radius_mm=r0,range_mm=length,
                            narrowed_candidates=narrow,intersecting_solids_mm3=collisions)
    target="Roll-out wing +1";native=next(q for n,q in groups[root] if n==target and q[0,3]>0)
    g=next(n for n,q in groups[root] if n=="Flight bus")
    fixed=[(n,placed(n,q)) for n,q in groups[g] if n in ["Cant bearing outer race","Bearing race retainer"] and q[0,3]>0 and q[1,3]>0]
    rot=[(n,q) for n,q in groups[target] if n in ["Rotating bearing torque flange","Batten to inner race key"]]
    worst=0.;mingap=float("inf");sweep=[]
    for theta in [0,8,16,24,32,38,45,60,75,90]:
        vol=0.;gap=float("inf")
        for n,q in rot:
            rotor=placed(n,translate(native[:3,3])@translate(xyz=(theta,0,0))@q)
            for _,body in fixed:
                vol+=rotor.intersect(body).Volume();gap=min(gap,rotor.distance(body))
        mingap=min(mingap,gap);worst=max(worst,vol);sweep.append([theta,vol,gap])
    # Root moving keys are within the retainer bore at all angles; torque flange is inboard of retainer plane.
    d=defs["Batten to inner race key"].BoundingBox()
    key_max=max(math.hypot(200+a,-48+b) for a in [d.ymin,d.ymax] for b in [d.zmin,d.zmax])
    pod=groups["Magnesium propulsion pod"]
    stock=next(placed(n,q) for n,q in pod if n=="Solid magnesium billet")
    body=next(placed(n,q) for n,q in pod if n=="Slotted cartridge can")
    fins=[placed(n,loc@q) for name,loc in pod if name=="Edge-on radiator petal" for n,q in groups[name] if n=="Pod radiator petals"]
    fork=[placed(n,q) for n,q in pod if n.startswith("Fork spreader") or n.startswith("Fork cheek upper")]
    can_to_fin=min(body.distance(f) for f in fins)
    shaft_d=12.;bore=12.25;load=48+125/.44
    strut_area=math.pi*(39.4**2-35.4**2)/4
    materials={"per_end_load_N":load,"socket_nominal_axial_stress_MPa":load/strut_area,
               "bond_average_shear_MPa":load/(math.pi*35*95),"socket_wall_mm":2.0,"assumed_Al_allowable_MPa":100,
               "assumed_bond_shear_allowable_MPa":1,"condition":"Static, nominal axial section. Proof, fatigue, laminate peel and thermal cycling remain unqualified."}
    nman=[d for d in manifest["definitions"] if d["source"]=="vendor_allowance" and d["mass_kg"]>0]
    class_hits=Counter((d["subsystem"] for d in manifest["definitions"]))
    signatures={(len(sh.Solids()),len(sh.Faces()),float(f"{sh.Volume():.7g}")) for sh in defs.values()}
    known=dict(apertures=powers,root_rotor=dict(sweep_deg_volume_mm3_gap_mm=sweep,minimum_clearance_mm=mingap,worst_overlap_mm3=worst,
                  key_max_radius_mm=key_max,retainer_bore_radius_mm=228),fit=dict(clevis_diametral_clearance_mm=bore-shaft_d,
                  leaf_side_clearance_mm=.4,sleeve_radial_clearance_mm=(102-1.4-100)/2,
                  Mg_can_to_petal_mm=can_to_fin,Mg_to_fork_mm=min(stock.distance(f) for f in fork)),
                  socket=materials,upper_root_torque_Nm=125,part_count=dict(assembly_masters=len(groups),part_masters=len(defs),
                  geometric_signatures=len(signatures),solid_placements=manifest["solid_instances"],masters_by_subsystem=class_hits,
                  supplier_residual_definitions=len(nman),supplier_residual_mass_kg=sum(d["mass_kg"] for d in nman),
                  older_station=dict(released_solid_placements=626,unique_leaf_labels=626,geometric_signatures=58)))
    from drive_check import check as check_drives
    known["drive_and_pod"]=check_drives(root,groups,defs,placed)
    from mount_check import check as check_mounts
    known["leaf_mounts"]=check_mounts(root,groups,defs,placed)
    checks=dict(leaf_mounts=known["leaf_mounts"]["passes"],optical_clear=all(not d["intersecting_solids_mm3"] for d in powers.values()),root_rotor_clear=worst<1e-3 and mingap>.05,
                key_inside_retainer=key_max<228,can_clear_of_petals=can_to_fin>1,loaded_Mg_clear_of_fork=known["fit"]["Mg_to_fork_mm"]>1)
    known.update(step_sha256=manifest["step_sha256"],checks=checks,passes=all(checks.values()))
    (HERE/"native_checks.json").write_text(json.dumps(known,indent=2,default=float)+"\n");print(known["checks"])
    if not known["passes"]:raise SystemExit(2)
if __name__=="__main__":inspect()
