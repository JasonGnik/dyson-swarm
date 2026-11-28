"""Dimensioned Caplan service bank. Units are mm. +Z is away from the Sun.
Standard stock, XCAF graph and machined features reuse the collector v2 library.
"""
from functools import lru_cache
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
COLLECTOR = ROOT / 'design/swarm/satellite/v2/cad'
sys.path.insert(0, str(COLLECTOR))
from core import Group, Part, DENS, STYLE, ann, cone, slab, socket, trace, pose, part, groups, parts
from build123d import Edge, Face, Solid, Wire, Plane, Pos

EXPORT = Path(__file__).resolve().parents[1] / 'exports'
DENS.update(CC=1800, REBCO=7400, Mo=10220, Li=500, SiC=3100)
STYLE.update(CC=('Carbon-carbon',(.12,.15,.16),.36,.53),
             REBCO=('Copper stabilized coated conductor',(.70,.32,.13),.79,.24),
             Mo=('Refractory molybdenum',(.48,.45,.39),.79,.32),
             Li=('Liquid metal inventory',(.52,.55,.59),.7,.22),
             SiC=('Silicon carbide',(.19,.24,.23),.36,.35))
FUTURE = '--future' in sys.argv
if not FUTURE and (EXPORT/'run_A').is_dir():
    EXPORT = EXPORT/'run_A'
NTRAIN = 12
PITCH = 500000
RATING_W = 1e12
B = 'BREAKTHROUGH-NEEDED'
C = 'CONDITIONAL'
READY = {'primary nozzle':B,'return nozzle':B,'collector':B,'reactor':B,
         'separator':B,'receiver':C,'hot radiator':B,'structure':C,'station':B}
FUNCTION = {
    'collector':'Turn and decelerate the incident ion stream into the separator.',
    'primary nozzle':'Guide carbon ash outward along the thrust axis.',
    'return nozzle':'Guide neutralized hydrogen sunward to hold the loaded station.',
    'separator':'Meter the separated species into independent quasi-neutral channels.',
    'reactor':'Convert helium to carbon and collect radiative energy for jet acceleration.',
    'hot radiator':'Move converter heat to refractory emitting skins via vapor headers.',
    'receiver':'Convert service light to DC and carry low-temperature heat to separate fins.',
    'structure':'Transfer opposed jet, radiator and neighbor reactions through the truss.',
    'station':'Carry a complete paired-stream process train at fixed standoff.'}

if FUTURE:
    READY = {k: 'FUTURE-TECH' for k in READY}
    FUNCTION.update(reactor='Burn deuterium and helium-3. Recover charged exhaust with a graded direct converter.',
                    **{'hot radiator':'Pump lithium through closed, directly emitting refractory U tubes.',
                       'primary nozzle':'Expel bulk solar helium and retained fusion products.'})

def port_flange(ro,ri,h,pcd,n,hole):
    # Shop volume subtracts each through bore from the annular blank independently.
    body,vol=ann(ro,h,ri)
    for j in range(n):
        x,y=polar(pcd,j,n)
        cutter=ann(hole/2,h+2)[0].moved(Pos(x,y))
        body=body-cutter
    return body,vol-n*math.pi*(hole/2)**2*h

def polar(r,j,n):
    angle=2*math.pi*j/n
    return r*math.cos(angle),r*math.sin(angle)

def sector(ri,ro,h,angle):
    plane=Plane(origin=(0,0,-h/2))
    sh=Solid.make_cylinder(ro,h,plane,angle=angle)-Solid.make_cylinder(ri,h,plane,angle=angle)
    return sh,math.pi*(ro**2-ri**2)*h*angle/360

