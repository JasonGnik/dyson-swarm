"""ILLUSTRATIVE concept detail, not sized by calcs.

All small sections, wall thicknesses, construction joints, fittings, wheel tread,
view cuts, arrangement within courts and display poses are concept geometry.
Use the owner's equipment envelopes wherever those dimensions are provided.
"""
from math import sin,cos,radians,pi
from geometry import Asset
from source import dims

def bolts(a,r,z,num,size,mat='iron',phase=0):
    for i in range(num):
        ang=2*pi*i/num+phase
        a.tube((r*cos(ang),r*sin(ang),z),size,.022,'Captive fastener',mat,main=False)

def railbase(a,w,d,h=.20):
    for y in [-1,1]:
        a.box((0,y*(d/2-.07),h*.62),(w,.095,h*.76),'Longitudinal skid runner','iron')
        for x in [-1,1]:
            a.box((x*(w/2-.12),y*(d/2-.08),.034),(.28,.20,.068),'Bearing shoe','alloy')
    for x in [-1,0,1]:
        a.box((x*(w/2-.06),0,h*.68),(.10,d,h*.65),'Transverse floor tie','iron')
    a.box((0,0,h*.94),(w-.09,d-.09,.037),'Skid deck','alloy')

def rack(name,part,color='white',size=None):
    a=Asset(name)
    w,d,h=size or dims(part)[:3]
    railbase(a,w,d,.10)
    a.box((0,0,h*.51),(w*.95,d*.91,h*.89),'Equipment carcass','iron')
    for j in [-1,1]:
        x=j*w*.239
        a.box((x,-d*.466,h*.52),(w*.456,.028,h*.81),'Service door',color)
        a.box((x+w*.14,-d*.49,h*.52),(.028,.035,h*.16),'Recessed pull','dark')
        for i in range(6):
            a.box((x,-d*.487,h*.23+i*h*.033),(w*.29,.018,.012),'Louver','iron',main=False)
        a.box((x,-d*.487,h*.79),(w*.24,.02,h*.071),'Status panel','dark',main=False)
        for i in range(3):
            a.box((x-w*.065+i*w*.064,-d*.50,h*.79),(w*.025,.01,h*.021),'Indicator','teal',main=False)
    a.box((0,0,h*.972),(w,d,h*.056),'Thermal top plate','alloy')
    for i in range(6):
        x=(i/5-.5)*w*.78
        a.box((x,0,h*1.006),(.022,d*.78,.026),'Coldplate rib','iron',main=False)
    return a

def tower():
    a=Asset('Tracker')
    w,h,t=dims('Laminated cell wing')
    mast,foot=dims('Telescopic lattice mast')
    x,y,z=dims('Anchor shoe blocks')
    for i in [-1,1]:
        for j in [-1,1]:
            a.box((i*foot*.72,j*foot*.72,z/2),(x,y,z),'Ceramic anchor shoe','ceramic')
            a.bar((i*foot*.72,j*foot*.72,z),(i*foot*.30,j*foot*.30,mast-.08),.055,'Mast longeron','alloy')
    for k in range(9):
        for i in [-1,1]:
            a.bar((-.23,i*.20,k*mast/9+.05),(.23,i*.20,(k+1)*mast/9),.027,'Mast lacing','iron',False)
    a.box((0,-.13,mast),dims('Azimuth head and elevation yoke'),'Bearing head','iron')
    a.box((0,-.29,mast),(w,t,h),'Cell laminate','cell')
    for i in range(6):
        a.box(((i/5-.5)*w,-.309,mast),(.021,.016,h),'Cell column seam','ice',main=False)
    for i in range(4):
        a.box((0,-.312,mast+(i/3-.5)*h),(w,.016,.018),'Row trace','ice',main=False)
    for i in [-1,1]:
        a.box((0,-.26,mast+i*h/2),(w,.07,.064),'Blanket batten','alloy')
    return a

