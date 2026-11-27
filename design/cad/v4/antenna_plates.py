"""Run A plate composition. PIL title blocks and leaders use the Cycles camera projections."""
import math, json
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from v4_params import RENDERS, CONST, P, STATITE, SHADE, ledger
from antenna_detail import A,H,L,PORT,SEP,R,NS,NH,WORK
from shade_detail import L as S, M as FM,N as FCOUNT
from shade_context_detail import EARTH_FACTOR,FLY_FACTOR,SAMPLE,UNIT
from station4_detail import BAL,FD,TH
W,HGT=1920,1080
INK='#eef3ee'; PALE='#b8cbd0'; MUT='#92a8b2'; GOLD='#f0bf78'; AQUA='#78d3d2'; RED='#eea084'; RULE='#344b5a'; FIELD='#0e1c2a'; DARK='#0a1623'
FONT=Path('/usr/share/fonts/truetype/sand-box/google')
@lru_cache(64)
def font(k,s):
 f={'text':'Barlow/Barlow-Regular.ttf','strong':'Barlow/Barlow-SemiBold.ttf','title':'Barlow Condensed/BarlowCondensed-SemiBold.ttf','mono':'IBM Plex Mono/IBMPlexMono-Regular.ttf','bmono':'IBM Plex Mono/IBMPlexMono-Medium.ttf'}[k]
 return ImageFont.truetype(str(FONT/f),s)
def txt(d,x,y,t,sz=22,color=INK,k='text',anchor='lt'):
 d.text((x,y),t,font=font(k,sz),fill=color,anchor=anchor,stroke_width=0)
def line(d,pts,c=RULE,w=1): d.line([tuple(q) for q in pts],fill=c,width=w)
def arrow(d,a,b,c=AQUA,w=2,size=9):
 line(d,[a,b],c,w);a,b=np.array(a),np.array(b);v=(b-a)/np.linalg.norm(b-a);r=np.array([-v[1],v[0]])
 d.polygon([tuple(b),tuple(b-v*size+r*size*.44),tuple(b-v*size-r*size*.44)],fill=c)
def dash(d,points,c,pattern=(8,6),width=1):
 for p,q in zip(points,points[1:]):
  p,q=np.array(p),np.array(q);dl=np.linalg.norm(q-p)
  if dl<.01:continue
  v=(q-p)/dl
  for l in np.arange(0,dl,sum(pattern)):
   line(d,[p+v*l,p+v*min(dl,l+pattern[0])],c,width)
def tag(d,x,y,t):txt(d,x,y,t,17,AQUA,'bmono')
def note(d,x,y,t,c=PALE,sz=21):
 for i,s in enumerate(t.split('\n')):txt(d,x,y+i*int(sz*1.28),s,sz,c)
def block(d,x,y,num,title,body):
 txt(d,x,y+6,num,16,GOLD,'bmono');txt(d,x+45,y,title,32,INK,'title');note(d,x+45,y+39,body,PALE,20)
def meter(d,x,y,width,label):
 line(d,[(x,y),(x+width,y)],INK,3);line(d,[(x+width*.5,y),(x+width,y)],GOLD,3)
 for xx in [x,x+width*.5,x+width]:line(d,[(xx,y-5),(xx,y+5)],INK)
 txt(d,x,y+12,label,15,PALE,'mono')
def rail(d,x=1435):line(d,[(x,202),(x,928)],RULE)
def metric(d,x,y,value,unit,desc):
 txt(d,x,y,value,53,INK,'title')
 n=d.textlength(value,font=font('title',53))
 txt(d,x+n+10,y+16,unit,24,GOLD,'strong')
 txt(d,x,y+60,desc,18,MUT,'text')
def plate(title,sub,code,zone):
 yy,xx=np.ogrid[:HGT,:W]
 radial=np.exp(-((xx-730)/830)**2-((yy-525)/480)**2)
 im=Image.fromarray(np.stack([a+b*radial for a,b in [(8,7),(19,13),(31,15)]],-1).astype('uint8')).convert('RGBA')
 d=ImageDraw.Draw(im)
 # Small survey ticks locate callouts without competing with dark equipment.
 for x in range(60,1890,40):
  for y in range(207,941,40):d.point((x,y),fill='#38505d')
 for x in range(56,1870,80):line(d,[(x,176),(x,180)],RULE)
 txt(d,56,30,'JASON KING    /    STELLAR ENGINE',17,AQUA,'bmono')
 txt(d,56,58,title,69,INK,'title')
 txt(d,58,137,sub,23,PALE)
 txt(d,1863,31,'ENGINEERING ATLAS      /      '+code,18,GOLD,'bmono','rt')
 txt(d,1863,63,zone,21,PALE,'strong','rt')
 line(d,[(56,174),(1864,174)],RULE,2);line(d,[(56,174),(190,174)],AQUA,3)
 return im,d
