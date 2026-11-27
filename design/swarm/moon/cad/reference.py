"""R3 equipment definitions. Unspecified walls, fittings and arrangements are ILLUSTRATIVE concept detail, not sized by calcs."""
from math import pi,cos,sin
import numpy as np
from geometry import Asset
from detail import railbase,rack,tower,radiator,excavator,hauler,stillage,terminal,gantry,hopper,tunnel,glass_press,toolbed,service_rover
from source import ROWS,DEPOT,PARTS,dims,numbers,stated,WELL,PLATE,ZPLATE,GAP

def frame(name,size,color='iron',roof=False):
    w,d,h=size
    a=Asset(name);railbase(a,w,d,min(.16,h*.12))
    for x in (-1,1):
        for y in (-1,1):
            a.box((x*w*.476,y*d*.473,h*.50),(w*.034,d*.045,h*.94),'Portal upright','alloy')
    for y in (-1,1):a.box((0,y*d*.474,h*.967),(w,d*.050,h*.054),'Top stringer',color)
    for x in (-1,1):a.box((x*w*.474,0,h*.967),(w*.05,d,h*.054),'End crossmember',color)
    if roof:
        a.layer='cover'
        for j in range(5):a.box(((j-2)*w/5,0,h*.985),(w*.197,d,h*.03),'Removable roof cassette','white')
        for j in range(5):a.box(((j-2)*w/5,d*.479,h*.51),(w*.196,.048,h*.88),'Dust partition','ice')
        a.layer='fixed'
    return a

def cartridge(name,size):
    w,d,h=size;cw,cd,depth=WELL;ew,eh=PLATE
    floor=h*.265
    a=Asset(name)
    a.layer='frame';railbase(a,w,d,.053)
    for sx in (-1,1):
        for sy in (-1,1):
            a.box((sx*w*.45,sy*d*.44,h*.40),(.036,.038,h*.68),'Cold-frame column','iron')
    # The four hot faces bound the rectangular, fully immersed working volume.
    def walls(layer,inside,thick,z0,height,material):
        iw,id=inside
        for s in (-1,1):
            a.layer=layer if s==1 else layer+'_front'
            a.box((0,s*(id+thick)/2,z0+height/2),(iw+2*thick,thick,height),'Long wall',material)
            a.layer=layer
            a.box((s*(iw+thick)/2,0,z0+height/2),(thick,id,height),'End wall',material)
    walls('liner',(cw,cd),.023,floor,depth+.03,'oxide')
    a.layer='liner';a.box((0,0,floor-.014),(cw+.046,cd+.046,.028),'Insulating hearth','ceramic')
    walls('heater',(cw+.056,cd+.056),.032,floor-.030,depth+.080,'ceramic')
    a.layer='heater'
    for k in range(5):
        a.box((0,(cd+.120)/2+.004,floor+k*.053),(cw+.105,.010,.018),'Heater strip','copper',main=False)
    walls('jacket',(w-.085,d-.115),.014,floor-.063,depth+.13,'alloy')
    a.layer='jacket'
    for sx in (-1,1):a.path([(sx*w*.419,-d*.30,.20),(sx*w*.419,d*.42,.2),(sx*w*.419,d*.42,.45)],.019,'Water jacket manifold','teal')
    for start in (0,180):
        a.layer='liner' if not start else 'liner_front'
        a.tube((0,0,floor-.034),.409,.030,'Circular liner carrier','iron',inner=.345,arc=180,rot=(0,0,start))
    a.layer='electrodes'
    for sy,mat in [(-1,'iron'),(1,'copper')]:
        t=.003
        a.box((0,sy*(GAP+t)/2,floor+sum(ZPLATE)/2),(ew,t,eh),'Wetted electrode face',mat)
        a.box((sy*.073,sy*(GAP+t)/2,(floor+ZPLATE[1]+h*.99)/2),(.023,t,h*.99-floor-ZPLATE[1]),'Independent dry lead',mat)
        a.box((sy*.073,sy*.039,h*.957),(.022,.080,.014),'Terminal bend',mat)
        a.tube((sy*.073,sy*.075,h*.966),.040,.039,'Insulated terminal','ceramic',inner=.014)
    a.layer='spacers'
    for x in (-1,1):
        a.box((x*ew*.51,0,floor+ZPLATE[0]),(.010,.024,.023),'Edge spacer','ceramic')
    a.layer='hood'
    a.box((0,0,h*.866),(w*.86,d*.84,.029),'Baffled removable hood','iron')
    a.revolve((0,.055,h*.886),[(.060,0),(.090,0),(.092,.012),(.041,.047),(.029,.047),(.035,.025)],'Oxygen pickup','alloy')
    for x in (-1,1):
        for y in (-1,1):a.tube((x*w*.36,y*d*.35,h*.895),.024,.012,'Hood flange stud','copper',main=False)
    a.layer='frame'
    a.path([(-.08,-d*.32,floor+.025),(-.08,-d*.49,floor+.025),(-.08,-d*.49,.08)],.022,'Closed metal tap','oxide')
    a.box((-.08,-.16,.081),(.099,.109,.056),'Sample drawer','iron')
    return a

