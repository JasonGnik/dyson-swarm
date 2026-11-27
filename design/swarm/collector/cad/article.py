"""Round 2 deployed configurations in metres. Drawing-only offsets are illustrative."""
from geometry import *

def roll(angle):
    return tf.rotation_matrix(radians(angle),(1,0,0))

def oriented(g,sub,p,angle=0,yaw=0):
    g.add_m(sub,pose(p,yaw)@roll(angle))

def tube(g,name,mat,a,b,r,bore=0):
    g.rod(name,mat,a,b,r,bore)

def route(g,name,mat,points,radius,solid=True):
    for a,b in zip(points,points[1:]):
        g.rod(name,mat,a,b,radius,step=solid)
    for p in points[1:-1]:
        g.sph(name+' elbow',mat,p,radius,step=False)

def hardware(g,name,p,size,mat='ti',ribs=5):
    equip(g,name,mat,p,size,ribs)

def bus(opened=False,industrial=False):
    g=Group('Flight bus, yoke and service equipment')
    a,b,h=HUB
    for z in [-h/2,h/2]:
        if z>0 and opened: continue
        frame(g,0,0,z,a,b,.055)
        g.box('Thermal shield','mli',(0,0,z),(a-.10,b-.10,.001))
        for dx in (-.45,-.15,.15,.45):
            g.box('Shield seam','kapton',(dx,0,z+.001),(0.008,b-.11,.002),False)
    # Open yoke with opposing bearings carried out to each wing axis.
    for sx in [-1,1]:
        for sy in [-1,1]:
            x,y=sx*(a/2-.03),sy*(b/2-.03)
            g.rod('Hub corner rail','al',(x,y,-h/2),(x,y,h/2),.033)
            for z in [-.17,.17]:
                g.rod('Yoke extension','carbon',(sx*.50,sy*b/2,z),(sx*.89,sy*YC,0),.035,step=False)
                g.rod('Yoke tie','ti',(sx*.86,sy*b/2,-z),(sx*.89,sy*YC,0),.021,step=False)
            g.rod('Cant bearing','ti',(sx*.82,sy*YC,0),(sx*1.,sy*YC,0),dims('Wing root gimbal and bearing')[0]/2,.174)
            motor=first('Cant motor encoder and fail-feather spring')
            hardware(g,'Spring and encoder',(sx*.9,sy*(YC-.28),-.03),motor,'trim',4)
            for s in (-1,1):
                d=dims('Deployment drums brakes and ratchets')
                g.rod('Payout drum','ti',(sx*.92,sy*YC+s*.36,-.16),(sx*.92,sy*YC+s*.36,.16),d[0]/2)
                for zz in (-.15,.15):
                    g.disc('Drum flange','al',(sx*.92,sy*YC+s*.36,zz),d[0]*.56,.014,step=False)
            for z in [-.34,.34]:
                g.rod('Grapple socket','ti',(x,y,z),(x+sx*.14,y,z),.04,.036)
    populate(g,opened,industrial)
    return g

def populate(g,opened,industrial=False):
    for sy in (-1,1):
        if not industrial:
            g.sph('Xenon pressure vessel','ti',(0,sy*.38,0),dims('Dual xenon bottles')[0]/2)
            g.disc('Tank neck','al',(0,sy*.38,.17),.040,.05)
            hardware(g,'Regulator manifold',(.08,sy*.38,.207),first('Regulator valves filters and sensors'),'trim',2)
        for sx in [-1,1]:
            x,y=sx*.48,sy*.39
            battery=metres('Battery modules') if industrial else [float(v) for v in re.findall(r'[0-9]+(?:\.[0-9]+)?',next(row['dims'] for row in E['parts'] if row['name']=='Battery modules'))[:3]]
            hardware(g,'Fused battery tray',(x,y,-.21),battery,'blue',7)
            if not industrial:
                hardware(g,'Power processing unit',(sx*.58,sy*.48,.06),dims('Electric propulsion head and processing unit')[2:5],'al',4)
                z=.20
                route(g,'48 V copper feeder','copper',[(x,y,-.13),(sx*.62,y,-.09),(sx*.63,sy*.60,-.09),(sx*.7,sy*.60,.12),(sx*.58,sy*.48,.12)],.011)
                route(g,'Xenon feed','fluid',[(.08,sy*.38,z),(.08,sy*.54,z),(sx*.25,sy*.61,z),(sx*.70,sy*.61,.08),(sx*.75,sy*.58,0)],.005)
                start=np.array((sx*.75,sy*.58,0)); vec=np.array((sx*.88,sy*.47,-.09))
                head_d,head_l=first('Electric propulsion head and processing unit',2)
                g.rod('Electric thruster body','carbon',start,start+head_l*vec,head_d/2)
                g.rod('Discharge collar','ti',start+.21*vec,start+.255*vec,.076,.057)
                for rr in (.027,.044,.053):
                    g.rod('Exit grid ring','copper',start+.251*vec,start+.252*vec,rr,rr-.002,False)
            p=np.array((sx*.19,sy*.135,-.046));axis=np.array((sx*.6,sy*.57,.56))
            wh,wd=metres('Wheel motor and rotor',2)
            g.rod('Skew reaction wheel','ti',p,p+axis*wd,wh/2)
        hardware(g,'Isolated battery converter',(.26,sy*.11,.19),first('Isolated battery boost and 48 V rails'),'pcb',2)
        g.rod('Baffled star camera','black',(0,sy*.66,.29),(0,sy*.83,.32),.0475,.035)
        g.rod('Crosslink shutter','port',(sy*.70,.1,-.03),(sy*.94,.1,-.03),.070,.052)
    for j in range(3):
        hardware(g,'Supervision computer',(-.41,.08*(j-1),.22+.065*(j-1)),first('Flight and power supervision computer'),'pcb',1)
    for sy in (-1,1):
        hardware(g,'Inertial unit and clock',(-.30,sy*.18,-.12),metres('IMU and holdover clock'),'al',3)
    for i in range(6):
        hardware(g,'Rail isolator',((i%3-1)*.235,(-1 if i<3 else 1)*.24,-.34),first('1 kV rail isolators and bus bars'),'ceramic',0)
    for sy in (-1,1):
        g.rod('Interlocked source port','al',(0,sy*.65,-.20),(0,sy*.76,-.20),.07,.050)
    for sx in (-1,1):
        for sy in (-1,1):
            for z in (-.36,.36):
                g.box('Sun head','port',(sx*.75,sy*.61,z),metres('Sun head'))

