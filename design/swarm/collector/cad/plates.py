"""Pillow sheet composition from exact Blender projections and the COL r2 records."""
import json,math,random,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from detail import *
WORK=Path(sys.argv[1])
DEST=ROOT/'renders'
FONT=Path('/usr/share/fonts/truetype/sand-box/google')
BG=(12,22,29);TEXT=(231,236,233);LIGHT=(171,191,192);MUTE=(130,155,158)
TEAL=(113,219,206);GOLD=(235,174,103);RULE=(54,78,83)
def font(f,n):
    paths={'text':FONT/'Barlow/Barlow-Regular.ttf','medium':FONT/'Barlow/Barlow-SemiBold.ttf',
           'title':FONT/'Barlow Condensed/BarlowCondensed-SemiBold.ttf','mono':FONT/'Space Mono/SpaceMono-Regular.ttf'}
    return ImageFont.truetype(str(paths[f]),n)
def put(d,p,s,n=24,f='text',fill=TEXT,anchor=None):
    d.text(p,s,font=font(f,n),fill=fill,anchor=anchor,stroke_width=0)
def wrap(d,x,y,s,width,n=24,fill=LIGHT):
    line='';ft=font('text',n)
    for w in s.split():
        proposed=(line+' '+w).strip()
        if d.textlength(proposed,font=ft)>width and line:
            put(d,(x,y),line,n,fill=fill);line=w;y+=n+3
        else:line=proposed
    put(d,(x,y),line,n,fill=fill)
    return y+n+3

