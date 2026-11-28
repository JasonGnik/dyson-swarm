"""Composite the Cycles RGBA positives onto an annotated exhibition plate."""
import json
import math
import random
import subprocess
import textwrap
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

BASE=Path(__file__).resolve().parents[1]
WORK=BASE/'.work/runB'
OUT=BASE/'renders'
OUT.mkdir(exist_ok=True)
def font(family,size):
    path=subprocess.check_output(['fc-match','-f','%{file}',family],text=True)
    face=ImageFont.truetype(path, size)
    if family=='Source Sans 3':
        try: face.set_variation_by_name('Regular')
        except (OSError, ValueError): pass
    return face
SERIF='Instrument Serif'; SANS='Source Sans 3'; MONO='IBM Plex Mono'
ivory='#f0e9d8'; muted='#c2cbd0'; gold='#e6b67e'; line='#4a5559'
# A callout specifies one physical occurrence, the leader offset, heading and caption.
H='Hinge inspection/'; T='Compute tile inspection/'; C=T+'card-1-1/'
plates={
'overview':('The solar collector','DEPLOYED SPACECRAFT','Clear sunlight at 0.65 AU',
  'Four wings intercept sunlight. A protected cable carries power to the computer between them.',
  '52.10 m','Photovoltaic span',10,'10 m',[
  ('article/wing11/cassette-3-3',(80,-74),'Solar blanket','A hundred replaceable cassettes carry the cells across four tilted wings.'),
  ('article/bus',(-115,-105),'Central bus','The four wing roots transfer their loads into this frame.'),
  ('article/leaf-1/tile-3-08',(-100,64),'Radiator leaf','The two narrow leaves carry the computers and give their waste heat a view of space.')]),
'exploded_hinge':('Inside the wing joint','DEPLOYMENT MECHANISM','Service pose · two axes',
  'The small upright pin lets the wing deploy. The larger hollow axle turns the deployed wing toward the Sun.',
  '125 N m','Modeled joint torque',.10,'100 mm',[
  (H+'pin',(-76,-50),'Shoulder pin','A keeper retains the pin between two fork cheeks. The wing must be supported before removal.'),
  (H+'inner-bush',(-98,80),'Replaceable sleeve','Amber polymer takes the sliding contact between the stationary housing and the turning journal.'),
  (H+'shaft',(105,-89),'Hollow axle','The crown gear drives the axle. The flange at the far right carries torque into the wing root.')]),
'compute_cutaway':('Opening a compute tile','COMPUTE & HEAT REJECTION','Front-service cutaway',
  'Retract the copper contacts, then lift the card. The white tile stays behind to spread and radiate heat.',
  '16 cards','Per radiator tile',.20,'200 mm',[
  (T+'card-2-2/board',(-93,-86),'Windowed card','The raised card exposes four ceramic packages. Open windows leave the white emitting surface visible.'),
  (T+'rail3--1',(94,-85),'Copper contacts','The row fingers lift clear of the card blades before the card is withdrawn.'),
  (T+'post1-1',(86,0),'Tile support','Four through-spacers seat the cold plate on the support rails of the leaf.')]),
'heat_path':('How a chip cools','THERMAL SECTION','False colour · expanded spacing',
  'Heat crosses the layers in order. At the painted outer face it leaves the spacecraft as infrared light.',
  '1.601 K/W','Modeled package-to-emitter resistance',.02,'20 mm',[
  (C+'package0',(-165,-38),'Ceramic package','The source of waste heat.'),
  (C+'tim0',(-169,-9),'Interface pad','A compressed pad closes the contact.'),
  (C+'land0',(-203,0),'Copper landing','Heat spreads over a wider footprint.'),
  (T+'plate',(-278,0),'Cold plate','Aluminium carries heat across the tile.'),
  (T+'finish-back',(-253,28),'Rear paint','The outer coating radiates to space.')])
}
P='Cassette inspection/row-00/cell-00/'
plates['detail_pv']=('Under the cover glass','PHOTOVOLTAIC BLANKET','Cassette corner · lifted layers',
    'The glass admits sunlight to the silicon. Copper takes the electricity away on the back of the cell.',
    '62.5 mm','Cell pitch',.05,'50 mm',[
    (P+'glass',(-78,-70),'Cover slip','A 50-micrometre glass slip protects each cell. The gap is expanded here to show the layers.'),
    (P+'die',(-78,42),'Silicon cell','Each diced cell measures 60 mm across. The narrow space between cells lets the flexible backing show through.'),
    (P+'tab',(60,80),'Series bridge','On the rear face, a copper tab joins one cell to the next in its string.')])

