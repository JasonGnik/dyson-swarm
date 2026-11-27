"""ILLUSTRATIVE concept detail, not sized by calcs. Kilometres. V3 intake, envelope and material palette."""

from itertools import pairwise
from math import cos, pi, sin

import numpy as np

from v4_params import P, ledger

D = {key.removesuffix("_km"): float(value)
     for key, value in P["cad"]["engine_station"].items() if key.endswith("_km")}
ENGINE = P["engine"]

GAP = D["assembly_clearance"]
CORE = (-D["core_length"] / 2, D["core_length"] / 2)
SEP = (CORE[0] - GAP - D["separator_length"], CORE[0] - GAP)
INTAKE = (SEP[0] - GAP - D["collector_length"], SEP[0] - GAP)
RETURN = (SEP[0] - 2 * GAP - D["return_length"], SEP[0] - 2 * GAP)
NOZZLE = (CORE[1] + GAP, CORE[1] + GAP + D["nozzle_length"])
SPAN = NOZZLE[1] - RETURN[0]

# ILLUSTRATIVE concept detail, not sized by calcs.
INTAKE_COILS = 7
LINER_FLATS = 6
INTAKE_PETALS = 28
INTAKE_TRUSS_LINES = 16
SEPARATOR_STAGES = 3
CORE_COILS = 8
CORE_STAVES = 18
NOZZLE_COILS = 10
NOZZLE_RIBS = 12
RETURN_CELLS = 12
RADIATOR_AXIAL_BAYS = 6
RADIATOR_RADIAL_BAYS = 3
HEAT_PIPES_PER_BAY = 5
RADIATOR_Z = -3.35
RADIATOR_ROOT = D["core_diameter"] / 2 + 0.85
BERTH_DIAMETER = 0.16
SPINE_SECTIONS = (RETURN[0] + .55, RETURN[0] + 3.5, INTAKE[0] + .3,
                  INTAKE[1] - .25, SEP[1], CORE[0] + 3, 0,
                  CORE[1] - 1.3, NOZZLE[0] + 1)

# sRGB palette, metalness, roughness. Render materials add surface texture.
MATERIALS = {
    "Titanium truss": ("8eacc0", .72, .32),
    "Machined silver": ("b9c9d2", .76, .27),
    "Ceramic enamel": ("c9d2d7", .29, .32),
    "Blue cryostat": ("316b86", .56, .29),
    "Graphite composite": ("293640", .36, .35),
    "Copper / REBCO winding pack": ("cd783b", .76, .27),
    "Gold polyimide MLI": ("cda540", .69, .32),
    "Radiator ceramic": ("d5e2e7", .20, .37),
    "Heat-pipe header": ("294c60", .6, .31),
    "Service orange": ("d45b35", .25, .37),
    "Coolant alloy": ("74b4bc", .59, .28),
    "Optical glazing": ("164c64", .42, .20),
}


TI = "Titanium truss"
SILVER = "Machined silver"
WHITE = "Ceramic enamel"
BLUE = "Blue cryostat"
DARK = "Graphite composite"
COPPER = "Copper / REBCO winding pack"
GOLD = "Gold polyimide MLI"
PANEL = "Radiator ceramic"
HEADER = "Heat-pipe header"
ORANGE = "Service orange"
COOLANT = "Coolant alloy"
GLASS = "Optical glazing"


def polar(x, r, angle):
    return x, r * cos(angle), r * sin(angle)


def cycle(count, offset=0):
    return [offset + 2 * pi * i / count for i in range(count)]


# ILLUSTRATIVE concept detail, not sized by calcs.
# These subsystem layouts specify local dimensions and repeated features in km.
def intake_coil_centers():
    start, end = INTAKE
    front, aft = D["collector_outer_diameter"] / 2, D["collector_inner_diameter"] / 2
    return [(start + .16 + (end - start - .32) * t,
             aft + (front - aft - .35) * (1 - t) ** 1.26)
            for t in np.linspace(0, 1, INTAKE_COILS)]


