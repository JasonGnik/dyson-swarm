"""ILLUSTRATIVE concept detail, not sized by calcs. Lengths in metres.
Mounts, service routing, joint details, part silhouettes and open sections are visual
interpretations. Parent envelopes and inventory come from MERC, not from tessellation.
"""
from dataclasses import dataclass
from math import atan2, cos, degrees, hypot, pi, sin
from pathlib import Path
import hashlib
import json
import re
import sys
import numpy as np
import yaml
from trimesh.transformations import euler_matrix

HERE = Path(__file__).resolve().parent
SUB = HERE.parent
PARTS_FILE = SUB / 'out/parts.json'
DOCUMENT = SUB / 'notes/cad_spec.md'
PARTS = json.loads(PARTS_FILE.read_text())
EQUIPMENT_SEQUENCE = (
    'Opposed-drum digger',
    'Haul cart with covered hopper',
    'Jaw mill and screen',
    'Weigh feeder and dust enclosure',
    'Sealed de-volatilizer and condenser',
    'Electrolysis vessel with replaceable liner',
    'Hot bus and regulated supply',
    'Settler and casting station',
    'Zone refining and distillation bay',
    'Gas trap and oxygen manifold',
    'Strip caster and finishing rollers',
    'Si layer deposition and anneal chamber',
    'Mask aligner contact and bond station',
    'Extrusion and tube seam former',
    'Glass draw and cut line',
    'Filtered load-lock and pump',
    'Tile packaging and inspection cell',
    'Assembly arm on gantry',
    'Vacuum thermal and electrical test chamber',
    'Folding and cassette fixture',
    'Optical checkout and leak cart',
    'Articulated PV wing',
    'Field inverter and harness',
    'Survival battery drawer',
    'Power trunks and disconnects',
    'Process radiator panels',
    'Clean-room radiator panels',
    'Drainback pumps and accumulators',
    'Shade baffle and piping cassettes',
    'Machine tool and additive repair bed',
    'Reference metrology and controllers',
    'Utility and consumables skids',
    'Unpressurized hall shell and sunshade',
    'Service crane and leveling rover',
    'Survey and power anchors',
    'Freight staging enclosure',
    'Handling lift and cradle',
    'Weighing bay and service fixtures',
    'Rotating spares fixtures and stores',
    'Thermal vault liner and charging loop',
)
source_rows = {row['name']: row for row in PARTS['seed_hardware']}
ROWS = [source_rows[name] for name in EQUIPMENT_SEQUENCE]
P = yaml.safe_load((SUB/'params.yaml').read_text())
RESULT = json.loads((SUB/'out/mercury.json').read_text())
# R3 inherits cell envelopes from R2 and the dimensioned detailed seed drawing.
SITE_SPEC = (SUB/'notes/r2/cad_spec.md').read_text().replace('−','-')
SPEC = (SUB/'notes/r1/cad_spec.md').read_text().replace('−','-')
INPUTS = [DOCUMENT, SUB/'notes/design.md', SUB/'notes/r2/cad_spec.md', SUB/'notes/r1/cad_spec.md',
          SUB/'params.yaml', PARTS_FILE, SUB/'out/mercury.json', SUB/'out/mercury_r2.json',
          SUB/'out/r3_checks.json', SUB/'out/reference_history.json', SUB/'out/replication.json']
def fingerprints():
    return {p.relative_to(SUB).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in INPUTS}

# sRGB, metalness, roughness; color coding is indicative.
MATS = {
 'Brushed aluminium':('abbcc1',.75,.34),'Pale alloy':('dbe2dc',.56,.29),
 'Steel frame':('465861',.78,.30), 'Graphite seal':('222c30',.18,.49),
 'Ceramic tile':('e7decb',.10,.42),'Basalt glass cloth':('aaa896',.23,.59),
 'Process enamel':('ce763e',.33,.34), 'Clean services':('347e88',.42,.29),
 'Kapton blanket':('ac833f',.73,.34),'Silicon glass':('243d65',.48,.20),
 'Blue silicon':('345987',.48,.22),'Stone':('68625b',.02,.78),
 'Refractory':('9b715a',.06,.70),'Hot face':('ef8544',.22,.46),
 'Optical window':('39646e',.62,.15),'Marking':('f1c96f',.24,.39),
 'Heatsink':('596571',.77,.36),'Dark deck':('414a4e',.45,.56)}
AL, WHITE, STEEL, BLACK, CER, CLOTH, ORANGE, TEAL, GOLD, PV, BLUE, STONE, REF, HOT, GLASS, WARN, FIN, DECK = MATS