OP=I['operating_point'];W2=WIRE['scenarios'][1]
# (heading, deck, subject, explanatory text, labels, metric/value, scale, scale caveat)
CONFIG={
'hero':('Industrial silicon collector','The PV spans 52.1 m. Eight tip vanes extend the industrial article to 62.0 m.','Deployed assembly',[
 ('PV cassettes',f"{I['area_m2']:.0f} m² across four wings. Each wing carries 25 replaceable cassettes."),
 ('Photon vanes','Eight 3 × 3 m reflectors trim the orbit. Teal arrows show force direction. PV cant is ±23.5°.'),
 ('Magnesium pod','A pod on each 5 m mast draws from solid magnesium. Industrial xenon inventory is 0 kg.'),
 ('Optional compute leaves','Two 13 × 6 tile banks carry the 100 kW customer and reject its heat.')],
 ('GENERATOR ALONE',f"{I['mass_kg']:.2f} kg wet"),10,'Deployed geometry to scale. Fold seams emphasized.'),
'exploded':('How a wing comes together','Assembly order from the central yoke to the five longitudinal power stations.','Assembly interfaces',[
 ('Cassette bank','Five strips by five stations per wing. Each tray unfolds into a 1.25 × 5 m blanket.'),
 ('Twin edge booms','Ten keyed tube sections form each 25 m rail. Cross battens bridge the rails.'),
 ('Distributed conversion','At each station an MPPT case rejects heat through two edge-on fins.'),
 ('Customer connector','A 4 m feeder crosses the interlocked 1 kV port. Eight converters feed 48 V trunks.')],
 ('CASSETTES PER ARTICLE','100 × 6.25 m²'),10,'Part sizes to scale. Wing roots, blankets, fins and leaves separated.'),
'cutaway_pv_stack':('Inside a silicon blanket','Exploded pair of cells straddling one electrically bridged fold seam.','Layer order • Sun to rear',[
 ('Segmented cover','50 µm glass over each 60 mm cell. The 61 mm slip ends short of the fold.'),
 ('Active silicon','60 µm silicon on 62.5 mm pitch. Contact fingers are illustrative.'),
 ('Bond and traces','20 µm bond pads. Two copper traces per cell bridge the flex joint.'),
 ('Carrier and hinge','25 µm polyimide carrier with a 0.12 mm hinge tape at the inactive seam.'),
 ('Rear emitter','12 µm dielectric finish radiates heat from the rear of the blanket.')],
 ('INSTALLED ACTIVE CELLS',f"{PART['Diced active cells']['count']:,}"),.02,'Plan dimensions to scale. Five sheet gauges ×15. Layer gaps enlarged.'),
'detail_radiator':('Heat leaves the compute tile','Sixty-four package sites conduct heat through copper pads into a dry aluminium plate.','Thermal path',[
 ('Lifted service card','Four packages on each 245 mm open-grid board. One of sixteen cards is raised.'),
 ('Package contact','A 20 mm package bears on a 32 mm copper pad and solid interface film.'),
 ('Emitting faceplate','A 1.2 mm plate spreads heat to two coated faces. Cutouts preserve the rear sky view.'),
 ('Branch isolation','Each tile has a fused 48 V feed. One open branch isolates that tile.')],
 ('PLATE  /  JUNCTION',f"{OP['plate_K']:.1f} K  /  {OP['junction_K']:.1f} K"),.2,'Tile planform to scale. Card and coating gaps expanded to expose interfaces.'),
'detail_transmitter':('Optical service witness','A fixed diffuse emitter powers the logger on a shaded, detached service pallet.','Optional service instrument',[
 ('Source DC meter',f"{WIRE['source_DC_W']:.2f} W from the service branch supplies 2.00 W at the LED board."),
 ('Open service gap',f"{WIRE['P_beamed_W']:.2f} W diffuse optical output. The opposed faces are 2.00 m apart."),
 ('Shaded Si receiver','Eight 96 mm segments behind a 400 × 200 mm cover charge the logger’s store.'),
 ('Receiver DC meter',f"{W2['net_rail_W']*1000:.3f} mW available for the {W2['logger_load_W']*1000:.2f} mW logger at this gap.")],
 ('PRODUCTION HIGH-POWER HEADS',str(I['transmitter_count'])),.25,'Main gap and envelopes to scale. Detail windows enlarged independently.'),
'detail_bus_avionics_propulsion':('Flight control and magnesium propulsion','A section through one outboard pod exposes the solid-metal cartridge and the dry heat path.','Propulsion and avionics',[
 ('Solid Mg cartridge','Each pod carries a 30 kg billet in a Ø225 mm can. The middle of the housing is cut away.'),
 ('Power and control','A protected 1 kV feeder serves the 1.2 kW pod processor. The hub holds four batteries and four skew wheels.'),
 ('Dry heat rejection','Four 0.5 × 1 m petals flank each head. Two sealed Ti–water heat pipes serve each petal.'),
 ('Gimballed head','Four dry emitters ring the Ø180 mm head. The dashed arc marks the outward gimbal hemisphere. Plume limits are open.')],
 ('INDUSTRIAL PROPELLANT','60 kg Mg  /  0 kg Xe'),.4,'Pod envelopes to scale. Cartridge section open. Hub inset independently enlarged.'),
'stowed':('The three-rack launch package','One equipment rack and two identical user racks divide the generator and its customer.','Transport configuration',[
 ('G • generator equipment','80 boom sections above the hub. R3 pod cartridges and folded vane packs occupy the ends.'),
 ('U1 • blanket trays','Two banks of 25 trays. Nesting posts carry restraint loads around the glass.'),
 ('U2 • customer tiles','Two stacks of 39 tiles per user rack. End stops and axial ties feed the frame.'),
 ('Handling scale','The 1.75 m figure stands outside the cargo. Dust covers are removed for inspection.')],
 ('THREE EMPTY RACKS + RESTRAINTS',f"{NEST['packaging_kg']:.2f} kg"),1,'Rack envelopes and figure to scale. Revised G packing is illustrative and awaits carrier acceptance.'),
'compute_host':('The wired compute host','Two 13 m leaves carry the customer electronics and use their outer surfaces as radiators.','Customer distribution',[
 ('Radiating tile','Each 1 m² spreader carries 16 service cards with four packages per card.'),
 ('Endpoint conversion','Eight isolated 1 kV to 48 V converters have independent graphite-backed fins.'),
 ('Distribution rail','A 14 m pair of aluminium bars follows each leaf. Fused branches serve individual tiles.'),
 ('Second leaf','The two leaves add 156 m² of tile planform. The incoming solar wings are omitted here.')],
 ('INCREMENT ABOVE GENERATOR',f"{H['host_increment_kg']:,.2f} kg"),5,'Leaf and hub dimensions to scale. Board population shown as a surface pattern.'),
'swarm_patch':('A patch of the industrial lane','A local tangent-plane study of the comparative grid at 0.65 AU.','Formation geometry',[
 ('Illustrative population','18 along-track slots by 16 adjacent radii give 288 instanced generators.'),
 ('Along-track pitch','Neighbouring slot centres are 2 km apart. Alternate rows have a phase offset.'),
 ('Radial separation','The trial grid reserves 2 km between radii. Each glyph is 16× its physical size.')],
 ('DENSE FLIGHT ADMISSION','0 articles'),5000,'Centre spacing to scale. Hardware ×16. Backside fill and solar glare are illustrative.'),
}
ORDER=['hero','exploded','cutaway_pv_stack','detail_radiator','detail_transmitter','detail_bus_avionics_propulsion','stowed','family_lineup','compute_host','swarm_patch']
OFF={
'hero':[(-46,57),(-27,-57),(-64,48),(51,-40)],'exploded':[(36,-46),(25,53),(-39,45),(43,-30)],
'cutaway_pv_stack':[(20,-46),(-49,-32),(46,44),(57,-30),(-41,39)],
'detail_radiator':[(44,33),(40,-38),(-49,23),(-45,46)],'detail_transmitter':[(-40,-44),(0,-41),(-48,38),(46,-45)],
'detail_bus_avionics_propulsion':[(-60,-12),(50,32),(-35,-40),(46,41)],'stowed':[(-18,-53),(-47,28),(46,32),(35,-40)],
'compute_host':[(31,-45),(-65,49),(11,54),(-45,-20)],'swarm_patch':[(-38,24),(28,-38),(32,42)]}
def sky(name):
    y,x=np.mgrid[:1080,:1920]
    glow=np.exp(-((x-640)/1010)**2-((y-410)/690)**2);bg=np.zeros((1080,1920,3),np.uint8)
    rgb=np.array([8,16,23])+glow[:,:,None]*np.array([9,15,18])
    if name=='swarm_patch':
        dist=np.sqrt(((x-1220)*1.0)**2+((y-236)*1.05)**2)
        glow=np.exp(-dist/115)*65+np.exp(-dist/20)*100
        rgb+=glow[:,:,None]*np.array([1.5,.91,.37])
    bg[:]=np.clip(rgb,0,255);im=Image.fromarray(bg).convert('RGBA');d=ImageDraw.Draw(im)
    rnd=random.Random(283)
    for _ in range(450 if name=='swarm_patch' else 165):
        x=rnd.randint(40,1396);y=rnd.randint(185,932);v=rnd.randint(35,90)
        d.point((x,y),fill=(v,v+9,v+15))
    if name=='swarm_patch':
        d.ellipse((1211,227,1229,245),fill=(255,230,164))
    return im
