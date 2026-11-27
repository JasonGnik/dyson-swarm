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

def public_ships():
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
    g.part('human','Standing scale figure')
    g.sphere((0,0,HUMAN-.12),.12,'white')
    g.box((0,0,1.11),(.39,.21,.50),'amber')
    for s in [-1,1]:
        g.rod((s*.115,0,.89),(s*.16,.02,.05),.074,'white')
        g.rod((s*.19,0,1.30),(s*.27,-.05,.80),.050,'white')
    # Depot occupies the same provider hull envelope; no atmospheric fins.
    depot=[(group,name,kind,size,at,mat,rot,fine) for group,name,kind,size,at,mat,rot,fine in g.items
           if group=='cargo' and kind in ('profile','torus')]
    g.items.extend(('depot',name,kind,size,at,mat,rot,fine) for _,name,kind,size,at,mat,rot,fine in depot)
    g.part('depot','transfer trunk')
    for dx in (-.36,.36):
        g.rod((dx,-SHIP_D/2,SHIP_H*.46),(dx,-SHIP_D/2-1.6,SHIP_H*.46),.18,'copper')
    height,fair=spec(r'([\d.]+) m reference Falcon 9; ([\d.]+) m OD fairing')
    standard,extended=spec(r'([\d.]+) m standard / ([\d.]+) m extended')
    for name,fh,ncores in [('falcon',standard,1),('heavy',extended,3)]:
        g.part(name,'launcher reference')
        for j in range(ncores):
            x=(j-1)*3.82 if ncores==3 else 0
            core=height-standard if x==0 else 43
            g.cyl((x,0,core/2),1.85,core,'white')
            g.cyl((x,0,core*.78),1.87,4,'dark')
            for k in range(4):g.rod((x+1.72,0,core*(.20+.15*k)),(x+1.72,0,core*(.23+.15*k)),.18,'alloy',True)
        g.profile((0,0,height-standard),[(.05,0),(1.83,0),(fair/2,fh*.14),(fair/2,fh*.65),(fair*.40,fh*.82),(.06,fh)],'white')
    g.part('orion','Orion exterior reference')
    g.profile((0,0,0),[(.08,0),(2.5,.40),(1.34,2.60),(.5,3.1),(.07,3.1)],'thermal')
    return g

def hex_sites(n,pitch):
    m=math.ceil(math.sqrt(n))+1
    pts=[((i+j*.5)*pitch,j*math.sqrt(3)/2*pitch) for i in range(-m,m+1) for j in range(-m,m+1)]
    pts=sorted(pts,key=lambda p:(round(p[0]**2+p[1]**2,6),atan2(p[1],p[0])))[:n]
    mx=sum(x for x,y in pts)/n;my=sum(y for x,y in pts)/n
    return [(x-mx,y-my) for x,y in pts]

def boxframe(g,c,size,gauge,mat='alloy',diagonal=True,fine=False):
    x,y,z=c;a,b,h=[v/2 for v in size]
    for i in (-1,1):
        for j in (-1,1):
            g.box((x+i*a,y+j*b,z),(gauge,gauge,2*h),mat,fine=fine)
            g.box((x,y+i*b,z+j*h),(2*a,gauge,gauge),mat,fine=fine)
            g.box((x+i*a,y,z+j*h),(gauge,2*b,gauge),mat,fine=fine)
        if diagonal:g.rod((x-a,y+i*b,z-h),(x+a,y+i*b,z+h),gauge*.40,'carbon',True)

def engine(g,p,d,h,disabled=False):
    x,y,z=p;r=d/2
    g.profile(p,[(r,0),(.94*r,.13*h),(.56*r,.36*h),(.29*r,.59*h),(.37*r,.72*h),
                 (.35*r,.84*h),(.24*r,.86*h),(.23*r,.58*h),(.50*r,.35*h),(.93*r,0)],'dark')
    g.cyl((x,y,z+.925*h),.4*r,.15*h,'amber' if disabled else 'alloy')
    for frac,rad in ((.10,.96),(.68,.355)):
        g.hoop((x,y,z+h*frac),r*rad,d*.018,'copper',True)

