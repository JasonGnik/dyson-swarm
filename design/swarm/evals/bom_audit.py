"""Check hierarchical bills at explicit physical boundaries, without summing scenarios together."""
import math
from collections import Counter

def evaluate(a):
    path="bom/out/bom.json"
    el="collector/out/element.json"
    moon="moon/out/moon.json"
    mercury="mercury/out/mercury.json"
    a.context("bom",path,el,moon,mercury)
    if not (a.root/path).is_file():
        a.row("WARN","Program bill of materials","No published hierarchical bill. Program totals, material inventory and capture-scenario rollups cannot be verified.",
              {"expected_reports":1,"published_reports":0},"Publish the program BOM with scenario boundaries and subsystem subtotals.")
        return
    d=a.read(path)
    comparisons=[]
    def walk(obj,name):
        if isinstance(obj,list):
            for i,row in enumerate(obj):walk(row,f"{name}/{i}")
        if not isinstance(obj,dict):return
        total=obj.get("total_mass_kg",obj.get("total_kg"))
        count=obj.get("count",obj.get("quantity"))
        each=obj.get("unit_mass_kg",obj.get("unit_kg"))
        if all(type(x) in (int,float) for x in [total,count,each]):
            comparisons.append((name,total,count*each))
        subtotals=obj.get("mass_by_subsystem_kg",obj.get("subsystem_totals_kg"))
        if type(total) in (int,float) and isinstance(subtotals,dict) and subtotals and all(type(v) in (int,float) for v in subtotals.values()):
            comparisons.append((name+" subsystem sum",total,sum(subtotals.values())))
        for k,v in obj.items():walk(v,name+"/"+k)
    walk(d,"")
    a.pairs("Program line extensions and declared rollups",comparisons,"Count times unit mass and sum of explicit peer subtotals within each scenario.")
    element=d.get("one_collector",d.get("collector",d.get("element",{}))) if isinstance(d,dict) else {}
    if "pilot_collector" in d and "industrial_generator" in d.get("article_catalog",{}):
        el="collector/out/industrial_generator.json"
        a.context("bom",path,el)
    c=a.read(el)
    if d.get("revision")=="r3":
        loc="collector/out/industrial_localization.json"
        c={**c,**{k:a.read(loc)["reference"][k] for k in ("mass_kg","materials_by_mass_kg")}}
        a.context("bom",path,el,loc)
    tests=[]
    for k in ["mass_kg","P_electric_W","P_beamed_W"]:
        if k in element:tests.append((k,element[k],c[k]))
    mat=element.get("materials_by_mass_kg",{})
    tests.extend((k,mat.get(k,0),c["materials_by_mass_kg"].get(k,0)) for k in mat.keys()|c["materials_by_mass_kg"].keys() if mat)
    a.pairs("Program collector interface",tests,"Flight element mass, power and like-for-like material inventories.")
    if len(tests)<3+len(c["materials_by_mass_kg"]) or not any(k.endswith(" subsystem sum") for k,_,_ in comparisons):
        a.row("WARN","Incomplete BOM boundary coverage","Some scenario mass sums or collector contract fields do not have a mapped schema.",{"checked_element_fields":len(tests)})

