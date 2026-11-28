"""Cassette string pitch and gauges follow photonics.py. Root joint follows the pin/clevis and plain-bearing designs."""
from core import *
PV='Photovoltaic blanket'; FRAME='Primary structure'; JOINT='Deployment mechanisms'; POWER='Power conversion and harness'
CANT=41.0
def gear_ring(n,mod,thick,bore):
    # Involute flanks adapted from satellite/cad/equipment.py, 20-degree pressure angle.
    rp=n*mod/2; rb=rp*math.cos(math.radians(20)); ra=rp+mod; rf=rp-1.25*mod
    def inv(r):
        t=math.sqrt(max(0,(r/rb)**2-1));return t-math.atan(t)
    points=[]
    for i in range(n):
        radii=[rf,max(rf,rb),(max(rf,rb)+ra)/2,ra]
        for sign,seq in [(-1,radii),(1,reversed(radii))]:
            for r in seq:
                a=2*math.pi*i/n+sign*(math.pi/(2*n)+inv(rp)-inv(r))
                points.append((r*math.cos(a),r*math.sin(a),-thick/2))
    xy=np.array(points)[:,:2];area=.5*abs(np.sum(xy[:,0]*np.roll(xy[:,1],-1)-xy[:,1]*np.roll(xy[:,0],-1)))
    f=Face(Wire.make_polygon(points),[Wire.make_circle(bore,Plane(origin=(0,0,-thick/2)))])
    return stock(Solid.extrude(f,(0,0,thick)),(area-math.pi*bore*bore)*thick)

@lru_cache(None)
def hinge():
    g=Group('Wing deployment clevis and cant journal',JOINT)
    # Shoulder pin stands normal to the clevis; cheeks bear on the stationary shoe.
    g.put('shoe','Drilled clevis mounting spine','Al',slab(18,80,58,5),pose(-460))
    for sign in (-1,1):
        k='lower' if sign<0 else 'upper'
        g.put(k,'Radiused fork cheek','Ti',slab(164,66,10,24,((50,0,26),(-45,-15,12),(-45,15,12))),pose(-380,0,sign*13),'shoe')
        g.put(k+'-liner','Replaceable clevis bush','PI',ann(13,10,10.05),pose(-330,0,sign*13),k)
    g.put('pin','Shouldered hinge pin','steel',ann(10,42),pose(-330),'upper-liner','radial fit')
    g.link('pin','lower-liner','radial fit')
    g.put('head','Hinge shoulder','Ti',ann(18,3),pose(-330,0,-19.5),'pin')
    g.put('keeper','Hinge pin circlip','steel',ann(13,2,9.95),pose(-330,0,19),'pin')
    g.put('tongue','Lightened moving tongue','Ti',slab(157,70,15.8,22,((-50,0,20.1),(5,0,24))),pose(-280),'pin','radial fit')
    g.put('housing','Machined cant bearing housing','Al',ann(109,70,96),pose(-174,0,0,0,90))
    for side in (-1,1):
        g.rod(f'rib{side}','Stationary journal diagonal rib','Ti',(-221,side*27,0),(-190,side*101,0),12,2,'tongue')
        g.link(f'rib{side}','housing','bearing reaction')
    for s in (-1,1):
        key='inner' if s<0 else 'outer'
        g.put(key+'-bush','Cant journal radial bearing','PI',ann(96,18,90.06),pose(-174+s*26,0,0,0,90),'housing','bearing seat')
        g.put(key+'-thrust','Cant thrust washer','PI',ann(98,3,90.06),pose(-174+s*36.5,0,0,0,90),'housing')
    g.put('shaft','Hollow rotating cant axle','Ti',ann(90,152,86),pose(-163,0,0,0,90),'outer-bush','running journal')
    g.link('shaft','inner-bush','running journal')
    g.put('crown','Cant drive involute crown','Al',gear_ring(96,2.5,16,89.95),pose(-221,0,0,0,90),'shaft','torque')
    g.put('collar','Bolted thrust collar','Ti',ann(100,6,89.95),pose(-133,0,0,0,90),'outer-thrust')
    g.put('pinion','Cant reducer pinion','steel',gear_ring(16,2.5,16,6),pose(-221,140,0,0,90,0)@pose(rz=180/16),'crown','gear mesh')
    g.put('spindle','Brake motor output shaft','steel',ann(6,65),pose(-189,140,0,0,90),'pinion')
    g.put('stator','Cant motor field pack','Cu',ann(22,42,10),pose(-180,140,0,0,90))
    g.put('case','Cant motor housing','Al',ann(26,48,22),pose(-180,140,0,0,90),'stator')
    g.put('carrier','Relieved brake reaction bridge','Al',slab(64,90,8,6,((0,25,12),(0,-25,14))),pose(-154,108,0,0,90),'case')
    g.link('carrier','housing','torque reaction')
    g.put('brake','Spring applied brake disk','steel',ann(19,3,5.99),pose(-158,140,0,0,90),'spindle')
    g.put('flange','Cant output torque flange','Al',ann(103,8,85.9),pose(-90,0,0,0,90),'shaft')
    for j in range(6):
        a=2*math.pi*j/6
        g.put(f'bolt-{j}','Cant flange socket screw','Ti',socket(3,9),pose(-90,97*math.cos(a),97*math.sin(a),0,90),'flange')
    return g

