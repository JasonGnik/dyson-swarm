"""Composite Blender-projected leaders, measured scale bars and technical insets."""
import argparse
from functools import lru_cache
import json
from math import asin, cos, pi, sin, tan
from pathlib import Path
import random
import re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import detail as d

from stage import NAMES, RENDER_STEMS
import reference as r
TITLES=['The Mercury industrial district','From ore to tested strip','Inside the strip caster','The eastern freight yard','Four racks per consignment','Cooling the support district','First light at the pilot site']
SUBTITLES=['Regional supply case   /   36 columns of productive plots and four columns of industrial support',
           'Productive cell   /   Section through the hot shop, clean tools and product inspection',
           'Replication trial   /   Removable components and their witness articles',
           'Surface terminal   /   Receiving, weighing and dispatch on the eastern strip',
           'Cargo handling   /   Generator and compute racks opened for inspection',
           'Thermal services   /   Emitting face, drainback branch and folding shield',
           'Secondary plate   /   Proposed boot hardware and the qualified-today record']
CAVEATS=[
 'True plot pitch and spherical surface heights. Land-use symbols and terrain are illustrative. The horizon inset shows the Sun at 3× angular diameter.',
 'Equipment envelopes are to scale. The roof and front wall are removed and process tools regrouped to follow a material lot.',
 'Parent envelopes are to scale. Separation is enlarged and hardware details are illustrative. The support group is an independent view.',
 'Hall, carts and rack envelopes are to scale. Yard positions and boundary markers are illustrative. The scale bar applies at the halls.',
 'Rack envelopes are to scale. Cover lift, gaps and stowed contents are illustrative. Loaded mass centres await individual weighing.',
 'The emitting face is to scale. Part of its skin is removed and layers are separated vertically. Pipe runs and clearance are illustrative.',
 'Panel and store envelopes are to scale. Shells are sectioned and the kit is spread for inspection. Equipment locations are illustrative.']
PAPER='#f5f2e9'; INK='#192e32'; MUTED='#536666'; RULE='#c6c9bb'; ORANGE='#ae532e'; TEAL='#328389'; WARM='#ffcb84'
FIELD='#172b2d'; LIGHT='#e9eee5'; DIM='#aabfb9'
LEFT,TOP,WW,HH=36,151,1424,801
FIELDS=(LEFT,TOP,LEFT+WW-1,TOP+HH-1)
SIDE=1494;SW=390
FONTS=Path('/usr/share/fonts/truetype/dejavu')
@lru_cache(maxsize=60)
def font(size,style='sans'):
    family={'sans':'DejaVuSans','bold':'DejaVuSans-Bold','serif':'DejaVuSerif','mono':'DejaVuSansMono','mbold':'DejaVuSansMono-Bold'}[style]
    return ImageFont.truetype(str(FONTS/(family+'.ttf')),size)
def txt(p,xy,text,size,fill=INK,style='sans',anchor=None):
    p.text(xy,str(text),font=font(size,style),fill=fill,anchor=anchor,stroke_width=0)
def wrap(p,s,xy,width,size=18,fill=MUTED,step=25):
    x,y=xy;line=''
    for word in s.split():
        new=(line+' '+word).strip()
        if line and p.textlength(new,font=font(size))>width:
            txt(p,(x,y),line,size,fill);y+=step;line=word
        else:line=new
    if line:txt(p,(x,y),line,size,fill)
    return y+step
def bar(p,x,y,width,label,bright=LIGHT):
    p.line((x,y,x+width,y),fill=bright,width=3)
    for a in (x,x+width/2,x+width):p.line((a,y-5,a,y+5),fill=bright,width=2)
    txt(p,(x,y-11),label,15,bright,'mono','ls')

def plate_sky(raw,sp,cam):
    # Disk and photographic bloom are behind the terrain, with the same ray as the key light.
    w,h=raw.size; loc=cam['sun'];ux,uy=loc[0]*w,loc[1]*h
    focal=w/(2*tan(cam['fov']/2)); r=focal*tan(1.5*sp['solar_angular_diameter_rad'])
    yy,xx=np.ogrid[:h,:w];dist=np.hypot(xx-ux,yy-uy)/r
    glow=np.exp(-dist*1.09)*.72
    broad=np.exp(-dist*.17)*.19
    disc=np.clip((1-dist)*r,0,1)
    sky=np.stack([base+glow*l+broad*b+disc*dd for base,l,b,dd in [(3,206,80,244),(7,131,44,234),(12,72,15,208)]],axis=-1)
    im=Image.fromarray(np.uint8(np.clip(sky,0,255))).convert('RGBA');draw=ImageDraw.Draw(im)
    rng=random.Random(120)
    for _ in range(250):
        x=rng.randrange(w);y=rng.randrange(h)
        if ((x-ux)**2+(y-uy)**2)>r*r*75:
            v=rng.randrange(44,105);draw.point((x,y),fill=(v,v+6,v+10))
    im.alpha_composite(raw);return im


