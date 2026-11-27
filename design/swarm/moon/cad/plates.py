"""Compose eight 1920px engineering plates around normalized Blender projections."""
import argparse,json,math,random
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from source import BASE,MOON,PHASE,PILOT,IND,TOWERS,WELL,PLATE,GAP,ZPLATE,P,DEPOT
R=MOON.parent/'renders'
REF=PHASE['phase_2']['reference_design']
P3=PHASE['phase_3']['reference_design']
W,H=1920,1080
INK='#172b32'; PAPER='#f4f3ed'; MUTED='#4c6166'; LINE='#c6cdca'; JADE='#156d6a'; ACC='#ed9a62'
stage=(36,156,1396,921)
SW,SH=stage[2]-stage[0],stage[3]-stage[1]
FONTS=Path('/usr/share/fonts/truetype/dejavu')
def font(size,face='sans'):
    family={'sans':'DejaVuSans','bold':'DejaVuSans-Bold','mono':'DejaVuSansMono','serif':'DejaVuSerif'}[face]
    return ImageFont.truetype(str(FONTS/(family+'.ttf')),size)
PANELS={
'base_hero':('Connecting Ridge industrial works','PHASE 2  /  SITE ASSEMBLY','Production courts',
    [('Ore reception','Five haulers feed three sorters and six weighing silos.'),
     ('Direct electrolysis','Two courts hold 224 cartridges in 28 eight-cell groups.'),
     ('Silicon & cell shop','Separated purification and four deposition chambers serve the clean line.'),
     ('Oxygen buffer','Eight vessels share about 396 kg of usable oxygen per campus.'),
     ('Heat rejection','Warm and cold banks serve separate temperature levels.')],
    'Court coordinates and equipment envelopes use the reference plan. Terrain, service routes and enlarged Earth are illustrative. Bar at the works.',
    [f"{REF['surface_installed_hardware_kg']/1000:,.3f} t",'assigned, including the pilot'],20),
'processing_plant_cutaway':('Four regolith processing routes','SECTION  /  MATERIALS','Equipment in section',
    [('Carbothermal hearth','A feed lock and hood contain the charge. The rear skid recovers process gas.'),
     ('FFC salt pot','A porous cathode basket holds concentrate above the salt heel.'),
     ('Aluminum salt pot','Feed bars carry current to the carbon anodes. A separate tap draws the metal.'),
     ('Siemens bell','Released silicon rods lift from cooled electrical feedthroughs.'),
     ('Film chamber','Source heads coat the carrier. The amber tab marks a coupon on hold.')],
    'Equipment envelopes retain scale. Courts are brought together and near shells are removed. Film thickness is exaggerated in the stack diagram.',
    [f"{REF['good_cell_area_m2_yr']:,.0f} m²/yr",'accepted laminate per campus'],1),
'exploded_plant_module':('Melt cartridge & isolated supply','EXPLODED SECTION  /  MRE','Cartridge service stack',
    [('Oxygen hood','A baffled pickup draws gas from above the rectangular well.'),
     ('Electrodes & feedthroughs','Each plate has its own dry lead. Both working faces remain immersed.'),
     ('Refractory well','The liquid cavity sits inside a removable liner carrier.'),
     ('Heater and cold frame','Heaters surround the insulation. The jacket and sample tap stay below.'),
     ('Assembled section','The assembled cell has an 8 mm gap. A rack serves eight cells.')],
    'Cartridge and supply sizes retain scale. The left stack has enlarged vertical gaps and removed near walls. Inset uses one scale in both axes.',
    ['190 kg','per cartridge'],.25),
'mass_driver_hero':('Lunar freight handoff','EXTERNAL MASS DRIVER  /  SURFACE','Factory-side boundary',
    [('Covered truck','Surface vehicles deliver accepted lots to the packing court.'),
     ('Stillage buffer','Three rows of ten containers separate surface stock from tendered cargo.'),
     ('Weigh and inspect','The first bench weighs, inspects and identifies each lot.'),
     ('Pack and release','The second bench releases a serialized lot at the transport boundary.')],
    'The 32 × 18 m receiving yard is to scale. The transport owner leaves the corridor, its alignment and track length unassigned.',
    ['50 t/yr','tendered per campus'],5),
'mass_driver_detail':('Cislunar receiving depot','EXTERNAL MASS DRIVER  /  RECEIPT','Receiving hardware',
    [('Docking truss','The concept collar receives a carrier after rendezvous.'),
     ('Handling arm','One of two berth-side arms transfers the package into the receiving store.'),
     ('Assay drawer','Inspection and lot ID precede acceptance into warehouse stock.'),
     ('Restraint racks','Four 750 kg working-stock racks provide a 3 t buffer.'),
     ('Depot power','A local PV wing and buffer supply the warehouse independently.')],
    'Warehouse envelopes retain scale. Docking braces and arm poses are illustrative. The flight carrier, stator and sabot have no released geometry.',
    ['45 t/yr','conditional depot acceptance'],2),
'radiator_thermal_detail':('Radiator cassette & coolant loop','SECTION  /  THERMAL','Branch isolation',
    [('Emitting face','The lifted face exposes the tubes. The model credits one emitting face.'),
     ('Tube bed','Parallel tubes conduct heat from the fluid to the coated aluminum face.'),
     ('Branch isolator','Valved connections permit one radiator string to be isolated.'),
     ('Perimeter baffle','The 0.22 m lip shades the edges of each 2.5 × 4 m cassette.'),
     ('Pump and drain tank','A duty/standby pair serves two strings. Station loss isolates both.')],
    'Tile and pump envelopes retain scale. One face section is lifted 0.88 m and shifted sideways. Pipe routing and fitting details are illustrative.',
    ['5,200 m²','one-sided installed area per campus'],1),
'excavator_detail':('Industrial digger & hauler','SURFACE MOBILITY  /  MINE','Mine fleet',
    [('Opposed drum','Two drums transfer excavated material through open intake pockets.'),
     ('Driven wheels','Sealed drives and compliant wheel webs support the chassis.'),
     ('Control head','A stereo head overlooks the digging face. Electronic modules are sealed.'),
     ('Covered transfer truck','A battery-electric hauler moves regolith under a contamination lid.')],
    'Whole-vehicle envelopes retain scale. Teeth, tread, camera, suspension, and the parked poses are illustrative.',
    ['1,700 kg','per industrial digger'],1),
'pilot':('The retained ridge pilot','PHASE 1  /  QUALIFICATION ARTICLE','Pilot workshop',
    [('Power court','Nine 140 kWh battery boxes and a black-start supply serve the pilot.'),
     ('Clean science bay','A wired 8 kW laboratory shares the terrace with the coupon bench.'),
     ('Twin test furnace','Two small pots provide electrolysis data before campus construction.'),
     ('Oxygen receiver','One receiver sits in a bay separated from the experimental furnace.'),
     ('First offload','A foldout ramp and powered capstan deploy the service crawler.')],
    'Tower footings use the released terrain samples. The workshop terrace is assumed. The inset shows both groups; relief between samples is illustrative.',
    [f"{PILOT['seed_total_kg']:,} kg",'assigned hardware under a 28 t limit'],5),
}
OFFSETS={k:[(-46,51),(-39,-56),(54,53),(53,-53),(42,54)][:len(v[3])] for k,v in PANELS.items()}
OFFSETS['exploded_plant_module']=[(-62,-16),(67,-26),(-68,9),(-65,28),(55,55)]
OFFSETS['base_hero']=[(36,-72),(42,72),(-38,-77),(-41,66),(-33,-64)]
OFFSETS['pilot']=[(-42,-50),(48,-68),(43,58),(-39,57),(-46,47)]
def text(draw,xy,s,ft,fill=INK,**kw):draw.text(xy,s,font=ft,fill=fill,**kw)
def lines(draw,s,ft,width):
    out=['']
    for word in s.split():
        joined=(out[-1]+' '+word).strip()
        if draw.textlength(joined,font=ft)>width and out[-1]:out.append(word)
        else:out[-1]=joined
    return out