def pot(name,size,kind):
    w,d,h=size
    a=frame(name,(w,d,h))
    if kind=='carbon':dia,depth=stated(r'Ø([\d.]+) m × ([\d.]+) m working hearth')
    elif kind=='ffc':dia,depth=stated(r'Ø([\d.]+) m ceramic-lined salt vessel × ([\d.]+) m working depth')
    else:dia,depth=min(w,d)*.52,h*.33
    zb=h*.26;top=zb+depth
    # Insulation around closed hot zone; removable near halves for section views.
    outer=min(d*.85,dia+.39)
    for start in (0,180):
        a.layer='fixed' if not start else 'near'
        rot=(0,0,start)
        for r0,r1,mat in [(dia,dia+.071,'oxide'),(dia+.071,outer-.032,'ceramic'),(outer-.032,outer,'alloy')]:
            a.tube((0,0,(zb+top)/2),r1,depth,'Lined hot vessel',mat,inner=r0,arc=180,rot=rot)
        a.tube((0,0,top+.02),outer+.08,.045,'Bolted hot flange','iron',inner=dia,arc=180,rot=rot)
    a.layer='fixed'
    a.tube((0,0,zb-.028),outer,.055,'Hearth','oxide')
    a.tube((0,0,zb+.012),dia*.98,.023,'Process charge','bath')
    for sx in (-1,1):
        a.bar((sx*outer*.36,0,.14),(sx*outer*.36,0,zb),.091,'Vessel support','iron')
    if kind=='ffc':
        bw,bd,bh=stated(r'([\d.]+) × ([\d.]+) × ([\d.]+) m porous basket')
        for side in (-1,1):
            for j in range(7):
                a.bar(((j/6-.5)*bw,side*bd/2,zb+.15),((j/6-.5)*bw,side*bd/2,zb+.15+bh),.009,'Porous titanium basket','alloy')
            a.box((0,side*bd/2,zb+.15+bh),(bw,.019,.019),'Basket rim','iron')
        a.tube((-.14,0,top-.10),.050,depth*.62,'Graphite anode','dark')
    else:
        for j in (-1,1):
            a.tube((j*dia*.25,0,top+.045),dia*.20,depth*.60,'Carbon block' if kind=='al' else 'Lock riser','dark' if kind=='al' else 'ceramic')
    a.layer='fixed'
    for j in (-1,1):
        x=j*w*.31
        a.box((x,d*.35,h*.58),(.092,.12,h*.60),'Overhead lift guide','iron')
        a.tube((x,d*.35,h*.80),.105,h*.25,'Hood lift cylinder','alloy')
    if kind=='carbon':
        for seg in (0,180):
            a.layer='near' if seg else 'fixed'
            a.tube((0,0,top+h*.14),outer,h*.275,'Retort hot-wall shield','ceramic',inner=dia+.045,arc=180,rot=(0,0,seg))
            for j in range(4):
                a.tube((0,0,top+.032+j*h*.065),outer+.015,.027,'Radiant heater band','copper',inner=outer-.004,arc=180,rot=(0,0,seg))
        for side in (-1,1):
            a.layer='fixed';a.path([(side*w*.36,0,zb+.035),(side*w*.40,0,zb+.035),(side*w*.40,0,h*.72)],.048,'Retort instrument conduit','teal')
    if kind=='al':
        a.layer='fixed'
        for sign in (-1,1):
            a.box((sign*.28,.09,h*.68),(.13,.18,h*.39),'Anode stem','copper')
            a.box((sign*.28,.15,h*.49),(.24,.33,.24),'Graphite anode shoe','dark')
            a.box((.0,.15+sign*.075,h*.86),(w*.64,.075,.087),'Insulated feed bar','copper')
    a.layer='lid'
    if kind=='carbon':
        a.tube((0,.04,h*.77),dia*.46,h*.20,'Feed lock neck','alloy')
        a.tube((0,.04,h*.87),dia*.73,.072,'Feed lock seal','iron')
    a.revolve((0,0,top+.047),[(0,0),(outer*.52,0),(outer*.52,.040),(outer*.22,.15),(0,.15)],'Sealed removable thermal hood','alloy')
    a.layer='fixed'
    a.path([(0,outer*.44,zb+.03),(0,d*.39,zb+.03),(w*.32,d*.39,zb+.03),(w*.32,d*.39,.22)],.050,'Closed discharge','teal')
    return a

