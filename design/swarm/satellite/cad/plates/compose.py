"""Compose engineering sheets from transparent exposures and their native camera projections."""
from pathlib import Path
from functools import lru_cache
import hashlib,json,math,textwrap
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import yaml

OUT=Path(__file__).resolve().parent;CAD=OUT.parent;TMP=Path('/tmp/dyson_satart')
W,H=1920,1080
BG=(12,22,31); PANEL=(19,33,44); RULE=(59,83,95); TEXT=(229,236,237); MUTED=(156,177,185); GOLD=(248,187,105); TEAL=(127,207,201)
FONT=Path('/usr/share/fonts/truetype/dejavu')
@lru_cache(None)
def font(size,kind=''):
    file={'':'DejaVuSans.ttf','bold':'DejaVuSans-Bold.ttf','mono':'DejaVuSansMono.ttf'}[kind]
    return ImageFont.truetype(str(FONT/file),size)
def txt(d,p,s,size=24,color=TEXT,kind='',anchor=None):
    d.text(p,s,font=font(size,kind),fill=color,anchor=anchor)
def line(d,p,color=RULE,w=1):d.line(p,fill=color,width=w)
def paper(title,k,subtitle):
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    txt(d,(55,31),'HELIOSPHERIC POWER SYSTEMS    /    COLLECTOR SPACECRAFT',18,TEAL,'mono')
    txt(d,(55,61),title,45,TEXT,'bold')
    txt(d,(56,126),subtitle,20,MUTED)
    txt(d,(1864,40),f'SAT   /   {k:02d}',22,GOLD,'mono','ra')
    txt(d,(1864,80),'ENGINEERING STUDY',17,MUTED,'mono','ra')
    line(d,[(55,168),(1865,168)],RULE,2);line(d,[(55,1009),(1865,1009)],RULE,2)
    txt(d,(55,1030),'J. KING   /   DYSON SWARM',17,TEAL,'mono')
    txt(d,(1865,1030),'0.65 AU    •    CAP OFF    •    27 NOV 2026',17,MUTED,'mono','ra')
    return im,d
def panel(im,box):
    d=ImageDraw.Draw(im);d.rounded_rectangle(box,radius=8,fill=PANEL,outline=RULE,width=1)
def expose(im,name,box):
    raw=Image.open(TMP/(name+'.png')).convert('RGBA');x0,y0,x1,y1=box
    ratio=min((x1-x0)/raw.width,(y1-y0)/raw.height)
    dim=(round(raw.width*ratio),round(raw.height*ratio));dx=(x0+x1-dim[0])/2;dy=(y0+y1-dim[1])/2
    im.paste(raw.resize(dim,Image.Resampling.LANCZOS),(round(dx),round(dy)),raw.resize(dim,Image.Resampling.LANCZOS).getchannel('A'))
    anchors=np.asarray(json.loads((TMP/(name+'-proj.json')).read_text()))
    def project(point):
        pos=(anchors[0]+np.asarray(point)@(anchors[1:]-anchors[0]))*ratio
        return tuple(pos+np.array((dx,dy)))
    return project
def boxview(im,name,box,title,caption):
    panel(im,box);x,y,r,b=box;d=ImageDraw.Draw(im)
    txt(d,(x+22,y+14),title,22,TEXT,'bold')
    txt(d,(x+22,b-31),caption,17,MUTED)
    return expose(im,name,(x+12,y+51,r-12,b-42))
def note(d,x,y,title,body,width=52):
    txt(d,(x,y),title,23,TEXT,'bold')
    for i,s in enumerate(textwrap.wrap(body,width)):txt(d,(x,y+36+i*27),s,20,MUTED)
def dot(d,point,index,loc):
    x,y=point; xx,yy=loc
    line(d,[(x,y),(xx,yy)],TEAL,2)
    d.ellipse((x-3,y-3,x+3,y+3),fill=TEAL)
    d.ellipse((xx-15,yy-15,xx+15,yy+15),fill=BG,outline=TEAL,width=2)
    txt(d,(xx,yy),str(index),17,TEXT,'bold','mm')
