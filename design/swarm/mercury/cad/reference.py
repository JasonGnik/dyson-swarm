"""R3 district and detail definitions. ILLUSTRATIVE concept detail, not sized by calcs."""
from math import sqrt
import re
import numpy as np
import detail as d

REF=d.RESULT['reference']
DISTRICT=REF['selected_districts']['regional']
ALT=REF['selected_districts']['all_local']
TERM=REF['terminal']
ARTICLE=REF['article']
BOOT=d.PARTS['boot_rack']
SUPPORT=DISTRICT['support_parts']
SPEC=d.DOCUMENT.read_text()
COLS, ROWS=map(int,re.search(r'(\d+) east–west by (\d+) north–south',SPEC).groups())
WIDTH, DEPTH=map(lambda x:1000*float(x),re.search(r'Draw a (\d+) × (\d+) km core',SPEC).groups())
PITCH=DEPTH/ROWS
R=d.P['factory']['cap_radius_m']
RACK=ARTICLE['package_source']['external_envelope_each_m']
def dims(text):
    return tuple(map(float,re.search(r'([\d.]+) x ([\d.]+) x ([\d.]+)',text).groups()))
def height(x,y):
    return -(x*x+y*y)/(R+sqrt(R*R-x*x-y*y))
def embed(group,other,offset=(0,0,0),rot=(0,0,0)):
    from dataclasses import replace
    tr=d.tf(offset,rot)
    group.extend(replace(piece,pose=tr@piece.pose) for piece in other)

def support_unit(i):
    row=SUPPORT[i]
    l,w,h=dims(row['dimensions'])
    g=d.Model()
    if i in (4,5):d.wing(g,l,w,h,i==4)
    elif i in (8,10):d.hall(g,l,w,h)
    elif i in (0,2,3):d.press(g,l,w,h,i)
    elif i in (1,6):d.tankline(g,l,w,h,i)
    elif i in (7,13):d.rack(g,l,w,h,i)
    elif i==9:d.mobile(g,l,w,h,1)
    elif i==12:d.portal(g,l,w,h)
    else:
        g.box('Duct trench',d.STONE,(0,0,.05*h),(l,w,.1*h))
        for y,mat in [(-.28,d.ORANGE),(0,d.AL),(.28,d.TEAL)]:
            g.rod('Isolated service line',mat,(-l/2,y*w,.45*h),(l/2,y*w,.45*h),.105*w)
        for x in np.linspace(-l*.46,l*.46,8):
            g.box('Manifold saddle',d.STEEL,(x,0,h*.23),(.26,w,h*.30))
    return g