def radiator():
    a=Asset('Radiator tile')
    w,d,t=dims('Cold radiator tile and header')
    for side in (-1,1):
        a.layer='lift' if side==-1 else 'fixed'
        a.box((side*w/4,0,.405),(w/2,d,.030),'Coated face skin','white')
    a.layer='fixed'
    a.box((0,0,.35),(w,d,.020),'Cassette back skin','iron')
    for x in [-1,1]:
        for y in [-1,1]:
            a.box((x*w*.4,y*d*.4,.024),dims('Radiator foot tiles'),'Foot tile','ceramic')
            a.bar((x*w*.4,y*d*.4,.05),(x*w*.38,y*d*.38,.35),.045,'Radiator strut','iron')
    for i in range(12):
        a.layer='lift' if i<6 else 'fixed'
        a.box(((i/11-.5)*w*.93,0,.426),(.021,d*.92,.011),'Recessed tube track','ice',main=False)
        a.layer='fixed'
        a.tube(((i/11-.5)*w*.93,0,.377),.032,d*.965,'Bonded coolant tube','alloy',rot=(90,0,0),main=i%3==0)
    for y,c in [(-1,'copper'),(1,'teal')]:
        a.tube((0,y*(d/2-.05),.43),.078,w,'Supply / return header',c,rot=(0,90,0))
    sw,sd,sh=dims('Shade and strut set')
    for sign in (-1,1):
        a.box((0,sign*(d/2-.012),.42+sh/2),(w,.024,sh),'End light baffle','foil')
        a.box((sign*(w/2-.012),0,.42+sh/2),(.024,d-.049,sh),'Side light baffle','foil')
        a.tube((sign*.56,-d/2-.08,.35),.12,.16,'Branch isolator','teal',rot=(90,0,0))

    return a