MATS['Fe-Si work roll']=('bac0be',.88,.20)
MATS['Al-Mg mill casting']=('7c9f9f',.68,.38)

def tf(p=(0,0,0),rot=(0,0,0)):
    m=euler_matrix(*np.radians(rot)); m[:3,3]=p
    return m

@dataclass
class Piece:
    name:str
    mat:str
    shape:tuple
    pose:np.ndarray
    group:str
    fine:bool

class Model(list):
    def __init__(self):
        super().__init__(); self.group='body'
    def box(self,n,m,p,d,bevel=.05,rot=(0,0,0),fine=False):
        self.append(Piece(n,m,('box',*d,bevel),tf(p,rot),self.group,fine))
    def turn(self,n,m,p,section,rot=(0,0,0),arc=360,fine=False):
        self.append(Piece(n,m,('turn',tuple(tuple(x) for x in section),arc),tf(p,rot),self.group,fine))
    def rod(self,n,m,a,b,r,r2=None,fine=False):
        v=np.subtract(b,a); l=float(np.linalg.norm(v))
        rot=(0,degrees(atan2(hypot(*v[:2]),v[2])),degrees(atan2(v[1],v[0])))
        self.turn(n,m,(np.add(a,b)/2),[(0,-l/2),(r,-l/2),(r if r2 is None else r2,l/2),(0,l/2)],rot,fine=fine)
    def tank(self,n,m,p,r,h,rot=(0,0,0),fine=False):
        self.turn(n,m,p,[(0,-h/2),(.71*r,-h/2),(.92*r,-.46*h),(r,-.38*h),(r,.37*h),(.94*r,.43*h),(.72*r,.48*h),(.28*r,.5*h),(0,.5*h)],rot,fine=fine)
    def hoop(self,n,m,p,r,h,rot=(0,0,0),arc=360,fine=False):
        self.turn(n,m,p,[(r*.85,-h/2),(r,-h/2),(r,h/2),(r*.85,h/2)],rot,arc,fine)
    def pipes(self,n,m,pts,r):
        for a,b in zip(pts,pts[1:]):
            self.rod(n,m,a,b,r)

def footbed(g,l,w,h):
    for y in (-.38*w,.38*w):
        g.box('Longitudinal skid',STEEL,(0,y,.09*h),(.97*l,.105*w,.14*h))
    for x in (-.39*l,.39*l):
        for y in (-.38*w,.38*w):
            g.tank('Ceramic levelling foot',CER,(x,y,.05*h),min(l,w)*.068,.10*h)
    g.box('Machined deck',AL,(0,0,.19*h),(l,w,.09*h),.08)

def tankline(g,l,w,h,style):
    footbed(g,l,w,h)
    radius=min(w*.31,h*.28)
    g.tank('Sealed chamber',AL,(0,.05*w,.52*h),radius,l*.79,(0,90,0))
    for t in (-.36,-.23,0,.23,.36):
        g.hoop('Service flange',STEEL,(l*t,.05*w,.52*h),radius*1.06,.025*l,(0,90,0))
    for x in (-.29*l,.29*l):
        g.box('Saddle',TEAL,(x,.05*w,.33*h),(.075*l,.60*w,.22*h))
        g.tank('Vertical trap',WHITE,(x,-.36*w,.57*h),.083*w,.52*h)
        g.pipes('Filtered return',AL,[(x,-.36*w,.82*h),(x,-.36*w,.92*h),(x,.04*w,.92*h),(x,.04*w,.73*h)],.024*w)
    g.box('Service cassette',ORANGE,(-.32*l,.27*w,.80*h),(.20*l,.27*w,.21*h))
    g.hoop('Access collar',CER,(.40*l,.05*w,.52*h),radius*.77,l*.04,(0,90,0))
    if style==11:
        for i in range(6):
            g.rod('Web carrier roller',AL,(-.33*l+.13*i*l,-.32*w,.32*h),(-.33*l+.13*i*l,.32*w,.32*h),.03*h)

