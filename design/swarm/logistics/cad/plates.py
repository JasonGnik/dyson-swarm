"""Pillow plate layout. Registration and scale derive from the Blender camera."""
import json,math,random,sys
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from detail import *

DEST=ROOT/'renders'
INK='#f2f1e8'; MUTE='#bac9cc'; DIM='#8da6b0'; TEAL='#8ee8d4'; GOLD='#eead76'; RULE='#344d57'; BG='#101d26'
FROOT=Path('/usr/share/fonts/truetype/sand-box/google')
@lru_cache(None)
def font(size,style='body'):
    p={'title':FROOT/'Barlow Condensed/BarlowCondensed-SemiBold.ttf','bold':FROOT/'Barlow Condensed/BarlowCondensed-SemiBold.ttf',
       'body':Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
       'mono':FROOT/'IBM Plex Mono/IBMPlexMono-Medium.ttf'}[style]
    return ImageFont.truetype(str(p),size)
def txt(d,xy,s,size=21,color=INK,style='body',anchor='la'):
    d.text(xy,str(s),font=font(size,style),fill=color,anchor=anchor,stroke_width=0)
def line(d,xy,fill=RULE,w=1):d.line(xy,fill=fill,width=w)
def wrap(d,xy,s,width,size=22,color=MUTE,dy=None):
    x,y=xy;row=''
    for word in s.split():
        test=(row+' '+word).strip()
        if d.textlength(test,font=font(size))>width and row:
            txt(d,(x,y),row,size,color);y+=dy or size+9;row=word
        else:row=test
    if row:txt(d,(x,y),row,size,color)
    return y+(dy or size+9)
def plate(idx,subject,title,description):
    y,x=np.ogrid[:1080,:1920]
    gl=np.exp(-((x-820)/910)**2-((y-475)/520)**2)
    bg=np.stack([n+g*gl for n,g in [(9,13),(20,16),(28,17)]],axis=-1).astype('uint8')
    im=Image.fromarray(bg).convert('RGBA');d=ImageDraw.Draw(im)
    r=random.Random(524)
    for i in range(520):
        a,b=r.randrange(60,1860),r.randrange(205,850);v=r.randrange(32,72)
        d.point((a,b),fill=(v,v+8,v+10,255))
    txt(d,(66,34),'STELLAR ENGINE PROJECT   /   TRANSPORT SYSTEMS',18,TEAL,'mono')
    txt(d,(1854,33),f'LOGISTICS   /   PLATE {idx:02}',18,TEAL,'mono','ra')
    txt(d,(63,62),title,71,INK,'title')
    txt(d,(67,150),description,22,MUTE)
    line(d,[(66,196),(1854,196)],RULE,2)
    return im,d
def footer(d,note):
    line(d,[(66,1001),(1854,1001)],RULE,2)
    txt(d,(66,1024),STATUS,18,TEAL,'mono')
    txt(d,(1854,1024),note,18,MUTE,'body','ra')
def band(d,metrics,y=876):
    line(d,[(66,y),(1854,y)],RULE,2)
    w=1788/len(metrics)
    for i,(label,val) in enumerate(metrics):
        x=67+i*w
        if i:line(d,[(x-18,y+21),(x-18,982)],RULE)
        txt(d,(x,y+17),label.upper(),16,DIM,'mono')
        txt(d,(x,y+39),val,43,INK,'bold')
def scale(d,x,y,px_m,m):
    w=px_m*m
    line(d,[(x,y),(x+w,y)],TEAL,3)
    for xx in (x,x+w/2,x+w):line(d,[(xx,y-5),(xx,y+5)],TEAL,2)
    txt(d,(x+w/2,y-31),f'{m:g} m',16,TEAL,'mono','ma')