@lru_cache(None)
def field_stack(sub, radii, height):
    """Open bore, four graded demountable winding stations with six load paths."""
    g=Group(sub.title()+' graded field assembly',sub)
    step=height/(len(radii)-1)
    for i,r in enumerate(radii):
        z=i*step; key=f'ring{i}'; title=f'{sub} stage {i+1}'
        # Rectangular-section annular vacuum jacket with a removable outer cover.
        g.put(key,title+' inner vacuum wall','Ti',ann(r+30,220,r),pose(z=z))
        for sign in (-1,1):
            g.put(key+f'-lip{sign}',title+' end diaphragm','Ti',ann(r+165,7,r),pose(z=z+sign*113.5),key,'vacuum seal')
        g.put(key+'-cover',title+' outer vacuum cover','Ti',ann(r+165,220,r+158),pose(z=z),key+'-lip1','vacuum seal')
        g.put(key+'-bobbin',title+' insulating former','ceramic',ann(r+49,160,r+30),pose(z=z),key,'coil seat')
        for k in range(8):
            g.put(key+f'-turn{k}',title+' stabilized winding pancake','REBCO',ann(r+109,18,r+49),pose(z=z+(k-3.5)*20),key+'-bobbin','winding seat')
        # MLI is interrupted at the service seam. End bands bear on the jacket.
        g.put(key+'-wrap',title+' aluminized insulation pack','PI',sector(r+165,r+168,204,354),pose(z=z,rz=3),key+'-cover','cold insulation',style='gold')
        for sign in (-1,1):
            g.put(key+f'-band{sign}',title+' blanket restraint','Ti',ann(r+169,8,r+168),pose(z=z+sign*88),key+'-wrap','blanket restraint')
        # Curved inspection flange, dielectric break and removable cover follow
        # the actual ring radius. Two socket screws clamp the stack to the diaphragm.
        cx,cy=polar(r+81,1,120)
        for suffix,material,lo,hi,h,zmid in [('pad','Ti',r+19,r+145,12,123),
                                             ('break','ceramic',r+31,r+130,5,131.5),
                                             ('hatch','Ti',r+19,r+145,8,138)]:
            body,vol=sector(lo,hi,h,6)
            for angle in (1,5):
                bx,by=polar(r+82,angle,360)
                body=body-ann(6.2,h+2)[0].moved(Pos(bx,by))
                vol-=math.pi*6.2**2*h
            to=key+'-lip1' if suffix=='pad' else key+('-pad' if suffix=='break' else '-break')
            g.put(key+'-'+suffix,title+' curved service '+suffix,material,(body,vol),pose(z=z+zmid),to,'service joint')
        for angle in (1,5):
            bx,by=polar(r+82,angle,360)
            g.put(key+f'-screw{angle}',sub+' service socket screw','steel',socket(6,25),pose(bx,by,z+129.5),key+'-hatch','fastener head')
        g.put(key+'-gland',title+' instrument feedthrough boss','ceramic',ann(22,30,9),pose(cx,cy,z+157),key+'-hatch','instrument seal')
        g.put(key+'-probe',sub+' magnet readback pin','Cu',ann(9,40),pose(cx,cy,z+162),key+'-gland','instrument lead')
        if i:
            for j in range(6):
                a,b=polar(radii[i-1]+13,j,6),polar(r+13,j,6)
                rod=f'stay{i}-{j}'
                g.rod(rod,title+' taper strut','Ti',(*a,z-step+117),(*b,z-117),55,4,key+'-lip-1','diaphragm load')
                g.link(rod,f'ring{i-1}-lip1','diaphragm load')
                # Triangulate alternating bays to transmit a transverse force and torque.
                b=polar(r+13,(j+1)%6,6)
                diag=f'lacing{i}-{j}'
                g.rod(diag,title+' shear diagonal','Ti',(*a,z-step+117),(*b,z-117),29,2,key+'-lip-1','shear')
                g.link(diag,f'ring{i-1}-lip1','shear')
            a,b=radii[i-1]+164,r+164
            pts=((a,0,z-step+110),(a+260,0,z-step+370),(b+260,0,z-370),(b,0,z-110))
            g.put(f'umbilical{i}',title+' bent cryogen transfer tube','steel',trace(pts,20,45,17),to=key+'-cover',role='coolant line')
            g.link(f'umbilical{i}',f'ring{i-1}-cover','coolant line')
    if FUTURE and sub=='collector':
        from future_geometry import guide
        guide(g)
    return g

