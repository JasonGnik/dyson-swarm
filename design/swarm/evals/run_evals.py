"""Run with the project venv: python evals/run_evals.py. Exit 1 for design FAIL, 2 for incomplete execution."""
import sys
sys.dont_write_bytecode=True
import json
import os
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import bom_audit
import collector
import industry
import integration
import links
import metadata
import orbit
import transport
import stress
import wired
import current_physics
import round3
import review1127
import satellite_pair
import windows
from ledger import Audit
from reproduce import HERE, ROOT, JOBS, digest, replay, snapshot, entrypoints

STATUS=("PASS","FAIL","WARN","KNOWN_LIMIT")
OWNERS=tuple(JOBS)

def report(rows,manifest,execution_errors):
    counts={}
    for owner in dict.fromkeys([*OWNERS,"cross-subsystem",*(r["subsystem"] for r in rows)]):
        c=Counter(x["status"] for x in rows if x["subsystem"]==owner)
        counts[owner]={k:c[k] for k in STATUS}
    return dict(schema_version=1,generated_utc=datetime.now(timezone.utc).isoformat(),inputs_sha256=manifest,
                counts=counts,totals={k:sum(c[k] for c in counts.values()) for k in STATUS},
                execution_errors=execution_errors,checks=rows)

def compact(value):
    if isinstance(value,float):
        return format(value,".6g")
    if isinstance(value,list) and len(value)>7:
        return f"{len(value)} entries"
    if isinstance(value,dict) and len(value)>5:
        return f"{len(value)} entries"
    return str(value)
def metric_text(metrics):
    return ", ".join(k+"="+compact(v) for k,v in metrics.items()
                     if (not isinstance(v,(list,dict)) or len(v)) and k not in ("annual_dv_m_s","review_locations","unresolved_paths","stderr"))
def link(source):
    if source.startswith("https://"):
        from urllib.parse import urlparse
        return f"[{urlparse(source).netloc}]({source})"
    return f"[{source}](../{source})"
def md(d):
    rows=d["checks"]
    lines=["# Swarm evaluation results","",f"Snapshot {d['generated_utc']}. Run `python evals/run_evals.py` from the swarm root with the design virtual environment. The [Round 1 audit](round1/results.md) preserves the original beaming design. Input fingerprints and full measurements are in [results.json](results.json).","",
           "PASS records agreement at the stated boundary. FAIL records a verified contradiction. WARN flags incomplete evidence or a replay difference. KNOWN_LIMIT records an explicit modeling or qualification limit.",
           "","| Subsystem | PASS | FAIL | WARN | KNOWN_LIMIT |","|---|---:|---:|---:|---:|"]
    for k,c in list(d["counts"].items())+[("Total",d["totals"])]:
        lines.append("| "+k+" | "+" | ".join(str(c[s]) for s in STATUS)+" |")
    lines+=["","## Bugs found",""]
    bugs=[r for r in rows if r["status"]=="FAIL" or r.get("suggested_fix") and r["status"]=="WARN" and r["check"].startswith("Published")]
    for r in bugs:
        lines.append("- **"+r["subsystem"]+" · "+r["check"]+"** — "+r["detail"]+" "+metric_text(r["metrics"])+". "+(r["suggested_fix"] or "")+" "+" ".join(map(link,r["sources"])))
    if not bugs:lines.append("No verified contradiction in the evaluated ledgers.")
    lines+=["","## Reproducibility and coverage","",
            "The R3 snapshot includes the five release markers. Producers ran in private copies. The retained R2 campaigns used the peer inputs preserved in the released R2 archive. A file had to be freshly written to qualify for comparison. Numeric replay tolerance is 1e−10 relative or absolute. Peer hash and revision differences count separately from physical changes. The dated manifests identify which publications were available.",
            "", "Unit checks use producer field definitions and the shared Pint registry. The physics rows test independent dimensional relationships and values. Literature rows flag candidate claims with missing local source attribution and preserve their file and line in JSON. A URL scan alone cannot verify a claim against a paper."]
    for owner in d["counts"]:
        lines+=["","## "+owner,"","| Status | Check | Evidence and measurements | Sources |","|---|---|---|---|"]
        for r in rows:
            if r["subsystem"]!=owner:continue
            evidence=(r["detail"]+" "+metric_text(r["metrics"])).replace("|","\\|").replace("\n"," ")
            if r["check"].startswith("Literature") and r["metrics"]["review_locations"]:
                evidence+=". First review location "+r["metrics"]["review_locations"][0]
            lines.append("| "+r["status"]+" | "+r["check"]+" | "+evidence+" | "+" ".join(map(link,r["sources"]))+" |")
    return "\n".join(lines)+"\n"

def publish(name,body):
    with tempfile.NamedTemporaryFile("w",dir=HERE,delete=False) as tmp:
        tmp.write(body)
    os.replace(tmp.name,HERE/name)

