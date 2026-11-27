"""Publish the v4 overview from reviewed 1920 x 1080 plates. Individual views have separate scales."""
import hashlib
import json
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, PngImagePlugin

ROOT=Path(__file__).resolve().parent
D=ROOT.parents[1]
RENDERS=ROOT/'renders'
MOON=ROOT/'moon'
FONTS=Path('/usr/share/fonts/truetype/sand-box/google')
NAVY='#0a1824';CARD='#10212f';LINE='#334a59';INK='#ecf3f5';MINT='#8ddccf';GRAY='#afc1cd';GOLD='#efba7b'
@lru_cache(None)
def font(size,kind):
    key={'body':'Barlow/Barlow-Regular','bold':'Barlow/Barlow-SemiBold','mono':'IBM Plex Mono/IBMPlexMono-Regular'}[kind]
    return ImageFont.truetype(str(FONTS/(key+'.ttf')),size)

def subject(source,shapes):
    """Select geometry in half-size drawing coordinates, retaining the original plate pixels."""
    art=source.convert('RGBA')
    mask=Image.new('L',art.size)
    pen=ImageDraw.Draw(mask)
    for kind,points in shapes:
        coords=[tuple(v*2 for v in p) for p in points]
        if kind=='ellipse':pen.ellipse(coords,fill=255)
        else:pen.polygon(coords,fill=255)
    art.putalpha(mask)
    return art.crop(mask.getbbox())

