"""Build123d service station. All dimensions in mm. Local x follows the Ø40 perimeter boom."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import COLLECTOR
sys.path.insert(0,str(COLLECTOR))
from core import Group, pose, slab, ann, cone, trace, along, part, parts, groups, loc
from build123d import Wire, Face, Solid, Edge, Plane
import numpy as np
import math

def gusset():
    # Triangular shear web with lightening eye.
    outer=Wire.make_polygon([(-50,-22,0),(50,-22,0),(0,32,0)],close=True)
    face=Face(outer,[Wire.make_circle(8)])
    return Solid.extrude(face,(0,0,3)),(100*54/2-math.pi*8**2)*3

def catenary():
    # Shop section: 9.6 m chord, 180 mm sag. Sweep the cable about its unloaded datum.
    from scipy.optimize import brentq
    h=4800.; sag=180.
    a=brentq(lambda t:t*(math.cosh(h/t)-1)-sag,1000.,1e6)
    pts=[(x,0,a*(math.cosh(x/a)-math.cosh(h/a))) for x in np.linspace(-h,h,33)]
    e=Edge.make_spline(pts); p=Plane(origin=pts[0],z_dir=e.tangent_at(0))
    return Solid.sweep(Face(Wire.make_circle(.65,p)),Wire([e])), math.pi*.65**2*2*a*math.sinh(h/a)

def coupling():
    g=Group('Compliant capture head','edge joint')
    g.put('base','Capture flange with four relieved corners','Ti',slab(104,90,6,12),pose())
    # Local Z points across the slot. The cable-side male cone nests in the female taper.
    g.put('bell','Conical guide bell','Ti',cone(24,42,48,2),pose(z=27),to='base')
    g.put('nose','Cable terminal alignment cone','Al',cone(22,40,48,3),pose(z=27),to='bell')
    g.put('cap','Swaged terminal shoulder','Ti',ann(40,4),pose(z=53),to='nose')
    g.put('bush','Compliant terminal bushing','PI',ann(16,18,6),pose(z=64),to='cap')
    g.put('pin','Tether termination spindle','steel',ann(5.9,34),pose(z=72),to='bush')
    for sign in (-1,1):
        for j,y in enumerate((-6,6)):
            g.put(f'cheek{sign}{j}','Latch pivot cheek','Ti',slab(10,64,4,3,((0,23.5,6.2),)),pose(x=sign*45,y=y,z=35,rx=90),to='base')
        g.rod(f'axle{sign}','Captive latch pivot','steel',(sign*45,-11,58.5),(sign*45,11,58.5),3,to=f'cheek{sign}0')
        g.put(f'hook{sign}','Latch jaw with pivot bore','Ti',slab(20,7,6,1,((sign*4,0,6.2),)),pose(x=sign*41,z=58.5,rx=90),to=f'axle{sign}')
        g.link(f'hook{sign}','cap','axial retaining shoulder')
    return g

def trolley():
    g=Group('Captive repair carriage','repair carriage')
    g.put('pan','Pocketed carriage bed','Al',slab(620,304,10,22,(),((0,0,400,180),)),pose(z=78))
    for i,x in enumerate((-235,235)):
        g.rod(f'shaft{i}','Bogie through axle','steel',(x,-149,33),(x,149,33),8)
        for j,y in enumerate((-122,122)):
            g.put(f'wheel{i}{j}','Rail roller with axle bore','steel',ann(33,20,8.1),pose(x=x,y=y,z=33,rx=90),to=f'shaft{i}')
            g.put(f'fork{i}{j}','Roller support cheek','Al',slab(44,56,6,6,((0,-14,16.2),)),pose(x=x,y=y+(-15 if j==0 else 15),z=47,rx=90),to=f'shaft{i}')
            g.link(f'fork{i}{j}','pan','bed support')
            # A separate keeper catches reverse loading; leave 0.4 mm at the far rail surface.
            side=-1 if j==0 else 1
            g.put(f'keeper{i}{j}','Reverse-load keeper roller','steel',ann(12,16,4.1),pose(x=x,y=y,z=-36.4,rx=90))
            g.rod(f'keeperpin{i}{j}','Keeper roller axle','steel',(x,y-side*10,-36.4),(x,y+side*31,-36.4),4,to=f'keeper{i}{j}')
            g.put(f'keeperarm{i}{j}','Rounded keeper arm','Ti',slab(22,118,5,5,((0,-50.4,8.2),)),pose(x=x,y=y+side*29,z=14,rx=90),to=f'keeperpin{i}{j}')
            g.link(f'keeperarm{i}{j}','pan','keeper arm root')
    # Spent foil transfers between opposed mandrels. Hollow drums and rounded covers expose the web path.
    for i,x in enumerate((-165,165)):
        for sign in (-1,1):
            g.put(f'stand{i}{sign}','Rewind bearing pedestal','Al',slab(65,92,6,8,((0,22,16.2),)),pose(x=x,y=sign*120,z=129,rx=90),to='pan')
        g.rod(f'spindle{i}','Winding mandrel spindle','steel',(x,-137,151),(x,137,151),8,to=f'stand{i}1')
        g.rod(f'drum{i}','Vacuum recovery drum','Al',(x,-111,151),(x,111,151),49,2,to=None)
        for s in (-1,1):
            g.put(f'flange{i}{s}','Spool end flange','Al',ann(56,3,8),pose(x=x,y=s*112.5,z=151,rx=90),to=f'drum{i}')
            g.link(f'flange{i}{s}',f'spindle{i}','drive')
    g.put('head','Slotted stripping head','Ti',slab(70,300,9,7,(),((0,0,9,220),)),pose(z=87.5),to='pan')
    g.put('port','Capture manifold port','steel',ann(16,35,10),pose(x=22,z=109.5),to='head')
    # Two half-width pickup manifolds meet above the stripping shoe. They form the 10 m swath.
    for j,s in enumerate((-1,1)):
        g.rod(f'collector{j}','Five metre pickup manifold','Al',(0,s*130,92),(0,s*5000,92),19,1.2,to='head')
        for k in range(5):
            y=s*(600+970*k)
            g.put(f'lips{j}{k}','Twin-lip recovery shoe','Ti',slab(66,950,3,12,(),((0,0,12,910),)),pose(y=y,z=73),to=f'collector{j}')
        g.put(f'eye{j}','Pickup stay terminal eye','Ti',ann(14,6,8.1),pose(x=165,y=s*129,z=151,rx=90),to='spindle1')
        g.rod(f'stay{j}','Pickup head tension stay','aramid',(165,s*129,165),(0,s*4980,103),2,to=f'eye{j}')
        g.link(f'stay{j}',f'collector{j}','tip bracing')
    # Two removable, shielded process packs. The weighed payload allowance is carried separately.
    for j,x in enumerate((-279,279)):
        g.put(f'pump{j}','Recovery pump casing','steel',ann(41,112,34),pose(x=x,z=139),to='pan')
        g.put(f'cover{j}','Pump service cover','Ti',ann(41,5,12),pose(x=x,z=197.5),to=f'pump{j}')
    return g

def station():
    edge=coupling(); cart=trolley()
    g=Group('Tapered perimeter service truss','service truss')
    for i,x in enumerate((-4800,-2400,0,2400,4800)):
        # Paired top chords diverge from the lower compression member at the docking node.
        depth=(95,170,240,170,95)[i]
        g.put(f'saddle{i}','Bonded perimeter sleeve','Al',ann(23,96,20),pose(x=x,ry=90))
        for j,s in enumerate((-1,1)):
            g.rod(f'post{i}{j}',f'Splayed rail strut station {abs(i-2)}','CFRP',(x,0,-21),(x,s*122,-depth),10,.6,to=f'saddle{i}')
            g.put(f'web{i}{j}','Pierced triangular node gusset','Ti',gusset(),pose(x=x,y=s*122,z=-depth,rx=90),to=f'post{i}{j}')
            g.rod(f'riser{i}{j}',f'Rail shoe riser {depth}','Al',(x,s*122,-depth),(x,s*122,-254),8,1,to=f'web{i}{j}')
            if i<4:
                end_depth=(95,170,240,170,95)[i+1]
                g.rod(f'chord{i}{j}',f'Tapered lattice chord {abs(end_depth-depth)}','CFRP',(x,s*122,-depth),(x+2400,s*122,-end_depth),8,.5,to=f'web{i}{j}')
                g.rod(f'diag{i}{j}',f'Lattice diagonal {end_depth}','aramid',(x,0,-21),(x+2400,s*122,-end_depth),1,to=f'saddle{i}')
            if i in (0,4):
                g.put(f'swage{i}{j}','Cable end crimp sleeve','Ti',ann(3,22,.65),pose(x=x,y=s*122,z=-depth,ry=90),to=f'web{i}{j}')
    for j,s in enumerate((-1,1)):
        g.rod(f'rail{j}','Carriage running rail','CFRP',(-4800,s*122,-266),(4800,s*122,-266),12,1,to=f'riser2{j}')
        g.put(f'cord{j}','Catenary edge lacing','aramid',catenary(),pose(y=s*122,z=-95),to=f'swage0{j}')
        g.link(f'cord{j}',f'swage4{j}','end termination')
    # Triangulated outrigger transfers the cable-terminal reaction to two separate clamp stations.
    for i,x in enumerate((-2400,2400)):
        g.rod(f'yoke{i}','Tapered outrigger arm','CFRP',(x,15,0),(0,550,0),14,.7,to=f'saddle{1+i*2}')
    g.add('joint',edge,pose(y=550,rx=-90),to='yoke0',via='base')
    g.add('carriage',cart,pose(z=-278,ry=180),to='rail0',via='wheel00',role='rolling contact')
    for i in range(2):
        for j in range(2):
            g.link(f'carriage/wheel{i}{j}',f'rail{j}','rolling contact')
            g.link(f'carriage/keeper{i}{j}',f'rail{j}','reverse-load keeper clearance')
    # Edge metrology looks inboard across the optical grid. The gauge bonds to the central web.
    g.put('target','Laser survey target bezel','Al',ann(20,6,13),pose(z=24),to='saddle2')
    g.put('glass','Metrology retroreflector insert','glass',ann(13,6),pose(z=24),to='target')
    g.put('sun','Four quadrant sun sensor carrier','FR4',slab(34,28,2,3),pose(x=33,z=23),to='saddle2')
    for i in range(4):
        g.put(f'diode{i}','Sun sensor photodiode','silicon',slab(8,7,.6),pose(x=33+(-5,5)[i%2],y=(-4.5,4.5)[i//2],z=24.3),to='sun')
    g.put('gauge','Bonded strain gauge foil','Cu',slab(18,7,.04),pose(x=0,y=-122.02,z=-250,rx=90),to='web20')
    path=((38.,10.,23.),(38.,28.,23.),(42.,28.,0.),(42.,28.,-230.),(10.,-122.,-251.))
    g.put('lead','Shielded gauge and sensor loom','PI',trace(path,1.2,4),to='sun')
    for i in range(4):
        for j in range(2):
            g.link(f'chord{i}{j}',f'web{i+1}{j}','tapered chord termination')
            g.link(f'riser{i}{j}',f'rail{j}','rail socket')
    g.link('joint/base','yoke1','outrigger flange')
    return g
