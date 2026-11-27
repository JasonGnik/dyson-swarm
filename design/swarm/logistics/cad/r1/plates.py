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
    txt(d,(66,1024),'UNVERIFIED concept CAD - swarm v1',18,TEAL,'mono')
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
def hero():
    im,d=plate(1,'CRUISE','The Mercury seed transporter','A solar-electric bus carries one factory rack and its landing stage from high lunar orbit.')
    p,s=embed(im,'hero',(74,237,1390,826))
    for i,(key,dx,dy) in enumerate([('wing',-80,64),('thermal',-61,76),('dish',78,34),('payload',102,5),('shield',-78,-25)],1):
        marker(d,p[key],i,(dx,dy))
    line(d,[(1435,221),(1435,835)])
    for i,(a,b) in enumerate([
        ('Solar wings',f'{2*N} independently driven blankets. Each spans {W:g} × {L:g} m.'),
        ('Radiator banks','Ten blades stand edge-on to the Sun in the illustrated cruise attitude.'),
        ('Cruise antenna','Two deployable X/Ka dishes give the bus its deep-space radio link.'),
        ('Landing payload','One packed factory rack rides above the two lander tank decks.'),
        ('Sunward shield','Four blanket quadrants face +Z. Ion exhaust leaves the opposite end.')],1):
        note(d,1457,228+(i-1)*122,i,a,b,383)
    scale(d,80,845,s,10)
    band(d,[('Departure mass',f"{M['NRHO_departure_wet_t']:.1f} t wet"),('Useful delivery',f"{M['seed_payload_per_sortie_t']:g} t per rack"),('Wing envelope',f'{SPAN:g} × {CHORD:g} m'),('Electric propulsion',f"{M['SEP_input_kW']:.0f} kW  /  {M['thrust_N']:.2f} N")])
    footer(d,'Orthographic cruise assembly at one scale. Surface traces, blanket finish and fittings are illustrative.')
    save(im,'seed_transporter_hero')
def exploded():
    im,d=plate(2,'HANDOFF','The hardware separates at two orbits','The lunar shuttle hands off its load at staging. The lander separates from the electric bus before Mercury capture.')
    p,s=embed(im,'exploded',(145,221,1775,647))
    # Assets are arranged horizontally for sequence. Projected taps identify the parts.
    for i,(key,dx,dy) in enumerate([('ascent',-65,-37),('ion',-69,9),('oxid',65,-42),('rack',67,0)],1):
        marker(d,p[key],i,(dx,dy))
    cols=[('Lunar ascent stage',f"{M['design_dry_t']['ascent']:.3f} t dry  /  {M['lunar_ascent_prop_t']:.2f} t hydrolox","Left at lunar staging after the factory boxes move across."),
          ('Solar-electric bus',f"{M['design_dry_t']['bus']:.3f} t dry  /  {M['sep_xenon_t']:.2f} t xenon","Ion heads and processor decks are pulled aft. Solar and radiator blades are omitted."),
          ('Mercury lander',f"{M['design_dry_t']['lander']:.3f} t dry  /  {M['mercury_capture_prop_t']+M['mercury_descent_prop_t']:.2f} t propellant","The two tank levels and engine cluster separate along the vehicle axis."),
          ('Factory rack',f"{RACK['net_kg']/1000:.2f} t net  /  {len(RACK['box_placements_name_min_xyz_size_m'])} shipping boxes","Rack 01 carries equipment and spares. The bus shield is lifted above it.")]
    for i,(a,b,c) in enumerate(cols):
        x=66+i*452
        line(d,[(x,677),(x+419,677)],RULE,2)
        txt(d,(x,695),f'0{i+1}',17,TEAL,'mono')
        txt(d,(x+39,685),a,31,INK,'bold')
        txt(d,(x,738),b,17,TEAL,'mono')
        wrap(d,(x,774),c,409,19,MUTE,27)
    # Branch keys are schematic, outside the physical projection.
    line(d,[(67,885),(1853,885)])
    txt(d,(67,905),'STAGING',16,GOLD,'mono');txt(d,(67,930),'Shuttle disposal branch',28,INK,'bold')
    txt(d,(526,905),'CRUISE',16,GOLD,'mono');txt(d,(526,930),'Bus + lander + rack',28,INK,'bold')
    txt(d,(977,905),'MERCURY APPROACH',16,GOLD,'mono');txt(d,(977,930),'Bus diverts before capture',28,INK,'bold')
    txt(d,(1427,905),'TOUCHDOWN',16,GOLD,'mono');txt(d,(1427,930),f"{M['mercury_landed_total_t']:.2f} t on the surface",28,INK,'bold')
    scale(d,76,631,s,2)
    footer(d,'Parts share one scale. Stage spacing and axial separation are exaggerated. Fuel masses are mission loads.')
    save(im,'seed_transporter_exploded')