def press(g,l,w,h,style):
    footbed(g,l,w,h)
    for x in (-.33*l,.32*l):
        for y in (-.34*w,.34*w):
            g.box('Tool pillar',AL,(x,y,.52*h),(.088*l,.095*w,.64*h))
    g.box('Upper tool beam',TEAL,(0,.10*w,.83*h),(.85*l,.64*w,.10*h))
    if style in (10,13,14):
        for i in range(4):
            x=(-.31+.21*i)*l
            g.rod('Finishing roll',AL,(x,-.34*w,.42*h),(x,.34*w,.42*h),min(l*.074,h*.12))
            g.tank('Geared drive',ORANGE,(x,.36*w,.43*h),.12*h,.18*w,(90,0,0))
        g.box('Rolled strip',GOLD,(0,0,.54*h),(.88*l,.49*w,.014*h))
    else:
        g.box('Transverse tool carriage',STEEL,(.08*l,-.04*w,.78*h),(.19*l,.75*w,.21*h))
        g.tank('Instrument barrel',AL,(.08*l,-.10*w,.58*h),min(w,l)*.11,.33*h)
        g.tank('Objective or tool face',GLASS,(.08*l,-.10*w,.40*h),min(w,l)*.068,.04*h)
        g.box('Indexed platen',GOLD,(0,0,.31*h),(.65*l,.57*w,.10*h))
    g.box('Local controller',WHITE,(-.32*l,-.39*w,.56*h),(.21*l,.18*w,.25*h))
    g.box('Readout',GLASS,(-.32*l,-.486*w,.58*h),(.14*l,.015*w,.095*h))
    g.box('Top guard',WHITE,(0,.1*w,.96*h),(.90*l,.58*w,.07*h))

def handoff_dims(parent,child):
    """Parse named, dimensioned child envelopes directly from the handoff table."""
    row=next(line for line in SPEC.splitlines() if line.startswith('| '+parent+' ('))
    tail=row.split(child,1)[1]
    dim=re.match(r'\s*Ø?([\d.]+(?: × [\d.]+){1,2}) m',tail)
    if not dim:raise ValueError((parent,child,tail))
    return tuple(map(float,dim[1].split(' × ')))

def furnace(g,l,w,h):
    dim=lambda name:handoff_dims('Electrolysis vessel',name)
    base=dim('ceramic-footed mobile base')
    liner_d,liner_h=dim('Refractory liner')
    lid_d,lid_h=dim('removable hot-face electrode lid')
    sx,sy,sz=dim('reinforced cold shell')
    ix,iy,iz=dim('ceramic insulation box')
    bore,depth=map(float,re.search(r'a ([\d.]+) m inside diameter × ([\d.]+) m working depth',SPEC,re.I).groups())
    footbed(g,l,w,base[2]/.235)
    # Reveal the liner through the front half of the insulation box and cold shell.
    bz=base[2]
    for name,mat,a,b,c,t in [('Insulation',CER,ix,iy,iz,.12),('Cooled shell',STEEL,sx,sy,sz,.065)]:
        g.box(name+' back',mat,(0,b/2-t/2,bz+c*.5),(a,t,c),.015)
        for sign in (-1,1):
            g.box(name+' return',mat,(sign*(a/2-t/2),b*.175,bz+c*.5),(t,b*.65,c),.015)
    z=bz+.28+liner_h/2
    ri=bore/2;ro=liner_d/2
    g.turn('Refractory liner',REF,(0,0,z),[(ri,-liner_h/2),(ro,-liner_h/2),(ro,liner_h/2),(ri,liner_h/2)],rot=(0,0,5),arc=260)
    g.tank('Molten charge witness section',HOT,(0,0,z-liner_h/2+.5*depth),ri,depth)
    g.hoop('Hot face electrode lid',CER,(0,0,bz+liner_h+lid_h*.72),lid_d/2,lid_h,arc=260)
    for x in (-.16*w,0,.16*w):
        g.rod('Replaceable electrode',BLACK,(x,.07*w,z),(x,.07*w,.94*h),.037*w)
        g.tank('Feedthrough insulator',CER,(x,.07*w,.84*h),.066*w,.13*h)
        for k in range(4):g.hoop('Ceramic shed',WHITE,(x,.07*w,(.78+.037*k)*h),.085*w,.020*h,fine=True)
        g.rod('Terminal',ORANGE,(x,.07*w,.91*h),(x,.07*w,h),.055*w)
    for sign in (-1,1):
        x=sign*.41*l
        g.pipes('Cooled tap',TEAL,[(sign*.45,-.08,.95),(x,-.08,.95),(x,-.76,.95),(x,-.76,.55)],.087)
        g.hoop('Tap flange',AL,(x,-.51,.95),.14,.08,(90,0,0))
    for k in range(5):
        y=iy*.44;x=(-.40+.20*k)*ix
        g.box('Insulation seam clamp',AL,(x,y,bz+iz*.76),(.082,iy*.13,iz*.44))