def base(name,title,deck):
    im=sky(name);d=ImageDraw.Draw(im)
    put(d,(55,27),'STELLAR ENGINE PROJECT   /   COLLECTOR ENGINEERING',19,'mono',TEAL)
    put(d,(54,55),title,79,'title');put(d,(57,147),deck,28,fill=LIGHT)
    put(d,(1863,33),'COL   /   INDUSTRIAL R3  •  PILOT R2',20,'mono',LIGHT,'ra')
    put(d,(1863,72),f"{ORDER.index(name)+1:02d}  /  10",41,'title',TEXT,'ra')
    d.line((56,196,1864,196),fill=RULE,width=2)
    return im
def crop_ink(name):
    im=Image.open(WORK/(name+'.png')).convert('RGBA')
    return im.crop(im.getchannel('A').point(lambda v:255 if v>14 else 0).getbbox())
def preview(im,name,box,caption):
    x,y,w,h=box;d=ImageDraw.Draw(im)
    d.rounded_rectangle((x,y,x+w,y+h),radius=6,fill=(16,30,37),outline=RULE,width=1)
    put(d,(x+12,y+7),caption,16,'mono',TEAL)
    src=crop_ink(name);src.thumbnail((w-22,h-34),Image.Resampling.LANCZOS)
    im.alpha_composite(src,(int(x+(w-src.width)/2),int(y+26+(h-28-src.height)/2)))