def intake(assembly):
    assembly.group = "01 Magnetic intake"
    start, end = INTAKE
    front, aft = D["collector_outer_diameter"] / 2, D["collector_inner_diameter"] / 2
    centers = intake_coil_centers()
    for x, r in centers:
        assembly.ring(x, r - .19, r + .17, .25, "Annular cryostat jacket", BLUE)
        assembly.ring(x, r - .14, r + .19, .115, "Coil case band", DARK)
        for dx in (-.108, .108):
            assembly.hoop(x + dx, r + .086, .035, "Jacket flange bead", SILVER)
        for theta in cycle(INTAKE_TRUSS_LINES):
            assembly.box((x, r + .18, 0), (.27, .24, .25), "Cryostat support saddle", WHITE, theta)
    for theta in cycle(INTAKE_PETALS):
        assembly.sector([(start + .17, front - .59), (end - .16, aft - .23),
                     (end - .16, aft - .15), (start + .17, front - .51)],
                    360 / INTAKE_PETALS - .64, theta, "Plasma-facing liner petal", SILVER)
    angles = cycle(INTAKE_TRUSS_LINES)
    for i, theta in enumerate(angles):
        next_theta = angles[(i + 1) % len(angles)]
        rows = [(centers[j][0], centers[j][1] + .26) for j in (0, 3, len(centers) - 1)]
        for (x1, r1), (x2, r2) in pairwise(rows):
            p, q = polar(x1, r1, theta), polar(x2, r2, theta)
            assembly.rod(p, q, .125, "Collector longeron")
            assembly.rod(p, polar(x2, r2, next_theta), .088, "Collector diagonal")
        for x, r in rows:
            p, q = polar(x, r, theta), polar(x, r, next_theta)
            assembly.rod(p, q, .095, "Collector circumferential chord")
            assembly.node(p, .09, "Collector lattice node")
        y, z = cos(theta), sin(theta)
        assembly.rod((end - .15, aft * y, aft * z),
                 (SEP[0] + .21, 5.28 * y, 5.28 * z), .16, "Mixed-ion inlet support")
        if i % 4 == 0:
            assembly.duct([(start + .35, (front - .35) * y, (front - .35) * z),
                       (end - .08, (aft + .22) * y, (aft + .22) * z),
                       (SEP[0] + .32, 5.65 * y, 5.65 * z)], .16,
                      "Collector cryogenic supply", COOLANT)


E3=ledger('engine/station/out/station_mass_budget.json')
BAL=E3['reference']['balanced_electric']; FD=BAL['fault']; TH=E3['design']
RACK_R=6.9; NUM=FD['active_pairs']+FD['spare_returns']
HOSE_KM=.010 # E3 REPORT.md local pumped connections
def manifold(a):
    a.group='02 Mixed-ion manifold and bypass'
    for x in (SEP[0]+.24,-10.,-6.7,-3.5,0):
        a.ring(x,4.38,5.45,.44,'Annular mixed-plasma guide',BLUE)
        for dx in (-.245,.245):
            a.ring(x+dx,4.6,5.51,.065,'Guide flange',SILVER)
        a.hoop(x,5.48,.12,'Magnetic guide winding',COPPER)
    for t in cycle(16):
        a.rod(polar(SEP[0]+.24,5.1,t),polar(0,5.1,t),.21,'Guide rail')
        for x in (-11.9,-8.6,-5.2,-2.0):
            a.sector([(x-.97,4.5),(x+.97,4.5),(x+.97,4.59),(x-.97,4.59)],
                     18,t,'Replaceable guide liner',DARK)
    for x in (-3.5,-.8):
        a.ring(x,5.5,6.1,.52,'Paired-sector distribution header',COOLANT)
    # Electrically gated bypass branches sit outside the return bundle.
    for s in [-1,1]:
        path=[(-14.0,s*6,0),(-12.5,s*8.6,0),(-9.2,s*10.2,0),(-5.2,s*11.0,0)]
        a.duct(path,1.14,'Inlet bypass and shielded dump',ORANGE,bore=.86)
        a.rod(path[-2],path[-1],1.32,'Bypass dump shroud',DARK,bore=1.17)
        a.box((-11.8,s*9.04,.62),(.83,.76,.69),'Independent feed-gate actuator',GOLD)
    for t in cycle(8,.22):
        a.rod(polar(-13.5,5.16,t),polar(-3.5,6.1,t+.32),.15,'Manifold diagonal')
