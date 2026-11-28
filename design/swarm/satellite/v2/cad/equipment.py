"""Flight equipment. Stock allowances are independently evaluated from the drawing dimensions."""
from core import *
from wings import gear_ring
CTRL='Attitude and navigation';COM='Optical communications';PROP='Magnesium propulsion'
@lru_cache(None)
def wheel():
    g=Group('Skew reaction wheel cartridge',CTRL)
    g.put('foot','Six-hole wheel mounting flange','Al',slab(204,204,4,24,tuple((s*86,t*86,6.4) for s in (-1,1) for t in (-1,1))),pose(z=2))
    g.put('case','Wheel containment band','Al',ann(93,65,90),pose(z=36.5),'foot')
    g.put('cap','Removable annular wheel cover','Al',ann(93,2,76),pose(z=70),'case')
    g.put('pedestal','Wheel bearing pedestal','Al',ann(25,29,12),pose(z=18.5),'foot')
    g.put('race','Wheel spindle bearing','steel',ann(12,25,6.04),pose(z=19),'pedestal')
    # Keyway in both the shaft and hub, adapted from satellite/cad/equipment.py.
    s,v=ann(6,49)
    cut=slab(3,3,25)[0].moved(Pos(0,6.4,8))
    # small curved intrusion is bounded by rectangular removed stock
    g.put('shaft','Wheel keyed motor shaft','steel',stock(s-cut,v-3*1.1*25),pose(z=31),'race','shaft journal')
    hub,v=ann(13,20,6.04)
    tool=slab(3.08,3,22)[0].moved(Pos(0,6.5,0))
    g.put('hub','Keyed flanged rotor hub','Al',stock(hub-tool,v-3.08*2*20),pose(z=42))
    g.put('key','Rotor parallel key','steel',slab(2.98,3.07,19),pose(0,6.435,42),'shaft','wheel torque')
    g.link('key','hub','wheel torque')
    g.put('web','Lightened rotor spider','Al',ann(72,4,13),pose(z=42),'hub','wheel torque')
    holes=[(45*math.cos(j*math.pi/3),45*math.sin(j*math.pi/3),32) for j in range(6)]
    p=parts['Lightened rotor spider']
    for x,y,d in holes:
        p.solid=p.solid-ann(d/2,6)[0].moved(Pos(x,y,42-42));p.stock_mm3-=math.pi*(d/2)**2*4
    g.put('rim','Dynamically balanced flywheel rim','steel',ann(86,18,72),pose(z=42),'web','wheel torque')
    g.put('motor','Motor field windings','Cu',ann(36,14,25),pose(z=19),'pedestal')
    for s in (-1,1):
        for t in (-1,1):
            g.put(f'bolt{s}{t}','Wheel base socket screw','Ti',socket(3,9),pose(s*86,t*86,-.5),'foot','mounting screw')
    return g

