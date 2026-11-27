"""Replay each producer against the same frozen peer set, in independent private copies."""
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
JOBS = {
    "massdriver": ["model"],
    "bom": ["bom"],
    "collector": ["trades", "reconcile"],  # trades also runs element and verification
    "beaming": ["interface", "network"],
    "moon": ["model"],
    "mercury": ["first_pass", "model", "report"],
    "logistics": ["model"],
    "architecture": ["photon_transport", "traffic", "synthesis", "report"],
}
PARENT = ["v3/lift_research.md","params.yaml", "v3_STATUS.md", "archive_v2/params.yaml", "sim/*.py", "sim/notes_traffic_lanes.md",
          "sim/out/statite_cap_v3.json","sim/out/traffic_lanes.json", "archive_v2/calcs/out/*.json", "v3/out/lift_compare.json", "calcs/out/*.json",
          "engine/alfven_antenna/REPORT.md","engine/alfven_antenna/out/*.json","engine/alfven/out/results.json","engine/atmos/REPORT.md","engine/station/out/station_mass_budget.json","engine/lift_em/out/engine_interface.json"]
def selected():
    from review1127 import EXTRA, SOURCE_REPORTS
    for path in EXTRA:
        if (ROOT/path).is_file():
            yield ROOT/path
    for name in ("steering", "redesign", "industry"):
        yield ROOT.parent/"review1127"/"swx"/(name+".json")
    for name in SOURCE_REPORTS:
        yield ROOT.parent/"review1127"/(name+".md")
    for item in ("orbit.py","ledger.py"):
        yield HERE/item
    for marker in ("MOON3","MERC3","ARCH3","COL3","BOM2"):
        yield ROOT/"runs"/(marker+"-last.md")
    for pat in PARENT:
        yield from ROOT.parent.glob(pat)
    for pat in ["*/round2/*.json","*/round2/out/*.json","bom/inputs/*.zip","collector/notes/peer_inputs/*.json","runs/[A-Z]*2-last.md","bom/out/bom.csv","beaming/out/network.png","calcs/*.py", "*/out/*.json", "*/params.yaml", "*/calcs/*.py", "*/calcs/*.csv",
                "*/calcs/*.tsv","*/calcs/*.npz","*/calcs/*.json","*/calcs/*.yaml","*/calcs/site/*.npz",
                "*/calcs/site/sources.json","*/round1/*.json","*/round1/out/*.json","*/round1/params.yaml",
                "*/notes/r1/*.json","*/notes/round1/*.json","*/notes/**/*.md"]:
        yield from (p for p in ROOT.glob(pat) if HERE not in p.parents and (p.parent.name!="runs" or p.name in {s+"2-last.md" for s in ("COL","BEAM","MERC","MOON","LOG","ARCH")}))

def snapshot(dest):
    for p in set(selected()):
        t = dest / p.relative_to(ROOT.parent)
        t.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, t)
    return dest / ROOT.name

def diff(a,b,path=""):
    """Keep numeric roundoff separate from text and input hashes, with all paths counted."""
    if isinstance(a,dict) and isinstance(b,dict):
        for k in sorted(a.keys() | b.keys()):
            key = f"{path}/{k}"
            if k not in a or k not in b:
                yield key
            else:
                yield from diff(a[k],b[k],key)
    elif isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
        for i,(x,y) in enumerate(zip(a,b)):
            yield from diff(x,y,f"{path}/{i}")
    elif type(a) is int and type(b) is int:
        if a!=b: yield path
    elif type(a) in (float,int) and type(b) in (float,int):
        if not math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-10):
            yield path
    elif type(a)!=type(b) or a!=b:
        yield path

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def provenance(path):
    return path.startswith(("/peer_inputs/","/peer_input_sha256/","/input_sha256/","/provenance/","/provenance_inputs/","/peer_snapshot/","/peer_document_sha256/","/upstream/"))

