"""Compose the Cycles positives at the collector's plate size and type positions."""
import json
import math
import subprocess
import sys
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE=Path(__file__).resolve().parents[1]
WORK=BASE/'.work/runB'
RENDERS=BASE/'renders'
def record(k):return json.loads((BASE/'exports'/(k+'.json')).read_text())
ink='#f1ecdf';gold='#e8ba86';muted='#c3cdd1';line='#47575f';cool='#96d1e9';green='#adcebc'
@lru_cache(None)
def font(style,size):
    family={'serif':'Instrument Serif','sans':'Source Sans 3','mono':'IBM Plex Mono'}[style]
    file=subprocess.check_output(['fc-match','-f','%{file}',family],text=True)
    face=ImageFont.truetype(file,size)
    if style=='sans':
        try:face.set_variation_by_name('Regular')
        except (OSError,ValueError):pass
    return face
def text(x,y,s,style,size,col=ink,anchor='lt'):
    d.text((x,y),s,font=font(style,size),fill=col,anchor=anchor)
def paragraph(x,y,s,width,size=25,color=muted):
    face=font('sans',size);words=s.split();row=''
    for w in words:
        new=(row+' '+w).strip()
        if row and face.getlength(new)>width:
            text(x,y,row,'sans',size,color);y+=size*1.25;row=w
        else:row=new
    if row:text(x,y,row,'sans',size,color)
def badge(letter,p,end=None):
    x,y=p
    if end is not None:
        d.line((x,y,*end),fill='#a5b3b7',width=2);u,v=end;d.ellipse((u-3,v-3,u+3,v+3),fill=gold)
    d.ellipse((x-17,y-17,x+17,y+17),fill='#13212b',outline=gold,width=2)
    text(x,y,letter,'mono',18,gold,'mm')
def ruler(x,y,length,caption):
    d.line((x,y,x+length,y),fill=muted,width=2)
    for k in [0,.5,1]:d.line((x+k*length,y-5,x+k*length,y+5),fill=muted,width=2)
    text(x,y+11,caption,'mono',16,muted)
def arrow(a,b,color,width=5):
    a,b=np.array(a,dtype=float),np.array(b,dtype=float);h=(b-a)/np.linalg.norm(b-a);cross=np.array([-h[1],h[0]])
    base=b-18*h
    d.line((tuple(a),tuple(base+2*h)),fill=color,width=width)
    d.polygon([tuple(b),tuple(base+7*cross),tuple(base-7*cross)],fill=color)
def photo(k,x,y,w):
    im=Image.open(WORK/(k+'.png')).convert('RGBA')
    im=im.resize((w,round(w*9/16)),Image.Resampling.LANCZOS)
    plate.paste(im,(x,y),im)
    meta=json.loads((WORK/(k+'-projection.json')).read_text())
    return ({i:(x+u*w/1920,y+v*w/1920) for i,(u,v) in meta['marks'].items()},w/meta['span'])
def block(x,y,w,h):
    d.rounded_rectangle((x,y,x+w,y+h),3,fill='#0c1821',outline=line,width=1)
def corona(x,y,r):
    # Camera-space photographic bloom around the Cycles photosphere and thin atmosphere.
    yy,xx=np.indices((1080,1920));dx=xx-x;dy=yy-y
    a=np.arctan2(dy,dx);rad=np.hypot(dx,dy)/r
    streak=.50+.22*np.cos(5*a+rad*.65)+.14*np.sin(11*a-.45*rad)+.09*np.cos(31*a+.4*rad)
    light=(.21*np.exp(-np.maximum(rad-1,0)*.85)+.60*np.exp(-np.maximum(rad-1,0)*4))*(.55+streak)
    rgb=np.array(plate,dtype=float)
    rgb+=light[:,:,None]*np.array([218,122,48]);plate.paste(Image.fromarray(np.uint8(np.clip(rgb,0,255))))
def wide():
    w=1406;x=25;y=148;meta=json.loads((WORK/'engine_over_sun-projection.json').read_text())
    sun=np.array(meta['marks']['sun'])*w/1920+[x,y];r=.6957*16*w/meta['span']
    corona(*sun,r)
    a,px=photo('engine_over_sun',x,y,w)
    badge('A',(244,367),(382,431));badge('B',(1283,655),(1155,671));badge('C',(918,842),(sun[0]+r*.83,sun[1]+r*.08))
    ruler(65,887,.1*149.5978707*px,'0.1 AU  /  cap plane of image')
