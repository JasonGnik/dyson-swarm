"""Twin converter internals at fin centres. Branch cuts measured at hot terminals."""
import math
from geometry import DENSITY,ROWS,box,tube,plate
ROW="Wing station split power leads"
def parts():
    paths=[]
    for k in (-1,1):
        for pole in (-1,1):
            for kind,area in (("input",16.),("output",2.5)):
                # Small vertical separation between raw strings and the isolated 1 kV bus.
                yo=3125-26+pole*6;zi=-57 if kind=="input" else -45
                a=(0,yo,zi);b=(k*1005,3385+pole*6,-52 if kind=="input" else -45)
                L=math.dist(a,b)/1000;d=math.sqrt(4*area/math.pi);wall=.8
                paths.append(dict(kind=kind,section_mm2=area,pole=pole,stage_half=k,path=[a,b],length_m=L,core_kg=2.7e-3*area*L,
                    jacket_kg=1.42e-3*math.pi*(d*wall+wall*wall)*L,resistance_ohm=4.2e-8*L/(area*1e-6)+.00012*2,
                    contact_each_ohm=.00012))
    return paths
def add_links(g,x,side):
    p=parts();palm=plate(20,10,1.5,holes=[(0,0,4.4)])
    stud=tube(4,7);term=(palm.Volume()*2700+stud.Volume()*7800)*1e-9
    kg=sum(r["core_kg"]+r["jacket_kg"]+2*term for r in p)
    ROWS[ROW]=dict(name=ROW,subsystem="generator PMAD",count=20,unit_mass_kg=kg,mass_kg=20*kg)
    for r in p:
        area=r["section_mm2"];d=math.sqrt(4*area/math.pi)
        a,b=[(x+ax,side*ay,az) for ax,ay,az in r["path"]]
        g.rod("Split "+r["kind"]+" core",ROW,"Al",a,b,d)
        g.rod("Split "+r["kind"]+" insulation",ROW,"PI",a,b,d+1.6,.8,finish="wire")
        for endx,y,z in (a,b):
            g.stock(ROW,"Al",palm,(endx,y,z+2),name="Station crimp palm")
            g.stock(ROW,"steel",stud,(endx,y,z+1),name="Station termination stud")
    return dict(count=20,per_station_kg=kg,total_kg=20*kg,termination_each_kg=term,station_paths=p)