def main():
    errors=[]
    with tempfile.TemporaryDirectory(prefix=".snapshot-",dir=HERE) as work:
        frozen=snapshot(Path(work)/"design")
        manifest={str(p.relative_to(frozen.parent)):digest(p) for p in sorted(frozen.parent.rglob("*")) if p.is_file()}
        a=Audit(frozen)
        subs=sorted(set(OWNERS)|{p.parents[1].name for p in frozen.glob("*/out/*.json")})
        def run(owner,fn):
            try:fn()
            except (FileNotFoundError,KeyError) as exc:
                a.context(owner)
                a.row("WARN","Missing input for "+fn.__name__,str(exc))
                errors.append(str(exc))
            except Exception as exc:
                a.context(owner)
                a.row("WARN","Incomplete evaluation "+fn.__name__,repr(exc))
                errors.append(repr(exc))
        # Reserve a CPU slot for a concurrent render or the engine suite when requested.
        replay_workers = max(1, min(2, int(os.getenv("SWARM_EVAL_WORKERS", "2"))))
        with ThreadPoolExecutor(max_workers=replay_workers) as pool:
            workers={o:pool.submit(replay,frozen,o) for o in subs}
            baseline=[("collector",collector.evaluate),("collector",orbit.evaluate),("beaming",links.evaluate),
                      ("moon",industry.moon),("mercury",industry.mercury),("logistics",transport.evaluate),
                      ("architecture",integration.architecture)]
            current={"collector":wired.generator,"beaming":wired.feeder,"architecture":wired.geometry,
                     "moon":wired.lunar,"mercury":wired.mercurian,"logistics":wired.freight}
            revisions={owner:wired.is_r2(a,owner) for owner in current}
            suites=[(o,fn) for o,fn in baseline if not revisions[o]]
            suites.extend((o,fn) for o,fn in current.items() if revisions[o])
            if revisions["logistics"]:
                suites.extend([("logistics",windows.evaluate),("logistics",windows.staging),("logistics",windows.campaign)])
            if revisions["architecture"]:
                suites.append(("architecture",current_physics.architecture))
            for site in ("moon","mercury"):
                if revisions[site]:
                    suites.append((site,lambda audit, site=site:current_physics.industrial(audit,site)))
            if any(revisions.values()):
                suites.append(("cross-subsystem",wired.cross))
            else:
                suites.extend([("cross-subsystem",integration.cross),("cross-subsystem",stress.evaluate)])
            suites.extend([("bom",bom_audit.evaluate),("bom",bom_audit.hierarchical)])
            if (frozen/round3.HISTORY).is_file():
                suites.extend([("collector",round3.collector),("massdriver",round3.freight),("mercury",round3.growth),("architecture",round3.engine),("cross-subsystem",round3.columns)])
            suites.extend([("bom", review1127.material), ("collector", review1127.operating_cases), ("blockers", review1127.industry),
                           ("power_service", review1127.surface), ("spacex_baseline", review1127.calendars),
                           ("massdriver", review1127.terminals), ("cross-subsystem", review1127.sources)])
            for owner,fn in suites:
                def execute():fn(a)
                execute.__name__=fn.__module__+"."+fn.__name__
                run(owner,execute)
            for owner in subs:
                files=[str(p.relative_to(frozen)) for p in sorted((frozen/owner/"out").glob("*.json"))]
                run(owner,lambda:metadata.units(a,owner,files))
                run(owner,lambda:metadata.literature(a,owner))
                def collect():
                    for status,name,detail,measure in workers[owner].result():
                        sources=[owner+"/out/"+name.removeprefix("replay ")] if name.endswith(".json") else []
                        a.context(owner,*sources,*[owner+"/calcs/"+s+".py" for s in entrypoints(frozen,owner)])
                        if "exit" in measure and not measure.get("verified_source_error") or "timeout" in detail.lower():
                            errors.append(owner+" "+name)
                        a.row(status,name,detail,measure,"Correct the undefined binding in the owning producer and regenerate its dependent ledgers." if measure.get("verified_source_error") else None)
                run(owner,collect)
        # Detect a late peer publish even when a file appeared or disappeared mid-run.
        from reproduce import selected
        current={str(p.relative_to(ROOT.parent)):digest(p) for p in set(selected())}
        changes=sorted(k for k in manifest.keys()|current.keys() if manifest.get(k)!=current.get(k))
        a.context("cross-subsystem")
        a.row("WARN" if changes else "PASS","Snapshot stability","Compare frozen and final source inventory.",
              {"hashed_files":len(manifest),"changed_during_run":changes})
        candidate_inputs = satellite_pair.run_gate(a, ROOT)
        for path, fingerprint in candidate_inputs.items():
            manifest.setdefault(path, fingerprint)
        d=report(a.rows,manifest,errors)
    body=md(d)
    publish("results.json",json.dumps(d,indent=2,allow_nan=False)+"\n")
    publish("results.md",body)
    print(d["totals"],"execution errors:",errors)
    return 2 if errors else int(bool(d["totals"]["FAIL"]))

if __name__=="__main__":
    sys.exit(main())