def pod(g,x,y,base,hydro,detail=False):
    od=HY_D if hydro else ST_D;length=HY_L if hydro else ST_L
    d1=OX_D if hydro else ST_D
    for j,(d,mat,z) in enumerate(((d1,'oxid' if hydro else 'copper',base+d1/2+.06),
                                  (od,'foil' if hydro else 'fuel',base+length-od/2-.06))):
        g.sphere((x,y,z),d/2,mat)
        g.hoop((x,y,z),d*.5,.026,'silver',True)
        g.cyl((x,y,z+d*.5),.108,.13,'alloy',fine=True)
    # External loads follow quadrant chords; thin cross-braces share the pod truss allocation.
    rc=od/2+.088
    for i in (-1,1):
        for j in (-1,1):
            ax=i*rc*cos(pi/6);ay=j*rc*sin(pi/6)
            xo=x+ax;yo=y+ay
            g.box((xo,yo,base+length/2),(.10,.10,length),'alloy')
            # Each short diagonal remains in the interstitial sector. A chord
            # from one opposite post to the other would cut the pressure sphere.
            for k in range(4):
                z0=base+k*length/4;z1=z0+length/4
                mid=(x+i*rc*cos(pi/4),y+j*rc*sin(pi/4),(z0+z1)/2)
                g.rod((xo,yo,z0),mid,.028,'carbon',True)
                g.rod(mid,(xo,yo,z1),.028,'carbon',True)
            for zz in (base,base+length):
                if i==1:g.rod((xo,yo,zz),(x-ax,yo,zz),.045,'alloy',True)
                if j==1:g.rod((xo,yo,zz),(xo,y-ay,zz),.045,'alloy',True)
    g.box((x+.40*od,y+.31*od,base+.46*length),(.22,.28,.35),'blue')
    g.rod((x+.38*od,y+.33*od,base+.12*length),(x+.38*od,y+.33*od,base+.85*length),.044,'copper',True)
    if not hydro:
        # Folded shield and compact cold-face stack at the interstage edge.
        g.box((x+.34*od,y+.34*od,base+.55*length),(.25,.38,.90),'foil',fine=True)
    if detail:
        # Section model exposes two tank acquisition screens, pipe branches and
        # a junction block. Their internal layout is an illustrative concept detail.
        for dd,zc in ((d1,base+d1/2+.06),(od,base+length-od/2-.06)):
            g.add('torus',(dd*.432,.024),(x,y+dd*.24,zc),'grid',(90,0,0))
            for j in (-1,0,1):
                g.rod((x+j*dd*.17,y+dd*.24,zc-dd*.33),(x+j*dd*.17,y+dd*.24,zc+dd*.33),.015,'silver')
        g.box((x+od*.37,.30,base+.44*length),(.25,.36,.34),'gold')
        for q in (.18,.79):
            g.rod((x+.15*od,.25,base+q*length),(x+.37*od,.30,base+.44*length),.049,'copper')
        for j in (-1,1):
            g.cyl((x+.43*od,y+.29*od+j*.17,base+.46*length),.085,.20,'copper',(90,0,0))
            g.hoop((x+.43*od,y+.29*od+j*.17,base+.46*length+.1),.065,.013,'gold',True)

STATION_Z=[]
STAGE_R=[]
z=0
for s in STAGES[:-1]:
    h=s['kind']=='hydrolox'; pitch=HY_P if h else ST_P
    pts=hex_sites(s['tank_pairs'],pitch)
    STATION_Z.append(z);STAGE_R.append(max(hypot(x,y) for x,y in pts)+(HY_D if h else ST_D)/2)
    z+=(HY_L+HY_EH if h else ST_L+ST_EH)+.65
