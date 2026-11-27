"""Compose Run C's four 1920x1080 orthographic CAD plates.

Usage: design/.venv-dyson/bin/python cap_plates.py
--work DIR caches TIFF passes and camera anchors (default temporary directory).
Macro shell cells are projected from the same indexed geometry as the GLB.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import tempfile
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cap_detail as D
from cap_layout import BASE, TRACE, ALPHA, LAT, SHADE_CASE as SH, ring_table
from v4_params import BLENDER, CONST, P, RENDERS, SHADE, STATITE, V4

R=TRACE['radius_AU']
SUN=CONST['R_sun_m']/CONST['AU_m']
RB=ring_table(TRACE,True)
RA=ring_table(ALPHA,False)
G=[r['supported_loading_g_m2'] for r in RB]
GA=[r['supported_loading_g_m2'] for r in RA]
RAD=math.radians
COS=math.cos
SIN=math.sin
TAU=2*math.pi
INK='#ecf2f5'
PALE='#b4c8d5'
MUTED='#83a0b3'
MINT='#8eddd2'
AMBER='#f1be79'
PINK='#e7a5bb'
LILAC='#d2b7e0'
RULE='#344c5d'
DARK='#091723'
S=2
FONTS=Path('/usr/share/fonts/truetype/sand-box/google')
@lru_cache(None)
def font(size,style):
    name={'body':'Barlow/Barlow-Regular','bold':'Barlow/Barlow-SemiBold',
          'title':'Barlow/Barlow-SemiBold','mono':'IBM Plex Mono/IBMPlexMono-Regular',
          'cond':'Barlow Condensed/BarlowCondensed-Medium'}[style]
    return ImageFont.truetype(str(FONTS/(name+'.ttf')),round(size*S))

class Plate:
    def __init__(self,number,title,subtitle):
        yy,xx=np.mgrid[:1080,:1920]
        field=np.exp(-((xx-775)/800)**2-((yy-535)/450)**2)
        bg=np.stack([base+lift*field for base,lift in ((7,7),(17,14),(28,16))],axis=-1)
        self.im=Image.fromarray(bg.astype('uint8')).resize((1920*S,1080*S)).convert('RGBA')
        self.d=ImageDraw.Draw(self.im)
        self.text(52,26,'JASON KING   /   STELLAR ENGINE',18,MINT,'mono')
        self.text(52,49,title,57,INK,'title')
        self.text(55,123,subtitle,23,PALE)
        self.text(1867,34,f'CASE S     /     C–0{number}',23,MINT,'mono','rt')
        self.text(1867,81,'SYSTEM GEOMETRY    •    REV 04',16,MUTED,'mono','rt')
        self.line([(52,166),(1868,166)],RULE,1)
        self.line([(52,986),(1868,986)],RULE,1)
        self.text(54,1010,'UNVERIFIED concept CAD - v4',23,INK,'bold')
    def text(self,x,y,t,size=21,color=INK,style='body',anchor='lt'):
        self.d.text((x*S,y*S),t,fill=color,font=font(size,style),anchor=anchor)
    def line(self,pts,color=RULE,w=1):
        self.d.line([(round(x*S),round(y*S)) for x,y in pts],fill=color,width=max(1,round(w*S)),joint='curve')
    def poly(self,pts,color):
        self.d.polygon([(round(x*S),round(y*S)) for x,y in pts],fill=color)
    def rect(self,xy,fill=None,outline=None,w=1):
        self.d.rectangle([round(v*S) for v in xy],fill=fill,outline=outline,width=round(w*S))
    def ellipse(self,xy,fill=None,outline=None,w=1):
        self.d.ellipse([round(v*S) for v in xy],fill=fill,outline=outline,width=round(w*S))
    def dot(self,x,y,r,fill):
        self.ellipse((x-r,y-r,x+r,y+r),fill)
    def dash(self,pts,color=MUTED,w=1,on=7,off=5):
        phase=0
        for a,b in zip(pts,pts[1:]):
            x,y=a; dx,dy=b[0]-x,b[1]-y
            dist=math.hypot(dx,dy)
            pos=0
            while pos<dist-1e-8:
                lit=phase<on
                seg=min(dist-pos,(on if lit else on+off)-phase)
                if lit:
                    self.line([(x+dx*pos/dist,y+dy*pos/dist),(x+dx*(pos+seg)/dist,y+dy*(pos+seg)/dist)],color,w)
                phase=(phase+seg)%(on+off)
                pos+=seg
    def arrow(self,a,b,color,w=2,tip=11):
        self.line([a,b],color,w)
        v=np.array(b,dtype=float)-a
        v/=np.linalg.norm(v)
        q=np.array(b)-tip*v
        side=np.array([-v[1],v[0]])*.38*tip
        self.poly([b,q+side,q-side],color)
    def leader(self,point,elbow,end,label,color=PALE,above=True):
        self.line([point,elbow,end],color,1)
        self.dot(*point,2.6,color)
        self.text(min(elbow[0],end[0]),end[1]-(7 if above else -7),label,20,color,'bold','lb' if above else 'lt')
    def section(self,x,y,label):
        self.text(x,y,label,17,MINT,'mono')
    def small(self,x,y,label,color=MUTED):
        self.text(x,y,label,16,color,'mono')
    def scale(self,x,y,length,label):
        for j in range(4):
            self.rect((x+j*length/4,y,x+(j+1)*length/4,y+5),INK if j%2==0 else DARK,MUTED)
        self.text(x+length+10,y-5,label,16,PALE,'mono')
    def stamp(self,note):
        self.text(1867,1016,note,18,PALE,'body','rt')
    def image(self,img,xy,size):
        self.im.alpha_composite(img.convert('RGBA').resize(tuple(round(v*S) for v in size),Image.Resampling.LANCZOS),
                                tuple(round(v*S) for v in xy))
    def save(self,key):
        self.im.convert('RGB').resize((1920,1080),Image.Resampling.LANCZOS).save(RENDERS/(key+'.png'))

class View:
    """Orthographic X horizontal. Camera is on -Y, positive elevation above ecliptic."""
    def __init__(self,x,y,ppu,elev=0,tilt=0):
        self.x=x;self.y=y;self.ppu=ppu
        self.e=RAD(elev);self.t=RAD(tilt)
    def point(self,x,y,z):
        return self.x+self.ppu*x,self.y-self.ppu*(y*SIN(self.e)+z*COS(self.e))
    def local(self,theta,phi,r=R):
        x=r*SIN(theta)*COS(phi);y=r*SIN(theta)*SIN(phi);z=r*COS(theta)
        return (x*COS(self.t)+z*SIN(self.t),y,-x*SIN(self.t)+z*COS(self.t))
    def sphere(self,theta,phi,r=R):
        return self.point(*self.local(theta,phi,r))
    def circle(self,rad,z=0):
        return [self.point(rad*COS(t),rad*SIN(t),z) for t in np.linspace(0,TAU,401)]

def shell(p,v,rows,palette):
    grades=[r['supported_loading_g_m2'] for r in rows]
    faces=[]
    for row in rows:
        a,b=D.display_bounds(row)
        rgb=D.grade_color(row['supported_loading_g_m2'],grades,palette)
        for j in range(D.AZIMUTH_CELLS):
            step=TAU/D.AZIMUTH_CELLS
            lo=(j+D.AZIMUTH_SEAM_FRACTION/2)*step
            hi=(j+1-D.AZIMUTH_SEAM_FRACTION/2)*step
            # Extra samples follow the curved polar edge on the plate.
            tt=np.linspace(a,b,4) if b<1e-8 else [a,b]
            corners=[v.sphere(t,lo) for t in tt]+[v.sphere(t,hi) for t in reversed(tt)]
            x,y,z=v.local((a+b)/2,(lo+hi)/2,1)
            d=-y*COS(v.e)+z*SIN(v.e)
            tone=(.67+.29*d+.09*(-x+.4*z)) if d>=0 else (.54+.09*abs(d))
            color=tuple(min(255,round(c*tone)) for c in rgb)
            faces.append((d,corners,color))
    for _,corners,color in sorted(faces,key=lambda t:t[0]):
        p.poly(corners,color)

def gradebar(p,x,y,w,grades,pal):
    for i,g in enumerate(grades):
        p.rect((x+i*w/len(grades),y,x+(i+1)*w/len(grades),y+18),D.grade_color(g,grades,pal))
    p.text(x,y+29,f'{grades[0]:.4f}  rim',17,PALE,'mono')
    p.text(x+w,y+29,f'pole  {grades[-1]:.4f}',17,PALE,'mono','rt')

def solar(p,v):
    rad=v.ppu*SUN
    p.dot(v.x,v.y,rad,AMBER)

def field(p,x,y,value,unit,label):
    p.text(x,y,value,42,INK,'cond')
    extent=p.d.textlength(value,font=font(42,'cond'))/S
    p.text(x+extent+9,y+17,unit,19,MINT,'body')
    p.text(x,y+51,label,19,PALE)

def rail(p):
    p.line([(1300,193),(1300,951)],RULE,1)

def layout():
    p=Plate(1,'North polar statite cap','Sixty-four equal-area rings hold independent Sun-facing segments in static radial balance.')
    rail(p);v=View(643,744,682,-9)
    p.section(54,194,'SHELL   /   OBLIQUE PROJECTION')
    for radius in (.25,.50,.75):
        p.line(v.circle(radius),'#243b4d',1)
    p.dash(v.circle(D.TRAFFIC_REFERENCE_AU),'#7bb1bd',1.3,7,7)
    p.line([(96,v.y),(1190,v.y)],'#2f4657')
    p.dash([(v.x,v.y+98),(v.x,202)],'#577788',1,5,6)
    shell(p,v,RB,D.COLOR_STOPS)
    hole=BASE['engine_hole_trade']
    h=RAD(hole['half_angle_deg'])
    p.dash([v.sphere(h,a) for a in np.linspace(0,TAU,161)],INK,1.4,5,4)
    pole=v.sphere(0,0)
    p.arrow((pole[0],pole[1]-2),(pole[0],199),MINT,3,14)
    p.text(663,202,'NORTH  /  RECOIL',17,MINT,'mono')
    p.leader(v.sphere(h,math.pi),(480,263),(202,263),f"{hole['half_angle_deg']:g}° research opening",INK)
    p.text(202,272,f"Dashed limit costs {hole['thrust_loss_fraction']*100:.3f}% thrust.",19,PALE)
    p.leader(v.sphere(RAD(TRACE['rim_deg']),0),(1144,572),(1265,572),f"{TRACE['rim_deg']:g}° rim")
    solar(p,v)
    p.leader((v.x,v.y),(566,811),(431,811),'Sun at scale',AMBER)
    p.arrow((v.x,v.y+12),(v.x,871),AMBER,2.5,12)
    p.text(660,847,'Net escaping light',20,AMBER,'bold')
    p.text(661,874,'Southward momentum',18,PALE)
    p.leader(v.point(D.TRAFFIC_REFERENCE_AU*COS(.7),D.TRAFFIC_REFERENCE_AU*SIN(.7),0),
             (1002,815),(1244,815),'DS-10 traffic exclusion',MINT)
    p.text(1002,825,'Illustrative route below the shell.',18,PALE)
    p.text(54,899,'Ring cells index the shell. Individual kilometre slots resolve on C–02.',20,PALE)
    p.scale(55,948,v.ppu*.1,'0.1 AU')
    x=1333
    p.section(x,194,'CASE S   /   CLOSED AXIS')
    field(p,x,236,f'{R:.3f}','AU','Heliocentric shell radius')
    field(p,1598,236,f"{TRACE['rim_deg']:g}°",'rim','From ecliptic north')
    p.line([(x,331),(1865,331)],RULE)
    p.text(x,361,'Ring loading',30,INK,'bold')
    p.text(x,410,'All-up supported mass per active m²',21,PALE)
    gradebar(p,x,455,528,G,D.COLOR_STOPS)
    p.text(x,526,f"{BASE['areal_density']['value']:.3f} g/m² mean   •   {TRACE['axial_hole_deg']:g}° axial hole",21,INK)
    p.line([(x,581),(1865,581)],RULE)
    p.section(x,612,'FULL OCCUPANCY')
    for j,(lab,val) in enumerate([
        ('Slot pitch / edge gap',f"{STATITE['slot_pitch_m']/1000:g} km / {BASE['slot_gap']['value']:g} m"),
        ('Surface fill',f"{BASE['fill']*100:.2f}%"),('Active area',f"{BASE['area']['value']/1e22:.3f} × 10²² m²"),
        ('Segments',f"≈ {BASE['element_count']/1e16:.3f} × 10¹⁶"),('Supported mass',f"{BASE['mass']['value']/1e19:.3f} × 10¹⁹ kg")]):
        y=654+j*46
        p.text(x,y,lab,22,PALE);p.text(1864,y,val,22,INK,'bold','rt')
    p.line([(x,885),(1865,885)],RULE)
    p.text(x,910,'Northward thrust',23,MINT,'bold')
    p.text(1864,901,f"{BASE['thrust']['value']/1e17:.3f} × 10¹⁷ N",37,INK,'cond','rt')
    p.stamp('Source   /   Case S ledger and local finite-Sun trace     •     Shell seams enlarged for indexing')
    p.save('cap_layout')

def tilted():
    p=Plate(3,'Tilted mission cap','The Alpha Centauri displacement case narrows the rim to preserve planetary views of the solar disk.')
    rail(p)
    x0,y0,rr=646,552,301
    v=View(x0,y0,rr/R,0,90-LAT)
    n=View(x0,y0,rr/R)
    inc=STATITE['max_planet_inclination_deg']
    allowance=BASE['solar_angular_allowance']['value']
    rim=ALPHA['rim_deg']
    extent=550
    p.section(54,194,'MERIDIAN THROUGH THE MISSION AXIS')
    for sign in (-1,1):
        p.poly([(x0,y0),(x0+sign*extent,y0-extent*math.tan(RAD(inc))),
                (x0+sign*extent,y0+extent*math.tan(RAD(inc)))],'#16313d')
        for edge in (-1,1):
            p.dash([(x0,y0),(x0+sign*extent,y0+edge*extent*math.tan(RAD(inc)))],'#628d94',1,5,6)
    p.line([(x0-extent,y0),(x0+extent,y0)],'#57808c',1)
    p.dash([(x0,y0-rr-22),(x0,y0+rr+24)],'#4d6676')
    def polar(t,r=rr): return x0+r*SIN(RAD(t)),y0-r*COS(RAD(t))
    p.dash([polar(i) for i in np.linspace(0,360,361)],'#496474',1.2,4,6)
    br=TRACE['rim_deg']
    p.line([polar(i) for i in np.linspace(-br,br,161)],'#8ba9b1',2)
    p.dash([polar(-br),polar(br)],'#65818d',1.2)
    for i in (-br,br):
        p.dot(*polar(i),3,PALE)
    p.leader(polar(-52),(317,299),(97,299),f'{br:g}° north baseline',PALE)
    p.text(97,313,'Meridian outline',18,MUTED)
    p.text(x0+14,y0-rr-20,'N',18,MUTED,'mono')
    shell(p,v,RA,D.ALPHA_STOPS)
    inset=View(1108,348,98/(R*SIN(RAD(rim))),90)
    shell(p,inset,RA,D.ALPHA_STOPS)
    p.text(1108,212,'Along mission axis',20,INK,'bold','mt')
    p.text(1108,456,f'{inset.ppu/v.ppu:.2f}× meridian scale',16,PALE,'mono','mt')
    for ang in [90-LAT-rim,90-LAT+rim]:
        p.dash([(x0,y0),polar(ang)],LILAC,1,6,5)
    p.arrow((x0,y0),polar(90-LAT,rr+76),LILAC,2.6,12)
    p.line([polar(i,116) for i in np.linspace(90,90-LAT,70)],LILAC,1.5)
    p.text(x0+129,y0+30,f'{LAT:.2f}°',20,LILAC,'mono')
    p.leader(polar(90-LAT,rr+60),(1006,864),(1240,864),'Mission thrust axis',LILAC)
    p.leader(polar(90-LAT-rim),(1021,648),(1252,648),'Nearest rim sightline',LILAC)
    p.text(94,535,'Ecliptic',20,PALE,'bold','lm')
    p.leader((318,y0+328*math.tan(RAD(inc))),(246,671),(84,671),'Planetary corridor',MINT)
    p.text(84,682,f'±{inc:g}° about the ecliptic',18,PALE)
    solar(p,v)
    p.text(x0-16,y0+21,'Sun',19,AMBER,'bold','rt')
    p.scale(55,931,v.ppu*.2,'0.2 AU')
    p.text(337,925,'Both configurations share the same heliocentric radius.',20,PALE)
    x=1333
    p.section(x,194,'ALPHA CENTAURI   /   PUSH LEG')
    field(p,x,234,f'{rim:.3f}°','rim','About the mission axis')
    field(p,1605,234,f'{R:.3f}','AU','Shell radius')
    p.line([(x,334),(1866,334)],RULE)
    p.text(x,357,'Mission ring loading',28,INK,'bold')
    p.text(x,401,f"{ALPHA['cap_ring_bins']} rings   /   g/m²   /   {ALPHA['slope_sigma_mrad']:g} mrad RMS slope per axis",20,PALE)
    gradebar(p,x,440,528,GA,D.ALPHA_STOPS)
    p.line([(x,512),(1866,512)],RULE)
    p.section(x,538,'NEAREST EDGE   /   ECLIPTIC LATITUDE')
    # True angular ruler, magnified independently of the section.
    a0,a1=6.9,7.7
    def rx(a): return x+(a-a0)/(a1-a0)*523
    y=643
    p.rect((x,y-10,rx(inc),y+10),'#315b65')
    p.rect((rx(inc),y-10,rx(inc+allowance),y+10),'#ac875e')
    p.rect((rx(inc+allowance),y-10,rx(a1),y+10),'#796386')
    for a in [inc,abs(LAT)-rim]:
        p.line([(rx(a),y-22),(rx(a),y+22)],INK,1.2)
    p.text(rx(inc),y-54,f'−{inc:.1f}°',19,MINT,'mono','mt')
    p.text(rx(abs(LAT)-rim),y-54,f'−{abs(LAT)-rim:.3f}°',19,LILAC,'mono','mt')
    p.text(x,687,f'Apparent solar radius uses the full {allowance:.3f}° allowance.',21,PALE)
    p.text(x,723,'The nominal limiting ray grazes the rim.',20,PALE)
    p.line([(x,775),(1866,775)],RULE)
    p.text(x,804,'Variant thrust',23,LILAC,'bold')
    p.text(1864,795,f"{ALPHA['local']['thrust_N']/1e17:.3f} × 10¹⁷ N",37,INK,'cond','rt')
    p.text(x,875,'Reversal and shade retuning need engineering.',23,INK,'bold')
    p.stamp('Source   /   Alpha mission-rim trace and planetary sightline allowance     •     Push-leg meridian')
    p.save('cap_tilted')

def dimension(p,a,b,y,label,source_y):
    p.line([(a,source_y),(a,y+5)],MUTED,.9)
    p.line([(b,source_y),(b,y+5)],MUTED,.9)
    mid=(a+b)/2
    p.arrow((mid,y),(a,y),MINT,1.2,6)
    p.arrow((mid,y),(b,y),MINT,1.2,6)
    p.text(mid,y-8,label,17,MINT,'mono','mb')


def sector(work):
    p=Plate(2,'From shell to slot','A local tangent-plane view resolves the kilometre apertures, service gaps and commanded vane sweep.')
    panel=Image.open(work/'plan.tif').convert('RGBA')
    hero=Image.open(work/'oblique.tif').convert('RGBA')
    anchors=json.loads((work/'camera.json').read_text())['oblique']
    row=RB[D.SAMPLE_RING-1]
    side=STATITE['side_m']; pitch=STATITE['slot_pitch_m']; gap=pitch-side
    # Orthographic plan has a 1.04-side camera span.
    p.line([(394,194),(394,950)],RULE)
    p.line([(1172,194),(1172,950)],RULE)
    p.section(54,194,'LOCATION   /   SHELL')
    v=View(211,418,217,-6)
    shell(p,v,RB,D.COLOR_STOPS)
    theta=RAD((row['inner_colat_deg']+row['outer_colat_deg'])/2)
    point=v.sphere(theta,-math.pi/2)
    p.ellipse((point[0]-7,point[1]-7,point[0]+7,point[1]+7),None,AMBER,2)
    p.leader(point,(158,454),(72,454),f'R{D.SAMPLE_RING:02d}',AMBER)
    solar(p,v)
    p.scale(55,483,v.ppu*.2,'0.2 AU')
    p.line([(54,525),(360,525)],RULE)
    p.section(54,553,'RING BAND   /   MERIDIAN')
    # True angle/arc-length mapping, compressed tangential range sampled below.
    mid=(row['outer_colat_deg']+row['inner_colat_deg'])/2
    delta=row['outer_colat_deg']-row['inner_colat_deg']
    def band_y(theta): return 687+(theta-mid)*54/delta
    for i in range(D.SAMPLE_RING-2,D.SAMPLE_RING+1):
        r=RB[i]
        color=D.grade_color(G[i],G,D.COLOR_STOPS)
        col=tuple(int(c*(.55 if i!=D.SAMPLE_RING-1 else .89)) for c in color)
        low,high=band_y(r['inner_colat_deg']),band_y(r['outer_colat_deg'])
        p.rect((55,low+1,359,high-1),col)
        p.text(66,(low+high)/2,f'R{i+1:02d}',17,'#102731','mono','lm')
    p.ellipse((218,677,238,697),None,INK,1.4)
    p.line([(228,674),(228,700)],INK,1)
    p.line([(214,687),(242,687)],INK,1)
    p.text(54,797,f"{row['inner_colat_deg']:.3f}–{row['outer_colat_deg']:.3f}° colatitude",21,INK,'bold')
    p.text(54,832,f"{row['supported_loading_g_m2']:.4f} g/m² service grade",20,PALE)
    km=R*CONST['AU_m']*RAD(delta)/1000
    p.text(54,878,f'{km/1e6:.3f} million km across band',18,PALE)
    p.text(54,905,'Crosshair locates the sample.',18,PALE)
    p.section(425,194,'SLOT FIELD   /   NORMAL TO APERTURE')
    p.text(425,229,'6 × 6 deployed segments',23,INK,'bold')
    px=.098; x0,y0=452,298
    rendered=side*1.04*px
    for i in range(6):
        for j in range(6):
            xy=(x0+i*pitch*px-(rendered-side*px)/2,y0+j*pitch*px-(rendered-side*px)/2)
            p.image(panel,xy,(rendered,rendered))
    x1=x0+side*px/2;x2=x1+pitch*px
    dimension(p,x1,x2,287,f'{pitch/1000:g} km pitch',y0+16)
    endy=y0+(5*pitch+side)*px
    # Call out the true open gap between the last two rows of columns.
    left=x0+3*pitch*px+side*px;right=left+gap*px
    gy=endy-12; y=endy+20
    p.line([(left,gy),(left,y+4)],MINT);p.line([(right,gy),(right,y+4)],MINT)
    p.arrow((left-24,y),(left,y),MINT,1,6);p.arrow((right+25,y),(right,y),MINT,1,6)
    p.text(right+35,y-8,f'{gap:g} m gap',18,MINT,'mono')
    p.scale(430,950,px*1000,'1 km')
    # Hero from Cycles, with endpoints from the camera pass.
    hx,hy,hw,hh=1268,230,526,374
    p.section(1205,194,'SINGLE SEGMENT   /   OPTICAL FACE')
    p.image(hero,(hx,hy),(hw,hh))
    def ap(n):return hx+anchors[n][0]*hw/hero.width,hy+anchors[n][1]*hh/hero.height
    # Put the hardware names in one keyed strip. The projection supplies the
    # endpoint at the fitting; the offset bubbles stay clear of the labels.
    for name,number,dx,dy,color in [('hub',1,-66,36,INK),('clevis',2,37,-50,AMBER),('boom',3,49,36,MINT)]:
        x,y=ap(name)
        dest=(x+dx,y+dy)
        p.line([(x,y),dest],color,2)
        p.dot(x,y,3.5,color)
        p.ellipse((dest[0]-13,dest[1]-13,dest[0]+13,dest[1]+13),DARK,color,1.5)
        p.text(*dest,str(number),16,color,'bold','mm')
    for x,n,label,col in [(1210,1,'Service hub',INK),(1426,2,'Vane clevis',AMBER),(1630,3,'Boom harness',MINT)]:
        p.text(x,600,f'{n}  {label}',21,col,'bold')
    p.line([(1205,633),(1867,633)],RULE)
    p.section(1205,655,'VANE SWEEP   /   TRANSVERSE SECTION')
    width=BASE['vane_area']['value']/4/(side*D.PANEL['vane_length_fraction'])
    tilt=STATITE['vane_max_tilt_deg']
    cx,cy=1503-(side/2-side*D.PANEL['vane_offset_fraction'])*2.05,766
    k=2.05
    # Same abscissa and ordinate scale in this section. Pivot heights omitted.
    a=RAD(tilt);half=k*width/2
    p.line([(1218,cy),(cx-half,cy)],PALE,2)
    p.line([(cx+half,cy),(1503,cy)],PALE,2)
    p.line([(1708,cy),(1852,cy)],PALE,2)
    p.line([(cx-half*COS(a),cy+half*SIN(a)),(cx+half*COS(a),cy-half*SIN(a))],MINT,3)
    p.dash([(cx-half*COS(a),cy-half*SIN(a)),(cx+half*COS(a),cy+half*SIN(a))],MINT,1)
    p.dot(cx,cy,3,INK)
    dimension(p,1503,1503+k*gap,741,f'{gap:g} m',cy+4)
    p.text(1205,704,'Glint limits',17,AMBER)
    p.arrow((cx,cy),(cx-55*SIN(2*a),cy-55*COS(2*a)),AMBER,1.5,9)
    p.arrow((cx,cy),(cx+55*SIN(2*a),cy-55*COS(2*a)),AMBER,1.5,9)
    p.text(1205,797,f"±{tilt:g}° vane command  /  ±{2*tilt:g}° specular deflection",22,INK,'bold')
    p.text(1205,836,f"Four inboard vanes total {BASE['vane_area']['value']:,.0f} m². At full tilt the tip",20,PALE)
    p.text(1205,866,f"moves {width/2*SIN(a):.2f} m out of plane. The static footprint stays inside its slot.",20,PALE)
    p.text(1205,911,'Dynamic clearance and glint control remain open.',20,AMBER,'bold')
    p.stamp(f"Illustrative panel proxy   /   {D.PANEL['film_depth_m']:g} m display film vs ≈{BASE['areal_density']['value']*1000/P['cad']['mirror']['film_density_kg_m3']:.1f} µm all-up equivalent   •   Fittings enlarged schematically")
    p.save('cap_sector')


def cloud(p,cx,cy,diameter):
    """Edge-on area-equivalent screen glyph. No physical cloud depth is assumed."""
    for j in range(19):
        y=cy+(j/18-.5)*diameter
        p.dot(cx,y,max(.46,min(1.7,diameter*.016)),MINT)
    p.line([(cx-2,cy-diameter/2),(cx+2,cy-diameter/2)],MINT)
    p.line([(cx-2,cy+diameter/2),(cx+2,cy+diameter/2)],MINT)


def system():
    p=Plate(4,'Earth illumination and the L1 shade','The model attenuates the solar disk. Extended infrared from the cap still reaches Earth.')
    rail(p);p.section(54,194,'HELIOCENTRIC PROJECTION   /   EARTH IN THE ECLIPTIC')
    v=View(613,677,551,-10)
    orbit=CONST['earth_radius_AU'];sep=SHADE['reference_earth_distance_m']
    earth=v.point(orbit,0,0);sh=v.point(orbit-sep/CONST['AU_m'],0,0)
    d_eq=2*math.sqrt(SH['area']['value']/math.pi)
    r_earth=SHADE['earth_mean_radius_m']
    p.line(v.circle(orbit),'#69899c',1.6)
    p.dash(v.circle(R),'#3b5363',1,5,7)
    p.dash([(v.x,v.y),(v.x,244)],'#597384')
    shell(p,v,RB,D.COLOR_STOPS)
    # Two outward-face rays sampled in the meridian nearest Earth.
    for theta,az,m in [(60,-12,.72),(72,-20,.56)]:
        pt=v.sphere(RAD(theta),RAD(az))
        stop=np.asarray(pt)*(1-m)+np.asarray(earth)*m
        p.line([pt,earth],PINK,1.5)
        p.arrow(pt,tuple(stop),PINK,1.4,10)
        p.dot(*pt,2.4,PINK)
    solar(p,v)
    p.line([(v.x+4,v.y),earth],AMBER,2)
    p.arrow((v.x+80,v.y),(v.x+219,v.y),AMBER,2,12)
    cloud(p,*sh,d_eq/CONST['AU_m']*v.ppu*D.SHADE_DISPLAY)
    p.dot(*earth,r_earth/CONST['AU_m']*v.ppu*D.EARTH_DISPLAY,'#8bb5d9')
    p.leader(v.sphere(RAD(45),RAD(158)),(277,319),(81,319),'Graded statite cap',PALE)
    p.leader((v.x,v.y),(553,715),(435,715),'Solar disk',AMBER)
    p.leader((sh[0],sh[1]+6),(1096,791),(889,791),'Earth L1 shade cloud',MINT)
    p.leader(earth,(1189,720),(1250,720),'Earth','#bad6ef')
    o=v.point(orbit*COS(2.1),orbit*SIN(2.1),0)
    p.leader(o,(246,818),(81,818),'Earth orbit',PALE)
    p.text(81,830,f'{orbit:g} AU',18,PALE)
    # Label outside the cap; the legend distinguishes the projected paths below.
    p.scale(54,931,v.ppu*.2,'0.2 AU')
    p.arrow((382,934),(439,934),AMBER,2)
    p.text(450,922,'Direct disk light',22,AMBER,'bold')
    p.arrow((707,934),(764,934),PINK,2)
    p.text(775,922,'Extended-cap infrared',22,PINK,'bold')
    x=1332
    p.section(x,194,'EARTH–SUN LINE   /   TERMINAL DETAIL')
    p.text(x,237,'Sunward of Earth',29,INK,'bold')
    sc=373/sep
    cx,cy=1420,375
    ex=cx+sc*sep
    cloud_d=d_eq*sc*D.LOCAL_SHADE_DISPLAY
    p.arrow((x,cy),(cx-5,cy),AMBER,2)
    p.arrow((cx+4,cy),(ex-12,cy),AMBER,1.4)
    p.arrow((x+24,cy-82),(ex-8,cy-2),PINK,1.8)
    cloud(p,cx,cy,cloud_d)
    er=r_earth*sc*D.LOCAL_EARTH_DISPLAY
    p.dot(ex,cy,er,'#82afd0')
    p.text(cx,cy+29,'L1 shade',17,MINT,'mono','mt')
    p.text(ex,cy+29,'Earth',17,PALE,'mono','mt')
    dimension(p,cx,ex,cy+87,'',cy+55)
    p.text((cx+ex)/2,cy+76,f'{sep/1e9:.2f} million km',19,INK,'mono','mb')
    p.text(x,491,f'Earth diameter ×{D.LOCAL_EARTH_DISPLAY}   /   Equivalent screen ×{D.LOCAL_SHADE_DISPLAY}',19,PALE)
    p.text(x,521,'Cloud overlap and optical performance remain open.',19,PALE)
    p.line([(x,569),(1867,569)],RULE)
    p.section(x,597,'EQUATORIAL FLUX   /   BARE SUN = 1')
    direct=SH['earth_gain_local_design']
    ir=sum(SH['earth_cap_ir_over_bare'].values())
    block=SH['blocking_fraction'];net=SH['net_flux_ratio']
    transmitted=direct*(1-block)
    assert abs(transmitted+ir-net)<1e-5
    for j,(name,val,color) in enumerate([
        ('Unshaded solar disk',f'{direct:.4f}',AMBER),
        (f'Disk after {100*block:.2f}% blocking',f'{transmitted:.6f}',AMBER),
        ('Cap infrared reaching Earth',f'+ {ir:.6f}',PINK)]):
        y=646+j*49
        p.text(x,y,name,23,color,'bold')
        p.text(1864,y-3,val,31,INK,'cond','rt')
    p.line([(x,805),(1867,805)],RULE)
    p.text(x,830,'Target at Earth',23,INK,'bold')
    p.text(1864,822,f'{net:.3f} ×',39,MINT,'cond','rt')
    p.text(x,892,'Bolometric target. The spectrum changes.',21,PALE)
    p.stamp(f"Main view   /   Distances and Sun to scale   •   Earth ×{D.EARTH_DISPLAY}   •   Shade ×{D.SHADE_DISPLAY} relative to area-equivalent screen diameter")
    p.save('system_view')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work',type=Path,help='Reuse or retain intermediate TIFFs and projections')
    parser.add_argument('--plates', nargs='+', choices=['system','sector','layout','tilted'],
                        default=['layout','sector','tilted','system'])
    args=parser.parse_args()
    def render_all(work):
        if 'sector' in args.plates:
            work.mkdir(exist_ok=True,parents=True)
            cfg=work/'config.json'
            data=json.dumps(STATITE)
            digest=hashlib.sha256(data.encode())
            for src in ('cap_blender.py','cap_panel_detail.py','cap_detail.py'):
                digest.update((V4/src).read_bytes())
            stamp=work/'panel.sha256'
            if not (stamp.exists() and stamp.read_text()==digest.hexdigest()
                    and all((work/n).is_file() for n in ('camera.json','plan.tif','oblique.tif'))):
                cfg.write_text(data)
                subprocess.run([BLENDER,'-b','--factory-startup','-t','2','--python-exit-code','1','-P',
                                str(V4/'cap_blender.py'),'--',str(work)],check=True)
                stamp.write_text(digest.hexdigest())
        for plate in args.plates:
            if plate=='sector':
                sector(work)
            else:
                {'layout':layout,'system':system,'tilted':tilted}[plate]()
    if args.work:
        render_all(args.work.resolve())
    else:
        with tempfile.TemporaryDirectory(prefix='cap-v4-') as name:
            render_all(Path(name))

if __name__=='__main__':
    main()