def strip_line(g,l,w,h):
    parent='Strip line'
    dia,span=handoff_dims(parent,'Fe roll pair')
    _,_,fh=handoff_dims(parent,'Al frame')
    footbed(g,l,w,h)
    for y in (-.43*w,.43*w):
        g.box('Mill side frame','Al-Mg mill casting',(0,y,.59*fh),(.65*l,.10*w,fh*.82))
        g.box('Roll gap slide',AL,(.04*l,y,fh*.87),(.17*l,.15*w,.49*fh))
    for z in (.62*fh,.62*fh+dia*1.02):
        g.turn('Hollow finishing roll','Fe-Si work roll',(.04*l,0,z),
               [(.11*dia,-span/2),(.47*dia,-span/2),(.50*dia,-span*.47),(.50*dia,span*.47),(.47*dia,span/2),(.11*dia,span/2)],(90,0,0))
        g.tank('Roll bearing',STEEL,(.04*l,-.475*w,z),dia*.73,.06*w,(90,0,0))
    g.box('Rolled strip',GOLD,(0,0,.62*fh+dia*.5),(.96*l,span*.84,.016))
    dl,dw,dh=handoff_dims(parent,'ceramic-lined feed and heated die')
    for sign in (-1,1):
        g.box('Heated die jaw',CER,(-.38*l,0,.46*fh+sign*.265*dh),(dl,dw,.46*dh))
        g.box('Heated die inlet lip',REF,(-.38*l+.494*dl,0,.46*fh+sign*.11*dh),(.025*dl,.89*dw,.14*dh))
    for yy in (-.37*dw,.37*dw):
        g.rod('Heated die clamp',STEEL,(-.38*l,yy,.46*fh-.5*dh),(-.38*l,yy,.46*fh+.5*dh),.04)
        g.hoop('Heated die washer',STEEL,(-.38*l,yy,.46*fh+.49*dh),.07,.018)

    dx,dy,dz=handoff_dims(parent,'drive and gap metrology')
    g.box('Drive and metrology hood',ORANGE,(.37*l,.16*w,.58*fh),(dx,.88*dy,.86*dz))
    for side in (-1,1):
        g.box('Drive mounting ear',STEEL,(.37*l+side*.43*dx,.16*w,.58*fh-.43*dz),(.14*dx,dy,.12*dz))
    for z in np.linspace(-.30,.30,6):
        g.box('Drive cover rib',AL,(.37*l,.16*w-.445*dy,.58*fh+z*dz),(.76*dx,.04*dy,.035*dz))
    g.tank('Drive encoder gland',STEEL,(.37*l-.47*dx,.16*w,.58*fh),.13*dz,.06*dx,(0,90,0))
    g.box('Drive identification tag',WARN,(.37*l+.24*dx,.16*w-.46*dy,.58*fh+.28*dz),(.31*dx,.04*dy,.10*dz))
    for i in range(5):
        g.box('Side access cover',STEEL,((-.27+.133*i)*l,-.49*w,.46*fh),(.094*l,.025*w,.25*fh))
    for y in (-.32*w,.32*w):g.tank('Gap adjustment spindle',AL,(.04*l,y,1.26*fh),.055,.29*fh)

def digger(g,l,w,h):
    dims=lambda name:handoff_dims('Opposed-drum digger',name)
    cd=dims('Al-Mg chassis')
    g.box('Al-Mg chassis',AL,(0,0,.58),cd)
    dd,dl=dims('ceramic-lined opposite-cutting drums')
    for sign in (-1,1):
        x=sign*(l/2-dd/2-.07)
        g.rod('Cutting drum',STEEL,(x,-dl/2,.42),(x,dl/2,.42),dd/2)
        for side in (-1,1):
            yy=side*(dl*.5+.045)
            g.tank('Drum bearing flange',AL,(x,yy,.42),dd*.34,.09,(90,0,0))
            g.rod('Drum link',ORANGE,(x,yy,.42),(sign*.62,yy,.70),.073)
        for j in range(8):
            t=j*pi/4
            for k in range(3):
                a=t+.14*k
                g.box('Ceramic tooth',CER,(x+.49*dd*cos(a),(k-1)*dl*.33,.42+.49*dd*sin(a)),(.11,.28,.080),rot=(0,-degrees(a),0),fine=True)
    pod=dims('sealed wheel/drive pods')
    for x in (-.71,.71):
        for yy in (-1,1):
            y=yy*(w/2-pod[1]/2)
            g.box('Sealed drive pod',ORANGE,(x,y*.91,.44),pod)
            g.tank('Ribbed tread',BLACK,(x,y,.29),.29,pod[1],(90,0,0))
            g.tank('Wheel face',AL,(x,y+yy*.38*pod[1],.29),.19,.09,(90,0,0))
    hopper=dims('Al hopper');hd=hopper[2]
    g.box('Hopper bottom',STEEL,(-.25,0,.86),(hopper[0],hopper[1],.07))
    for sign in (-1,1):
        g.box('Hopper wall',AL,(-.25,sign*hopper[1]*.46,1.16),(hopper[0],.055,hd),rot=(-sign*8,0,0))
        g.box('Hopper end',AL,(-.25+sign*hopper[0]*.48,0,1.16),(.045,hopper[1],hd))
    g.box('Electronics and battery',TEAL,(.66,0,1.05),dims('battery and sealed control drawer'))
    g.pipes('Sensor mast',STEEL,[(.35,-.32,.81),(.35,-.32,1.57),(.24,-.32,1.64)],.04)
    g.box('Survey head',WHITE,(.22,-.32,1.68),(.22,.24,.18))