@lru_cache(None)
def reactor():
    g=Group('D-He3 direct conversion cartridge' if FUTURE else 'Helium reaction and gamma converter cartridge','reactor')
    g.put('shell','Hot lithium pressure barrel' if FUTURE else 'Reactor vacuum barrel',
          'Mo' if FUTURE else 'Ti',ann(4000,12000,3986))
    if FUTURE:
        from future_geometry import wet_blanket
        wet_blanket(g)
    else:
        g.put('blanket','Segment stock equivalent tungsten photon blanket','tungsten',ann(3986,11760,3936),to='shell',role='converter seat')
        g.put('liner','Carbide first wall sleeve','SiC',ann(3936,11760,3928),to='blanket',role='thermal')
    for sign in (-1,1):
        z=sign*6050; end=f'head{sign}'
        g.put(end,'Annular pressure head with clamp holes','Mo' if FUTURE else 'Ti',port_flange(4330,3050,100,4180,12,41),pose(z=z),to='shell',role='vessel seal')
        g.put(end+'-collar','Drilled barrel clamp backing ring','Mo' if FUTURE else 'Ti',port_flange(4330,4000,50,4180,12,41),pose(z=sign*5975),to='shell',role='head retaining collar')
        for j in range(12):
            x,y=polar(4180,j,12)
            g.put(f'{end}-bolt{j}','Cartridge flange socket pin','Mo' if FUTURE else 'steel',socket(20,180),
                  pose(x,y,sign*6010,rx=180 if sign<0 else 0),to=end,role='retaining head')
            g.put(f'{end}-nut{j}','Captured barrel nut','Mo' if FUTURE else 'steel',ann(32,30,20),pose(x,y,sign*5935),to=end+'-collar',role='clamp preload')
            g.link(f'{end}-nut{j}',f'{end}-bolt{j}','thread envelope')
    for i,z in enumerate((-4500,-2700,-900,900,2700,4500)):
        key=f'field{i}'
        if FUTURE:
            for j in range(6):
                at=2*math.pi*j/6
                g.rod(f'{key}-pin{j}','Zirconia radial thermal break','ceramic',
                      (3998*math.cos(at),3998*math.sin(at),z),
                      (4054*math.cos(at),4054*math.sin(at),z),24,to='shell',role='thermal break')
            g.put(key,'Thermally isolated magnet load collar','Ti',ann(4300,42,4052),
                  pose(z=z),to=key+'-pin0',role='magnet support')
            for j in range(1,6):g.link(key,f'{key}-pin{j}','magnet support')
        else:
            g.put(key,'Reactor magnet load collar','Ti',ann(4300,42,4000),pose(z=z),to='shell',role='magnet support')
        g.put(key+'-ins','Ceramic coil break','ceramic',ann(4170,230,4050),pose(z=z+136),key,'thermal break')
        for k in range(5):
            g.put(key+f'-w{k}','Reactor compression winding wafer','REBCO',ann(4260,42,4170),pose(z=z+45+k*44),key+'-ins','conductor seat')
        g.put(key+'-jacket','Cryostat vacuum shell','Ti',ann(4300,230,4295),pose(z=z+136),key,'cold enclosure')
        g.put(key+'-lid','Cryostat closure ring','Ti',ann(4300,5,4050),pose(z=z+253.5),key+'-jacket','vacuum seal')
    for j in range(8):
        x,y=polar(4080,j,8)
        # Longitudinal cooling risers end on the pressure heads.
        g.rod(f'riser{j}','Blanket coolant riser','Mo',(x,y,-6000),(x,y,6000),42,3,'head-1','thermal')
    if FUTURE:
        from future_geometry import converter
        return converter(g)
    return g

@lru_cache(None)
def separator():
    g=Group('Resonant ion separator and split manifold','separator')
    g.put('duct','Alumina sorting duct','ceramic',ann(3300,4400,3280))
    for i in range(5):
        z=(i-2)*810
        g.put(f'rf{i}','Species excitation electrode','Cu',ann(3312,230,3300),pose(z=z),to='duct',role='resonant drive')
    for sign in (-1,1):
        g.put(f'seat{sign}','Separator demountable end ferrule','Ti',ann(3570,95,2950),pose(z=sign*2247.5),to='duct')
    for j in range(8):
        x,y=polar(3150,j,8)
        g.rod(f'blade{j}','Annular pickoff electrode rail','Mo',(x,y,-2200),(x,y,2200),28,to='seat-1',role='ion collection')
    return g

@lru_cache(None)
def condenser_saddle():
    # Flush curved seat on a 220 mm tube with a finite 100 mm flat bond on top.
    x,r,top,length=50.,110.,113.,1050000.
    z=math.sqrt(r*r-x*x)
    a,b=(-x,0,z),(x,0,z)
    edges=[Edge.make_three_point_arc(a,(0,0,r),b),Edge.make_line(b,(x,0,top)),
           Edge.make_line((x,0,top),(-x,0,top)),Edge.make_line((-x,0,top),a)]
    vol=length*(2*x*top-x*z-r*r*math.asin(x/r))
    return Solid.extrude(Face(Wire(edges)),(0,length,0)),vol

