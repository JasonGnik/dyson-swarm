"""Shared station envelopes, material palette and illustrative detail in km."""

from itertools import pairwise
from math import cos, pi, sin

import numpy as np

from v3_params import P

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
                 (SEP[0] + .21, 5.28 * y, 5.28 * z), .16, "Collector to separator spoke")
        if i % 4 == 0:
            assembly.duct([(start + .35, (front - .35) * y, (front - .35) * z),
                       (end - .08, (aft + .22) * y, (aft + .22) * z),
                       (SEP[0] + .32, 5.65 * y, 5.65 * z)], .16,
                      "Collector cryogenic supply", COOLANT)

def separator(assembly):
    assembly.group = "02 H / He separator"
    start, end = SEP
    radius = D["separator_diameter"] / 2
    pitch = (end - start) / SEPARATOR_STAGES
    for i in range(SEPARATOR_STAGES):
        x = start + (i + .5) * pitch
        r = radius * (1 - .055 * i)
        assembly.ring(x, r * .5, r - .73, pitch * .89, "Annular separator vessel", BLUE)
        for j in range(6):
            dx = (j - 2.5) * pitch * .132
            assembly.hoop(x + dx, r - .64, .085, "Separator winding", COPPER)
            assembly.hoop(x + dx + .11, r - .67, .035, "Winding spacer", DARK)
        for dx in (-.44 * pitch, .44 * pitch):
            assembly.ring(x + dx, r * .52, r - .28, .157, "Separator end flange", SILVER)
        for theta in cycle(12):
            assembly.box((x, r - .46, 0), (pitch * .73, .35, .37),
                     "Separator load shoe", WHITE, theta)
        for theta in cycle(4, pi / 4):
            assembly.box((x, r - .06, 0), (.78, .56, .57), "Separator valve body", BLUE, theta)
            assembly.rod(polar(x, r + .16, theta), polar(x, r + .34, theta),
                     .38, "Separator valve actuator", GOLD)
    for sign in (-1, 1):
        assembly.duct([(start + .75, 0, sign * (radius - .7)),
                   (start + .35, .65, sign * (radius - 1.1)),
                   (RETURN[1] + .22, .65, sign * 2.1),
                   (RETURN[1] - .28, .65, sign * 1.7)], .48,
                  "Hydrogen return duct", BLUE, bore=.32)
        assembly.duct([(end - .64, sign * (radius - .8), .4),
                   (end + .1, sign * (radius - .4), .4),
                   (CORE[0] + .34, sign * (radius - .18), .4)], .58,
                  "Helium feed crossover", ORANGE, bore=.4)
        assembly.rod((start + .5, sign * (radius - .67), -1.2),
                 (end - .35, sign * (radius - .67), -1.2),
                 .26, "Separator plumbing manifold", COOLANT)

def core(assembly):
    assembly.group = "03 Linear fusion core"
    start, end = CORE
    radius = D["core_diameter"] / 2
    assembly.ring(0, radius * .35, radius * .63, end - start - .58,
              "Vacuum vessel with axial bore", BLUE)
    for x in (start + .22, end - .22):
        assembly.ring(x, radius * .35, radius - .55, .39, "Reactor end bulkhead", SILVER)
        assembly.ring(x, radius * .35, radius * .43, .44, "Plasma port collar", DARK)
    pitch = (end - start - 1.3) / CORE_COILS
    for i in range(CORE_COILS):
        x = start + .65 + (i + .5) * pitch
        r = radius - .18 - .72 * sin(pi * (i + .5) / CORE_COILS)
        assembly.ring(x, r - .69, r + .06, .54, "Axial field coil band", DARK)
        for j in range(4):
            assembly.hoop(x + (j - 1.5) * .115, r + .06, .053, "REBCO winding turn", COPPER)
        for dx in (-.295, .295):
            assembly.ring(x + dx, r - .75, r + .11, .059, "Field coil retaining lip", SILVER)
        for theta in cycle(CORE_STAVES, .06):
            assembly.sector([(x - .23, r + .11), (x + .23, r + .11),
                         (x + .23, r + .18), (x - .23, r + .18)],
                        3.2, theta, "Winding case clamp", WHITE)
    for i in range(3):
        x = start + .48 + (i + .5) * (end - start - .96) / 3
        for theta in cycle(CORE_STAVES, .12):
            assembly.sector([(x - 1.7, radius * .635), (x + 1.7, radius * .635),
                         (x + 1.7, radius * .755), (x - 1.7, radius * .755)],
                        17.5, theta, "Removable blanket cassette", WHITE)
    for theta in cycle(8, pi / 8):
        assembly.rod(polar(start + .25, radius - 1.09, theta),
                 polar(end - .25, radius - 1.09, theta), .23, "Core axial tie bar")
    for x in (-2.65, 2.65):
        for theta in cycle(4, pi / 4):
            assembly.rod(polar(x, radius * .70, theta), polar(x, radius * .96, theta),
                     .69, "Radial injector or service penetration", DARK, bore=.42)
            assembly.rod(polar(x, radius * .93, theta), polar(x, radius * .98, theta),
                     .98, "Injector flange", SILVER, bore=.42)
            assembly.box((x, radius * .955, .53), (.64, .48, .43),
                     "Injector services pack", GOLD, theta)