def metric(d,x,y,values):
    for i,(val,label) in enumerate(values):
        xx=x+15+i*216
        text(d,(xx,y+55),val,font(27,'bold'))
        text(d,(xx,y+93),label,font(16),MUTED)
def diagram(d,x,y,w,h,key):
    d.rounded_rectangle((x,y,x+w,y+h),7,fill='#e5ebe5')
    titles={'base_hero':'CAMPUS PLAN   /   DISTRICT BUILDOUT','pilot':'SPLIT RIDGE FIELD   /   EQUAL AXES',
            'exploded_plant_module':'WETTED SECTION   /   THROUGH PLATE PAIR','processing_plant_cutaway':'LAMINATE SECTION   /   THICKNESSES ENLARGED',
            'mass_driver_hero':'TRANSPORT CORRIDOR   /   UNALLOCATED','mass_driver_detail':'EXTERNAL LEG   /   DESIGN STATUS',
            'radiator_thermal_detail':'ONE-SIDED HEAT REJECTION','excavator_detail':'PER-CAMPUS MOBILE FLEET'}
    text(d,(x+14,y+10),titles[key],font(15,'mono'),JADE)
    if key=='base_hero':
        from layout import campus
        from district import offsets
        from source import ROWS
        xx,yy=x+16,y+61
        site=campus(range(len(ROWS)))
        d.rectangle((xx,yy,xx+150,yy+84),outline=MUTED,width=1)
        def mapxy(e,n):return xx+75+e*.069, yy+42-n*.069
        for k,p in site:
            if k==27:
                cx,cy=mapxy(*p[:2]);d.rectangle((cx-1,cy-1,cx+1,cy+1),fill=JADE)
        a,b=mapxy(0,0);d.rectangle((a-6,b-5,a+6,b+5),fill='#996a46')
        a,b=mapxy(*next(p[:2] for k,p in site if k==36));d.ellipse((a-2,b-2,a+2,b+2),fill=INK)
        text(d,(xx,y+36),'40 PV sectors',font(16,'bold'))
        text(d,(x+180,y+36),'10 campuses',font(16,'bold'))
        text(d,(x+320,y+36),'1 pilot',font(16,'bold'))
        for ex,up,mn in offsets():
            a=x+182+ex*.010;b=y+83+mn*.010
            d.rectangle((a,b,a+19,b+13),fill='#6d9289',outline=INK)
        for ex,nn,z in TOWERS:
            a=x+377+ex*.20;b=y+69-nn*.20
            d.ellipse((a-1,b-1,a+1,b+1),fill=JADE)
        text(d,(x+181,y+113),'Illustrative parcels',font(14),MUTED)
        return
    if key=='pilot':
        dots=[(x+95+px*.235,y+42+(22-py)*.235) for px,py,pz in TOWERS]
        for j in (0,10):
            for px,py in dots[j:j+10]:d.ellipse((px-2,py-2,px+2,py+2),fill=JADE)
        d.line((dots[0],dots[10]),fill='#95aca3',width=1)
        text(d,(x+160,y+44),'2 fields × 10 wings',font(21,'bold'))
        text(d,(x+160,y+81),'356 m between group centres',font(16))
        text(d,(x+160,y+107),'1,623 kg unassigned margin',font(16),MUTED)
        return
    if key=='exploded_plant_module':
        ox,oy=x+31,y+132
        k=345;bw=WELL[1]*k;depth=WELL[2]*k
        d.rectangle((ox-6,oy-depth-5,ox+bw+6,oy+5),fill='#ac7651')
        d.rectangle((ox,oy-depth,ox+bw,oy),fill='#e1a078')
        for sign in (-1,1):
            xx=ox+bw/2+sign*(GAP/2+.0015)*k
            d.line((xx,oy-ZPLATE[1]*k,xx,oy-ZPLATE[0]*k),fill=INK,width=2)
        text(d,(x+133,y+42),'8 mm face-to-face gap',font(19,'bold'))
        text(d,(x+133,y+75),'255 mm operating melt depth',font(16))
        text(d,(x+133,y+101),'Bottom clearance 22 mm',font(16),MUTED)
        return
    if key=='processing_plant_cutaway':
        for i,(height,col) in enumerate([(15,'#91b6ba'),(3,'#a87848'),(8,'#284b68'),(3,'#a87848'),(15,'#91b6ba')]):
            yy=y+65+sum([15,3,8,3,15][:i])
            d.rectangle((x+20,yy,x+115,yy+height-1),fill=col)
        text(d,(x+135,y+44),'Two 0.50 mm glass sheets',font(18,'bold'))
        text(d,(x+135,y+78),'10 µm Si plus contact layers',font(16))
        text(d,(x+135,y+107),'Qualification requires I–V test.',font(16),MUTED)
        return
    if key in ('mass_driver_hero','mass_driver_detail'):
        for i,(phase,record) in enumerate([('Phase 2',REF),('Phase 3',P3)]):
            f=record['freight']
            yy=y+49+i*40
            text(d,(x+16,yy),phase,font(17,'bold'))
            text(d,(x+117,yy),f"{f['surface_tender_kg_yr']/1000:g} t/yr offered",font(16))
            text(d,(x+251,yy),'→',font(17),JADE)
            text(d,(x+283,yy),f"{f['reference_received_kg_yr']/1000:g} t/yr receipt",font(16))
        return
    values={'mass_driver_hero':[('Unassigned','track length'),('Unsurveyed','transport site')],
            'mass_driver_detail':[('Stator','allocation open'),('Flight sabot','allocation open')],
            'radiator_thermal_detail':[('3,000 m²','warm field'),('2,200 m²','cold field')],
            'excavator_detail':[('5 diggers','1.70 t each'),('5 haulers','2.40 t each')]}
    metric(d,x,y,values[key])