def bell(name,size):
    w,d,h=size;a=Asset(name);railbase(a,w,d,.14)
    bore,clear=stated(r'Ø([\d.]+) m × ([\d.]+) m clear zone')
    r=w*.46;z=h*.20
    for s in (0,180):
        a.layer='shell' if not s else 'near'
        a.revolve((0,0,z),[(r-.045,0),(r,0),(r,clear),(r*.93,clear+.17),(r*.69,clear+.30),(.10,clear+.37),(.10,clear+.31),(r*.67,clear+.24),(r-.045,clear)],'Cooled bell','alloy',(0,0,s),180)
        for j in range(4):
            a.tube((0,0,z+.18+j*clear*.20),r*2+.03,.032,'Cooling band','iron',inner=r*2-.005,arc=180,rot=(0,0,s),main=False)
    a.layer='fixed'
    for i in range(12):
        t=i*pi/6
        a.tube((r*cos(t),r*sin(t),z+.053),.034,.030,'Base flange stud','copper',main=False)
    a.tube((0,0,z),r*2+.06,.095,'Base seal flange','iron')
    for i in (-1,0,1):
        for sy in (-1,1):
            a.tube((i*bore*.30,sy*.094,z+.52),.049,.99,'Released silicon rod','ice')
            a.tube((i*bore*.30,sy*.094,z+.060),.095,.080,'Cooled feedthrough','copper')
        a.bar((i*bore*.30,-.094,z+1.01),(i*bore*.30,.094,z+1.01),.039,'Silicon bridge','ice')
    return a

def receiver(name,diam,bore):
    a=Asset(name);r=diam/2;ri=bore/2;cz=r+.23
    for offset in (0,180):
        a.layer='fixed' if not offset else 'near'
        # Revolved true wall, north/south meridional sector.
        profile=[(R*cos(t),R*sin(t)) for R,rr in [(r,range(-90,91,5)),(ri,range(90,-91,-5))] for t in np.radians(list(rr))]
        profile=[(0 if abs(x)<1e-8 else x,z) for x,z in profile]
        a.revolve((0,0,cz),profile,'Oxygen-clean pressure shell','white',(0,0,offset),180)
    a.layer='fixed'
    a.tube((0,0,.12),diam*.59,.24,'Cradle skirt','iron',inner=diam*.53)
    for sy in (-1,1):
        a.tube((0,sy*.06,cz+r+.035),.088,.097,'Isolation body','teal')
    return a

def pump(name,size):
    w,d,h=size;a=frame(name,size)
    for sy in (-1,1):
        y=sy*d*.23
        a.tube((-.20*w,y,h*.33),d*.30,w*.43,'Sealed pump motor','teal',rot=(0,90,0))
        a.tube((.07*w,y,h*.33),d*.36,w*.14,'Pump volute','alloy',rot=(0,90,0))
        for j in range(7):
            a.tube(((-.39+j*.055)*w,y,h*.33),d*.33,.026,'Motor fin','iron',rot=(0,90,0),main=False)
        a.path([(.07*w,y,h*.42),(.07*w,y,h*.62),(.31*w,y,h*.62)],.065,'Pump discharge','teal')
    a.tube((.34*w,0,h*.56),d*.32,h*.61,'Drainback receiver','alloy')
    for j in range(8):
        a.box((-.19*w,(j-3.5)*d*.058,h*.73),(w*.38,.030,h*.18),'Plate exchanger','copper',main=False)
    return a