def weigh_cradle(g,l,w,h):
    for x in (-.29*l,.29*l):
        for y in (-.27*w,.27*w):
            g.tank('Instrumented weight cell',TEAL,(x,y,.260*h),.075*w,.09*h)
            g.hoop('Flanged load foot',AL,(x,y,.239*h),.092*w,.030*h)
            for j in range(6):
                angle=j*pi/3
                g.tank('Cell flange fastener',STEEL,(x+.080*w*cos(angle),y+.080*w*sin(angle),.264*h),.012*w,.024*h,fine=True)
        g.box('Weighed transverse saddle',STEEL,(x,0,.325*h),(.105*l,.70*w,.039*h))
        for y in (-.16*w,.16*w):
            g.box('Compliant package pad',CER,(x,y,.351*h),(.084*l,.19*w,.014*h))
    for x in (-.40*l,.40*l):
        for y in (-.27*w,.27*w):
            g.box('Cradle stop bracket',ORANGE,(x,y,.34*h),(.076*l,.16*w,.18*h))
            g.rod('Captive tie pin',AL,(x-.053*l,y,.40*h),(x+.053*l,y,.40*h),.043*h)
    g.box('Cradle service cabinet',WHITE,(-.19*l,-.43*w,.36*h),(.20*l,.088*w,.23*h))
    for i in range(5):
        x=(-.264+i*.037)*l
        g.rod('Sealed instrument plug',STEEL,(x,-.47*w,.34*h),(x,-.49*w,.34*h),.018*w)
    g.box('Identity plate',BLACK,(-.19*l,-.478*w,.42*h),(.142*l,.015*w,.05*h))
    for j in range(5):
        g.box('Cradle indicator',WARN,((-.235+.022*j)*l,-.49*w,.42*h),(.014*l,.013*w,.017*h),fine=True)

def mobile(g,l,w,h,style):
    g.box('Mobility chassis',AL,(0,0,.42*h),(.70*l,.71*w,.32*h))
    for y in (-.43*w,.43*w):
        for x in (-.25*l,0,.25*l):
            g.tank('Cleated wheel',BLACK,(x,y,.23*h),.22*h,.13*w,(90,0,0))
            g.tank('Hub drive',AL,(x,y*1.085,.23*h),.12*h,.09*w,(90,0,0))
    g.box('Insulated control drawer',ORANGE,(.11*l,0,.65*h),(.41*l,.63*w,.21*h))
    if style==33:
        g.rod('Service crane',TEAL,(-.32*l,0,.59*h),(.44*l,0,.94*h),.085*h)
    else:
        g.box('Covered payload hopper',CLOTH,(0,0,.81*h),(.82*l,.88*w,.32*h),.18)
    g.tank('Survey mast',WHITE,(-.20*l,.20*w,.82*h),.056*w,.34*h)

def rack(g,l,w,h,style):
    footbed(g,l,w,h)
    g.box('Cabinet carcass',WHITE,(0,.035*w,.60*h),(.89*l,.83*w,.76*h),.11)
    for i in range(4):
        x=(-.305+.205*i)*l
        g.box('Removable cassette',STEEL,(x,-.398*w,.60*h),(.185*l,.065*w,.62*h),.055)
        g.box('Draw latch',AL,(x,-.452*w,.67*h),(.085*l,.055*w,.037*h))
        for j in range(4):
            g.box('Cooling slot',BLACK,(x,-.437*w,.39*h+j*.044*h),(.12*l,.013*w,.014*h),fine=True)
    g.box('Service identification rail',ORANGE,(0,-.407*w,.91*h),(.82*l,.035*w,.038*h))
    g.box('Feedthrough block',TEAL,(.34*l,.39*w,.65*h),(.14*l,.21*w,.26*h))