def channels(a):
    for i,t in enumerate(cycle(NUM,pi/12)):
        spare=i>=FD['active_pairs']
        tag=f'S{i-FD["active_pairs"]+1:02}' if spare else f'P{i+1:02}'
        a.group=('Spare ' if spare else 'Pair ')+tag
        def p(x,r=RACK_R,dt=0):return polar(x,r,t+dt)
        # Paired paths share a split manifold; each spare has its own upstream tap.
        gate_x=-3.5 if spare else -.8
        a.duct([p(gate_x,5.78),p(gate_x,6.25),p(-2.4 if spare else .12,6.61),p(.45)],
               .65,'Isolated spare return feed' if spare else 'Mixed-ion branch',ORANGE if spare else COOLANT,bore=.42)
        a.rod(p(-.4),p(.42),.9,'Feed isolation valve',GOLD if spare else BLUE,bore=.52)
        for sign in ([-1] if spare else [-1,1]):
            kind='return' if sign<0 else 'primary'
            start=.45; end= -12.4 if sign<0 else 10.8
            a.rod(p(start),p(end),1.34,'Annular '+kind+' MPD cartridge',DARK,bore=.90)
            for f in (.10,.24,.39,.53,.68,.81,.92,.99):
                x=start+f*(end-start)
                a.rod(p(x),p(x+.14),1.64,'Field winding collar',COPPER if not spare else GOLD,bore=.95)
                a.rod(p(x+.16),p(x+.23),1.55,'Ceramic isolation spacer',WHITE,bore=.98)
            for dt in (-.094,.094):
                a.rod(p(start,RACK_R,dt),p(end,RACK_R,dt),.14,'Cartridge bus rail',TI)
            a.rod(p(end),p(end+sign*.36),1.74,'Replaceable electrode exit ring',SILVER,bore=1.18)
            a.rod(p(end-sign*.35),p(end+sign*.16),.26,'Refractory cathode',DARK)
        # Keep the spare control skid over its return cartridge.
        offset = -3.2 if spare else 0.0
        for tab in (.45,2.35):
            a.box((tab+offset,RACK_R+.63,0),(.20,.26,1.36),'Skid capture cleat',SILVER,t)
        a.box((1.4+offset,RACK_R+.71,0),(2.6,1.23,1.18),'Local trip and dual-current sensors',BLUE,t)
        a.box((1.4+offset,RACK_R+1.38,0),(2.44,.14,1.10),'Access hatch',WHITE,t)
        for x in (.54,.91,1.28,1.65,2.02,2.39):
            a.box((x+offset,RACK_R+1.50,0),(.10,.16,.95),'PPU lid rib',TI,t)
        a.box((-1.1,RACK_R+.89,0),(1.43,1.10,1.00),'Isolated safety battery',GOLD,t)
        for dt in (-.05,.05):
            a.duct([p(-1.1,RACK_R+1.52,dt),p(.55+offset,RACK_R+1.53,dt),p(1.35+offset,RACK_R+1.35,dt)],.13,'Independent safety-power harness',COPPER)
        a.rod(p(-5.2,5.1),p(-5.2),.33,'Short load bay attachment',TI)
        if not spare:
            a.rod(p(4.5),p(4.5,RACK_R,2*pi/NUM),.20,'Circumferential thrust frame',TI)


