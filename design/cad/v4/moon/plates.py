"""Compose four CAD2 engineering drawings from the v4 Moon Blender passes."""
import argparse
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from design import HERE,OWNER,CENTERS,PHASE,ROWS,PILOT,CLASS_DIAMETER
from source import TOWERS
from swarm_common import Q_

W,H=1920,1080
OUT=HERE/'renders'
INK='#ecf2f5';MUTED='#a5b8c4';FAINT='#7492a4';MINT='#81d9ca';GOLD='#f2bc77';BLUE='#8bbaf1';PINK='#dda3b6'
LINE='#344a5b'; BG='#0b1926';PANEL='#112332'
FONTS=Path('/usr/share/fonts/truetype/sand-box/google')
@lru_cache(None)
def font(size,kind):
    file={'body':'Barlow/Barlow-Regular','bold':'Barlow/Barlow-SemiBold',
          'display':'Barlow Condensed/BarlowCondensed-SemiBold','mono':'IBM Plex Mono/IBMPlexMono-Regular'}[kind]
    return ImageFont.truetype(str(FONTS/(file+'.ttf')),size)

class Sheet:
    def __init__(self,num,title,subtitle,work):
        self.work=work
        self.im=Image.new('RGB',(W,H),BG);self.d=ImageDraw.Draw(self.im)
        self.txt(48,26,'JASON KING    /    DYSON SWARM',19,MINT,'mono')
        self.txt(48,55,title,57,INK,'bold')
        self.txt(51,122,subtitle,24,MUTED)
        self.txt(1872,30,f'LUNAR INDUSTRY   /   M–0{num}',21,MINT,'mono','rt')
        self.txt(1872,71,'CAD REVIEW   •   27 NOV 2026',16,FAINT,'mono','rt')
        self.rule(48,163,1872,163)
        self.rule(48,990,1872,990)
        self.txt(48,1017,'UNVERIFIED concept CAD - v4',23,INK,'bold')
    def txt(self,x,y,value,size=20,color=INK,kind='body',anchor='lt'):
        self.d.text((round(x),round(y)),value,font=font(size,kind),fill=color,anchor=anchor)
    def rule(self,x,y,x1,y1,c=LINE,width=1):self.d.line((x,y,x1,y1),fill=c,width=width)
    def sub(self,x,y,t):self.txt(x,y,t,17,MINT,'mono')
    def mark(self,point,dx,dy,tag,color):
        x,y=point;px,py=x+dx,y+dy
        self.d.line((x,y,px,py),fill=BG,width=4)
        self.d.line((x,y,px,py),fill=color,width=2)
        self.d.ellipse((x-3,y-3,x+3,y+3),fill=color,outline=BG)
        self.d.ellipse((px-15,py-15,px+15,py+15),fill=BG,outline=color,width=2)
        self.txt(px,py,tag,18,color,'bold','mm')
    def view(self,key,x,y,w,h):
        data=json.loads((self.work/(key+'.json')).read_text())
        with Image.open(self.work/(key+'.tif')) as f:
            assert abs(w/h-f.width/f.height)<.014
            im=f.convert('RGBA').resize((w,h),Image.Resampling.LANCZOS)
            self.im.paste(im,(x,y),im)
        return ({n:(x+pt[0]*w,y+pt[1]*h) for n,pt in data['anchors'].items()},
                data['metres_per_pixel']*data['size'][0]/w)
    def scale(self,x,y,metres,mpp,unit='m'):
        n=metres/mpp
        for k in range(4):
            self.d.rectangle((x+n*k/4,y,x+n*(k+1)/4,y+5),fill=INK if k%2==0 else BG,outline=FAINT)
        self.txt(x+n+9,y-5,f'{metres:g} {unit}',17,MUTED,'mono')
    def note(self,s):self.txt(1871,1023,s,18,MUTED,'body','rt')
    def save(self,key):self.im.save(OUT/(key+'.png'),optimize=True)
    def metric(self,x,y,value,label):
        self.txt(x,y,value,42,INK,'display')
        self.txt(x,y+48,label,20,MUTED)
    def caption(self,x,y,title,lines):
        self.txt(x,y,title,25,INK,'bold')
        for i,line in enumerate(lines):self.txt(x,y+38+27*i,line,21,MUTED)