def finish(im,name):im.save(OUT/(name+'.png'),optimize=True)
def dim(d,p1,p2,offset,txtval):
    p1,p2=np.array(p1),np.array(p2);delta=p2-p1;unit=delta/np.linalg.norm(delta);normal=np.array((-unit[1],unit[0]))
    a=p1+normal*offset;b=p2+normal*offset
    for p,q in ((p1,a),(p2,b)):line(d,[tuple(p),tuple(q+normal*np.sign(offset)*5)],MUTED)
    line(d,[tuple(a),tuple(b)],TEAL,2)
    for point,sign in ((a,1),(b,-1)):
        d.polygon([tuple(point),tuple(point+unit*sign*12+normal*3),tuple(point+unit*sign*12-normal*3)],fill=TEAL)
    center=(a+b)/2
    size=d.textbbox((0,0),txtval,font=font(17,'mono'))
    d.rectangle((center[0]-(size[2]+14)/2,center[1]-12,center[0]+(size[2]+14)/2,center[1]+12),fill=BG)
    txt(d,tuple(center),txtval,17,TEXT,'mono','mm')

def hardware(m):
    im,d=paper('Four-wing solar compute spacecraft',1,'Deployed configuration at the 32° solar-array operating angle')
    hero=expose(im,'deployed',(32,183,1390,872))
    boxview(im,'root_detail',(1390,182,1865,420),'Wing-root deployment hardware','Root bearing, drums and drive hardware')
    boxview(im,'vane',(1390,430,1865,661),'Vane trim drive','Slew ring and geared elevation axis')
    boxview(im,'cassette',(1390,671,1865,904),'Cell blanket','Individual cover slips on 62.5 mm pitch')
    for i,p,delta in [(1,(15,-4.8,.06),(23,-50)),(2,(0,9.2,.2),(-63,-45)),(3,(29.5,9.8,0),(42,-36)),(4,(0,0,5.0),(-52,-42))]:
        pt=hero(p);dot(d,pt,i,(pt[0]+delta[0],pt[1]+delta[1]))
    for i,l in enumerate(('1   Silicon PV wing','2   Compute radiator','3   Reflective vane','4   Magnesium pod')):
        txt(d,(65+i*344,858),l,21,TEAL)
    line(d,[(65,909),(1850,909)])
    for i,(title,detail) in enumerate([('625 m²','Four photovoltaic wings'),(f'{m["installed_wet_kg"]:,.1f} kg','Installed wet procurement basis'),(f'{m["unique_definitions"]:,}','Distinct solid definitions'),(f'{m["solid_instances"]:,}','Placed solids  /  station reference 626')]):
        x=68+i*460;txt(d,(x,922),title,31,TEXT,'bold');txt(d,(x,966),detail,18,MUTED)
    finish(im,'deployed')
    im,d=paper('Spacecraft assembly breakdown',2,'Wing, radiator, steering vane and propulsion groups separated along their installation axes')
    proj=expose(im,'exploded',(24,174,1400,948))
    for i,p,delta in [(1,(16,-6.6,.95),(55,-48)),(2,(0,17.4,-.5),(-60,-43)),(3,(34.5,12.3,2.3),(25,-39)),(4,(0,0,7.5),(-74,-37)),(5,(0,0,0),(70,66))]:
        q=proj(p);dot(d,q,i,(q[0]+delta[0],q[1]+delta[1]))
    panel(im,(1410,205,1863,939))
    txt(d,(1441,228),'ASSEMBLY GROUPS',19,TEAL,'mono')
    for j,(tit,body) in enumerate([('01   Wing cassette bays','Four 25 × 6.25 m deployable wings carry replaceable cell blankets.'),('02   Computing leaves','Two folding leaves each support 78 square radiating tiles.'),('03   Vane outriggers','Eight 3 × 3 m optical vanes trim the solar-pressure torque.'),('04   Axial pods','Two opposed stations carry a feed cartridge, head and cooling petals.'),('05   Hub and yokes','The central bus carries avionics, wing bearings and power isolation.')]):
        note(d,1441,276+128*j,tit,body,32)
    txt(d,(56,970),'Display offsets separate mating groups. The dimensional drawing uses the deployed datums.',18,MUTED)
    finish(im,'exploded')
    im,d=paper('Magnesium propulsion and heat rejection',3,'Section through the cartridge and discharge head, with the viewing-side structure removed')
    boxview(im,'section',(56,192,1168,865),'Pod centre section','Selected outer petals and spreaders suppressed to expose the core')
    boxview(im,'rack',(1190,192,1865,545),'Installed compute tile mounts','Crossrails and through-spacers on the rear of the leaf')
    boxview(im,'board',(1190,562,1865,865),'Package thermal stack','Grid board, dies and copper lands separated for inspection')
    note(d,65,892,'Propellant feed','A heated duct links the billet face to a sealed bellows at the steerable head. The opposing pod has a second cartridge.',69)
    note(d,1010,892,'Burn inhibited','Pod heat rejection is insufficient for sustained firing. The computing rack uses a separate thermal circuit.',68)
    finish(im,'section')
    im,d=paper('Trim and deployment mechanisms',4,'Component views at their own local scale')
    for name,box,head,cap in [
        ('vane',(55,194,940,569),'Two-axis photon-vane drive','Sector gear, pinion, encoder ring and base fasteners'),
        ('tension',(962,194,1865,569),'Wing tension take-up','Ratchet, slide carriage, flexure and winding drum'),
        ('clevis',(55,590,940,985),'Pinned root clevis','Exploded joint with fork cheeks, tongue and retainer'),
        ('wheel',(962,590,1865,985),'Skew-wheel rotor','Spoked rotor, machined balance rim and stator ring')]:
        boxview(im,name,box,head,cap)
    finish(im,'mechanisms')
    im,d=paper('Optical terminal and spacecraft bus',5,'Local crosslink terminal, parked shutter and exposed avionics installation')
    boxview(im,'optics',(55,194,918,550),'Optical crosslink','Parked shutter, objective, baffles and mount')
    boxview(im,'optical_section',(55,564,918,923),'Optical train section','Longitudinal opening through the barrel and baffle diaphragms')
    boxview(im,'hub',(940,194,1865,923),'Flight bus','Open thermal skins expose the wheel and connected equipment bays')
    txt(d,(56,959),'The 140 mm terminal uses a 104 mm clear pupil in the optical link budget. The parked shutter clears the telescope sightline.',20,MUTED)
    finish(im,'optics')
    im,d=paper('PV cassette and rear-contact string',6,'Real cell spacing, paired ribbons and individual laminate gauges in the CAD')
    boxview(im,'cassette',(55,194,1168,514),'5.00 × 1.25 m replaceable cassette','Five 320-cell strings, shown at the actual 62.5 mm cell pitch')
    boxview(im,'circuit',(55,532,1168,979),'Rear-contact interconnects','Carrier and rear dielectric removed to expose copper ribbons, lands and bypass wiring')
    boxview(im,'layers',(1190,194,1865,730),'Cell stack','Display separation enlarged between constituent layers')
    note(d,1202,751,'Stack from the illuminated face','50 µm cover glass, 60 µm silicon, 20 µm bond pad, 25 µm polyimide carrier and 12 µm rear emitter.',48)
    txt(d,(1202,930),'60 × 60 mm active cell   /   2.5 mm gap',20,TEAL,'mono')
    finish(im,'pv_detail')

