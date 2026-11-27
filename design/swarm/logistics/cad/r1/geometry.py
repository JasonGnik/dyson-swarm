"""ILLUSTRATIVE concept detail, not sized by calcs. All fitting locations, detail
gauges and render tessellations here are drawing assumptions. See detail.py.
Main-part prototypes are reusable build123d solids. Small traces and dress items
use the same primitive description in the GLB only. Axial profiles are (r,z).
"""
from collections import defaultdict
from math import pi, sin, cos, degrees, atan2, hypot, dist
from detail import *

class Geometry:
    def __init__(self):
        self.items=[]
        self.instances=defaultdict(int)
    def part(self, group, name):
        self.group=group
        self.instances[name]+=1
        self.name=f'{name} {self.instances[name]:02d}'
    def add(self, kind, size, at, mat, rotation=(0,0,0), fine=False):
        self.items.append((self.group,self.name,kind,tuple(size),tuple(at),mat,rotation,fine))
    def box(self,at,size,mat,rot=(0,0,0),fine=False):
        self.add('box',size,at,mat,rot,fine)
    def cyl(self,at,r,h,mat,rot=(0,0,0),fine=False):
        self.add('cyl',(r,h),at,mat,rot,fine)
    def rod(self,a,b,r,mat,fine=False):
        x,y,z=[j-i for i,j in zip(a,b)]
        self.cyl(tuple((i+j)/2 for i,j in zip(a,b)),r,dist(a,b),mat,
                 (0,degrees(atan2(hypot(x,y),z)),degrees(atan2(y,x))),fine)
    def hoop(self,at,r,t,mat,fine=False):
        self.add('torus',(r,t),at,mat,fine=fine)
    def sphere(self,at,r,mat):
        self.add('sphere',(r,),at,mat)
    def profile(self,at,points,mat,rot=(0,0,0)):
        self.add('profile',tuple(tuple(p) for p in points),at,mat,rot)

def xy(r,i,n,z,phase=0):
    a=2*pi*i/n+phase
    return (r*cos(a),r*sin(a),z)

def frame(g,r,z0,z1,n=8):
    for z in (z0,z1):
        g.hoop((0,0,z),r,.10,'alloy')
    for i in range(n):
        a=xy(r,i,n,z0)
        g.rod(a,xy(r,i,n,z1),.063,'alloy')
        g.rod(a,xy(r,i+1,n,z1),.054,'carbon')

def bottle(g,at,d,mat):
    x,y,z=at
    g.sphere(at,d/2,mat)
    g.hoop(at,d*.501,d*.008,'alloy',True)
    for s in [-1,1]:
        g.hoop((x,y,z+s*d*.26),d*.429,d*.008,'dark',True)
    g.cyl((x,y,z+d*.505),d*.084,d*.07,'alloy',fine=True)
    g.box((x,y,z+d*.55),(d*.14,d*.09,d*.06),'copper',fine=True)

def avionics(g,name,at,rot=0):
    a,b,c=dims(name)[:3]
    g.box(at,(a,b,c),'dark',(0,0,rot))
    x,y,z=at
    g.box((x,y,z+c*.48),(a*1.02,b*1.02,c*.13),'alloy',(0,0,rot),True)
    for i in range(4):
        p=(i-1.5)*a/5
        phi=math.radians(rot)
        g.box((x+p*cos(phi),y+p*sin(phi),z+c*.58),(a*.04,b*.88,c*.13),'copper',(0,0,rot),True)

def engine(g,name,at):
    d,h=dims(name)
    g.profile(at,[(d*.49,0),(d*.48,h*.11),(d*.31,h*.35),(d*.14,h*.57),
                  (d*.19,h*.68),(d*.2,h*.84),(d*.15,h*.90),
                  (d*.10,h*.86),(d*.10,h*.58),(d*.28,h*.35),(d*.46,0)],'dark')
    for z,rad in ((.1,.47),(.34,.32),(.66,.18),(.8,.20)):
        g.hoop((at[0],at[1],at[2]+h*z),d*rad,d*.022,'copper',True)
    g.cyl((at[0],at[1],at[2]+h*.93),d*.24,h*.14,'alloy')

