"""ILLUSTRATIVE concept detail, not sized by calcs. Scene dressing and section offsets in metres."""
import argparse
from functools import lru_cache
import re
import json
from pathlib import Path
import numpy as np
import detail as d
import reference as r
from build import batches, export_scene, grade, place, C

NAMES=['base_hero','factory_cutaway','replication_module_exploded','terminal_hero','cargo_rack_cutaway','thermal_radiator_detail','pilot']
# Keep the gallery's established freight-plate filenames across revisions.
RENDER_STEMS={key:key for key in NAMES}
RENDER_STEMS.update(terminal_hero='mass_driver_hero',cargo_rack_cutaway='mass_driver_detail')

def groups(model,names):
    return [p for p in model if p.group in names]

@lru_cache(maxsize=None)
def hardware(i):return batches(d.build(i))

class Plate:
    def __init__(self):
        self.assets={};self.placements=[];self.anchors=[]
        self.terrain=None
    def unit(self,i,p=(0,0,0),rot=(0,0,0)):
        k=f'{i:02d} {d.ROWS[i]["name"]}';self.assets[k]=hardware(i);self.placements.append((k,d.tf(p,rot)))
    def model(self,name,model,p=(0,0,0),rot=(0,0,0)):
        if name not in self.assets:self.assets[name]=batches(model)
        self.placements.append((name,d.tf(p,rot)))
    def label(self,p,title,caption):
        self.anchors.append(dict(xyz=p,title=title,caption=caption))
    def camera(self,eye,target,span,bar):
        self.eye=eye;self.target=target;self.span=span;self.bar=bar

def manifold(g,x0,x1,y,z):
    for i,mat in enumerate([d.TEAL,d.AL,d.ORANGE]):
        yy=y+i*.32
        g.rod('Insulated utility trunk',mat,(x0,yy,z),(x1,yy,z),.105)
        for x in np.arange(x0+1,x1,3.7):
            g.hoop('Pipe union',d.STEEL,(x,yy,z),.142,.10,(0,90,0))
    for x in np.arange(x0,x1,4):
        g.box('Utility support',d.STEEL,(x,y+.32,z-.23),(.14,.93,.48))

def service_skin(l,w,h):
    g=d.Model()
    for s in (-1,1):
        for x in (-.29*l,0,.29*l):
            g.box('Roof service hatch',d.STEEL,(x,s*.30*w,.90*h),(.17*l,.14*w,.18))
            for j in range(6):
                g.box('Hatch louver',d.AL,(x-.067*l+j*.027*l,s*.30*w,.935*h),(.011*l,.12*w,.10))
        for x in (-.41*l,.41*l):
            g.pipes('Wrapped downpipe',d.AL,[(x,s*.45*w,.78*h),(x,s*.53*w,.67*h),(x,s*.53*w,.16*h)],.095)
    g.box('End screen',d.CLOTH,(l*.482,0,.47*h),(.09,.89*w,.61*h))
    g.box('Transfer door',d.STEEL,(l*.492,0,.36*h),(.11,.48*w,.60*h))
    for j in range(7):
        g.box('Shutter slat',d.AL,(l*.5,0,(.12+j*.078)*h),(.08,.46*w,.047*h))
    return g

def racks(p,x,y,n):
    for j in range(n):
        p.model('Folded solar cassette',d.package(3.45,1.6,1.0),(x,y+j*2.5,.22))
def support(g,x,y,z):
    g.tank('Gimbal foot',d.STEEL,(x,y,z+.09),.55,.18)
    g.rod('Deployment mast',d.AL,(x,y,z+.16),(x,y,z+d.pv_axis_height()),.15)
    g.rod('Tilt axle',d.TEAL,(x,y-.36,z+d.pv_axis_height()),(x,y+.36,z+d.pv_axis_height()),.22)