def embed(im,key,rect):
    raw=Image.open(WORK/(key+'.png')).convert('RGBA')
    crop=raw.getchannel('A').getbbox()
    if not crop:raise ValueError('empty render '+key)
    x,y,r,b=rect; cw,ch=crop[2]-crop[0],crop[3]-crop[1]
    factor=min((r-x)/cw,(b-y)/ch);sw,sh=int(round(cw*factor)),int(round(ch*factor))
    xx=round((x+r-sw)/2);yy=round((y+b-sh)/2)
    im.alpha_composite(raw.crop(crop).resize((sw,sh),Image.Resampling.LANCZOS),(xx,yy))
    p=load(WORK/(key+'_projection.json'))
    return {k:(xx+(a-crop[0])*factor,yy+(b-crop[1])*factor) for k,(a,b) in p['anchors'].items()},p['px_m']*factor
def marker(d,p,i,delta):
    x,y=p;ex,ey=x+delta[0],y+delta[1]
    s=1 if delta[0]>0 else -1
    line(d,[(x,y),(ex-s*25,ey),(ex,ey)],TEAL,2)
    d.ellipse((x-3,y-3,x+3,y+3),fill=TEAL)
    d.ellipse((ex-16,ey-16,ex+16,ey+16),fill=BG,outline=TEAL,width=2)
    txt(d,(ex,ey),f'{i:02d}',14,TEAL,'mono','mm')
def note(d,x,y,i,title,detail,width=370):
    txt(d,(x,y+4),f'{i:02d}',16,TEAL,'mono')
    txt(d,(x+42,y-2),title,32,INK,'bold')
    wrap(d,(x+42,y+39),detail,width-40,19,MUTE,26)
def save(im,name):im.convert('RGB').save(DEST/('logistics_'+name+'.png'))

def annotated(idx,key,name,title,desc,items,metrics,caveat,mbar):
    im,d=plate(idx,'',title,desc)
    p,scale_factor=embed(im,key,(92,252,1261,806))
    for i,(anchor,offset,h,b) in enumerate(items,1):
        marker(d,p[anchor],i,offset)
        note(d,1334,244+(i-1)*143,i,h,b,490)
    if key=='workshop':
        d.rounded_rectangle((72,214,308,411),radius=5,fill=BG,outline=RULE,width=2)
        txt(d,(84,226),'SUPPORT POLYGON',14,TEAL,'mono')
        cx,cy=189,305
        pts=[(cx+50*math.cos(i*math.pi/3),cy+50*math.sin(i*math.pi/3)) for i in range(6)]
        d.polygon(pts,outline=TEAL,width=2)
        for x,y in pts:d.ellipse((x-3,y-3,x+3,y+3),fill=GOLD)
        line(d,[(cx,cy),(cx+50,cy)],DIM)
        txt(d,(84,368),'6.5 m pad radius',17,MUTE)
    if key=='power':
        d.rounded_rectangle((72,214,432,427),radius=6,fill=BG,outline=RULE,width=2)
        txt(d,(87,226),'COMPUTE BAY  /  DETAIL',15,TEAL,'mono')
        embed(im,'rack',(86,251,230,413))
        wrap(d,(240,267),'Four replaceable cards above their spreaders. Separation enlarged.',175,16,MUTE,22)
    line(d,[(1305,222),(1305,844)])
    scale(d,76,843,scale_factor,mbar)
    band(d,metrics);footer(d,caveat);save(im,name)

def hero():
    a=S['assembly']
    annotated(1,'hero','seed_transporter_hero','Assembling the Mercury transporter',
        'One December 2056 departure carries a complete 10 t workshop. The cold-hold station serves the stack from Earth orbit.',[
        ('stack',(-88,-38),'Departure stack','Three hydrolox stages leave Earth. Three storable stages brake at Mercury before the lander separates.'),
        ('station',(56,44),'Two-berth station',f"{a['orbital_station_t']:.3f} t of fixed facilities includes refrigeration for 189 hydrogen pods."),
        ('loose',(-43,-35),'Dry module','An isolated tandem pod is shown beside the assembly arms. Each module travels inside a launch vehicle.'),
        ('tanker',(65,-38),'Fluid carrier','Separate deliveries fill the stage pods. Station equipment remains in 400 km Earth orbit.')],
        [('Departure wet',f"{S['LEO_t']:,.2f} t"),('First bundle',f"{load(EXPORT/'cad_bom.json')['step_reopen']['seed_transporter']['size_m'][0]:.1f} m wide"),('Cold hold',f"{a['cold_power_kW']:g} kW"),('Assembly campaign',f"{a['launches']} launches")],
        'One orthographic scale. Berth stand-off and docking poses are illustrative. Solar banks are deployed.',10)