def chemical(name,size,n=2):
    w,d,h=size;a=frame(name,size)
    for i in range(n):
        x=(i-(n-1)/2)*w/n*.80
        diam=min(d*.56,w*.66/n)
        for zz,dd,hh,mat in [(.45,diam,.46,'alloy'),(.70,diam*1.07,.045,'iron'),(.76,diam*.49,.095,'ceramic')]:
            a.tube((x,0,h*zz),dd,h*hh,'Process vessel and flange',mat)
        a.path([(x,0,h*.78),(x,d*.29,h*.78),(x,d*.29,h*.22)],diam*.09,'Contained return','teal')
        for j in (-1,1):
            a.bar((x+j*diam*.26,0,h*.14),(x+j*diam*.26,0,h*.23),.062,'Tank shoe','iron')
    return a

def open_bench(name,size):
    w,d,h=size;a=frame(name,size)
    a.box((0,0,h*.53),(w*.92,d*.89,.081),'Weighing and transfer table','ice')
    for j in range(9):
        a.tube(((j/8-.5)*w*.79,0,h*.58),.084,d*.71,'Handling roller','alloy',rot=(90,0,0),main=False)
    a.box((w*.32,d*.34,h*.72),(w*.12,d*.18,h*.26),'Inspection optics','teal')
    a.box((-w*.09,-d*.45,h*.48),(w*.20,.03,.11),'Lot status readout','dark')
    return a

def silk(name,size):
    a=frame(name,size);w,d,h=size
    for s in (-1,1):
        a.tube((s*w*.24,.03,h*.52),.35,h*.89,'Packed separation column','alloy')
        for i in range(8):a.tube((s*w*.24,.03,h*(.16+i*.10)),.39,.044,'Column ring','iron',main=False)
        a.path([(s*w*.24,.03,h*.95),(s*w*.24,d*.32,h*.95),(s*w*.24,d*.32,h*.25)],.09,'Condenser return','teal')
    return a

def fit(a,name,size):
    """Scale a reused equipment template to its new allocated outer envelope."""
    a.name=name;a.fit_size=size
    return a

def skin(name,size):
    a=Asset(name);w,d,h=size
    a.box((0,0,h/2),size,'Ceramic civil casting','basalt')
    return a

def tube_set(name,length,diam):
    a=Asset(name)
    for y,c in [(-.12,'copper'),(.12,'teal')]:
        a.bar((-length/2,y,.12),(length/2,y,.12),diam,'Insulated header',c)
        for x in [-length/2+.1,length/2-.1]:
            a.tube((x,y,.12),diam*1.35,.08,'Branch flange','alloy',rot=(0,90,0))
    return a

def film_chamber(name,size):
    w,d,h=size;a=frame(name,size)
    a.layer='fixed'
    a.box((0,0,h*.53),(w*.64,d*.66,.066),'Temperature-controlled platen','copper')
    a.box((0,0,h*.53+.041),(min(1,w*.60),min(1,d*.62),.012),'Coupon carrier','cell')
    for seg in (-1,0,1):
        a.tube((seg*w*.22,0,h*.76),d*.15,h*.19,'Source and mask head','ceramic')
    a.layer='cover'
    for side in (-1,1):
        a.box((side*w*.43,0,h*.58),(.065,d*.79,h*.67),'Chamber transfer gate','white')
        a.box((0,side*d*.41,h*.58),(w*.86,.060,h*.67),'Vacuum chamber wall','alloy')
    return a

def drum_reel(name,size):
    D,length=size[:2];a=Asset(name)
    for x in (-1,1):a.tube((x*length*.49,0,D*.51),D,.034,'Cable reel flange','alloy',rot=(0,90,0))
    a.tube((0,0,D*.51),D*.85,length,'Coiled feeder jacket','dark',rot=(0,90,0))
    return a

def pilot_furnace(name,size):
    w,d,h=size[:3];a=frame(name,(w,d,h))
    bore=size[-1]
    for side in (-1,1):
        x=side*w*.24
        a.tube((x,0,h*.53),bore*2.7,h*.46,'Removable lined test pot','ceramic',inner=bore)
        for s,mat in [(-1,'iron'),(1,'copper')]:
            a.box((x,s*(GAP+.002)/2,h*.72),(.1,.002,.080),'Independent pilot electrode',mat)
            a.bar((x+s*.034,s*.006,h*.75),(x+s*.034,s*.006,h*.94),.012,'Dry lead','alloy')
        a.tube((x,0,h*.78),bore*2.8,.027,'Hood flange','iron',inner=bore*.77)
    return a