def factory(p):
    l,w,h=d.ROWS[32]['envelope_m']; hall=d.build(32)
    p.model('Hall in section',[a for a in hall if a.group=='deck' or (a.group=='structure' and a.pose[1,3]>0)])
    roof=[x for x in hall if x.group=='roof' and x.pose[1,3]>0]
    p.model('Back roof section',roof)
    g=d.Model();manifold(g,-5.7,5.7,2.9,.43)
    g.box('Dirty entrance sill',d.ORANGE,(-5.2,-3.45,.32),(1.35,.35,.15))
    for x in np.arange(-5.5,5.6,.55):
        g.box('Service lane dash',d.WARN,(x,-2.9,.315),(.31,.065,.022),fine=True)
    p.model('Lane services',g)
    for i,pt in [(4,(-3.9,.5,.31)),(5,(-.35,.35,.31)),(10,(3.8,.65,.31)),(16,(4,-2.1,.31)),(3,(-4.3,-2,.31)),(8,(.0,2.8,.31))]:p.unit(i,pt)
    p.unit(7,(-6.9,2.6,.15));p.unit(12,(7.4,2.0,.15))
    p.unit(0,(-7.2,-1.0,0),(0,0,15))
    p.model('Outbound test cassette',d.package(2.2,1.10,.64),(7.0,-.9,.14))
    p.camera((8,-21,13.8),(-.25,0,1.5),20.2,2)
    p.label((-6.95,-1,1.0),'Digger and feed lock','Opposed drums gather feed for enclosed milling.')
    p.label((-3.9,.1,1.7),'Retort and vapor traps','Upstream traps segregate volatile condensates.')
    p.label((-.4,.05,2.0),'Electrolysis vessel','Section exposes hot face, electrodes and cooled taps.')
    p.label((3.85,.3,1.4),'Strip finishing','Casting and Si refining precede rolling and deposition.')
    p.label((4,-2.1,1.55),'Optical acceptance','Bonded strings are inspected before folded packing.')

def district(p):
    # Row batches hold geodesic heights in metres; merge geometry per material for Cycles.
    import trimesh
    by={}
    for name,support in [('Productive plot',False),('Support group',True)]:
        assets=batches(r.layout_block(support))
        for kind,xyz in r.district_centres():
            if kind!=name:continue
            row=int(round((xyz[1]+r.DEPTH/2-r.PITCH/2)/r.PITCH))
            for mat,mesh in assets.items():
                a=mesh.copy();a.apply_translation(xyz)
                by.setdefault((row,mat),[]).append(a)
    for row in range(r.ROWS):
        name=f'District row {row+1:02d}'
        p.assets[name]={mat:trimesh.util.concatenate(pieces) for (j,mat),pieces in by.items() if j==row}
        p.placements.append((name,d.tf()))
    p.terrain='regional'
    p.camera((26000,-23000,12000),(0,0,0),51500,5000)
    p.label((-11000,-6500,r.height(-11000,-6500)),'Productive plots','900 independently isolated shops occupy the western 36 columns.')
    p.label((18000,-6500,r.height(18000,-6500)),'Eastern service strip','Four columns hold 100 support groups and the freight yard.')
    p.label((2500,7500,r.height(2500,7500)),'Solar and cooling fields','Dark blue power fields and pale emitters repeat within the plots.')
    p.label((-18500,10500,r.height(-18500,10500)),'Polar bench','The regional surface follows Mercury’s curvature. Relief is illustrative.')

def production(p):
    factory(p)
    g=d.Model()
    for j in range(3):
        x=-4.7+.42*j
        g.tank('Material lot sample',d.REF,(x,-3.15,.44),.16,.23)
    g.box('Bagged oxide sample',d.CLOTH,(-3.0,-3.15,.52),(.61,.43,.41),.17)
    g.box('Rejected strip coupon',d.GOLD,(3.25,-3.22,.40),(1.07,.39,.035),rot=(0,0,8))
    for j,mat in enumerate([d.ORANGE,d.TEAL,d.WHITE]):
        g.rod('Independent utility circuit',mat,(-5.8,3.75,.36+j*.15),(5.8,3.75,.36+j*.15),.052)
    p.model('Traceable production lot',g)
    p.unit(14,(-.4,5.3,.15));p.unit(11,(5.0,5.4,.15))
    p.camera((8,-21,13.8),(0,.55,1.25),22.3,2)
    p.anchors[-1]['caption']='Bonded strings are inspected and electrically loaded before packing.'

