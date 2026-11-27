"""Case S panel. ILLUSTRATIVE concept detail, not sized by calcs.

Local axes are metres, +Z Sun-facing. Adapted hub hardware, TRAC sections,
materials and CAD primitives from cad/v3/mirror_{detail,v3}.py.
"""
from collections import defaultdict
from dataclasses import dataclass
from math import cos, degrees, pi, sin, sqrt, cosh, radians
import numpy as np
import trimesh
from build123d import Box, Color, Compound, Face, Plane, Pos, Rot, Solid, Vector, Wire
from v4_params import P, STATITE, ledger

TRACE = ledger(STATITE['trace_source'])
OPTICS = ledger('calcs/out/01_mirrors.json')['statite']
COMMISSIONING = TRACE['commissioning']
CAD = P['cad']['mirror']
SIDE = STATITE['side_m']
HUB, DEPTH = CAD['hub_width_m'], CAD['hub_depth_m']
FILM, CORD = CAD['visual_film_thickness_m'], CAD['edge_cord_diameter_m']
GAP, PV_T = CAD['assembly_clearance_m'], CAD['pv_thickness_m']
AREA = OPTICS['segment_area']['value']
MEAN = OPTICS['segment_mass']['value']
DRY = COMMISSIONING['all_up_dry_ceiling_g_m2'] * AREA/1000
VANES = 4
VANE_SPAN = SIDE/4
VANE_CHORD = OPTICS['vane_area']['value'] / VANES / VANE_SPAN
TILT = OPTICS['vane_max_tilt']['value']
TRIM_CONTRAST = .50  # assumed one-sided excursion about mid-command
TRIM_SPAN = SIDE*.20
TRIM_CHORD = OPTICS['trim_equivalent_area_plus_minus']['value'] / TRIM_CONTRAST / VANES / TRIM_SPAN
PV = .76
SAG = SIDE * 0.0035
GRID_PITCH = 40
GRID_WIDTH = 0.92
SEAM_WIDTH = 2.4
DOUBLER = 21
# ILLUSTRATIVE concept detail, not sized by calcs. Hero display only.
FILM_ROOT = HUB * 0.75
BOOM_WIDTH = 1.5
BOOM_WEB = 0.10
BOOM_Z = -0.22
ROOT_SAMPLE = 2.30
SPREADER_PITCH = 48
SPREADER_WIDTH = 7.4
TIP_LENGTH = 6.4
SPRING_RADIUS = .30
SPRING_WIRE_RADIUS = .058
SPRING_TURNS = 8
DISH_WALL = .048
DISH_MERIDIAN_STEPS = 12
DISH_AZIMUTH_STEPS = 96
SPOOL_R = HUB * 0.143
SPOOL_SPAN = HUB * 0.31
WHEEL_R = HUB * 0.105
CANISTER_L = HUB * 0.32
CANISTER_R = HUB * 0.10
DISH_R = HUB * 0.20

# sRGB base color, metallic, roughness.
MATERIALS = {
    "Aluminized polyimide": ((.78, .83, .87), .96, .24),
    "Bonded ripstop tape": ((.33, .40, .47), .63, .42),
    "Bonded seam laminate": ((.31, .35, .38), .68, .37),
    "Amber reinforcement laminate": ((.72, .43, .17), .72, .33),
    "Braided edge cord": ((.52, .29, .12), .48, .40),
    "Carbon composite": ((.11, .15, .18), .38, .34),
    "Titanium": ((.49, .56, .65), .76, .28),
    "Anodized blue": ((.20, .37, .49), .60, .27),
    "Gold Kapton MLI": ((.87, .53, .18), .73, .29),
    "Brushed aluminum": ((.69, .72, .73), .75, .30),
    "Ceramic": ((.83, .82, .73), .17, .39),
    "Copper winding": ((.82, .39, .20), .77, .28),
    "Vented black alloy": ((.09, .11, .13), .35, .37),
    "Solar cells": ((.09, .20, .37), .46, .26),
    "Optical glass": ((.13, .44, .63), .53, .11),
    "Launch restraint orange": ((.92, .36, .12), .46, .34),
}

# ILLUSTRATIVE concept detail, not sized by calcs.
# These envelopes are independent of the ray-tracing and mass models.
DECK_LIP = .08
DECK_THICKNESS = .13
WHEEL_BODY_HEIGHT = .43
WHEEL_MOUNT_HEIGHT = .12
WHEEL_LID_BOTTOM = .42
WHEEL_LID_TOP = .48
WHEEL_CAP_TOP = .55
RCS_MANIFOLD = (.22, .71, .58)
RCS_THROAT_RADIUS = .080
RCS_BELL_RADII = (.062, .136)
RCS_BELL_BORE = (.032, .111)
DRUM_CHEEK_WIDTH = .085
DRUM_MOTOR_SPAN = .25
PAYOUT_ROLLER_RADIUS = .095
LOW_GAIN_PATCH = (.09, .30, .24)
PATCH_RADIATOR = (.016, .20, .16)
AVIONICS_MODULE_SIZE = (.62, .53, .29)
AVIONICS_FIN_SIZE = (.032, .49, .07)
HARNESS_BACKSHELL_RADIUS = .046
HARNESS_RADIUS = .018
TRACKER_MOUNT = (.45, .43, .32)
TRACKER_BAFFLE_OUTER_R = .193
TRACKER_BAFFLE_INNER_R = .145
TRACKER_LENGTH = .66
PV_CARRIER_THICKNESS = .042
DISH_MAST_DEPLOYED = 1.35
DISH_MAST_STOWED = .44
DISH_MAST_RADIUS = .095
DISH_FEED_RADII = (.087, .055)
DISH_TRIPOD_RADIUS = .023
TIP_HOUSING_WIDTH = 2.60
TIP_HOUSING_HEIGHT = 1.34
TIP_TIE_RADII = (.48, .24)
TIP_SPRING_SEAT_WIDTH = .12
TIP_SPRING_SEAT_BORE = .13

Z = np.array([0., 0., 1.])


def vec(x, y, z=0):
    return np.array([x, y, z], dtype=float)


def section(x, y, z, angle, lx, ly, lz):
    return Pos(x, y, z) * Rot(0, 0, angle) * Box(lx, ly, lz)


def prism(points, height):
    face = Face(Wire.make_polygon([Vector(*p) for p in points], close=True))
    return Solid.extrude(face, (0, 0, height))


def circular(a, b, radius, bore=0, tip_radius=None):
    axis = np.asarray(b) - a
    plane = Plane(origin=a, z_dir=axis)
    length = np.linalg.norm(axis)
    shape = (Solid.make_cylinder(radius, length, plane) if tip_radius is None
             else Solid.make_cone(radius, tip_radius, length, plane))
    if bore:
        shape -= Solid.make_cylinder(bore, length, plane)
    return shape


