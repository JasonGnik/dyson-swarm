"""Set the five Cycles positives in the mirror exhibit's museum plate layout."""
from pathlib import Path
import sys
import random
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

BASE=Path(__file__).resolve().parents[1]
# Import with an explicit path since this plate setter shares the original name.
import importlib.util
spec=importlib.util.spec_from_file_location('mirror_type',BASE.parent/'exhibit/render/letterpress.py')
typeface=importlib.util.module_from_spec(spec)
spec.loader.exec_module(typeface)
text,paragraph=typeface.text,typeface.paragraph
gold,ink,muted,line=typeface.gold,typeface.ink,typeface.muted,typeface.line
work=BASE/'.work'
plates={
'outflow_engine':('Lifting gas from the Sun','Solar outflow','900 km/s','GAS SPEED AT INFINITY',[
('Light converges','Swarm relays direct infrared light onto a polar patch. Cyan paths show the beam geometry.'),
('Gas escapes','At peak dispatch, 2.62 × 10¹⁴ kg of material escapes each second within an 8° axial envelope.'),
('The Sun recoils','Forward thrust lasts half the trip. The opposite pole takes over through a 40-year handover.')],
'The gas carries momentum out of the Solar System. The Sun travels in the opposite direction.'),
'station_or_receiver':('The polar relay','Optical hardware','475.74 kg','DRAWN DRY MASS  /  ONE HEAD',[
('Optical sectors','Replaceable figured sectors form a four-metre aperture. The opening at the centre clears the load collar.'),
('Pointing assembly','Radial spars and a perimeter hoop carry the optic. The bearing and torque winding steer the head.'),
('Fleet duty','The heads relay propulsion light to the active pole. The design provides heads for both thrust directions.')],
'One relay redirects a share of the light. The gas originates at the Sun itself.'),
'planet_control':('A receiver at Jupiter','Orbital control','796.65 kg','DRAWN DRY MASS  /  ONE RECEIVER',[
('Optical trim','Light pushes receivers carried by orbiting masses. Their gravity transfers the correction to the planet.'),
('Giant-planet drive','Separate atmospheric thrusters supply Jupiter’s main force. The optical receivers correct the orbit.'),
('Changing gravity','The controller follows an unforced reference orbit as the Sun and giant planets lose mass.')],
'The six-metre receiver is shown from behind. The planetary backdrop uses a separate scale.'),
'comet_shepherd':('The comet shepherd','Small-body control','17,763 kg','DRAWN DRY MASS  /  ONE HEAD',[
('At the nucleus','An anchor couples the head to a surveyed comet. A feed system meters local ice into the drive.'),
('Sustained trim','The bell expels gas. Heat transport lines carry waste heat into the surrounding radiator blades.'),
('Survey coverage','The cloud model budgets three service stations per body. The number of undiscovered nuclei remains open.')],
'Fifty billion nuclei enter the protection budget. The head and example nucleus are shown at independent scales.'),
}

def base():
    y,x=np.ogrid[:1080,:1920];pool=np.exp(-((x-680)/780)**2-((y-530)/450)**2)
    im=Image.fromarray(np.stack([7+12*pool,14+18*pool,22+23*pool],axis=2).astype('uint8'))
    typeface.plate=im;typeface.d=ImageDraw.Draw(im)
    return im,typeface.d

def positive(im,key,box,stars=False):
    x,y,w,h=box
    photo=Image.open(work/(key+'.png')).convert('RGBA')
    if key=='ladder':photo=photo.crop((0,188,1920,820))
    photo=photo.resize((w,h),Image.Resampling.LANCZOS)
    if stars:
        rng=random.Random(593)
        for _ in range(420):
            px=x+rng.randrange(w);py=y+rng.randrange(h);c=rng.randrange(36,102)
            typeface.d.point((px,py),fill=(c,c+7,c+17))
    if key in ['outflow_engine','ladder']:
        # Photographic halation of the luminous photosphere and line emission.
        halo=Image.new('RGB',(w,h));halo.paste(photo,(0,0),photo)
        blur=halo.filter(ImageFilter.GaussianBlur(w*.013))
        region=im.crop((x,y,x+w,y+h))
        from PIL import ImageChops
        im.paste(ImageChops.add(region,Image.blend(Image.new('RGB',(w,h)),blur,.62)),(x,y))
    im.paste(photo,(x,y),photo)

def heading(im,d,title,tag):
    text(56,33,'JASON KING   /   STELLAR ENGINE','mono',17,gold)
    text(1864,33,tag,'mono',17,muted,'rt')
    d.line((56,67,1864,67),fill=line)
    text(53,82,title,'serif',74)

def plate(key):
    title,sub,metric,quantity,notes,caption=plates[key]
    im,d=base();heading(im,d,title,'RUN D    /    FUTURE-TECH')
    positive(im,key,(32,159,1384,778),True)
    d.line((1448,189,1448,889),fill=line);text(1490,198,sub,'serif',42)
    for i,(topic,body) in enumerate(notes):
        y=293+i*190;d.line((1490,y,1859,y),fill=line)
        text(1490,y+15,topic,'serif',33,gold);paragraph(1490,y+60,body,367,24)
    d.line((56,944,1864,944),fill=line);text(57,964,metric,'serif',55)
    text(57,1034,quantity,'mono',17,gold);paragraph(575,979,caption,1235,30,ink)
    return im

def ladder():
    im,d=base();heading(im,d,'The stellar engine ladder','4.37 LIGHT-YEARS    /    FUTURE-TECH')
    positive(im,'ladder',(190,148,1540,507),True)
    # Separate rung captions anchor the two Cycles vignettes.
    for x,number,name,clock,body in [
        (85,'01','Mirror cap','46.64 Myr','Fresh v5 travel cap with ideal braking. Sunlight holds the mirrors in place and gives the system a steady push.'),
        (1020,'02','Laser solar outflow','1.190 Myr','900 km/s exhaust, active planet control and comet shepherds. The solar-axis journey ends at rest.')]:
        text(x,661,'RUNG '+number,'mono',20,gold);text(x,694,name,'serif',52)
        text(x,762,clock,'serif',49,typeface.cool);paragraph(x,831,body,770,26)
    d.line((958,668,958,914),fill=line)
    d.line((57,944,1863,944),fill=line)
    text(57,972,'Optional branch','serif',39,gold)
    paragraph(360,972,'Caplan fusion adds a separate fuel-processing station. Run D selects direct laser outflow. Both ladder clocks are conditional engineering estimates.',1450,26)
    return im

for key in sys.argv[1:] or [*plates,'ladder']:
    im=ladder() if key=='ladder' else plate(key)
    dest=BASE/'renders'/(key+'.png')
    tmp=dest.with_suffix('.partial.png');im.save(tmp);tmp.replace(dest)
