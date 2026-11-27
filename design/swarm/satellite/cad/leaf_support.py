"""Demountable truss frames and joints. Coordinates in leaf frame, mm, origin first tile edge."""
from geometry import *
from equipment import round_screw
FRAME="Leaf transverse truss and root bridges"
CLIPS="Leaf tile mounting assemblies"
XRAIL=-114.;XLONG=-64.;CLIP_Y=485.;CLIP_Z=418.;ROOT_Y=-120.
D=28.; WALL=.7; RLONG=35.
def circular(d):return math.pi*d*d/4
def mass_mm3(v,mat):return v*DENSITY[mat]*1e-9
def bill():
    # Independent stock estimates before machining. Use real tube gauges, purchased screw weights,
    # and blank metal before subtracting small stud holes or machining face relief.
    line=[]
    def add(fam,name,qty,v,material):
        line.append(dict(family=fam,item=name,qty=qty,volume_mm3_each=v,material=material,
                         density_kg_m3=DENSITY[material],mass_kg=qty*mass_mm3(v,material)))
    add(FRAME,"Transverse tubes",28,(circular(28)-circular(26.6))*6000,"CFRP")
    for long,n in ((25,48),(95,36)):
        add(FRAME,"Backbone clamp band "+str(long),n,(circular(75)-circular(70.1))*long,"Al")
    add(FRAME,"Crossover collar",84,(circular(35)-circular(28.1))*20,"Al")
    add(FRAME,"Crossover webs and clamp ears",84,20*16*8+2*15*12*8,"Al")
    add(FRAME,"Crossover clamp bolts",168,circular(4)*20+circular(6.68)*3.2,"Ti")
    add(FRAME,"Root and endpoint brackets",20,100*35*4,"Al")
    add(FRAME,"Root crosshead struts",8,(circular(26)-circular(23.6))*149,"Al")
    add(FRAME,"Fixed hinge diagonal webs",8,235*26*3,"Al")
    add(FRAME,"Hinge mount plate and hub shoe",8,6800*4,"Al")
    add(FRAME,"Root and fin mounting bolts",96,circular(4)*16+circular(6.68)*3.2,"Ti")
    add(FRAME,"Endpoint fin standoffs",16,(circular(17)-circular(14))*181,"Al")
    add(CLIPS,"Keyed tile collar and integral tab",624,(circular(35)-circular(28.1))*12+20*9*12,"Al")
    add(CLIPS,"Hollow spacer",624,(circular(9)-circular(4.3))*93.4,"Al")
    add(CLIPS,"Captive through-bolt and washer",624,circular(4)*107+circular(7)*3.2+(circular(11)-circular(4.3))*.8,"Ti")
    add(CLIPS,"All-metal locking nut",624,(.65*8**2-circular(4.1))*4,"steel")
    add(CLIPS,"Insulating area seal",624,(circular(11)-circular(4.3))*.25,"PI")
    prices={n:sum(v["mass_kg"] for v in line if v["family"]==n) for n in [FRAME,CLIPS]}
    for name,kg in prices.items():ROWS[name]=dict(name=name,subsystem="local compute host",count=2 if name==FRAME else 624,unit_mass_kg=kg/(2 if name==FRAME else 624),mass_kg=kg)
    return dict(parts=line,by_row_kg=prices,acceptance="Machining and fastening allowances are engineering assumptions.")
@lru_cache(None)
def clip(sign):
    g=Group(f"Panel mounting joint {sign:+d}")
    # Axis +Z along transverse tube. Rail locally at (0,0); tile back x=113.4.
    g.stock(CLIPS,"epoxy",tube(28.1,12,28),name="Panel collar bond")
    shell=tube(35,12,28.1)
    tab=move(box(14,26,12),(13,sign*9,0))
    raw=shell.fuse(tab).cut(tube(28.1,15)).cut(move(box(3,16,15),(-.4,-sign*19,0)))
    passhole=move(tube(4.4,38).rotate((0,0,0),(0,1,0),90),(11,sign*15,0))
    raw=raw.cut(passhole).clean()
    g.stock(CLIPS,"Al",raw,name=f"Keyed tile rail collar {sign:+d}")
    y=sign*15; z=0
    g.rod("Tile through spacer",CLIPS,"Al",(20,y,z),(113.15,y,z),9,(9-4.3)/2)
    g.stock(CLIPS,"PI",tube(11,.25,4.3),(113.275,y,0),(0,90,0),name="Tile isolation seal")
    g.stock(CLIPS,"Ti",tube(11,.8,4.3),(115,y,0),(0,90,0),name="Tile bearing washer")
    g.stock(CLIPS,"Ti",round_screw(4,109.4),(60.7,y,0),(0,90,0),name="Tile captive through-bolt")
    nut=cq.Workplane("XY").polygon(6,8).circle(2.05).extrude(4).translate((0,0,-2)).val()
    g.stock(CLIPS,"steel",nut,(8,y,0),(0,90,0),name="Tile self-locking nut")
    return g