def portal(g,l,w,h):
    footbed(g,l,w,h)
    for y in (-.43*w,.43*w):
        for x in (-.42*l,.42*l):
            g.box('Portal upright',AL,(x,y,.56*h),(.053*l,.085*w,.82*h))
            g.box('Column guard',ORANGE,(x,y,.33*h),(.068*l,.106*w,.18*h))
        g.box('Box girder',STEEL,(0,y,.91*h),(.97*l,.09*w,.055*h))
        g.box('Lower gantry chord',STEEL,(0,y,.78*h),(.97*l,.085*w,.04*h))
        for j in range(6):
            a=(-.46+j*.153)*l
            g.rod('Girder web',AL,(a,y,.80*h),(a+.153*l,y,.89*h),.013*w)
    g.box('Moving transverse bridge',TEAL,(.15*l,0,.95*h),(.16*l,.955*w,.10*h))
    g.tank('Lift drum',ORANGE,(.15*l,0,.84*h),.075*h,.35*w,(90,0,0))
    for y in (-.115*w,.115*w):
        g.rod('Hoist line',STEEL,(.15*l,y,.83*h),(.15*l,y,.696*h),.008*w)
    for s in (-1,1):
        y=s*.43*w
        g.box('Crane end truck',AL,(.15*l,y,.92*h),(.23*l,.135*w,.105*h))
        for j in (-1,1):
            x=(.15+j*.074)*l
            g.rod('Flanged truck wheel',BLACK,(x,y-.058*w,.845*h),(x,y+.058*w,.845*h),.050*h)
            g.tank('Wheel hub cover',ORANGE,(x,y+s*.060*w,.845*h),.030*h,.030*w,(90,0,0))
        for j in range(5):
            x=(-.43+.21*j)*l
            g.box('Chord splice',AL,(x,y*1.10,.91*h),(.04*l,.014*w,.067*h),.14)
    g.tank('Geared hoist motor',STEEL,(.15*l,-.20*w,.80*h),.076*h,.17*w,(90,0,0))
    for j in range(8):
        g.hoop('Motor cooling fin',AL,(.15*l,(-.26+j*.018)*w,.80*h),.079*h,.009*w,(90,0,0),fine=True)
    for i in range(9):
        g.hoop('Cable drum groove',BLACK,(.15*l,(-.14+i*.037)*w,.84*h),.077*h,.012*w,(90,0,0),fine=True)
    for x in (-.42*l,.42*l):
        for y in (-.43*w,.43*w):
            g.box('Base gusset',STEEL,(x,y,.265*h),(.13*l,.14*w,.07*h))
            for xx in (-.045*l,.045*l):
                g.tank('Anchor bolt',AL,(x+xx,y,.313*h),.014*w,.025*h,fine=True)
    g.box('Lifting yoke',WARN,(.15*l,0,.694*h),(.24*l,.47*w,.043*h))

def hall(g,l,w,h):
    g.group='deck'
    g.box('Levelling deck',DECK,(0,0,.025*h),(l,w,.05*h))
    for i in range(10):
        g.box('Deck inset',AL,((i-4.5)*l/10,0,.056*h),(.091*l,.95*w,.017*h),fine=True)
    g.group='structure'
    for y in (-.48*w,.48*w):
        for i in range(5):
            x=(i-2)*.24*l
            g.box('Square portal post',AL,(x,y,.40*h),(.016*l,.025*w,.76*h))
            if i<4:
                g.rod('Cross-brace',STEEL,(x,y,.10*h),(x+.24*l,y,.75*h),.009*w)
        g.box('Eave girder',TEAL,(0,y,.74*h),(.99*l,.035*w,.055*h))
    g.group='skins'
    for s in (-1,1):
        for i in range(4):
            g.box('Side dust screen',CLOTH,((i-1.5)*.240*l,s*.469*w,.44*h),(.231*l,.015*w,.48*h))
    g.group='roof'
    rise=.17*h; run=.49*w
    for s in (-1,1):
        for i in range(6):
            g.box('Removable roof cassette',WHITE if i%3 else CLOTH,((i-2.5)*l/6,s*.244*w,.86*h),(l*.163,hypot(run,rise),h*.045),.035,rot=(-s*degrees(atan2(rise,run)),0,0))
        for i in range(7):
            x=(i-3)*l*.162
            g.rod('Roof bow',STEEL,(x,0,.98*h),(x,s*.49*w,.81*h),.009*w)
    g.box('Ridge cover',AL,(0,0,.97*h),(.99*l,.065*w,.045*h))
    g.group='body'