def exploded():
    from geometry import STAGE_R
    im,d=plate(2,'','Seven stages from Earth orbit to the surface','Each interface releases after its assigned burn. Full pods and partly filled pods share the same external envelope.')
    p,s=embed(im,'exploded',(120,239,1052,809))
    for i in range(7):
        marker(d,p[f's{i+1}'],i+1,(-63,-26) if i<3 else (53,15))
    for i in range(1,7):
        a=np.array(p[f's{i}']);b=np.array(p[f's{i+1}']);u=(b-a)/np.linalg.norm(b-a)
        v=np.array([-u[1],u[0]]);mid=(a+b)/2+v*18
        for sign in (-1,1):
            tip=mid+sign*8*u
            d.polygon([tuple(tip),tuple(tip-sign*6*u+3*v),tuple(tip-sign*6*u-3*v)],fill=GOLD)
    scale(d,74,843,s,10)
    x0=1110;line(d,[(1083,220),(1083,850)])
    txt(d,(x0,249),'BURN ORDER',16,TEAL,'mono')
    txt(d,(x0,292),'Stage',23,INK,'bold')
    for x,label in [(1329,'Pairs × t'),(1505,'Fill · t'),(1640,'Engines'),(1743,'Wet · t')]:txt(d,(x,293),label,20,INK,'bold')
    names=['Earth 1','Earth 2','Earth 3','Capture 1','Capture 2','Capture 3','Landing']
    for i,(label,st) in enumerate(zip(names,STAGES)):
        y=342+i*55;line(d,[(x0,y-8),(1850,y-8)])
        txt(d,(x0,y),f'{i+1:02}  {label}',22,TEAL if i<3 else GOLD,'bold')
        for x,txtval in [(1329,f"{st['tank_pairs']} × {12 if i<3 else 10}"),(1505,f"{st['prop_t']:,.1f}"),(1640,str(st['engines'])),(1743,f"{st['wet_stack_t']:,.0f}")]:
            txt(d,(x,y),txtval,19,INK,'mono')
    wrap(d,(1111,745),'Pair capacity is nominal. Fill gives the propellant actually loaded. Wet mass includes every downstream stage and its cargo.',705,20,MUTE,27)
    band(d,[('Hydrolox tanks','LH2 gold  /  LOX blue'),('Storable tanks','MMH tan  /  MON-3 copper'),('Departure modules',f"{sum(r['tank_pairs'] for r in STAGES)} tandem pairs"),('Cargo handoff',f"{S['net_t']} t useful")])
    footer(d,'All stages share one scale. Interface gaps and lateral offsets are exaggerated for separation.')
    save(im,'seed_transporter_exploded')

def section():
    annotated(3,'section','seed_transporter_cutaway','Inside two propellant modules',
        'The 2056 stack uses two families of tandem tank modules. The sections expose the spherical envelopes and the distributed load paths.',[
        ('h2',(-60,-30),'Liquid hydrogen','The upper gold hemisphere includes the insulation envelope. Four external chords carry axial load.'),
        ('lox',(-65,28),'Liquid oxygen','The blue lower vessel shares the hydrolox frame. Cross-braces divide the 3.5 m bays into shorter spans.'),
        ('store',(63,-24),'Storable pair','MMH occupies the tan envelope and MON-3 the copper envelope. Separate feeds reach the common engine deck.'),
        ('isolate',(63,27),'Engine isolation','Amber identifies a shut-off valve package in this detail pose. Coordinated shutdown and restart need qualification.')],
        [('Hydrolox module',f'{HY_D:.2f} × {HY_L:.2f} m'),('Storable module',f'{ST_D:.2f} × {ST_L:.2f} m'),('Nominal fill capacity','12 t  /  10 t'),('First-burn load','≈69 MN axial')],
        'Section and nozzles share one scale. Ring seams and fittings enlarged. Fill level and pressure-wall gauge unspecified.',1)