def bus(g):
    g.part('spine','Central spine and load rings')
    frame(g,SPINE_D/2,0,SPINE_H)
    frame(g,THRUST_OD/2,-.05,.40,12)
    for i in range(8):
        g.rod(xy(THRUST_OD/2,i,8,.12),xy(SPINE_D/2,i,8,1.4),.085,'alloy')
    # Masts have a central root attachment and bridge the six wing drive axles.
    for side in [-1,1]:
        g.group="spine"; g.name="Central spine and load rings 01"
        x=side*ROOT_X
        g.rod((side*2.25,0,3.2),(x,0,3.2),.17,'carbon')
        for dx,z in ((-.23,3.2),(.23,3.2),(0,2.8)):
            g.rod((x+dx,-MAST/2,z),(x+dx,MAST/2,z),.075,'alloy')
        for i in range(24):
            y0=-MAST/2+MAST*i/24
            g.rod((x-.22,y0,3.2),(x+.22,y0+MAST/24,3.2),.045,'carbon',True)
        for i in range(N):
            y=PITCH*(i-(N-1)/2)
            name='Photovoltaic wing'
            g.part('wings',name)
            xc=x+side*L/2
            g.box((xc,y,3.45),(L,W,T),'cell')
            for edge in (-1,1):
                g.box((xc,y+edge*W*.495,3.48),(L,.047,.05),'gold',fine=True)
            for j in range(1,40):
                g.box((x+side*L*j/40,y,3.47),(.045 if j%5==0 else .018,W,.010),'pvtrace',fine=True)
            for j in range(1,8):
                g.box((xc,y-W/2+W*j/8,3.47),(L,.015,.009),'pvtrace',fine=True)
            g.part('drives','Wing mast reel and drive')
            d,h=dims('Wing mast reel and drive')
            g.cyl((x,y,3.42),d/2,h,'carbon',(90,0,0))
            for end in [-1,1]:
                g.cyl((x,y+end*(h/2-.06),3.42),d*.52,.12,'gold',(90,0,0),True)
    n=count('Gridded ion head and gimbal')
    for i in range(n):
        # Two concentric rows provide circumferential clearance for 0.55 m heads.
        ring=THRUST_OD/2-(i//(n//2))*.74
        x,y,_=xy(ring,i,n//2,0,(i//(n//2))*pi/(n//2))
        g.part('ion','Gridded ion head and gimbal')
        d,h=dims('Gridded ion head and gimbal')
        g.cyl((x,y,-h/2),d*.48,h,'dark')
        g.cyl((x,y,-h+.025),d*.46,.055,'grid')
        g.hoop((x,y,-h),d*.47,.022,'copper',True)
        for dz in (-.58,-.43,-.30):
            g.hoop((x,y,dz),d*.482,.023,'silver',True)
        for af in (.19,.32):
            g.hoop((x,y,-h-.006),d*af,.01,'dark',True)
        g.part('processors','Isolated power processor')
        p=xy(1.88,i,12,.64+(i//12)*.41)
        avionics(g,'Isolated power processor',p,360*i/12+90)
    for i in range(count('Xenon tank')):
        g.part('xenon','Xenon tank')
        at=xy(XE_RADIUS,i,7,2.55+(i//7)*2.12,pi/14+(i//7)*pi/7)
        g.rod(xy(SPINE_D/2,i,7,at[2]-.26,pi/14+(i//7)*pi/7),xy(XE_RADIUS-XE_D*.48,i,7,at[2],pi/14+(i//7)*pi/7),.072,'alloy')
        bottle(g,at,dims('Xenon tank')[0],'carbon')
    # Each cold face looks away from the whole array. The former parallel comb
    # had five mutually facing plates per bank and invalidated the open-sky assumption.
    radiator='Shadowed radiator panel'
    w,l,t=dims(radiator)
    perbank=count(radiator)//2
    for side in (-1,1):
        y=side*(CHORD/2+1.0)
        g.group='spine';g.name='Central spine and load rings 01'
        for x in (-.28,.28):
            g.rod((x,side*2.2,1.1),(x,y,1.1),.082,'carbon')
        for j in range(12):
            y0=side*2.2+(y-side*2.2)*j/12
            y1=side*2.2+(y-side*2.2)*(j+1)/12
            g.rod((-.28,y0,1.1),(.28,y1,1.1),.046,'alloy',True)
        root_pitch=w*1.08; half=(perbank-1)*root_pitch/2
        g.rod((-half,y,1.1),(half,y,1.1),.115,'alloy')
        for j in range(perbank):
            g.part('radiators',radiator)
            ix=j-(perbank-1)/2
            x=ix*root_pitch
            theta=math.radians(7*ix)
            dx,dz=sin(theta),-cos(theta)
            xc,zc=x+dx*l/2,1.1+dz*l/2
            g.box((xc,y,zc),(w,t,l),'thermal',(0,-degrees(theta),0))
            def skin(across,along,offset=0):
                return (x+across*cos(theta)+dx*along,y+side*offset,1.1+across*sin(theta)+dz*along)
            for k in (-1,1):
                g.rod(skin(k*w*.49,0),skin(k*w*.49,l),.044,'dark',True)
            for k in range(1,17):
                a=(k/17-.5)*w
                g.rod(skin(a,.08,.015),skin(a,l-.08,.015),.020,'grid',True)
            g.rod(skin(-w*.48,.06),skin(w*.48,.06),.067,'copper',True)
    for j,name in enumerate(['Gas distribution and filters','Cold plate and pumped loop',
                            'Electrical distribution and harness','Energy storage','Pointing and safing','Guidance and clock']):
        for i in range(count(name)):
            g.part('utility',name)
            a=xy(1.70,i,count(name),3.05+j*.52,j*.38)
            avionics(g,name,a,360*i/count(name))
    for i in range(4):
        g.part('shield','Sunshield quadrants')
        a,b,c=dims('Sunshield quadrants')
        x=(i%2-.5)*(a+.04); y=(i//2-.5)*(b+.04)
        g.box((x,y,TOP+.42),(a,b,c),'foil')
        for off in (-.29,0,.29):
            g.box((x+off*a,y,TOP+.42+c*.56),(.035,b,.018),'gold',fine=True)
        g.rod((x*1.45,y*1.45,TOP+.33),(x*.95,y*.95,TOP-.03),.07,'alloy')
    for s in (-1,1):
        g.part('dish','Deep space terminal')
        d,h=dims('Deep space terminal')
        p=(s*3.65,-2.5,6.20)
        g.rod((s*1.8,-1,5.78),p,.10,'carbon')
        g.profile(p,[(.04,0),(d*.23,.055),(d*.39,.18),(d/2,.34),(d/2,.29),(d*.39,.13),(.04,-.06)],'silver',(61,0,0))
        g.rod(p,(p[0],p[1]-.63,p[2]+.35),.052,'gold')
        g.part('utility','Berthing robot and interface')
        g.rod((s*2,1,5.72),(s*3.18,1.07,6.32),.15,'alloy')
        g.rod((s*3.18,1.07,6.32),(s*2.16,1.44,7.18),.115,'gold')
    g.part('blankets','Debris blankets and brackets')
    for i in range(8):
        p=xy(2.43,i,8,5.51)
        g.box(p,(1.47,.065,1.11),'foil',(0,0,i*45+90))
    for i in range(6):
        g.rod(xy(2.34,i,6,SPINE_H),xy(3.15,i,6,LAND_Z+1.45),.10,'alloy')

def lander(g):
    g.part('deck','Primary deck and cargo rails')
    d,h=dims('Primary deck and cargo rails')
    frame(g,d/2-.08,DECK-h/2,DECK+h/2,12)
    for z in (LAND_Z+1.42,(HI+LO)/2):
        g.hoop((0,0,z),3.08,.095,'alloy')
    for i in range(8):
        g.rod(xy(OUTER_POST_RADIUS,i,8,LAND_Z+1.43),xy(OUTER_POST_RADIUS,i,8,DECK),.083,'carbon')
        g.rod(xy(OUTER_POST_RADIUS,i,8,LAND_Z+1.43),xy(OUTER_POST_RADIUS,i+1,8,(HI+LO)/2),.066,'alloy')
    for idx,(name,mat,z) in enumerate([('Fuel tank','fuel',LO),('Oxidizer tank','oxid',HI)]):
        for i in range(count(name)):
            g.part('fuel' if idx==0 else 'oxid',name)
            x=(i%2-.5)*(TANK_D+.07); y=(i//2-.5)*(TANK_D+.07)
            bottle(g,(x,y,z),dims(name)[0],mat)
    name='Throttle engine including valve pack'
    for i in range(count(name)):
        g.part('descent',name)
        engine(g,name,xy(2.30,i,count(name),LAND_Z))
    name='Helium bottles and manifolds'
    for i in range(count(name)):
        g.part('helium',name)
        d,h=dims(name)
        x,y,z=xy(2.64,i,4,(HI+LO)/2)
        g.profile((x,y,z),[(.03,-h/2),(d*.32,-h*.46),(d*.50,-h*.34),
                            (d*.50,h*.34),(d*.32,h*.46),(.03,h/2),(.03,-h/2+.01)],'carbon')
        g.hoop((x,y,z),d*.503,.028,'copper',True)
    name='Landing struts footpads'
    for i in range(count(name)):
        g.part('legs',name)
        # Cruise configuration. The deployment footprint is drawn separately.
        hi=xy(OUTER_POST_RADIUS,i,6,(HI+LO)/2); end=xy(3.43,i,6,LAND_Z+1.62)
        g.rod(hi,end,.115,'alloy')
        g.rod(hi,xy(3.38,i,6,LAND_Z+2.82),.175,'dark')
        g.cyl(end,.34,.10,'gold')
        g.rod(xy(2.86,i,6,LAND_Z+2.32,.14),end,.072,'copper')
    for j,name in enumerate(['Surface power pack','Navigation and communications']):
        for i in range(count(name)):
            g.part('landerav',name)
            avionics(g,name,xy(2.82,i,2,DECK+.03,j*pi/2),90*j)
    name='Short arc solar wings'
    for s in [-1,1]:
        g.part('landwings',name)
        w,l,t=dims(name)
        for i in range(3):
            g.box((s*(2.91+i*.065),0,DECK+1.13),(t,w,l/3),'cell')
    g.part('landerav','Attitude jets feed and flight wiring')
    g.hoop((0,0,LAND_Z+1.48),dims('Attitude jets feed and flight wiring')[0]/2,.08,'copper')
    g.part('landerav','Shield and thermal control')
    g.hoop((0,0,DECK+.45),dims('Shield and thermal control')[0]/2,.12,'silver')
    g.part('hoist','Discharge winch and ramp')
    a,b,c=dims('Discharge winch and ramp')
    g.box((0,2.95,DECK+.52),(a,c,b*.65),'alloy')
    for i in range(8):
        g.box(((i-3.5)*a/8,3.14,DECK+.52),(.045,.044,b*.61),'dark',fine=True)

def rack(g):
    a,b,h=RACK_DIMS
    g.part('rack','Cruise cargo restraint frame')
    # physical frame outside the clear packing volume
    for x in (-a/2-.04,a/2+.04):
        for y in (-b/2-.04,b/2+.04):
            g.box((x,y,PAY+h/2),(.072,.072,h),'alloy')
    for j in range(6):
        z=PAY+j*h/5
        for s in (-1,1):
            g.box((0,s*(b/2+.04),z),(a+.14,.072,.075),'alloy')
            g.box((s*(a/2+.04),0,z),(.072,b+.14,.075),'alloy')
            if j<5:
                g.rod((-a/2,s*(b/2+.07),z),(a/2,s*(b/2+.07),z+h/5),.037,'carbon')
                g.rod((s*(a/2+.07),-b/2,z),(s*(a/2+.07),b/2,z+h/5),.037,'carbon')
    for i,(name,corner,size) in enumerate(RACK['box_placements_name_min_xyz_size_m']):
        g.part('payload',name+' shipping box')
        x,y,z=[o+d/2+v for o,d,v in zip(corner,size,(-a/2,-b/2,PAY))]
        g.box((x,y,z),size,('white','blue','foil','grid')[i%4])
        for s in (-1,1):
            g.box((x+s*size[0]*.32,y-size[1]/2-.0005,z),
                  (min(.052,size[0]*.04),.003,size[2]*.98),'dark',fine=True)

def ascent(g):
    g.part('ascent','Load frame and rack')
    d,h=dims('Load frame and rack')
    for side in (-1,1):
        y=side*1.68
        for z in (1.27,1.27+h):
            g.rod((-d/2,y,z),(d/2,y,z),.088,'alloy')
        for x in (-d/2,d/2):
            g.rod((x,y,1.27),(x,y,1.27+h),.079,'carbon')
        g.rod((-d/2,y,1.27),(d/2,y,1.27+h),.069,'alloy')
    for z in (1.39,6.35):
        for s in (-1,1):
            g.box((0,s*1.65,z),(5.5,.13,.16),'alloy')
            g.box((s*2.66,0,z),(.13,3.42,.16),'alloy')
    for n,x,m in [('Hydrogen tank',-1.47,'foil'),('Oxygen tank',1.50,'silver')]:
        g.part('ascenttank',n)
        d,h=dims(n); r=d/2
        pts=[(max(.005,r*cos(t*pi/12)),-h/2+r+r*sin(t*pi/12)) for t in range(-6,1)]
        pts += [(max(.005,r*cos(t*pi/12)),h/2-r+r*sin(t*pi/12)) for t in range(7)]
        g.profile((x,0,1.4+h/2),pts+[(.003,h/2),(.003,-h/2)],m)
        for dz in (-.13,.13):
            g.hoop((x,0,1.4+h/2+h*dz),r*.997,.038,'dark',True)
    for i in range(count('Hydrolox engine and gimbal')):
        name='Hydrolox engine and gimbal'; g.part('ascentengine',name)
        engine(g,name,xy(1.33,i,3,0))
    for i,name in enumerate(['Manifolds coolers valves pressurant','Flight power and nav box']):
        g.part('ascent',name); avionics(g,name,(0,(-1)**i*1.65,2.8))
    name='Leg and base hardpoints'
    for i in range(count(name)):
        g.part('ascent',name)
        p=xy(4,i,4,.12,pi/4)
        g.rod(xy(2.49,i,4,1.32,pi/4),p,.105,'alloy')
        g.cyl(p,.30,.12,'dark')
    g.part('ascent','Docking and disposal kit')
    d,h=dims('Docking and disposal kit')
    g.hoop((0,0,6.42),d/2,.08,'silver')

def vehicles():
    g=Geometry()
    bus(g); lander(g); rack(g); ascent(g)
    for n,row in ROWS.items():
        assert g.instances[n]==row['count'], (n,g.instances[n],row['count'])
    return g

def fleet():
    g=Geometry()
    r=SHIP_D/2; h=SHIP_H
    for i,n in enumerate(['cargo','tanker','hls']):
        g.part(n,n+' reference hull')
        hull='white' if i==2 else 'alloy'
        pts=[(.08,.025),(r*.96,.025),(r,.08),(r,.68),(r*.99,.75),(r*.93,.82),
             (r*.81,.875),(r*.64,.922),(r*.43,.963),(r*.20,.99),(.10,1),(.06,.998)]
        g.profile((0,0,0),[(a,b*h) for a,b in pts],hull)
        for k in range(2,25):
            z=k*h*.028
            g.hoop((0,0,z),r*.999,.045,'grid',True)
        for j in range(6 if i<2 else 3):
            rad=1.90 if j%2 else 2.5
            p=xy(rad,j,6,0)
            g.profile(p,[(.65,0),(.41,1.1),(.24,1.55),(.3,1.88),(.22,1.88),(.18,1.50),(.55,0)],'dark')
        if n=='tanker':
            # Return fins as tapered closed profiles in Blender-facing XZ planes.
            for side in [-1,1]:
                for z,fh,fw in [(2,9,3.1),(34,5.6,2)]:
                    g.add('fin',(side,fh,fw),(side*r*.93,0,z),'rubber')
            for z in (21,22):
                g.cyl((r*.9,0,z),.52,1.0,'silver',(0,90,0))
            # Schematic return-side TPS acreage
            g.add('halfskin',(r+.03,.61*h),(0,0,.39*h),'rubber',(0,0,155))
        else:
            for j in range(6):
                p=xy(r*1.52,j,6,.15)
                g.rod(xy(r*.96,j,6,5.1),p,.18,'alloy')
                g.rod(xy(r,j,6,2.8,.15),p,.12,'dark')
                g.cyl(p,.6,.18,'dark')
            for dx in [-1.34,1.34]:
                g.rod((dx,-r-.22,2.5),(dx,-r-.22,.70*h),.10,'dark')
            g.box((0,-r-.38,.67*h if i==2 else .38*h),(3.24,1.21,.62),'gold')
            for k in range(8):
                p=xy(r*.99,k,8,.73*h,pi/8)
                g.box(p,(1.64,.17,.88),'glass',(0,0,k*45+112.5))
            if i==0:
                g.box((0,-r-.07,h*.56),(3.45,.15,7.1),'grid')
            else:
                g.hoop((0,0,h*.82),r*.93,.22,'glass')
                g.cyl((0,0,h-.22),.75,.42,'dark')
    g.part('package','Folded collector allocation')
    a,b,h=PACKAGE
    for k in range(COL['transmitter_count']):
        col=k%2;row=k//2%5;tier=k//10
        at=(-a/2+(col+.5)*PACK_PITCH[0],-b/2+(row+.5)*PACK_PITCH[1],(tier+.5)*PACK_PITCH[2])
        g.box(at,TERMINAL,('blue','white','gold')[tier%3])
    for i in range(TIER_COUNT):
        g.box((a/2-PACK_PITCH[0]/2,0,(i+.5)*PACK_PITCH[2]),
              (PACK_PITCH[0]-.18,b-.18,PACK_PITCH[2]-.18),('foil','grid')[i%2])
    for x in (-a/2,a/2):
        for y in (-b/2,b/2):
            g.box((x,y,h/2),(.18,.18,h),'dark')
    for i in range(6):
        z=h*i/5
        for s in [-1,1]:
            g.box((0,s*b/2,z),(a,.15,.16),'gold')
            g.box((s*a/2,0,z),(.15,b,.16),'gold')
    g.part('human','Standing scale figure')
    g.sphere((0,0,HUMAN-.12),.12,'white')
    g.box((0,0,1.11),(.39,.21,.50),'amber')
    for s in [-1,1]:
        g.rod((s*.115,0,.89),(s*.16,.02,.05),.074,'white')
        g.rod((s*.19,0,1.30),(s*.27,-.05,.80),.050,'white')
    return g
