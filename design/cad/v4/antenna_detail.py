"""ILLUSTRATIVE concept detail, not sized by calcs. Metres. Sun is on -Z."""
from pathlib import Path
import math
import numpy as np
from antenna_export import Model,I,pose,write_glb
from v4_params import ledger
L=ledger('engine/alfven_antenna/out/results.json'); A=L['article']; H=L['hardware']
PORT=ledger('engine/alfven_antenna/out/engine_interface.json')
WORK=Path('/tmp/cad1-review/assets')
SEP=A['separation_m']; R=A['contact_radius_m']; NS=A['spokes_per_end']; NH=A['heads_per_spoke']
BAY=20.; DEPTH=100.; CHORD_R=.4 # antenna REPORT.md deployment and mechanical loading
def hexbolt(m,x,y,z,r):
 m.rod((x,y,z),(x,y,z+r*.7),r,'Captive hex stud','silver',False,6)
def panel(m,x,y,z,w,h):
 m.box((x,y,z),(w,h,.30),'Segmented carbon foam shield core','graphite')
 m.box((x,y,z-.19),(w*.994,h*.992,.10),'Sunward white ceramic coat on C/C','ivory',False)
 m.box((x,y,z+.18),(w*.984,h*.98,.095),'C/C rear facesheet','carbon',False)
 for xx in (-.42*w,.42*w):
  for yy in (-.40*h,.40*h):hexbolt(m,x+xx,y+yy,z+.22,.11)
def service(m):
 # Rear-side deck. Coordinates local to removable module on spine.
 m.group='Cold deck mounting and segmented shield'
 w=math.sqrt(H['radiator_m2']/1.6); length=1.6*w
 for i in range(6):
  for j in range(4):panel(m,(i-2.5)*6.0,(j-1.5)*5.6,0,5.95,5.55)
 for y in [-10.35,10.35]:
  for i in range(5):
   x=-15+6*i
   m.rod((x,y,.3),(x+6,y,2.15),.17,'Rear tie diagonal','silver',False)
  m.box((0,y,1.9),(33,.28,.30),'Cold deck perimeter longeron','silver')
 for x in (-15,0,15):
  for y in (-8,8):
   m.rod((x,y,.2),(x,y,2.15),.32,'Alumina standoff','ivory')
   for z in (.38,1.68):m.ring((x,y,z),.28,.48,.20,'Standoff lock collar','amber',False)
 for i in range(3):
  z=.52+i*.44
  for y in (-10.85,10.85):m.box((0,y,z),(35.0,.78,.12),'Rear baffle slat','graphite')
  for x in (-17.2,17.2):m.box((x,0,z),(.78,21,.12),'Baffle end slat','graphite')
 m.group='Cold deck radiator and pump'
 cx=-3.25; z=2.58; gap=.025; dx=length/9;dy=w/5
 for i in range(9):
  for j in range(5):
   x=cx+(i-4)*(dx+gap);y=(j-2)*(dy+gap)
   m.box((x,y,z),(dx,dy,.23),'One-sided radiator tile','warm' if (i+j)%3 else 'ceramic',True)
   for k in range(6):
    m.box((x+(k-2.5)*dx/6,y,z+.122),(.033,dy*.89,.017),'Radiator surface channel','silver',False)
 for y in [-w/2-.3,w/2+.3]:
  m.rod((cx-length/2,y,z),(cx+length/2,y,z),.24,'Pumped header','turquoise')
  for i in range(10):
   x=cx-length/2+i*dx
   m.box((x,y,z),(.21,.66,.59),'Split header saddle','graphite',False)
 m.group='Cold deck optical receiver and drive'
 sr=math.sqrt(H['receiver_m2']);rx=12.8
 m.box((rx,0,2.6),(sr+.54,sr+.54,.67),'InGaAsP receiver and coldplate','amber')
 for i in range(5):
  for j in range(5):
   m.box((rx+(i-2)*(sr/5+.024),(j-2)*(sr/5+.024),2.97),(sr/5,sr/5,.12),'Laser-PV tile','receiver' if (i+j)%3 else 'sapphire',True)
   for k in range(4):
    m.box((rx+(i-2)*(sr/5+.024)+(k-1.5)*.16,(j-2)*(sr/5+.024),3.036),(.018,.72,.013),'Receiver finger','silver',False)
 for sign in [-1,1]:
  y=sign*5.4
  m.box((rx,y,2.61),(4.8,3.48,1.08),'Isolated bipolar bridge enclosure','graphite')
  m.box((rx,y,3.20),(4.56,3.28,.18),'Converter access panel','amber')
  for k in range(8):m.box((rx+(k-3.5)*.51,y,3.36),(.14,2.85,.28),'Bridge cover stiffener','copper',False)
  for i in (-1,1):
   m.rod((rx+i*.62,sign*2.38,2.52),(rx+i*.62,sign*3.75,2.52),.15,'Isolated DC feed','copper')
  for x in [11.1,14.5]:
   hexbolt(m,x,y+1.5,3.32,.13)
  m.rod((9.8,sign*8.39,2.58),(rx,sign*8.39,2.58),.28,'Coolant crossover','turquoise')
  m.rod((rx,sign*8.39,2.58),(rx,y,2.58),.28,'Pump leg','turquoise')
  m.rod((rx-.55,sign*7.65,2.58),(rx+.55,sign*7.65,2.58),.56,'Canned pump housing','silver')
 # Two isolated sensor routes along the rear deck; ceramic saddles separate
 # low-level readout from the bipolar power bridge. All fittings illustrative.
 for side in (-1,1):
  y=side*2.34
  m.rod((rx-2.23,y,2.99),(rx+2.55,y,2.99),.078,'Optical monitor loom','turquoise')
  m.rod((rx+2.55,y,2.99),(rx+2.55,side*5.4,2.99),.078,'Protected loom turn','turquoise')
  for x in (rx-1.5,rx+.2,rx+1.9):
   m.box((x,y,2.88),(.18,.25,.23),'Insulating cable cleat','ivory',False)