def workshop():
    c=D['cargo_fit']; dark=D['surface_acceptance']
    annotated(4,'workshop','landed_workshop','Unloading the polar workshop',
        'The two cranes, dark-power cabinet and inverters arrive on the first lander. The mill and controller are shown after top offload.',[
        ('battery',(67,-37),'Dark-power cabinet','The near wall is removed to expose 32 battery drawers. Either inverter can energize the first crane.'),
        ('crane',(72,-73),'Independent hoists',f"Two 8 m cranes serve a {c['crane_far_corner_m']:.2f} m far corner. Heaviest lift is 2.45 t against a 3 t design test."),
        ('mill',(-43,-40),'Workshop equipment','The press leaves first, followed by metrology unit 2 and the mill. The 19 articles support a metered 32 kWh coupon test.'),
        ('feet',(-54,36),'Landing gear','Six 2 m pads bear the platform. Stability depends on the loaded center of mass and the site bearing strength.')],
        [('Customer equipment',f"{S['net_t']:.1f} t"),('LOG facilities','11.7 t'),('Touchdown design case',f"{HAND['design_touchdown_max_t']:.2f} t"),('111-day dark reserve',f"{dark['margin_Wh']/1000:.1f} kWh margin")],
        'Local dimensions at one scale. Ground staging and boom poses illustrative. The cabinet and crane load paths need testing.',2)
def power():
    annotated(5,'power','power_service_hero','Two generators serve two compute racks',
        'One flight brings both wired customers to the 0.65 AU lane. Each generator, rack and electric transfer pod stays mechanically attached.',[
        ('solar',(-62,38),'Silicon wings',f"Each generator deploys four {WING_W:g} × {WING_L:g} m wings. The combined installed generator mass is {INNER['generator_installed_t']:.3f} t."),
        ('host',(-83,26),'Metered compute rail','Each host has 24 radiator bays and 96 replaceable cards. The hot PV deck and cold rack have separate thermal paths.'),
        ('feed',(-74,-36),'Protected local feeder','The 3 m root carries a 1 kV branch to the host. Commissioning includes isolation, restart and a metered job.'),
        ('pod',(81,5),'Independent SEP pod','Fifteen ion heads face aft. The gimbal must preserve array pointing and clear both cold faces throughout thrusting.')],
        [('Conditional load',f"{INNER['useful_load_kW']:.0f} kW average"),('Installed generators',f"{INNER['generator_installed_t']:.3f} t"),('Retained packaging',f"{2*INNER['package_each_kg']:.1f} kg"),('Modeled insertion',INNER['transfer']['arrival'])],
        'Each vehicle at one scale. Separation between vehicles is illustrative. Service is conditional on rail acceptance.',10)
def service():
    annotated(6,'service','propulsion_detail','The inner-lane electric pod',
        'One pod travels with each industrial generator. The electric heads and their cold faces belong to the lane flight.',[
        ('heads',(-65,43),'Staggered heads','Fifteen gridded heads have dedicated processors and aft-facing grids. One failed head is included in the sizing case.'),
        ('xe',(-69,-38),'Xenon bottles',f"Five spheres store {INNER['transfer']['flight_gas_kg']:,.1f} kg of xenon per pod. Pressure and usable density need proof."),
        ('leaf',(45,-55),'Heat-rejection leaves','Six 2 × 3 m leaves expose two faces. Wing and gimbal interference remain to be checked through the steering envelope.'),
        ('pump',(79,24),'Coolant roots','Two pump and hinge packages serve the folded banks. Traces represent the heat-transport routes.')],
        [('Active mission','2054 Earth departure'),('Head diameter','0.50 m'),('Peak thruster input',f"{INNER['transfer']['peak_thruster_kW']:.1f} kW"),('One-leaf-out capacity',f"{INNER['cold_rejection_one_leaf_out_kW']:.1f} kW")],
        'Pod at one scale. Grid and pipe features are illustrative. Design capacity assumes the modeled thermal attitude.',1)