def site(work,bom,loc):
    a=bom['results']['accounting']
    s=Sheet(1,'Connecting Ridge industrial district','One production campus at equipment scale, with the solar sectors and retained pilot plotted at their own scales.',work)
    s.sub(50,190,'PRODUCTION COURTS   /   OBLIQUE FROM NORTHEAST')
    pts,k=s.view('site',40,207,1190,734)
    for n,dx,dy,t,c in [('mre',63,48,'A',GOLD),('pack',-34,57,'B',BLUE),('warm',74,-53,'C',MINT),('cold',-52,-50,'D',MINT),('yard',-50,24,'E',GOLD)]:
        s.mark(pts[n],dx,dy,t,c)
    s.scale(56,920,20,k)
    s.txt(225,915,'A  Melt courts     B  Battery court     C / D  Warm / cold radiators     E  Freight yard',20,INK,'bold')
    s.rule(1245,189,1245,960)
    x=1276
    s.sub(x,190,'DISTRICT   /   FLAT OCCUPANCY STUDY')
    px=.043;ww=2200*px;hh=1600*px
    x0,y0=1320,231
    one=loc['campus'];field=np.array(one['Tracker wing'])
    for i in range(10):
        xx=x0+i%5*ww;yy=y0+i//5*hh
        s.d.rectangle((xx,yy,xx+ww-2,yy+hh-2),fill=PANEL,outline=LINE)
        for u,v,z in field.reshape(40,20,3).mean(axis=1):
            sx=xx+ww/2+u*px;sy=yy+hh/2-v*px
            s.d.line((sx,sy,sx+3,sy),fill=BLUE)
        s.d.point((xx+ww/2+350*px,yy+hh/2+180*px),fill=INK)
        s.d.rectangle((xx+ww/2-3,yy+hh/2-2,xx+ww/2+3,yy+hh/2+2),fill=GOLD)
    s.scale(x0,389,2000,1/px)
    s.txt(x,426,'10 parcels × 2.2 × 1.6 km  •  35.2 km² envelope',22,INK,'bold')
    s.txt(x,458,'Blue marks locate solar sectors. White marks the service pad.',20,MUTED)
    s.rule(x,501,1870,501)
    s.sub(x,524,'POWER FIELD   /   ONE OF 400 SECTORS')
    field=np.array(loc['pv_sector']['Tracker wing'])
    px=1.62;ox,oy=1416,653
    for u,v,z in field:
        xx=ox+u*px;yy=oy-v*px
        s.rule(xx-2.5*px,yy,xx+2.5*px,yy,BLUE,4)
    s.scale(1304,753,25,1/px)
    s.view('field',1518,554,201,227)
    s.txt(1710,566,'20 wings',25,INK,'bold')
    s.txt(1710,606,'15 m² each',19,MUTED)
    s.txt(1710,637,'6 m masts',19,MUTED)
    s.txt(1710,669,'90 m rows',19,MUTED)
    s.txt(1710,709,'Typical mast',16,FAINT,'mono')
    s.rule(x,793,1870,793)
    s.sub(x,815,'RETAINED PILOT   /   SEPARATE RIDGE DATUM')
    tw=np.array(TOWERS);px=min(170/np.ptp(tw[:,0]),96/np.ptp(tw[:,1]));xx=1330-tw[:,0].min()*px;yy=850+tw[:,1].max()*px
    for u,v,z in tw:
        u=xx+u*px;v=yy-v*px
        s.d.ellipse((u-2,v-2,u+2,v+2),fill=BLUE)
    s.scale(1280,958,100,1/px)
    s.txt(1515,854,'26.377 t pilot, counted once',22,INK,'bold')
    s.txt(1515,891,'10 × 880.100 t industrial hardware',19,MUTED)
    s.txt(1515,926,f"{a['district_plus_pilot_kg']/1000:,.3f} t assigned on the surface",21,GOLD,'bold')
    s.note('Court and parcel origins are planning assumptions. Only pilot mast elevations use the site terrain samples.')
    s.save('site')