def sidebar(im,heading,labels,metric):
    d=ImageDraw.Draw(im);x=1430;right=1864
    d.line((x-22,218,x-22,930),fill=RULE,width=1)
    put(d,(x,224),heading.upper(),20,'mono',TEAL)
    y=278;gap=107 if len(labels)>4 else 131
    for i,(a,b) in enumerate(labels):
        put(d,(x,y+2),f'{i+1:02}',18,'mono',GOLD)
        put(d,(x+48,y-5),a,31,'title')
        wrap(d,x+48,y+35,b,right-x-50,23)
        y+=gap
    d.line((x,831,right,831),fill=RULE)
    put(d,(x,851),metric[0],16,'mono',TEAL)
    put(d,(x,875),metric[1],40,'title')
def footer(im,scale,px,caveat):
    d=ImageDraw.Draw(im);x=58;y=948
    length=scale*px
    d.line((x,y,x+length,y),fill=TEXT,width=2)
    for v in [0,.5,1]:
        d.line((x+length*v,y-5,x+length*v,y+6),fill=TEXT,width=2)
    val=f'{scale*1000:g} mm' if scale<1 else f'{scale/1000:g} km' if scale>=1000 else f'{scale:g} m'
    put(d,(x+length+14,y-14),val,19,'mono')
    put(d,(1864,y-15),caveat,22,'text',LIGHT,'ra')
    d.line((56,985,1864,985),fill=RULE,width=2)
    put(d,(56,1009),'UNVERIFIED concept CAD - swarm v2 (r2)',22,'medium',TEXT)
    put(d,(1864,1010),'JASON KING   /   STELLAR ENGINE PROJECT',17,'mono',MUTE,'ra')
def marker(d,k,anchor,off):
    x,y=anchor;dx,dy=off;u,v=x+dx,y+dy
    d.line((x,y,x+dx*.55,v,u,v),fill=(13,26,32),width=5)
    d.line((x,y,x+dx*.55,v,u,v),fill=GOLD,width=2)
    d.ellipse((x-3,y-3,x+3,y+3),fill=GOLD)
    d.ellipse((u-16,v-16,u+16,v+16),fill=(11,25,31),outline=GOLD,width=2)
    put(d,(u,v),f'{k:02}',15,'mono',TEXT,'mm')
def select_box(render,w,h,avoid=()):
    a=np.asarray(render.getchannel('A'))>20
    sites=[(62,216),(1367-w,216),(62,908-h),(1367-w,908-h)]
    def cost(p):
        x,y=p
        lost=a[y-5:y+h+5,x-5:x+w+5].sum()
        for q in avoid:
            if x-22<q[0]<x+w+22 and y-22<q[1]<y+h+22:lost+=w*h
        return lost
    x,y=min(sites,key=cost);return (x,y,w,h) if cost((x,y))<w*h*.045 else None
