"""Extract replaceable STEP products using the original reopened station masters."""
import hardware as h
import native
from exchange_caplan import save
import sys
sys.path.insert(0,str(h.ROOT/'design/engine/exhibit/cad'))
from exchange import decode
from OCP.BRepCheck import BRepCheck_Analyzer

def main():
    unit=h.train(); root=h.station()
    native.STEP=h.EXPORT/'caplan_station.step'
    native.reopen(root)
    rows={}
    for key,file in [('collector','collector'),('reactor','reactor'),('primary','main_nozzle'),
                     ('return','return_nozzle'),('wing1','radiator'),('receiver','receiver'),('separator','separator')]:
        obj=unit.children[key].obj
        final=h.EXPORT/(file+'.step')
        native.STEP=final.with_suffix('.partial.step')
        native.step(obj)
        title,solids,graph=decode(native.STEP)
        assert title==obj.name
        assert len(graph[title])==len(obj.children)
        for tag,shape in solids.items():
            assert len(shape.solids())==1 and BRepCheck_Analyzer(shape.wrapped).IsValid(),tag
            assert abs(shape.solids()[0].volume/h.parts[tag].solid.volume-1)<1e-5,tag
        native.STEP.replace(final)
        rows[final.name]=dict(sha256=native.sha(final),bytes=final.stat().st_size,product=title,
                              masters=len(solids),installed_parts=len(graph[title]))
    save('module_exchange.json',dict(source_step_sha256=native.sha(h.EXPORT/'caplan_station.step'),modules=rows))
if __name__=='__main__':main()