def section():
    im,d=plate(3,'SECTION','Inside the Mercury landing stage','A vertical section through the forward tank pair exposes the two levels. The open rack beside it follows the first delivery manifest.')
    p,s=embed(im,'section',(138,240,1290,824))
    for i,(k,dx,dy) in enumerate([('oxid',74,-52),('fuel',-79,33),('helium',-128,-25),('descent',-57,50),('vessel',72,56)],1):
        marker(d,p[k],i,(dx,dy))
    line(d,[(1352,223),(1352,841)])
    for i,(a,b) in enumerate([
        ('Oxidizer deck',f"Four MON-3 spheres carry {M['tank_load_t']['MON3']:.2f} t in total."),
        ('Fuel deck',f"Four MMH spheres carry {M['tank_load_t']['MMH']:.2f} t. Section rims show the envelope."),
        ('Pressurization','Four helium bottles share the space between tank levels. Valves and brackets are illustrative.'),
        ('Descent cluster',f"Six throttle engines sit below the tank frame. Each is allocated {P['mission']['mercury_engines_kN']:g} kN."),
        ('Packed equipment','The electrolysis vessel ships low in the rack. The cases follow their manifest coordinates.')],1):
        note(d,1377,226+(i-1)*122,i,a,b,467)
    scale(d,72,847,s,2)
    band(d,[('Tank envelope',f'{TANK_D:.2f} m OD'),('Clear cargo hold',f'{RACK_DIMS[0]} × {RACK_DIMS[1]} × {RACK_DIMS[2]} m'),('Rack 01 hardware',f"{RACK['hardware_kg']/1000:.3f} t"),('Rack 01 packed spares',f"{RACK['packed_spares_kg']:.0f} kg")])
    footer(d,'Tank and rack envelopes share one scale. Cut surfaces show geometry only. Fluid levels and liner gauges are unspecified.')
    save(im,'seed_transporter_cutaway')
def fleet():
    im,d=plate(4,'COMPARISON','A common scale for the fleet','Starship cargo, tanker and crew lander shown beside the deployed transporter, a collector freight package and a standing adult.')
    p,s=embed(im,'fleet',(93,235,1823,724))
    # Baseline labels use individually projected locations; labels alternate vertically where needed.
    for k,l,dx,dy in [('cargo','CARGO',-28,37),('tanker','TANKER',0,64),('hls','HLS',20,38),('bus','TRANSPORTER',0,49),('package','COLLECTOR',-23,40),('human','HUMAN',16,67)]:
        x,y=p[k];line(d,[(x,y+3),(x+dx,y+dy-8)],TEAL,1)
        txt(d,(x+dx,y+dy),l,17,TEAL,'mono','ma')
    txt(d,(1224,252),'COLLECTOR FREIGHT',15,TEAL,'mono')
    txt(d,(1224,279),f"{COL['transmitter_count']} terminal packages",32,INK,'bold')
    wrap(d,(1224,327),'Five layers fill two rows. An adjacent lane holds the other folded equipment. Its fit still needs a packing trial.',485,18,MUTE,24)
    scale(d,77,844,s,10)
    band(d,[('Starship reference',f'{SHIP_H:g} m tall  /  Ø {SHIP_D:g} m'),('Reference launch stack',f'{SHIP_H+BOOST_H:g} m with booster'),('Collector package · assumed',' × '.join(f'{a:.1f}' for a in PACKAGE)+' m'),('Human reference',f'{HUMAN:.2f} m')])
    footer(d,'SpaceX reference dimensions and NASA OIG HLS height. Variant fittings and collector packing are illustrative.')
    save(im,'fleet_lineup')
if __name__=='__main__':
    for k in sys.argv[1:] or ['hero','exploded','section','fleet']:
        globals()[k]()