def nozzle(assembly):
    assembly.group = "04 Helium magnetic nozzle"
    start, end = NOZZLE
    inlet = D["nozzle_inlet_diameter"] / 2
    outlet = D["nozzle_exit_diameter"] / 2
    gauge = D["nozzle_wall"]
    assembly.ring(start + .32, inlet - .55 * gauge, inlet, .64, "Throat transition case", BLUE)
    for i in range(5):
        x = start + .75 + i * .23
        assembly.hoop(x, inlet - .06, .08, "Throat winding stack", COPPER)
    centers = []
    for t in np.linspace(0, 1, NOZZLE_COILS):
        x = start + 1.96 + (end - start - 2.138) * t
        r = inlet + (outlet - inlet - .20) * t**1.25
        centers.append((x, r))
        assembly.ring(x, r - .48 * gauge, r + .08, .31, "Nozzle field coil hoop", DARK)
        assembly.hoop(x, r + .10, .075, "Nozzle winding band", COPPER)
        for dx in (-.135, .135):
            assembly.hoop(x + dx, r + .091, .043, "Nozzle hoop rim", SILVER)
    angles = cycle(NOZZLE_RIBS, .12)
    for i, theta in enumerate(angles):
        other = angles[(i + 1) % len(angles)]
        stations = [(start + .26, inlet + .37)] + [
            (x, r + .13) for x, r in centers[::3]]
        for (x1, r1), (x2, r2) in pairwise(stations):
            p, q = polar(x1, r1, theta), polar(x2, r2, theta)
            assembly.rod(p, q, .16, "Nozzle structural longeron")
            assembly.rod(p, polar(x2, r2, other), .09, "Nozzle bay diagonal")
        for x, r in centers:
            assembly.box((x, r + .063, 0), (.32, .31, .41), "Nozzle coil mount", BLUE, theta)
        assembly.rod(polar(start - .49, inlet + 1.0, theta), polar(start + .17, inlet + .12, theta),
                 .21, "Core to nozzle transition strut")

def accelerator(assembly):
    assembly.group = "05 Hydrogen return accelerator"
    start, end = RETURN
    inner = D["return_bore"] / 2
    outer = D["return_diameter"] / 2
    pitch = (end - start - .68) / RETURN_CELLS
    assembly.ring((start + end) / 2, inner, inner + .12, end - start - .13,
              "Accelerator beam vacuum tube", DARK)
    assembly.ring(start + .16, inner, outer, .32, "Sunward emitter face", SILVER)
    for i in range(RETURN_CELLS):
        x = start + .48 + (i + .5) * pitch
        assembly.ring(x, inner + .13, outer - .27, pitch * .56, "Drift-tube RF cell", BLUE)
        for dx in (-.21, 0, .21):
            assembly.hoop(x + dx * pitch, outer - .23, .066, "Return field winding", COPPER)
        for theta in cycle(4, pi / 4):
            assembly.box((x, outer - .27, 0), (pitch * .67, .38, .39),
                     "RF drive module", GOLD if i % 2 else WHITE, theta)
    for theta in cycle(8):
        assembly.rod(polar(start + .14, outer - .11, theta),
                 polar(end - .11, outer - .11, theta), .15, "Accelerator rail")