def joint():
    marks,px=photo('edge_joint_exploded',178,178,1280)
    for letter,key,offs in [('A','detail/bell',(174,37)),('B','detail/hook-1',(-93,-45)),('C','detail/bush',(141,24))]:
        end=marks[key];badge(letter,(end[0]+offs[0],end[1]+offs[1]),end)
    text(80,243,'ACROSS THE SLOT','mono',17,gold)
    d.line((80,275,372,275),fill=line)
    # Plan locator for the aligned terminals in edge_link.step.
    for x in (85,279):
        d.rectangle((x,325,x+86,452),fill='#52616a',outline=muted)
        for j in range(1,6):d.line((x,325+j*20,x+86,325+j*20),fill='#859499')
    d.line((171,388,279,388),fill=gold,width=3)
    for x in (171,279):d.ellipse((x-5,383,x+5,393),fill=gold)
    text(220,475,'100 m slot','mono',17,muted,'mt')
    paragraph(80,527,'During service a temporary line joins two facing capture heads. The enlarged view opens one terminal.',290,23)
    ruler(64,890,.05*px,'50 mm  /  terminal')
def carriage():
    x,y,w=60,199,1328
    block(x-1,y-1,w+2,int(w*9/16)+1);marks,px=photo('carriage',x,y,w)
    # The microscope crop intentionally clips both rails and the ten-metre pickup.
    for a,key,ofs in [('A','detail/carriage/drum0',(120,108)),('B','detail/carriage/wheel11',(110,-126)),('C','detail/web20',(-160,-94))]:
        end=marks[key];badge(a,(end[0]+ofs[0],end[1]+ofs[1]),end)
    block(78,841,237,64);ruler(92,861,.20*px,'200 mm  /  rail station')
def bay():
    # A separate field and scale caption for each change in magnification.
    panels=[(64,205,598,'tile','A','1 km mirror · eight vane banks'),(696,205,635,'cell','B','10 m tear-stop cell · true fold relief'),
            (64,629,425,'drive','','Geared vane drive'),(522,629,425,'carriage','','Rail truss · central crop'),(980,629,425,'sensor','C','Edge pointing sensor')]
    for x,y,w,k,letter,title in panels:
        h=round(w*9/16);block(x,y,w,h)
        photo(k,x+1,y+1,w-2)
        text(x,y+h+9,title,'sans',21,muted)
        if letter:badge(letter,(x+24,y+24))
    ruler(82,502,598*200/1580,'200 m')
    # Thin true-scale section plus numerical rise, separate from the optical photograph.
    # A section through the centre makes the shallow slope legible in print.
    text(761,227,'Ridge profile','sans',19,muted)
    d.line((883,253,984,229,1085,253),fill=gold,width=2)
    text(1098,232,'87 mm · height ×14','mono',15,gold)
    text(67,601,'LOCAL HARDWARE','mono',16,gold)
def push():
    photo('engine_over_sun',76,217,650)
    text(77,191,'SOLAR NORTH  /  75° RIM','mono',18,gold)
    text(765,191,'ONE RIM FACET  /  RAY PATH','mono',18,gold)
    block(750,228,644,363)
    # Project the two reference vectors along their common radial direction.
    ray=record('photon_flow')['rays'][0];inc=ray['incident'];out=ray['reflected']
    # Exaggerate the out-of-plane miss so both paths can be read on paper.
    origin=np.array([847.,453.]);v=np.array([inc[0],-inc[2]]);mirror=origin+v*464
    outgoing=np.array([out[0],-out[2]+out[1]*6.5])
    arrow(origin+v*25,mirror,gold,5);arrow(mirror+[-2,4],mirror+outgoing*430,cool,5)
    d.ellipse((826,434,865,473),fill='#ffd092');d.line((*tuple(mirror+[-4,-26]),*tuple(mirror+[4,26])),fill=ink,width=7)
    text(939,361,'Sunlight in','sans',24,gold);text(997,519,'Reflected past the Sun','sans',23,cool)
    badge('A',(1358,277),mirror);text(774,554,'Cross-track separation enlarged','mono',15,muted)
    # System and tile force arrows are deliberately in separate frames.
    arrow((652,530),(652,319),green,6);text(672,334,'N','mono',23,green);badge('B',(691,449),(652,469))
    d.line((65,619,1392,619),fill=line)
    text(70,648,'A TILE THAT HOVERS','mono',17,gold);text(70,688,'At the rim, light can balance gravity.','serif',36)
    f=record('photon_flow')['cases']['fresh']['ring_gravity_force_N'][0]
    d.line((548,754,681,754),fill=ink,width=5)
    arrow((587,745),(587,653),gold);arrow((646,762),(646,854),cool)
    text(706,669,f'{f:.2f} N outward  /  light pressure','sans',27,gold)
    text(706,794,f'{f:.2f} N inward  /  solar gravity','sans',27,cool);badge('C',(512,798),(566,754))
    text(70,744,'Gravity between the cap and the Sun','sans',23,muted);text(70,775,'transmits the push to the star.','sans',23,muted)
    text(70,872,'Equal arrow lengths denote equal forces on the reference tile.','mono',16,muted)
    ruler(1122,873,92,'17.48 N')