STATION_Z.append(z)
CBASE=FLOOR+.20
HOLD=CARGO['hold_m']
# A diagonal sphere at R=4 m penetrates the corners of the stated clear well.
# Use the larger radius needed for a full rectangular keep-out plus 0.15 m.
LAND_R=max(LX,math.hypot(HOLD[0]/2,HOLD[1]/2)+ST_D/2+.15)
STAGE_R.append(HAND['stability_half_foot_base_m']+1)
def stacked():
    g=Geometry()
    for i,(s,z0,r) in enumerate(zip(STAGES[:-1],STATION_Z,STAGE_R)):
        tag=f's{i+1}';h=s['kind']=='hydrolox';p=HY_P if h else ST_P
        od,ell,ed,eh=(HY_D,HY_L,HY_ED,HY_EH) if h else (ST_D,ST_L,ST_ED,ST_EH)
        layer=z0+eh+.25
        pts=hex_sites(s['tank_pairs'],p)
        for k,(x,y) in enumerate(pts):
            g.part(tag,s['kind']+' tandem pod')
            pod(g,x,y,layer,h)
            # Neighbor clips distributed across the actual close-packed pattern.
            for xx,yy in pts[:k]:
                if abs(hypot(xx-x,yy-y)-p)<.001:
                    for z1 in (layer+.05,layer+ell-.05):
                        g.rod((x,y,z1),(xx,yy,z1),.065,'alloy',True)
        eng_pitch=p*math.sqrt(s['tank_pairs']/s['engines'])*.94
        for x,y in hex_sites(s['engines'],eng_pitch):
            g.part(tag,s['kind']+' engine island');engine(g,(x,y,z0),ed,eh)
        g.part(tag,'separation interface')
        # Local attachment rings and radial ties at the interfaces, all open-frame.
        for zz in (layer,layer+ell):
            g.hoop((0,0,zz),r*.83,.095,'alloy')
            for k in range(12):
                g.rod(xy(r*.24,k,12,zz),xy(r*.88,k,12,zz),.055,'alloy')
        # Interstage diagonal struts pass from the upper perimeter of the spent
        # layer to the flange above the next nozzle plane. They leave with the spent layer.
        next_r=STAGE_R[i+1]*.83 if i<5 else LAND_R
        next_h=(HY_EH if i<2 else ST_EH)+.25 if i<5 else 1.38
        for k in range(12):
            lower=xy(r*.83,k,12,layer+ell)
            upper_z=STATION_Z[i+1]+next_h
            g.rod(lower,xy(next_r,k,12,upper_z),.095,'alloy')
            g.rod(lower,xy(next_r,k+1,12,upper_z),.067,'carbon')
        g.part(tag,'stage controls and folded service wings')
        for k in (-1,1):
            g.box((k*.38,-r*.82,layer+ell*.55),(.45,.35,.18),'dark')
            g.box((k*.75,-r*.83,layer+ell*.35),(.15,.8,1.0),'cell')
        g.box((0,-r*.84,layer+ell*.55),(.9,.6,.55),'blue')
    return g

def cargo_item(g,row,c,xtra=False):
    a,b,h=row['size_m'];x,y,z=c;n=row['name'];g.part('cargo',n)
    color='blue' if 'mill' in n or 'cabinet' in n else 'foil' if 'optical' in n else 'silver' if 'stock' in n else 'white'
    g.box((x,y,z),(a*.98,b*.98,h*.96),color)
    g.box((x,y,z-h*.45),(a,b,h*.10),'dark')
    if 'mill' in n or 'press' in n or 'cabinet' in n:
        g.box((x,y-b*.493,z+h*.10),(a*.65,.012,h*.46),'glass',fine=True)
        g.box((x+a*.40,y-b*.495,z),(a*.08,.016,h*.70),'dark',fine=True)
    for k in (-1,1):
        g.box((x+k*a*.38,y,z+h*.48),(.032,b*.97,.015),'gold',fine=True)