OFFSETS=[
 [(-70,-48),(77,51),(75,-50),(-52,-62)],
 [(-49,66),(-62,-75),(25,-88),(72,-51),(55,66)],
 [(68,-65),(15,72),(-69,-54),(66,-55),(-65,54)],
 [(-60,-68),(-61,75),(57,-73),(79,52)],
 [(-67,61),(76,-61),(54,73),(-66,-37)],
 [(-72,-54),(-67,64),(55,67),(60,-58)],
 [(-51,-70),(63,65),(-58,58),(47,-53)]]
def annotate_scene(p,i,cam):
    marked=[]
    for j,((u,v),(dx,dy)) in enumerate(zip(cam['points'],OFFSETS[i],strict=True)):
        assert 0<u<1 and 0<v<1
        ax=LEFT+WW*u;ay=TOP+HH*v;cx=ax+dx;cy=ay+dy
        assert LEFT+17<cx<LEFT+WW-17 and TOP+15<cy<TOP+HH-15
        assert all(np.hypot(cx-x,cy-y)>38 for x,y in marked)
        marked.append((cx,cy))
        end=cx-15 if cx>ax else cx+15
        line=[(ax,ay),(end-13 if cx>ax else end+13,cy),(end,cy)]
        p.line(line,fill=INK,width=4);p.line(line,fill='#ffdda1',width=2)
        p.ellipse((ax-4,ay-4,ax+4,ay+4),fill=WARM,outline=INK)
        p.rounded_rectangle((cx-16,cy-13,cx+16,cy+13),radius=4,fill=FIELD,outline=WARM)
        txt(p,(cx,cy),f'{j+1:02d}',15,'#ffdfa9','mbold','mm')

def field(raw,sp,cam):
    if sp['terrain'] in ('base','freight'):return plate_sky(raw,sp,cam).convert('RGB')
    backdrop=Image.new('RGBA',raw.size,'#192b31')
    return Image.alpha_composite(backdrop,raw).convert('RGB')