def mission():
    tr=record('mission_trace')['series']
    X=lambda t:156+t/50*1165;Y=lambda y:823-y/5*540
    for v in range(6):
        y=Y(v);d.line((154,y,1342,y),fill=line,width=1);text(130,y,str(v),'mono',19,muted,'rm')
    for v in range(0,51,10):text(X(v),844,str(v),'mono',18,muted,'mt')
    text(84,220,'DISPLACEMENT  /  LIGHT-YEARS','mono',18,gold);text(1007,898,'ELAPSED TIME  /  Myr','mono',17,muted)
    for key,col in [('aged_brake',cool),('fresh_brake',gold)]:
        s=tr[key];d.line([(X(t),Y(y)) for t,y,v in s['samples']],fill=col,width=5)
    text(957,245,'Fresh','sans',23,gold);text(1058,245,'Aged','sans',23,cool)
    for letter,t,p,off in [('A',10,10**2*2.185/(tr['fresh_brake']['reversal_Myr']**2),(-48,-65)),('B',tr['fresh_brake']['reversal_Myr'],2.185,(-69,-92)),('C',46.605324,4.37,(-43,-68))]:
        end=(X(t),Y(p));badge(letter,(end[0]+off[0],end[1]+off[1]),end)
def shade():
    rec=record('optical_cases')
    text(74,207,'INCIDENT ENERGY AT EARTH  /  EQUATOR, 1 AU','mono',18,gold)
    text(75,253,'What arrives after the mirrors warm up?','serif',49)
    for i,(age,col) in enumerate([('fresh',gold),('aged',cool)]):
        r=rec[age]['earth_equatorial'];y=363+i*146
        text(79,y-12,age.capitalize(),'serif',37,col)
        for j,(name,value) in enumerate([('Disk blocked',r['direct_over_bare']*r['block_direct_fraction']),('Cap infrared',r['cap_ir_over_bare'])]):
            yy=y+22+j*52;text(231,yy,name,'sans',23)
            d.rectangle((404,yy,404+value*34000,yy+24),fill=col if j==0 else '#bb8a78')
            text(423+value*34000,yy+3,f'{value*100:.3f}%','mono',18,muted)
    for a,pt in [('A',(182,392)),('B',(182,447)),('C',(182,541))]:badge(a,pt)
    ruler(406,650,340,'1% of bare sunlight')
    d.line((75,714,1385,714),fill=line)
    text(80,748,'SURFACE SAMPLES','mono',16,gold)
    paragraph(80,788,'Illustrative finishes under the same light. Visible colour alone cannot tell us how well a coating emits infrared.',295,20)
    sample=Image.open(WORK/'finishes.png').convert('RGBA')
    sample=sample.crop((0,312,1920,770)).resize((980,230),Image.Resampling.LANCZOS)
    plate.paste(sample,(409,695),sample)
    for x,label in [(530,'Mirror film'),(711,'Gold MLI'),(897,'White rear'),(1071,'Black rear'),(1264,'Copper lead')]:
        text(x,899,label,'mono',15,muted,'mt')