@lru_cache(None)
def radiator():
    """One 480 m header with parallel emitting fingers, viewed normal to the wing."""
    if FUTURE:
        from future_geometry import radiator as wetted_radiator
        return wetted_radiator()
    g=Group('Refractory condenser wing','hot radiator')
    g.rod('header','Refractory distribution header','Mo',(-240000,0,0),(240000,0,0),320,2)
    for j in range(24):
        x=(j-11.5)*20000; key=f'condenser{j}'
        g.rod(key,'Longitudinal liquid-metal vapor duct','Mo',(x,0,320),(x,1050000,320),110,1.1,'header','fluid header')
        # A porous annulus represents charged wick inventory. Its density is the liquid-only allocation.
        g.rod(key+'-wick','Liquid-metal charge in wick','Li',(x,0,320),(x,1050000,320),108.9,4,key,'working fluid')
        g.put(key+'-saddle','Arcuate condenser saddle and flat bond','CC',condenser_saddle(),
              pose(x,0,320),key,'thermal saddle')
        for k in range(7):
            g.put(key+f'-fin{k}','Radiating carbon-carbon spreader lamina','CC',slab(19950,149990,.64,180),
                  pose(x,(k+.5)*150000,433.32),key+'-saddle','thermal')
    return g

@lru_cache(None)
def receiver():
    g=Group('Laser service receiver and cold rejection deck','receiver')
    # 4 x 4 replaceable illuminated cells, separate outward-facing cold wings.
    g.put('back','Rounded receiver cold plate','Al',slab(40000,40000,7,1500))
    for i in range(4):
        for j in range(4):
            x,y=(i-1.5)*9800,(j-1.5)*9800
            key=f'pv{i}-{j}'
            g.put(key,'Laser matched junction tile','silicon',slab(9760,9760,.28,80),pose(x,y,3.64),'back','junction conduction')
            g.put(key+'-glass','Receiver optical cover','glass',slab(9760,9760,.4,80),pose(x,y,3.98),key,'optical interface')
    for sign in (-1,1):
        key=f'cold{sign}'
        g.put(key,'Selective cold radiator paddle','Al',slab(60000,100000,1.2,1500),pose(sign*50000,0),to='back',role='coolant manifold')
        for j in range(8):
            x=sign*(22500+j*7800)
            g.rod(key+f'-pipe{j}','Cold two-phase panel tube','Al',(x,-49500,-45.6),(x,49500,-45.6),45,1.5,key,'cold spreader')
    g.put('loom','Insulated receiver bus bend','Cu',trace(((0,0,-3.5),(0,0,-550),(1400,0,-900),(4000,0,-900)),24,90),to='back',role='power')
    return g

@lru_cache(None)
def frame():
    g=Group('Four-chord continuous transfer truss','structure')
    for side in (-1,1):
        for level in (0,1):
            y,z=side*18000,-8000-level*6000
            k=f'chord{side}-{level}'
            g.rod(k,'Continuous composite longeron','CC',(-PITCH/2,y,z),(PITCH/2,y,z),350,40 if FUTURE else 6)
        for j in range(20):
            x=-PITCH/2+j*25000
            end=-8000 if j%2 else -14000
            k=f'diag{side}-{j}'
            g.rod(k,'Alternating Warren truss diagonal','CC',(x,y,-22000-end),(x+25000,y,end),130,3,f'chord{side}-1','truss shear')
            g.link(k,f'chord{side}-0','truss shear')
    for i,x in enumerate((-240000,-130000,-50000,10000,50000,130000,240000)):
        k=f'beam{i}'
        g.rod(k,'Transverse torque tube','CC',(x,-18000,-8000),(x,18000,-8000),280,5,'chord-1-0','frame')
        g.link(k,'chord1-0','frame')
    return g

