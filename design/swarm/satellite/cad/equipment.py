"""Machined shells, bearings, shutters, gears, windings and electronics packaging.

Dimensions below are preliminary design assumptions. A supplier mass allocation pays the
unmodelled ICs, motor windings and insulation after accounting for the as-drawn stock.
"""
from geometry import *
from functools import lru_cache

@lru_cache(None)
def gear(teeth,module,thick,bore):
    # Involute tooth flanks at a 20 degree pressure angle.
    rp=module*teeth/2;rb=rp*math.cos(math.radians(20));ra=rp+module;rf=rp-1.25*module
    def inv(rad):
        t=math.sqrt(max(0.,(rad/rb)**2-1));return t-math.atan(t)
    flank=math.pi/(2*teeth)+inv(rp);pts=[]
    for k in range(teeth):
        c=2*math.pi*k/teeth
        flank_r=sorted(set([rf,max(rb,rf),(ra+max(rb,rf))/2,ra]))
        for sign,rr in [(-1,flank_r),(1,flank_r[::-1])]:
            for r in rr:
                a=c+sign*(flank-inv(r));pts.append((r*math.cos(a),r*math.sin(a)))
    return cq.Workplane("XY").polyline(pts).close().circle(bore/2).extrude(thick).translate((0,0,-thick/2)).val()
@lru_cache(None)
def hollow_box(x,y,z,w):
    skin=box(x,y,z).cut(move(box(x-2*w,y-2*w,z),(0,0,w))).clean()
    return skin
@lru_cache(None)
def round_screw(d,h):
    shank=tube(d,h)
    cap=tube(d*1.67,d*.8).cut(move(cq.Workplane("XY").polygon(6,d*.98).extrude(d*.6).val(),(0,0,-.1*d)))
    return shank.fuse(move(cap,(0,0,h/2+d*.4))).clean()
def v(f):
    return tuple(float(a) for a in f)
def populate(row,label,body,fraction,finish):
    bp=body.BoundingBox()
    return make(row,label,*v(round(a,5) for a in (bp.xlen,bp.ylen,bp.zlen)),fraction,finish)