def finish(im,d,name,foot):
 line(d,[(56,970),(1864,970)],RULE,2)
 txt(d,56,997,'UNVERIFIED concept CAD - v4',24,INK,'strong');txt(d,1865,1002,foot,17,PALE,'mono','rt')
 im.convert('RGB').save(RENDERS/(name+'.png'),optimize=True)
class View:
 def __init__(self,im,key,x,y,w=None):
  self.im=im;self.key=key;self.x=x;self.y=y
  self.meta=json.loads((WORK/(key+'.json')).read_text());self.raw=Image.open(WORK/(key+'.png')).convert('RGBA')
  self.factor=(w or self.raw.width)/self.raw.width; self.ppu=self.factor*self.meta['w']/self.meta['span']
 def show(self):
  r=self.raw
  if self.factor!=1:r=r.resize((round(r.width*self.factor),round(r.height*self.factor)),Image.Resampling.LANCZOS)
  self.im.alpha_composite(r,(self.x,self.y))
 def xy(self,p):
  q=np.array(p)-self.meta['center']
  return np.array([self.x+self.factor*self.meta['w']/2+q@self.meta['right']*self.ppu,self.y+self.factor*self.meta['h']/2-q@self.meta['up']*self.ppu])
 def bar(self,d,x,y,units,label):meter(d,x,y,units*self.ppu,label)
def call(d,label,at,p,end='left',c=AQUA):
 x,y=at
 width=d.textlength(label,font=font('bmono',17))
 xx=x+width if end=='left' else x
 txt(d,x,y,label,17,INK,'bmono')
 # Use the target-facing edge so a returning leader cannot cross its own text.
 horizontal=xx-18 if end=='left' else xx+18
 edge_y=y-7 if p[1]<y else y+24
 elbow=(horizontal,edge_y)
 line(d,[(x,edge_y),(x+width,edge_y)],RULE)
 line(d,[elbow,(horizontal+(.28*(p[0]-horizontal)),edge_y),p],c,1)
 d.ellipse((p[0]-4,p[1]-4,p[0]+4,p[1]+4),fill=DARK,outline=c,width=2)
def ringpath(v,c,r):
 return [v.xy((c[0]+r*math.cos(a),c[1]+r*math.sin(a),c[2])) for a in np.linspace(0,math.tau,145)]
def dots(d,x,y):d.ellipse((x-4,y-4,x+4,y+4),fill=GOLD)
def hero():
 im,d=plate('Alfvén dipole test article','Sparse, electrically driven plasma contacts in a transverse plane','A1  /  07','OPTIONAL RESEARCH ARTICLE')
 v=View(im,'hero',43,221,1375)
 for s in [-1,1]:
  pp=ringpath(v,(s*SEP/2,0,0),R)
  dash(d,pp,'#53969b',(6,5),2)
 v.show()
 tag(d,57,201,'DEPLOYED GEOMETRY')
 d.rounded_rectangle((59,248,440,457),radius=7,fill='#122432',outline=RULE,width=1)
 tag(d,72,262,'SPINE   /   SLIDING GUIDE')
 guide=View(im,'guide',76,287,327);guide.show()
 guide.bar(d,81,425,.20,'200 mm')
 txt(d,211,429,'Split ceramic liner',17,INK,'strong')
 call(d,'ELECTRODE A',(58,507),v.xy((-SEP/2,0,50)))
 call(d,'3 km CONTACT RADIUS',(628,282),v.xy((SEP/2-R,0,0)))
 call(d,'W SPINE  /  C/C FRAME',(658,635),v.xy((1300,0,0)),'right')
 call(d,'ELECTRODE B',(1144,530),v.xy((SEP/2,0,50)),'right')
 v.bar(d,61,899,2500,'2.5 km  /  in projection')
 rail(d);x=1470
 tag(d,x,212,'ELECTRICAL CIRCUIT')
 for yy,idx,title,b in [(263,'01','Optical receiver',f"{H['optical_W']/1000:.0f} kW requested on a pass"),(395,'02','Bipolar DC-fed drive',f"{H['bus_W']/1000:.1f} kW bus  ·  {A['current_rms_A']:.0f} A RMS"),(527,'03','Two Alfvén wings',f"{H['both_wings_W']/1000:.2f} kW into local waves"),(659,'04','Outward at the base',f"{L['cases']['single_pass_step_no_cascade']['outward_basal_W_per_unit_on']:.3f} W favorable single pass")]:
  block(d,x,yy,idx,title,b)
  if idx!='04':line(d,[(x+11,yy+58),(x+11,yy+109)],'#446671',2)
 line(d,[(x,776),(1864,776)],RULE);note(d,x,801,f"{H['total_kg']/1e6:.2f} million kg with one year of Xe.\nDashed rims mark the contact radius.\nThe area between spokes is open.",sz=22)
 txt(d,300,858,f"{SEP/1000:.0f} km between electrode centres   ·   {NS} spokes per end   ·   {NS*NH*2} gated heads",25,INK,'strong')
 txt(d,300,904,'Overview widths: ribbons ×34, chord Ø ×22, conductor Ø ×300. Truss bays sampled 1 in 10.',19,MUT)
 finish(im,d,'antenna_hero','Optional research article - zero mission thrust')
