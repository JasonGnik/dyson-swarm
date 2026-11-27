"""Compose A3, A5, A6 and A7 from the ledger, projected orbits and fresh Cycles passes."""
import json
import math
import numpy as np
from PIL import Image, ImageDraw

from antenna_plates import (plate, finish, txt, line, arrow, dash, tag, note, block,
                            metric, call, rail, meter, View, INK, PALE, MUT, GOLD,
                            AQUA, RED, RULE, DARK)
from v4_anchor import anchor
from v4_params import SHADE, CONST
from antenna_detail import A, H, L, PORT, WORK
from shade_detail import L as SL, N as FCOUNT
from shade_context_detail import (EARTH_FACTOR, FLY_FACTOR, UNIT, SAMPLE,
                                 AXIAL_FACTOR, TRANSVERSE_FACTOR, AXES)
from cad1_shade_checks import equilibrium, random_overlap
from station4_detail import BAL, FD, TH, ENGINE


def feature(d,v,label,pos,part,hint,side='left'):
    call(d,label,pos,anchor(v,part,hint),side)


def research_stamp(d):
    d.rounded_rectangle((430,882,1368,940),radius=5,fill='#3b2627',outline='#b87c62',width=1)
    txt(d,899,913,'FUTURE RESEARCH HARDWARE   /   NOT IN MISSION ASSEMBLY   /   0 N CREDITED',
        18,'#ffd5b6','bmono','mm')


def station_future():
    im,d=plate('Future electric research station',
               'One local intake and its logical channels in the balanced electric formation study',
               'A6  /  07','FUTURE ACTIVE ENGINE')
    v=View(im,'station',42,241,1205)
    v.show()
    tag(d,56,203,f"LOCAL GEOMETRY   /   {ENGINE['radius_AU']:.1f} AU REFERENCE")
    feature(d,v,'INTAKE LINER PETALS',(66,286),'01 Magnetic intake | Plasma-facing',(380,500))
    feature(d,v,'WARM RADIATOR',(470,239),'Warm independent platform | Warm replaceable',(575,350))
    feature(d,v,'P05 PRIMARY CARTRIDGE',(998,271),'Pair P05 | Annular primary',(1050,360),'right')
    feature(d,v,'INLET BYPASS',(67,752),'02 Mixed-ion manifold and bypass | Inlet bypass',(440,550))
    feature(d,v,'HOT RADIATOR',(1142,697),'Hot independent platform | Hot replaceable',(930,637),'right')
    feature(d,v,'SPARE S01 EXIT',(970,811),'Spare S01 | Replaceable electrode exit ring',(580,570),'right')
    v.bar(d,62,912,5000,'5 km  /  local layout')
    research_stamp(d)
    rail(d);x=1470
    tag(d,x,211,'FORMATION FAULT STUDY')
    rows=[('Opposed channels',f"{FD['active_pairs']} active pairs and {FD['spare_returns']} return spares.\nEach spare has a separate feed."),
          ('Paired cutoff',f"{FD['trip_skew_s']*1000:.0f} ms assumed effective shutdown.\nThe trip and feed gate act locally."),
          ('Return reserve',f"{TH['return_margin']*100:.0f}% extra return kinetic power.\nAn isolated battery powers the trip."),
          ('One-hour outage',f"{FD['both_off_intake_off_coast_1h_m']/1000:.0f} km inward drift. Nominal trim\nneeds at least {FD['min_trim_time_after_1h_s']/86400:.0f} days to cancel speed.")]
    for i,(title,body) in enumerate(rows):
        block(d,x,257+139*i,f'{i+1:02d}',title,body)
    line(d,[(x,824),(1863,824)],RULE)
    note(d,x,850,f"Full formation mass  {BAL['sized_mass_kg']:.3e} kg\nOne-hour recapture remains open.",sz=20)
    finish(im,d,'station_future',f"Installed radiator areas   warm {BAL['warm_radiator_area_m2']:.2e} m²   /   hot {BAL['hot_radiator_area_m2']:.2e} m²")