@lru_cache(None)
def make(row,label,x,y,z,fraction,finish):
    g=Group(label+" unit"); prefix=label+" / "
    def part(n,mat,body,p=(0,0,0),rot=(0,0,0),style=""):
        g.stock(row,mat,body,p,rot,name=prefix+n,finish=style)
    def fast(n,d,h,p,rot=(0,0,0)):part(n,"Ti",round_screw(d,h),p,rot)
    def four(d,h,px,py,z0):
        for sx in (-1,1):
            for sy in (-1,1):fast("captive socket screw",d,h,(sx*px,sy*py,z0))
    # A residual is placed on a true working component, separate from structural geometry.
    resid=None
    if row=="Wheel motor and rotor":
        part("vented backplate","Al",tube(176,3,22),(0,0,-38))
        part("containment band","Al",tube(180,76,176),(0,0,0))
        part("balance rim","steel",tube(154,19,140),(0,0,6))
        part("spoked rotor","Al",plate(106,106,3,holes=[(dx,dy,3.3) for dx,dy in ((12,0),(-12,0),(0,12),(0,-12))]+[(0,0,14),(-32,-32,30),(32,32,30),(-32,32,30),(32,-32,30)]),(0,0,6))
        shaft=tube(10,60).cut(move(box(2,4,28),(0,5.3,-1)))
        part("keyed shaft","steel",shaft,(0,0,-2))
        hub=tube(14,28,10.04).cut(move(box(2.05,3,30),(0,5.15,0)))
        part("shaft hub","Al",hub,(0,0,-3))
        part("shaft parallel key","steel",box(2,2.4,25),(0,4.95,-3))
        flange=plate(35,35,4,holes=[(0,0,10.05)]+[(dx,dy,3.3) for dx,dy in ((12,0),(-12,0),(0,12),(0,-12))])
        part("wheel hub flange","Al",flange,(0,0,2.5))
        for dx,dy in ((12,0),(-12,0),(0,12),(0,-12)):fast("rotor web bolt",3,8,(dx,dy,5))
        part("armature carrier web","Al",tube(46,3,10.04),(0,0,-17))
        for sign in (-1,1):part("bearing race","steel",tube(22,7,10),(0,0,sign*24))
        part("stator wound ring","Cu",tube(69,12,62),(0,0,-15))
        for k in range(6):
            ang=k*60;rad=math.radians(ang)
            part("radial spoke","Al",box(38,6,3),(math.cos(rad)*55,math.sin(rad)*55,6),(0,0,ang))
            fast("mount screw",3,8,(82*math.cos(rad),82*math.sin(rad),-38))
        resid=("motor laminations",tube(58,15,44),(0,0,-15),"dark")
    elif row in ("Crosslink transceiver with shutter","Star tracker and baffle"):
        optical=row.startswith("Crosslink");dia=147 if optical else x;length=z
        od=dia;ap=140 if optical else 78
        part("light trap barrel","Al",tube(od,length,od-2.6),style="dark")
        for k in range(4):
            clear=ap-(3-k)*2
            part("baffle diaphragm "+str(k),"Al",tube(od-2.6,1.2,clear),(0,0,length*(.15+.085*k)),style="dark")
        part("objective doublet","glass",tube(ap,5),(0,0,length*.10),style="optic")
        part("objective lock ring","Al",tube(od-2.6,3,ap-1),(0,0,length*.10+4))
        part("rear group","glass",tube(ap*.56,4),(0,0,-length*.12),style="optic")
        part("focal-plane carrier","Al",plate(.55*od,.55*od,2,windows=[(0,0,.22*od,.22*od)]),(0,0,-length*.26))
        part("harness connector","PI",tube(.16*od,11,.12*od),(0,-.42*od,-length*.40),(90,0,0),style="wire")
        for s in (-1,1):
            part("rail mount flange","Al",plate(od*.62,od*.23,3,holes=[(-.23*od,0,4.5),(.23*od,0,4.5)]),(0,s*.40*od,-length*.43))
            for sx in (-1,1):fast("rail bolt",4,8,(sx*.23*od,s*.4*od,-length*.43))
        if optical:
            part("parked aperture shutter","Al",tube(142,1.4),(0,-149,length*.48),style="foil")
            # Sliding rotary cover swings 180 degrees about +Z from its parked position.
            sh_y=-74.5;sh_z=length*.48
            part("slotted shutter arm","Al",plate(16,83,2.6,holes=[(0,33,4.2),(0,-32,3.3)]),(0,-110,sh_z+2.0),style="foil")
            part("shutter output shaft","Ti",tube(4,21),(0,sh_y,sh_z-5))
            part("shutter spindle bearings","steel",tube(8,7,4.05),(0,sh_y,sh_z-8))
            part("shutter wheel","Al",gear(40,.7,3,4.05),(0,sh_y,sh_z-2.5))
            pitch=(40+12)*.7/2
            part("servo pinion","steel",gear(12,.7,3,2.1),(pitch,sh_y,sh_z-2.5))
            part("gearmotor spindle","steel",tube(2,16),(pitch,sh_y,sh_z-9))
            part("gearmotor can","Al",tube(16,26,13),(pitch,sh_y,sh_z-26))
            part("gearmotor field winding","Cu",tube(12,15,9),(pitch,sh_y,sh_z-26))
            part("stator bridge","Al",plate(52,14,3,holes=[(-9.1,0,8.1),(9.1,0,2.4)]),(pitch/2,sh_y,sh_z-12))
            for sx in (-1,1):
                part("bridge foot","Al",box(5,15,9),(sx*20+pitch/2,-68,sh_z-17))
                fast("shutter foot bolt",3,8,(sx*20+pitch/2,-66,sh_z-12))
            part("servo flex tail","PI",box(8,27,.18),(pitch,sh_y+10,sh_z-39),style="wire")
            part("fine steering mirror","glass",tube(30,2),(0,0,-length*.17),(0,18,0),style="mirror")
        resid=("sensor and readout",box(.28*od,.23*od,8),(0,0,-length*.34),"pcb")
    elif row=="Spring takeup and load cell":
        part("channel body","Al",hollow_box(120,70,34,2),(0,0,-10))
        for sy in (-1,1):part("guide rail","steel",tube(4,98),(0,sy*21,1),(0,90,0))
        part("winding drum","Al",tube(37,22,9),(-27,0,11),(90,0,0))
        part("ratchet","steel",gear(18,1.8,3,7),(-27,-15,11),(90,0,0))
        part("slide carriage","Al",plate(27,45,4,holes=[(-8,0,5),(8,0,5)]),(29,0,7))
        part("load flexure","Ti",plate(26,18,2,windows=[(0,0,17,8)]),(41,0,12))
        for sy in (-1,1):fast("guide lock",3,9,(38,sy*22,2))
        resid=("spring return reel",tube(28,13,8),(-27,0,11),"dark")
    elif row=="Cant motor encoder and fail-feather spring":
        part("motor mounting flange","Al",tube(125,4,45),(0,0,-56))
        part("motor stator can","Al",tube(94,100,89))
        part("stator winding","Cu",tube(87,45,82),(0,0,-6))
        part("brake reaction body","Al",tube(85,8,48),(0,0,37))
        part("normally engaged friction disc","steel",tube(64,3,12),(0,0,35))
        part("keyed output shaft","steel",tube(12,60),(0,0,43))
        part("wave spring washer","steel",tube(65,.8,54),(0,0,39))
        for k in range(4):
            ang=k*math.pi/2;fast("body tie bolt",4,14,(43*math.cos(ang),43*math.sin(ang),39))
        resid=("permanent magnet armature",tube(81,56,13),(0,0,-5),"engine")
    elif row=="Heater shutter and feed drive":
        part("evaporator body","Ti",tube(65,70,54),(-27,0,0),(0,90,0))
        part("heater winding sleeve","Cu",tube(71,39,65),(-25,0,0),(0,90,0))
        part("end-face chip scraper","steel",plate(128,18,2,holes=[(0,0,9)]),(54,0,0),(0,90,0))
        part("cool metering shaft","Ti",tube(9,48),(31,0,0),(0,90,0))
        part("vapour-side thermal break","ceramic",tube(21,18,13),(11,0,0),(0,90,0))
        part("rotary scraper gear","steel",gear(28,.8,3,9.05),(20,0,0),(0,90,0))
        part("drive reduction pinion","steel",gear(12,.8,3,3.1),(20,16,0),(0,90,0))
        part("drive motor rotor shaft","steel",tube(3,41),(0,16,0),(0,90,0))
        part("slide gate","Ti",plate(43,33,3,holes=[(0,0,P["mg_feed"]["throat_id_mm"])]),(-57,0,0),(0,90,0))
        part("slide guide","Al",hollow_box(16,54,40,2),(-56,0,0))
        part("lead screw spindle","steel",tube(4,50),(-56,30,0),(90,0,0))
        part("meter gear","steel",gear(18,.8,3,4),(-56,50,0),(90,0,0))
        part("metering motor can","Al",tube(24,28,21),(-40,43,0),(90,0,0))
        resid=("heated evaporator insert",tube(48,36,42),(-18,0,0),"engine")
    elif row in ("Vane root azimuth and elevation set","Leaf root hinge and service actuator","Cant motor encoder and fail-feather spring","Pod balancing gimbal"):
        scale=min(x,y,z);d=min(x,y)*.64; axis_z=-z*.23
        cup=tube(d,scale*.22,d*.79)
        if row=="Leaf root hinge and service actuator":
            for k in range(4):cup=cup.cut(move(tube(4.4,scale*.22+2),(54*math.cos(k*math.pi/2),54*math.sin(k*math.pi/2),0)))
        part("base bearing cup","Al",cup,(0,0,-z*.36))
        part("azimuth slew ring","steel",tube(d*.79,scale*.11,d*.71),(0,0,-z*.36))
        part("rotary base","Al",tube(d*.96,3,d*.58),(0,0,axis_z))
        for side in (-1,1):
            p=(side*d*.40,0,0);lug=plate(z*.69,y*.37,3.2,holes=[(z*.22,0,scale*.12)])
            part("yoke cheek","Al",lug,(p[0],0,-z*.04),(0,-90,0))
            part("trunnion bearing","steel",tube(scale*.17,7,scale*.10),(p[0],0,z*.18),(0,90,0))
        part("elevation shaft","steel",tube(scale*.095,d*.91),(0,0,z*.18),(0,90,0))
        part("elevation sector","Al",gear(32,scale*.008,4,scale*.10),(d*.46,0,z*.18),(0,90,0))
        part("drive pinion","steel",gear(12,scale*.008,4,scale*.033),(d*.46,scale*.176,z*.18),(0,90,0))
        gd=scale*.008
        gy=22*gd # half the sum of pitch circles for 32:12 gear set
        part("elevation motor shaft","steel",tube(scale*.031,d*.26),(d*.36,gy,z*.18),(0,90,0))
        part("elevation pilot bearing","steel",tube(scale*.095,3,scale*.032),(d*.438,gy,z*.18),(0,90,0))
        part("elevation motor housing","Al",tube(scale*.18,d*.18,scale*.15),(d*.28,gy,z*.18),(0,90,0))
        part("elevation field coil","Cu",tube(scale*.145,d*.12,scale*.11),(d*.28,gy,z*.18),(0,90,0))
        part("elevation armature","steel",tube(scale*.105,d*.14,scale*.031),(d*.28,gy,z*.18),(0,90,0))
        # Two ears connect the rotor crosspin to the driven member of the upper joint.
        for k in (-1,1):
            arm=plate(z*.37,y*.10,3.2,holes=[(-z*.13,0,scale*.10)])
            part("driven inclinable fork","Al",arm,(k*d*.25,0,z*.31),(0,-90,0))
        part("upper output flange","Al",plate(d*.65,y*.29,3,holes=[(k*d*.21,0,4.5) for k in (-1,1)]),(0,0,z*.473))
        part("azimuth rotor hub","Al",tube(d*.69,scale*.11,d*.42),(0,0,axis_z),style="equipment")
        for k in (-1,1):
            fast("rotor to yoke screw",3,10,(k*d*.30,0,axis_z+1))
        part("encoder scale","Al",tube(d*.75,1,d*.65),(0,0,axis_z+3),style="foil")
        for k in range(6):
            a=k*math.pi/3;fast("base screw",3,8,(d*.44*math.cos(a),d*.44*math.sin(a),axis_z))
        resid=("brushless motor rotor",tube(scale*.34,scale*.40,scale*.14),(0,0,-z*.20),"engine")
    elif row=="Battery modules":
        part("pressure vent tray","Al",hollow_box(x,y,z,1.2));part("busbar separator","PI",plate(x-7,y-7,1,holes=[(-x*.37,0,6),(x*.37,0,6)]),(0,0,z*.31))
        for i in range(8):
            for j in (-1,1):
                part("cell pole link","Cu",box(18,4,1.2),((i-3.5)*22,j*32,z*.36))
        four(3,7,x*.45,y*.42,z*.46)
        # One pouch per volume. Purchased electrochemistry and BMS feed the remaining mass.
        packets=compound([move(box(19,48,z*.74),((i-3.5)*22,j*32,0)) for i in range(8) for j in (-1,1)])
        resid=("sixteen isolated prismatic cells and BMS",packets,(0,0,-4),"equipment")
    elif row=="Cassette edge jumper plug":
        part("keyed backshell","Al",hollow_box(x,y,z,.8),style="equipment")
        part("slotted leaf latch","steel",plate(25,5,.55,windows=[(0,0,15,2)]),(0,-y*.36,z*.50))
        for k in (-1,1):
            part("power pin","Cu",tube(2.5,23),(6,k*6,.9),(0,90,0))
            part("feedthrough barrel","ceramic",tube(5,13,2.6),(8,k*6,.9),(0,90,0))
        resid=("polarised insulating insert",plate(y-3,z-2,6,holes=[(-6,.9,5),(6,.9,5)]),(0,0,0),"wire")
    elif row=="Sun head":
        part("sensor body","Al",hollow_box(x,y,z,1.1))
        part("aperture mask","Al",plate(x-2.2,y-2.2,1,windows=[(0,0,x*.31,y*.31)]),(0,0,z*.39),style="dark")
        resid=("quadrant photodiode",box(10,8,2),(0,0,0),"optic")
    elif row=="Mg propulsion head":
        part("magnetic yoke","steel",tube(180,24,168),(0,0,35),style="engine")
        part("outer channel liner","ceramic",tube(152,47,144),(0,0,55))
        part("inner channel liner","ceramic",tube(100,47,92),(0,0,55))
        part("winding pack","Cu",tube(87,36,70),(0,0,30))
        part("anode distributor","Cu",tube(144,3,100),(0,0,31))
        for k in range(8):
            a=k*math.pi/4;part("flux return leg","steel",box(9,12,90),(77*math.cos(a),77*math.sin(a),-12),(0,0,k*45))
        part("feed throat","Ti",tube(18,42,13),(0,0,-65))
        resid=("pole piece and evaporator",tube(81,57,28),(0,0,-29),"engine")
    else:
        # Electronics boxes are vented, bolted cold-wall enclosures carrying PCB slabs on spacers.
        # Put the cold interface on the smallest axis face for the distributed endpoint installation.
        if label=="Distributed converter quadrant":x,y,z=z,y,x;orient=(0,90,0)
        else:orient=None
        w=min(1.5,min(x,y,z)*.075)
        part("open cold-wall chassis","Al",hollow_box(x,y,z,w),style="equipment")
        cut=(x*.27,y*.26);holes=[(sx*x*.39,sy*y*.35,min(3.2,x*.072)) for sx in (-1,1) for sy in (-1,1)]
        part("vented screwed lid","Al",plate(x,y,w,windows=[(-x*.22,0,*cut),(x*.22,0,*cut)],holes=holes),(0,0,z/2+w/2))
        part("card edge connector","PI",box(x*.57,y*.08,z*.17),(0,-y*.38,-z*.2),style="wire")
        for k in range(2):
            part("card guide","Al",box(x*.86,w*2,w*2),(0,(-1 if not k else 1)*y*.36,-z*.12))
        diam=min(3.,x*.064)
        for bx,by,_ in holes:fast("captive lid screw",diam,min(7,z*.44),(bx,by,z/2-min(7,z*.44)/2))
        # Insulated feedthrough with separate pins, recessed flange and keyed shell.
        for k in (-1,1):
            part("ceramic feedthrough","ceramic",tube(diam*2.6,5,diam),(x*.40,k*y*.20,-z*.29),(0,90,0))
            part("power contact","Cu",tube(diam*.88,10),(x*.40,k*y*.20,-z*.29),(0,90,0))
        part("card substrate","FR4",box(x*.8,y*.70,min(1.5,z*.08)),(0,0,-z*.14),style="pcb")
        for k in range(4):
            part("thermal pedestals","Al",box(x*.15,y*.18,min(4,z*.12)),((k-1.5)*x*.19,y*.1,-z*.28))
        resid=("power semiconductors and passives",compound([move(box(x*.15,y*.18,min(5,z*.17)),((i-1.5)*x*.19,-y*.08,0)) for i in range(4)]),(0,0,-z*.08),"dark")
    n,shape,pos,style=resid
    stock=sum(d.body.Volume()*DENSITY[d.mat]*1e-9 for d,m in g.items)
    remaining=max(0.,fraction-stock/ROWS[row]["unit_mass_kg"])
    g.part(prefix+n,row,"equipment",shape,pos,allowance=remaining,finish=style)
    if label=="Distributed converter quadrant":
        for i,(obj,m) in enumerate(g.items):g.items[i]=(obj,translate(xyz=(0,90,0))@m)
    return g