def hierarchical(a):
    """Rebuild every scenario from its article multiplicities and physical leaves."""
    from current_physics import dictionaries
    folder=a.root/"bom/out"
    articles={};cases={};sources=[]
    for f in sorted(folder.glob("*.json")):
        if f.name=="synchronization.json":continue
        path=str(f.relative_to(a.root)); sources.append(path)
        for name,node in dictionaries(a.read(path)):
            if {"article_counts","mass_by_subsystem_kg","total_mass_kg"}<=node.keys():
                cases[name]=node
            if name=="/article_catalog":
                articles.update({k:[] for k,v in node.items() if v==[]})
            for key,leaves in node.items():
                if isinstance(leaves,list) and leaves and all(isinstance(x,dict) and {"count","unit_mass_kg","subsystem","part","material_mass_fractions"}<=x.keys() for x in leaves):
                    articles[key]=leaves
    if not cases:return
    a.context("bom",*sources)
    pairs=[];unknown=[]
    for name,row in cases.items():
        owners=Counter();material=Counter();locations=Counter()
        missing=set(row["article_counts"])-articles.keys()
        if missing:
            unknown.extend(sorted(missing));continue
        for sku,quantity in row["article_counts"].items():
            for p in articles[sku]:
                unit=p["unit_mass_kg"]*p["count"]
                pairs.append((sku+" "+p["part"],p["total_mass_kg"],unit))
                mass=quantity*unit
                owners[p["subsystem"]]+=mass
                for k,v in p["material_mass_fractions"].items():material[k]+=v*mass
                for k,v in p["source_body_mass_fraction"].items():locations[k]+=v*mass
        pairs.append((name+" total",row["total_mass_kg"],sum(owners.values())))
        for expected,total in [(row["mass_by_subsystem_kg"],owners),(row["mass_by_source_body_kg"],locations),
                               ({**row["element_kg"],**row["unresolved_material_kg"]},material)]:
            pairs.extend((name+" "+k,expected.get(k,0),total.get(k,0)) for k in expected.keys()|total.keys())
    a.pairs("Independent article-by-scenario rollup",pairs,"Multiply physical leaf counts through each scenario and reconstruct each owner's subtotal, material inventory, source body, and overall mass.",
            "Correct the scenario multiplicity or the affected item's unit mass and regenerate the rollup.")
    if unknown:a.row("WARN","Missing BOM article definitions","Referenced templates require a mapped leaf catalog.",{"examples":sorted(set(unknown))[:20]})
    for key,file in [("earth_pilot","element"),("industrial_generator","industrial_generator")]:
        if key not in articles:continue
        path="collector/out/"+file+".json"
        a.context("bom",*sources,path)
        d=a.read(path); materials=Counter()
        if key=="industrial_generator" and a.read("bom/out/bom.json").get("revision")=="r3":
            d=a.read("collector/out/industrial_localization.json")["reference"]
        for p in articles[key]:
            for k,f in p["material_mass_fractions"].items():materials[k]+=p["count"]*p["unit_mass_kg"]*f
        if key=="earth_pilot" and "pilot_collector" in a.read("bom/out/bom.json"):
            from reproduce import diff
            pilot=a.read("bom/out/bom.json")["pilot_collector"]
            changed=[field for field in ("P_electric_W","P_beamed_W","mass_kg","materials_by_mass_kg") if list(diff(pilot[field],d[field]))]
            a.check("Pilot collector power, mass and materials",not changed,"Compare each pilot contract value with its same-technology supplier BOM.",dict(changed_fields=changed,material_categories=len(pilot["materials_by_mass_kg"])),
                    "Regenerate the Earth pilot bill using the primary near-Earth collector release.")
        a.pairs(key+" collector mass",[("total kg",sum(materials.values()),d["mass_kg"])],
                "Independent mass of the program article versus its supplier.")
    csvfile=a.root/"bom/out/bom.csv"
    if csvfile.exists():
        import csv
        totals=Counter();rows=0;bad=0
        with csvfile.open(newline="") as stream:
            for row in csv.DictReader(stream):
                if row.get("row_kind") in ("zero procurement","unpriced hardware"):continue
                extended=float(row["unit_mass_kg"])*int(row["count"])
                bad+=int(not math.isclose(extended,float(row["total_mass_kg"]),rel_tol=1e-9,abs_tol=1e-8))
                totals[row["scenario"]]+=extended;rows+=1
        d=a.read("bom/out/bom.json")
        errors=sum(not math.isclose(totals[k],v["total_mass_kg"],rel_tol=1e-9,abs_tol=1e-8) for k,v in d["scenarios"].items())
        a.context("bom","bom/out/bom.csv","bom/out/bom.json")
        a.check("Spreadsheet scenario totals",not bad and not errors and set(totals)<=set(d["scenarios"]) and all(totals.get(k,0)>0 for k,v in d["scenarios"].items() if v["total_mass_kg"]>0),
                "Extend spreadsheet counts by unit mass separately for each scenario and match the machine bill.",dict(lines=rows,nonempty_scenarios=len(totals),declared_scenarios=len(d["scenarios"]),incorrect_lines=bad,incorrect_totals=errors),
                "Reconcile the CSV count extension against the supplier leaf and scenario multiplicity.")
    d=a.read("bom/out/bom.json")
    if d.get("sync",{}).get("status")!="complete":
        a.context("bom","bom/out/bom.json","bom/out/synchronization.json")
        a.row("WARN","Publication completeness","Program bill was issued provisionally while supplier sign-offs were outstanding.",d.get("sync",{}))
    for conflict in d.get("interface_mismatches",[]):
        if isinstance(conflict,dict) and conflict.get("interface")=="MERC milestone generator" and "industrial_targets" not in a.read("mercury/out/mercury.json"):
            a.context("mercury","mercury/out/mercury.json","collector/out/industrial_generator.json","bom/out/bom.json")
            a.row("WARN","Published industrial milestone boundary","The factory and program BOM price distinct generator articles for capture milestones.",
                  dict(factory=conflict["left"],program=conflict["right"]),
                  "Name each target article explicitly and publish the industrial wing scenario alongside the near-Earth pilot.")