def inset(im,p,work,key,y,b,preview):
    x=SIDE;bottom=TOP+HH;avail=bottom-y
    assert avail>=175,(key,avail)
    p.rounded_rectangle((x,y,x+SW,bottom),8,fill=FIELD)
    if key in ('base_hero','replication_module_exploded','terminal_hero'):
        subject={'base_hero':'cell_inset','replication_module_exploded':'support_inset','terminal_hero':'cruise_inset'}[key]
        title={'base_hero':'ONE PRODUCTIVE PLOT','replication_module_exploded':'ONE SUPPORT GROUP','terminal_hero':'AFTER PARKING-ORBIT HANDOFF'}[key]
        note={'base_hero':'100 t of equipment in a 1 km² plot','replication_module_exploded':'14 types shown once  /  78 units installed','terminal_hero':'Cruise stage with deployed 25 m generator'}[key]
        cam_path=work/(subject+'_camera.json')
        file=work/(subject+'_clean.png')
        txt(p,(x+14,y+9),title,15,WARM,'mbold')
        if file.exists():
            subj=json.loads((work/(subject+'.json')).read_text());cam=json.loads(cam_path.read_text())
            view=field(Image.open(file).convert('RGBA'),subj,cam)
            w=SW-20;h=round(w*9/16)
            if h>avail-70:h=avail-70;w=round(h*16/9)
            ox=x+(SW-w)//2;oy=y+37;im.paste(view.resize((w,h),Image.Resampling.LANCZOS),(ox,oy))
            barwidth=cam['scale_frac']*w
            p.rectangle((ox+3,oy+h-43,ox+max(76,barwidth+17),oy+h-2),fill=FIELD)
            bar(p,ox+10,oy+h-10,barwidth,str(subj['bar'])+' m')
        elif not preview:raise FileNotFoundError(file)
        txt(p,(x+14,bottom-29),note,16,LIGHT)
        return
    x0=x+16;x1=x+SW-16
    titles={'factory_cutaway':'GENERATOR AT DEPLOYMENT','terminal_hero':'FREIGHT HANDOFF','cargo_rack_cutaway':'PACKED CONSIGNMENT',
        'thermal_radiator_detail':'AUXILIARY EMITTING AREA','pilot':'QUALIFICATION RECORD'}
    txt(p,(x0,y+12),titles[key],15,WARM,'mbold')
    yy=y+48
    if key=='factory_cutaway':
        # Front elevation of the four full-size generator panels. Separate from the cutaway scale.
        sz=min(140,avail-78);ox=x0;oy=yy+6
        for col in range(4):
            x2=ox+col*sz/4
            p.rectangle((x2,oy,x2+sz/4-2,oy+sz),fill='#527d98',outline='#a8c3c9')
            for row in range(1,9):p.line((x2,oy+row*sz/9,x2+sz/4-2,oy+row*sz/9),fill='#7697a7')
        txt(p,(ox+sz+14,yy+7),'25 m square',21,LIGHT,'bold')
        wrap(p,'Four 6.25 × 25 m panels supply an industrial generator paired with a 100 kW computer.',(ox+sz+14,yy+45),SW-sz-42,16,DIM,22)
    elif key in ('cargo_rack_cutaway','pilot'):
        a=r.ARTICLE
        entries=([('Generator',f'{a["industrial_generator_wet_kg"]:,.1f} kg'),('Compute host',f'{a["host_kg"]:,.1f} kg'),
                ('Four empty racks',f'{a["package_source"]["packaging_kg"]:,.1f} kg')] if key=='cargo_rack_cutaway' else
                [('Accepted factory',f'{b["qualified_factory_kg"]:,.0f} kg'),('Accepted freight',f'{b["qualified_throughput_kg_yr"]:,.0f} kg/year'),
                 ('Proposed first light',f'{r.BOOT["first_light_peak_kW"]:.2f} kW')])
        for label,val in entries:
            txt(p,(x0,yy),label,16,DIM);txt(p,(x1,yy-2),val,18,LIGHT,'mbold','ra')
            p.line((x0,yy+29,x1,yy+29),fill='#425b5b');yy+=43
        note='G1/G2 carry generator sections. H1/H2 carry compute leaves.' if key=='cargo_rack_cutaway' else 'First-light power is a modeled peak for the boot rack.'
        wrap(p,note,(x0,yy+5),SW-32,16,LIGHT,22)
    else:
        aux=b['support_radiator_m2']; used=b['terminal_heat_allocation_m2']
        txt(p,(x0,yy),f'{aux:,.0f} m²',25,LIGHT,'bold')
        txt(p,(x0,yy+40),'100 groups × 20 one-sided panels',16,DIM)
        p.rectangle((x0,yy+83,x1,yy+102),fill='#4c696a')
        p.rectangle((x0,yy+83,x0+(x1-x0)*used/aux,yy+102),fill='#e8b383')
        wrap(p,f'Terminal share  {used/aux:.1%}  /  {used:,.0f} m²',(x0,yy+114),SW-32,17,LIGHT,22)
        wrap(p,'The workshop banks have a separate area budget.',(x0,bottom-61),SW-32,16,DIM,22)