def catalog():
    # Short STEP and GLB product identifiers; source row names remain in the BOM.
    names='Digger;Hauler;Sorter;Silo;Cartridge;Rectifier;Metal tap;Retort;Gas recycle;FFC pot;Salt wash;Leach filter;Roaster;Al pot;Si feed;Si columns;Si bell;Melter;Deposition chamber;Fab line;Clean hall;Machine cell;Proof lab;Gas plant;Oxygen sphere;Tracker wing;Tracker mast;Feeder station;Battery;Dark bus;Warm radiator;Cold radiator;Loop pump;Thermal branch;Service rover;Gantry;Apron tile;Pad beacon;Service hall;Footing;Bay paver;Packing bench;Stillage;Comms;Reagent locker;Tools locker;Trunk end;Converter'.split(';')
    assert len(names)==len(ROWS)
    assets={};bindings={}
    for i,(key,row) in enumerate(zip(names,ROWS,strict=True)):
        s=numbers(row['size_m']);sz=s[:3]
        if i in (0,1,34,35):a=fit([excavator,hauler,service_rover,gantry][(0,1,34,35).index(i)](),key,(sz[0],sz[2],sz[1]) if i==35 else sz)
        elif i==2:a=fit(hopper(),key,sz)
        elif i==3:
            dm,hh=s[:2];a=frame(key,(dm,dm,hh))
            a.tube((0,0,hh*.64),dm*.88,hh*.63,'Weighed ore silo','alloy')
            a.tube((0,0,hh*.26),dm*.16,hh*.22,'Discharge cone','iron',top=dm*.88)
            a.tube((0,0,hh*.97),dm*.92,.060,'Sealed head','white')
        elif i==4:a=cartridge(key,sz)
        elif i in (7,9,13):a=pot(key,sz,{7:'carbon',9:'ffc',13:'al'}[i])
        elif i==15:a=silk(key,sz)
        elif i==16:a=bell(key,(s[0],s[0],s[1]))
        elif i==17:a=fit(tunnel(),key,sz)
        elif i==18:a=film_chamber(key,sz)
        elif i in (20,38):a=frame(key,sz,roof=True)
        elif i in (6,19,21,22,41):a=open_bench(key,sz)
        elif i in (8,10,11,12,14,23):a=chemical(key,sz)
        elif i==24:a=receiver(key,s[1],s[0])
        elif i in (25,26):
            a=tower()
            def wing(item):return item.name in ('Cell laminate','Cell column seam','Row trace','Blanket batten','Bearing head')
            a.items=[it for it in a.items if wing(it)==(i==25)]
        elif i in (30,31):a=radiator()
        elif i==32:a=pump(key,sz)
        elif i==33:a=tube_set(key,s[0],s[1])
        elif i in (36,39,40):a=skin(key,sz)
        elif i==42:a=stillage(sz)
        else:
            if i==46:sz=(*s[-2:],1.0)
            a=rack(key,None,'white',sz)
            if i==43:a.bar((0,0,sz[2]),(0,0,s[-1]),.07,'Mesh antenna','iron')
        a.name=key;assets[key]=a;bindings[key]=row
    return names,assets,bindings

