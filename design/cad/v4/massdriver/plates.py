"""Compose three v4 plates from Cycles windows. Feature targets come from the Blender camera."""
import json
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE=Path(__file__).resolve().parent
WORK=Path(os.environ['MD_RENDER_WORK'])
OUT=HERE/'renders'
FONT=Path('/usr/share/fonts/truetype/dejavu')
def font(sz,which='regular'):
    file={'regular':'DejaVuSans.ttf','bold':'DejaVuSans-Bold.ttf','mono':'DejaVuSansMono.ttf'}[which]
    return ImageFont.truetype(str(FONT/file),sz)
paper='#0e1b28'
line='#344654'
ink='#e3ebef'
sub='#9eafbd'
accent='#79d6c6'
copper='#e2ae70'

def plate(filename,hero,inset,title,subtitle,feature_text,note,metric,unit,lines,caption,bar,bar_name,side):
    im=Image.new('RGB',(1920,1080),paper)
    d=ImageDraw.Draw(im)
    def txt(pos,text,size=22,color=ink,which='regular'):
        d.text(pos,text,font=font(size,which),fill=color,stroke_width=0)
    txt((54,35),'JASON KING   /   STELLAR ENGINE & DYSON SWARM',20,accent,'mono')
    txt((1372,36),'DESIGN REVIEW   /   27 NOV 2026',20,sub,'mono')
    d.line((54,78,1866,78),fill=line,width=2)
    txt((52,91),title,56,ink,'bold');txt((56,167),subtitle,24,sub)
    x0,y0=54,232
    d.rectangle((x0,y0,1294,970),fill='#142535',outline=line,width=2)
    d.rectangle((1318,y0,1866,970),fill='#12212e',outline=line,width=2)
    def window(v,xy):
        frame=Image.open(WORK/f'{v}.tif').convert('RGBA')
        im.paste(frame,xy,frame)
    window(hero,(x0,y0+5))
    camera=json.loads((WORK/f'{hero}.json').read_text())
    for (target,label),placement in zip(feature_text,side,strict=True):
        tx,ty=camera['anchors'][target];tx+=x0;ty+=y0+5
        lx,ly=placement
        w=d.textlength(label,font=font(18,'mono'))
        end=lx+w+9 if lx<tx else lx-8
        elbow=end+28 if lx<tx else end-28
        d.line([(end,ly+14),(elbow,ly+14),(tx,ty)],fill=copper,width=2)
        d.ellipse((tx-3,ty-3,tx+3,ty+3),fill=copper)
        d.rounded_rectangle((lx-6,ly-2,lx+w+6,ly+26),2,fill=paper)
        txt((lx,ly),label,18,copper,'mono')
    # Explicit scale applies only to the orthographic hero window.
    pixels=bar/camera['m_per_pixel']
    xx,yy=90,925
    d.rectangle((xx-10,yy-34,xx+max(115,pixels)+12,yy+10),fill=paper)
    txt((xx,yy-32),bar_name,17,sub,'mono')
    d.line((xx,yy,xx+pixels,yy),fill=ink,width=3)
    for bx in (xx,xx+pixels):d.line((bx,yy-5,bx,yy+5),fill=ink,width=3)
    txt((1344,253),note,18,accent,'mono')
    window(inset,(1318,291))
    txt((1344,614),caption,18,sub)
    d.line((1344,658,1840,658),fill=line,width=2)
    txt((1342,676),metric,45,ink,'bold')
    txt((1346,739),unit,20,accent,'mono')
    for j,string in enumerate(lines):txt((1346,797+j*35),string,21,ink if j==0 else sub)
    d.line((54,1008,1866,1008),fill=line,width=2)
    txt((54,1030),'UNVERIFIED CONCEPT CAD  /  v4',18,copper,'mono')
    txt((1495,1030),filename.replace('_',' ').upper(),18,sub,'mono')
    im.save(OUT/f'{filename}.png')

plate('lunar_receipt','tray','yard','Lunar ceramic freight','Exploded depot tray and the surface packing court at Connecting Ridge.',
      [('Cover','Removable lid'),('Pavers','Four 12.5 kg pavers'),('Tray','Assay tray')],
      'SURFACE  /  ONE CAMPUS','26.0 t','USABLE CERAMIC STOCK',
      ['40 racks × 13 trays × 50 kg','The empty depot fills in 173 working','hours at 150 kg of receipts per hour.','Ten spare trays serve the assay drawers.'],
      'CAD2 court · 30 stillages and two benches',.1,'100 mm',
      [(915,364),(153,557),(953,808)])
plate('mercury_cargo','drum','pallet','Mercury cargo in parking custody','Magnesium drum in an inspection pose. A separate external pallet supports customer racks.',
      [('Cover','Captive closure'),('Wall','Bulk solids drum'),('Skid','Ground skid')],
      'PARKING  /  RACK INTERFACE','675.35 kg','Mg PER FOUNDING DRUM',
      ['Four drums carry 2,701.40 kg of Mg.','At the assumed bulk density, 10%','headspace leaves 706.02 kg per drum.','Weigh each sealed lot before transfer.'],
      '3.80 m pallet · static handling concept',.25,'250 mm',
      [(920,365),(160,603),(920,847)])
plate('mercury_heat','panel','site','Mercury terminal cooling','Underside detail of a 10 m radiator cassette. The site inset shows one utility block.',
      [('Header','Distribution header'),('Channels','Bonded flow channels'),('Flange','Service flange')],
      'MERCURY  /  UTILITY BLOCK','40.4 kW','HEAT PER ACTIVE CASSETTE',
      ['100 channels at 100 mm pitch.','The screen assumes a 380 K mean','channel root and a 330 K effective sink.','Loop and coating performance are open.'],
      '20 cooling groups · 400 one-sided panels',.25,'250 mm',
      [(210,346),(901,610),(110,740)])