def cylinder_mesh(a, b, radius, sides=7):
    mesh = trimesh.creation.cylinder(radius=radius, sections=sides, segment=(a, b))
    return mesh


def srgb_linear(rgb):
    return tuple(c / 12.92 if c < .04045 else ((c + .055) / 1.055) ** 2.4 for c in rgb)


@dataclass
class Part:
    group: str
    name: str
    material: str
    shape: object
    mesh: object = None


class Model:
    def __init__(self):
        self.parts = []
        self.anchors = {}

    def add(self, group, name, material, shape):
        shape.label = name
        shape.color = Color(*srgb_linear(MATERIALS[material][0]))
        self.parts.append(Part(group, name, material, shape))
        return shape

    def mesh(self, group, name, material, mesh):
        self.parts.append(Part(group, name, material, None, mesh))

    def anchor(self, name, point):
        self.anchors[name] = list(point)

    def tube(self, group, name, material, a, b, r, bore=0, tip=None):
        return self.add(group, name, material, circular(a, b, r, bore, tip))


def beam(model, group, name, mat, a, b, radius, render_only=False):
    if np.linalg.norm(np.asarray(a) - b) < 1e-7:
        return
    if render_only:
        model.mesh(group, name, mat, cylinder_mesh(a, b, radius))
    else:
        model.tube(group, name, mat, a, b, radius)


def plate(model, group, name, mat, center, sizes, angle=0):
    model.add(group, name, mat, section(*center, angle, *sizes))


