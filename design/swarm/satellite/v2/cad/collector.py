"""Installed vehicle, +Z Sun, +Y north compute leaf. Every purchased unit has a physical seat."""
from wings import *
from leaves import HOST, BUS, leaf
from equipment import CTRL,COM,PROP,wheel,vane,telescope,pod
THERM='Bus thermal control'; AV='Flight avionics'
def quilt():
    # A quilt square has four shallow facets and a folded edge. Offset identical profiles by
    # the physical Kapton gauge, giving an independent area x projected thickness stock bill.
    w=148; lift=6
    a=Wire.make_polygon([(-w/2,-w/2,0),(w/2,-w/2,0),(w/2,w/2,0),(-w/2,w/2,0)])
    b=Wire.make_polygon([(-6,-6,lift),(6,-6,lift),(6,6,lift),(-6,6,lift)])
    outer=Solid.make_loft([a,b],ruled=True)
    core=outer.moved(Pos(0,0,-.18))
    # include the skirt at the restrained perimeter down to the bus cover
    return stock(outer-core,(w*w+12**2+12*w)*lift/3-((w-136*.18/lift)**2+12**2+12*(w-136*.18/lift))*(lift-.18)/3)

@lru_cache(None)
def bus():
    g=Group('Octagonal flight bus and service decks',FRAME)
    holes=tuple((x,y,78) for x in (-490,490) for y in (-420,420))
    windows=tuple((x,y,200,130) for x in (-260,260) for y in (-300,300))
    deck=slab(1600,1500,3.2,200,holes,windows)
    for k,z in enumerate((-310,0,310)):
        g.put(f'deck{k}','Machined bus service deck','Al',deck,pose(z=z))
    for s in (-1,1):
        for t in (-1,1):
            x,y=s*654,t*629
            id=f'post{s}{t}'
            g.rod(id,'Main bus corner post','CFRP',(x,y,-310),(x,y,310),22,1.5,'deck0')
            for k in (1,2):g.link(id,f'deck{k}','deck seat')
            g.rod(f'brace{s}{t}','Diagonal flight bus brace','CFRP',(x,y,-308),(s*657,-t*628,308),13,1.1,'deck0')
            g.link(f'brace{s}{t}','deck2','frame')
    for s in (-1,1):
        # Large edge-on white sandwich skin and independent graphite takeoffs from every deck.
        g.put(f'skin{s}','Bus side radiating skin','Al',slab(1420,735,2,35),pose(s*815,0,0)@pose(rz=90)@pose(rx=90),style='radiator')
        for k,z in enumerate((-310,0,310)):
            g.put(f'strap{s}{k}','Bus deck thermal bridge','graphite',slab(66,120,7,3),pose(s*784,0,z+5.1),f'deck{k}','deck thermal')
            g.link(f'strap{s}{k}',f'skin{s}','deck thermal')
    # A pair of water heat pipes at each service level collects heat directly under the
    # installed equipment. End shoes bypass the long in-plane path through the deck skin.
    for level,z in enumerate((-310,0,310)):
        for sign in (-1,1):
            yy=sign*320
            shell=f'deckpipe{level}-{sign}'
            g.rod(shell,'Service deck heat pipe','Ti',(-812,yy,z-10.5),(812,yy,z-10.5),7.5,.5,None,'deck thermal')
            g.rod(shell+'-charge','Deck pipe liquid charge','water',(-810,yy,z-10.5),(810,yy,z-10.5),7,.36,shell,'thermal')
            for sx in (-1,1):
                k=f'condenser{level}{sign}{sx}'
                shape,v=slab(32,88,19,4)
                cut=ann(7.55,38)[0].moved(loc(pose(ry=90)))
                bond=k+'-interface'
                g.put(bond,'Condenser graphite interface','TIM',ann(7.55,32,7.5),pose(sx*799,yy,z-10.5,ry=90),shell,'deck thermal')
                g.put(k,'Deck pipe condenser shoe','Al',stock(shape-cut,v-32*math.pi*7.55**2),pose(sx*799,yy,z-10.5),bond,'deck thermal')
                g.link(k,f'skin{sx}','deck thermal')
                raw,vol=slab(445,302,6,8)
                grooved=raw-ann(7.55,447)[0].moved(loc(pose(z=-5.9,ry=90)))
                def segment(h):return 7.55**2*math.acos(h/7.55)-h*math.sqrt(7.55**2-h*h)
                stockvol=vol-445*segment(2.9)
                g.put(f'collector{level}{sign}{sx}','Equipment deck thermal doubler','graphite',stock(grooved,stockvol),pose(sx*496,yy,z-4.6),f'deck{level}','deck thermal')
                bond=f'collector-liner{level}{sign}{sx}'
                g.put(bond,'Deck pipe interface foil','TIM',ann(7.55,445,7.5),pose(sx*496,yy,z-10.5,ry=90),shell,'deck thermal')
                g.link(f'collector{level}{sign}{sx}',bond,'deck thermal')
    for j in range(4):
        s,t=[(-1,-1),(-1,1),(1,-1),(1,1)][j]
        # Machined wedge cradle under a true skew-wheel mount, with broad attached deck face.
        m=pose(s*480,t*290,1.6,rz=45+j*90); tilt=30
        wy=102; xh=101; height=wy*math.sin(math.radians(tilt))+4
        # Rear face includes an open service window along the wheel axis.
        height=66
        corners=[(-xh,-wy,0),(-xh,wy,0),(-xh,wy,height+wy*math.tan(math.radians(tilt))),(-xh,-wy,height-wy*math.tan(math.radians(tilt)))]
        raw=Solid.extrude(Face(Wire.make_polygon(corners)),(2*xh,0,0))
        window=slab(196,180,190)[0].moved(Pos(0,0,45))
        vol=2*xh*2*wy*height-196*180*height
        g.put(f'cradle{j}','Open wedge wheel cradle','Al',stock(raw-window,vol),m,'deck1')
        g.add(f'wheel{j}',wheel(),m@pose(z=height,rx=tilt),f'cradle{j}','foot','wheel mounting')
    for s in (-1,1):
        for typ,yy in ((True,-375),(False,375)):
            # Sight lines along Y, above the deck. Offset laterally clear of the compute leaf.
            name=('laser' if typ else 'tracker')+str(s)
            xx=s*(480 if typ else 230)
            xf=pose(xx,s*yy,400,rx=-90*s)
            g.put(name+'-bracket',('Telescope' if typ else 'Tracker')+' mounting standard','Al',slab(140,7,122,3),pose(xx,s*yy,367.6),'deck2')
            g.add(name,telescope(typ),xf,name+'-bracket','base')
        for j in range(2):
            x=s*(240+j*260);y=s*200
            g.put(f'battery{s}{j}','Safing battery cell stack','battery',slab(200,136,80,8),pose(x,y,-268.4),'deck0')
            g.put(f'strapbat{s}{j}','Battery retaining belt','Ti',slab(141,84,22,6,windows=((0,0,136.2,80.2),)),pose(x,y,-268.4,rz=90)@pose(rx=90),f'battery{s}{j}')
    q=quilt()
    for j in range(4):
        for k in range(3):
            g.put(f'mli{j}-{k}','Restrained faceted MLI quilt','PI',q,pose((j-1.5)*148,(k-1)*148,311.6),'deck2',style='gold')
    for s in (-1,1):
        g.put(f'sun{s}','Coarse sun sensor bezel','Ti',ann(24,5,13),pose(s*360,0,314.1),'deck2')
        g.put(f'diode{s}','Sun angle photodiode','silicon',ann(13,3),pose(s*360,0,314.1),f'sun{s}',style='black')
    return g