def replication(p):
    m=d.build(10); offsets={'roll':(0,-.4,2.05),'die':(-2.2,-.25,.48),'drive':(2.0,-.2,.87),'base':(0,0,0)}
    for k,off in offsets.items():
        def key(a):
            if a.name=='Hollow finishing roll':return 'roll'
            if a.name.startswith('Heated die'):return 'die'
            if a.name.startswith('Drive '):return 'drive'
            return 'base'
        pieces=[a for a in m if key(a)==k]
        if pieces:p.model('Strip mill / '+k,pieces,off)
    # Bearing seats, sleeves and a real removable witness lug on the mill.
    extra=d.Model()
    for side in (-1,1):
        yy=side*.64
        for k in range(2):
            zz=.744+k*.245
            extra.hoop('Exposed bearing seat',d.STEEL,(.152,yy,zz),.166,.10,(90,0,0))
            for j in range(6):
                theta=j*np.pi/3
                xx=.152+.145*np.cos(theta);z=zz+.145*np.sin(theta)
                extra.rod('Retainer bolt',d.AL,(xx,yy-.073,z),(xx,yy+.073,z),.016)
        for j in range(2):
            zz=2.794+j*.245
            extra.rod('Roll journal',d.STEEL,(.152,yy-.42,zz),(.152,yy-.31,zz),.071)
    for x in (-1.18,1.22):
        extra.box('Machined tie plate',d.AL,(x,0,.32),(.17,1.42,.083))
    p.model('Mill bearing detail',extra)
    g=d.Model()
    g.box('Trial strip on fixture',d.GOLD,(-2.4,-1.55,.26),(1.22,.41,.024))
    for x in (-2.83,-1.97):g.box('Sample fixture',d.STEEL,(x,-1.55,.13),(.12,.47,.23))
    p.model('Witness and SKU tag',g)
    frame=[a for a in m if a.name in ('Mill side frame','Roll gap slide','Side access cover')]
    p.model('Daughter witness frame',frame,(-3.3,1.9,0))
    p.camera((7.5,-12,7.8),(-.4,.25,1.55),10.9,1)
    p.label((.16,-.37,3.17),'Fe–Si work rolls','Two hollow 190 kg rolls establish the working gap.')
    p.label((-.5,-.64,.72),'Al–Mg mill frame','320 kg frame allocation per caster. A daughter witness sits behind it.')
    p.label((-3.64,-.25,1.0),'Ceramic feed die','180 kg die and heated feed tooling withdraw to the left.')
    p.label((3.55,-.19,1.79),'M11-04 gap mechanism','170 kg per machine. The mature trial localizes 25% of this article.')
    p.label((-2.4,-1.55,.275),'Rejected or accepted lot','The 20 kg witness strip is retained for gauge and continuity inspection.')

def terminal(p):
    hall=r.support_unit(8);l,w,h=r.dims(r.SUPPORT[8]['dimensions'])
    p.model('Receiving hall with open front',[a for a in hall if a.group!='skins' or a.pose[1,3]>0],(-10,3.5,0))
    p.model('Inspection hall',hall,(20,8,0))
    for i in range(4):
        p.model('Loaded rack '+str(i+1),r.shipping_frame(i>1),(-12+i*5.1,-10.5,0))
    for i,xy in enumerate([(1,-1),(9,-4),(-12,3)]):
        p.model('Metrology cart',r.support_unit(9),(*xy,0))
    p.model('Maintenance gantry',r.support_unit(12),(-21,-1,0))
    g=d.Model()
    for i in range(22):
        g.box('Inspection lane dash',d.WARN,(-22+i*2.25,-16,.04),(1.0,.16,.06))
    for x in np.linspace(8,30,9):
        g.box('Terminal interface marker',d.ORANGE,(x,-9,.44),(.32,.40,.88))
    p.model('Site interface and lane',g)
    p.terrain='freight';p.camera((19,-62,19),(2,0,2.4),None,5)
    p.label((-10,4.1,5.8),'Covered receiving hall','The 24 × 12 × 6 m hall shelters cargo inspection and weighing.')
    p.label((-6.9,-10.5,1.5),'Dispatch inventory','Two generator racks and two compute racks form a consignment.')
    p.label((9,-4,1.4),'Metrology cart','Service carts and the two halls belong to the support-group bill.')
    p.label((19,-9,.88),'Outbound service boundary','The reference reserves separate capital. Surveyed alignment and service hardware remain open.')