@lru_cache(None)
def telescope(optical):
    g=Group('Optical crosslink telescope' if optical else 'Baffled star tracker',COM if optical else CTRL)
    r=70 if optical else 40; l=190 if optical else 100
    prefix='Crosslink ' if optical else 'Tracker '
    g.put('base',prefix+'mounting flange','Al',ann(r+10,5,12),pose(z=2.5))
    g.put('tube',prefix+'light trap barrel','CFRP',ann(r,l,r-2),pose(z=5+l/2),'base')
    for j in range(4):
        g.put(f'stop{j}',prefix+f'knife-edge baffle {j+1}','Al',ann(r-2,1.4,(52 if optical else r*.69)+j*.025*r),pose(z=5+l*(.45+.13*j)),'tube')
    g.put('seat',prefix+'objective retaining ring','Ti',ann(r-2,4,(52 if optical else r*.74)),pose(z=5+l*.30),'tube')
    g.put('lens',prefix+'optical objective','glass',ann(r*.78,5),pose(z=5+l*.30+4.5),'seat',style='optic')
    g.put('detector',prefix+'focal plane','silicon',slab(r*.7,r*.7,3,2),pose(z=6.5),'base')
    if optical:
        g.put('lug','Shutter hinge attachment pad','Al',slab(48,34,9,6,((15,0,7.1),)),pose(61,0,192),'tube')
        g.put('axle','Shutter drive spindle','Ti',ann(3.5,37),pose(76,0,193),'lug','radial fit')
        g.put('motor','Shutter motor rotor','Cu',ann(12,16,3.5),pose(76,0,184),'axle')
        g.put('link','Parked shutter crank','Al',slab(94,16,3,6,((-38,0,7),)),pose(114,0,206),'axle')
        g.put('shade','Parked crosslink aperture shutter','Al',ann(74,1.1),pose(152,0,203.95),'link',style='gold')
        g.put('fsm','Fine-steering mirror','glass',ann(15,3),pose(0,0,27,ry=8),style='optic')
        g.put('flexure','Mirror flexure pedestal','Ti',slab(18,22,21,5),pose(0,0,15.5),'base')
        g.link('fsm','flexure','optical mount')
    for j in range(4):
        a=j*math.pi/2
        g.put(f'screw{j}',prefix+'mounting screw','Ti',socket(2,8),pose((r+5)*math.cos(a),(r+5)*math.sin(a),1),'base')
    return g

@lru_cache(None)
def vane():
    g=Group('Two-axis steering vane',CTRL)
    g.put('base','Vane azimuth mounting cup','Al',ann(58,24,43),pose(z=-78))
    g.put('standoff','Vane clearance standoff','CFRP',cone(45,52,2820,1.15),pose(z=-1486),'base')
    g.put('bearing','Vane azimuth bearing','steel',ann(43,17,32),pose(z=-78),'base')
    g.put('az','Vane rotary table','Ti',ann(34,26,27),pose(z=-69),'bearing')
    g.put('fork','Vane fork bridge','Al',slab(138,58,8,10,((0,0,34),)),pose(z=-52),'az')
    for s in (-1,1):
        g.put('ear'+str(s),'Vane trunnion cheek','Al',slab(74,54,7,15,((17,0,20.1),)),pose(s*63,0,-21,0,-90),'fork')
    g.put('shaft','Vane elevation output shaft','Ti',ann(10,144),pose(z=-4,ry=90),'ear1','radial fit')
    g.link('shaft','ear-1','radial fit')
    g.put('sector','Vane elevation gear','Al',gear_ring(36,1.2,6,10),pose(70,0,-4,0,90),'shaft')
    g.put('hub','Vane batten capture disk','Al',ann(80,5),pose(z=8),'shaft')
    for i in range(4):
        a=math.pi/4+i*math.pi/2;end=(math.cos(a)*2101,math.sin(a)*2101,9.9)
        g.rod(f'bat{i}','Vane diagonal batten','CFRP',(0,0,9.9),end,6,.45,'hub')
    g.put('foil','Tensioned steering foil','Al',slab(3000,3000,.012),pose(z=15.906),'bat0',style='mirror')
    for s in (-1,1):
        g.rod(f'hem{s}','Rolled vane edge stiffener','Al',(-1500,s*1496,12),(1500,s*1496,12),4,.4,'foil')
    g.put('resolver','Vane shaft resolver','Cu',ann(21,7,10),pose(-69,0,-4,0,90),'shaft')
    return g

def jacket(g,id,name,a,b,r,j,to):
    g.rod(id,name+' core','Cu',a,b,r,None,to,'power')
    g.rod(id+'-sleeve',name+' insulation','PI',a,b,r+j,j,id,'insulation')