def stage():
    g=Group('Wing MPPT station')
    for sign in (-1,1):
        x=sign*.11
        fin=first('MPPT radiating fins')
        g.box('Edge-on Al fin','rad',(0,x,-.30),(fin[0],fin[2]/1000,fin[1]))
        g.box('Graphite laminate','black',(0,x+sign*.001,-.30),(fin[0],.0008,fin[1]))
    g.box('Cold spreader','al',(0,0,-.067),first('MPPT cold spreaders'))
    hardware(g,'Isolated MPPT',(0,0,-.100),first('Wing quadrant MPPT power stages'),'blue',5)
    return g

def wing(tech='Si',explode=False):
    g=Group(tech+' solar wing')
    boom,diam,wall=first('Wing longitudinal tube segments')
    nseg=round(L/boom)
    for sy in (-1,1):
        y=sy*W/2
        for j in range(nseg):
            g.rod('Longitudinal CFRP tube','carbon',(j*boom,y,0),((j+1)*boom,y,0),diam/2000,diam/2000-wall/1000)
            g.rod('Keyed split sleeve','ti',(j*boom,y,0),(j*boom+SLEEVE_LEN,y,0),SLEEVE_OD/2,SLEEVE_OD/2-SLEEVE_WALL)
        g.rod('Perimeter stay','ti',(0,y-sy*.065,-.025),(L,y-sy*.065,-.025),.0015)
    for sy in (-1,1):
        for x in (.09,L-.09):
            hardware(g,'Tension take-up',(x,sy*(W/2-.10),-.07),metres('Spring takeup and load cell'),'ti',1)
    st=stage()
    for j in range(round(L/CL)+1):
        x=j*CL
        g.rod('Transverse batten','carbon',(x,-W/2,-.040),(x,W/2,-.040),BATTEN_OD_MM/2000,(BATTEN_OD_MM/2-BATTEN_WALL_MM)/1000)
        g.rod('Cross tie','carbon',(x+.025,-W/2,-.023),(x+.025,W/2,-.023),.001)
        if j==round(L/CL): continue
        g.add(st,(x+CL/2,0,-1.35 if explode else 0))
        for k in range(round(W/CW)):
            y=(k+.5)*CW-W/2
            z=2.1+.12*j if explode else .018
            # A single cassette proxy represents its physical cell/bond/carrier stack.
            layers=physical_layers(tech)
            g.box('Cassette laminate envelope','pv' if tech=='Si' else 'gaas',(x+CL/2,y,z),(CL,CW,sum(layers.values())))
            for seam in range(1,8):
                g.box('Bridged fold seam','kapton',(x+seam*CL/8,y,z+.00030),(.015,CW-.003,.00012),False)
            g.box('Strip boundary','ti',(x+CL/2,y-CW/2+.004,z+.00031),(CL,.008,.0002),False)
            # Two zigzag copper bridges carry current across each neutral axis.
            for edge in [-1,1]:
                g.box('Cassette edge bus','trim',(x+CL/2,y+edge*(CW/2-.011),z+.00035),(CL,.004,.00018),False)
            g.box('Cassette end clamp','trim',(x+.022,y,z+.001),(.041,CW-.03,.008),False)
            g.box('Edge jumper','pcb',(x+.041,y+CW*.42,z+.012),(.045,.025,.012),False)
        g.rod('Trunk pair positive','copper',(x,-.11,-.053),(x+CL,-.11,-.053),.005)
        g.rod('Trunk pair negative','blue',(x,.11,-.053),(x+CL,.11,-.053),.005)
    for x in [.32,L-.32]:
        for sy in [-1,1]:
            g.box('Reflectance control patch','trim',(x,sy*(W/2-.31),.025),first('Variable reflectance trim patches'))
    return g