def rack_detail(p):
    frame=r.shipping_frame(False,True);p.model('Open generator rack',frame)
    p.model('Compute leaf rack',r.shipping_frame(True,True),(1.35,3.0,0))
    l,w,h=r.RACK;g=d.Model()
    g.box('Lifted dust cover',d.CLOTH,(0,.63*w,h+1.05),(l*.95,w*.93,h*.06))
    for y in [-.34,.34]:g.box('Dust cover ridge',d.AL,(0,.63*w+y,h+1.12),(l*.91,.065,.045))
    for x in (-.39*l,.39*l):
        for y in (-.38*w,.38*w):
            g.tank('Weigh foot',d.TEAL,(x,y,-.10),.15,.19)
    p.model('Separated cover and weighing feet',g)
    p.camera((7,-11,6.7),(.55,1.2,1.15),8.65,1)
    p.label((-.65,-.77,.76),'Generator rack','One of the G1/G2 pair contains folded solar-panel sections.')
    p.label((1.35,3.0,1.28),'Compute rack','H1/H2 contain the two compute leaves and removable thermal plates.')
    p.label((.81,-.77,.90),'Lot witness and connector','Witness pocket stays with the article through transfer.')
    p.label((.1,1.1,2.77),'Removable dust cover','Cover lift and rack spacing are exaggerated for inspection.')

def thermal(p):
    p.model('Sectioned support radiator',r.auxiliary_panel(),(-3,0,0))
    skid=r.support_unit(6);p.model('Drain and shade station',skid,(6.5,1.6,0))
    g=d.Model()
    for i in range(3):
        y=1.2+i*1.35
        g.box('Folding shield leaf',d.WHITE,(6.5,y,3.35+i*.28),(5.8,1.29,.08),rot=(12,0,0))
    for x in (4.1,8.9):
        g.rod('Baffle standoff',d.STEEL,(x,2.7,1.2),(x,2.7,3.65),.085)
    for j,mat in enumerate([d.TEAL,d.AL]):
        y=-4+j
        g.pipes('Drainable branch',mat,[(2.7,y,.75),(3.05,y,.75),(3.05,y,.30),(6.3+j*.45,y,.30),(6.3+j*.45,.1,.30),(6.3+j*.45,.1,.90)],.094)
        g.tank('Isolation valve',d.ORANGE,(3.55,y,.34),.14,.31,(0,90,0))
    tl,tw,th=r.dims(r.SUPPORT[11]['dimensions'])
    g.box('Service trench section floor',d.DECK,(6.45,-1.4,.075),(tw,3.1,.15))
    g.box('Section of covered service trench',d.AL,(6.45,-.30,.30+th*.66),(tw,.85,.12))
    for x in (6.45-.47*tw,6.45+.47*tw):
        g.box('Trench section wall',d.STONE,(x,-1.4,.43*th),(.08,3.1,th*.86))
    p.model('Branch isolations and shadow baffle',g)
    p.camera((12,-23,15),(.25,.4,1),23.8,2)
    p.label((-3.2,1.0,1.04),'Ceramic emitting face','A 10 × 10 m cassette presents one active face to the sky.')
    p.label((-1.6,-3.6,.76),'Embedded aluminium channels','The exposed sector shows the fluid path into a drainable header.')
    p.label((3.55,-4,.34),'Branch isolation','Valves drain the branch. A section of the 50 × 1 × 1 m service trench is shown.')
    p.label((6.8,2.8,3.65),'Folding shield','The rear baffle limits terrain view. The design uses a 380 K panel face.')