def process(work,bom):
    a=bom['results']['process']
    s=Sheet(2,'Regolith processing at the hot face','Each campus splits ore into five streams. The melt cells and carbothermal retorts receive separate feed parcels.',work)
    s.sub(50,191,'DIRECT ELECTROLYSIS   /   SERVICE SECTION')
    pts,k=s.view('cell',44,229,617,595)
    for n,dx,dy,t,c in [('hood',67,5,'A',MINT),('plates',74,41,'B',GOLD),('liner',-57,-23,'C',BLUE)]:
        s.mark(pts[n],dx,dy,t,c)
    s.scale(56,846,.10,k)
    s.txt(52,892,'A  Gas pickup     B  Electrode pair     C  Hot liner',22,INK,'bold')
    s.txt(52,928,'Front walls removed. Hood lifted 260 mm, pair lifted 100 mm.',19,MUTED)
    s.rule(681,186,681,961)
    s.sub(711,191,'WORKING WELL   /   TRANSVERSE SECTION')
    cx,cy=923,575
    px=1160;cw=.18;depth=.255;plateh=.20;gap=.008;thick=.003
    lo,hi=cx-cw*px/2,cx+cw*px/2
    s.d.rectangle((lo-14,cy-depth*px-25,hi+14,cy+15),fill='#c17c50')
    s.d.rectangle((lo,cy-depth*px-25,hi,cy),fill=BG)
    s.d.rectangle((lo,cy-depth*px,hi,cy),fill='#795236')
    s.rule(lo,cy-depth*px,hi,cy-depth*px,GOLD,2)
    for side,col in [(-1,'#a3b6c0'),(1,'#e0a063')]:
        x=cx+side*(gap+thick)*px/2
        s.d.rectangle((x-thick*px/2,cy-(.022+plateh)*px,x+thick*px/2,cy-.022*px),fill=col)
        s.rule(x,cy-(.022+plateh)*px,x,cy-depth*px-48,col,2)
    yy=cy-depth*px
    s.rule(hi+17,yy,1064,yy,FAINT);s.rule(hi+17,cy,1064,cy,FAINT);s.rule(1056,yy,1056,cy,FAINT)
    s.txt(1071,489,'255 mm',18,MUTED,'mono')
    s.rule(cx+4,cy-.151*px,1013,cy-.125*px,MINT,2)
    s.txt(1024,cy-.145*px,'8 mm gap',18,MINT,'bold')
    s.txt(711,625,'250 × 200 mm wetted face',24,INK,'bold')
    s.txt(711,663,'22 mm floor clearance. Both terminals pass',20,MUTED)
    s.txt(711,690,'through insulated penetrations in the hood.',20,MUTED)
    s.rule(711,746,1168,746)
    s.metric(711,774,f"{a['net_liquid_kg']:.2f} kg",'Liquid per installed cartridge')
    s.txt(711,869,'32.84 kg gross cavity at assumed density.',20,MUTED)
    s.txt(711,902,'Immersed plates and leads displace 0.82 kg.',20,MUTED)
    s.rule(1191,186,1191,961)
    s.sub(1221,191,'CARBOTHERMAL   /   RETORT AND GAS SKID')
    pts,k=s.view('carbon',1208,263,666,346)
    s.scale(1230,610,1,k)
    s.caption(1221,667,'An enclosed path for process gas',[
        'Eight retorts share two recovery skids per campus.',
        'The cutaway exposes the 0.40 m hearth. The raised lid',
        'disconnects the gas line for this service view.'])
    s.rule(1221,824,1868,824)
    s.txt(1221,854,'120 kg/h to melt cells     •     80 kg/h to retorts',23,GOLD,'bold')
    s.txt(1221,899,'Other branches receive the remaining 200 kg/h.',20,MUTED)
    s.note('Cross-section uses equal scales in both axes. Separate equipment is grouped for comparison. Process rates are design assumptions.')
    s.save('process')