def pilot():
    r=D['near_Earth']['records'][1]
    annotated(7,'pilot','local_feeder','The near-Earth power customer',
        'A dedicated launch places a single III–V generator and its compute host in the 750 km reference orbit.',[
        ('solar',(-67,39),'Near-Earth generator','The solar cassette pattern follows the 1 AU flight article. The silicon lane generator has a separate parts bill.'),
        ('host',(62,-48),'Compute host','Twenty-four bays reject heat from 96 cards. Daylight compute is suspended through the modeled eclipse.'),
        ('feed',(-72,-29),'Three-metre root','Protected supply and return run from the generator to the host. Useful work is metered downstream of conversion.'),
        ('battery',(72,43),'Eclipse support','Six LFP cassettes supply shutdown and restart loads. The separate orbit kit handles drag and retirement.')],
        [('Conditional average',f"{r['useful_load_kW']:.1f} kW"),('Ten-year useful energy',f"{r['lifetime_useful_GWh']:.2f} GWh"),('Ten-year net',f"+{r['net_useful_less_input_GWh']:.2f} GWh"),('Mean eclipse',f"{D['near_Earth']['eclipse_hours']*60:.1f} min")],
        'Single spacecraft at one scale. Cell traces and conductor diameters are enlarged for legibility.',5)
def feeder():
    r=D['near_Earth_100m']['records'][1]
    annotated(8,'feeder','standoff_feeder','A longer feeder moves the customer away',
        'This near-Earth alternative adds the BEAM carrier between the solar source and the host’s included 3 m root.',[
        ('wing',(-62,18),'Solar source','The power source remains the near-Earth generator. The ten-year ledger charges the additional feeder hardware.'),
        ('root',(61,-32),'Source disconnect','The protected 1 kV supply and return run on electrically isolated supports. Endpoints include metering.'),
        ('feed',(71,3),'Triangular carrier','Three longitudinal chords and diagonal ties form fifty 2 m bays. Cable motion and deployed modes need qualification.'),
        ('rack',(62,10),'Remote compute rack','The same customer receives conditioned power. The longer path adds conductor and converter losses.')],
        [('Additional span',f'{FEEDER:g} m'),('Installed feeder',f"{BEAM['feeder_installed_kg']:.1f} kg"),('Average load',f"{r['useful_load_kW']:.1f} kW"),('Ten-year net',f"+{r['net_useful_less_input_GWh']:.2f} GWh")],
        'Generator, carrier and host at one scale. Cable diameters may be subpixel. Endpoint fittings are illustrative.',10)
def port():
    pt=D['mercury_to_ring']['port']
    annotated(12,'port','export_port_option','The conditional Mercury export port',
        'The surface pad, chemical exporter and orbital receiving node require separate financing and commissioning.',[
        ('pad',(55,38),'Ground plant','Twenty deck panels support transfer skids, oxygen conditioning and hydrogen coldheads. Clean transfer requires certification.'),
        ('crane',(-52,-46),'Mobile handling','A mobile crane positions the stage and skids. The surface campaign includes tooling and witness standards.'),
        ('lift',(-62,30),'Independent exporter','This two-pod vehicle carries its own engine. The first orbital terminal uses a separate one-pod launch.'),
        ('receiver',(65,-25),'Orbital receiver','A docking node, two capture arms, pressure-test cart and independent power equipment complete the orbital kit.')],
        [('Surface plant',f"{pt['surface_t']:.1f} t"),('Orbital terminal',f"{pt['orbit_t']:.1f} t"),('Additional surface flights',str(pt['extra_10t_surface_flights'])),('Qualified throughput',f"{pt['qualified_kg_yr']} kg/year")],
        'Components at one scale. Exporter and orbital receiver displaced for inspection. No site is commissioned.',2)