def emitter(m,detail):
 # Gated head on one representative contact ribbon. Repeat envelope at every station.
 m.box((0,0,0),(3,2.85,.32),'Local shield and contactor foundation','carbon',detail)
 m.box((0,0,-.21),(3.04,2.9,.10),'Shield front skin','ivory',False)
 m.box((.35,0,.38),(1.62,1.73,.50),'Sector bias enclosure','amber',detail)
 m.ring((.35,0,.80),.27,.60,.36,'Gated LaB6 keeper','graphite',True,n=24)
 m.ring((.35,0,1.01),.20,.44,.15,'Floating keeper insulator','ivory',detail,n=24)
 m.ring((.35,0,1.12),.11,.31,.16,'LaB6 emitter orifice','copper',detail,n=20)
 if not detail:return
 for i in range(8):
  a=i*math.tau/8;hexbolt(m,.35+.70*math.cos(a),.70*math.sin(a),.65,.075)
 for y in [-.79,.79]:
  m.rod((-1.33,y,.35),(-.49,y,.35),.19,'Xenon valve barrel','silver')
  m.rod((-.50,y,.35),(-.50,.4*y,.56),.08,'Xe metering capillary','copper')
  for x in [-1.16,-.68]:m.box((x,y,.32),(.1,.52,.46),'Valve mounting strap','graphite',False)
 # Flexible metering leads land on the bias enclosure through ceramic glands.
 for y in (-.79,.79):
  m.rod((-.5,y*.4,.56),(-.26,y*.4,.56),.11,'Isolated feedthrough gland','ivory')
  m.box((-1.08,y*.64,.28),(.44,.30,.2),'Valve base lug','graphite')
def guide(m, x):
 # ILLUSTRATIVE split radial bearing with axial freedom. Coordinates are
 # local to the spine. The bore and conductor share an axis with clearance.
 from trimesh.transformations import rotation_matrix
 frame=m.frame.copy()
 rad=math.sqrt(A['spine_section_m2']/math.pi)
 m.frame=frame@pose((x,0,0))@rotation_matrix(math.pi/2,[0,1,0])
 for half in (0,math.pi):
  m.ring((0,0,0),rad+.010,.145,.78,'Split electrical isolator','ivory',
         True,half+.016,math.pi-.032,40)
  for axial in (-.31,.31):
   m.ring((0,0,axial),.145,.185,.090,'Split saddle strap','graphite',
          True,half+.016,math.pi-.032,36)
 m.frame=frame
 for offset in (-.31,.31):
  for y in (-.188,.188):
   m.box((x+offset,y,0),(.092,.099,.085),'Strap lug','silver')
   m.rod((x+offset,y,-.069),(x+offset,y,.069),.022,'Keeper stud','amber',True,6)
  m.box((x+offset,0,-.190),(.13,.38,.11),'Saddle shoe','graphite')
 m.box((x,0,-.274),(.84,.37,.065),'Brace clevis plate','silver')
 for y in (-.15,.15):
  m.rod((x,y,-.32),(x,y,-.21),.036,'Clevis bolt','amber',True,6)