def wing(g,l,w,h,solar):
    g.box('Perimeter frame',AL,(0,0,.35*h),(l,w,.70*h))
    cols,rows=(10,5) if solar else (6,4)
    for i in range(cols):
        for j in range(rows):
            g.box('Laminated cell string' if solar else 'Emissive face tile',(PV if (i+j)%3 else BLUE) if solar else CER,
                  (((i+.5)/cols-.5)*l,((j+.5)/rows-.5)*w,.83*h),(.97*l/cols,.97*w/rows,.32*h),.012,fine=True)
    for s in (-1,1):
        g.box('Rear stiffener',STEEL,(s*.30*l,0,.26*h),(.022*l,.92*w,.52*h))
    if not solar:
        g.rod('Edge header',TEAL,(-.48*l,-.493*w,.66*h),(.48*l,-.493*w,.66*h),.34*h)

def build(i):
    g=Model(); l,w,h=ROWS[i]['envelope_m']
    if i in (32,35): hall(g,l,w,h)
    elif i==0: digger(g,l,w,h)
    elif i in (1,33): mobile(g,l,w,h,i)
    elif i==5: furnace(g,l,w,h)
    elif i==10: strip_line(g,l,w,h)
    elif i in (4,8,9,11,15,18,27,31): tankline(g,l,w,h,i)
    elif i in (7,10,12,13,14,16,19,20,29,37): press(g,l,w,h,i)
    elif i in (17,36):
        portal(g,l,w,h)
        if i==36:weigh_cradle(g,l,w,h)
    elif i in (21,25,26): wing(g,l,w,h,i==21)
    elif i in (2,3):
        footbed(g,l,w,h)
        g.turn('Hopper and throat',AL,(0,0,.58*h),[(.12*w,-.25*h),(.47*w,.28*h),(.42*w,.28*h),(.09*w,-.25*h)])
        g.box('Crusher drive',ORANGE,(.34*l,0,.42*h),(.23*l,.65*w,.31*h))
        for j in range(5):
            g.rod('Screen bar',STEEL,(-.28*w,(j-2)*.12*w,.80*h),(.28*w,(j-2)*.12*w,.80*h),.017*w)
    elif i==24:
        for y in (-.26*w,.26*w): g.rod('Insulated conductor',BLACK,(-l/2,y,h*.5),(l/2,y,h*.5),.23*w)
    elif i==28:
        g.box('Low absorptance baffle',WHITE,(0,0,.64*h),(l,w,.34*h))
        for s in (-1,1):g.rod('Stiffening manifold',AL,(-.49*l,s*.47*w,.28*h),(.49*l,s*.47*w,.28*h),h*.25)
    elif i==34:
        g.box('Anchor foot',STONE,(0,0,.22*h),(l,w,.44*h))
        g.rod('Survey stud',AL,(0,0,.44*h),(0,0,h),w*.11)
    elif i==39:
        g.box('Vault liner floor',GOLD,(0,0,.035*h),(l,w,.07*h))
        g.box('Vault liner rear',GOLD,(0,.47*w,.5*h),(l,.06*w,h))
        g.box('Vault liner end',GOLD,(-.48*l,0,.5*h),(.04*l,w,h))
        for j in range(5):
            g.rod('Charge and spreader pipe',TEAL,(-.42*l,(j-2)*.16*w,.11*h),(.45*l,(j-2)*.16*w,.11*h),.022*w)
    else:rack(g,l,w,h,i)
    if i in (4,8,11,15,18,27,31):
        radius=min(w*.31,h*.28)
        for s in (-1,1):
            for j in range(10):
                t=2*pi*j/10
                g.tank('Flange bolt',AL,(s*.38*l,.05*w+radius*.96*cos(t),.52*h+radius*.96*sin(t)),radius*.075,.04*l,(0,90,0),fine=True)
        for j in range(7):
            g.hoop('Chamber stiffener',AL,((-.18+.06*j)*l,.05*w,.52*h),radius*1.012,.014*l,(0,90,0),fine=True)
    if i in (5,7,8,10,11,12,16,27,29,30,31,36,37):
        for y in [-.475*w,.475*w]:
            for x in [-.44*l,.44*l]:
                g.box('Skid identification plate',BLACK,(x,y,.215*h),(.08*l,.034*w,.06*h))
    return g

def package(l,w,h):
    g=Model()
    g.box('Cassette isolation pallet',STEEL,(0,0,.08*h),(l,w,.16*h))
    for i in range(9):
        g.box('Folded array subpanel',PV if i%2 else BLUE,(0,0,(.22+i*.073)*h),(.94*l,.92*w,.060*h))
        g.box('Panel edge protector',AL,(0,-.47*w,(.22+i*.073)*h),(.93*l,.035*w,.028*h))
    for x in (-.34*l,.34*l):
        g.box('Transport strap',GOLD,(x,0,.91*h),(.095*l,.97*w,.055*h))
        for s in (-1,1):g.box('Tie and release fitting',ORANGE,(x,s*.48*w,.52*h),(.075*l,.04*w,.78*h))
    for x in (-.34*l,.34*l):
        for s in (-1,1):
            g.box('Strap tensioner',STEEL,(x,s*.494*w,.64*h),(.093*l,.04*w,.18*h))
            g.rod('Buckle pivot pin',AL,(x-.048*l,s*.515*w,.68*h),(x+.048*l,s*.515*w,.68*h),.026*h)
    for j in range(8):
        g.box('Fold cover cell delineation',AL,((-.40+.115*j)*l,0,.842*h),(.006*l,.91*w,.012*h),fine=True)
    return g