def station_jets():
    im,d=plate('Paired jets and return spares',
               'One active channel, two independent spare feed paths and the local radiator interface',
               'A7  /  07','FUTURE ACTIVE ENGINE')
    tag(d,58,204,'THREE CHANNELS   /   ASSEMBLY ISOLATED')
    v=View(im,'jets',37,259,1088);v.show()
    feature(d,v,'S02 SPARE FEED',(82,267),'Spare S02 | Isolated spare return feed',(596,420))
    feature(d,v,'S01 SPARE FEED',(906,513),'Spare S01 | Isolated spare return feed',(501,565),'right')
    feature(d,v,'FIELD WINDING',(932,392),'Spare S02 | Field winding collar',(810,420),'right')
    feature(d,v,'PRIMARY CARTRIDGE',(1006,739),'Pair P10 | Annular primary MPD',(1010,777),'right')
    feature(d,v,'P10 SAFETY BATTERY',(128,801),'Pair P10 | Isolated safety battery',(560,745))
    rail(d,1374)
    tag(d,1403,207,'WARM RADIATOR PLATFORM')
    u=View(im,'platform',1406,237,427);u.show()
    u.bar(d,1410,493,1500,'1.5 km')
    line(d,[(1405,548),(1864,548)],RULE)
    tag(d,1403,567,'SUPPLY JOINT   /   CROPPED TUBES')
    joint=View(im,'joint',1395,613,468);joint.show()
    feature(d,joint,'BELLOWS',(1406,608),'Bellows convolution envelope 221',(1635,720))
    joint.bar(d,1410,832,5,'5 m')
    note(d,1542,819,'10 m face-to-face span.\nFolds and bolts illustrative.',sz=18)
    v.bar(d,64,909,2500,'2.5 km  /  channel envelopes')
    research_stamp(d)
    finish(im,d,'station_future_jets','Channel envelopes aggregate many MPD heads  /  tube motion and flow capacity unverified')


def shade_cloud():
    im,d=plate('Earth L1 shade cloud',
               'Case S scales a reference screen area. The required cloud dimensions remain open.',
               'A5  /  07','CASE S   /   EARTH PROTECTION')
    v=View(im,'cloud',55,226,1318)
    earth_x=SHADE['reference_earth_distance_m']/UNIT
    c,e=v.xy((0,0,0)),v.xy((earth_x,0,0))
    line(d,[c,e],'#456277',2)
    v.show()
    tag(d,57,202,'SUN–EARTH LINE   /   DISPLACED EQUILIBRIUM REFERENCE')
    centers=np.array([v.xy(p) for p in json.loads((WORK/'cloud_points.json').read_text())])
    idx=np.argmin(np.sum((centers-[390,449])**2,axis=1))
    call(d,'FLYER SAMPLE',(66,311),centers[idx])
    call(d,'EARTH  ×28',(1113,301),(e[0],e[1]-.74*v.ppu*EARTH_FACTOR*SHADE['earth_mean_radius_m']/UNIT),'right')
    arrow(d,(66,617),(194,617),GOLD)
    txt(d,66,633,'sunlight',16,GOLD,'mono')
    for x in (c[0],e[0]):
        line(d,[(x,643),(x,663)],PALE)
    line(d,[(c[0],653),(e[0],653)],PALE,2)
    txt(d,(c[0]+e[0])/2,669,f"{earth_x*UNIT/1e9:.2f} million km between centres",19,INK,'mono','mt')
    line(d,[(57,721),(1392,721)],RULE)
    tag(d,58,745,'REFERENCE CLOUD GEOMETRY')
    note(d,58,789,f"Angel’s 1.8% example spans 100,000 km along the axis.\nDrawing expands depth ×{AXIAL_FACTOR} and transverse size ×{TRANSVERSE_FACTOR}.\n{SAMPLE} icons, diameter ×{FLY_FACTOR/1e6:g} million.",sz=21)
    tag(d,749,745,'OVERLAP SENSITIVITY')
    tau,overlap=random_overlap(SL['area']['value'],AXES)
    note(d,749,789,f"Put all Case S screens in the reference ellipse and\narea per projected area reaches {tau:.2f}. Random placement\nthen loses {100*overlap:.0f}% of the nominal area to overlap.*",sz=21)
    rail(d);x=1470
    tag(d,x,212,'CASE S AREA EXTRAPOLATION')
    for y,value,unit,desc in [
        (252,f"{SL['blocking_fraction']*100:.2f}",'%','of the brightened disk flux to remove'),
        (362,f"{SL['area']['value']/1e13:.3f} × 10¹³",'m²','summed screen area'),
        (472,f"{SL['mass']['value']/1e11:.3f} × 10¹¹",'kg','at the 4.2 g/m² target'),
        (582,f"{FCOUNT/1e14:.3f} × 10¹⁴",'flyers','idealized disk count')]:
        metric(d,x,y,value,unit,desc)
    line(d,[(x,692),(1863,692)],RULE)
    note(d,x,720,f"Direct disk flux  {SL['earth_gain_local_design']:.4f} Suns\nBypassing cap IR  {sum(SL['earth_cap_ir_over_bare'].values()):.4f} Suns\nBolometric target  1.0000 Sun",sz=21)
    static=equilibrium(SL['earth_gain_local_design'])
    note(d,x,843,f"At 1.85 Gm, static balance requires\n{static['reference_R']*100:.2f}% effective reflectivity.*",RED,20)
    finish(im,d,'shade_cloud','* Overlap assumes opaque disks and parallel rays. Force balance uses direct light only.')