def excavator():
    a=Asset('Opposed drum excavator')
    w,d,h=dims('Chassis with power and avionics')
    wd,wt=dims('Wheel and drive')
    dd,dt=dims('Drums with teeth')
    arm,aw,ah=dims('Arms and sealed drum drives')
    cz=wd*.53+h*.40
    for sy in (-1,1):
        a.box((0,sy*d*.34,.273),(w*.84,.082,.084),'Suspension rail','alloy')
        for sx in (-1,1):
            a.bar((sx*w*.30,sy*d*.34,.36),(sx*w*.34,sy*d*.50,wd/2),.079,'Drive knuckle','iron')
    a.box((0,0,cz),(w*.86,d*.78,h*.78),'Avionics chassis','iron')
    a.box((0,0,cz+h*.41),(w*.99,d*.93,h*.105),'Shoulder deck','alloy')
    for sg in [-1,1]:
        x=sg*w*.265
        a.box((x,0,cz+h*.595),(w*.395,d*.78,h*.24),'Dust-shielded battery lid','white')
        for k in range(8):
            a.box((x+(.05*k-.18),0,cz+h*.725),(.026,d*.63,.021),'Thermal fin','alloy',main=False)
        for yy in [-1,1]:
            a.box((x,yy*d*.392,cz+h*.56),(w*.14,.038,.052),'Captive cover latch','orange',main=False)
        for m in (-1,1):
            for n in (-1,1):
                a.tube((x+m*w*.155,n*d*.324,cz+h*.721),.040,.014,'Lid stud','iron',main=False)
    for sx in [-1,1]:
        for sy in [-1,1]:
            x=sx*w*.34
            y=sy*(d/2+.005)
            for flank in (-1,1):
                a.tube((x,y+flank*wt*.46,wd/2),wd,wt*.08,'Titanium wheel hoop','iron',inner=wd*.84,rot=(90,0,0))
            for k in range(36):
                t=k*2*pi/36
                for bias in (-1,1):
                    a.bar((x+wd*.487*cos(t),y-wt*.45,wd/2+wd*.487*sin(t)),
                          (x+wd*.487*cos(t+bias*.18),y+wt*.45,wd/2+wd*.487*sin(t+bias*.18)),
                          .010,'Crossed wheel mesh','alloy',False)
            a.tube((x,y+sy*.021,wd/2),wd*.42,wt*.98,'Sealed wheel drive','alloy',rot=(90,0,0))
            for k in range(12):
                ang=k*pi/6
                a.bar((x+.062*cos(ang),y,wd/2+.062*sin(ang)),(x+wd*.43*cos(ang+.16),y+sy*.05,wd/2+wd*.43*sin(ang+.16)),.022,'Compliant wheel spoke','alloy',False)
                a.box((x+wd*.496*cos(ang),y,wd/2+wd*.496*sin(ang)),(.031,wt*.95,.019),'Wheel grouser','ice',rot=(0,90-ang*180/pi,0),main=False)
            a.tube((x,y+sy*wt*.55,wd/2),wd*.24,.024,'Dust-sealed hub cap','orange',rot=(90,0,0))
    for sg in [-1,1]:
        # One drum per end. A fork cantilevers its opposed scoop barrel.
        cx=sg*(w*.36+arm*.66)
        czd=dd*.58
        for yy in [-1,1]:
            y=yy*(dt*.54)
            a.bar((sg*w*.34,y,cz+h*.19),(cx,y,czd),aw*.56,'Sealed arm fork','alloy')
            a.bar((sg*w*.37,y,.41),(cx-sg*.12,y,czd+.09),.055,'Lift actuator','iron')
            a.tube((sg*w*.33,y,cz+h*.19),ah,.10,'Arm pivot','orange',rot=(90,0,0))
        a.tube((cx,0,czd),dd*.51,dt,'Inner drum core','iron',rot=(90,0,0))
        for j in [-1,1]:
            a.tube((cx,j*dt*.49,czd),dd*.94,.026,'Drum end web','alloy',inner=dd*.72,rot=(90,0,0))
            a.tube((cx,j*dt*.52,czd),dd*.39,.048,'Sealed gearbox cap','foil',rot=(90,0,0))
        for j in range(3):
            for k in range(7):
                ang=(k/7+j*.044)*2*pi
                y=(j-1)*dt*.315
                theta=ang*180/pi
                a.tube((cx,y,czd),dd*.88,dt*.29,'Segmented scoop shell','alloy',
                       inner=dd*.80,arc=34,rot=(90,-theta,0))
                a.box((cx+dd*.332*cos(ang),y,czd+dd*.332*sin(ang)),
                      (dd*.177,dt*.29,.021),'Bucket back web','iron',rot=(0,-theta,0))
                a.box((cx+dd*.44*cos(ang),y,czd+dd*.44*sin(ang)),(.059,dt*.28,.037),'Scooping lip','alloy',rot=(0,-ang*180/pi,0),main=False)
                a.box((cx+dd*.488*cos(ang),y,czd+dd*.488*sin(ang)),(.030,dt*.22,.039),'Replaceable serration','ceramic',rot=(0,-ang*180/pi,0),main=False)
    a.bar((-.17,.32,.71),(-.17,.32,1.08),.065,'Navigation mast','iron')
    a.box((-.17,.32,1.13),(.32,.19,.17),'Stereo camera enclosure','white')
    for i in [-1,1]:
        a.tube((-.17+i*.095,.211,1.13),.082,.048,'Camera bezel','iron',rot=(90,0,0))
        a.tube((-.17+i*.095,.184,1.13),.058,.015,'Camera lens','cell',rot=(90,0,0))
    for y in [-1,1]:
        a.path([(-.80,y*.55,.56),(-.55,y*.59,.61),(.55,y*.59,.61),(.75,y*.54,.52)],.030,'Protected cable loom','copper',False)
    return a