def pilot_catalog():
    import detail as old
    parts=list(PARTS);assets={};bindings={}
    def add(key,a,indices):
        a.name=key;assets[key]=a;bindings[key]=[parts[i] for i in indices]
    def sz(i):return dims(parts[i])[:3]
    add('P tracker',tower(),range(5))
    add('P battery',rack('P battery',parts[6],'ice'),[5,6])
    add('P digger',excavator(),range(10,14))
    add('P hauler',hauler(),range(14,17))
    add('P stillage',stillage(),[30])
    add('P relay',terminal(),[28])
    add('P rover',service_rover(),[32])
    add('P gantry',gantry(),[35])
    add('P screen',hopper(),[37])
    add('P kiln',glass_press(),[38])
    add('P anneal',tunnel(),[39])
    add('P repair',toolbed(),[43])
    add('P oxygen',receiver('P oxygen',dims(parts[21])[2],dims(parts[21])[1]),[21])
    for i in (23,24):
        add('P '+('warm' if i==23 else 'cold'),radiator(),[i,25,26])
    for i,key in [(7,'feeder reel'),(9,'fiber reel')]:add('P '+key,drum_reel(key,dims(parts[i])),[i])
    for i,key in [(18,'liner'),(19,'die'),(20,'plinth'),(22,'ballast'),(27,'paver'),(31,'shoe')]:
        add('P '+key,skin(key,sz(i)),[i])
    for i,key in [(8,'converter'),(29,'node'),(33,'assay kit'),(36,'starter'),(41,'PSU'),(45,'drawer'),(50,'spare cartridge'),(51,'locker')]:
        add('P '+key,rack(key,parts[i],size=sz(i)),[i])
    for i,key,fun in [(40,'test furnace',pilot_furnace),(42,'gas skid',chemical),(44,'coupon bench',film_chamber),(46,'loop',pump),(48,'canopy',lambda n,s:frame(n,s,roof=True)),(49,'scale',open_bench)]:
        add('P '+key,fun(key,dims(parts[i]) if i==40 else sz(i)),[i])
    for i,key in [(17,'feed screw'),(47,'tube branch')]:add('P '+key,tube_set(key,*dims(parts[i])[:2]),[i])
    a=Asset('P ramp');w,d,h=sz(34)
    a.box((0,0,h/2),(w,d,h),'Foldout ramp','alloy')
    for j in range(18):a.box(((j/17-.5)*w,0,h+.005),(.035,d,.01),'Traction rib','iron',main=False)
    a.tube((-w*.46,0,h+.11),.23,d*.22,'Powered capstan','teal',rot=(90,0,0))
    add('P ramp',a,[34])
    return assets,bindings

def depot_catalog():
    names=['D rack','D arm','D assay','D docking truss','D PV','D radiator','D service']
    out={}
    for i,(n,r) in enumerate(zip(names,DEPOT,strict=True)):
        s=numbers(r['size_m'])
        if i==0:
            w,d,h=s[:3];a=frame(n,(w,d,h))
            for sign in (-1,1):
                a.bar((-w*.46,sign*d*.47,.18),(w*.46,sign*d*.47,h*.91),.059,'Rack side diagonal','alloy')
                a.box((0,sign*d*.32,.32),(w*.83,.12,.13),'Fabric stowage bolster','cloth')
            for x in (-w*.35,w*.35):
                a.box((x,0,.32),(.10,d*.90,.14),'Restraint strap saddle','foil')
                a.box((x,-d*.42,.48),(.12,.12,.17),'Restraint latch','teal')
        elif i==1:
            a=Asset(n);a.tube((0,0,.13),s[1],.26,'Arm turntable','iron')
            a.bar((0,0,.24),(.85,0,1.02),.13,'Shoulder','alloy')
            a.bar((.85,0,1.02),(1.64,0,.69),.10,'Forearm','orange')
            a.box((1.71,0,.68),(.22,.20,.16),'Handling end effector','iron')
        elif i==3:
            w,d,h=s[:3];a=frame(n,(w,d,h))
            for sign in (-1,1):
                for k in range(4):
                    x=w*(-.48+k*.24)
                    a.bar((x,sign*d*.47,.18+h*.71*(k%2)),(x+w*.24,sign*d*.47,.18+h*.71*(1-k%2)),.092,'Berth side truss','alloy')
            a.tube((0,-d*.49,h*.6),1.45,.11,'Ordinary berth collar','iron',inner=1.29,rot=(90,0,0))
            for sign in (-1,1):
                a.bar((sign*w*.46,-d*.48,.17),(sign*.51,-d*.49,h*.44),.09,'Collar bracket','alloy')
                a.bar((sign*w*.46,-d*.48,h*.94),(sign*.51,-d*.49,h*.75),.09,'Upper collar brace','alloy')
        elif i==4:
            a=Asset(n);a.box((0,0,.12),(s[0],s[1],.05),'PV wing','cell')
            for j in range(9):a.box(((j/8-.5)*s[0],0,.149),(.018,s[1],.008),'Cell trace','ice',main=False)
            a.box((0,0,-.53),s[-3:],'Power cabinet','white')
        elif i==5:
            a=Asset(n);a.box((0,0,s[2]/2),s[:3],'Thermal panel','white')
        else:a=rack(n,None,'ice',s[:3])
        out[n]=a
    return out
