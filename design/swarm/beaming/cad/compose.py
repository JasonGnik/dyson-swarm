"""Pillow + Blender-projected anchors, as in cad/v3. All plate coordinates are pixels."""
import argparse
import math
import random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from detail import *
from plates import V

FONT='/usr/share/fonts/truetype/sand-box/google'
BG=(11,22,30); PANEL=(18,34,43); RULE=(54,77,85)
INK=(232,237,231); SOFT=(176,194,195); TEAL=(112,216,198); GOLD=(242,175,100)
@lru_cache(maxsize=None)
def font(size,kind='body'):
    names={'body':'Barlow/Barlow-Regular.ttf','medium':'Barlow/Barlow-Medium.ttf','bold':'Barlow/Barlow-SemiBold.ttf','title':'Barlow Condensed/BarlowCondensed-SemiBold.ttf','mono':'IBM Plex Mono/IBMPlexMono-Medium.ttf'}
    path=Path(FONT)/names[kind]
    if not path.exists():path=Path('/usr/share/fonts/truetype/dejavu')/('DejaVuSansMono.ttf' if kind=='mono' else 'DejaVuSans.ttf')
    return ImageFont.truetype(str(path),size)

def paragraph(draw,x,y,s,width,size=22,leading=25):
    words=s.split()
    line=''
    f=font(size)
    for w in words:
        test=(line+' '+w).strip()
        if line and draw.textlength(test,font=f)>width:
            draw.text((x,y),line,font=f,fill=SOFT)
            y+=leading
            line=w
        else:line=test
    draw.text((x,y),line,font=f,fill=SOFT)
    return y+leading

def placed(canvas,work,key,rect):
    im=Image.open(work/(key+'.png')).convert('RGBA')
    projection=json.loads((work/(key+'.json')).read_text())
    x0,y0,x1,y1=im.getchannel('A').getbbox()
    lx,ly,rx,by=rect
    ratio=min((rx-lx)/(x1-x0),(by-ly)/(y1-y0))
    size=(round((x1-x0)*ratio),round((y1-y0)*ratio))
    actual_x=(lx+rx-size[0])//2
    actual_y=(ly+by-size[1])//2
    scaled=im.crop((x0,y0,x1,y1)).resize(size,Image.Resampling.LANCZOS)
    canvas.alpha_composite(scaled,(actual_x,actual_y))
    pts={k:(round(actual_x+(x-x0)*ratio),round(actual_y+(y-y0)*ratio)) for k,(x,y) in projection['anchors'].items()}
    mask=Image.new('L',canvas.size)
    mask.paste(scaled.getchannel('A'),(actual_x,actual_y))
    return pts,projection['px_per_m']*ratio,np.asarray(mask)

def bar(draw,x,y,px_per_m,m):
    width=int(px_per_m*m)
    draw.line((x,y,x+width,y),fill=INK,width=3)
    for dx in (0,width):draw.line((x+dx,y-5,x+dx,y+5),fill=INK,width=2)
    text=f'{m:g} m' if m>=1 else f'{m*1000:g} mm'
    draw.text((x+width+12,y),text,font=font(17,'mono'),fill=INK,anchor='lm')

def marker(draw,point,end,letter):
    ax,ay=point;ex,ey=end
    draw.line((ax,ay,ex,ey),fill=(12,29,35),width=4)
    draw.line((ax,ay,ex,ey),fill=TEAL,width=2)
    draw.ellipse((ax-4,ay-4,ax+4,ay+4),fill=TEAL,outline=BG,width=1)
    draw.ellipse((ex-15,ey-15,ex+15,ey+15),fill=BG,outline=TEAL,width=2)
    draw.text((ex,ey-1),letter,font=font(17,'mono'),anchor='mm',fill=INK)

def endpoints(pts,mask,box):
    # Search for short screen-space leaders landing in clear space, with separate paths.
    xmin,ymin,xmax,ymax=box
    placed_lines=[]
    def cross(a,b,c,d):
        def orient(p,q,r):return (q[0]-p[0])*(r[1]-p[1])-(q[1]-p[1])*(r[0]-p[0])
        return orient(a,b,c)*orient(a,b,d)<0 and orient(c,d,a)*orient(c,d,b)<0
    result={}
    for key,(x,y) in pts.items():
        best=None
        for dist in range(57,490,12):
            for theta in range(0,360,10):
                px=round(x+dist*math.cos(math.radians(theta)))
                py=round(y+dist*math.sin(math.radians(theta)))
                if not (xmin+18<px<xmax-18 and ymin+18<py<ymax-18):continue
                cover=mask[py-16:py+17:4,px-16:px+17:4].mean()/255
                score=dist+cover*660
                # Keep labels spaced and avoid crossing leaders or intervening anchors.
                for a,b in placed_lines:
                    if math.dist((px,py),b)<50:score+=900
                    if cross((x,y),(px,py),a,b):score+=500
                if best is None or score<best[0]:best=(score,px,py)
            if best and best[0]<dist:break
        if not best:raise ValueError(key)
        result[key]=best[1:]
        placed_lines.append(((x,y),best[1:]))
    return result