def yard(work,bom):
    s=Sheet(3,'Lunar mass-driver freight interface','Surface custody ends at weighed, sealed lots. The proposed transport leg begins beyond the packing court.',work)
    s.sub(49,191,'RECEIVING AND PACKING COURT   /   32 × 18 m')
    pts,k=s.view('yard',35,261,1190,619)
    for n,dx,dy,t,c in [('hauler',-51,-32,'A',BLUE),('stock',-55,40,'B',GOLD),('bench',44,42,'C',MINT)]:
        s.mark(pts[n],dx,dy,t,c)
    s.scale(57,884,5,k)
    s.txt(270,878,'A  Covered transfer truck     B  Three rows of ten stillages     C  Packing and inspection',21,INK,'bold')
    s.rule(1242,188,1242,960)
    s.sub(1271,191,'RETURN STILLAGE   /   LID LIFTED 0.32 m')
    pts,k=s.view('stillage',1324,219,466,399)
    s.scale(1280,594,.25,k)
    s.txt(1271,653,'150 kg empty  •  1.5 × 1.2 × 1.2 m',25,INK,'bold')
    s.txt(1271,694,'The liner, latches and corner fittings travel with the lot.',20,MUTED)
    s.rule(1271,753,1872,753)
    s.sub(1271,783,'DISTRICT FREIGHT   /   CONDITIONAL ANNUAL FLOW')
    r=PHASE['phase_3']['reference_design']['freight']
    s.metric(1271,831,f"{r['surface_tender_kg_yr']/1000:,.0f} t",'Offered at ten yards')
    s.metric(1573,831,f"{r['reference_received_kg_yr']/1000:,.0f} t",'Assumed depot receipt')
    s.txt(1271,942,'Launcher mass, alignment and flight service remain open.',20,GOLD,'bold')
    s.note('Bench, hauler and stillage detail are illustrative. The 10% receipt allowance is a planning assumption.')
    s.save('freight')

def landing(work,bom):
    s=Sheet(4,'Starship-class surface offload','A visiting lift basket meets the tiled hardstand. A campus gantry transfers rigging packages after touchdown.',work)
    s.sub(48,190,'GROUND HANDLING   /   LOWER VEHICLE SECTION')
    pts,k=s.view('landing',39,224,1176,718)
    for n,dx,dy,t,c in [('basket',-40,39,'A',GOLD),('gantry',43,-48,'B',MINT),('rover',52,17,'C',BLUE)]:
        s.mark(pts[n],dx,dy,t,c)
    s.scale(52,952,5,k)
    s.txt(246,946,'A  Basket and ramp     B  Site gantry     C  Service rover',21,INK,'bold')
    s.rule(1244,187,1244,962)
    x=1273
    s.sub(x,191,'PAD PLAN   /   LOCAL EAST–NORTH GRID')
    px=5.38;ox,oy=1531,420;rr=30*px
    s.d.ellipse((ox-rr,oy-rr,ox+rr,oy+rr),fill=PANEL,outline=FAINT,width=2)
    s.d.rectangle((ox-8*px,oy-10*px,ox+8*px,oy+10*px),fill='#59777a',outline=MINT,width=2)
    sx=ox-15*px;r=CLASS_DIAMETER/2*px
    s.d.ellipse((sx-r,oy-r,sx+r,oy+r),fill=BG,outline=GOLD,width=2)
    for i in range(4):
        t=(i+.5)*math.pi/2;fx=sx+7*px*math.cos(t);fy=oy+7*px*math.sin(t)
        s.d.ellipse((fx-3.5,fy-3.5,fx+3.5,fy+3.5),fill=GOLD)
    s.rule(ox,oy+10*px,1632,519,MINT,2);s.txt(1643,512,'Hardstand',20,MINT,'bold')
    s.rule(sx-10,oy-18,1370,342,GOLD,2);s.txt(1275,327,'Vehicle',20,GOLD,'bold')
    s.rule(1773,383,1773,328,INK,2);s.d.polygon([(1768,337),(1773,325),(1778,337)],fill=INK);s.txt(1773,297,'N',20,INK,'bold','mt')
    s.scale(1285,613,10,1/px)
    s.txt(1501,606,'60 m graded circle',22,INK,'bold')
    s.rule(x,669,1872,669)
    s.metric(x,701,'320 m²','16 × 20 m service hardstand')
    s.metric(1570,701,'48.0 t','1,280 ceramic tiles')
    s.caption(x,819,'Vehicle interface remains open',[
        'The 9 m barrel uses a Starship-family reference.',
        'Feet, basket, ramp and vehicle offset are assumed.',
        'Plume, bearing pressure and rated lift require flight data.'])
    s.note('Vehicle and native soil sit outside the assigned plant mass. The plan shows one assumed parked pose.')
    s.save('landing')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('work',type=Path)
    work=parser.parse_args().work;OUT.mkdir(exist_ok=True)
    bom=json.loads((HERE/'exports/moon_bom.json').read_text())
    loc=json.loads((work/'locations.json').read_text())
    site(work,bom,loc);process(work,bom);yard(work,bom);landing(work,bom)