def entrypoints(frozen,owner):
    from wired import DOC
    if owner=="bom":
        return [s for s in ("bom","model","build_bom","build","publish") if (frozen/owner/"calcs"/(s+".py")).is_file()][:1]
    path=frozen/DOC.get(owner,"_missing")
    if owner=="collector" and (frozen/"collector/out/industrial_control.json").exists():
        return ["r2_model","r3_industrial"]
    if path.is_file() and json.loads(path.read_bytes()).get("revision")=="r3":
        return {"mercury":["round3","r3_verify"],"architecture":["r3_orbits","r3_dense","r3_release","r3_verify"],"moon":["model"]}.get(owner,JOBS.get(owner,[]))
    if not path.is_file() or not str(json.loads(path.read_bytes()).get("revision","")).lower().startswith(("r2","round 2","col r2")):
        return JOBS.get(owner,[])
    candidates={
        "architecture":["r2_port","r2_light","r2_orbits","r2_surface","r2_host","r2_thermal","r2_local","r2_selected","r2_dawn","r2_recoil","r2_release","r2_synthesis","r2_report"],
        "beaming":["service_r2","verify_r2"],"collector":["r2_publish","r2_selection","r2_trades","r2_field","r2_wireless","r2_verify","generator_r2","wired_r2","r2_model"],
        "logistics":["campaign_r2","r2_model","release_r2","r2_release","publish_r2","check_sources"],"mercury":["round2","r2_model","r2_verify"],"moon":["pilot_r2","r2_model"],
    }.get(owner,[])
    scripts=[s for s in candidates if (frozen/owner/"calcs"/(s+".py")).is_file()]
    if owner=="collector" and (frozen/"collector/calcs/r2_model.py").is_file():
        scripts=["r2_model"]
    if owner=="moon" and "Moon R2 release" in (frozen/"moon/calcs/model.py").read_text():
        scripts=["model"]
    if owner=="logistics" and "from round2 import" in (frozen/"logistics/calcs/model.py").read_text():
        scripts=["model",*scripts]
    return scripts

def replay(frozen,owner):
    scripts=entrypoints(frozen,owner)
    if not scripts:
        return [("WARN","producer replay","Current interface precedes a registered replay entry point.",{"published_JSON":len(list((frozen/owner/"out").glob("*.json")))})]
    rows=[]
    with tempfile.TemporaryDirectory(dir=HERE,prefix=".replay-") as folder:
        design=Path(folder)/"design"
        shutil.copytree(frozen.parent,design)
        root=design/frozen.name
        sub=root/owner
        outputs=sorted((sub/"out").glob("*.json"))
        for p in outputs:
            os.utime(p,ns=(1_000_000_000,1_000_000_000))
        if not outputs:
            return [("WARN","producer replay","No published JSON.",{})]
        # Legacy producers consume their contemporaneous R2 contracts. Keep the mixed-release
        # collector's R3 replay on the current frozen tree by restoring overlays between scripts.
        from zipfile import ZipFile
        archive=root/"bom/inputs/round2.zip"
        for script in scripts:
            restore=[]
            if archive.exists() and ((owner in ("beaming","logistics")) or (owner=="collector" and script=="r2_model")):
                with ZipFile(archive) as z:
                    for name in z.namelist():
                        rel=Path(name)
                        if rel.is_absolute() or ".." in rel.parts or rel.parts[0]==owner or rel.suffix not in (".json",".yaml"):continue
                        target=root/rel
                        if target.is_file():
                            restore.append((target,target.read_bytes()))
                            target.write_bytes(z.read(name))
            env={**os.environ,"PYTHONDONTWRITEBYTECODE":"1","PYTHONHASHSEED":"0","OPENBLAS_NUM_THREADS":"1",
                 "MPLCONFIGDIR":folder,"NUMBA_CACHE_DIR":folder,"TMPDIR":folder}
            try:
                proc=subprocess.run([sys.executable,"-B",str(sub/"calcs"/(script+".py"))]+(["--frozen"] if script=="r2_model" and owner=="collector" else []),cwd=sub,
                                 capture_output=True,text=True,timeout=550,env=env)
            except subprocess.TimeoutExpired:
                rows.append(("WARN","replay "+script,"550 s timeout.",{}))
                break
            finally:
                for target,content in restore:target.write_bytes(content)
            if proc.returncode:
                defect="NameError: name " in proc.stderr or "UnboundLocalError:" in proc.stderr
                last=proc.stderr.strip().splitlines()[-1] if proc.stderr.strip() else "no stderr"
                rows.append(("FAIL" if defect else "WARN","replay "+script,"Producer failed on the frozen inputs. "+last[:230],
                             {"exit":proc.returncode,"verified_source_error":defect,"stderr":proc.stderr[-1600:].replace(str(design),"design")}))
                continue
        history=HERE/"round1/results.json"
        old_hashes=json.loads(history.read_text())["inputs_sha256"] if history.exists() else {}
        for p in outputs:
            if p.stat().st_mtime_ns==1_000_000_000:
                historical=old_hashes.get(str(p.relative_to(design)))==digest(p)
                rows.append(("KNOWN_LIMIT" if historical else "WARN","replay "+p.name,
                             "Unchanged archived publication; historical replay is recorded separately." if historical else
                             "No fresh output from recorded entry points.",{}))
                continue
            old=frozen/owner/"out"/p.name
            changed=list(diff(json.loads(old.read_bytes()),json.loads(p.read_bytes())))
            rows.append(("WARN" if changed else "PASS","replay "+p.name,
                         "Compared regenerated JSON with publication. Tolerance 1e-10 relative and absolute.",
                         {"different_paths":len(changed),"provenance_paths":sum(map(provenance,changed)),"other_paths":[k for k in changed if not provenance(k)][:12],"examples":changed[:12],"byte_identical":digest(old)==digest(p)}))
    return rows