def swept(im,box):
    x,y,w,h=box;d=ImageDraw.Draw(im);d.rounded_rectangle((x,y,x+w,y+h),5,fill=(16,30,37),outline=RULE)
    put(d,(x+12,y+8),'WING SWEEP  /  END VIEW',15,'mono',TEAL)
    # Project the two ±y wing sections about their true long axes.
    cx,cy=x+w/2,y+72;factor=(w-60)/(2*YMAX)
    for sy in [-1,1]:
        center=cx+sy*YC*factor
        a=CANT*math.pi/180;hw=W/2*factor
        d.line((center-hw,cy,center+hw,cy),fill=MUTE,width=1)
        for sign in [-1,1]:
            v=sy*sign*a
            d.line((center-hw*math.cos(v),cy+hw*math.sin(v),center+hw*math.cos(v),cy-hw*math.sin(v)),fill=TEAL if sign==1 else RULE,width=2)
        d.ellipse((center-3,cy-3,center+3,cy+3),fill=GOLD)
    d.line((cx,cy-3*factor,cx,cy+3*factor),fill=TEXT,width=3)
    put(d,(x+12,y+h-28),f'±{CANT:.1f}°   •   leaf edge at centre',17,'text',LIGHT)
def draw_plate(name):
    title,deck,heading,labels,metric,scale,caveat=CONFIG[name]
    im=base(name,title,deck);art=Image.open(WORK/(name+'.png')).convert('RGBA');im.alpha_composite(art)
    data=read(WORK/(name+'.json'));coords=data['anchors'];d=ImageDraw.Draw(im)
    if name=='swarm_patch':
        for seg in data.get('guides',[]):
            d.line([tuple(p) for p in seg],fill=TEAL,width=2)
    if name=='detail_bus_avionics_propulsion' and data.get('guides'):
        curve=data['guides'][0]
        for j in range(0,len(curve)-1,2):
            d.line([tuple(p) for p in curve[j:j+2]],fill=GOLD,width=2)
    if name=='hero':
        for start,finish in data.get('guides',[]):
            x,y=start;u,v=finish
            d.line((x,y,u,v),fill=TEAL,width=2)
            ang=math.atan2(v-y,u-x)
            points=[(u,v)]+[(u-8*math.cos(ang+t),v-8*math.sin(ang+t)) for t in [-.46,.46]]
            d.polygon(points,fill=TEAL)
    if name=='detail_transmitter':
        a,b=coords[0],coords[2]
        for k in range(3,57,2):
            ts=[k/60,(k+1)/60];xy=[tuple(a[j]*(1-t)+b[j]*t for j in [0,1]) for t in ts];d.line(xy,fill=(140,109,79),width=2)
        preview(im,'witness_source',(65,218,403,212),'SOURCE  /  DIFFUSER LIFTED')
        preview(im,'witness_receiver',(917,696,445,219),'RECEIVER  /  SHADED FACE')
    sidepoints=[(a[0]+o[0],a[1]+o[1]) for a,o in zip(coords,OFF[name])]
    if name in ('hero','exploded','detail_radiator','compute_host','detail_bus_avionics_propulsion'):
        size=(320,148) if name=='hero' else (318,151)
        box=select_box(art,*size,avoid=sidepoints)
        if box:
            if name=='hero':preview(im,'generator',box,'GENERATOR ALONE  /  OPPOSED CANT')
            elif name=='exploded':swept(im,box)
            elif name=='detail_bus_avionics_propulsion':preview(im,'industrial_hub',box,'AVIONICS  /  OPEN HUB')
            elif name=='detail_radiator':preview(im,'mppt_fin',box,'SEPARATE MPPT  /  TWIN FINS')
            else:preview(im,'detail_radiator',box,'ONE TILE  /  CARD CUTAWAY')
    for i,(a,o) in enumerate(zip(coords,OFF[name])):marker(d,i+1,a,o)
    sidebar(im,heading,labels,metric);footer(im,scale,data['px_m'],caveat)
    im.convert('RGB').save(DEST/('collector_'+name+'.png'))

def at_scale(im,name,centre,px):
    src=crop_ink(name);ratio=px/read(WORK/(name+'.json'))['px_m']
    size=tuple(max(1,round(v*ratio)) for v in src.size)
    out=src.resize(size,Image.Resampling.LANCZOS)
    im.alpha_composite(out,(round(centre[0]-size[0]/2),round(centre[1]-size[1]/2)))