def physical_layers(tech):
    return dict(glass=dims('Segmented cover slips')[2]/1000,
                active=dims('Diced active cells')[2 if tech=='Si' else 3]*1e-6,
                bond=dims('Cell bond pads')[2]/1000,carrier=dims('Blanket carrier')[2]*1e-6,
                emitter=dims('Rear dielectric emitter')[2]*1e-6)

def leaf():
    g=Group('Compute leaf')
    tile=first('Radiating tile faceplate')
    for j in range(LEAF_COLS):
        for k in range(LEAF_ROWS):
            y,z=(j+.5)*TILE_SIDE,(k+.5-LEAF_ROWS/2)*TILE_SIDE
            g.box('Radiating faceplate','rad',(0,y,z),(tile[2],tile[0],tile[1]))
            # Board grid and population reproduced procedurally in the finish;
            # open-sided trim and two rails give the tile actual depth.
            for side in (-1,1):
                g.box('Keyed tile clip','ti',(.012,y+side*.494,z),(.020,.012,1),False)
            for side in (-1,1):
                g.box('Tile transverse rib','ti',(.010,y,z+side*.493),(.020,1,.014),False)
                g.box('Rear finish joint','al',(-.002,y,z+side*.497),(.002,1,.006),False)
            g.box('Electronics population map','pcb',(.022,y,z),(.001,.98,.98),False)
    for z in [-2.94,0,2.94]:
        for j in range(7):
            g.rod('Leaf backbone','carbon',(-.045,j*13/7,z),(-.045,(j+1)*13/7,z),.035,.034)
    for z in [-.13,.13]:
        g.box('48 V insulated trunk','copper',(.045,6.5,z),(.025,13,.026))
    for j in range(count('Regulated 1 kV to 48 V converter')//2):
        z=(j-1.5)*1.25
        hardware(g,'Data switch',(.12,.17,z+.23),first('Data switch and optical connector'),'black',1)
        hardware(g,'Endpoint DC converter',(.15,.38,z),first('Regulated 1 kV to 48 V converter'),'blue',6)
        g.box('Endpoint radiator','black',(.36,.5,z),(.003,1,1))
    return g

def article(tech='Si',host=False,explode=False):
    g=Group(tech+' generator'+(' with compute host' if host else ''))
    industrial=tech=='Si'
    g.add(bus(industrial=industrial))
    if industrial:
        add_control(g,explode)
    w=wing(tech,explode)
    for sx in [-1,1]:
        for sy in [-1,1]:
            orient=0 if sx>0 else 180
            oriented(g,w,(sx*(XROOT+(1.3 if explode else 0)),sy*(YC+(1.8 if explode else 0)),0),
                     sy*(CANT if tech=='Si' else 0),orient)
    if host:
        add_host_root(g)
        sub=leaf()
        for sign in [-1,1]:
            g.add(sub,(0,sign*(1+(4 if explode else 0)),0),0 if sign>0 else 180)
    return g

def add_host_root(g):
    for sign in (-1,1):
        hardware(g,'Protected root disconnect',(.17,sign*.79,-.19),first('Rack protected disconnect'),'al',3)
        route(g,'Root feeder pair sleeve','blue',[(.16,sign*.74,-.14),(.28,sign*.77,-.14),(.28,sign*1.07,-.23),(.16,sign*1.21,-.23)],.012)
        for z in [-.44,.44]:
            hardware(g,'Leaf hinge',(0,sign*.88,z),first('Leaf root hinge and service actuator'),'ti',2)

def vane():
    g=Group('Gimballed photon vane')
    side=VANE_SIDE;r=side/2
    g.box('Reflective Al foil','silver',(0,0,0),(side,side,dims('Vane reflective foil')[2]*1e-6))
    g.box('Back emitter','carbon',(0,0,-.000009),(side,side,6e-6))
    edge=dims('Vane edge rails');bat=dims('Vane radial battens')
    for s in [-1,1]:
        g.rod('Sliding perimeter rail','al',(-r,s*r,0),(r,s*r,0),edge[1]/2000,(edge[1]/2-edge[2])/1000)
        g.rod('Sliding perimeter rail','al',(s*r,-r,0),(s*r,r,0),edge[1]/2000,(edge[1]/2-edge[2])/1000)
        for t in (-1,1):
            g.rod('Vane radial batten','ti',(0,0,-.031),(s*r,t*r,-.010),.008,.00765)
            g.rod('Quadrant seam','trim',(0,0,.002),(s*r,t*r,.002),.005,step=False)
    hardware(g,'Vane two-axis yoke',(0,0,-.10),dims('Vane root azimuth and elevation set')[-3:],'ti',2)
    hardware(g,'Sun-angle resolver',(0,.145,-.10),metres('Vane tip driver and sun-angle resolver'),'pcb',2)
    return g

def pod(section=False):
    g=Group('Mg propulsion pod section' if section else 'Mg propulsion pod')
    hd,hl=metres('Mg propulsion head',2);cd,cl=metres('Solid feed cartridge housing',2)
    billet_d=dims('Magnesium feedstock')[0]/1000
    billet_l=dims('Magnesium feedstock')[2]/1000
    # Transverse stock/feed package sits behind the head on the mast.
    cp=(0,0,-.30);g.rod('Solid Mg stock','silver',(-billet_l/2,0,cp[2]),(billet_l/2,0,cp[2]),billet_d/2)
    bore=dims('Solid feed cartridge housing')[2]/2000
    cans=[(-cl/2,-cl*.38),(cl*.38,cl/2)] if section else [(-cl/2,cl/2)]
    for a,b in cans:g.rod('Mg cartridge housing','ti',(a,0,cp[2]),(b,0,cp[2]),cd/2,bore)
    for s in [-1,1]:
        g.rod('Cartridge end seal','trim',(s*(cl/2+.002),0,cp[2]),(s*(cl/2+.018),0,cp[2]),cd*.51)
    hardware(g,'Metering shutter',(.24,0,-.13),metres('Heater shutter and feed drive'),'trim',5)
    hardware(g,'Isolated 1 kV processor',(0,.18,-.33),metres('Power processor and isolation'),'blue',7)
    gd,gh=metres('Pod balancing gimbal',2)
    g.disc('Outward gimbal collar','ti',(0,0,-.10),gd/2,gh,hd*.49)
    g.disc('Discharge yoke','carbon',(0,0,0),hd/2,hl,hd*.29)
    for k in range(4):
        a=k*np.pi/2;er,eh=metres('Dry electron emitter insert',2)
        g.disc('Dry emitter','trim',(.064*cos(a),.064*sin(a),.09),er/2,eh)
    for r in [.052,.069,.084]:
        g.disc('Channel lip','copper',(0,0,.092),r,.004,r-.003)
    wide,long,th=first('Pod radiator petals')
    tube=dims('Sealed Ti water heat pipe and wick');strap=first('Pod solid spreader straps')
    for k in range(4):
        fin=Group('Emissive petal')
        fin.box('Radiator skin','rad',(.22+long/2,0,-.30),(long,wide,th/1000))
        fin.box('Graphite spreader','black',(.22+strap[1]/2,0,-.296),(strap[1],strap[0],strap[2]/1000))
        for s in [-1,1]:
            fin.rod('Sealed Ti water heat pipe','ti',(.12,s*.13,-.29),(.12+tube[0],s*.13,-.29),tube[1]/2000)
            fin.box('Petal root cleat','trim',(.24,s*.14,-.28),(.07,.09,.016))
        g.add(fin,yaw=k*90)
    return g

def add_control(g,exploded=False,lod=False):
    foil=vane()
    for sx in [-1,1]:
        for sy in [-1,1]:
            for j,offset in enumerate(VANE_Y):
                x,y=sx*VANE_CX,sy*offset
                tip=(sx*XTIP,sy*(YMAX if j==0 else YC),0)
                if not lod:
                    route(g,'Bent vane outrigger','al',[tip,(sx*(XTIP+1.12),(y+tip[1])/2,-.21),(x,y,-.1)],.022)
                oriented(g,foil,(x,y,0),sy*(45 if j else -45))
    for s in [-1,1]:
        l,d,t=MAST
        g.rod('Telescoping axial mast','al',(0,0,0),(0,0,s*l),d/2000,(d/2-t)/1000)
        if lod:continue
        for j in range(1,6):
            g.disc('Mast locking collar','ti',(0,0,s*(j-.2)*l/5),d*.00056,.055)
        route(g,'1 kV pod feeder','copper',[(.15,s*.22,0),(.062,0,s*.55),(.062,0,s*(l-.44)),(.12,0,s*(l-.30))],.006)
        oriented(g,pod(),(0,0,s*(l+(.9 if exploded else 0))),0 if s>0 else 180)