def hub(model, stowed=False):
    h, depth = HUB, DEPTH
    cut = h * .16
    half = h / 2
    top = depth / 2
    outline = [(-half+cut, -half), (half-cut, -half), (half, -half+cut),
               (half, half-cut), (half-cut, half), (-half+cut, half),
               (-half, half-cut), (-half, -half+cut)]
    for name, z, thick, mat in [
        ("Octagonal primary equipment bus", -top+DECK_LIP, depth-2*DECK_LIP, "Gold Kapton MLI"),
        ("Upper machined deck", top-DECK_LIP, DECK_THICKNESS, "Brushed aluminum"),
        ("Lower shear deck", -top-.05, DECK_THICKNESS, "Titanium"),
    ]:
        model.add("Bus", name, mat, prism([vec(x, y, z) for x, y in outline], thick))
    model.anchor("MLI bus", vec(-half, -.6, .15))

    for i in range(4):
        angle = i * 90
        a = angle * pi / 180
        x, y = vec(cos(a), sin(a)), vec(-sin(a), cos(a))

        def loc(u, v, z):
            return u*x + v*y + z*Z

        plate(model, "Bus", f"Blanket clamp rail {i+1}", "Titanium",
              loc(half+.018, 0, .42), (.075, h*.63, .105), angle)
        for j in range(8):
            pos = loc(half+.057, (j-3.5)*h*.071, .42)
            model.tube("Bus", "Blanket rail captive screw", "Brushed aluminum",
                       pos, pos+.033*x, .028)
        wheel_first = len(model.parts)
        wheel = loc(h*.28, h*.27, top+.04)
        plate(model, "Wheels", "Wheel isolation foot", "Titanium",
              wheel, (WHEEL_R*2.45, WHEEL_R*2.45, WHEEL_MOUNT_HEIGHT), angle)
        model.tube("Wheels", f"Reaction wheel {i+1} housing", "Vented black alloy",
                   wheel, wheel+WHEEL_BODY_HEIGHT*Z, WHEEL_R)
        model.tube("Wheels", "Wheel cover", "Brushed aluminum",
                   wheel+WHEEL_LID_BOTTOM*Z, wheel+WHEEL_LID_TOP*Z, WHEEL_R*.92)
        model.tube("Wheels", "Wheel cover bearing cap", "Anodized blue",
                   wheel+(WHEEL_LID_TOP-.01)*Z, wheel+WHEEL_CAP_TOP*Z, WHEEL_R*.36)
        for j in range(10):
            bolt = wheel + WHEEL_R*.78*vec(cos(j*pi/5), sin(j*pi/5), 0)
            model.tube("Wheels", "Wheel cover fastener", "Titanium", bolt+WHEEL_LID_TOP*Z,
                       bolt+.506*Z, .034)
        if i == 0:
            model.anchor("Reaction wheel housings", wheel+.52*Z)

        from build123d import Axis
        for part in model.parts[wheel_first:]:
            rotated = part.shape.rotate(Axis(wheel, y), 18)
            rotated.label, rotated.color = part.name, part.shape.color
            part.shape = rotated

        block = loc(half+.07, -.50, -.25)
        plate(model, "RCS", f"RCS quad {i+1} manifold", "Anodized blue",
              block, RCS_MANIFOLD, angle)
        for j, (u, v) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
            base = block + u*.177*y + v*.139*Z + .10*x
            direction = x + .25*u*y + .33*v*Z
            model.tube("RCS", "Thruster throat", "Copper winding", base,
                       base+.12*direction, RCS_THROAT_RADIUS)
            end = base+.37*direction
            outer = circular(base+.105*direction, end, RCS_BELL_RADII[0], tip_radius=RCS_BELL_RADII[1])
            inner = circular(base+.173*direction, end+.005*direction, RCS_BELL_BORE[0],
                             tip_radius=RCS_BELL_BORE[1])
            model.add("RCS", f"RCS nozzle {i+1}.{j+1}", "Titanium", outer-inner)
        if i == 3:
            model.anchor("RCS nozzle quads", block+.35*x)

        # Tangential drum axis, with the carrier centered on each diagonal.
        r = (x+y)/sqrt(2)
        t = (-x+y)/sqrt(2)
        drum = r*h*.56 + vec(0, 0, -.05)
        start, end = drum-t*SPOOL_SPAN/2, drum+t*SPOOL_SPAN/2
        model.tube("Spools", f"Deployment spool {i+1}", "Carbon composite",
                   start, end, SPOOL_R*.80)
        for side in (-1, 1):
            flange = drum+side*t*SPOOL_SPAN/2
            model.tube("Spools", "Drum cheek", "Brushed aluminum",
                       flange, flange+side*t*DRUM_CHEEK_WIDTH, SPOOL_R)
            model.tube("Spools", "Bearing collar", "Anodized blue",
                       flange+side*t*.08, flange+side*t*.23, SPOOL_R*.56)
        model.tube("Spools", "Geared deployment motor", "Vented black alloy",
                   end+.14*t, end+(.14+DRUM_MOTOR_SPAN)*t, SPOOL_R*.46)
        for j in range(7):
            base = end+(.14+j*.038)*t
            model.tube("Spools", "Motor cooling rib", "Titanium",
                       base, base+.011*t, SPOOL_R*.53)
        for j in range(10):
            center = start+t*(j+.5)*SPOOL_SPAN/10
            model.tube("Spools", "Coiled boom turn" if stowed else "Drum winding track",
                       "Carbon composite" if stowed else "Titanium",
                       center-.013*t, center+.013*t,
                       SPOOL_R*(.94 if stowed else .81))
        for z in (-.59, .51):
            plate(model, "Spools", "Radial deployment yoke", "Anodized blue",
                  drum-.23*r+(z+.05)*Z, (.95, 1.44, .11), angle+45)
        for z in (-.26, .14):
            model.tube("Spools", "Payout guide roller", "Ceramic",
                       start+.49*r+(z+.05)*Z, end+.49*r+(z+.05)*Z, PAYOUT_ROLLER_RADIUS)
        if i == 3:
            model.anchor("Deployment spools", drum-.22*t+.34*r+.18*Z)
            model.anchor("Coiled TRAC booms", drum+.46*r+.29*Z)

        center = loc(half+.01, .58, top+.40)
        left, right = center-.5*CANISTER_L*y, center+.5*CANISTER_L*y
        model.tube("Canisters", f"Film storage canister {i+1}", "Gold Kapton MLI",
                   left, right, CANISTER_R)
        for side in (-1, 1):
            endcap = center+side*y*.51*CANISTER_L
            model.tube("Canisters", "Canister end cap", "Brushed aluminum", endcap,
                       endcap+side*.065*y, CANISTER_R*1.06)
        plate(model, "Canisters", "Film exit slot frame", "Titanium",
              center+CANISTER_R*.91*x, (.13, CANISTER_L*.84, .20), angle)
        plate(model, "Canisters", "Folded film payout mouth", "Aluminized polyimide",
              center+CANISTER_R*1.12*x, (.035, CANISTER_L*.74, .085), angle)
        if i == 3:
            model.anchor("Film roll canisters", center+.40*x+.12*Z)

        patch = loc(half+.065, .59, .16)
        plate(model, "Patch antennas", "Low-gain patch antenna", "Ceramic", patch,
              LOW_GAIN_PATCH, angle)
        plate(model, "Patch antennas", "Patch radiator metallization", "Copper winding",
              patch+.051*x, PATCH_RADIATOR, angle)

    for i, (x, y) in enumerate(((-.78, -.72), (.18, -.85), (.68, .25))):
        base = vec(x, y, top+.15)
        plate(model, "Avionics", f"Avionics module {i+1}", "Anodized blue",
              base, AVIONICS_MODULE_SIZE)
        for j in range(8):
            plate(model, "Avionics", "Avionics cooling fin", "Brushed aluminum",
                  base+vec((j-3.5)*.073, 0, .177), AVIONICS_FIN_SIZE)
        for j in range(3):
            start = base+vec((j-1)*.15, -.24, -.06)
            model.tube("Avionics", "Harness backshell", "Titanium", start,
                       start+vec(0, -.14), HARNESS_BACKSHELL_RADIUS)
            points = [start+vec(0, -.12), start+vec(0, -.25),
                      start+vec(-.12, -.30, -.06), start+vec(-.37, -.30, -.08)]
            for p, q in zip(points, points[1:]):
                beam(model, "Avionics", "Harness service loop", "Copper winding", p, q, HARNESS_RADIUS)
    model.anchor("Avionics modules", vec(.18, -.89, top+.34))

    for i, (x, y, axis) in enumerate([(-1.25, -.17, vec(-.53, -.44, .73)),
                                      (1.18, .43, vec(.72, -.40, .57))]):
        base = vec(x, y, top+.12)
        axis /= np.linalg.norm(axis)
        plate(model, "Trackers", "Tracker wedge mount", "Anodized blue", base,
              TRACKER_MOUNT)
        exit_point = base + axis*TRACKER_LENGTH
        model.tube("Trackers", f"Star tracker {i+1} optical baffle",
                   "Vented black alloy", base+axis*.14, exit_point, TRACKER_BAFFLE_OUTER_R, TRACKER_BAFFLE_INNER_R)
        model.tube("Trackers", "Objective lens", "Optical glass",
                   base+axis*.53, base+axis*.56, TRACKER_BAFFLE_INNER_R)
        for j in range(4):
            ring = exit_point-axis*(.035+j*.091)
            model.tube("Trackers", "Baffle stiffening ring", "Titanium",
                       ring, ring+axis*.022, .204, TRACKER_BAFFLE_INNER_R)
        if i == 0:
            model.anchor("Star tracker baffles", exit_point)

    pv = vec(.34, -.31, top+.15)
    plate(model, "PV", "PV substrate", "Brushed aluminum", pv,
          (PV*1.15, PV*1.15, PV_CARRIER_THICKNESS))
    for row in range(4):
        for col in range(4):
            plate(model, "PV", "PV cell", "Solar cells",
                  pv+vec((col-1.5)*PV/4, (row-1.5)*PV/4, .022+PV_T/2),
                  (PV*.232, PV*.232, PV_T))
    model.anchor("PV patch", pv+.045*Z)

    dish_axis = vec(0, 0, 1) if stowed else vec(-.27, -.42, .866)
    dish_axis /= np.linalg.norm(dish_axis)
    foot = vec(-.26, .59, top+.02)
    pivot = vec(-.26, .59, top+(DISH_MAST_STOWED if stowed else DISH_MAST_DEPLOYED))
    model.tube("Antenna", "Dish azimuth pedestal", "Titanium", foot, foot+.27*Z, .22)
    model.tube("Antenna", "Dish folding mast", "Carbon composite", foot+.25*Z, pivot, DISH_MAST_RADIUS)
    model.tube("Antenna", "Dish elevation pivot", "Anodized blue",
               pivot+vec(-.24, 0), pivot+vec(.24, 0), .135)
    dish_u = np.cross(vec(0, 1), dish_axis)
    dish_u /= np.linalg.norm(dish_u)
    dish_v = np.cross(dish_axis, dish_u)
    # Revolve the meridian around +Z, then align the axis with the pedestal.
    from build123d import Axis
    r = DISH_R
    profile = [vec(r*u, 0, .24*r*u**2)
               for u in np.linspace(0, 1, DISH_MERIDIAN_STEPS+1)]
    wall = DISH_WALL
    points = profile + [p-wall*Z for p in reversed(profile)]
    reflector = Solid.revolve(Face(Wire.make_polygon(points)), 360, Axis.Z)
    dish_tilt = degrees(np.arccos(dish_axis[2]))
    if not stowed:
        reflector = reflector.rotate(Axis((0, 0, 0), np.cross(Z, dish_axis)), dish_tilt)
    model.add("Antenna", "High-gain parabolic reflector", "Brushed aluminum",
              Pos(*pivot) * reflector)
    # Revolve the same meridian explicitly for mesh formats to close both poles.
    reflector_mesh = trimesh.creation.revolve(np.asarray(points)[::-1, [0, 2]],
                                              sections=DISH_AZIMUTH_STEPS)
    if not stowed:
        reflector_mesh.apply_transform(trimesh.transformations.rotation_matrix(
            np.radians(dish_tilt), np.cross(Z, dish_axis)))
    reflector_mesh.apply_translation(pivot)
    reflector_mesh.fix_normals()
    model.parts[-1].mesh = reflector_mesh
    feed = pivot+dish_axis*r*.93
    model.tube("Antenna", "Feed horn", "Gold Kapton MLI", feed-.12*dish_axis,
               feed+.07*dish_axis, *DISH_FEED_RADII)
    for i in range(3):
        a = 2*pi*i/3
        rim = pivot+r*(cos(a)*dish_u+sin(a)*dish_v)+dish_axis*.20*r
        beam(model, "Antenna", "Feed tripod", "Titanium", rim, feed, DISH_TRIPOD_RADIUS)
    model.anchor("High-gain dish", pivot+r*.62*dish_v+.1*dish_axis)
    model.anchor("Folded dish", pivot+r*.62*dish_v+.1*dish_axis)