def make(hero=False):
 m=Model()
 def truss(origin,angle,length,spine):
  m.frame=pose(origin,angle); halfwidth=3.0 if not hero else 19.
  d=DEPTH/2
  for y in (-halfwidth,halfwidth):
   for z in (-d,d):
    m.rod((0,y,z),(length,y,z),CHORD_R*(22 if hero else 1),'C/C continuous chord envelope','silver',True,8)
  # A single representative web plane on each side. The overview decimates bays.
  step=BAY*(10 if hero else 1)
  for i in range(int(round(length/step))):
   z=d*(1 if i%2==0 else -1)
   for y in [-halfwidth,halfwidth]:
    m.rod((i*step,y,z),((i+1)*step,y,-z),4.8 if hero else .19,'Alternating pin-ended web','carbon',False,5)
  section=A['spine_section_m2'] if spine else A['spoke_section_m2']
  m.rod((0,0,0),(length,0,0),math.sqrt(section/math.pi)*(300 if hero else 1),'W electrical conductor','copper',True,12)
  if spine:
   for i in range(1,40):
    x=i*length/40
    for y in (-halfwidth,halfwidth):
     m.rod((x,y,-d),(x,0,-.31),6 if hero else .14,'Sliding conductor support','ceramic',False,6)
    if not hero: guide(m,x)
   return
  ribbon_len=length/NH*.87
  ribbon_w=H['one_collector_m2']/NS/NH/ribbon_len
  for i in range(NH):
   x=(i+.5)*length/NH
   width=ribbon_w*(34 if hero else 1)
   m.box((x,0,d+.46),(ribbon_len,width,.0001 if not hero else 2),'Mo current collector ribbon','silver',True)
   for k in range(4):
    m.box((x+(k-1.5)*ribbon_len/4,0,d-.5),(ribbon_len/4-.35,1.20*width,.34),'Segmented C/C ribbon shield','ivory',k==0)
   m.box((x,width*.45,d+.49),(ribbon_len,.05 if not hero else 3,.07),'Floating collector bias rail','copper',False)
   m.frame=pose(origin,angle)@pose((x,0,d+.61))
   emitter(m,not hero and i==0)
   if not hero:
    m.rod((-.75,0,-d-.61),(-.75,0,-.38),.08,'Insulated sector feeder envelope','ceramic')
    m.rod((-.75,0,-.38),(-.75,0,.08),.18,'Sector feeder gland','amber')
   m.frame=pose(origin,angle)
 m.group='Spine and sliding supports';truss((-SEP/2,0,0),0,SEP,True)
 for end,s in [('A',-1),('B',1)]:
  for i in range(NS):
   m.group=f'Electrode {end} spoke {i+1:02}';truss((s*SEP/2,0,0),(i+.5)*math.tau/NS,R,False)
  m.frame=pose((s*SEP/2,0,0))
  m.ring((0,0,50),2.8 if not hero else 38,5.8 if not hero else 95,2.6 if not hero else 26,'Sector distribution collar','amber')
  m.rod((0,0,0),(0,0,50),.62 if not hero else 12,'Distribution riser envelope','ceramic')
 m.frame=pose((0,0,50.55));service(m)
 return m

def detail_assets():
 m=Model();m.group='Sliding guide detail';guide(m,0)
 radius=math.sqrt(A['spine_section_m2']/math.pi)
 m.rod((-.72,0,0),(.72,0,0),radius,'W spine cut ends','copper',True,48)
 write_glb(m.scene(),WORK/'antenna_guide.glb')
 m=Model();service(m);write_glb(m.scene(),WORK/'antenna_cold.glb')
 m=Model();m.group='Cathode and plumbing';emitter(m,True)
 for s in [-1,1]:
  m.box((s*2.50,0,-.11),(1.98,2.32,.18),'Electrically isolated collector foil, illustrated thick','silver')
  for i in range(9):
   m.box((s*2.50,(i-4)*.255,-.012),(1.91,.025,.017),'Collector support bead','graphite',False)
  for y in (-1.02,1.02):
   m.box((s*2.08,y,-.32),(3,.10,.14),'Insulated edge rail','copper')
   m.box((s*1.68,y,-.15),(.39,.27,.28),'Isolated clamp','ivory')
  for i in range(2):panel(m,s*(1.98+i*1.01),0,-.64,.99,2.75)
  for z in (-.51,-.35):m.box((s*2.5,-1.31,z),(2.0,.24,.05),'Collector rear baffle','carbon')
 write_glb(m.scene(),WORK/'antenna_emitter.glb')

def main():
 WORK.mkdir(parents=True,exist_ok=True)
 m=make(); m.export('antenna_v4','Optional Alfvén electric dipole',dict(configuration='optional research article - zero mission thrust',article=A,mass_items_kg=H['mass_kg'],total_kg=H['total_kg'],power_port=PORT,hardware=H,source='engine/alfven_antenna/out/results.json and REPORT.md',geometry='Nominal conductor cross-sections, 0.10 mm Mo ribbons, 24 clocked spokes and four heads per spoke at either end. STEP simplifies the repeating web, shield and cathode details. Chord geometry is an OD envelope; 4 mm wall enters engineering allocation. Contact disks are field overlays only. A hero-only representation enlarges the widths stated on the plate.'))
 del m
 write_glb(make(True).scene(),WORK/'antenna_hero.glb')
 detail_assets()
if __name__=='__main__':main()
