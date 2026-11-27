"""Electrical component centre lines in the deployed configuration, millimetres."""
import math
from geometry import Group,ROWS,translate,DENSITY,box,plate,tube,move
HVA="Endpoint high-voltage branches"
LVA="Endpoint low-voltage downleads"
def routing():
    routes=[]
    for leaf in (-1,1):
        for half in (-1,1):
            for station,cy in enumerate((1540,2560)):
                for pole in (-1,1):
                    x=175+pole*8; y=leaf*cy; z=half*3197
                    # Separation in x/y keeps independently insulated circuits apart.
                    rail_y=leaf*(30+12*station+4*pole)
                    routes.append(dict(family=HVA,leaf=leaf,half=half,station=station,pole=pole,
                        section_mm2=2.5,wall_mm=.8,path=[(x,rail_y,0),(x,rail_y,z),(x,y,z),(163,y,z)]))
                    # Conductors drop down the sunward-side service flange to the 48 V trunk.
                    x0=108+pole*17; x1=-12; y+=pole*16
                    routes.append(dict(family=LVA,leaf=leaf,half=half,station=station,pole=pole,
                        section_mm2=105.,wall_mm=1.,path=[(x0,y,half*3057),(x1,y,half*3057),(x1,y,half*(1500+pole*20))]))
    for r in routes:
        r["length_m"]=sum(math.dist(a,b) for a,b in zip(r["path"],r["path"][1:]))/1000
        d=math.sqrt(4*r["section_mm2"]/math.pi);w=r["wall_mm"]
        r["conductor_kg"]=r["section_mm2"]*1e-6*r["length_m"]*DENSITY["Al"]
        r["insulation_kg"]=math.pi*(d*w+w*w)*1e-6*r["length_m"]*DENSITY["PI"]
    for r in routes:
        small=r["family"]==HVA
        length,width,thick,bolt=(16,8,1.2,3) if small else (32,22,3,6)
        # One crimp palm, washer/head/shank and local insulating support per termination.
        palm=plate(length,width,thick,holes=[(0,0,bolt+.4)])
        shank=tube(bolt,thick+5)
        head=tube(bolt*1.8,bolt*.55)
        boot=tube(math.sqrt(4*r["section_mm2"]/math.pi)+5,12,math.sqrt(4*r["section_mm2"]/math.pi)+2)
        r["termination_each_kg"]=(palm.Volume()*DENSITY["Al"]+(shank.Volume()+head.Volume())*DENSITY["steel"]+boot.Volume()*DENSITY["PI"])*1e-9
        r["contact_each_ohm"]=.00015 if small else .000012
        r["hot_bulk_resistivity_ohm_m"]=4.2e-8
        r["resistance_ohm"]=r["length_m"]*4.2e-8/(r["section_mm2"]*1e-6)+2*r["contact_each_ohm"]
    return routes
def add_routing(g):
    routes=routing()
    for family in (HVA,LVA):
        members=[r for r in routes if r["family"]==family]
        kg=sum(r["conductor_kg"]+r["insulation_kg"]+2*r["termination_each_kg"] for r in members)
        ROWS[family]=dict(name=family,subsystem="endpoint wiring addition",count=8,unit_mass_kg=kg/8,mass_kg=kg)
    for r in routes:
        sec=r["section_mm2"];w=r["wall_mm"];d=math.sqrt(4*sec/math.pi)
        for a,b in zip(r["path"],r["path"][1:]):
            h=math.dist(a,b)
            if h==0:continue
            stem=r["family"]+" %.3f mm "%h
            g.rod(stem+"core",r["family"],"Al",a,b,d)
            g.rod(stem+"sleeve",r["family"],"PI",a,b,d+2*w,w,finish="wire")
        small=r["family"]==HVA;length,width,thick,bolt=(16,8,1.2,3) if small else (32,22,3,6)
        palm=plate(length,width,thick,holes=[(0,0,bolt+.4)])
        for x,y,z in (r["path"][0],r["path"][-1]):
            name=r["family"]
            g.stock(name,"Al",palm,(x,y,z+thick/2),name=name+" lug palm")
            g.stock(name,"steel",tube(bolt,thick+5),(x,y,z+(thick-5)/2),name=name+" stud")
            g.stock(name,"steel",tube(bolt*1.8,bolt*.55),(x,y,z+thick+bolt*.275),name=name+" stud head")
            g.stock(name,"PI",tube(d+5,12,d+2),(x,y,z+8),(0,90,0),name=name+" boot")
    # Common feeder folds fit a 1.25 × 0.48 m envelope on the rear hub and along its yoke.
    for s in (-1,1):
        x=175+s*8;z=-400
        pts=[(x,0,0),(x,0,z),(x,800,z),(x+480,800,z),(x+480,-200,z),(x+880,-200,z),(x+880,720,z)]
        for a,b in zip(pts,pts[1:]):
            g.rod("Common feeder %.0f mm"%math.dist(a,b),"Root to endpoint conductor","Al",a,b,math.sqrt(480/math.pi))
    return routes