def swept_tube(model, group, name, material, points, radius):
    from build123d import Edge
    path = Edge.make_spline([Vector(*point) for point in points])
    plane = Plane(origin=points[0], z_dir=path % 0)
    profile = Face(Wire.make_circle(radius, plane))
    return model.add(group, name, material, Solid.sweep(profile, path))


def sheet(model, group, name, mat, points, height, dense=False):
    if dense:
        # Dense tapes are convex thin strips with planar closed ends.
        bottom = np.array(points)
        top = bottom + height*Z
        n = len(bottom)
        faces = [(0, i+1, i) for i in range(1, n-1)]
        faces += [(n, n+i, n+i+1) for i in range(1, n-1)]
        for i in range(n):
            j = (i+1) % n
            faces.extend(((i, j, j+n), (i, j+n, i+n)))
        mesh = trimesh.Trimesh(np.vstack((bottom, top)), faces, process=False)
        mesh.fix_normals()
        model.mesh(group, name, mat, mesh)
    else:
        model.add(group, name, mat, prism(points, height))


def grid_intervals(polygon, axis, value):
    """Intersect a scan line with a concave film outline."""
    other = 1-axis
    positions = []
    for p, q in zip(polygon, polygon[1:]+polygon[:1]):
        if min(p[axis], q[axis]) <= value < max(p[axis], q[axis]):
            u = (value-p[axis])/(q[axis]-p[axis])
            positions.append(p[other]+u*(q[other]-p[other]))
    positions.sort()
    return zip(positions[::2], positions[1::2])


def boom(model, i, mode, hero=False):
    a = pi/4+i*pi/2
    r, t = vec(cos(a), sin(a)), vec(-sin(a), cos(a))
    corner = SIDE/sqrt(2)-5
    root = HUB*.56 + .43
    tip = corner + TIP_LENGTH*.44
    group = f"Boom {i+1}"

    def p(s, side=0, z=0):
        return s*r+side*t+(BOOM_Z+z)*Z

    if mode == "root":
        start, stop = root, root+ROOT_SAMPLE
    elif mode == "tip":
        start, stop = corner-23, tip
    else:
        start, stop = root, tip
    w = (BOOM_WIDTH)/2
    web = BOOM_WEB
    # Open section with two folded lips and a common narrow flange.
    positive = [(0, 0), (w*.62, -.06), (w, .29), (w, .46),
                (w-web, .46), (w-web, .31), (w*.56, web), (0, web)]
    profile = positive + [(-x, z) for x, z in reversed(positive[1:-1])]
    face = Face(Wire.make_polygon([p(start, x, z) for x, z in profile]))
    model.add(group, "TRAC folded carbon-composite shell", "Carbon composite",
              Solid.extrude(face, (stop-start)*r))
    for sign in (-1, 1):
        beam(model, group, "TRAC flange wear strip", "Titanium",
             p(start, sign*w, .38), p(stop, sign*w, .38), .043)

    def spreader(s, dense):
        width = SPREADER_WIDTH
        bar = .13
        guy = .08
        bar_material = "Carbon composite" if hero else "Titanium"
        guy_material = "Carbon composite" if hero else "Braided edge cord"
        end_z = 1.2 if hero else -.43
        root_z = .79 if hero else -.27
        guy_z = .77 if hero else .04
        for sign in (-1, 1):
            end = p(s, sign*width/2, end_z)
            beam(model, group, "Transverse spreader bar", bar_material,
                 p(s, 0, root_z), end, bar, dense)
            beam(model, group, "Diagonal guy line", guy_material,
                 end, p(min(s+SPREADER_PITCH*.30, stop), 0, guy_z), guy, dense)
            beam(model, group, "Aft guy line", guy_material,
                 end, p(max(s-SPREADER_PITCH*.30, start), 0, guy_z), guy, dense)

    for sign in (-1, 1):
        beam(model, group, "Boom power and metrology loom", "Copper winding",
             p(start, sign*w*.85, .55), p(stop, sign*w*.85, .55), .055)
    if mode == "root":
        z = .06-BOOM_Z
        pts = [p(root-.15, -.36, z), p(stop-.17, -1.01, z),
               p(stop-.17, 1.01, z), p(root-.15, .36, z)]
        sheet(model, "Film roots", "Local aperture film root",
              "Aluminized polyimide", pts, FILM*.40)
        pts = [p(root-.23, -.23, z+.14), p(stop-.21, -.43, z+.14),
               p(stop-.21, .43, z+.14), p(root-.23, .23, z+.14)]
        sheet(model, "Film roots", "Reinforced payout clew",
              "Amber reinforcement laminate", pts, .04)
        for side in (-1, 1):
            beam(model, group, "Root tension link", "Titanium",
                 p(root+.18, side*.47, .11), p(root+.63, side*.82, .29), .052)
        return
    if mode == "tip":
        spreader(corner-10, False)
        for sign in (-1, 1):
            half = SIDE/2
            delta = np.linspace(0, min(18, half*.06), 11)
            inset = SAG*(1-(1-delta/half)**2)
            diagonal = (delta+inset)/sqrt(2)
            cross = (delta-inset)/sqrt(2)
            edge_pts = [p(corner-q, sign*t, .13-BOOM_Z)
                        for q, t in zip(diagonal, cross)]
            swept_tube(model, group, "Leaving parabolic edge cord",
                       "Braided edge cord", edge_pts, CORD/2)
            film_pts = [point-(.13+FILM)*Z for point in edge_pts]
            film_pts.append(p(corner-16, 0, -BOOM_Z-FILM))
            sheet(model, group, "Corner film sample", "Aluminized polyimide",
                  film_pts, FILM)
            sheet(model, group, "Corner reinforcement doubler",
                  "Amber reinforcement laminate",
                  [p(corner, sign*.12, .14-BOOM_Z),
                   p(corner-8.0, sign*.12, .14-BOOM_Z),
                   p(corner-6.2, sign*4.4, .14-BOOM_Z)], .10)
    else:
        for s in np.arange(root+SPREADER_PITCH, corner-15, SPREADER_PITCH):
            spreader(s, True)
        if i == 1:
            model.anchor("Spreader and guy lines", p(root+7*SPREADER_PITCH, 7.5 if hero else 3.3, 1.7 if hero else -.43))
        if i == 3:
            model.anchor("Diagonal TRAC boom", p(corner*(.64 if hero else .61),
                                                 -.975*w if hero else 0, .37 if hero else .41))

    group = f"Tip {i+1}"
    angle = degrees(a)
    housing = p(corner+.51, 0, .02)
    plate(model, group, "Boom tip terminal housing", "Anodized blue",
          housing, (TIP_LENGTH, TIP_HOUSING_WIDTH, TIP_HOUSING_HEIGHT), angle)
    for u in (-2.5, 2.5):
        plate(model, group, "Terminal housing band", "Titanium",
              housing+u*r, (.39, TIP_HOUSING_WIDTH+.09, TIP_HOUSING_HEIGHT+.07), angle)
    for sign in (-1, 1):
        tie = p(corner-.47, sign*1.1, 1.05)
        model.tube(group, "Cord tie-off eye", "Titanium", tie-.28*t,
                   tie+.28*t, *TIP_TIE_RADII)
        spring_from = p(corner-3.7, sign*1.81, .56)
        spring_to = p(corner-.62, sign*1.53, .97)
        direction = spring_to-spring_from
        beam(model, group, "Cord take-up turnbuckle", "Copper winding",
             spring_from, spring_to, .14)
        axis = direction/np.linalg.norm(direction)
        lateral = np.cross(axis, Z)
        lateral /= np.linalg.norm(lateral)
        vertical = np.cross(axis, lateral)
        spring_surface = []
        wire_facets = 8
        for u in np.linspace(0, 1, SPRING_TURNS*20+1):
            theta = 2*pi*SPRING_TURNS*u
            radial = cos(theta)*lateral+sin(theta)*vertical
            center = spring_from+u*direction+SPRING_RADIUS*radial
            for phi in np.arange(wire_facets)*2*pi/wire_facets:
                spring_surface.append(center+SPRING_WIRE_RADIUS*(
                    cos(phi)*radial+sin(phi)*axis))
        faces = []
        ring_count = len(spring_surface)//wire_facets
        for j in range(ring_count-1):
            for k in range(wire_facets):
                a = j*wire_facets+k
                b = j*wire_facets+(k+1)%wire_facets
                faces.extend(((a, b, a+wire_facets), (b, b+wire_facets, a+wire_facets)))
        end_index = (ring_count-1)*wire_facets
        for k in range(1, wire_facets-1):
            faces.extend(((0, k+1, k), (end_index, end_index+k, end_index+k+1)))
        spring_mesh = trimesh.Trimesh(spring_surface, faces)
        spring_mesh.fix_normals()
        model.mesh(group, "Helical tension spring", "Titanium", spring_mesh)
        for pt, sign in ((spring_from, 1), (spring_to, -1)):
            model.tube(group, "Spring seating collar", "Titanium",
                       pt, pt+sign*TIP_SPRING_SEAT_WIDTH*axis, SPRING_RADIUS+.07,
                       TIP_SPRING_SEAT_BORE)
        for j in range(5):
            pt = housing+(j-2)*.9*r+sign*.93*t+.65*Z
            model.tube(group, "Terminal housing captive bolt",
                       "Titanium", pt, pt+.12*Z, .16)


