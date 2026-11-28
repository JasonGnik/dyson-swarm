"""Run C dimensioned delta to the Run A stock library. Lengths here in mm."""
from functools import lru_cache
import math
import hardware as h

# Controlled section shared with the hydraulic model (SI).
PAIRS_PER_WING = 320
LENGTH_M = 400.
TUBE_R_M = .060
WALL_M = .0012
HEADER_R_M = .720
HEADER_WALL_M = .016
TRUNK_R_M = .90
TRUNK_WALL_M = .022
HEADER_DZ_M = 2.5
PITCH_M = 1.5
COIL_INNER_M = 4.30
COIL_OUTER_M = 4.54
RESTRAINT_OUTER_M = 4.96
COIL_LENGTH_M = 10.8


@lru_cache(None)
def spool():
    # Eight drilled sockets on a replaceable 12 m section. Bore subtraction
    # uses an independent cylindrical-shell integration for the stock ledger.
    from scipy.integrate import quad
    from build123d import Solid, Plane
    ro = HEADER_R_M * 1000
    ri = ro - HEADER_WALL_M * 1000
    tube = TUBE_R_M * 1000
    section, volume = h.ann(ro, 12000, ri)
    for j in range(8):
        z = (j - 3.5) * 1500
        cutter = Solid.make_cylinder(tube, ro, Plane(origin=(0,0,z), z_dir=(0,1,0)))
        section = section - cutter
    one = quad(lambda x: 4*math.sqrt(tube*tube-x*x) *
               (math.sqrt(ro*ro-x*x)-math.sqrt(ri*ri-x*x)), 0, tube)[0]
    return section, volume - 8*one


@lru_cache(None)
def radiator():
    g = h.Group('Twin manifold lithium hairpin radiator', 'hot radiator')
    for k in range(40):
        for circuit,z in [('supply',0), ('return',2500)]:
            key = 'header' if k == 20 and circuit == 'supply' else f'{circuit}{k}'
            g.put(key, 'Eight socket refractory header spool', 'Mo', spool(),
                  h.pose((k-19.5)*12000, 0, z, ry=90))
            if k:
                prev = 'header' if k == 21 and circuit == 'supply' else f'{circuit}{k-1}'
                g.link(key, prev, 'pressure splice')
            if k in (0,39):
                g.put(key+'-end', 'Lithium header terminal cap', 'Mo', h.ann(720,32),
                      h.pose((-1 if k == 0 else 1)*240016,0,z,ry=90),key,'fluid seal')
    r = 1000*TUBE_R_M
    # Straight legs and two 0.9 m mandrel bends. Both ends protrude 30 mm into their sockets.
    recipe = h.trace(((0,690,0),(0,400000,0),(0,400000,2500),(0,690,2500)),
                     r,900,r-1000*WALL_M)
    for j in range(PAIRS_PER_WING):
        k = j//8
        key = f'hairpin{j}'
        g.put(key, 'Directly wetted radiating U tube', 'Mo', recipe,
              h.pose(x=(j-159.5)*1500), 'header' if k==20 else f'supply{k}', 'thermal saddle')
        g.link(key, f'return{k}', 'liquid return')
    # Sliding rails intercept transverse gravity loads every 80 m. Tension stays
    # lead to root masts at each 24 m header station.
    for j,y in enumerate((80000,160000,240000,320000,397000)):
        rail=f'slider{j}'
        g.rod(rail, 'Sliding refractory tube support rail','CC',(-240000,y,-310),(240000,y,-310),250,6)
        for i in range(PAIRS_PER_WING):
            g.link(rail,f'hairpin{i}','sliding thermal support')
        for i in range(20):
            x=(i-9.5)*24000
            mast=f'mast{i}'
            if j==0:
                port=f'supply{2*i+1}'
                g.rod(mast,'Tension stay root mast','CC',(x,0,650),(x,0,32000),220,12,port,'wing root')
            tie=f'stay{j}-{i}'
            g.rod(tie,f'Tension stay to rail {j+1}','CC',(x,0,32000),(x,y,-310),55,8,mast,'wing stay')
            g.link(tie,rail,'wing stay')
    return g


def converter(g):
    # The old internal tungsten is retained as a photon/neutron interception liner.
    for i in range(5):
        z=(i-2)*1450
        g.put(f'isolator{i}', 'Direct converter ceramic stand-off annulus','ceramic',
              h.ann(3928,180,3820),h.pose(z=z), 'liner','dielectric support')
        g.put(f'pickup{i}', f'Graded traveling-wave pickup electrode {i+1}','Mo',
              h.ann(3820,220,3750+i*10),h.pose(z=z),f'isolator{i}','charge collection')
    g.put('bias', 'Continuous high field winding pack','REBCO',
          h.ann(4540,10800,4300),to='field2',role='field restraint')
    g.put('hoop','Composite magnet overband','CC',
          h.ann(4960,10800,4540),to='bias',role='hoop restraint')
    for sign in (-1,1):
        g.put('endtie'+str(sign),'Reinforced magnet end ring','CC',
              h.ann(4960,160,4020),h.pose(z=sign*5480),'hoop','end load')
    return g


def guide(g):
    # Carry the full ram load on a conservative pinned Euler screen, including
    # the narrower first three stages of the retained Run A winding stack.
    for i,(r0,r1) in enumerate(zip((3140,7200,13800),(7200,13800,22000))):
        for j in range(8):
            a=h.polar(r0+165,j,8)
            b=h.polar(r1+165,j,8)
            key=f'lower-spar{i}-{j}'
            g.rod(key,f'Throat compression spar {i+1}','CC',
                  (*a,i*26000/3),(*b,(i+1)*26000/3),220,12,f'ring{i}-cover','field frame')
            g.link(key,f'ring{i+1}-cover','field frame')
    last_r,last_z,last=22000,26000,'ring3-cover'
    for r,z in [(50000,52000),(105000,114000),(201000,230000)]:
        key=f'guide{r}'
        g.put(key,f'Flux funnel {r//1000} m winding pack','REBCO',
              h.ann(r+60,165,r),h.pose(z=z))
        band=key+'-band'
        g.put(band,f'Flux funnel {r//1000} m hoop band','CC',h.ann(r+72,165,r+60),
              h.pose(z=z),key,'winding seat')
        for j in range(8):
            x0,y0=h.polar(last_r+(164 if last=='ring3-cover' else 65),j,8)
            x1,y1=h.polar(r+65,j,8)
            tie=key+f'-tie{j}'
            g.rod(tie,f'Flux funnel {r//1000} m conical tie','CC',
                  (x0,y0,last_z),(x1,y1,z),750,20,last,'field frame')
            g.link(tie,band,'field frame')
        last_r,last_z,last=r,z,band


def wet_blanket(g):
    # Coolant passes between 0.30 mm absorber sleeves. End distributors join
    # each sleeve to the outer pressure barrel; internal branch drillings and
    # external radiation shields are allocated in the balance-of-plant mass.
    g.put('blanket','Lithium sleeve distributor end ring','Mo',h.ann(3986,80,3927.7),
          h.pose(z=-5850),to='shell',role='converter seat')
    g.put('end-header','Lithium sleeve distributor end ring','Mo',h.ann(3986,80,3927.7),
          h.pose(z=5850),to='shell',role='converter seat')
    for j in range(12):
        r=3928+4.8*j
        key='liner' if j==0 else f'absorber{j}'
        g.put(key,f'Wetted tungsten absorber sleeve {j+1}','tungsten',
              h.ann(r+.3,11620,r),to='blanket',role='thermal')
        g.link(key,'end-header','fluid header')