def fleet():
    im,d=plate(9,'','Vehicles on a common scale','The Mercury stack is assembled in orbit. The inner-lane mission instead packs two generators and their hosts into eight launch crates.')
    p,s=embed(im,'fleet',(83,238,1824,722))
    labels=[('cargo','Cargo',-25,34),('tanker','Tanker',-4,67),('depot','Depot',4,34),('hls','Crew HLS',6,67),
            ('transporter','Workshop stack',0,50),('crates','8 crates',-13,39),('falcon','Falcon 9',-11,73),('heavy','Heavy',3,39),('orion','Orion',4,74),('human','1.75 m',36,42)]
    for k,lab,dx,dy in labels:
        x,y=p[k];line(d,[(x,y+3),(x+dx,y+dy-4)],TEAL,1);txt(d,(x+dx,y+dy),lab,17,TEAL,'mono','ma')
    scale(d,77,847,s,10)
    band(d,[('Starship reference',f'Ø {SHIP_D:g} × {SHIP_H:g} m'),('With Super Heavy',f'{BOOST_H+SHIP_H:g} m'),('Crate bundle','3.4 × 1.7 × 13.6 m'),('Requested clear bay','Ø 4.10 × 14.6 m')])
    footer(d,'One orthographic scale. Provider hulls and interfaces are illustrative. Extended-fairing fit awaits approval.')
    save(im,'fleet_lineup')

def clearance():
    im,d=plate(13,'','Where electric thrust is thermally available','The original Mercury-carrier radiator remains a comparison case. The selected inner-lane pod has its own radiator and duty budget.')
    p,s=embed(im,'legacy',(87,256,978,754))
    marker(d,p['plane'],1,(45,47));marker(d,p['head'],2,(-50,-33));scale(d,78,831,s,5)
    txt(d,(71,780),'R1 COMPARISON GEOMETRY',17,GOLD,'mono')
    line(d,[(1008,220),(1008,852)])
    txt(d,(1053,244),'Cold faces point away from each other',35,INK,'bold')
    wrap(d,(1054,297),'01    Each bank has five 4 × 8 m plates in one plane. The Sun lies edge-on to the radiators. The ray model includes a ±1° pointing error.',744,21,MUTE,31)
    wrap(d,(1054,407),'02    In low Mercury orbit the hot planetary disk fills too much of the cold-side sky. The historical carrier inhibits thrust during this phase.',744,21,MUTE,31)
    line(d,[(1054,522),(1837,522)])
    txt(d,(1054,548),'One-panel-out net rejection',30,INK,'bold')
    thermal=D['thermal_LEGACY_SEP']
    for i,idx in enumerate([0,3]):
        r=thermal[idx];txt(d,(1054,611+i*58),'300 km  /  limb plane' if i==0 else '20 radii  /  planet normal',19,MUTE,'mono')
        txt(d,(1820,598+i*58),f"{r['failed_one_panel_kW']:+,.1f} kW",31,GOLD if i==0 else TEAL,'bold','ra')
    wrap(d,(1054,744),'Negative capacity means the environment heats the panel. The chemical landing stages have a separate shield and tank heat budget.',748,19,MUTE,27)
    band(d,[('Legacy heat load','125.3 kW'),('Legacy panel field','320 m²'),('New pod leaves','6 × 2 × 3 m'),('New pod · one leaf out',f"{INNER['cold_rejection_one_leaf_out_kW']:.1f} kW")])
    footer(d,'Corrected R1 assembly at one scale. Wings omitted for visibility. R2 thermal values refer to stated attitudes.')
    save(im,'clearance_detail')

VIEWS={'hero':hero,'exploded':exploded,'section':section,'workshop':workshop,'power':power,'service':service,'pilot':pilot,'feeder':feeder,'fleet':fleet,'port':port,'legacy':clearance}
if __name__=='__main__':
    for k in sys.argv[1:] or VIEWS:VIEWS[k]()