def antenna_orbit():
    im,d=plate('Antenna orbit and optical power',
               'A circular research orbit viewed obliquely from the reference equator',
               'A3  /  07','OPTIONAL RESEARCH ARTICLE')
    tag(d,58,203,'ORBITAL GEOMETRY   /   SUN AND RADIUS TO SCALE')
    cx,cy,rs=663,551,47
    ro=A['radius_Rsun']*rs
    inc=math.radians(A['inclination_deg'])
    az=math.radians(38)  # ASSUMPTION: viewing azimuth relative to the line of nodes
    def project(u):
        x=math.cos(az)*math.cos(u)-math.sin(az)*math.cos(inc)*math.sin(u)
        return np.array([cx+ro*x,cy-ro*math.sin(inc)*math.sin(u)])
    def curve(us): return [project(u) for u in us]
    corridor=PORT['axial_corridor_deg']
    spread=300*math.tan(math.radians(corridor))
    for sign in (-1,1):
        d.polygon([(cx,cy),(cx-spread,cy+sign*300),(cx+spread,cy+sign*300)],fill='#483837')
    dash(d,[(135,cy),(1212,cy)],'#46616d',(9,7))
    txt(d,1027,cy+13,'reference equator',16,MUT,'mono')
    dash(d,[(cx,cy-310),(cx,cy+310)],'#7f7772',(5,4))
    back=curve(np.linspace(0,math.pi,200))
    front=curve(np.linspace(math.pi,2*math.pi,200))
    line(d,back,'#548391',3);line(d,front,AQUA,3)
    sun=Image.open(WORK/'sun.png').convert('RGBA')
    size=round(rs*2.06)
    im.alpha_composite(sun.resize((size,size),Image.Resampling.LANCZOS),(cx-size//2,cy-size//2))
    width=math.acos(math.cos(math.radians(A['polar_outer_deg']))/math.sin(inc))
    win=curve(np.linspace(1.5*math.pi-width,1.5*math.pi+width,100))
    line(d,win,GOLD,7)
    # Place a side-entry proposal wholly to the left of the pole corridor in
    # projection, which also guarantees clearance of that cone in 3D.
    target=project(1.5*math.pi-width*.83)
    beam_start=np.array((106,663));arrow(d,beam_start,target,GOLD,2,12)
    seg=(beam_start+target)*.5
    # Short transfer segment indicates local approach only. No transfer solution.
    approach=np.array([project(.27),[999,414],[1070,380],[1180,366]])
    dash(d,approach,PALE,(8,8),2);arrow(d,approach[1],approach[0],PALE)
    d.ellipse((*tuple(target-7),*tuple(target+7)),outline=INK,width=2,fill=DARK)
    call(d,'5° AXIAL KEEP-OUT',(83,269),(cx-10,cy-235))
    call(d,'OFF-AXIS APPROACH',(967,260),approach[2],'right')
    call(d,'RESEARCH ORBIT',(979,642),project(5.93),'right')
    call(d,'POSSIBLE SIDE FEED',(80,747),seg)
    call(d,'SOUTHERN OBSERVING ARC',(894,788),win[-22],'right')
    txt(d,140,854,'Operating arc 8°–30° from the south pole. It overlaps the 5° cone only in projection.',22,PALE)
    meter(d,65,917,2*rs,'2 solar radii')
    rail(d);x=1470
    tag(d,x,210,'POWER INTERFACE')
    metric(d,x,254,f"{PORT['current_ports']['optical']['firm_W']:.0f}",'W','firm optical supply on published route')
    metric(d,x,366,f"{H['optical_W']/1000:.0f}",'kW','incident power requested on a pass')
    metric(d,x,478,f"{H['geometric_duty']*100:.2f}",'%','fraction of time in the southern window')
    metric(d,x,590,f"{H['optical_W']*H['geometric_duty']/1000:.1f}",'kW','orbit-mean request at full window duty')
    line(d,[(x,698),(1862,698)],RULE)
    note(d,x,728,f"{A['radius_Rsun']:.0f} solar radii  ·  inclination {A['inclination_deg']:.0f}°\nArticle mass {H['total_kg']/1e6:.2f} million kg",sz=22)
    note(d,x,839,'The side feed and approach are local\ngeometry proposals. No supplier is assigned.',RED,19)
    finish(im,d,'antenna_orbit','Side feed has no transmitter or validated pointing solution  /  zero mission thrust')


if __name__=='__main__':
    antenna_orbit()
    shade_cloud()
    station_future()
    station_jets()