def facility(row):
    line=next(s for s in SITE_SPEC.splitlines() if s.startswith('| '+row+' |'))
    return [tuple(map(float,m)) for m in re.findall(r'\((-?\d+),\s*(-?\d+)\)',line)]

def pv_axis_height():
    # Lower tip at full travel needs clearance on a graded pad.
    return .5*ROWS[21]['envelope_m'][0]+.36

def site():
    halls=[facility(k)[0] for k in ['Covered mill and volatile hall','Electrolysis hall','Refining/casting hall','Web and mechanical fabrication hall','Assembly and test hall','Repair/control hall']]
    cargo=facility('Cargo halls'); mine=facility('Two mine cuts')
    rad=facility('Radiator field'); vault=facility('Survival vault')[0]
    pf=next(s for s in SPEC.splitlines() if s.startswith('| PV field |'))
    sectors=[(s*float(x),float(y)) for x,y in re.findall(r'\(±(\d+),(-\d+)\)',pf) for s in (-1,1)]
    pitch=float(re.search(r'(\d+) m center pitch',pf)[1])
    positions={}
    def add(i, coords): positions[i]=[tuple(p) for p in coords]
    def pair(i,c,dx=0,dy=0,sep=3.5):
        add(i,[(c[0]+dx,c[1]+dy+s*sep/2,0) for s in (-1,1)])
    add(32,[(*c,0) for c in halls]);add(35,[(*c,0) for c in cargo])
    add(0,[(x,y+10,0) for x,y in mine]);add(1,[(-188+j*8,87,0) for j in range(3)])
    for i,c,dx,dy in [(2,halls[0],-4,0),(3,halls[0],-.9,0),(4,halls[0],2.6,0),(5,halls[1],-2.1,0),(6,halls[1],2.0,0),(7,halls[2],-3.6,0),(8,halls[2],-.2,0),(9,halls[2],3.2,0),(10,halls[3],-3.6,0),(11,halls[3],1.2,0),(12,halls[3],5.3,0),(13,halls[3],-2.5,6.5),(14,halls[3],2,6.5),(15,halls[4],-7.2,0),(16,halls[4],.7,0),(17,halls[4],0,0),(19,halls[4],5.5,6.5),(20,halls[4],4.6,0),(29,halls[5],-2,0),(30,halls[5],2,0)]:
        pair(i,c,dx,dy)
    add(18,[(*[halls[4][0]-2.7,halls[4][1]+7],0)])
    add(21,[(x+(a-2)*pitch,y+(b-1.5)*pitch,pv_axis_height(),0,51,0) for x,y in sectors for a in range(5) for b in range(4)])
    add(22,[(x-8+16*a,y,0) for x,y in sectors for a in range(2)])
    add(23,[(vault[0]+4.8,vault[1]-5+j*1.3,0) for j in range(8)])
    add(24,[(-150+50*(j%5),55+2*(j//5),0) for j in range(10)])
    for i,(x,y),cols in [(25,rad[0],8),(26,rad[1],5)]:
        n=ROWS[i]['count']; add(i,[(x+(j%cols-(cols-1)/2)*8.5,y+(j//cols-(n/cols-1)/2)*8,1) for j in range(n)])
    add(27,[(x-2+4*a,y-23,0) for x,y in rad for a in range(2)])
    add(28,[(x+(j-1)*13,y-30,1.1) for x,y in rad for j in range(3)])
    add(31,[(halls[5][0]+6,halls[5][1]+5+j*3,0) for j in range(3)])
    add(33,[(28,31,0),(70,87,0)])
    add(34,[(-120+12*j,69,0) for j in range(20)])
    add(36,[(x-2,y,0) for x,y in cargo]);add(37,[(cargo[0][0]+3,80,0),(cargo[1][0]+3,80,0),(102,80,0)])
    add(38,[(halls[5][0]-6+j*2.8,70,0) for j in range(7)])
    add(39,[(*vault,-1.65)])
    for i,r in enumerate(ROWS):assert len(positions[i])==r['count'],r
    return positions