@lru_cache(None)
def crossing(length):
    g=Group("Crossed tube clamp "+str(length))
    # Backbone axis +Y, transverse rail axis +Z. Separate bores have 1 mm nominal clearance.
    g.stock(FRAME,"epoxy",tube(70.1,length,70),(0,0,0),(90,0,0),name="Backbone saddle bond "+str(length))
    g.stock(FRAME,"epoxy",tube(28.1,20,28),(-50,0,0),name="Crossrail saddle bond")
    a=tube(75,length,70.1).rotate((0,0,0),(1,0,0),90)
    b=move(tube(35,20,28.1),(-50,0,0))
    web=move(box(20,16,8),(-34,0,0))
    body=a.fuse(b,web)
    for k in (-1,1):body=body.fuse(move(box(10,12,16),(-30,k*10,0)))
    body=body.cut(tube(70.1,length+2).rotate((0,0,0),(1,0,0),90)).cut(move(tube(28.1,25),(-50,0,0)))
    for k in (-1,1):
        hole=move(tube(4.4,28),(-32,k*10,0));body=body.cut(hole)
        g.stock(FRAME,"Ti",round_screw(4,20),(-32,k*10,0),name="Crossed member clamp screw")
    g.stock(FRAME,"Al",body.clean(),name="Orthogonal tube saddle "+str(length))
    return g
def add(g):
    budget=bill()
    for i in range(14):
        y=1000*i
        g.rod("Leaf transverse rail",FRAME,"CFRP",(XRAIL,y,-3000),(XRAIL,y,3000),D,WALL)
        for z in (-2940,0,2940):g.add(crossing(95 if i in (1,3,5,7,9,11) else 25),(XLONG,y,z))
    for i in range(13):
        for j in range(6):
            zc=(j-2.5)*1000
            for s in (-1,1):
                y=(i+(s==1))*1000
                for k in (-1,1):g.add(clip(-s),(XRAIL,y,zc+k*CLIP_Z))
    root_row="Leaf root hinge and service actuator"
    sd=121.6;hinge_depth=140
    for s in (-1,1):
        base_z=s*440;out_z=base_z+.473*hinge_depth+1.5
        # Fixed shoe contacts the base-bearing cup. Two gussets bolt to the hub side frame.
        zbase=base_z-.36*hinge_depth-.11*hinge_depth
        disks=tube(137,4,88)
        for q in range(4):
            u,v=54*math.cos(q*math.pi/2),54*math.sin(q*math.pi/2)
            disks=disks.cut(move(tube(4.4,8),(u,v,0)))
            g.stock(FRAME,"Ti",round_screw(4,12),(-100+u,ROOT_Y+v,zbase+2),name="Leaf fixed bearing shoe screw")
        g.stock(FRAME,"Al",disks,(-100,ROOT_Y,zbase-2),name="Fixed leaf bearing shoe")
        for k in (-1,1):
            x=-100+k*49
            g.rod("Fixed leaf root diagonal "+str(s),FRAME,"Al",(x,-300,s*435),(x,ROOT_Y,zbase-4),16,1.5)
            g.stock(FRAME,"Al",plate(63,39,4,holes=[(-22,0,4.4),(22,0,4.4)]),(x,-298,s*435),(90,0,0),name="Hub joint backing strap")
            for j in (-1,1):
                g.stock(FRAME,"Ti",round_screw(4,10),(x+j*22,-300,s*435),(90,0,0),name="Leaf hub flange through-bolt")
        # The original output flange sits on the rotating fork. Its two existing holes get M4 bolts.
        plate_out=plate(sd*.65,55,4,holes=[(k*sd*.21,0,4.5) for k in (-1,1)])
        g.stock(FRAME,"Al",plate_out,(-100,ROOT_Y,out_z+2),name="Moving leaf hinge adaptor")
        for k in (-1,1):
            g.stock(FRAME,"Ti",round_screw(4,12),(-100+k*sd*.21,ROOT_Y,out_z+2),name="Hinge adaptor through-bolt")
            g.rod("Leaf root arm "+str(k),FRAME,"Al",(-100+k*23,ROOT_Y+20,out_z+4),(XRAIL,0,out_z+40*k),26,1.2)
            g.stock(FRAME,"epoxy",tube(28.1,14,28),(XRAIL,0,out_z+40*k),name="Hinge cleat bond")
            g.stock(FRAME,"Al",tube(34,14,28.1),(XRAIL,0,out_z+40*k),name="Hinge root rail cleat")
    for s in (-1,1):
        for idx in (0,1):
            y=540+idx*1020
            for k in (-1,1):
                a=(XLONG,y+k*280,s*2940);b=(50,y+k*280,s*3070)
                g.rod("Endpoint fin stay",FRAME,"Al",a,b,17,1.5)
                g.stock(FRAME,"epoxy",tube(70.1,15,70),a,(90,0,0),name="Endpoint stay bond")
                g.stock(FRAME,"Al",tube(75,15,70.1),a,(90,0,0),name="Endpoint stay clamp")
                finplate=plate(65,35,4,holes=[(-22,0,4.4),(22,0,4.4)])
                g.stock(FRAME,"Al",finplate,(47.4,b[1],b[2]),(90,0,90),name="Endpoint fin mounting foot")
                for u in (-1,1):
                    g.stock(FRAME,"Ti",round_screw(4,10),(50,b[1]+22*u,b[2]),(0,90,0),name="Endpoint bracket through-bolt")
    return budget