def compose(work,key,preview=False):
    i=NAMES.index(key);b=json.loads((d.HERE/'exports/mercury_bom.json').read_text())
    sp=json.loads((work/f'{key}.json').read_text());cam=json.loads((work/f'{key}_camera.json').read_text())
    assert sp['inputs_sha256']==b['inputs_sha256']==d.fingerprints(),'Source inputs changed'
    raw=Image.open(work/f'{key}{"_preview" if preview else "_clean"}.png').convert('RGBA')
    if not preview:assert raw.size==(1920,1080)
    im=Image.new('RGB',(1920,1080),PAPER);p=ImageDraw.Draw(im)
    im.paste(field(raw,sp,cam).resize((WW,HH),Image.Resampling.LANCZOS),(LEFT,TOP))
    p.rectangle((36,30,64,35),fill=ORANGE)
    txt(p,(77,21),'DYSON SWARM   /   MERCURY INDUSTRIAL SYSTEMS',17,ORANGE,'mbold')
    txt(p,(36,51),TITLES[i],53,INK,'serif');txt(p,(39,119),SUBTITLES[i],18,MUTED)
    txt(p,(1883,24),f'MERC   /   PLATE  {i+1:02d} OF 07',17,INK,'mbold','ra')
    txt(p,(1883,67),'UNVERIFIED concept CAD - swarm v3 (reference design)',17,MUTED,'mono','ra')
    p.line((36,142,1884,142),fill=RULE)
    annotate_scene(p,i,cam)
    width=WW*cam['scale_frac'];distance=sp['bar']
    label=f'{distance/1000:g} km' if distance>=1000 else f'{distance:g} m'
    if sp['terrain']=='freight':label+=' at hall plane'
    bw=max(width+38,p.textlength(label,font=font(15,'mono'))+36)
    px=LEFT+20;py=TOP+HH-19
    p.rounded_rectangle((px,py-59,px+bw,py),7,fill=FIELD)
    bar(p,px+17,py-14,width,label)
    p.line((1478,TOP,1478,TOP+HH),fill=RULE)
    txt(p,(SIDE,TOP+2),'DRAWING KEY',16,ORANGE,'mbold')
    y=TOP+45
    for j,a in enumerate(sp['anchors']):
        p.line((SIDE,y-8,SIDE+SW,y-8),fill=RULE)
        txt(p,(SIDE,y+1),f'{j+1:02d}',15,ORANGE,'mbold')
        assert p.textlength(a['title'],font=font(20,'bold'))<SW-34
        txt(p,(SIDE+34,y-2),a['title'],20,INK,'bold')
        y=wrap(p,a['caption'],(SIDE+34,y+27),SW-35,17,MUTED,23)+20
    box_top=max(y+10,TOP+HH-285)
    if key=='terminal_hero' and box_top-y>=71:
        txt(p,(SIDE,y+3),'OUTBOUND GEOMETRY',14,ORANGE,'mbold')
        wrap(p,'Track alignment, carrier and dynamic cargo limits await qualification.',(SIDE,y+25),SW-10,16,MUTED,20)
    elif key=='base_hero' and box_top-y>=65:
        txt(p,(SIDE,y+3),'TANGENT-PLANE DROP',14,ORANGE,'mbold')
        wrap(p,f'{-r.height(20000,0):.0f} m at 20 km from the site origin.',(SIDE,y+25),SW-10,17,MUTED,20)
    elif key=='pilot' and box_top-y>=86:
        txt(p,(SIDE,y+3),'WORKSHOP FOLLOW-ON',14,ORANGE,'mbold')
        wrap(p,'The next proposed delivery builds toward a 100 t productive cell.',(SIDE,y+25),SW-10,17,MUTED,22)
    inset(im,p,work,key,box_top,b,preview)
    p.line((36,970,1884,970),fill=RULE,width=2)
    txt(p,(36,984),'SCALE AND ASSUMPTIONS',15,ORANGE,'mbold')
    wrap(p,CAVEATS[i],(36,1012),1035,17,INK,23)
    fmt=lambda v:f'{v:,.0f}'
    boot=sum(x['mass_kg'] for x in r.BOOT['parts'])
    metrics=[
      [('Installed hardware',fmt(b['regional_plant_kg']/1000)+' t'),('Site area',fmt(b['regional_area_km2'])+' km²')],
      [('Vessel envelope',' × '.join(f'{v:g}' for v in d.ROWS[5]['envelope_m'])+' m'),('Casters per plot',str(d.ROWS[10]['count']))],
      [('Roll pair','2 × 190 kg'),('Wing test target','20 kW')],
      [('Port and berth allowance',fmt(b['unallocated_terminal_and_berth_kg']/1000)+' t'),('Qualified freight',fmt(b['qualified_throughput_kg_yr'])+' kg/year')],
      [('Four racks loaded',f'{r.ARTICLE["industrial_packed_payload_kg"]:,.1f} kg'),('Static limit per rack',fmt(r.ARTICLE['package_source']['shipping_mass_limit_kg_per_rack'])+' kg')],
      [('Operating terminal heat',f'{r.TERM["operating_heat_MW"]:.1f} MW'),('Panel face','380 K')],
      [('Boot kit',fmt(boot)+' kg'),('Water store',fmt(r.BOOT['parts'][0]['mass_kg'])+' kg')]][i]
    for k,(label,val) in enumerate(metrics):
        x=1125+k*389;p.line((x,985,x,1054),fill=RULE)
        txt(p,(x+18,986),label.upper(),14,MUTED,'mbold');txt(p,(x+18,1010),val,27,INK,'bold')
    out=work/f'{key}_proof.png' if preview else d.SUB.parent/'renders'/f'mercury_{RENDER_STEMS[key]}.png'
    im.save(out);return out
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('work',type=Path);ap.add_argument('keys',nargs='*');ap.add_argument('--preview',action='store_true')
    args=ap.parse_args()
    for k in args.keys or NAMES:print(compose(args.work,k,args.preview))