def radiators(assembly):
    length, width = D["radiator_length"], D["radiator_width"]
    depth = D["radiator_thickness"]
    y0, z = RADIATOR_ROOT, RADIATOR_Z
    nx, ny = RADIATOR_AXIAL_BAYS, RADIATOR_RADIAL_BAYS
    dx, dy = length / nx, width / ny
    for sign, name in ((-1, "06 Port radiator"), (1, "07 Starboard radiator")):
        assembly.group = name
        for j in range(ny):
            y = y0 + j * dy
            assembly.rod((-length / 2, sign * y, z + depth * .3),
                     (length / 2, sign * y, z + depth * .3), .26,
                     "Radiator heat-pipe header", HEADER)
            for i in range(nx):
                x = -length / 2 + (i + .5) * dx
                assembly.box((x, sign * (y + dy / 2), z), (dx - .08, dy - .08, depth),
                         "Radiator tile cassette", PANEL)
                for q in range(HEAT_PIPES_PER_BAY):
                    px = x + ((q + .5) / HEAT_PIPES_PER_BAY - .5) * (dx - .15)
                    assembly.rod((px, sign * (y + .13), z + depth / 2),
                             (px, sign * (y + dy - .07), z + depth / 2), .062,
                             "Tile heat-pipe rib", HEADER)
                assembly.box((x - dx / 2 + .055, sign * (y + dy / 2), z + .04),
                         (.12, dy - .07, depth + .052), "Tile frame rail", TI)
        for x in (-length / 2 + .08, 0, length / 2 - .08):
            assembly.rod((x, sign * (y0 - .53), z - .31),
                     (x, sign * (y0 + width), z - .24), .33, "Radiator support boom")
        for x in (-length * .375, length * .375):
            assembly.rod((x - .38, sign * y0, z - .09),
                     (x + .38, sign * y0, z - .09), .63, "Radiator hinge barrel", SILVER)
            for offset in (-.24, .24):
                assembly.duct([(x + offset, sign * (y0 - 3.3), z - 1.2),
                           (x + offset, sign * (y0 - 1.08), z - 1.2),
                           (x + offset, sign * (y0 - .21), z + .07),
                           (x + offset, sign * y0, z + .07)], .19,
                          "Core coolant supply and return trunk", COOLANT)

def spine(assembly):
    assembly.group = "08 Structural spine"
    angles = cycle(4, pi / 4)
    rows = []
    for x in SPINE_SECTIONS:
        if x < INTAKE[0]:
            r = D["return_diameter"] * .58
        elif x < CORE[0]:
            r = D["separator_diameter"] * .54 if x > INTAKE[1] else 7.1
        else:
            r = D["core_diameter"] * .53 if x <= CORE[1] else 5.2
        rows.append([polar(x, r, theta) for theta in angles])
    for i, (left, right) in enumerate(pairwise(rows)):
        for j, (p, q) in enumerate(zip(left, right)):
            k = (j + 1) % len(angles)
            assembly.rod(p, q, .29, "Box spine longeron")
            if i > 1:
                assembly.rod(p, right[k], .16, "Box spine diagonal")
                assembly.rod(q, left[k], .13, "Box spine cross brace", DARK)
            assembly.node(p, .235, "Spine gusset node")
    for x, r in [(0, 8.46), (SEP[1], 6.52)]:
        assembly.hoop(x, r, .135, "Spine load distribution collar", TI)

def services(assembly):
    assembly.group = "09 Station services"
    for sign in (-1, 1):
        y = sign * 5.92
        for x in (-3.6, -2.45, -1.3, -.15, 1.0, 2.15, 3.3):
            assembly.box((x, y, 6.28), (.95, .88, .39), "Service pallet", TI)
            assembly.box((x, y, 6.62), (.84, .69, .41), "Kapton power converter", GOLD)
            for dx in (-.26, 0, .26):
                assembly.box((x + dx, y, 6.865), (.058, .72, .09), "Power converter rib", DARK)
        assembly.rod((-5.04, y + sign * .54, 5.96), (4.0, y + sign * .54, 5.96),
                 .22, "Power bus conduit", BLUE)
    for x in (-5.4, -4.72, -4.04):
        assembly.rod((x, 4.45, 5.64), (x, 5.85, 5.64), .54, "Cryoplant dewar", SILVER)
        for y in (4.68, 5.62):
            assembly.rod((x, y - .04, 5.64), (x, y + .04, 5.64), .59, "Dewar band", BLUE)
    for x in (2.9, 3.85, 4.8):
        assembly.rod((x - .40, -5.86, 6.65), (x + .4, -5.86, 6.65),
                 .62, "Habitat pressure module", WHITE)
        assembly.rod((x, -6.12, 6.65), (x, -6.25, 6.65),
                 .26, "Control module optical port", GLASS)
    for x in (3.0, 3.75, 4.5):
        assembly.box((x, -6.28, 6.14), (.42, .74, .18), "Docking catwalk", TI)
        assembly.rod((x, -6.31, 6.28), (x, -6.75, 6.28), .09, "Berth access tunnel", WHITE)
        assembly.rod((x, -6.75, 6.28), (x, -6.84, 6.28), BERTH_DIAMETER,
                 "Docking capture collar", ORANGE, bore=BERTH_DIAMETER * .63)
    assembly.box((3.75, -6.99, 6.27), (.095, .23, .073), "Docked maintenance tender", WHITE)
    assembly.box((3.75, -7.015, 6.315), (.049, .065, .024), "Tender canopy", GLASS)