@lru_cache(None)
def cassette():
    cell=Group('Back-contact silicon and cover slip',PV)
    cell.put('die','Diced solar cell','silicon',slab(60,60,.060),pose(z=.09),style='black')
    cell.put('glass','Individual cover slip','glass',slab(61,61,.050),pose(z=.145),'die','bond')
    cell.put('tab','Copper series bridge','Cu',slab(11,2,.06),pose(30,0,.03),'die','series contact')
    row=Group('Eighty-cell series row',PV)
    for i in range(80):
        row.add(f'cell-{i:02}',cell,pose((i-39.5)*62.5),f'cell-{i-1:02}/tab' if i else None,'die','series contact')
    g=Group('Replaceable blanket cassette',PV)
    g.put('film','Continuous polyimide substrate','PI',slab(5000,1250,.025),pose(z=-.0125))
    for j in range(20):
        flip=j%2
        g.add(f'row-{j:02}',row,pose(0,(j-9.5)*62.5,0,rz=180*flip),'film','cell-00/tab','laminate')
        if j%4!=3:
            # Join successive rows in each of five serpentine strings.
            u=1-2*flip
            g.put(f'return-{j}','Folded serpentine return','Cu',slab(4,62.5,.06),pose(u*2498,(j-9)*62.5,.03),f'row-{j:02}/cell-79/tab','series contact')
            g.link(f'return-{j}',f'row-{j+1:02}/cell-00/die','series contact')
    for pol in (-1,1):
        yterm=-591 if pol<0 else -405
        g.put(f'bar{pol}','Rear collector foil','Cu',slab(7,1248,.3),pose(-2495+9*(pol>0),0,-.175),'film')
        for j in range(5):
            yy=yterm+j*250
            g.put(f'via{pol}-{j}','Plated rear-contact feedthrough','Cu',ann(1,.40),pose(-2497+9*(pol>0),yy,-.10),f'bar{pol}','pickup')
            g.link(f'via{pol}-{j}',f'row-{4*j+(3 if pol>0 else 0):02}/cell-{79 if pol>0 else 0:02}/die','pickup')
        g.put(f'plug{pol}','Cassette polarized contact','Cu',ann(3,8),pose(-2495+9*(pol>0),0,-4.32),f'bar{pol}')
    g.put('bypass','Bypass diode ceramic carrier','ceramic',slab(16,9,2,2),pose(-2490,0,-1.32),'bar-1')
    return g

def mk_converter():
    g=Group('Wing tracker and finned cold wall',POWER)
    g.put('fin','Rounded MPPT radiator blade','Al',slab(1150,550,2,28),pose(),style='radiator')
    chamber(g,1140,540,28,'Tracker chamber',-1)
    g.put('sole','Converter cold wall','Al',slab(250,150,5,10),pose(z=3.5),'fin')
    g.put('pcb','MPPT power circuit','FR4',slab(224,130,2,4),pose(z=7),'sole')
    for i in range(4):
        x=(i-1.5)*49
        g.put(f'fet{i}','SiC power switch','silicon',slab(26,18,4,2),pose(x,-25,10),'pcb')
        g.put(f'coil{i}','Toroidal boost choke','Cu',ann(16,12,8),pose(x,23,14),'pcb')
    rim,rv=slab(250,150,21,10,windows=((0,0,235,135),))
    for sign in (-1,1):
        # Holes clear both conductors. Ceramic sleeves bear the connector side loads.
        for x,y,z,rad,rx,ry in [(sign*122,0,-.5,9.9,0,90),(sign*110,72,1.5,7.5,90,0)]:
            rim=rim-ann(rad,23)[0].moved(loc(pose(x,y,z,rx,ry)))
            rv-=math.pi*rad**2*7.5
    g.put('seal','Converter access rim','Al',stock(rim,rv),pose(z=16.5),'sole')
    g.put('cover','Converter access cover','Al',slab(250,150,1.5,10),pose(z=27.75),'seal')
    for s in (-1,1):
        g.put(f'inlet{s}','Tracker ceramic input bush','ceramic',ann(9.85,15,9.05),pose(s*122,0,16,0,90),'seal')
        g.put(f'exit{s}','Tracker ceramic output bush','ceramic',ann(7.45,13,6.05),pose(s*110,72,18,90),'seal')
        g.put('lug'+str(s),'Wing DC cable gland','Cu',ann(9,22,3),pose(s*125,0,16,0,90),f'inlet{s}')
        g.put(f'out{s}','Tracker output terminal','Cu',ann(6,21,2.5),pose(s*110,73,18,rx=90),f'exit{s}')
        for label,start,end,term in [('input',(s*118,5,16),(s*90,8,8.1),f'lug{s}'),('output',(s*110,66,21),(s*85,54,8.1),f'out{s}')]:
            g.rod(f'{label}-tail{s}',f'Tracker {label} terminal lead','Cu',start,end,2,None,term,'power')
            g.link(f'{label}-tail{s}','pcb','power')
        for t in (-1,1):
            g.put(f'fast{s}{t}','Converter cover screw','Ti',socket(2,6),pose(s*119,t*68,25.5),'cover')
    return g