def stillage(size=None):
    a=Asset('Return stillage')
    w,d,h=size or dims('Lidded export stillage')
    railbase(a,w,d,.13)
    for x in [-1,1]:
        for y in [-1,1]:
            a.box((x*(w*.5-.044),y*(d*.5-.042),h*.49),(.080,.080,h*.76),'Stillage corner extrusion','alloy')
            a.box((x*(w*.5-.052),y*(d*.5-.052),h*.15),(.11,.11,.10),'Stacking corner','dark')
    for y in [-1,1]:
        a.box((0,y*(d*.5-.04),h*.50),(w-.12,.045,h*.64),'Honeycomb side panel','white')
        for i in range(5):
            a.box(((i-2)*w*.16,y*(d*.5-.004),h*.50),(.027,.042,h*.67),'Panel stiffener','alloy',main=False)
        for z in [.20,.83]:
            a.box((0,y*(d*.5-.017),h*z),(w-.048,.065,.057),'Edge extrusion','alloy')
    for x in [-1,1]:
        a.box((x*(w*.5-.044),0,h*.50),(.050,d-.12,h*.65),'Stillage end wall','ice')
        a.box((x*(w*.5-.018),0,h*.66),(.054,d*.4,.068),'Recessed grapple','iron')
    a.box((0,0,h*.23),(w*.85,d*.82,.09),'Padded nest floor','cloth')
    for y in [-1,1]:
        a.box((0,y*d*.30,h*.34),(w*.81,.075,.15),'Glass cloth bolster','cloth')
    for i in (-1,1):
        a.box((i*w*.29,-d/2-.017,h*.77),(.095,.049,.125),'Over-centre latch','orange')
        a.tube((i*w*.29,d/2-.020,h*.90),.065,.19,'Captive hinge','iron',rot=(0,90,0))
    a.layer='lid'
    a.box((0,0,h*.921),(w-.018,d-.018,h*.119),'Hinged honeycomb lid','white')
    for x in [-1,1]:
        a.box((x*w*.43,0,h*.988),(.036,d*.9,.018),'Wear runner','alloy',main=False)
    for y in [-1,1]:
        a.box((0,y*d*.44,h*.855),(w*.9,.026,.023),'Dust gasket','seal',main=False)
    return a

def gantry():
    a=Asset('Service gantry')
    w,d,h=dims('Knockdown A-frame')[:3]
    for x in [-1,1]:
        X=x*(w/2-.23)
        for y in [-1,1]:
            Y=y*(d/2-.13)
            a.box((X,Y,.07),(.48,.42,.14),'Crane foot','ceramic')
            a.bar((X,Y,.14),(X,y*.31,h-.32),.15,'A-frame stanchion','alloy')
            a.bar((X,Y,.14),(X+.27*x,y*.31,h-.32),.083,'Outrigger chord','iron')
        for j in range(1,5):
            yy=d*.46*(1-j/5)+.30*j/5
            a.bar((X,-yy,j*h/5),(X,yy,j*h/5),.075,'Frame cross-member','alloy')
    for y in [-1,1]:
        for z in [.0,.49]:
            a.bar((-w*.49,y*.28,h-.56+z),(w*.49,y*.28,h-.56+z),.112,'Bridge chord','orange')
        for i in range(12):
            x=-w*.48+i*w*.08
            a.bar((x,y*.28,h-.54+(i%2)*.45),(x+w*.08,y*.28,h-.54+(1-i%2)*.45),.059,'Bridge lattice','alloy')
    a.box((.31,0,h-.69),(.69,.72,.30),'Trolley hoist','iron')
    a.bar((.31,0,h-.76),(.31,0,h*.54),.027,'Hoist line','iron')
    a.tube((.31,0,h*.51),.25,.084,'Grapple eye','orange',inner=.15,rot=(90,0,0))
    return a

def hopper():
    a=Asset('Regolith prep')
    w,d,h=dims('Sample crusher and screen')
    railbase(a,w,d)
    for x in [-1,1]:
        for y in [-1,1]:
            a.bar((x*w*.43,y*d*.40,.16),(x*w*.39,y*d*.37,h*.78),.12,'Bin support','iron')
    for sy in [-1,1]:
        a.bar((-w*.39,sy*d*.37,h*.78),(w*.39,sy*d*.37,h*.78),.14,'Bin rim frame','alloy')
        for sx in [-1,1]:
            a.bar((sx*w*.31,sy*d*.37,h*.78),(sx*.48,sy*.61,h*.74),.12,'Hopper saddle','iron')
    for k in range(3):
        dia=d*(.42+k*.17)
        a.tube((0,0,h*(.435+k*.13)),dia,.045,'Cone stiffening hoop','copper',inner=dia-.046)
    a.tube((0,0,h*.60),d*.31,h*.52,'Feed hopper cone','alloy',top=d*.92,inner=.22)
    a.tube((0,0,h*.89),d*.92,h*.12,'Screen inlet ring','iron',inner=d*.78)
    for i in range(11):
        xx=(i-5)*d*.067
        length=2*((d*.425)**2-xx**2)**.5
        a.bar((xx,-length/2,h*.925),(xx,length/2,h*.925),.037,'Screen bar','alloy',False)
    a.tube((w*.16,0,h*.26),.32,w*.63,'Screw enclosure','teal',rot=(0,90,0))
    return a