def background():
    y,x=np.ogrid[:1080,:1920]
    lift=np.exp(-(((x-610)/820)**2+((y-460)/530)**2))
    data=(np.array(BG)+lift[...,None]*np.array((16,25,27))).astype('uint8')
    canvas=Image.fromarray(data).convert('RGBA');draw=ImageDraw.Draw(canvas)
    rng=random.Random(37)
    for _ in range(320):
        x=rng.randint(35,1315);y=rng.randint(164,852);l=rng.randint(35,75)
        draw.point((x,y),fill=(l,l+8,l+12))
    return canvas

def make(work,key):
    v=V[key];idx=list(V).index(key)+1
    canvas=background();draw=ImageDraw.Draw(canvas)
    draw.text((56,28),'STELLAR ENGINE PROJECT   /   POWER BEAMING',font=font(20,'mono'),fill=TEAL)
    draw.text((54,50),v['title'],font=font(69,'title'),fill=INK)
    draw.text((57,130),v['subtitle'],font=font(24,'medium'),fill=SOFT)
    draw.text((1864,43),f'BEAM   /   {idx:02d}',font=font(25,'mono'),fill=INK,anchor='ra')
    draw.text((1864,92),'UNVERIFIED concept CAD - swarm v2 (r2)',font=font(19,'mono'),fill=GOLD,anchor='ra')
    draw.line((56,173,1864,173),fill=RULE,width=2)
    draw.rectangle((1338,194,1864,854),fill=PANEL)
    draw.line((1338,194,1338,854),fill=RULE,width=2)
    draw.text((1363,210),'COMPONENT GUIDE',font=font(17,'mono'),fill=TEAL)
    region=(47,197,1310,820)
    if key in ('feeder_hero','feeder_cutaway'):region=(47,194,1310,639)
    if key=='rf_mounts':region=(46,248,1308,765)
    pts,scale,mask=placed(canvas,work,key,(region[0]+54,region[1]+29,region[2]-54,region[3]-48))
    ends=endpoints(pts,mask,region)
    draw=ImageDraw.Draw(canvas)
    row_y=250
    for i,(anchor,name,description) in enumerate(v['key']):
        letter=chr(ord('A')+i)
        marker(draw,pts[anchor],ends[anchor],letter)
        draw.text((1365,row_y+2),letter,font=font(19,'mono'),fill=TEAL)
        draw.text((1402,row_y-4),name,font=font(28,'bold'),fill=INK)
        row_y=paragraph(draw,1402,row_y+33,description,438,21,24)+(8 if v['aux'] else 17)
    bar(draw,70,region[3]+15,scale,v['bar'])
    if key=='feeder_hero':
        draw.line((65,682,1295,682),fill=RULE)
        draw.text((65,692),'FULL SPAN   /   SOURCE DISCONNECT TO USER PORT',font=font(17,'mono'),fill=GOLD)
        points,subscale,_=placed(canvas,work,'feeder_span',(130,720,1225,818))
        for label,letter,offset in [('source','S',(-44,11)),('load','L',(42,0))]:
            ax,ay=points[label];marker(draw,(ax,ay),(ax+offset[0],ay+offset[1]),letter)
        bar(draw,72,847,subscale,10)
    elif key=='feeder_cutaway':
        draw.line((65,682,1295,682),fill=RULE)
        draw.text((65,693),'POSITIVE POLE   /   JACKET SECTION',font=font(17,'mono'),fill=GOLD)
        draw.text((740,693),'END RADIATORS   /   OPTIONAL',font=font(17,'mono'),fill=GOLD)
        points,subscale,_=placed(canvas,work,'cable_detail',(72,726,350,820))
        paragraph(draw,375,736,'Al strand • insulation • braid. The return pole has the same cross section.',335,20,24)
        bar(draw,77,847,subscale,.010)
        _,rs,_=placed(canvas,work,'end_rads',(748,728,1010,820))
        paragraph(draw,1040,737,'Four 2 m square panels at the reference load.',253,20,24)
        bar(draw,755,847,rs,1)
    if key in ('feeder_hero','bay_rear'):
        y=max(row_y+12,602)
        draw.line((1363,y,1840,y),fill=RULE)
        is_start=key=='feeder_hero'
        draw.text((1366,y+11),'Source end   /   DC disconnect' if is_start else 'Rear of one instrument tile',font=font(21,'bold'),fill=GOLD)
        detail_key='feeder_start' if is_start else 'coupon_detail'
        points,sc,msk=placed(canvas,work,detail_key,(1381,y+61,1660,804))
        targets=endpoints(points,msk,(1360,y+40,1693,820))
        for code,pt in points.items():marker(draw,pt,targets[code],'S' if is_start else code)
        paragraph(draw,1700,y+53,'Both poles open at the generator port.' if is_start else 'T1 and T2 sample opposite corners. Cover and louver removed.',138,18,22)
        bar(draw,1383,831,sc,.25)
    aux=v['aux']
    if aux:
        draw.line((1363,row_y,1840,row_y),fill=RULE,width=1)
        title={'card_optical':'Inside one optical submodule','card_rf':'Inside one receiving card'}[aux]
        draw.text((1364,row_y+8),title,font=font(20,'bold'),fill=GOLD)
        top=row_y+41
        if top+80>827:raise ValueError(('inset height',key,top))
        _,auxscale,_=placed(canvas,work,aux,(1360,top,1598,812))
        draw=ImageDraw.Draw(canvas)
        if aux=='card_optical':
            copy=f'{EPI:g} µm InGaAs on {GAAS:g} µm GaAs. Silica cover and composite carrier. Thickness ×20.'
        else:
            nested=json.loads((EXPORT/'bom.json').read_text())['assemblies']['rf_receive_card']['CAD_size_xyz_m'][2]
            parent=dims(rowmap(RECEIVERS['rf_space']['tile_parts'])['patterned receive and rectifier card'])[2]
            copy=f'{nested*1000:g} mm populated stack exceeds the {parent*1000:g} mm card allowance. Thickness ×20.'
        paragraph(draw,1610,top+2,copy,231,19,22)
        bar(draw,1376,831,auxscale,.05)
    elif key=='feeder_cutaway':
        y=max(row_y+12,631)
        draw.line((1363,y,1840,y),fill=RULE)
        draw.text((1365,y+10),'Conductors at a transverse tie',font=font(21,'bold'),fill=GOLD)
        yy=y+140;cx=1455;scale2=103
        _,w,h=T['feeder_external_dimensions_m']
        draw.line([(cx-w*scale2/2,yy),(cx+w*scale2/2,yy),(cx,yy-h*scale2),(cx-w*scale2/2,yy)],fill=SOFT,width=2)
        for idx,sign in enumerate((-1,1)):
            px=cx+sign*POLE_PITCH*scale2/2
            draw.line((px,yy,px,yy-12),fill=SOFT,width=2)
            r=dims(rowmap(T['feeder_parts'])['double insulation and braid'])[1]*scale2*3
            draw.ellipse((px-r,yy-12-r,px+r,yy-12+r),fill=(GOLD,TEAL)[idx])
            draw.text((px,yy-25),('+','−')[idx],font=font(15,'mono'),fill=INK,anchor='mb')
        paragraph(draw,1540,y+48,'Alumina standoffs carry the poles. Copper lugs terminate them at each end. Sliding strain relief has 300 mm of travel.',290,19,22)
        draw.text((1540,y+145),'Pole OD ×6  •  200 mm centers',font=font(15,'mono'),fill=TEAL)
        bar(draw,1376,y+168,scale2,.25)
    elif key=='receiver_hero':
        y=max(row_y+12,661); draw.line((1363,y,1840,y),fill=RULE)
        draw.text((1366,y+9),'Host-mounted field footprints',font=font(21,'bold'),fill=GOLD)
        for xx,n in ((1375,4),(1612,10)):
            span=85
            for j in range(n+1):
                q=j*span/n
                draw.line((xx+q,y+51,xx+q,y+51+span),fill=TEAL)
                draw.line((xx,y+51+q,xx+span,y+51+q),fill=TEAL)
            draw.text((xx+95,y+59),f'{10*n} m',font=font(20,'bold'),fill=INK)
            draw.text((xx+95,y+90),f'{n*n} bays',font=font(17),fill=SOFT)
            bar(draw,xx,y+151,span/(n*10),10)
    elif key=='feeder_exploded':
        draw.line((1363,row_y+3,1840,row_y+3),fill=RULE)
        draw.text((1364,row_y+12),'Load end   /   eight cassettes',font=font(20,'bold'),fill=GOLD)
        _,sc,_=placed(canvas,work,'feeder_cutaway',(1380,row_y+44,1590,819))
        paragraph(draw,1622,row_y+45,'Two cold plates at the load. Source breaker at the far end of the span.',210,18,22)
        bar(draw,1382,838,sc,.25)
    elif key=='transmitter_hero':
        draw.line((1363,row_y+5,1840,row_y+5),fill=RULE)
        draw.text((1364,row_y+16),'Equal emitting material',font=font(21,'bold'),fill=GOLD)
        for i,(name,values) in enumerate(P['round2']['regional']['configurations'].items()):
            x=1430+i*150; yy=row_y+105; span=values[0];fac=13
            rad=span*fac/2
            draw.ellipse((x-rad,yy-rad,x+rad,yy+rad),outline=SOFT,width=1)
            if i==0:draw.ellipse((x-13,yy-13,x+13,yy+13),fill=TEAL)
            else:
                for sx in (-1,1):
                    for sy in (-1,1):
                        off=(span/2-.5)*fac/2**.5
                        cx=x+sx*off;cy=yy+sy*off
                        draw.ellipse((cx-6.5,cy-6.5,cx+6.5,cy+6.5),fill=TEAL)
            display=('Fixed','Docked','Dispersed')[i]
            draw.text((x,yy+51),f'{display} · {span:g} m',font=font(17),anchor='mt',fill=INK)
        draw.text((1364,row_y+190),'Plan outlines • illustrative layouts',font=font(17),fill=SOFT)
    draw.line((55,876,1864,876),fill=RULE,width=2)
    for i,(label,value) in enumerate(v['stats']):
        x=(57,518,974,1432)[i]
        draw.text((x,899),label.upper(),font=font(17,'mono'),fill=TEAL)
        draw.text((x,925),value,font=font(39,'bold'),fill=INK)
    draw.line((55,989,1864,989),fill=RULE)
    fsize=23
    while draw.textlength(v['caveat'],font=font(fsize,'medium'))>1805:fsize-=1
    draw.text((57,1012),v['caveat'],font=font(fsize,'medium'),fill=SOFT)
    dest=SUB.parent/'renders'/f'beaming_{key}.png'
    canvas.convert('RGB').save(dest)
    print(dest,flush=True)