def drawings(m,parts,stage):
    indexed={p['name']:p for p in parts}
    im,d=paper('Deployed general arrangement',7,'Dimensioned orthographic views in spacecraft axes. Overall dimensions in metres.')
    plan=expose(im,'plan',(61,202,1300,690))
    txt(d,(67,184),'PLAN  /  +Z',18,TEAL,'mono')
    dim(d,plan((-31.017,-9.8,0)),plan((31.017,-9.8,0)),72,f'{m["extents_mm"][0]/1000:.3f} m')
    dim(d,plan((-26.05,0,0)),plan((26.05,0,0)),-139,'52.100 m  PV')
    # Ballooned component locations in the plan.
    anchors=[((-15,-4.5,0),(-55,-40)),((-16,stage['YC']/1000-3.125*np.cos(np.deg2rad(32)),0),(-20,-51)),((.78,.61,0),(-58,50)),((29.4,9.8,0),(-15,-30)),((0,11.5,0),(-55,-37))]
    for i,(p,shift) in enumerate(anchors,1):
        a=plan(p);dot(d,a,i,(a[0]+shift[0],a[1]+shift[1]))
    line(d,[(63,693),(1274,693)])
    side=expose(im,'side',(67,728,840,946));end=expose(im,'end',(882,743,1278,950))
    txt(d,(68,702),'ELEVATION  /  −Y',17,TEAL,'mono');txt(d,(884,702),'END  /  +X',17,TEAL,'mono')
    dim(d,end((-1,-14,0)),end((-1,14,0)),77,f'{m["extents_mm"][1]/1000:.3f} m')
    q=side((0,0,4.545));dot(d,q,6,(q[0]-49,q[1]-20))
    dim(d,side((0,0,-5.11)),side((0,0,5.11)),78,f'{m["extents_mm"][2]/1000:.3f} m')
    panel(im,(1300,195,1865,953))
    txt(d,(1325,216),'PARTS LIST   /   SELECTED',20,TEAL,'mono')
    labels=['Diced active cells','Wing longitudinal tube segments','Hub yoke and panel frames','Vane reflective foil','Radiating tile faceplate','Magnesium feedstock']
    for i,name in enumerate(labels):
        p=indexed[name];y=275+i*92
        txt(d,(1326,y),f'{i+1:02d}',21,GOLD,'mono');txt(d,(1376,y),name,19,TEXT,'bold')
        txt(d,(1376,y+34),f'{p["count"]:,} installed   •   {p["mass_kg"]:.3f} kg total',17,MUTED)
        line(d,[(1324,y+65),(1841,y+65)])
    txt(d,(1326,854),'DRAWING  SAT–GA–01     REVISION  R1',18,TEAL,'mono')
    txt(d,(1326,899),'Dimensions govern. Separate view scales.',18,MUTED)
    finish(im,'drawing')
    im,d=paper('Wing-root pin and clevis',8,'Visible-edge orthographic projections from the joined CAD solids. Detail dimensions in millimetres.')
    lines=json.loads((TMP/'joint-lines.json').read_text())
    def hlr(name,box):
        x,y,r,b=box;allpoints=np.vstack(lines[name]);low=allpoints.min(axis=0);high=allpoints.max(axis=0)
        s=min((r-x)/(high[0]-low[0]),(b-y)/(high[1]-low[1]))
        mid=(low+high)/2
        for path in lines[name]:
            if len(path)<2:continue
            pts=(np.asarray(path)-mid)*[s,-s]+[(r+x)/2,(b+y)/2];d.line([tuple(p) for p in pts],fill=TEXT,width=2)
    for name,box in [('plan',(87,267,563,574)),('elevation',(670,267,1148,574)),('end',(998,698,1190,878))]:
        hlr(name,box);txt(d,(box[0],box[1]-46),name.upper(),17,TEAL,'mono')
    pr=expose(im,'clevis',(97,613,893,981))
    panel(im,(1241,195,1864,953));txt(d,(1272,225),'FIT AND STOCK',19,TEAL,'mono')
    j=yaml.safe_load((CAD/'params.yaml').read_text())['joint']
    for i,(name,value) in enumerate([('Ground shoulder pin',f'Ø{j["pin_d_mm"]:g}'),('Fork and tongue bores',f'Ø{j["bore_d_mm"]:g}'),('Diametral clearance',f'{j["bore_d_mm"]-j["pin_d_mm"]:.2f}'),('Fork cheeks',f'2 × {j["lug_t_mm"]:g}'),('Centre tongue',f'{j["tongue_t_mm"]:g}'),('Axial clearance / side',f'{j["side_clearance_mm"]:.2f}'),('Mount hole / shank',f'Ø{j["bolt_hole_d_mm"]:g} / Ø{j["bolt_shank_d_mm"]:g}'),('Bolt centre pitch',f'{j["bolt_spacing_mm"]:g}')]):
        y=279+i*54;txt(d,(1272,y),name,21,TEXT);txt(d,(1831,y),value,21,GOLD,'mono','ra')
        line(d,[(1272,y+38),(1832,y+38)])
    note(d,1272,741,'Load path','The tongue bears against a ground steel pin between two titanium cheeks. The bolted flange transfers shear to the yoke shoe.',42)
    txt(d,(1272,899),'DRAWING  SAT–ME–02     REVISION  R1',18,TEAL,'mono');finish(im,'joint_drawing')