def terminal():
    a=Asset('Relay terminal')
    d,h=dims('Terminal and mast')
    a.tube((0,0,h*.47),.10,h*.92,'Terminal mast','alloy')
    a.revolve((0,0,h*.88),[(.05,-.16),(.32,-.10),(d/2,.16),(d/2,.19),(.32,-.058),(.05,-.11)],'Reflector dish','white',(-46,0,0))
    for x in [-1,1]:
        a.bar((x*.42,.13,h*.89),(0,.40,h*1.02),.027,'Feed leg','iron')
    return a

def glass_press():
    a=Asset('Glass press')
    w,d,h=dims('Batch glass kiln and press')[:3]
    railbase(a,w,d)
    for x in [-1,1]:
        for y in [-1,1]:a.tube((x*w*.37,y*d*.36,h*.52),.14,h*.94,'Press post','alloy')
    a.box((0,0,h*.94),(w*.88,d*.86,h*.12),'Crosshead','iron')
    a.tube((0,0,h*.77),.39,h*.26,'Ram','copper')
    a.box((0,0,h*.61),(w*.57,d*.62,.14),'Moving platen','iron')
    a.tube((0,0,h*.30),d*.62,h*.40,'Insulated melt can','ceramic')
    for k in range(4):a.tube((0,0,h*(.18+k*.084)),d*.64,.037,'Restraint hoop','iron',inner=d*.61)
    return a

def hauler():
    a=Asset('Regolith hauler')
    w,d,h=dims('Chassis, pack and actuators')
    bw,bd,bh=dims('Tipping body and lid')
    wd,wt=dims('Wheel and motor')
    a.box((0,0,wd*.62),(w*.92,d*.78,h*.67),'Traction chassis','iron')
    a.box((-.28,0,wd*.72+h*.30+bh*.5),(bw,bd,bh),'Tip body','ice')
    a.box((-.28,0,wd*.72+h*.30+bh),(bw+.04,bd+.055,.055),'Dust cover','white')
    for x in [-1,1]:
        for y in [-1,1]:
            a.tube((x*w*.34,y*d*.43,wd/2),wd,wt,'Hauler wheel','iron',rot=(90,0,0))
            a.tube((x*w*.34,y*(d*.43+wt*.52),wd/2),wd*.56,.045,'Motor hub','alloy',rot=(90,0,0))
    floor=wd*.72+h*.30
    for side in (-1,1):
        y=side*bd*.503
        a.box((-.28,y,floor+.045),(bw,.045,.068),'Wear rail','iron')
        a.box((-.28,y,floor+bh-.034),(bw,.040,.057),'Tipping body rim','alloy')
        for i in range(5):
            xx=-.28+(i/4-.5)*bw*.91
            a.bar((xx+.065,y,floor+.058),(xx,y,floor+bh-.058),.035,'Bin stiffener','alloy',main=False)
        a.bar((.16,side*d*.30,wd*.70),(-.23,y,floor+.33),.072,'Hydraulic tipping ram','iron')
        a.tube((-.28-bw*.47,y,floor+.03),.115,.090,'Tipping pivot','copper',rot=(90,0,0))
        a.box((w*.33,side*.23,wd*.62+h*.37),(.36,.32,.26),'Traction inverter','alloy')
        for j in range(6):
            a.box((w*.33+(j-2.5)*.049,side*.23,wd*.62+h*.37+.14),(.021,.30,.036),'Inverter fin','iron',main=False)
    for j in range(4):
        a.box((-.28+(j-1.5)*bw*.235,0,floor+bh+.032),(.024,bd*.98,.022),'Cover rib','alloy',main=False)
    a.box((w*.41,0,wd*.64+h*.56),(.16,.45,.15),'Navigation head','dark')
    for sign in (-1,1):
        a.tube((w*.41+.085,sign*.155,wd*.64+h*.56),.095,.025,'Navigation lens','blue',rot=(0,90,0))
        for side in (-1,1):
            cx,cy=sign*w*.34,side*d*.43
            a.tube((cx,cy+side*(wt*.52+.035),wd/2),wd*.24,.045,'Geared wheel drive','copper',rot=(90,0,0))
            for j in range(20):
                th=2*pi*j/20
                a.bar((cx+wd*.502*cos(th),cy-wt*.40,wd/2+wd*.502*sin(th)),
                      (cx+wd*.502*cos(th+.077),cy+wt*.40,wd/2+wd*.502*sin(th+.077)),
                      .023,'Chevron traction lug','alloy',main=False)
    return a