MATERIALS.update({
    "Grade A ice": ((.66,.79,.85), .78,.32),
    "Grade B pewter": ((.57,.65,.72),.83,.33),
    "Grade C bronze": ((.70,.62,.51),.78,.33),
    "Vane foil": ((.54,.76,.80),.72,.30),
    "Trim electrode": ((.16,.41,.52),.60,.29),
    "Sweep limit": ((.96,.56,.25),.12,.34),
})
HALF = SIDE/2
HINGE_U = SIDE*.345
TRIM_U = SIDE*.222
SWING = TILT*.6   # representative command, positive about the spanwise hinge
RADIAL_STATIONS = (3, SIDE*.165, HINGE_U-VANE_CHORD/2-1, HINGE_U+VANE_CHORD/2+1)
GRADES = ("Grade A ice","Grade B pewter","Grade C bronze")
# Film-only grade ratios for the fixed film. Normalize to its allocated mass.
GRADE_RATIOS = (.88,1.0,1.12)
SPLIT = {"film": 880., "frame": 210., "hub": 102., "controls": 72.}
SPLIT["vanes"] = DRY-sum(SPLIT.values())
SPLIT["ballast"] = MEAN-DRY


def local_axes(i):
    return vec(round(cos(i*pi/2)),round(sin(i*pi/2))), vec(-round(sin(i*pi/2)),round(cos(i*pi/2)))


def edge_radius(v):
    # Four equal spans supported at seam ends and intermediate edge stays.
    u = (v+HALF) % (SIDE/4)/(SIDE/4)*2-1
    return HALF - SAG*(cosh(1)-cosh(u))/(cosh(1)-1)