spec={
'engine_over_sun':('The mirror cap','SOLAR NORTH  /  CASE S v5','Above the north pole',
 [('Slotted rings','64 bands follow a sphere centred on the Sun. Each silver field stands for many independent mirrors.'),('Local truss','The raised chords show radial and circumferential frame directions. Slot widths and frame relief are enlarged.'),('The Sun','An oblique view from below the rim. The photosphere is drawn 16× wider so its limb is visible.')],
 '0.688 AU','Distance from the centre of the Sun','Mirrors that meet the weight allowance could hover over the solar pole. The dark slots let light escape between them.',wide),
'bay_closeup':('A fold a hand’s breadth high','OPTICAL SURFACE  /  LOCAL SCALES','From tile to sensor',
 [('Steering leaves','Four leaves surround the fixed field. Each splits into two banks that turn on their own shafts.'),('Opposed facets','Each 10 m cell slopes up by 1° and down by 1°. The ridge sends the two reflections past opposite sides of the Sun.'),('Pointing sensor','Four photodiodes beside a survey reflector measure direction. The routed lead returns the reading to the station.')],
 '87.275 mm','Rise at the ridge of a ten-metre cell','The shallow crease does the optical work. The drive, rail truss and pointing sensor appear below at separate magnifications.',bay),
'edge_joint_exploded':('Inside the capture head','SERVICE JOINT  /  EXPLODED','One temporary link',
 [('Guide bell','The fixed bell receives the smaller alignment cone. Its flared mouth centres the approaching terminal.'),('Pivoting jaws','The outer jaws rotate on pins between paired cheeks. They hold the shoulder once it reaches its seat.'),('Compliant sleeve','The amber bushing lets the tether spindle flex at its seat. The line can pull across the open slot.')],
 '100 m','Open slot between neighbouring tiles','The cable is temporary. The flange stays on the rail station while the cone and cable terminal withdraw together.',joint),
'carriage':('The carriage on its rails','REPAIR STATION  /  OPEN','External support required',
 [('Recovery drums','Two spools handle fresh and recovered material. The pickup manifold crosses the rails and continues outside this crop.'),('Rail contact','Four main rollers seat against the rails. The smaller keeper rollers catch reverse motion after 0.4 mm.'),('Truss reaction','Pierced gussets carry load through the tapered truss to the perimeter tube. The tool bypasses the delicate film.')],
 '−3,159 kg','Four-tile service margin · OPEN','At 2,077 kg dry the tile already exceeds its 1,329.6 kg aged ceiling. Four tiles together still fall short with the loaded carriage and its lines.',carriage),
'how_it_pushes':('How light moves the Sun','PHOTON MOMENTUM  /  TWO CASES','Follow the momentum',
 [('Light escapes','The two tilted mirror faces send reflected light past opposite sides of the Sun. Its net axial momentum points south.'),('The system recoils','The Sun and cap gain momentum north. The force ledger also counts infrared leaving the warm film.'),('Hover balance','In the mass-budget model, gravity and light pressure balance at each tile. The as-drawn tile is too heavy to hover.')],
 '4.48 × 10¹⁷ N','Fresh northward force · 75° reference cap','A separate 34.25° travel cap takes about 47 Myr to cover 4.37 ly, with an ideal reversal at halfway.',push),
'mission_trace':('The time to cross 4.37 light-years','MISSION  /  IDEAL BRAKING','A smaller travel cap',
 [('Accelerate','The 34.25° cap starts at rest relative to an unforced Sun. The distance gained grows with the square of elapsed time.'),('Turn at halfway','At 2.185 light-years the model reverses thrust instantly. The fresh case peaks at about 56 m/s.'),('Come to rest','Fresh mirrors take 46.61 Myr. Aged mirrors take 47.21 Myr. Both end at zero relative speed.')],
 '46.61 Myr','Fresh travel case · ideal reversal','This is a displacement relative to the unforced Sun. A real encounter also depends on where the destination star moves.',mission),
'earth_shade':('The light that reaches Earth','EARTH LIGHT  /  IR AND DIRECT DISK','Balancing incident power',
 [('Direct disk','A separate shade blocks a small fraction of the direct solar disk as seen from Earth.'),('Warm mirrors','The cap adds extended infrared emission. The shade command acts only on the direct disk.'),('Aged film','Across the sampled latitudes and distances, the aged command ranges from 1.109% to 3.450%.')],
 '0.854–3.450%','Direct disk attenuation across both sampled cases','Restoring the amount of incident power still leaves the spectrum changed. The climate response remains open.',shade)}
def compose(key):
    global plate,d
    title,cat,sub,notes,metric,quantity,caption,illustrate=spec[key]
    y,x=np.ogrid[:1080,:1920];pool=np.exp(-((x-690)/850)**2-((y-521)/540)**2)
    plate=Image.fromarray(np.stack([7+14*pool,13+17*pool,20+19*pool],axis=2).astype('uint8'));d=ImageDraw.Draw(plate)
    illustrate()
    text(56,33,'JASON KING   /   STELLAR ENGINE','mono',17,gold)
    text(1863,33,cat,'mono',17,muted,'rt');d.line((56,67,1864,67),fill=line)
    text(52,82,title,'serif',74)
    d.line((1448,189,1448,889),fill=line);text(1490,195,sub,'serif',32)
    for i,(heading,desc) in enumerate(notes):
        y=280+i*182;text(1490,y+4,chr(65+i),'mono',19,gold);text(1528,y,heading,'serif',32)
        paragraph(1528,y+43,desc,323,23)
    d.line((56,944,1864,944),fill=line)
    if key=='how_it_pushes':
        text(57,970,'4.48 × 10','serif',49)
        x=57+font('serif',49).getlength('4.48 × 10')
        text(x+1,967,'17','serif',27);text(x+29,970,' N','serif',49)
    else:text(57,970,metric,'serif',49)
    text(57,1033,quantity,'sans',20,gold);paragraph(578,976,caption,1240,27,ink)
    tmp=RENDERS/(key+'.partial.png');plate.save(tmp);tmp.replace(RENDERS/(key+'.png'))
if __name__=='__main__':
    for key in sys.argv[1:] or spec:compose(key)