@lru_cache(None)
def pod():
    g=Group('Gimballed magnesium feed and propulsion pod',PROP)
    # Cartridge, sealed vapour tube and discharge head steer as a single unit. No hot moving seal.
    g.put('tank','Magnesium cartridge pressure shell','Ti',ann(103,764,100.3),pose(z=-601))
    length=40000/(DENS['Mg']*1e-6*math.pi*100**2)
    g.put('billet','Forty-kilogram Mg billet','Mg',ann(100,length),pose(z=-222-length/2))
    g.put('face','Cartridge feed-end orifice','Ti',ann(103,4,22),pose(z=-220),'tank')
    g.link('billet','face','feed face')
    g.put('follower','Billet follower piston','Al',ann(100.28,12,52),pose(z=-228-length),'billet')
    g.put('scraper','Metering face blade','steel',slab(185,9,2,3,((0,0,4),)),pose(z=-221),'billet','metering')
    g.put('drive','Scraper drive spindle','steel',ann(2,24),pose(z=-211),'scraper')
    g.put('break','Evaporator ceramic feed break','ceramic',ann(23,32,22.6),pose(z=-202),'face','sealed feed')
    g.put('gate','Heated chip vaporizer throat','Ti',ann(27,12,9),pose(z=-180),'break','sealed feed')
    g.put('heater','Evaporator heater cuff','Cu',ann(29,12,27),pose(z=-180),'gate','thermal')
    g.put('duct','Rigid heated vapour line','Ti',ann(22.45,106,22),pose(z=-121),'gate','sealed feed')
    g.put('wrap','Duct heater insulating sleeve','ceramic',ann(22.60,106,22.45),pose(z=-121),'duct')
    g.put('neck','Plenum inlet diaphragm','Ti',ann(72,3,21.9),pose(z=-66.5),'duct','sealed feed')
    g.put('plenum','Heated distributor plenum wall','Ti',ann(72,14,69.5),pose(z=-58),'neck','sealed feed')
    port,v=ann(72,3)
    for j in range(16):
        theta=j*math.pi/8
        port=port-ann(4.4,5)[0].moved(Pos(59*math.cos(theta),59*math.sin(theta),0))
    g.put('ports','Sixteen-port discharge showerhead','Ti',stock(port,v-16*math.pi*4.4**2*3),pose(z=-49.5),'plenum','sealed feed')
    g.put('hot-film','Plenum electrical heater dielectric','ceramic',ann(72.2,14,72),pose(z=-58),'plenum','thermal')
    g.put('hot-coil','Dual circuit plenum heater sleeve','Cu',ann(72.35,14,72.2),pose(z=-58),'hot-film','thermal')
    g.put('liner','Ceramic discharge annulus','ceramic',ann(72,47,64),pose(z=-24.5),'ports','sealed feed')
    g.put('inner-wall','Inner ceramic channel wall','ceramic',ann(54,47,48),pose(z=-24.5),'ports','discharge channel')
    g.put('field','Discharge field winding','Cu',ann(79,45,72),pose(z=-33),'liner')
    g.put('yoke','Magnetic return yoke','steel',ann(82,50,79),pose(z=-32),'field')
    g.put('emitter','Dry hollow cathode insert','tungsten',ann(8,30,5.5),pose(80,0,-10),'yoke')
    # Reflective screens around all hot surfaces, open only at the specified apertures.
    for j in range(4):
        rr=106+2*j
        g.put(f'screen{j}',f'Evaporator radiation shield {j+1}','Ti',ann(rr,.05,27.5+j),pose(z=-216+j*.5))
        g.put(f'skirt{j}',f'Hot end shield skirt {j+1}','Ti',ann(rr,9+j*.5,rr-.05),pose(z=-220.5+j*.25),f'screen{j}')
        g.put(f'spacer{j}',f'Ceramic shield stand-off {j+1}','ceramic',ann(2,3+j*.50,1.5),pose(91,0,-217.5+j*.25),'face')
        g.link(f'spacer{j}',f'screen{j}','thermal isolation')
        g.put(f'ductfoil{j}',f'Vapour duct radiation jacket {j+1}','Ti',ann(24+j*1.2,108,23.975+j*1.2),pose(z=-122))
        g.put(f'button{j}',f'Duct shield stand-off {j+1}','ceramic',ann(1.4,2+j*1.2),pose(23+j*.6,0,-166,0,90),'wrap')
        g.link(f'button{j}',f'ductfoil{j}','thermal isolation')
    # Both trunnions on the moving cartridge, supported in bus-mounted yoke at z=-590.
    g.put('strap','Cartridge trunnion band','Al',ann(112,36,103),pose(z=-590),'tank')
    for s in (-1,1):
        g.put(f'journal{s}','Cartridge trunnion','Ti',ann(15,48),pose(s*129,0,-590,0,90),'strap')
        g.put(f'bush{s}','Pod pivot bearing','steel',ann(20,16,15.06),pose(s*145,0,-590,0,90),f'journal{s}','radial fit')
    # Parallel conduction to four separate axial pipe saddles; no thermal credit for a hoop.
    g.put('sink','Processor cold plate','Al',slab(225,225,7,12),pose(0,0,-1000),None)
    g.put('processor','Pod power processor board','FR4',slab(207,152,3,7),pose(0,0,-1005),'sink')
    g.put('foot','Cartridge tail bulkhead','Al',ann(113,16,66),pose(z=-990),'tank')
    g.link('foot','sink','cold wall mount')
    for j in range(4):
        rot=pose(rz=j*90+45)
        # Edge-on petal plane XZ, two full-length pipes with discrete saddle blocks.
        g.put(f'petal{j}','Pod white radiator petal','Al',slab(1100,595,1.6,24),rot@pose(707,0,-765,90),style='radiator')
        g.put(f'spreader{j}','Pod radiator graphite spreader','graphite',slab(1080,575,3,20),rot@pose(707,2.3,-765,90),f'petal{j}','thermal',style='radiator')
        for k in (-1,1):
            z=-765+k*207
            g.put(f'pipe{j}{k}','Titanium heat pipe shell','Ti',ann(7,1120,6.5),rot@pose(697,-7.8,z,0,90))
            # Annular wick liquid inventory wets wall at operating conditions (equivalent film).
            g.put(f'fluid{j}{k}','Wetted heat pipe charge','water',ann(6.5,1118,6.05),rot@pose(697,-7.8,z,0,90),f'pipe{j}{k}')
            for end in (-1,1):
                g.put(f'plug{j}{k}{end}','Welded heat pipe end plug','Ti',ann(7,1.6),rot@pose(697+end*560,-7.8,z,0,90),f'pipe{j}{k}','seal')
            for m,x in enumerate((180,620,1100)):
                s,v=slab(70,24,15,3)
                sh=s-ann(7.05,74)[0].moved(loc(pose(0,0,0,0,90)))
                bond=f'saddle-bond{j}{k}{m}'
                g.put(bond,'Heat pipe saddle bondline','TIM',ann(7.05,70,7),rot@pose(x,-7.8,z,0,90),f'pipe{j}{k}','thermal')
                g.put(f'saddle{j}{k}{m}','Bored heat pipe saddle','Al',stock(sh,v-math.pi*7.05**2*70),rot@pose(x,-7.8,z),bond,'thermal')
                g.link(f'saddle{j}{k}{m}',f'petal{j}','thermal')
        a=(88,-9,-999);b=(174,-9,-972);xf,l=along(a,b)
        g.put(f'ppu-strap{j}','Processor graphite fan-out strap','graphite',slab(58,9,l),rot@xf,'sink','PPU thermal')
        g.link(f'ppu-strap{j}',f'saddle{j}-10','PPU thermal')
        # Hot processor stages/head heat collected by broad pyrolytic lamellae to upper pipe root.
        a=(80,0,-50);b=(178,-8,-558);xf,l=along(a,b)
        g.put(f'head-strap{j}','Head graphite thermal shunt','graphite',slab(75,12,l),rot@xf,'yoke','head thermal')
        g.link(f'head-strap{j}',f'saddle{j}10','head thermal')
    return g