def pilot(p):
    bs=r.boot_models()
    for i in [0,1,2,8]:p.model(r.BOOT['parts'][i]['name'],bs[i],(0,0,(.18 if i==0 else 0)))
    for i,xyz in [(3,(2.4,-.15,0)),(7,(-2.5,-.4,0)),(5,(-3.6,-2.6,0)),(6,(2.85,-2.8,0))]:
        p.model(r.BOOT['parts'][i]['name'],bs[i],xyz)
    for j in range(4):
        x=(j-1.5)*4.65
        p.model('Independent first-light wing',bs[4],(x,4.1,1.14),(20,0,0))
        g=d.Model();g.tank('Mast bearing',d.STEEL,(x,4.1,.55),.16,1.1);p.model('Wing support '+str(j),g)
    p.camera((7,-20,12),(0,1.25,1),21.5,2)
    p.label((0,-.35,1.53),'Phase-change store','84 sealed 50 kg water cells provide thermal storage during darkness.')
    p.label((2.42,-.3,.48),'Independent cold start','Battery and controller power the first wake-up sequence.')
    p.label((-3.6,-2.5,.67),'Unloading winch','The winch and anchor frame unload later autonomous deliveries.')
    p.label((6.95,4.2,1.20),'First-light photovoltaics','Four 4 × 4 m wings are separate from the later 100 t workshop.')

def support_inset(p):
    positions=[(-18,-11),(-8,-11),(3,-11),(13,-11),(-17,2),(-3,2),(9,1),(18,-11),
               (5,17),(16,2),(25,17),(-2,31),(-19,16),(22,31)]
    for i,(x,y) in enumerate(positions):
        p.model(r.SUPPORT[i]['part'],r.support_unit(i),(x,y,0))
    p.camera((24,-72,58),(0,10,1),79,10)

def cell_inset(p):
    positions=d.site()
    for i in [0,1,21,25,26,27,28,32,33,35,36,37,38,39]:
        for xyz in positions[i]:
            t=place(xyz)
            p.unit(i,tuple(t[:3,3]),xyz[3:] or (0,0,0))
    g=d.Model();manifold(g,-112,97,85.1,1.05)
    for x,y,z in positions[32]:
        p.model('Exterior dressing',service_skin(*d.ROWS[32]['envelope_m']),(x,y,z))
    p.model('Shop utilities',g)
    p.terrain='base';p.camera((118,125,15),(19,80,4),None,10)

def cruise_inset(p):
    # Relative positions, yokes and hinges are illustrative. Deployed generator dimensions follow the handoff.
    for name,unit,poses in r.cruise_equipment():
        p.assets[name]=batches(unit)
        p.placements.extend((name,pose) for pose in poses)
    wing_w,wing_l=map(float,re.search(r'four ([\d.]+) × ([\d.]+) m panels',r.SPEC).groups())
    pv=d.Model();d.wing(pv,wing_w,wing_l,.13,True)
    for j in range(4):p.model('Generator panel',pv,(-wing_w*(j+.5)-8,0,1.2))
    g=d.Model();g.rod('Illustrative payload hinge',d.AL,(-8.05,0,1.2),(-1.6,0,1.2),.14)
    p.model('Deployment link',g)
    p.model('Compute payload rack',r.shipping_frame(True),(.4,0,1.5))
    p.camera((17,-37,34),(-12,0,.8),45,5)

FUNCS=[district,production,replication,terminal,rack_detail,thermal,pilot]
def stage(work,keys=None):
    work.mkdir(parents=True,exist_ok=True)
    for key,fn in zip(NAMES+['support_inset','cell_inset','cruise_inset'],FUNCS+[support_inset,cell_inset,cruise_inset]):
        if keys and key not in keys:continue
        p=Plate();fn(p)
        export_scene(p.assets,p.placements,work/f'{key}.glb')
        spec={k:getattr(p,k) for k in ('eye','target','span','bar','anchors','terrain')}
        spec['radius']=r.R;spec['mine_xy']=[]
        spec['solar_angular_diameter_rad']=float(2*np.arcsin((C.R_sun/(C.AU*d.P['delivery']['mercury_orbit_AU'])).to('').magnitude))
        spec['inputs_sha256']=d.fingerprints()
        (work/f'{key}.json').write_text(json.dumps(spec,indent=2)); print(key,flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('work',type=Path);ap.add_argument('keys',nargs='*')
    a=ap.parse_args();stage(a.work,a.keys)