def family():
    im=base('family_lineup','The collector family','One mechanical interface supports two cell technologies, attached computing and a factory feeder.')
    d=ImageDraw.Draw(im);px=6.35
    # All four articles use the same camera attitude and isotropic image scale.
    for i,(key,title,line) in enumerate([
            ('generator','Industrial generator',f"Mercury-built Si  /  {I['mass_kg']:.2f} kg"),
            ('pilot','Near-Earth pilot',f"Earth-built III–V  /  {E['mass_kg']:.2f} kg"),
            ('hero','Industrial compute article',f"Si + local customer  /  {I['installed_system_mass_kg']:,.2f} kg"),
            ('pilot_host','Pilot compute article',f"III–V + local customer  /  {E['installed_system_mass_kg']:,.2f} kg")]):
        x=57+(i%2)*679;y=212+(i//2)*275
        put(d,(x,y),title,31,'title');put(d,(x,y+40),line,20,'text',LIGHT)
        at_scale(im,key,(x+320,y+164),px)
        d.line((x,y+260,x+636,y+260),fill=RULE)
    put(d,(57,771),'Stand-off factory connection',30,'title')
    put(d,(57,810),'The same generator connects to the separately procured 100 m feeder.',22,'text',LIGHT)
    x,y=64,880;end=x+100*px
    d.line((x,y,end,y),fill=TEAL,width=4)
    for xx in (x,end):
        d.ellipse((xx-6,y-6,xx+6,y+6),fill=BG,outline=TEAL,width=2)
    put(d,(x,y+10),'GENERATOR PORT',15,'mono',MUTE)
    put(d,(end,y+10),'CUSTOMER PORT',15,'mono',MUTE,'ra')
    # Two-metre service pair at this sheet scale.
    put(d,(55,848),'100 m',17,'mono',TEAL)
    put(d,(760,810),'Service witness',23,'title')
    at_scale(im,'detail_transmitter',(785,871),px)
    d.line((793,870,808,855,819,855),fill=GOLD,width=1)
    put(d,(823,844),'2 m',16,'mono',GOLD)
    put(d,(951,771),'Local-material reference',27,'title')
    put(d,(951,809),f"{LOCAL['reference']['mass_kg']:,.2f} kg  /  common exterior, side elevation",18,'text',LIGHT)
    cx,cy=1152,878
    for sign in (-1,1):
        x0,x1=sorted((cx+sign*XROOT*px,cx+sign*XTIP*px))
        h=W*math.sin(math.radians(CANT))*px/2
        d.rectangle((x0,cy-h,x1,cy+h),fill=(44,76,99),outline=(108,141,155))
        vx=cx+sign*VANE_CX*px;hw=VANE_SIDE*px/2;vh=hw*math.sin(math.pi/4)
        d.rectangle((vx-hw,cy-vh,vx+hw,cy+vh),outline=GOLD)
    d.line((cx,cy-MAST[0]*px,cx,cy+MAST[0]*px),fill=TEXT,width=2)
    sidebar(im,'Configurations',[
        ('Industrial source',f"{I['orbit_radius_AU']:.2f} AU sparse-lane study. Tip vanes trim the orbit and two Mg pods supply backup thrust."),
        ('Pilot source',f"{E['near_Earth_altitude_km']:.0f} km dawn–dusk orbit. The III–V wings face the Sun at the nominal point."),
        ('Attached customer','Adding the two radiator leaves and their converters adds 1,096.36 kg to either source.'),
        ('Other interfaces','The 100 m feeder belongs to BEAM. The optional optical witness serves a nearby logger.')],
        ('COMMON PV SPAN  /  62 m WITH VANES',f'{2*XTIP:.1f} m'))
    footer(im,10,px,'Common scale for all spacecraft, the feeder length and the service pair. Colours identify cell technology.')
    im.convert('RGB').save(DEST/'collector_family_lineup.png')
if __name__=='__main__':
    for name in sys.argv[2:] or ORDER:
        if name=='family_lineup':family()
        else:draw_plate(name)
