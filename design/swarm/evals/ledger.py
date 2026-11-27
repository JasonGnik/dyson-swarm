"""Report primitives. Unit conversions use the program's shared registry."""
import json
import math
import sys
from pathlib import Path
from functools import lru_cache
import yaml

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"calcs"))
from swarm_common import C, Q_

AU = C.AU.to("m").m
GM = C.GM_sun.to("m^3/s^2").m
L = C.L_sun.to("W").m
SIG = C.sigma_SB.to("W/m^2/K^4").m
LIGHT = C.c.to("m/s").m
YEAR = Q_(1,"yr").to("s").m
class Audit:
    def __init__(self,root):
        self.root=root
        self.rows=[]
        self.sources=[]
    @lru_cache(maxsize=128)
    def read(self,path):
        text=(self.root/path).read_text()
        return yaml.safe_load(text) if path.endswith("yaml") else json.loads(text)
    def context(self,owner,*sources):
        self.owner=owner
        self.sources=list(sources)
    def row(self,status,name,detail,metrics=None,fix=None):
        self.rows.append(dict(subsystem=self.owner,check=name,status=status,detail=detail,
                              metrics=metrics or {},sources=list(self.sources),suggested_fix=fix))
    def check(self,name,ok,detail,metrics,fix=None):
        self.row("PASS" if ok else "FAIL",name,detail,metrics,fix if not ok else None)
    def pairs(self,name,pairs,detail,fix=None,rtol=2e-8,atol=1e-8):
        pairs=list(pairs)
        if not pairs:
            self.row("WARN",name,"No corresponding observations.")
            return
        bad=[(str(k),a,b) for k,a,b in pairs if not math.isclose(a,b,rel_tol=rtol,abs_tol=atol)]
        key,a,b=max(pairs,key=lambda p:abs(p[1]-p[2])/max(atol,abs(p[2]),1e-100))
        self.check(name,not bad,detail,dict(comparisons=len(pairs),mismatches=len(bad),worst=str(key),
                   published=a,independent=b,examples=bad[:4]),fix or "Reconcile the published fields against the stated equation.")