def aperture(m):
    areas = [0.,0.,0.]
    for i in range(4):
        r,t=local_axes(i)
        def p(u,v,z=0):
            return r*u+t*v+z*Z
        def skin(points,grade):
            poly=[p(*pt,-FILM) for pt in points]
            label=f"Fixed film {i+1}.{grade+1}"
            sheet(m,label,"Bonded aluminized polyimide gore",GRADES[grade],poly,FILM)
            areas[grade]+=abs(sum(x[0]*y[1]-x[1]*y[0] for x,y in zip(points,points[1:]+points[:1])))/2
            for axis in (0,1):
                for val in np.arange(-HALF+12.5,HALF,25):
                    for lo,hi in grid_intervals(points,axis,val):
                        if hi-lo<1:continue
                        # Coplanar ribbon surface bonded to film; width exaggerated for legibility.
                        ends=[(val-.48,lo+.4),(val+.48,lo+.4),(val+.48,hi-.4),(val-.48,hi-.4)]
                        if axis:ends=[(b,a) for a,b in ends]
                        sheet(m,"Ripstop","Bonded cross-ply reinforcement","Bonded ripstop tape",
                              [p(*uv,.016+axis*.028) for uv in ends],.022,True)
        a,b,c,d=RADIAL_STATIONS
        skin([(a,-a),(b,-b),(b,b),(a,a)],0)
        skin([(b,-b),(c,-c),(c,c),(b,b)],1)
        w=VANE_SPAN/2+1
        for sign in (-1,1):
            skin([(c,sign*w),(d,sign*w),(d,sign*d),(c,sign*c)],2)
        boundary=[(edge_radius(v),v) for v in np.linspace(-HALF,HALF,65)]
        skin([(d,-d)]+boundary+[(d,d)],2)
        for u in [b,c]:
            sheet(m,"Seams","Grade transition lap","Amber reinforcement laminate",
                  [p(u-.65,-u+1,.07),p(u+.65,-u+1,.07),p(u+.65,u-1,.07),p(u-.65,u-1,.07)],.045)
        for sign in [-1,1]:
            inner,outer=p(a,sign*(a-1),.09),p(HALF-7,sign*(HALF-9),.09)
            v=t*.90
            sheet(m,"Seams","Bias bonded load seam","Bonded seam laminate",
                  [inner-v,outer-v,outer+v,inner+v],.05)
        for j in range(4):
            sub=boundary[16*j:16*j+17]
            sheet(m,"Edge belts","Folded edge load belt","Amber reinforcement laminate",
                  [p(u,v,.08) for u,v in sub]+[p(u-2.1,v,.08) for u,v in sub[::-1]],.09)
            swept_tube(m,"Cords","Suspension cord, catenary bay","Braided edge cord",
                       [p(u-.50,np.clip(v,-HALF+.51,HALF-.51),.24) for u,v in sub],CORD/2)
            v=sub[0][1]
            if j:
                q=p(HALF-2,v,0)
                sheet(m,"Edge belts","Reinforced stay clew","Bonded seam laminate",
                      [q+t*4+.2*Z,q-t*4+.2*Z,q-10*r+.2*Z],.1)
                # Paired ties transfer scallop junction loads back to diagonal booms.
                for sign in (-1,1):
                    br=p(HALF*.72,sign*HALF*.72,-.8)
                    beam(m,"Edge stays","Bridle stay", "Braided edge cord",q-.55*Z,br,.075,True)
        sheet(m,"Doublers","Corner load fan","Amber reinforcement laminate",
              [p(HALF-2,HALF-2,.2),p(HALF-2,HALF-23,.2),
               p(HALF-20,HALF-22,.2),p(HALF-22,HALF-2,.2)],.1)
    return areas


def optics(m,i,limits=False):
    r,t=local_axes(i)
    def p(u,v,z=0):return u*r+v*t+z*Z
    a=radians(SWING)
    def q(u,v,z=0):return p(HINGE_U+u*cos(a),v,1.6+u*sin(a)+z)
    h,w=VANE_CHORD/2,VANE_SPAN/2
    vane=f"Vane {i+1}"
    pivot=f"Hinge {i+1}"
    trim=f"Radial trim {i+1}"
    sheet(m,vane,"Steering foil / active leaf","Vane foil",
          [q(-h,-w),q(h,-w),q(h,w),q(-h,w)],FILM)
    for v in np.linspace(-w,w,11):
        beam(m,vane,"Vane perimeter or bonded batten","Titanium",q(-h,v,.35),q(h,v,.35),.35 if abs(v)==w else .19)
    for u in (-h,0,h):
        beam(m,vane,"Leaf spar","Carbon composite",q(u,-w,.38),q(u,w,.38),.48)
    for v in np.linspace(-w+12.5,w-12.5,10):
        for u in [-h/2,h/2]:
            beam(m,vane,"Leaf bias reinforcement","Bonded seam laminate",q(u-h/2,v-12.5,.34),q(u+h/2,v+12.5,.34),.12,True)
    for sign in (-1,1):
        v=sign*(w+1.8)
        beam(m,pivot,"Fixed opening edge beam","Carbon composite",p(HINGE_U-h-2,v,.5),p(HINGE_U+h+2,v,.5),.6)
        pt=p(HINGE_U,v,0)
        plate(m,pivot,"Hinge saddle", "Anodized blue",pt+.8*Z,(5,3.3,1.3),90*i)
        m.tube(pivot,"Hinge journal","Titanium",q(0,sign*(w-.6)),q(0,sign*(w+3.5)),.75)
        m.tube(pivot,"Output crank boss","Copper winding",q(0,sign*(w+2.8)),q(0,sign*(w+3.9)),1.)
        A=p(HINGE_U-5.6,sign*(w+3.5),.75)
        B=p(HINGE_U+1.2,sign*(w+3.5),3.8)
        beam(m,pivot,"Crank lever", "Anodized blue",q(0,sign*(w+3.5)),B,.41)
        mid=A+.61*(B-A)
        beam(m,pivot,"Actuator cylinder","Copper winding",A,mid,.56)
        beam(m,pivot,"Polished piston rod","Brushed aluminum",mid,B,.26)
        for name,end in [('Fixed clevis',A),('Rod end',B)]:
            m.tube(pivot,name,"Titanium",end-.55*t,end+.55*t,.44,.14)
        for u in (-1.9,1.9):
            for s in (-.96,.96):
                pt=p(HINGE_U+u,v+s,1.46)
                m.tube(pivot,"Captive saddle stud","Brushed aluminum",pt,pt+.16*Z,.17)
        for u in np.arange(-4,4,1.5):
            beam(m,pivot,"Encoder harness", "Launch restraint orange",p(HINGE_U+u,v+sign*1.2,1.1),p(HINGE_U+u+1.5,v+sign*1.2,1.1),.12)
    # Individually addressed electrochromic sectors, with separate electrodes.
    hw,hh=TRIM_SPAN/2,TRIM_CHORD/2
    for n in range(10):
        for j in range(2):
            v0=-hw+n*TRIM_SPAN/10;u0=TRIM_U-hh+j*hh
            sheet(m,trim,"Addressable optical cell","Trim electrode",
                  [p(u0,v0,.12),p(u0+hh,v0,.12),p(u0+hh,v0+TRIM_SPAN/10,.12),p(u0,v0+TRIM_SPAN/10,.12)],.13)
    for v in np.linspace(-hw,hw,11):
        beam(m,trim,"Electrode busbar","Copper winding",p(TRIM_U-hh,v,.30),p(TRIM_U+hh,v,.30),.26)
    for u in (TRIM_U-hh,TRIM_U+hh):
        beam(m,trim,"Flexible edge bus","Titanium",p(u,-hw,.29),p(u,hw,.29),.37)
    for v in (-hw,hw):
        start=p(TRIM_U,v,.32)
        beam(m,trim,"Trim drive flex", "Copper winding",start,p(TRIM_U,np.sign(v)*TRIM_U,.42),.25)
    if limits:
        # A wedge on each side of the common shaft. The cylindrical outer
        # surface follows the commanded rotation through the full angular arc.
        for sign in (-1,1):
            cross=[p(HINGE_U,-w,1.6)]
            for ang in np.linspace(-radians(TILT),radians(TILT),9):
                cross.append(p(HINGE_U+sign*h*cos(ang),-w,1.6+sign*h*sin(ang)))
            shape=Solid.extrude(Face(Wire.make_polygon(cross)),2*w*t)
            m.add("Sweep","Swept envelope (display aid)","Sweep limit",shape)
            for ang in [-radians(TILT),radians(TILT)]:
                u=HINGE_U+sign*h*cos(ang);z=1.6+sign*h*sin(ang)
                beam(m,"Limits","Command stop line","Launch restraint orange",p(u,-w,z),p(u,w,z),.38)