def network_plate():
    canvas=background();d=ImageDraw.Draw(canvas)
    d.text((56,28),'STELLAR ENGINE PROJECT   /   CUSTOMER SERVICE',font=font(20,'mono'),fill=TEAL)
    d.text((54,50),'Power at the customer meter',font=font(69,'title'),fill=INK)
    d.text((57,130),'Round 2 service topology  /  local DC routes and separated experiments',font=font(24,'medium'),fill=SOFT)
    d.text((1864,43),'BEAM   /   13',font=font(25,'mono'),fill=INK,anchor='ra')
    d.text((1864,92),'UNVERIFIED concept CAD - swarm v2 (r2)',font=font(19,'mono'),fill=GOLD,anchor='ra')
    d.line((56,173,1864,173),fill=RULE,width=2)
    # The owner's diagram is the topology reference. Retain its solid/dashed paths
    # and exact labels, cropping only its duplicate title and subtitle.
    src=Image.open(SUB/'out/network.png').convert('RGB')
    w,h=src.size; src=src.crop((0,round(h*.164),w,h))
    src.thumbnail((1250,610),Image.Resampling.LANCZOS)
    canvas.paste(src,(57,222))
    d.rectangle((1338,194,1864,854),fill=PANEL)
    y=224
    for label,body in [('Compute electronics','The selected four-metre root is owned by the compute host. The 100 m BEAM feeder is a separate purchase.'),
         ('Lunar assay drawer',f"{N['destinations']['Moon']['customer_W']/1000:g} kW local meter. Charging and survival are separate loads."),
         ('Mercury preheater',f"{N['destinations']['Mercury']['customer_W']/1000:g} kW named meter. The foundry owns its local generation."),
         ('GEO ground parcel','Priced receiver site only. The remote source, launch and operations remain unpriced.'),
         ('Passive engine','The Shkadov cap has zero external propulsion-power demand.')]:
        d.text((1364,y),label,font=font(25,'bold'),fill=GOLD)
        y=paragraph(d,1364,y+35,body,460,21,25)+25
    d.line((56,878,1864,878),fill=RULE,width=2)
    for x,(label,value) in zip((57,518,974,1432),[('Selected optics','0 heads'),('Selected wireless','0 W'),('Local compute meter','100 kW'),('Firm remote service','0 W')]):
        d.text((x,901),label.upper(),font=font(17,'mono'),fill=TEAL)
        d.text((x,927),value,font=font(39,'bold'),fill=INK)
    d.line((56,989,1864,989),fill=RULE)
    d.text((57,1012),'Topology schematic. Path lengths and areas use the printed dimensions. Dashed services are conditional.',font=font(23,'medium'),fill=SOFT)
    canvas.convert('RGB').save(SUB.parent/'renders/beaming_network.png')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('work',type=Path)
    parser.add_argument('views',nargs='*')
    a=parser.parse_args()
    if digest()!=json.loads((EXPORT/'bom.json').read_text())['sources']:
        raise ValueError('BEAM inputs changed; rebuild and rerender before composing')
    for key in a.views or [*V,'network']:
        if key=='network':network_plate()
        else:make(a.work,key)