def publish():
    m=json.loads((CAD/'mass_properties.json').read_text());parts=json.loads((CAD.parent/'materials/installed_register.json').read_text())['parts']
    stage=json.loads((TMP/'stage.json').read_text())
    m['installed_wet_kg']=json.loads((CAD.parent/'materials/installed_register.json').read_text())['mass_balance_kg']['pair_wet']
    hardware(m);drawings(m,parts,stage)
    im,d=paper('Installed structure and thermal interfaces',9,'Flight bus, transverse leaf rails, tile retention and propulsion heat transport')
    boxview(im,'hub',(55,192,933,567),'Mounted flight electronics','Bus skins removed to expose the service decks, carriers and wheel braces')
    boxview(im,'rack',(951,192,1865,567),'Leaf support frame','One tile lifted to expose the transverse rails and backbone clamps.')
    boxview(im,'collar',(55,582,933,987),'Leaf tile fixing  /  installed detail','Ø28 mm crossrail, keyed collar, spacer and captive M4 through-bolt')
    boxview(im,'pipe',(951,582,1865,987),'Pod heat-pipe attachments','Ti water pipes and clamp headers on the rear face of one petal')
    finish(im,'interfaces')
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    pages=['deployed','exploded','section','mechanisms','optics','pv_detail','drawing','joint_drawing','interfaces']
    record={'step_sha256':stage['step_sha256'],'cad_mass_report_sha256':sha(CAD/'mass_properties.json'),
            'source_sha256':stage['source_hashes'],'width_px':W,'height_px':H,
            'parts_comparison':{'named_component_definitions':m['unique_definitions'],'placed_solids':m['solid_instances'],
                                'placed_components':sum(p['qty'] for p in m['definitions']),'station_v4_solids':626},
            'mass_kg':{'installed_wet':m['installed_wet_kg'],'cad_material_and_supplier':m['mass_kg']},
            'plates':{n+'.png':sha(OUT/(n+'.png')) for n in pages}}
    from release import CAMERAS
    exposures={}
    for camera, model in CAMERAS.items():
        evidence=json.loads((TMP/(camera+'-exposure.json')).read_text())
        if evidence['sha256']!=sha(TMP/(model+'.glb')):
            raise ValueError(f'Exposure does not match current staged geometry: {camera}')
        exposures[camera]=dict(**evidence,image_sha256=sha(TMP/(camera+'.png')))
    record['exposures']=exposures
    (OUT/'manifest.json').write_text(json.dumps(record,indent=2)+'\n')
if __name__=='__main__':publish()