def run(key,spec):
    title,category,subtitle,caption,metric,quantity,meter,unit,notes=spec
    rng=random.Random(28)
    y,x=np.ogrid[:1080,:1920]
    pool=np.exp(-((x-650)/830)**2-((y-492)/510)**2)
    bg=np.stack([6+13*pool,12+16*pool,19+17*pool],axis=2).astype('uint8')
    plate=Image.fromarray(bg)
    d=ImageDraw.Draw(plate)
    for _ in range(220 if key=='overview' else 80):
        xx,yy=rng.randint(28,1430),rng.randint(150,924)
        c=rng.randint(27,69);d.point((xx,yy),fill=(c,c+2,c+6))
    photo=Image.open(WORK/(key+'.png')).convert('RGBA')
    projection=json.loads((WORK/(key+'-projection.json')).read_text())
    anchors=projection['anchors']
    scale=1
    if key=='overview':
        # Roll the finished photographic positive around the centre to fill a landscape plate.
        angle=math.radians(34);scale=1.33;cx,cy=735,540
        a,b=math.cos(angle)*scale,math.sin(angle)*scale
        def reposition(x,y):
            return (round(cx+a*(x-cx)+b*(y-cy)),round(cy-b*(x-cx)+a*(y-cy)))
        anchors={k:reposition(*v) for k,v in anchors.items()}
        ia,ib=a/scale**2,b/scale**2
        photo=photo.transform(photo.size,Image.Transform.AFFINE,(ia,-ib,cx-ia*cx+ib*cy,ib,ia,cy-ib*cx-ia*cy),Image.Resampling.BICUBIC)
        rgb=ImageEnhance.Brightness(photo.convert('RGB')).enhance(1.65)
        rgb.putalpha(photo.getchannel('A'));photo=rgb
    alpha=photo.getchannel('A')
    plate.paste(photo,(0,0),alpha)
    d=ImageDraw.Draw(plate)
    d.text((56,31),'JASON KING   /   SWARM COLLECTOR',font=font(MONO,17),fill=gold)
    d.text((1862,31),category,font=font(MONO,17),fill=muted,anchor='ra')
    d.line((56,67,1864,67),fill=line)
    d.text((52,78),title,font=font(SERIF,76),fill=ivory,anchor='lt')
    d.line((1448,189,1448,883),fill='#37464a')
    d.text((1490,194),subtitle,font=font(SERIF,32),fill=ivory)
    start=280
    is_heat=key=='heat_path'
    if key=='exploded_hinge':
        # The CAD centre of this annulus lies in the bore. Mark its visible amber rim.
        anchors[H+'inner-bush']=(492,648)
    for i,(part,(dx,dy),name,desc) in enumerate(notes):
        letter=chr(65+i)
        col=['#ff9774','#ffc083','#f1d16e','#87d8cb','#95b9ec'][i] if is_heat else gold
        px,py=anchors[part]; tx,ty=px+dx,py+dy
        d.line((px,py,tx,ty),fill='#7f9096',width=2)
        d.ellipse((px-3,py-3,px+3,py+3),fill=col)
        d.ellipse((tx-17,ty-17,tx+17,ty+17),fill='#101c24',outline=col,width=2)
        d.text((tx,ty),letter,font=font(MONO,18),anchor='mm',fill=col)
        yy=start+i*(105 if is_heat else 176)
        d.text((1490,yy+3),letter,font=font(MONO,19),fill=col)
        d.text((1528,yy),name,font=font(SERIF,33),anchor='lt',fill=ivory)
        d.multiline_text((1528,yy+43),'\n'.join(textwrap.wrap(desc,32)),font=font(SANS,22),fill=muted,spacing=2)
    if is_heat:d.text((1490,833),'Colour shows the order of heat flow.',font=font(SANS,21),fill=muted)
    # Horizontal ruler is measured in the orthographic image plane.
    xx,yy=65,890
    length=round(meter/projection['span']*1920*scale)
    d.line((xx,yy,xx+length,yy),fill=muted,width=2)
    for dx in [0,length/2,length]:d.line((xx+dx,yy-5,xx+dx,yy+5),fill=muted,width=2)
    d.text((xx,yy+10),unit,font=font(MONO,17),fill=muted)
    d.line((56,944,1864,944),fill=line)
    d.text((57,974),metric,font=font(SERIF,48),anchor='lt',fill=ivory)
    d.text((57,1031),quantity,font=font(SANS,20),fill=gold)
    d.multiline_text((534,973),'\n'.join(textwrap.wrap(caption,91)),font=font(SANS,27),fill=ivory,spacing=1)
    plate.save(OUT/(key+'.png'),optimize=True)
    return plate

if __name__=='__main__':
    rendered=[run(k,v) for k,v in plates.items()]
    cols=(60,1020);sheet=Image.new('RGB',(1980,2350),'#0b151d')
    d=ImageDraw.Draw(sheet)
    for x,title in zip(cols,('Collector v2','v4 reference plates')):d.text((x,35),title,font=font(SERIF,58),fill=ivory)
    refs=['station_future','panel_hub_detail','panel_exploded','panel_service']
    for i,(render,ref) in enumerate(zip(rendered,refs)):
        y=140+550*i
        for x,im in zip(cols,(render,Image.open(BASE.parents[2]/'cad/v4/renders'/(ref+'.png')))):
            im.thumbnail((900,506));sheet.paste(im,(x,y))
        d.text((cols[1],y+507),ref.replace('_',' '),font=font(SANS,19),fill=muted)
    sheet.save(OUT/'comparison.jpg',quality=90)