def fitted(sheet,art,box):
    x,y,w,h=box
    art.thumbnail((w,h),Image.Resampling.LANCZOS)
    sheet.paste(art,(x+(w-art.width)//2,y+(h-art.height)//2),art if art.mode=='RGBA' else None)

def main():
    files={k:RENDERS/(k+'.png') for k in ('system_view','cap_sector','panel_hero','antenna_hero','shade_flyer','station_future')}
    files['site']=MOON/'renders/site.png'
    plates={}
    for k,path in files.items():
        with Image.open(path) as im:
            assert im.size==(1920,1080)
            plates[k]=im.convert('RGB')
    case=json.loads((D/'calcs/out/03_cases.json').read_text())['cases']['S']
    shade=json.loads((D/'calcs/out/01_mirrors.json').read_text())['earth_sunshade']
    lunar=json.loads((MOON/'exports/moon_bom.json').read_text())['results']['accounting']
    sheet=Image.new('RGB',(1920,1080),NAVY);p=ImageDraw.Draw(sheet)
    def txt(x,y,t,size,col=INK,kind='body',anchor='lt'):
        p.text((x,y),t,fill=col,font=font(size,kind),anchor=anchor)
    txt(48,26,'JASON KING    /    STELLAR ENGINE & DYSON SWARM',18,MINT,'mono')
    txt(48,60,'Case S and its engineering context',59,INK,'bold')
    txt(1870,40,'DESIGN REVIEW   /   27 NOV 2026',20,MINT,'mono','rt')
    txt(1870,84,'UNVERIFIED concept CAD - v4',22,GRAY,'bold','rt')
    p.line((48,145,1872,145),fill=LINE,width=1)
    records=[
        ('North polar cap','PROPULSION',
         f"{case['radius']['value']:.3f} AU   •   {case['thrust']['value']/1e17:.3f} × 10¹⁷ N",
         'Independent statites cover 64 rings around ecliptic north.'),
        ('Statite panel','OPTICAL APERTURE',
         f"1 km side   •   {case['fill']*100:.2f}% slot fill",
         '100 m edge gaps leave room between neighboring panels.'),
        ('Earth L1 shade flyer','EARTH ILLUMINATION',
         f"600 mm disk   •   {shade['blocking_fraction']*100:.2f}% blocking required",
         'The required disk attenuation assumes the cap IR reaches Earth.'),
        ('Lunar industrial district','SURFACE INDUSTRY',
         f"{lunar['district_plus_pilot_kg']/1000:,.3f} t assigned   •   10 campuses",
         'One ridge pilot remains in the district hardware account.'),
        ('Alfvén dipole test article','RESEARCH',
         '20 km between electrode centres   •   192 heads',
         'A powered plasma-contact experiment with zero mission thrust.'),
        ('Electric research station','RESEARCH',
         '10 active opposed pairs   •   2 spare returns',
         'One local group from the proposed formation. Zero mission thrust.')]
    items=[]
    for i,(title,cat,num,cap) in enumerate(records):
        x=48+(i%3)*613;y=172+(i//3)*410
        items.append((x,y))
        p.rectangle((x,y,x+595,y+387),fill=CARD,outline=LINE)
        txt(x+18,y+15,cat,16,GOLD if cat=='RESEARCH' else MINT,'mono')
        txt(x+17,y+42,title,33,INK,'bold')
        p.line((x+17,y+301,x+578,y+301),fill=LINE)
        txt(x+17,y+317,num,25,INK,'bold')
        txt(x+17,y+356,cap,18,GRAY)
    # Keep the orbital context: a color-keyed matte also cuts out dark rim cells.
    sc=plates['system_view'].crop((54,272,1270,785))
    fitted(sheet,sc,(items[0][0]+12,items[0][1]+84,572,211))
    panel=subject(plates['panel_hero'],[('poly',[(98,348),(202,124),(570,190),(463,413)])])
    x,y=items[1]
    fitted(sheet,panel,(x+4,y+80,385,213))
    # Adjacent 3 x 3 physical slots from the corrected C–02 plate.
    slots=plates['cap_sector'].crop((450,296,768,614))
    fitted(sheet,slots,(x+410,y+93,155,155))
    txt(x+487,y+265,'1.1 km pitch',16,GRAY,'mono','mt')
    flyer=subject(plates['shade_flyer'],[
        ('ellipse',[(109,165),(405,415)]),('poly',[(150,144),(169,138),(197,183),(180,191)]),
        ('poly',[(399,284),(455,284),(455,300),(399,301)]),
        ('poly',[(173,388),(193,398),(168,439),(148,431)])])
    x,y=items[2];fitted(sheet,flyer,(x+15,y+82,564,213))
    x,y=items[3]
    # Isolate the campus oblique view from its independently scaled plan insets.
    model=plates['site'].crop((40,222,1214,905))
    fitted(sheet,model,(x+15,y+81,564,214))
    antenna=subject(plates['antenna_hero'],[
        ('ellipse',[(59,288),(216,389)]),('ellipse',[(513,138),(672,239)]),
        ('poly',[(135,334),(593,184),(594,191),(137,342)])])
    x,y=items[4];fitted(sheet,antenna,(x+19,y+87,555,204))
    station=subject(plates['station_future'],[('poly',[(136,252),(151,210),(173,188),(193,186),(219,197),
        (256,210),(265,201),(223,177),(287,150),(311,166),(345,157),(364,158),(448,136),
        (458,149),(449,155),(470,153),(481,167),(455,180),(450,192),(489,185),(502,199),
        (461,216),(468,227),(501,220),(512,235),(466,251),(471,259),(503,252),(510,266),
        (493,277),(503,287),(489,298),(445,309),(435,324),(401,336),(439,355),(378,382),
        (338,363),(307,364),(293,406),(268,435),(232,438),(202,422),(174,392),(150,343),(134,301)])])
    x,y=items[5];fitted(sheet,station,(x+15,y+82,564,213))
    p.line((48,992,1872,992),fill=LINE)
    txt(48,1017,'Case S credits photon recoil from the cap. The shade sets a bolometric target at Earth.',22,INK,'bold')
    txt(1871,1020,'Independent scales   •   Enlargements documented on the source plates',19,GRAY,'body','rt')
    meta=PngImagePlugin.PngInfo()
    meta.add_text('Source plate SHA256',json.dumps({str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files.values()},sort_keys=True))
    sheet.save(RENDERS/'overview_sheet.png',pnginfo=meta,optimize=True)

if __name__=='__main__':main()