POD_X = (-1.53,-.51,.51,1.53)
POD_Y = -1.16
POD_Z = -1.25

def fixture(m,g,base,axis,r=.13):
    """Common spigot, annular capture groove and conical lead-in."""
    for name,a,b,radius,tip,mat in [
        ("Grapple flange",0,.28,1.55,None,"Titanium"),
        ("Grapple neck",.28,1.3,.70,None,"Copper winding"),
        ("Capture shoulder",1.30,1.63,1.08,None,"Titanium"),
        ("Conical grapple pilot",1.63,2.15,1.08,.42,"Brushed aluminum")]:
        m.tube(g,name,mat,base+axis*a*r,base+axis*b*r,r*radius,tip=None if tip is None else r*tip)


def service_hardware(m):
    for k,x in enumerate(POD_X):
        for s in (-1,1):
            y=POD_Y
            plate(m,"Ballast rack","Transfer channel web","Anodized blue",vec(x+s*.44,y,POD_Z),(.085,2.66,.76))
            plate(m,"Ballast rack","Lower rail flange","Titanium",vec(x+s*.403,y,POD_Z-.34),(.155,2.66,.095))
            for yy in (y-1.18,y,y+1.18):
                m.tube("Ballast rack","Channel anchor stud","Brushed aluminum",vec(x+s*.44,yy,-.89),vec(x+s*.44,yy,-.70),.065)
        rear=vec(x,POD_Y+1.28,POD_Z)
        plate(m,"Ballast rack","Port plate","Ceramic",rear,(.75,.12,.62))
        m.tube("Ballast rack","Blind-mate ballast port","Titanium",rear-.08*vec(0,1),rear-.23*vec(0,1),.17,.095)
        for s in (-1,1):
            pt=vec(x+s*.39,POD_Y-1.36,POD_Z)
            plate(m,"Ballast rack","Over-center latch jaw","Launch restraint orange",pt,(.12,.25,.23))
            m.tube("Ballast rack","Latch swivel pin","Titanium",pt-.09*vec(1,0),pt+.09*vec(1,0),.063)
        g=f"Ballast cassette {k+1}"
        c=vec(x,POD_Y,POD_Z)
        plate(m,g,"Removable ballast cassette","Gold Kapton MLI",c,(.74,2.30,.53))
        for yy in (-1.15,-.56,.56,1.15):
            plate(m,g,"Retaining strap or endplate","Titanium",c+vec(0,yy),(.76,.055,.57))
        for xx in (-.25,.25):
            for zz in (-.18,.18):
                b=c+vec(xx,-1.19,zz)
                m.tube(g,"Faceplate screw","Brushed aluminum",b,b+vec(0,-.05),.036)
        fixture(m,g,c+vec(0,-1.18),vec(0,-1),.12)
        for stripe in range(k+1):
            plate(m,g,"Optical identity stripe","Ceramic",c+vec(.21,-.85+stripe*.085,.275),(.23,.04,.014))
    for side in (-1,1):
        base=vec(side*1.68,.05,.80)
        end=base+vec(side*.36,.12,1.32)
        plate(m,"Metrology","Mast shoe","Anodized blue",base,(.33,.36,.14))
        beam(m,"Metrology","Fold-out film survey mast","Carbon composite",base,end,.066)
        beam(m,"Metrology","Mast brace","Titanium",base+vec(0,.34),end-.34*Z,.034)
        beam(m,"Metrology","Camera flex","Copper winding",base+.065*vec(1,0),end+.065*vec(1,0),.019)
        for j in (-1,1):
            pt=end+j*.13*vec(0,1)
            plate(m,"Metrology","Laser / camera head","Ceramic",pt,(.25,.22,.18))
            axis=vec(.78*side,-.24,-.42);axis/=np.linalg.norm(axis)
            m.tube("Metrology","Slope sensor baffle","Vented black alloy",pt+.09*axis,pt+.29*axis,.091,.068)
            m.tube("Metrology","Slope sensor objective","Optical glass",pt+.16*axis,pt+.21*axis,.068)
        sun=vec(side*.74,-1.58,.82)
        plate(m,"Sun sensors","Sun sensor pedestal","Anodized blue",sun,(.27,.23,.13))
        plate(m,"Sun sensors","Slit mask","Ceramic",sun+.085*Z,(.22,.18,.05))
        plate(m,"Sun sensors","Slit window","Optical glass",sun+.114*Z,(.14,.04,.008))
    dock=vec(-.84,-2.05,.04)
    plate(m,"Dock","Vehicle capture hardpoint","Anodized blue",dock,(.81,.22,.65))
    fixture(m,"Dock",dock+vec(0,-.12),vec(0,-1),.23)
    for k in [-1,1]:
        for j in [-1,1]:
            start=dock+vec(.31*k,-.14,.24*j)
            m.tube("Dock","Hardpoint bolt","Titanium",start,start+vec(0,-.06),.047)
    # Existing film-reel drums receive indexed end-cap interfaces for exchange.
    for i in range(4):
        r,t=local_axes(i)
        end=(HUB/2+.01)*r+(.58+.51*CANISTER_L+.065)*t+(DEPTH/2+.40)*Z
        fixture(m,"Canisters",end,t,.11)