@lru_cache(None)
def wing():
    g=Group('Roll-out wing with five lattice bays',FRAME)
    h=hinge();g.add('hinge',h)
    g.rod('head','Wing root torque beam','CFRP',(-85,-3125,-45),(-85,3125,-45),44,1.4,'hinge/flange')
    for i in range(6):
        x=i*5000
        g.rod('bat'+str(i),'Transverse cassette batten','CFRP',(x,-3125,-16),(x,3125,-16),16,.7)
        for side in (-1,1):
            y=side*3117
            if i==0:
                g.rod(f'ferrule{side}','Root beam ferrule','Ti',(-90,y,-36),(0,y,-20),20,1.2,'head')
                g.link('bat0',f'ferrule{side}','primary load')
            if i==5:continue
            low=-300+i*35; nextlow=low+35
            top=f'spar{side}-{i}'
            g.rod(top,'Segmented upper longeron','CFRP',(x,y,-20),(x+5000,y,-20),20,1,'bat'+str(i))
            if i==4:
                # Transverse M6 shear pin through both longeron walls and the removable tip cleat.
                obj=g.children[top].obj
                if obj.name=='Segmented upper longeron':
                    xf=g.children[top].xf
                    tool=ann(3.15,55)[0].moved(loc(np.linalg.inv(xf)@pose(x+4980,y,-20)))
                    replacement=part('Tip longeron with drilled cleat seat',FRAME,'CFRP',stock(obj.solid-tool,obj.stock_mm3-2*math.pi*3.15**2))
                    g.children[top].obj=replacement
            g.link(top,'bat'+str(i+1),'primary load')
            g.rod(f'chord{side}-{i}','Taper-following lower longeron','CFRP',(x,y,low),(x+5000,y,nextlow),14,.85)
            for j in range(4):
                xa=x+j*1250;starts=low+j*8.75;ends=starts+8.75
                a=(xa,y,-20 if j%2==0 else starts)
                b=(xa+1250,y,ends if j%2==0 else -20)
                key=f'web{side}-{i}-{j}'
                g.rod(key,f'Warren diagonal bay {i+1}.{j+1}','CFRP',a,b,8,.65,top,'truss joint')
                g.link(key,f'chord{side}-{i}','truss joint')
            g.put(f'band{side}-{i}','Splice compression band','Ti',ann(23,70,20),pose(x+42,y,-20,0,90),top)
    # Hollow payout reel with flange, ratchet and a fixed brake pawl on the torque beam.
    g.rod('drum','Slotted blanket payout drum','Al',(-85,-2980,51),(-85,2980,51),52,1.1,'head')
    for sign in (-1,1):
        g.put(f'drum-end{sign}','Payout drum flange','Al',ann(63,3,48),pose(-85,sign*2980,51,90),'drum')
        g.put(f'axle{sign}','Payout journal endplate','Al',ann(52,4,9),pose(-85,sign*2981,51,90),f'drum-end{sign}')
        g.put(f'journal{sign}','Payout roller spindle','steel',ann(9,51),pose(-85,sign*3000,51,90),f'axle{sign}')
        g.put(f'pillow{sign}','Payout roller pillow block','Ti',slab(52,99,9,10,((0,33,18.15),)),pose(-85,sign*3014,18,90),f'journal{sign}')
        g.link(f'pillow{sign}','head','drum support')
    g.put('ratchet','Blanket reel ratchet wheel','Al',gear_ring(30,3.2,6,9),pose(-85,3005,51,90),'journal1')
    g.put('pawl','Reel anti-backdrive pawl','Ti',slab(14,55,5,5),pose(-49,3005,10,90),'ratchet')
    g.link('pawl','head','payout brake')
    for i in range(5):
        for sign in (-1,1):
            a=(i*5000,sign*3117,-300+i*35);b=((i+1)*5000,-sign*3117,-265+i*35)
            key=f'shear{i}{sign}'
            g.rod(key,'Bay anti-racking tension cable','CFRP',a,b,2.5,None,f'chord{sign}-{i}','truss joint')
            g.link(key,f'chord{-sign}-{i}','truss joint')
            m,length=along(a,b)
            g.put(f'take-up{i}{sign}','Stay threaded turnbuckle','Ti',ann(6,110,2.6),m,key,'tension take-up')
    c=cassette();conv=mk_converter()
    for i in range(5):
        x=i*5000
        for j in range(5):
            y=(j-2)*1250
            id=f'cassette-{i+1}-{j+1}'
            g.add(id,c,pose(x+2500,y,0),f'bat{i}','film','blanket seat')
            for pol in (-1,1):
                xx=x+5+9*(pol>0); z=-8.32
                # Insulated cross-wing takeoffs land on each back contact and the edge terminal bank.
                xx0=xx-x
                end_y=y+1250 if j<4 else 3127+pol*8
                g.rod(f'tap{i}-{j}-{pol}',f'String tap {j} pole {pol}','Cu',(xx,y,z),(xx,end_y,z),2.5,None,id+f'/plug{pol}','electrical pickup')
                following=f'cassette-{i+1}-{j+2}/plug{pol}' if j<4 else f'bus{i}-{pol}'
                g.link(f'tap{i}-{j}-{pol}',following,'collector junction')
        g.put(f'stay{i}','Folded MPPT fin seat','Al',slab(67,80,8,5),pose(x+14,3124,-33),f'bat{i}')
        g.add(f'tracker{i}',conv,pose(x+575,3400,-36),f'stay{i}','fin','radiator attachment')
        for pol in (-1,1):
            z=-8.32
            start=(5+9*(pol>0),3127+pol*8,z)
            pts=(start,(100+pol*18,start[1],z),(100+pol*18,3400+pol*42,-20),(575+pol*125,3400+pol*42,-20),(575+pol*125,3400,-20))
            g.put(f'bus{i}-{pol}',f'MPPT pickup whip {pol}','Cu',trace(pts,2,10),pose(x),f'tracker{i}/lug{pol}','power input')
    for pol in (-1,1):
        y=3400+pol*30
        g.rod('hv'+str(pol),'Wing HV feeder conductor','Al',(0,y,-80),(23000,y,-80),3.3)
        g.rod('jacket'+str(pol),'Braided HV feeder jacket','PI',(0,y,-80),(23000,y,-80),4.3,1,'hv'+str(pol),'insulation')
        for i in range(5):
            xx=i*5000+575+pol*110
            g.rod(f'drop{i}-{pol}',f'Tracker output lead {pol}','Cu',(xx,3480,-18),(xx,y,-80),3,None,f'tracker{i}/out{pol}','converter output')
            g.link(f'drop{i}-{pol}','hv'+str(pol),'bus tap')
            g.put(f'clip{i}-{pol}','Feeder cushioned clamp','Ti',ann(6.8,14,4.3),pose(xx+28,y,-80,0,90),'jacket'+str(pol))
    return g

def chamber(g,w,h,r,prefix,plate_z):
    """Two-phase spreader bonded to the back of the converter plate; separate shell, wick and working fluid."""
    def put(k,mat,recipe,z,to):
        return g.put(prefix+k,prefix+' '+k,mat,recipe,pose(z=z),to,'thermal')
    outer,vo=slab(w,h,3,r);inner,vi=slab(w-12,h-12,5,r-6)
    put('seal','Al',stock(outer-inner,vo-vi*3/5),plate_z-1.5,'fin')
    put('face','Al',slab(w,h,1,r),plate_z-3.5,prefix+'seal')
    put('wick','Cu',slab(w-13,h-13,.14,r/2),plate_z-2.93,prefix+'face')
    put('charge','water',slab(w-14,h-14,.08,r/2),plate_z-2.82,prefix+'wick')
    for sx in (-1,0,1):
        for sy in (-1,0,1):
            g.put(f'{prefix}post{sx}{sy}',prefix+' compression pillar','Al',ann(3,3),pose(sx*w*.27,sy*h*.27,plate_z-1.5),'fin','thermal')