def compose(work,key,preview=False):
    title,mode,sub,labels,caption,(value,caption2),scale=PANELS[key]
    folder=work/('preview' if preview else 'final')
    projections=json.loads((folder/(key+'.json')).read_text())
    raw=Image.open(folder/(key+'.png')).convert('RGBA').resize((SW,SH),Image.Resampling.LANCZOS)
    page=Image.new('RGB',(W,H),PAPER)
    draw=ImageDraw.Draw(page)
    # Section ruling and sheet signature.
    draw.rectangle((0,0,W,9),fill=JADE)
    text(draw,(36,30),'STELLAR ENGINE   /   LUNAR INDUSTRY',font(19,'mono'),JADE)
    text(draw,(36,62),title,font(60,'bold'))
    text(draw,(1882,28),'UNVERIFIED concept CAD - swarm v3 (reference design)',font(18,'mono'),MUTED,anchor='ra')
    n=list(PANELS).index(key)+1
    text(draw,(1883,76),f"MOON   /   {n:02d} OF {len(PANELS):02d}",font(30,'mono'),INK,anchor='ra')
    backdrop=Image.new('RGBA',(SW,SH),(7,13,20,255))
    if key in ('base_hero','mass_driver_detail','pilot'):
        bd=ImageDraw.Draw(backdrop);rng=random.Random(601)
        for _ in range(330):
            x,y=rng.randrange(SW),rng.randrange(SH//2)
            c=rng.randint(40,115);bd.point((x,y),fill=(c,c+4,c+7,255))
        earth=Image.open(BASE/'apollo17_earth.jpg').convert('RGB')
        # Apollo 17 full disk against black; derive a soft alpha from its luminance.
        earth=earth.crop((184,181,1096,1095)).resize((92,92),Image.Resampling.LANCZOS)
        alpha=earth.convert('L').point(lambda v:min(255,v*26))
        if key=='base_hero':backdrop.paste(earth,(SW-246,17),alpha)
    backdrop.alpha_composite(raw)
    page.paste(backdrop.convert('RGB'),stage[:2])
    if key=='exploded_plant_module':
        for j,((u,v),label) in enumerate(zip(projections['inspection_points'],['Hood pickup','Tap and sample drawer'],strict=True)):
            # Each inset is a 2× crop of this orthographic pass.
            cx,cy=u*SW,v*SH
            tile=backdrop.crop((round(cx-56),round(cy-34),round(cx+56),round(cy+34)))
            xx,yy=stage[0]+22,stage[1]+100+j*207
            page.paste(tile.resize((224,136),Image.Resampling.LANCZOS).convert('RGB'),(xx,yy))
            draw.rectangle((xx,yy,xx+224,yy+136),outline='#a0b7b7',width=1)
            text(draw,(xx,yy+145),label,font(17,'bold'),'#ffffff')
            text(draw,(xx,yy+169),'DETAIL  /  2×',font(14,'mono'),'#d7ded9')
    # Short, haloed leaders keep localization on the render and explanation in the legend.
    bounds=[]
    for i,((u,v),(dx,dy)) in enumerate(zip(projections['anchors'],OFFSETS[key],strict=True)):
        px=int(stage[0]+u*SW);py=int(stage[1]+v*SH)
        assert stage[0]<=px<=stage[2] and stage[1]<=py<=stage[3],(key,i,px,py)
        tx=max(stage[0]+26,min(stage[2]-26,px+dx));ty=max(stage[1]+26,min(stage[3]-26,py+dy))
        for oldx,oldy in bounds:
            if math.hypot(oldx-tx,oldy-ty)<43:ty+=45 if ty<stage[3]-77 else -45
        bounds.append((tx,ty))
        tail=(tx+(17 if tx<px else -17),ty)
        elbow=(tail[0]+(10 if tx<px else -10),ty)
        path=[(px,py),elbow,tail]
        draw.line(path,fill='#17262c',width=5)
        draw.line(path,fill='#f6ead0',width=2)
        draw.ellipse((px-3,py-3,px+3,py+3),fill='#fff4df',outline=INK,width=1)
        draw.ellipse((tx-17,ty-17,tx+17,ty+17),fill=INK,outline='#e4ccb0',width=2)
        text(draw,(tx,ty),f'{i+1:02d}',font(15,'mono'),'#ffffff',anchor='mm')
    # Physical scale uses the Blender projection at the chosen reference depth.
    b=projections['pixels_per_metre']*SW/1920*scale
    x=stage[0]+18;y=stage[3]-26
    draw.rounded_rectangle((x-7,y-30,x+b+16,y+12),4,fill=INK)
    text(draw,(x+2,y-27),f'{scale:g} m',font(15,'mono'),'#edf1e7')
    draw.line((x+2,y,x+2+b,y),fill='#ffdbaf',width=3)
    for xx in (x+2,x+2+b):draw.line((xx,y-5,xx,y+4),fill='#ffdbaf',width=2)
    left=1432;right=1881
    text(draw,(left,160),mode,font(17,'mono'),JADE)
    text(draw,(left,195),sub,font(31,'bold'))
    draw.line((left,247,right,247),fill=LINE,width=2)
    y=266
    for i,(label,description) in enumerate(labels):
        num=f'{i+1:02d}'
        text(draw,(left,y+2),num,font(18,'mono'),JADE)
        text(draw,(left+44,y-1),label,font(22,'bold'))
        wrapped=lines(draw,description,font(19),right-left-43)
        assert len(wrapped)<=2,(key,i,wrapped)
        for j,line_text in enumerate(wrapped):
            text(draw,(left+44,y+33+j*26),line_text,font(19),MUTED)
        y+=103
    diagram(draw,left,767,right-left,154,key)
    draw.line((36,947,1882,947),fill=LINE,width=2)
    text(draw,(36,969),'SCALE & SECTION',font(16,'mono'),JADE)
    cap=lines(draw,caption,font(20),1225)
    for i,s in enumerate(cap):
        text(draw,(36,999+27*i),s,font(20),INK)
    draw.line((1396,970,1396,1044),fill=LINE,width=2)
    text(draw,(1420,965),'QUALIFIED TODAY',font(15,'mono'),JADE)
    text(draw,(1420,990),'0',font(28,'bold'))
    text(draw,(1420,1026),'commissioned',font(15),MUTED)
    text(draw,(1604,965),'REFERENCE',font(15,'mono'),JADE)
    text(draw,(1604,990),value,font(28,'bold'))
    text(draw,(1604,1026),caption2,font(15),MUTED)
    target=(work/'proofs' if preview else R)
    target.mkdir(exist_ok=True)
    page.save(target/('moon_'+key+'.png'),optimize=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('work',type=Path)
    ap.add_argument('keys',nargs='*')
    ap.add_argument('--preview',action='store_true')
    a=ap.parse_args()
    for k in a.keys or PANELS:compose(a.work,k,a.preview)