def manifold(name,part,n=3):
    a=Asset(name)
    w,d,h=dims(part)[:3]
    railbase(a,w,d,.14)
    for i in range(n):
        x=w*((i+.5)/n-.5)
        diam=min(w/(n+1),d*.62)
        a.tube((x,0,h*.50),diam,h*.67,'Service canister','alloy')
        a.tube((x,0,h*.83),diam*1.07,.052,'Removable cover','iron')
        a.tube((x,0,h*.90),diam*.33,h*.12,'Isolation valve','teal')
        a.path([(x,-.01,h*.30),(x,-d*.30,h*.30),(x,-d*.30,h*.16)],.044,'Isolated loop','copper')
    a.bar((-w*.45,-d*.32,h*.18),(w*.45,-d*.32,h*.18),.071,'Common header','teal')
    return a

def tunnel():
    a=Asset('Anneal tunnel')
    w,d,h=dims('Anneal and inspection bench')
    railbase(a,w,d,.18)
    for x in [-1,1]:
        for y in [-1,1]:a.box((x*w*.43,y*d*.4,h*.34),(.115,.11,h*.58),'Roller frame','iron')
    for i in range(11):
        a.tube(((i/10-.5)*w*.91,0,h*.60),.10,d*.88,'Ceramic conveyor roller','ceramic',rot=(90,0,0),main=i%2==0)
    for i in range(4):
        x=(i-1.5)*w*.15
        for j in [-1,1]:a.box((x,j*d*.39,h*.77),(w*.145,.11,h*.41),'Radiant sidewall','oxide')
        a.box((x,0,h*.96),(w*.145,d*.87,h*.08),'Insulated roof segment','ceramic')
    return a

def toolbed():
    a=Asset('Diamond tooling')
    w,d,h=dims('Repair fixture and grinding bench')
    railbase(a,w,d,.23)
    a.box((0,0,h*.25),(w*.90,d*.80,h*.32),'Fixture bed','ice')
    for i in range(7):a.box((0,(i-3)*d*.11,h*.43),(w*.78,.025,.028),'T-slot','iron',main=False)
    for y in [-1,1]:a.box((w*.17,y*d*.41,h*.65),(.22,.19,h*.60),'Tool bridge upright','alloy')
    a.box((w*.17,0,h*.95),(.30,d*.92,.17),'Tool bridge','iron')
    a.tube((w*.17,-d*.12,h*.69),.25,h*.39,'Spindle head','teal')
    return a

def service_rover():
    a=Asset('Mobile manipulator')
    w,d,h,reach=dims('Manipulator service crawler')
    a.box((0,0,h*.31),(w*.88,d*.80,h*.29),'Rover frame and power','ice')
    for x in [-1,1]:
        for y in [-1,1]:
            a.tube((x*w*.34,y*d*.43,.32),.64,.24,'Rover wheel','iron',rot=(90,0,0))
            a.tube((x*w*.34,y*d*.49,.32),.32,.027,'Hub','alloy',rot=(90,0,0))
    a.tube((.12,0,h*.58),.65,.29,'Manipulator pedestal','iron')
    for y in [-1,1]:
        Y=y*.13
        a.bar((.12,Y,h*.67),(.98,Y,h*.88),.14,'Folded arm','orange')
        a.bar((.98,Y,h*.88),(-.75,Y,h*.97),.104,'Folded forearm','alloy')
    a.tube((.98,0,h*.88),.24,.36,'Elbow actuator','dark',rot=(90,0,0))
    a.box((-.88,0,h*.93),(.32,.32,.21),'Tool wrist','teal')
    return a