@lru_cache(None)
def endpoint():
    g=Group('Protected bus and 96 V host converter',BUS)
    g.put('fin','Endpoint radiator cold plate','Al',slab(1700,1850,3,40),pose(),style='radiator')
    chamber(g,1690,1840,40,'Endpoint chamber',-1.5)
    rim,vol=slab(420,290,54,18,windows=((0,0,400,270),))
    for pol in (-1,1):
        for side in (-1,1):
            rim=rim-ann(20.1,32)[0].moved(loc(pose(side*208,pol*48,.5,ry=90)))
    g.put('rim','Endpoint access flange','Al',stock(rim,vol-4*10*math.pi*20.1**2),pose(z=28.5),'fin')
    g.put('lid','Endpoint service cover','Al',slab(420,290,2,18),pose(z=56.5),'rim')
    for i in range(6):
        x=(i%3-1)*125;y=(i//3-.5)*100
        g.put(f'power{i}','Isolated converter thermal land','Cu',slab(92,65,3,4),pose(x,y,3),'fin')
        g.put(f'fet{i}','Endpoint switching module','ceramic',slab(72,51,12,3),pose(x,y,10.5),f'power{i}')
        g.put(f'bolt{i}','Endpoint cover socket screw','Ti',socket(3,9),pose(x,138*(1 if i<3 else -1),53),'lid')
    g.put('pcb','Endpoint multilayer power backplane','FR4',slab(355,190,1.1,8),pose(z=17.05),'fet0','power')
    for i in range(1,6):g.link('pcb',f'fet{i}','power')
    for k in (-1,1):
        g.put(f'core{k}','Isolating transformer magnetic core','steel',ann(29,10,23),pose(k*82,0,22.6),'pcb')
        g.put(f'primary{k}','Transformer primary foil winding','Cu',ann(20,6,17),pose(k*82,0,20.6),'pcb','power')
        g.put(f'separator{k}','Interwinding isolation washer','PI',ann(21,1,16),pose(k*82,0,24.1),f'primary{k}')
        g.put(f'secondary{k}','Transformer secondary bus winding','Cu',ann(21,6,16),pose(k*82,0,27.6),f'separator{k}')
        g.rod(f'return{k}','Secondary winding output pin','Cu',(k*82+20,0,27),(k*82+21,0,17.05),1.5,None,f'secondary{k}','power')
        g.link(f'return{k}','pcb','power')
    for pol in (-1,1):
        for side in (-1,1):
            g.put(f'plug{pol}{side}','Keyed power receptacle','PI',ann(20,35,11),pose(side*207,pol*48,29,0,90),'rim')
            g.put(f'pole{pol}{side}','Shrouded plug contact','Cu',ann(11,46,7),pose(side*210,pol*48,29,0,90),f'plug{pol}{side}')
            i=(0 if side<0 else 2)+(3 if pol>0 else 0)
            g.rod(f'stage-tail{pol}{side}','Endpoint power stage terminal','Cu',(side*193,pol*48,36),(side*150,pol*50,15),3,None,f'pole{pol}{side}','power')
            g.link(f'stage-tail{pol}{side}',f'fet{i}','power')
    return g

@lru_cache(None)
def arm(length):
    g=Group(f'Locked telescoping outrigger {length:.1f} mm',CTRL)
    half=length/2;ov=120; pinz=half
    for i,(ro,ri,z1,z2) in enumerate(((22,20,0,half+ov/2),(19.94,18.2,half-ov/2,length))):
        l=z2-z1;cz=(z1+z2)/2
        s,v=ann(ro,l,ri)
        cutter=ann(3.12,52)[0].moved(loc(pose(z=pinz-cz,ry=90)))
        g.put(f'tube{i}',f'Cross-drilled telescoping tube {length:.1f} / {i+1}','Al',stock(s-cutter,v-2*(ro-ri)*math.pi*3.12**2),pose(z=cz))
    g.put('lock','Captive deployment locking pin','Ti',ann(3,50),pose(z=pinz,ry=90),'tube0','positive vane lock')
    g.link('lock','tube1','positive vane lock')
    g.put('clip','Deployment pin retaining ring','steel',ann(5,1.8,2.99),pose(23,0,pinz,ry=90),'lock')
    g.put('band','Outrigger split collar','Ti',ann(25,31,22),pose(z=half+34),'tube0')
    return g

def collector():
    g=Group('Collector v2 - generator and local computer','Spacecraft')
    g.add('bus',bus())
    for s in (-1,1):
        # Endpoint sits outboard of the emitting leaf and watches deep space along X.
        lm=pose(0,s*1000,0,ry=90) if s==1 else pose(0,-1000,0,rz=180)@pose(ry=90)
        lid=f'leaf{s}';g.add(lid,leaf(),lm)
        for sign in (-1,1):
            a=(s*0,s*730,-sign*260); b=(lm@np.array([sign*600,0,-48,1]))[:3]
            g.rod(f'leaf-brace{s}{sign}','Leaf trunnion diagonal '+str(sign*s),'Ti',a,b,19,1.5,lid+f'/hinge{sign}','root bearing seat')
            g.rod(f'leaf-seat{s}{sign}','Bus leaf root post '+str(sign),'Al',(a[0],a[1],-310),a,24,2,'bus/deck0')
            g.link(f'leaf-brace{s}{sign}',f'leaf-seat{s}{sign}','leaf load')
        em=lm@pose(3690,950,15)
        ep=f'endpoint{s}'
        g.add(ep,endpoint(),em)
        for j,yy in enumerate((440,1440)):
            seat=f'converter-seat{s}-{j}'
            g.put(seat,'Endpoint standoff shoe','Al',slab(130,48,13.5,6),lm@pose(2910,yy,6.75),lid+f'/tile-6-{j+1:02}/plate')
            g.link(seat,ep+'/fin','endpoint support')
        for pol in (-1,1):
            # Dedicated protected HV root bus; two insulated conductors separated at the port.
            z=pol*45
            g.rod(f'backplane{s}{pol}','Protected bus bar','Cu',(-620,s*630,z),(620,s*630,z),6)
            fuse=f'breaker{s}{pol}'
            g.put(fuse,'HV fuse ceramic sleeve','ceramic',ann(10,45,5),pose(0,s*630,z+pol*25),f'backplane{s}{pol}')
            for k in (0,1):
                g.put(fuse+str(k),'HV fuse end cap','Cu',ann(10,5),pose(0,s*630,z+pol*(2.5+k*45)),fuse,'power')
            g.put(fuse+'-link','Calibrated fusible element','Cu',slab(3,.35,41),pose(0,s*630,z+pol*25),fuse+'0','power')
            g.link(fuse+'-link',fuse+'1','power');g.link(fuse+'0',f'backplane{s}{pol}','power')
            p1=np.array([0,s*630,z+pol*50]);p2=(em@np.array([-210,pol*48,29,1]))[:3]
            pts=(tuple(p1),(0,s*880,z),(-240,s*940,z),(-240,p2[1],p2[2]),tuple(p2))
            name=f'Protected feeder {s} {pol}'
            g.put(name,name,'Al',trace(pts,5,38),to=fuse+'1',role='power')
            g.link(name,ep+f'/pole{pol}-1','power')
            g.put(name+' jacket',name+' polyimide jacket','PI',trace(pts,6.2,38,5),to=name,role='insulation')
            for i in range(6):
                a=(em@np.array([210,pol*48,29,1]))[:3]
                b=(lm@np.array([(i-2.5)*1000+pol*11,0,-25,1]))[:3]
                g.rod(f'hostfeed{s}{i}{pol}',f'Leaf converter branch {i} {pol}','Al',a,b,6,None,ep+f'/pole{pol}1','power')
                g.link(f'hostfeed{s}{i}{pol}',lid+f'/bus{i}{pol}','power')
        pm=pose(z=s*5000,rx=0 if s==1 else 180)
        pid=f'pod{s}';g.add(pid,pod(),pm)
        # Azimuth ring rotates the complete mast and fork. The outer trunnions supply elevation.
        base=pose(0,0,s*310,rx=0 if s==1 else 180)
        g.put(f'az-seat{s}','Pod azimuth bearing seat','Al',ann(224,13,201),base@pose(z=8),'bus/deck'+str(2 if s==1 else 0))
        g.put(f'az-race{s}','Pod azimuth crossed roller envelope','steel',ann(201,12,190),base@pose(z=8),f'az-seat{s}')
        g.put(f'az-rotor{s}','Pod azimuth rotor flange','Ti',ann(190,14,152),base@pose(z=8),f'az-race{s}')
        for t in (-1,1):
            g.rod(f'mast{s}{t}','Axial pod mast longeron','CFRP',(t*185,0,s*325),(t*185,0,s*3100),23,1.2,f'az-rotor{s}')
            g.put(f'mast-cap{s}{t}','Pod fork socket endcap','Ti',ann(24,7),pose(t*185,0,s*3100),f'mast{s}{t}')
            for j,(start,end) in enumerate([((185,3100),(1135,3290)),((1135,3290),(1135,4410)),((1135,4410),(145,4410))]):
                g.rod(f'fork{s}{t}-{j}',f'Swept-clearance fork member {j+1}','CFRP',
                      (t*start[0],0,s*start[1]),(t*end[0],0,s*end[1]),23,1.5,
                      f'mast-cap{s}{t}' if j==0 else f'fork{s}{t}-{j-1}')
            k=f'fork-seat{s}{t}'
            g.put(k,'Fork trunnion bearing sleeve','Ti',ann(21.51,16,20),pm@pose(t*145,0,-590,ry=90),f'fork{s}{t}-2')
            g.link(k,pid+f'/bush{t}','pod mount')
        for pol in (-1,1):
            a=(pol*32,s*630,pol*45)
            b=(pm@np.array([pol*40,0,-1006,1]))[:3]
            pp=(a,(pol*32,0,pol*45),(pol*32,0,s*3650),(pol*40,0,s*3750),tuple(b))
            n=f'Pod isolated supply {s} {pol}'
            g.put(n,n,'Cu',trace(pp,1.2,30),to=f'backplane{s}{pol}',role='power')
            g.link(n,pid+'/processor','power')
            g.put(n+' shield',n+' shield','PI',trace(pp,2,30,1.2),to=n,role='insulation')
        for j in range(5):
            a=(-185,0,s*(350+540*j));b=(185,0,s*(350+540*(j+1)))
            g.rod(f'cross{s}{j}','Pod mast Warren brace','CFRP',a,b,8,.7,f'mast{s}-1')
            g.link(f'cross{s}{j}',f'mast{s}1','mast truss')
        for t in (-1,1):
            wm=pose(s*1050,t*3875,0,rx=s*t*CANT,rz=0 if s>0 else 180)
            id=f'wing{s}{t}';g.add(id,wing(),wm)
            pt=(wm@np.array([-460,0,0,1]))[:3]
            for k in (-1,1):
                p0=(s*600,t*690,k*310)
                g.rod(f'yoke{s}{t}{k}',f'Triangulated wing yoke {k}','CFRP',p0,pt,32,1.6,'bus/deck'+str(2 if k==1 else 0))
                g.link(f'yoke{s}{t}{k}',id+'/hinge/shoe','root mount')
            for pol in (-1,1):
                start=(wm@np.array([0,3400+pol*30,-80,1]))[:3];end=(s*580,t*630,pol*45)
                # Two service loop elbows around the cant bearing.
                pts=(tuple(start),tuple(start+[-s*140,0,0]),(s*650,t*3875,pol*70),(s*530,t*3875,pol*70),(s*530,t*860,pol*45),end)
                n=f'Wing flex loom {s} {t} {pol}'
                g.put(n,n,'Al',trace(pts,3.3,30),to=id+'/hv'+str(pol),role='power')
                g.link(n,f'backplane{t}{pol}','power')
                g.put(n+' sleeve',n+' sleeve','PI',trace(pts,4.3,30,3.3),to=n,role='insulation')
            for i,(ylocal,off) in enumerate(((s*t*3117,9800),(-s*t*3117,3200))):
                # Vane support comes directly from the deployed spar endpoint.
                base=wm@pose(24980,ylocal,-20,ry=90)
                clamp=f'tip{s}{t}{i}'
                cs,vol=ann(26,38,20.06)
                drilled=cs-ann(3.16,56)[0].moved(loc(pose(ry=90)))
                g.put(clamp,'Vane outrigger spar cleat','Ti',stock(drilled,vol-2*(26-20.06)*math.pi*3.16**2),base,id+f'/spar{int(np.sign(ylocal))}-4','tip fit')
                pin=f'tip-pin{s}{t}{i}'
                g.put(pin,'Tip cleat positive shear pin','Ti',ann(3,56),wm@pose(24980,ylocal,-20),clamp,'tip pin')
                g.link(pin,id+f'/spar{int(np.sign(ylocal))}-4','tip pin')
                vm=pose(s*29500,t*off,0,rx=t*(45 if i else -45))
                tip=(vm@np.array([0,0,-2880,1]))[:3]
                start=base[:3,3]
                m,l=along(start,tip);m[:3,3]=start
                aid=f'arm{s}{t}{i}';g.add(aid,arm(round(l,5)),m,clamp,'tube0','vane load')
                vid=f'vane{s}{t}{i}';g.add(vid,vane(),vm,aid+'/tube1','standoff','vane load')
    # Procurement ownership crosses assembly boundaries (e.g. a loom physically sits on a wing).
    for p in parts.values():
        n=p.name.lower()
        if p.sub=='Spacecraft':p.sub=FRAME
        if any(k in n for k in ('battery','sun angle','sun sensor')):p.sub=AV
        if any(k in n for k in ('deck thermal','deck heat pipe','deck pipe','equipment deck thermal','bus side radiating','mli quilt')):p.sub=THERM
        if any(k in n for k in ('tip cleat','outrigger','steering vane')):p.sub=CTRL
        if any(k in n for k in ('wing flex loom','hv feeder','wing hv','mppt pickup','string tap','tracker output lead','feeder cushioned')):p.sub=POWER
        if any(k in n for k in ('protected feeder','fuse end','hv fuse','fusible element','protected bus bar','leaf converter branch','endpoint standoff')):p.sub=BUS
        if any(k in n for k in ('pod isolated supply','pod azimuth')):p.sub=PROP
    return g