def platforms(a):
    # Two temperature classes. Positive X sees the faces at projected cosine 0.05.
    for s,zone in [(1,'Warm'),(-1,'Hot')]:
        a.group=zone+' independent platform'
        x0=1.7 if s>0 else -8.2; y0=s*12.6
        length=7.5; width=5.6
        def z(x):return -(x-x0)*TH['solar_projection']/(1-TH['solar_projection']**2)**.5
        for i in range(8):
            x=x0+(i-3.5)*length/8
            for j in range(5):
                y=y0+s*(j+.5)*width/5
                # Tilt the tile around local Y to match the study solar projection.
                from build123d import Box,Pos,Axis
                tile=Box(length/8-.023,width/5-.027,.09).rotate(Axis.Y,np.degrees(np.arcsin(TH['solar_projection'])))
                a.add(Pos(x,y,z(x))*tile,zone+' replaceable fin cassette',PANEL if s>0 else DARK)
                for k in [-.3,0,.3]:
                    a.rod((x+k,y-width/10+.04,z(x+k)+.054),(x+k,y+width/10-.04,z(x+k)+.054),.045,zone+' heat pipe',SILVER if s>0 else COPPER)
        for j in range(6):
            y=y0+s*j*width/5
            a.rod((x0-length/2,y,z(x0-length/2)-.09),(x0+length/2,y,z(x0+length/2)-.09),.15,'Flyer local frame',TI)
        for x in [x0-length/2,x0,x0+length/2]:
            a.rod((x,y0,z(x)-.1),(x,y0+s*width,z(x)-.1),.20,'Platform header',COOLANT)
        for x in [x0-2.9,x0+2.9]:
            y=y0+s*2.7
            a.box((x,y,z(x)-.41),(.95,.83,.64),'Local ram and support converter',BLUE)
            a.rod((x-.54,y,z(x)-.54),(x+.55,y,z(x)-.54),.50,'Local support nozzle',SILVER,bore=.29)
        # Separate source skid alongside the platform. Exactly 10 m between ports.
        a.box((x0,y0-s*.665,-.07),(2.1,1.2,.65),zone+' source / pump skid',BLUE if s>0 else DARK)
        for dx in (-.52,.52):
            x=x0+dx
            a.rod((x,y0-s*.065,.13),(x,y0-s*.010,.13),.0042,'Source isolation fitting',ORANGE,bore=.0024)
            a.rod((x,y0-s*.010,.13),(x,y0,.13),.0032,'10 m pumped '+zone.lower()+' connection',COOLANT,bore=.0024)
            a.rod((x,y0,.13),(x,y0+s*.13,.13),.0042,'Platform isolation fitting',ORANGE,bore=.0024)
            a.rod((x,y0+s*.13,.13),(x,y0+s*.13,-.09),.0042,'Platform port to header',COOLANT,bore=.0024)
            for seat in (-HOSE_KM-.0005,.0005):
                a.rod((x,y0+s*(seat-.0005),.13),(x,y0+s*(seat+.0005),.13),
                      .006,'Bolted bellows flange',SILVER,bore=.0024)
                for theta in cycle(6):
                    bx=x+.00247*cos(theta); bz=.13+.00247*sin(theta)
                    a.rod((bx,y0+s*(seat-.00068),bz),(bx,y0+s*(seat+.00068),bz),
                          .00046,'Flange tie stud',DARK)
            for fold in range(8):
                y=y0-s*(.0013+fold*.00105)
                a.rod((x,y-.00020,.13),(x,y+.00020,.13),.0039,
                      'Bellows convolution envelope',COOLANT,bore=.0032)
        for dx in [-.7,-.35,0,.35,.7]:
            a.box((x0+dx,y0-s*.68,.30),(.14,.9,.12),'Skid cover rail',SILVER)
