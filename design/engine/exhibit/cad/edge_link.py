"""Two adjacent perimeter stations sharing a temporary compliant service line across the 100 m slot."""
from exchange import *
def link():
    s=station();g=Group('Neighbour to neighbour service link','temporary edge joint')
    dry=Group('Unoccupied perimeter service truss','service truss')
    for i in s.children.values():
        if i.label!='carriage':dry.add(i.label,i.obj,i.xf)
    for j,sign in enumerate((-1,1)):
        station_pose=pose(y=sign*50000,rz=180 if sign>0 else 0)
        g.add(f'Station {j+1}',dry,station_pose)
        head=station_pose@pose(y=550,rx=-90)
        g.put(f'Ferrule {j+1}','Detachable terminal ferrule','Ti',ann(7.4,12,5.92),head@pose(z=83),to=f'Station {j+1}/joint/pin')
        g.put(f'Crimp {j+1}','Line swage neck','Ti',ann(7.4,14,2),head@pose(z=96),to=f'Ferrule {j+1}')
    end=50000-550-89
    g.rod('Service line','Compliant inter-panel service tendon','aramid',(0,-end,0),(0,end,0),2,to='Crimp 1')
    g.link('Service line','Crimp 2','termination')
    return g
def build():
    g=link();d=doc();t=XCAFDoc_DocumentTool.ShapeTool_s(d.Main());product(t,g,{});save(d,EXPORT/'edge_link.step')
    root,solids,graph=decode(EXPORT/'edge_link.step')
    def at(path):
        key=root;m=pose()
        for tag in path.split('/'):
            _,key,x=next(v for v in graph[key] if v[0]==tag);m=m@x
        return solids[key].moved(loc(m))
    dens=read(LEGACY/'interface.json')['stock_inputs']['density_kg_m3']
    report=dict(step_sha256=digest(EXPORT/'edge_link.step'),parts={},mates=[],pitch_m=1100,slot_m=100)
    for namekey,body in solids.items():
        p=parts[namekey]
        mass=sum(s.volume for s in body.solids())*dens[p.material]*1e-9
        assert mass>0,namekey
        report['parts'][namekey]=dict(subsystem=p.sub,material=p.material,function=namekey,mass_kg=mass)
    for a,b,role in g.mates:report['mates'].append(dict(a=a,b=b,role=role,gap_mm=at(a).distance_to(at(b))))
    publish(EXPORT/'edge_link.json',report)
if __name__=='__main__':build()