def lander(landed=False):
    g=Geometry();s=STAGES[-1]
    for i in range(s['tank_pairs']):
        x,y,_=xy(LAND_R,i,s['tank_pairs'],0,pi/8)
        g.part('landtank','lander storable pair');pod(g,x,y,1.37,False)
    for i in range(s['engines']):
        x,y,_=xy(LAND_R-.38,i,s['engines'],0)
        g.part('landengine','descent engine');engine(g,(x,y,.18),ST_ED,ST_EH)
    g.part('platform','upper and lower load rails')
    for z1 in (1.38,3.32,5.83):
        g.hoop((0,0,z1),LAND_R,.09,'alloy')
        for i in range(8):g.rod(xy(LAND_R,i,8,z1,pi/8),xy(2.3,i,8,z1,pi/8),.063,'dark',True)
    g.part('platform','shipping base frame')
    boxframe(g,(0,0,FLOOR),(*HOLD[:2],.40),.11)
    g.box((0,0,CBASE-.04),(HOLD[0],HOLD[1],.078),'alloy')
    for i in range(count('outrigger/leveler')):
        g.part('gear','outrigger and pad')
        a=2*pi*i/6
        end=xy(HAND['stability_half_foot_base_m'] if landed else LAND_R+.58,i,6,.12 if landed else 1.10)
        g.rod(xy(LAND_R+.05,i,6,3.1),end,.14,'silver')
        g.rod(xy(LAND_R+.05,i,6,3.1),xy((end[0]**2+end[1]**2)**.5-.36,i,6,end[2]+.90),.18,'carbon')
        g.rod(xy(LAND_R-.1,i,6,2.12,.16),end,.075,'alloy')
        g.cyl(end,dim('outrigger/leveler')[1]/2,.15,'gold')
    order=CARGO['removal_order']
    for i,row in enumerate(CARGO['useful_equipment_layout']):
        size=row['size_m'];off=(-HOLD[0]/2,-HOLD[1]/2,CBASE)
        c=tuple(a+b/2+j for a,b,j in zip(row['corner_m'],size,off))
        if landed and row['name'] in order[:order.index('drive cabinet and converter 1')+1]:
            j=order.index(row['name']);c=(-6.7-(j%3)*2.9,-5+(j//3)*2.5,size[2]/2+.09)
        cargo_item(g,row,c)
    for i in range(6):
        g.part('platform','adjustable restraint')
        g.box(((-1)**i*HOLD[0]/2,(i//2-1)*1.40,CBASE+.11),(.07,1.2,.19),'gold')
    # Cabinet occupies an independent side bay over the +Y pod tops.
    cab=(0,4.72,7.2)
    g.part('cabinet','insulated cabinet')
    a,b,h=dim('insulated keep-alive cabinet')
    boxframe(g,cab,(a,b,h),.092)
    for side in (-1,1):
        g.box((side*(a/2-.04),cab[1],cab[2]),(.08,b,h),'foil')
        g.box((0,cab[1],cab[2]+side*(h/2-.04)),(a,b,.08),'silver')
    g.box((0,cab[1]+b/2,cab[2]),(a,.08,h),'white')
    if not landed:g.box((0,cab[1]-b/2,cab[2]),(a,.06,h),'white')
    for i in range(count('dark battery drawers')):
        g.part('drawers','dark battery drawer')
        sz=dim('dark battery drawers')
        c=((i%4-1.5)*.90,cab[1]+(i//4%2-.5)*1.15,cab[2]+(i//8-1.5)*.48)
        g.box(c,sz,'blue')
        g.box((c[0],c[1]-sz[1]/2,c[2]),(.31,.04,.07),'copper',fine=True)
    for i in range(2):
        sign=(-1)**i
        g.part('cranes','independent hoist')
        x=sign*3.15;y=sign*1.90
        g.cyl((x,y,6.38),.34,1.25,'alloy')
        g.cyl((x,y,7),.44,.22,'amber')
        tip=(x+(-6 if landed else 0),y+(2.9*sign if landed else 3.3*sign),7+(3.3 if landed else .6))
        g.rod((x,y,7),tip,.18,'gold')
        g.rod((x,y,7.45),tip,.066,'dark')
        g.rod(tip,(tip[0],tip[1],tip[2]-(2.2 if landed else .35)),.028,'carbon',True)
        for n,z in [('inverter and umbilical',6.35),('deck sensors and lights',7.75)]:
            g.part('cranes',n);g.box((x,y+.6,z),dim(n), 'dark')
    for i in range(4):
        a=2*pi*i/4+pi/4
        g.part('arrays','surface array')
        if landed:
            x,y=10.7*cos(a),10.7*sin(a)
            g.box((x,y,2.75),(6,8,.035),'cell',(0,0,45+i*90))
            g.rod((4.9*cos(a),4.9*sin(a),3.3),(x,y,2.75),.12,'alloy')
            for j in range(1,8):
                off=(j-4);g.box((x-off*sin(a),y+off*cos(a),2.78),(6,.025,.018),'pvtrace',(0,0,45+i*90),True)
        else:g.box((4.35*cos(a),4.35*sin(a),6.31),dim('array and deployment')[-3:],'cell')
    return g

def station():
    g=Geometry();g.part('berth','orbital assembly truss')
    boxframe(g,(0,0,0),(12,3,3),.16)
    for side in (-1,1):
        g.part('berth','berth collar')
        g.hoop((side*5,0,1.65),1.37,.15,'alloy')
        g.part('arms','assembly manipulator')
        a=(side*4,0,1.6);b=(side*6,-2.8,5);c=(side*4,-5.4,8.3)
        g.rod(a,b,.25,'gold');g.rod(b,c,.19,'alloy');g.sphere(b,.37,'dark')
        g.part('berth','station metrology and utility')
        g.box((side*3,0,0),(2.1,2.15,1.74),'foil')
    # 189 independent cold channels. Tiled areas are aggregated into two banks.
    nh=sum(s['tank_pairs'] for s in STAGES if s['kind']=='hydrolox')
    for i in range(nh):
        bank=(-1)**i;j=i//2
        x=(j%10-4.5)*2.1;y=bank*(4.2+(j//10)*5.15)
        g.part('stationpv','refrigeration PV patch')
        g.box((x,y,-1.62),(2,5,.04),'cell')
        g.box((x,y,-1.58),(.026,5,.022),'pvtrace',fine=True)
        g.part('stationrad','refrigeration cold face')
        g.box((x,y,-2.04),(2,2,.045),'thermal')
        g.part('cold','coldhead and drive')
        g.box(((j%10-4.5)*.45,bank*(.24+(j//10)*.16),1.72),(.38,.13,.17),'blue')
    for s in (-1,1):
        for x in (-8,0,8):
            g.rod((x,s*1.5,-1.75),(x,s*53,-1.75),.12,'alloy')
        g.rod((-8,s*2,-1.75),(8,s*2,-1.75),.12,'alloy')
    return g

def generator(lane=True,stand=3):
    g=Geometry();g.part('solar','source hub')
    g.box((0,0,0),(1.6,1.4,.95),'foil')
    for side in (-1,1):
        for sign in (-1,1):
            yc=sign*(.75+WING_W/2)
            g.part('solar','feather drive')
            g.rod((side*.74,0,0),(side*1.05,yc,0),.083,'alloy')
            for j in range(5):
                for k in range(5):
                    g.part('solar','PV cassette')
                    a=WING_L/5;b=WING_W/5
                    x=side*(1.05+(j+.5)*a);y=yc+(k-2)*b
                    g.box((x,y,0),(a-.025,b-.023,.029),'cell')
                    for e in range(1,8):g.box((x+(e-4)*a/8,y,.018),(.015,b-.05,.006),'pvtrace',fine=True)
                    g.box((x,y,.017),(a-.025,.014,.006),'pvtrace',fine=True)
                g.rod((side*(1.05+j*a),yc-WING_W/2,-.025),(side*(1.05+j*a),yc+WING_W/2,-.025),.037,'gold',True)
            for k in (-1,1):
                g.rod((side*1.05,yc+k*WING_W/2,-.04),(side*(1.05+WING_L),yc+k*WING_W/2,-.04),.046,'alloy')
    # Rack hangs along -Y. Two parallel 12-bay ladders in the YZ plane, with
    # radiating normals +/-X. Axial spacing from PV via insulated -Z standoff.
    g.part('feeder','root feeder and mechanical standoffs')
    if stand>3:
        # BEAM's feeder is additional to the host's protected 3 m root.
        for j in range(round(stand/2)+1):
            z=-.48-j*2
            pts=[xy(1/math.sqrt(3),k,3,z,pi/2) for k in range(3)]
            g.part('standoff','feeder truss node')
            for k in range(3):
                a=pts[k];b=pts[(k+1)%3];g.rod(a,b,.0125,'alloy')
                if j<round(stand/2):
                    g.rod(a,(a[0],a[1],z-2),.02,'alloy')
                    g.rod(a,(b[0],b[1],z-2),.0125,'carbon')
        for sign in (-1,1):
            g.rod((sign*.32,-.37,-.48),(sign*.32,-.37,-.48-stand),.0085,'copper')
        for z in (-.48,-.48-stand):
            g.box((0,0,z),(.7,1.2,.035),'alloy')
            for k in range(4):g.box(((k%2-.5)*.31,(k//2-.5)*.42,z-.08),(.28,.40,.11),'blue')
    extension=stand if stand>3 else 0
    stand=3+extension
    for sign in (-1,1):
        g.rod((sign*.40,0,-.48-extension),(sign*.40,0,-.48-stand),.055,'alloy')
        g.rod((sign*.26,0,-.48-extension),(sign*.26,0,-.48-stand),.027,'copper',True)
    base=-.52-stand
    for sign in (-1,1):
        for j in range(12):
            g.part('customer','compute bay')
            y=sign*(j+.5)*2; z=base-2
            g.box((0,y,z),(.024,2-.012,4),'thermal')
            for k in range(8):
                g.rod((.018,y-.96,z+(k-3.5)*.49),(.018,y+.96,z+(k-3.5)*.49),.012,'grid',True)
            g.box((.08,y,z+.85),(.12,.66,.44),'blue')
            g.box((.17,y,z+.48),(.06,.22,.15),'gold',fine=True)
            for k in range(4):
                g.part('cards','replaceable compute card')
                g.box((.16,y+(k%2-.5)*.31,z+.85+(k//2-.5)*.19),(.024,.28,.18),'carbon')
        for z in (base,base-4):
            g.rod((0,0,z),(0,sign*24,z),.04,'alloy')
    for i,n in enumerate(('exchange manipulator and tool dock','spares locker and fasteners','mate spine and isolation bracket','service radio and tracking','service radio and tracking')):
        g.part('service',n);sz=dim(n)
        g.box((1.1,.58*(i-2),base+.20),sz[:3],'gold' if i==0 else 'blue')
    g.part('pack','retained shipping rails')
    for i in range(4 if lane else 3):
        boxframe(g,(2.3+i*.21,0,base-2),(.17,1.7,3.4),.047,'carbon',False)
    if lane:
        podg=sep()
        return combine(g,podg,(0,-1.9,base-5.65))
    g.part('leo','orbit and retirement kit')
    g.sphere((0,-.3,base-.7),.26,'carbon')
    g.cyl((0,-.3,base-1.15),.20,.42,'dark')
    for i in range(6):
        g.part('leo','eclipse battery');g.box((.43,(i-2.5)*.25,base-.40),(.25,.22,.16),'blue')
    return g

def sep():
    g=Geometry(); w,d,h=dim('pod truss and harness')
    g.part('pod','gimballed pod and yoke');boxframe(g,(0,0,0),(w,d,h),.09)
    for sign in (-1,1):
        g.rod((sign*w/2,0,.5),(sign*.83,0,1.45),.105,'alloy')
    g.cyl((0,0,1.44),.55,.20,'gold',(0,90,0))
    n='gridded ion assembly';dd,hh=dim(n)
    for i in range(count(n)):
        x=(i%5-2)*.56+(i//5%2)*.12;y=(i//5-1)*.57
        g.part('pod',n);g.cyl((x,y,-h/2-hh/2),dd/2,hh,'dark')
        g.hoop((x,y,-h/2-hh),dd*.46,.025,'copper',True)
        g.cyl((x,y,-h/2-hh-.002),dd*.41,.012,'grid',fine=True)
        g.part('pod','power processor and isolator');g.box((x,y,-.29),dim('power processor and isolator'),'silver')
    for i in range(count('Xe pressure sphere')):
        x=(i%3-1)*1.02;y=(i//3-.5)*1.02
        g.part('pod','xenon bottle');g.sphere((x,y,.32),dim('Xe pressure sphere')[0]/2,'carbon')
        g.hoop((x,y,.32),.48,.027,'silver',True)
    for sign in (-1,1):
        g.part('pod','pump, hinge and regulator');g.box((sign*w*.48,0,0),dim('radiator root pump and hinge'),'blue')
        g.box((sign*.85,.99,.13),dim('gas regulator and plumbing'),'gold')
        for j in range(3):
            g.part('fins','radiator leaf')
            x=sign*(w/2+1+2.05*j)
            g.box((x,0,.01),(2,.025,3),'thermal')
            for k in range(7):g.rod((x-.94,.02,(k-3)*.43),(x+.94,.02,(k-3)*.43),.012,'grid',True)
            g.rod((x-.99,0,1.53),(x+.99,0,1.53),.043,'alloy')
    return g

def combine(original,other,offset,rename=None):
    for group,name,kind,size,at,mat,rot,fine in other.items:
        original.items.append(((rename or {}).get(group,group),name,kind,size,tuple(a+b for a,b in zip(at,offset)),mat,rot,fine))
    for n,c in other.instances.items():original.instances[n]+=c
    return original

def packed():
    g=Geometry();w,d,h=CARGO['paired_flight_pack_m']
    for i in range(8):
        g.part('pack','service crate' if i>=6 else 'generator and host crate')
        x=(i%2-.5)*w/2;z=(i//2+.5)*h/4
        g.box((x,0,z),(w/2-.10,d-.1,h/4-.12),'foil' if i<6 else 'blue')
        boxframe(g,(x,0,z),(w/2-.046,d-.046,h/4-.046),.046)
    return g

def export_port():
    g=Geometry()
    for i in range(20):
        x,y=(i%5-2)*2.02,(i//5-1.5)*2.02
        g.part('pad','refractory deck and leveler');g.box((x,y,.23),(2,2,.12),'dark')
        g.cyl((x,y,.12),.17,.24,'alloy')
    for s in (-1,1):
        g.part('gas','clean transfer skid');g.box((s*3.3,2,1),(2,1,1.4),'blue')
        g.part('gas','coldhead and insulated dewar');g.cyl((s*3.4,-2,1.68),.90,2.8,'silver')
        g.part('gas','navigation unit');g.box((s*4.2,3.1,1),(.8,.8,.8),'white')
        for j in (-1,1):
            g.part('portpv','surface power wing')
            x,y=s*8.4,j*3.1;g.box((x,y,3.4),(8,5,.045),'cell')
            g.rod((s*3.6,y,2),(x,y,3.4),.12,'alloy')
    g.part('gas','oxygen cleaning and sampling');g.box((0,3,1.30),(2.2,1.8,2),'white')
    g.part('gas','inspection cabinets')
    for i in range(4):g.box(((i-1.5)*1.33,-3,1.02),(1.2,.8,1.4),'blue')
    g.part('gas','mobile clean crane');g.box((-4,-6.1,1.2),(6,2.5,2.4),'amber')
    g.rod((-4,-6,2.55),(-1,-3.5,6.1),.22,'alloy')
    g.part('gas','conditioner shade');g.cyl((0,2.8,4.1),3,.09,'foil')
    g.rod((0,2.8,2.3),(0,2.8,4.1),.11,'alloy')
    e=D['mercury_to_ring']['surface_chemical_exporter']
    for i in range(e['tank_pairs']):
        g.part('exporter','export hydrolox pod');pod(g,(i-.5)*HY_P,-13,HY_EH+.1,True)
    for i in range(e['engines']):
        g.part('exporter','export engine');engine(g,(0,-13,0),HY_ED,HY_EH)
    g.part('orbiter','receiving terminal')
    g.box((0,0,0),(3,2,2),'blue');g.hoop((0,0,1.15),2,.11,'silver')
    for s in (-1,1):
        g.rod((s*1.3,0,1),(s*3.3,1,2),.14,'alloy')
        g.rod((s*3.3,1,2),(s*4.7,-.4,3.0),.11,'gold')
        g.box((s*3.7,0,-.3),(4,2,.05),'cell')
    g.box((0,1.4,0),(1.2,.8,1.2),'white')
    return g

def rack_detail():
    g=Geometry();dims=dim('radiator core')
    g.part('rack','radiator and cold plate')
    g.box((0,0,.25),(dims[2],1.05,1.0),'thermal')
    for z in (-.20,.27,.73):
        g.rod((.02,-.52,z),(.02,.52,z),.014,'grid')
    g.part('rack','four-card vault')
    g.box((.12,0,.30),(.12,.66,.44),'dark')
    for k in range(4):
        y=(k%2-.5)*.35;z=.30+(k//2-.5)*.25
        offset=.45+.16*(k//2)
        g.part('board','spreader')
        g.box((offset-.06,y,z),(.0035,.28,.18),'copper')
        g.part('board','compute card')
        g.box((offset,y,z),(.024,.28,.18),'blue')
        for j in range(4):
            g.box((offset+.016,y+(j%2-.5)*.108,z+(j//2-.5)*.075),(.009,.070,.045),'carbon',fine=True)
        g.box((offset,y+.147,z),(.022,.014,.14),'gold',fine=True)
    g.part('rack','isolating converter');g.box((.11,.46,-.15),(.06,.22,.15),'gold')
    return g