def group_poses():
    """Each 1 km square in the eastern strip contains a complete support group."""
    poses={}
    centers=[(-90,0),(-35,0),(5,0),(48,0),(-135,-190),(135,-190),(48,-40),(-6,-40),
             (80,80),(135,70),(165,90),(0,110),(-68,80),(-130,80)]
    for i,row in enumerate(SUPPORT):
        n=row['count_per_group'];cx,cy=centers[i]
        l,w,h=dims(row['dimensions']);cols=min(5 if i in (4,5) else 2,n)
        if i==11:cols=1
        poses[i]=[(cx+(j%cols-(cols-1)/2)*(l+3),cy+(j//cols)* (w+4),0) for j in range(n)]
    return poses

def layout_block(support=False):
    """Survey-scale zone symbols in a 1 km tile; walls and equipment are resolved separately."""
    g=d.Model();p=PITCH
    g.box('Terraced plot',d.STONE,(0,0,-3),(p*.987,p*.987,6),.012)
    for y in [-410,98]:
        g.box('Civil haul road',d.DECK,(0,y,1),(p*.976,14,2),.001)
    g.box('Service cross road',d.DECK,(-435,-3,1),(14,p*.975,2),.001)
    if support:
        zones=[(-208,-228,280,236,d.BLUE),(150,-228,272,236,d.CER),(-120,196,255,108,d.TEAL),(170,198,205,110,d.WHITE)]
    else:
        zones=[(-192,-210,195,156,d.BLUE),(146,-210,195,156,d.BLUE),(-192,-8,195,156,d.BLUE),(146,-8,195,156,d.BLUE),
               (138,245,125,100,d.CER),(-66,245,180,100,d.CER),(-292,256,95,76,d.REF)]
    for x,y,l,w,mat in zones:
        g.box('Functional field extent',mat,(x,y,3),(l,w,3),.012)
        for j in range(1,4):
            g.box('Field separation',d.STEEL,(x+l*(j/4-.5),y,5),(3,w*.98,1),.01,fine=True)
    for j in range(5):
        g.box('Roof index symbol',d.WHITE,(-240+68*j,151,8),(53,31,14),.08)
    return g

def district_centres():
    for typ,ncols,offset in [('Productive plot',COLS,0),('Support group',int(WIDTH/PITCH)-COLS,COLS)]:
        for col in range(ncols):
            for row in range(ROWS):
                x=-WIDTH/2+(offset+col+.5)*PITCH;y=-DEPTH/2+(row+.5)*PITCH
                yield typ,(x,y,height(x,y))

def shipping_frame(host=False,open_top=False):
    l,w,h=RACK;g=d.Model()
    for x in (-.46*l,.46*l):
        for y in (-.44*w,.44*w):
            g.box('Guard upright',d.AL,(x,y,.5*h),(.070,.070,.96*h))
            g.box('Keyed rack shoe',d.STEEL,(x,y,.07*h),(.20,.17,.14*h))
        for z in (.11*h,.93*h):
            g.box('Transverse beam',d.STEEL,(x,0,z),(.08,.94*w,.09))
    for y in (-.44*w,.44*w):
        for z in (.1*h,.93*h):g.box('Longitudinal beam',d.AL,(0,y,z),(.94*l,.075,.09))
        for j in range(3):
            x=(-.45+.3*j)*l
            g.rod('Rack diagonal',d.STEEL,(x,y,.14*h),(x+.29*l,y,.90*h),.018)
    if host:
        for j in range(5):
            g.box('Compute leaf tray',d.TEAL,(0,0,(.20+.13*j)*h),(.83*l,.69*w,.075*h))
            for k in range(6):
                g.box('Electronics heat spreader',d.AL,((k-2.5)*.128*l,0,(.25+.13*j)*h),(.10*l,.59*w,.027*h))
    else:
        embed(g,d.package(l*.83,w*.74,h*.68),(0,0,.18*h))
    if not open_top:g.box('Detachable dust cover',d.CLOTH,(0,0,.969*h),(.95*l,.93*w,.06*h))
    g.box('Witness sample pocket',d.ORANGE,(.24*l,-.455*w,.53*h),(.29,.08,.25))
    g.tank('Service connector',d.TEAL,(-.26*l,-.455*w,.41*h),.082,.095,(90,0,0))
    return g

def boot_models():
    rows=BOOT['parts']; models=[]
    for i,row in enumerate(rows):
        g=d.Model()
        if i==4:
            wing=float(re.search(r'wings (\d+) x',row['envelope'])[1])
            d.wing(g,wing,wing,.09,True)
        else:
            l,w,h=dims(row['envelope'])
            if i==0:
                for k in range(84):
                    ix=k%7;iy=k//7%4;iz=k//28
                    g.box('Sealed water cell',d.GLASS,((ix-3)*l/7,(iy-1.5)*w/4,(iz+.5)*h/3),(.975*l/7,.965*w/4,.975*h/3),.14)
            elif i in (1,2,8):
                mat=[d.AL,d.GOLD,d.STEEL][(1,2,8).index(i)]
                g.box('Section floor',mat,(0,0,.025*h),(l,w,.05*h))
                g.box('Rear shell',mat,(0,.48*w,.50*h),(l,.04*w,h))
                g.box('End shell',mat,(-.48*l,0,.50*h),(.04*l,w,h))
            elif i in (3,7):d.rack(g,l,w,h,i)
            elif i==6:d.mobile(g,l,w,h,33)
            elif i==5:
                d.footbed(g,l,w,h)
                g.rod('Cable spool',d.ORANGE,(0,-.31*w,.55*h),(0,.31*w,.55*h),.31*h)
                for y in np.linspace(-.30*w,.30*w,12):g.hoop('Drum winding',d.STEEL,(0,y,.55*h),.32*h,.045,(90,0,0))
                for s in (-1,1):g.box('Winch bracket',d.AL,(0,s*.35*w,.39*h),(.50*l,.12*w,.40*h))
        models.append(g)
    return models

def auxiliary_panel():
    l,w,t=dims(SUPPORT[5]['dimensions']);g=d.Model()
    g.box('Shadow baffle under panel',d.WHITE,(0,0,.15),(l,w,.10))
    for x in (-.42*l,.42*l):
        for y in (-.41*w,.41*w):
            g.tank('Ceramic break',d.CER,(x,y,.42),.16,.50)
    g.box('Channel sheet',d.AL,(0,0,.69),(l,w,t*.43))
    for j in range(20):
        y=(j-9.5)*w*.047
        g.rod('Sectioned channel',d.TEAL,(-.475*l,y,.76),(.475*l,y,.76),.065)
    for x in [-.48*l,.48*l]:
        g.rod('Drainable header',d.STEEL,(x,-.495*w,.76),(x,.495*w,.76),.13)
    for i in range(6):
        for j in range(5):
            if i>=2 and j<=1:continue
            g.box('Exposed emissive tile',d.CER,((i-2.5)*l/6,(j-2)*w/5,1.04),(l*.163,w*.197,.055))
    for j in range(3):
        y=-4+j*1.0
        g.rod('Dry break tube',d.AL,(.48*l,y,.75),(.57*l,y,.75),.090)
        g.hoop('Branch isolation flange',d.ORANGE,(.53*l,y,.75),.16,.12,(0,90,0))
    return g

def cruise_equipment():
    """Uncrewed cruise-stage hardware in deployed presentation. All placements illustrative."""
    parts=REF['customer_energy']['regional']['stages']
    head,processor,emitter,carrier=parts
    l,w,h=dims(carrier[3]);frame=d.Model()
    for side in (-1,1):
        frame.box('Carrier longeron',d.AL,(0,side*w*.45,.24),(l,w*.08,.18))
        frame.box('Avionics deck rail',d.STEEL,(0,side*w*.45,.80*h),(l,.06,.08))
        for xx in (-l*.45,0,l*.45):
            frame.box('Payload post',d.AL,(xx,side*w*.45,h*.49),(.08,.08,h*.78))
    for xx in np.linspace(-.46*l,.46*l,5):frame.box('Carrier cross tie',d.AL,(xx,0,.25),(.08,w,.15))
    frame.box('Service avionics bay',d.TEAL,(0,0,.56*h),(.45*l,.70*w,.36*h))
    group=[(carrier[0],frame,[d.tf()])]
    el,ew,eh=dims(processor[3]);elec=d.Model()
    elec.box('Processor enclosure',d.AL,(0,0,.48*eh),(.95*el,.93*ew,eh*.92))
    for xx in np.linspace(-.4*el,.4*el,9):elec.box('Processor heat sink',d.FIN,(xx,0,.96*eh),(.024,ew,.08*eh))
    group.append((processor[0],elec,[d.tf((x,y,.33)) for x in (-.88,.88) for y in (-.42,.42)]))
    hl,hw,hh=dims(head[3]);heads=d.Model()
    heads.tank('Discharge head casing',d.AL,(0,0,.5*hh),.42*hw,.85*hl,(0,90,0))
    heads.hoop('Ceramic discharge ring',d.CER,(hl*.40,0,hh*.50),hw*.45,.1*hl,(0,90,0))
    for yy in [-.47*hw,.47*hw]:heads.box('Gimbal arm',d.STEEL,(0,yy,hh*.45),(.14*hl,.06*hw,.84*hh))
    group.append((head[0],heads,[d.tf((l*.56,y,z)) for z in (.12,.80) for y in (-.48,.48)]))
    a,b=map(float,re.search(r'([\d.]+) x ([\d.]+)',emitter[3]).groups())
    panel=d.Model();t=.070
    panel.box('Al radiator body',d.AL,(0,0,t/2),(a,b,t))
    for sign in (-1,1):
        for j in range(6):
            panel.box('Cruise emissive strip',d.CER,((j-2.5)*a/6,0,t/2+sign*t*.52),(a*.16,b*.98,.006))
    for y in (-.49*b,.49*b):panel.rod('Cruise heat header',d.TEAL,(-.48*a,y,.05),(.48*a,y,.05),.038)
    group.append((emitter[0],panel,[d.tf((0,side*(b*.5+w*.65),1.12)) for side in (-1,1)]+[d.tf((-a*.5-l*.53,0,1.12))]))
    return group