def detail():
 im,d=plate('Electrode and thermal hardware','Rear-side construction of the protected receiver deck and one representative contactor bay','A2  /  07','OPTIONAL RESEARCH ARTICLE')
 line(d,[(1118,213),(1118,933)],RULE)
 tag(d,56,203,'A   /   REAR OF CENTRAL SPINE');tag(d,1150,203,'B   /   ELECTRODE SPOKE')
 v=View(im,'cold',39,276,1060);u=View(im,'head',1137,294,729);v.show();u.show()
 call(d,'300 K SKY RADIATOR',(69,257),v.xy((-5,0,2.7)))
 call(d,'InGaAsP RECEIVER',(826,266),v.xy((12.8,0,3)),'right')
 call(d,'REAR BAFFLES',(63,736),v.xy((0,-10.85,1)))
 call(d,'SEGMENTED C/C SHIELD',(730,835),v.xy((14,-11.17,0)),'right')
 call(d,'GATED LaB6 HEAD',(1176,270),u.xy((.35,0,1.12)))
 call(d,'Mo COLLECTOR',(1655,290),u.xy((2.5,0,-.09)),'right')
 call(d,'Xe METERING VALVE',(1150,690),u.xy((-.9,-.79,.35)))
 call(d,'ISOLATED CLAMP',(1660,704),u.xy((1.68,-1.02,-.01)),'right')
 v.bar(d,68,903,5,'5 m');u.bar(d,1160,887,1,'1 m')
 note(d,255,884,f"{H['receiver_m2']:.1f} m² receiver  ·  {H['radiator_m2']:.0f} m² radiator\nOne-sided cold surface behind the sunward shield.",sz=21)
 note(d,1330,836,"Four heads per spoke reverse roles with polarity.\nMo foil is 0.10 mm in service. Local cutaway\nenlarges the foil to 180 mm (×1,800).",sz=20)
 finish(im,d,'antenna_detail','Hot structures, plasma closure and shadow margins remain unqualified')
def shade():
 from shade_detail import ROOT, CLOCK, RELIEF, FILM, WEB, make
 im,d=plate('Earth L1 shade flyer','A 600 mm refracting disk with three fixed tabs for steering, power and sensing','A4  /  07','CASE S   /   EARTH PROTECTION')
 v=View(im,'fly',14,248,1100);v.show()
 line(d,[(1144,205),(1144,931)],RULE)
 tag(d,57,201,'ASSEMBLED   /   SCREEN FACE')
 def ear(radius,index=0):
  angle=CLOCK+index*math.tau/3
  return v.xy((radius*math.cos(angle),radius*math.sin(angle),.001))
 call(d,'LAMINATED TAB ROOT',(60,277),ear(ROOT,1))
 call(d,'TRACKER WINDOW',(865,294),ear(ROOT+.096),'right')
 call(d,'CONTROL TAB',(55,750),ear(ROOT+.050,2))
 webs=[T[:3,3] for _,name,_,_,_,T,_ in make().parts if name=='Web land']
 point=min(webs,key=lambda pt:np.linalg.norm(pt[:2]-[.16,-.069]))
 call(d,'HEXAGONAL SUPPORT WEB',(855,784),v.xy((*point[:2],(FILM+WEB)*RELIEF)),'right')
 v.bar(d,60,905,.10,'100 mm')
 txt(d,288,877,f"Ø {SHADE['flyer_optical_diameter_m']*1000:.0f} mm   ·   {FM*1000:.3f} g all-up target",31,INK,'title')
 txt(d,288,915,'Drawn web width ×16. Fittings illustrative.',21,PALE)
 tag(d,1172,202,'LAYERS   /   EXPLODED ALONG THE NORMAL')
 u=View(im,'exp',1199,221,520);u.show()
 txt(d,1175,577,'Film, web, substrate, mirrors and sensors',21,INK,'strong')
 tag(d,1175,633,'OPTICAL SURFACE')
 note(d,1389,627,'Four phase levels on 15 µm centres.\nMicrostructure omitted at this scale.',sz=20)
 line(d,[(1175,706),(1862,706)],RULE)
 tag(d,1175,728,'ONE TAB   /   MAGNIFIED')
 e=View(im,'ear',1166,761,398);e.show()
 note(d,1570,774,'Radial mirror banks occupy\n2% of the optical disk area.\nPV strips and trackers share\nthe outboard end.',sz=20)
 finish(im,d,'shade_flyer',f'Film 1.4 µm + web 3.6 µm  /  assembled relief ×{RELIEF}  /  optical microstructure unresolved')


if __name__=='__main__':
 hero()
 detail()
 shade()
