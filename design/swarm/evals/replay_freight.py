"""Read frozen producer stage records in their own interpreter."""
from pathlib import Path
import json
import sys

def main():
    root=Path(sys.argv[1])
    sys.path.insert(0,str(root/"logistics/calcs"))
    from arrival import lander,solve
    from campaign import assemble,refill
    land,burn=lander()
    bank=json.loads((root/"logistics/calcs/windows.json").read_text())
    manifest=json.loads((root/"logistics/out/logistics.json").read_text())
    rows=[]
    for item in manifest.get("mercury_windows",[]):
        matches=[r for r in bank if r["departure"]==item["departure"]]
        if len(matches)!=1:
            continue
        leg=solve(matches[0],land,burn)
        rows.append(dict(departure=leg["departure"],stage_list=[land,*leg["stages_from_payload"]],
                         assembly=assemble(leg["stages_from_payload"],land,leg["departure"])))
    print(json.dumps(dict(routes=rows,refills=[refill(m) for m in [10,25,28,50]])))
if __name__=="__main__":
    main()