def servicer(m):
    g="Service tug"
    c=vec(.4,-6.2,-.06)
    body= [(x,y) for x,y in [(-.94,-.74),(-.68,-1),(.68,-1),(.94,-.74),(.94,.74),(.68,1),(-.68,1),(-.94,.74)]]
    for z,thick,mat in [(-.61,.13,"Titanium"),(-.48,.91,"Ceramic"),(.43,.13,"Anodized blue")]:
        m.add(g,"Collection vehicle chassis",mat,prism([c+vec(x,y,z) for x,y in body],thick))
    for side in (-1,1):
        for yy in (-.53,.55):
            pt=c+vec(side*.92,yy,-.05)
            plate(m,g,"Tug jet manifold","Anodized blue",pt,(.19,.34,.31))
            for dz in [-.085,.085]:
                a=pt+vec(side*.10,0,dz)
                m.tube(g,"Maneuvering jet bell","Titanium",a,a+vec(side*.22,0,dz*.5),.043,.03,.095)
        center=c+vec(side*2.09,-.33,.12)
        beam(m,g,"Array hinge axle","Titanium",c+vec(side*.85,-.33,.12),center,.084)
        plate(m,g,"Solar paddle frame","Brushed aluminum",center,(1.83,1.13,.06))
        for i in range(6):
            for j in range(4):
                plate(m,g,"Solar cell","Solar cells",center+vec((i-2.5)*.29,(j-1.5)*.265,.043),(.269,.247,.022))
        for yy in (-.65,0,.65):
            plate(m,g,"Service compartment band","Gold Kapton MLI",c+vec(side*.95,yy,-.06),(.02,.30,.63))
    for face in (-1,1):
        for k in range(3):
            y=c[1]+face*.955
            pt=vec(c[0]+(k-1)*.40,y,c[2]-.06)
            plate(m,g,"Access cover", "Titanium", pt,(.37,.12,.62))
            plate(m,g,"Insulated access blanket","Gold Kapton MLI",pt+vec(0,face*.07),(.32,.035,.53))
            for x in (-.13,.13):
                for z in (-.22,.22):
                    v=pt+vec(x,face*.077,z)
                    m.tube(g,"Door captive stud","Brushed aluminum",v,v+vec(0,face*.04),.026)
    for side in (-1,1):
        pt=c+vec(side*.73,.67,.54)
        m.tube(g,"Rendezvous camera collar","Anodized blue",pt,pt+.17*Z,.12)
        m.tube(g,"Rendezvous lens","Optical glass",pt+.17*Z,pt+.19*Z,.085)
    # Cradle for returned film drum. Rollers and keeper jaws on both cheeks.
    drum=c+vec(.04,-.25,.87)
    m.tube(g,"Returned reel sleeve","Copper winding",drum-.61*vec(1,0),drum+.61*vec(1,0),.28)
    for x in (-.64,.64):
        pt=drum+vec(x,0)
        m.tube(g,"Reel cheek","Brushed aluminum",pt,pt+vec(.05,0),.35)
        plate(m,g,"Canister cradle","Anodized blue",pt-vec(0,0,.21),(.12,.58,.38))
    arm=[c+vec(-.35,.62,.55),vec(-1.03,-4.58,1.17),vec(-1.89,-3.47,.85),vec(-.84,-2.69,.04)]
    for i,(a,b) in enumerate(zip(arm,arm[1:])):
        vecarm=b-a; middle=a+.69*vecarm
        beam(m,g,"Manipulator link","Ceramic",a,b,.125 if i<2 else .079)
        beam(m,g,"Actuator sleeve","Anodized blue",a,middle,.15 if i<2 else .1)
        m.tube(g,"Rotary joint cap","Copper winding",a-.17*vec(1,0),a+.17*vec(1,0),.192)
        beam(m,g,"Manipulator umbilical","Copper winding",a+.13*Z,b+.13*Z,.025)
    for i,joint in enumerate(arm[:-1]):
        for sign in (-1,1):
            end=joint+sign*.18*vec(1,0)
            m.tube(g,"Manipulator bearing flange","Titanium",end,end+sign*.026*vec(1,0),.187)
            for a in np.arange(6)*pi/3:
                head=end+sign*.028*vec(1,0)+vec(0,cos(a)*.13,sin(a)*.13)
                m.tube(g,"Joint cover screw","Vented black alloy",head,head+sign*.013*vec(1,0),.023)
    for side in [-1,1]:
        beam(m,g,"Capture jaw","Titanium",arm[-1]+vec(side*.13,-.12),arm[-1]+vec(side*.08,.13),.045)


def local_hub():
    model=Model()
    hub(model)
    service_hardware(model)
    return model


def assembly():
    model=local_hub()
    for k in range(4):
        boom(model,k,"deployed")
        tip_load_links(model,k)
        spreader_fittings(model,k)
        optics(model,k)
    areas=aperture(model)
    return model,areas

def tip_load_links(m,i):
    a=pi/4+i*pi/2
    r,t=vec(cos(a),sin(a)),vec(-sin(a),cos(a))
    corner=SIDE/sqrt(2)-5
    for sign in (-1,1):
        housing=r*(corner-.47)+sign*1.1*t+Z*(BOOM_Z+1.05)
        clew=r*(corner+3.3)+sign*1.40*t+.32*Z
        beam(m,f"Tip {i+1}","Edge-cord clevis link","Titanium",housing,clew,.18)
        m.tube(f"Tip {i+1}","Doubler load button","Anodized blue",clew-.16*Z,clew+.18*Z,.49,.12)
        root=(corner-3.7)*r+sign*1.81*t+(BOOM_Z+.56)*Z
        terminal=(corner-4.3)*r+sign*.72*t+(BOOM_Z+.27)*Z
        beam(m,f"Tip {i+1}","Take-up anchor ear","Anodized blue",root,terminal,.28)
        near=corner-2.
        cable=(near*r+sign*.72*t+(BOOM_Z+.55)*Z)
        m.tube(f"Tip {i+1}","Harness strain relief","Vented black alloy",cable,cable+.56*r,.11)

def markings():
    rows=[]
    def label(group,text,at,height,rotation=(0,0,0)):
        rows.append(dict(group=group,text=text,at_m=at,height_m=height,rotation_deg=rotation))
    for k,x in enumerate(POD_X):
        label(f"Ballast cassette {k+1}",f"BT  /  0{k+1}",(x,POD_Y-.26,POD_Z+.267),.145)
        label(f"Ballast cassette {k+1}",f"B0{k+1}",(x,POD_Y-1.181,POD_Z+.18),.092,(90,0,0))
    label("Service tug","REEL   /   02",(.42,-5.86,.502),.13)
    label("Bus","S   /   04",(.18,-1.52,.804),.14)
    label("Canisters","REWIND",(.58,-2.469,1.15),.082,(90,0,0))
    return rows

def spreader_fittings(m,i):
    a=pi/4+i*pi/2
    r,t=vec(cos(a),sin(a)),vec(-sin(a),cos(a))
    root=HUB*.56+.43
    group=f"Boom {i+1}"
    for s in np.arange(root+SPREADER_PITCH,SIDE/sqrt(2)-20,SPREADER_PITCH):
        base=s*r+BOOM_Z*Z
        plate(m,group,"Spreader saddle and harness keeper","Anodized blue",base-.14*Z,
              (.72,BOOM_WIDTH+.18,.26),degrees(a))
        for sign in (-1,1):
            pt=base+sign*t*SPREADER_WIDTH/2-.43*Z
            m.mesh(group,"Guy termination swage","Copper winding",
                   cylinder_mesh(pt-.20*t,pt+.20*t,.23,10))
            keeper=base+sign*t*BOOM_WIDTH*.425+.40*Z
            m.mesh(group,"Loom strain relief","Vented black alloy",
                   cylinder_mesh(keeper-.16*r,keeper+.16*r,.11,10))