@lru_cache(None)
def train():
    g=Group('Isotope fusion process train' if FUTURE else 'One terawatt process train','station')
    g.add('keel',frame())
    g.add('reactor',reactor())
    g.add('primary',field_stack('primary nozzle',(3120,4150,5900,8400),18000),pose(z=6217),
          'reactor/head1','ring0-lip-1','thrust seat')
    g.add('separator',separator(),pose(x=-32000))
    g.add('collector',field_stack('collector',(3140,7200,13800,22000),26000),
          pose(-32000,0,-2412,rx=180),'separator/seat-1','ring0-lip-1','collector neck')
    return_x = 216000 if FUTURE else 32000
    g.add('return',field_stack('return nozzle',(1750,2300,3200,4550),13200),
          pose(return_x,0,-2412,rx=180))
    for sub,x,r,z,seat,b in [('hot vessel',0,3970,-6100,'reactor/head-1',3),
                             ('intake',-32000,3190,-2295,'separator/seat-1',2),
                             ('return stage',return_x,1770,-2412+117,'return/ring0-lip-1',6 if FUTURE else 4)]:
        for sign in (-1,1):
            k=f'{sub}-foot{sign}'
            beam_x={2:-50000,3:10000,4:50000,6:240000}[b]
            g.rod(k,sub+' splayed reaction foot','Ti',(beam_x,sign*14000,-8000),(x,sign*r,z),
                  170,10,seat,'thrust seat')
            g.link(k,f'keel/beam{b}','frame')
    # The gas circuit has two separate ports on the upper end plate.
    disk,vol=ann(3330,100)
    for x in (-1200,1200):
        disk=disk-ann(390,120)[0].moved(Pos(x,0))
        vol-=math.pi*390**2*100
    g.put('split','Twin-port separator collector head','Ti',(disk,vol),pose(-32000,0,2345),'separator/seat1','flow seal')
    for gas,dx,ey,zend,tx,r,seat in [('He',1200,-12000,-9750,0,3100,'reactor/head-1'),
                                      ('H',-1200,12000,1200,return_x,1790,'return/ring0-lip-1')]:
        # Smooth service bends keep the opposite plume and the reactor bore clear.
        if gas=='He':
            pts=((-32000+dx,0,2395),(-32000+dx,0,6500),(-32000+dx,ey,6500),
                 (-32000+dx,ey,-12500),(tx,ey,-12500),(tx,0,-12500),(tx,0,zend))
            z2=-6100
        else:
            pts=((-32000+dx,0,2395),(-32000+dx,0,8500),(-32000+dx,ey,8500),
                 (tx,ey,8500),(tx,0,8500),(tx,0,zend))
            z2=-2295
        k=gas+'-channel'
        g.put(k,gas+' swept quasi-neutral transport duct','Ti',trace(pts,400,850,390),to='split',role='gas path')
        recipe=cone(400,r,abs(z2-zend),10) if z2>zend else cone(r,400,abs(z2-zend),10)
        g.put(gas+'-transition',gas+' expansion manifold','Ti',recipe,pose(tx,0,(z2+zend)/2),k,'gas path')
        g.link(gas+'-transition',seat,'gas path')
    for side in (-1,1):
        k=f'wing{side}'
        g.add(k,radiator(),pose(0,side*70000,0,rz=180 if side<0 else 0))
        for j,x in enumerate((-170000,0,170000)):
            pts=((0,18000,-8000),(0,30000,-8000),(0,60000,0),(0,70000,0))
            g.put(k+f'-boom{j}','Splayed hot wing carrier','CC',trace(pts,280,1200,274),pose(x=x,rz=180 if side<0 else 0),to=f'keel/chord{side}-0',role='wing root')
            port = ('supply'+str(int((side*x+240000)//12000))) if FUTURE else 'header'
            if port=='supply20':port='header'
            g.link(k+f'-boom{j}',k+'/'+port,'wing root')
        if FUTURE:
            for pipe,z,port in [('feed',0,'header'),('recirc',2500,'return20')]:
                route=((4000,0,0),(6500,0,0),(9000,5000,0),(9000,70000,0))
                g.put(k+pipe, 'Blanket pumped lithium trunk','Mo',trace(route,900,1200,878),
                      pose(z=z,rz=180 if side<0 else 0),to='reactor/shell',role='thermal')
                g.link(k+pipe,k+'/'+port,'liquid header')
            continue
        pts=((0,3999,0),(0,24000,0),(6000,31000,0),(6000,70000,0))
        g.put(k+'-heat','Blanket to condenser trunk','Mo',trace(pts,310,1500,306),pose(rz=180 if side<0 else 0),to='reactor/shell',role='thermal')
        g.link(k+'-heat',k+'/header','thermal')
    g.add('receiver',receiver(),pose(130000,0,433.32))
    for sign in (-1,1):
        k=f'receiver-pylon{sign}'
        g.rod(k,'Receiver tripod leg','Ti',(130000,sign*15000,-8000),(130000,sign*9000,429.82),110,4,'keel/beam5','frame')
        g.link(k,'receiver/back','cold deck seat')
    cable=((134000,0,-466.68),(134000,0,-4000),(134000,-12000,-4000),
           (134000,-16000,-7000),(6000,-16000,-7000),(4200,-1000,-6000))
    g.put('bus','Conditioned power feeder with relief bends','Cu',trace(cable,32,400),
          to='receiver/loom',role='power')
    g.link('bus','reactor/head-1','power')
    return g

@lru_cache(None)
def station():
    g=Group('Connected twelve-train Caplan station','station')
    for i in range(NTRAIN):
        k=f'train{i:02d}'
        g.add(k,train(),pose((i-(NTRAIN-1)/2)*PITCH,rz=180 if i%2 else 0))
        if i:
            for sign in (-1,1):
                for level in (0,1):
                    g.link(f'{k}/keel/chord{sign}-{level}',f'train{i-1:02d}/keel/chord{-sign}-{level}','continuous splice')
    return g
