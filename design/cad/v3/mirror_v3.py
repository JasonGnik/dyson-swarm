"""Build the deployed and stowed mirror. Run with the design Python environment.

STEP and STL use mm. GLB and render inputs use metres.
Run with --render-data DIRECTORY to stage the Blender view meshes and metadata.
"""
import argparse
from collections import defaultdict
from dataclasses import dataclass
import json
from math import ceil, cos, degrees, pi, sin, sqrt
from pathlib import Path

from build123d import (Box, Color, Compound, Face, Plane, Pos, Rot, Solid, Vector,
                       Wire, export_step)
import numpy as np
import trimesh

import mirror_detail as d
from v3_params import EXPORTS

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
        shape.color = Color(*srgb_linear(d.MATERIALS[material][0]))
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
    h, depth = d.HUB, d.DEPTH
    cut = h * .16
    half = h / 2
    top = depth / 2
    outline = [(-half+cut, -half), (half-cut, -half), (half, -half+cut),
               (half, half-cut), (half-cut, half), (-half+cut, half),
               (-half, half-cut), (-half, -half+cut)]
    for name, z, thick, mat in [
        ("Octagonal primary equipment bus", -top+d.DECK_LIP, depth-2*d.DECK_LIP, "Gold Kapton MLI"),
        ("Upper machined deck", top-d.DECK_LIP, d.DECK_THICKNESS, "Brushed aluminum"),
        ("Lower shear deck", -top-.05, d.DECK_THICKNESS, "Titanium"),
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
        wheel = loc(h*.28, h*.27, top+.04)
        plate(model, "Wheels", "Wheel isolation foot", "Titanium",
              wheel, (d.WHEEL_R*2.45, d.WHEEL_R*2.45, d.WHEEL_MOUNT_HEIGHT), angle)
        model.tube("Wheels", f"Reaction wheel {i+1} housing", "Vented black alloy",
                   wheel, wheel+d.WHEEL_BODY_HEIGHT*Z, d.WHEEL_R)
        model.tube("Wheels", "Wheel cover", "Brushed aluminum",
                   wheel+d.WHEEL_LID_BOTTOM*Z, wheel+d.WHEEL_LID_TOP*Z, d.WHEEL_R*.92)
        model.tube("Wheels", "Wheel cover bearing cap", "Anodized blue",
                   wheel+(d.WHEEL_LID_TOP-.01)*Z, wheel+d.WHEEL_CAP_TOP*Z, d.WHEEL_R*.36)
        for j in range(10):
            bolt = wheel + d.WHEEL_R*.78*vec(cos(j*pi/5), sin(j*pi/5), 0)
            model.tube("Wheels", "Wheel cover fastener", "Titanium", bolt+d.WHEEL_LID_TOP*Z,
                       bolt+.506*Z, .034)
        if i == 0:
            model.anchor("Reaction wheel housings", wheel+.52*Z)

        block = loc(half+.07, -.50, -.25)
        plate(model, "RCS", f"RCS quad {i+1} manifold", "Anodized blue",
              block, d.RCS_MANIFOLD, angle)
        for j, (u, v) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
            base = block + u*.177*y + v*.139*Z + .10*x
            direction = x + .25*u*y + .33*v*Z
            model.tube("RCS", "Thruster throat", "Copper winding", base,
                       base+.12*direction, d.RCS_THROAT_RADIUS)
            end = base+.37*direction
            outer = circular(base+.105*direction, end, d.RCS_BELL_RADII[0], tip_radius=d.RCS_BELL_RADII[1])
            inner = circular(base+.173*direction, end+.005*direction, d.RCS_BELL_BORE[0],
                             tip_radius=d.RCS_BELL_BORE[1])
            model.add("RCS", f"RCS nozzle {i+1}.{j+1}", "Titanium", outer-inner)
        if i == 3:
            model.anchor("RCS nozzle quads", block+.35*x)

        # Tangential drum axis, with the carrier centered on each diagonal.
        r = (x+y)/sqrt(2)
        t = (-x+y)/sqrt(2)
        drum = r*h*.56 + vec(0, 0, -.05)
        start, end = drum-t*d.SPOOL_SPAN/2, drum+t*d.SPOOL_SPAN/2
        model.tube("Spools", f"Deployment spool {i+1}", "Carbon composite",
                   start, end, d.SPOOL_R*.80)
        for side in (-1, 1):
            flange = drum+side*t*d.SPOOL_SPAN/2
            model.tube("Spools", "Drum cheek", "Brushed aluminum",
                       flange, flange+side*t*d.DRUM_CHEEK_WIDTH, d.SPOOL_R)
            model.tube("Spools", "Bearing collar", "Anodized blue",
                       flange+side*t*.08, flange+side*t*.23, d.SPOOL_R*.56)
        model.tube("Spools", "Geared deployment motor", "Vented black alloy",
                   end+.14*t, end+(.14+d.DRUM_MOTOR_SPAN)*t, d.SPOOL_R*.46)
        for j in range(7):
            base = end+(.14+j*.038)*t
            model.tube("Spools", "Motor cooling rib", "Titanium",
                       base, base+.011*t, d.SPOOL_R*.53)
        for j in range(10):
            center = start+t*(j+.5)*d.SPOOL_SPAN/10
            model.tube("Spools", "Coiled boom turn" if stowed else "Drum winding track",
                       "Carbon composite" if stowed else "Titanium",
                       center-.013*t, center+.013*t,
                       d.SPOOL_R*(.94 if stowed else .81))
        for z in (-.59, .51):
            plate(model, "Spools", "Radial deployment yoke", "Anodized blue",
                  drum-.23*r+(z+.05)*Z, (.95, 1.44, .11), angle+45)
        for z in (-.26, .14):
            model.tube("Spools", "Payout guide roller", "Ceramic",
                       start+.49*r+(z+.05)*Z, end+.49*r+(z+.05)*Z, d.PAYOUT_ROLLER_RADIUS)
        if i == 3:
            model.anchor("Deployment spools", drum-.22*t+.34*r+.18*Z)
            model.anchor("Coiled TRAC booms", drum+.46*r+.29*Z)

        center = loc(half+.01, .58, top+.40)
        left, right = center-.5*d.CANISTER_L*y, center+.5*d.CANISTER_L*y
        model.tube("Canisters", f"Film storage canister {i+1}", "Gold Kapton MLI",
                   left, right, d.CANISTER_R)
        for side in (-1, 1):
            endcap = center+side*y*.51*d.CANISTER_L
            model.tube("Canisters", "Canister end cap", "Brushed aluminum", endcap,
                       endcap+side*.065*y, d.CANISTER_R*1.06)
        plate(model, "Canisters", "Film exit slot frame", "Titanium",
              center+d.CANISTER_R*.91*x, (.13, d.CANISTER_L*.84, .20), angle)
        plate(model, "Canisters", "Folded film payout mouth", "Aluminized polyimide",
              center+d.CANISTER_R*1.12*x, (.035, d.CANISTER_L*.74, .085), angle)
        if i == 3:
            model.anchor("Film roll canisters", center+.40*x+.12*Z)

        patch = loc(half+.065, .59, .16)
        plate(model, "Patch antennas", "Low-gain patch antenna", "Ceramic", patch,
              d.LOW_GAIN_PATCH, angle)
        plate(model, "Patch antennas", "Patch radiator metallization", "Copper winding",
              patch+.051*x, d.PATCH_RADIATOR, angle)

    for i, (x, y) in enumerate(((-.78, -.72), (.18, -.85), (.68, .25))):
        base = vec(x, y, top+.15)
        plate(model, "Avionics", f"Avionics module {i+1}", "Anodized blue",
              base, d.AVIONICS_MODULE_SIZE)
        for j in range(8):
            plate(model, "Avionics", "Avionics cooling fin", "Brushed aluminum",
                  base+vec((j-3.5)*.073, 0, .177), d.AVIONICS_FIN_SIZE)
        for j in range(3):
            start = base+vec((j-1)*.15, -.24, -.06)
            model.tube("Avionics", "Harness backshell", "Titanium", start,
                       start+vec(0, -.14), d.HARNESS_BACKSHELL_RADIUS)
            points = [start+vec(0, -.12), start+vec(0, -.25),
                      start+vec(-.12, -.30, -.06), start+vec(-.37, -.30, -.08)]
            for p, q in zip(points, points[1:]):
                beam(model, "Avionics", "Harness service loop", "Copper winding", p, q, d.HARNESS_RADIUS)
    model.anchor("Avionics modules", vec(.18, -.89, top+.34))

    for i, (x, y, axis) in enumerate([(-1.25, -.17, vec(-.53, -.44, .73)),
                                      (1.18, .43, vec(.72, -.40, .57))]):
        base = vec(x, y, top+.12)
        axis /= np.linalg.norm(axis)
        plate(model, "Trackers", "Tracker wedge mount", "Anodized blue", base,
              d.TRACKER_MOUNT)
        exit_point = base + axis*d.TRACKER_LENGTH
        model.tube("Trackers", f"Star tracker {i+1} optical baffle",
                   "Vented black alloy", base+axis*.14, exit_point, d.TRACKER_BAFFLE_OUTER_R, d.TRACKER_BAFFLE_INNER_R)
        model.tube("Trackers", "Objective lens", "Optical glass",
                   base+axis*.53, base+axis*.56, d.TRACKER_BAFFLE_INNER_R)
        for j in range(4):
            ring = exit_point-axis*(.035+j*.091)
            model.tube("Trackers", "Baffle stiffening ring", "Titanium",
                       ring, ring+axis*.022, .204, d.TRACKER_BAFFLE_INNER_R)
        if i == 0:
            model.anchor("Star tracker baffles", exit_point)

    pv = vec(.34, -.31, top+.15)
    plate(model, "PV", "PV substrate", "Brushed aluminum", pv,
          (d.PV*1.15, d.PV*1.15, d.PV_CARRIER_THICKNESS))
    for row in range(4):
        for col in range(4):
            plate(model, "PV", "PV cell", "Solar cells",
                  pv+vec((col-1.5)*d.PV/4, (row-1.5)*d.PV/4, .022+d.PV_T/2),
                  (d.PV*.232, d.PV*.232, d.PV_T))
    model.anchor("PV patch", pv+.045*Z)

    dish_axis = vec(0, 0, 1) if stowed else vec(-.27, -.42, .866)
    dish_axis /= np.linalg.norm(dish_axis)
    foot = vec(-.26, .59, top+.02)
    pivot = vec(-.26, .59, top+(d.DISH_MAST_STOWED if stowed else d.DISH_MAST_DEPLOYED))
    model.tube("Antenna", "Dish azimuth pedestal", "Titanium", foot, foot+.27*Z, .22)
    model.tube("Antenna", "Dish folding mast", "Carbon composite", foot+.25*Z, pivot, d.DISH_MAST_RADIUS)
    model.tube("Antenna", "Dish elevation pivot", "Anodized blue",
               pivot+vec(-.24, 0), pivot+vec(.24, 0), .135)
    dish_u = np.cross(vec(0, 1), dish_axis)
    dish_u /= np.linalg.norm(dish_u)
    dish_v = np.cross(dish_axis, dish_u)
    # Revolve the meridian around +Z, then align the axis with the pedestal.
    from build123d import Axis
    r = d.DISH_R
    profile = [vec(r*u, 0, .24*r*u**2)
               for u in np.linspace(0, 1, d.DISH_MERIDIAN_STEPS+1)]
    wall = d.DISH_WALL
    points = profile + [p-wall*Z for p in reversed(profile)]
    reflector = Solid.revolve(Face(Wire.make_polygon(points)), 360, Axis.Z)
    dish_tilt = degrees(np.arccos(dish_axis[2]))
    if not stowed:
        reflector = reflector.rotate(Axis((0, 0, 0), np.cross(Z, dish_axis)), dish_tilt)
    model.add("Antenna", "High-gain parabolic reflector", "Brushed aluminum",
              Pos(*pivot) * reflector)
    # Revolve the same meridian explicitly for mesh formats to close both poles.
    reflector_mesh = trimesh.creation.revolve(np.asarray(points)[::-1, [0, 2]],
                                              sections=d.DISH_AZIMUTH_STEPS)
    if not stowed:
        reflector_mesh.apply_transform(trimesh.transformations.rotation_matrix(
            np.radians(dish_tilt), np.cross(Z, dish_axis)))
    reflector_mesh.apply_translation(pivot)
    reflector_mesh.fix_normals()
    model.parts[-1].mesh = reflector_mesh
    feed = pivot+dish_axis*r*.93
    model.tube("Antenna", "Feed horn", "Gold Kapton MLI", feed-.12*dish_axis,
               feed+.07*dish_axis, *d.DISH_FEED_RADII)
    for i in range(3):
        a = 2*pi*i/3
        rim = pivot+r*(cos(a)*dish_u+sin(a)*dish_v)+dish_axis*.20*r
        beam(model, "Antenna", "Feed tripod", "Titanium", rim, feed, d.DISH_TRIPOD_RADIUS)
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


def aperture(model, hero=False):
    half = d.SIDE/2
    samples = max(32, ceil(d.SIDE/16))
    for i in range(4):
        a = i*pi/2
        r, t = vec(cos(a), sin(a)), vec(-sin(a), cos(a))

        def edge(u):
            return (half-d.SAG*(1-u*u))*r+u*half*t

        boundary = [edge(u) for u in np.linspace(-1, 1, samples+1)]
        polygon = [d.FILM_ROOT*(r-t)/sqrt(2)] + boundary + [
            d.FILM_ROOT*(r+t)/sqrt(2)]
        sheet(model, "Aperture", f"Aluminized film panel {i+1}",
              "Aluminized polyimide", [p+d.GAP*r-d.FILM*Z for p in polygon], d.FILM)
        for axis in (0, 1):
            u, v = (vec(1, 0), vec(0, 1)) if axis == 0 else (vec(0, 1), vec(1, 0))
            for value in np.arange(-half+d.GRID_PITCH/2, half, d.GRID_PITCH):
                width = (d.HERO_GRID_WIDTH if hero else d.GRID_WIDTH)/2
                low = list(grid_intervals(polygon, axis, value-width))
                high = list(grid_intervals(polygon, axis, value+width))
                for (p0, p1), (q0, q1) in zip(low, high):
                    start, end = max(p0, q0), min(p1, q1)
                    if end-start < .05:
                        continue
                    pts = [(value-width)*u+start*v, (value+width)*u+start*v,
                           (value+width)*u+end*v, (value-width)*u+end*v]
                    z = .012+axis*.028
                    sheet(model, "Ripstop", "Bonded ripstop tape", "Bonded ripstop tape",
                          [p+z*Z for p in pts], .026, dense=True)
        corner = boundary[-1]
        radial = (r+t)/sqrt(2)
        tangent = (-r+t)/sqrt(2)
        inner = radial*d.FILM_ROOT
        seam_width = (d.HERO_SEAM_WIDTH if hero else d.SEAM_WIDTH)/2
        tip = corner-radial*d.DOUBLER*.42
        pts = [inner+seam_width*tangent, inner-seam_width*tangent,
               tip-seam_width*tangent, tip+seam_width*tangent]
        sheet(model, "Seams", f"Diagonal bonded seam {i+1}", "Bonded seam laminate",
              [p+.07*Z for p in pts], .070)
        lo = edge(1-d.DOUBLER/half)
        hi = corner-d.DOUBLER*r + d.SAG*(2*d.DOUBLER/half)*t*-1
        pts = [corner, lo, corner-d.DOUBLER*radial*1.38, hi]
        sheet(model, "Seams", f"Corner doubler {i+1}", "Amber reinforcement laminate",
              [p+.11*Z for p in pts], .12)

        # A single swept solid follows the analytic parabolic planform.
        swept_tube(model, "Cords", f"Parabolic edge tension cord {i+1}",
                   "Braided edge cord", [p+.13*Z for p in boundary],
                   (d.HERO_CORD_DIAMETER if hero else d.CORD)/2)
    model.anchor("Aluminized film panel", vec(-.17*d.SIDE, -.27*d.SIDE))
    model.anchor("Ripstop tape grid", vec(-.29*d.SIDE, -half+17.5*d.GRID_PITCH, .066))
    model.anchor("Bonded diagonal seam", vec(.26*d.SIDE-2.1*hero, .26*d.SIDE+2.1*hero, .14))
    model.anchor("Parabolic edge cord", vec(.23*d.SIDE, -half+d.SAG*(1-.46**2), .13))


def boom(model, i, mode, hero=False):
    a = pi/4+i*pi/2
    r, t = vec(cos(a), sin(a)), vec(-sin(a), cos(a))
    corner = d.SIDE/sqrt(2)
    root = d.HUB*.56 + .43
    tip = corner + d.TIP_LENGTH*.44
    group = f"Boom {i+1}"

    def p(s, side=0, z=0):
        return s*r+side*t+(d.BOOM_Z+z)*Z

    if mode == "root":
        start, stop = root, root+d.ROOT_SAMPLE
    elif mode == "tip":
        start, stop = corner-23, tip
    else:
        start, stop = root, tip
    w = (d.HERO_BOOM_WIDTH if hero else d.BOOM_WIDTH)/2
    web = d.BOOM_WEB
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
        width = d.HERO_SPREADER_WIDTH if hero else d.SPREADER_WIDTH
        bar = d.HERO_SPREADER_RADIUS if hero else .13
        guy = d.HERO_GUY_RADIUS if hero else .08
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
                 end, p(min(s+d.SPREADER_PITCH*.30, stop), 0, guy_z), guy, dense)
            beam(model, group, "Aft guy line", guy_material,
                 end, p(max(s-d.SPREADER_PITCH*.30, start), 0, guy_z), guy, dense)

    if mode == "root":
        z = .06-d.BOOM_Z
        pts = [p(root-.15, -.36, z), p(stop-.17, -1.01, z),
               p(stop-.17, 1.01, z), p(root-.15, .36, z)]
        sheet(model, "Film roots", "Local aperture film root",
              "Aluminized polyimide", pts, d.FILM*.40)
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
            half = d.SIDE/2
            delta = np.linspace(0, min(18, half*.06), 11)
            inset = d.SAG*(1-(1-delta/half)**2)
            diagonal = (delta+inset)/sqrt(2)
            cross = (delta-inset)/sqrt(2)
            edge_pts = [p(corner-q, sign*t, .13-d.BOOM_Z)
                        for q, t in zip(diagonal, cross)]
            swept_tube(model, group, "Leaving parabolic edge cord",
                       "Braided edge cord", edge_pts, d.CORD/2)
            film_pts = [point-(.13+d.FILM)*Z for point in edge_pts]
            film_pts.append(p(corner-16, 0, -d.BOOM_Z-d.FILM))
            sheet(model, group, "Corner film sample", "Aluminized polyimide",
                  film_pts, d.FILM)
            sheet(model, group, "Corner reinforcement doubler",
                  "Amber reinforcement laminate",
                  [p(corner, sign*.12, .14-d.BOOM_Z),
                   p(corner-8.0, sign*.12, .14-d.BOOM_Z),
                   p(corner-6.2, sign*4.4, .14-d.BOOM_Z)], .10)
    else:
        for s in np.arange(root+d.SPREADER_PITCH, corner-15, d.SPREADER_PITCH):
            spreader(s, True)
        if i == 1:
            model.anchor("Spreader and guy lines", p(root+7*d.SPREADER_PITCH, 7.5 if hero else 3.3, 1.7 if hero else -.43))
        if i == 3:
            model.anchor("Diagonal TRAC boom", p(corner*(.64 if hero else .61),
                                                 -.975*w if hero else 0, .37 if hero else .41))

    group = f"Tip {i+1}"
    angle = degrees(a)
    housing = p(corner+.51, 0, .02)
    plate(model, group, "Boom tip terminal housing", "Anodized blue",
          housing, (d.TIP_LENGTH, d.TIP_HOUSING_WIDTH, d.TIP_HOUSING_HEIGHT), angle)
    for u in (-2.5, 2.5):
        plate(model, group, "Terminal housing band", "Titanium",
              housing+u*r, (.39, d.TIP_HOUSING_WIDTH+.09, d.TIP_HOUSING_HEIGHT+.07), angle)
    for sign in (-1, 1):
        tie = p(corner-.47, sign*1.1, 1.05)
        model.tube(group, "Cord tie-off eye", "Titanium", tie-.28*t,
                   tie+.28*t, *d.TIP_TIE_RADII)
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
        for u in np.linspace(0, 1, d.SPRING_TURNS*20+1):
            theta = 2*pi*d.SPRING_TURNS*u
            radial = cos(theta)*lateral+sin(theta)*vertical
            center = spring_from+u*direction+d.SPRING_RADIUS*radial
            for phi in np.arange(wire_facets)*2*pi/wire_facets:
                spring_surface.append(center+d.SPRING_WIRE_RADIUS*(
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
                       pt, pt+sign*d.TIP_SPRING_SEAT_WIDTH*axis, d.SPRING_RADIUS+.07,
                       d.TIP_SPRING_SEAT_BORE)
        for j in range(5):
            pt = housing+(j-2)*.9*r+sign*.93*t+.65*Z
            model.tube(group, "Terminal housing captive bolt",
                       "Titanium", pt, pt+.12*Z, .16)

    base = p(tip+.48, 0, .37)
    model.tube(group, "Gimbal yaw bearing", "Titanium",
               base-.36*Z, base+.60*Z, *d.GIMBAL_YAW_RADII)
    model.tube(group, "Gimbal yaw rotor", "Copper winding",
               base-.22*Z, base+.69*Z, .66)
    pitch, yaw = np.radians(d.VANE_TILTS[i])
    direction = cos(yaw)*r+sin(yaw)*t
    cross = -sin(yaw)*r+cos(yaw)*t
    pitch_point = base+.76*Z+.57*direction
    for sign in (-1, 1):
        model.tube(group, "Gimbal pitch yoke arm", "Anodized blue",
                   base+sign*.76*cross, pitch_point+sign*.76*cross, d.GIMBAL_PITCH_ARM_RADIUS)
    model.tube(group, "Pitch hinge pin", "Titanium",
               pitch_point-cross*d.HINGE_SPAN/2, pitch_point+cross*d.HINGE_SPAN/2,
               d.GIMBAL_PITCH_PIN_RADIUS)
    u = cos(pitch)*direction+sin(pitch)*Z
    v = cross
    normal = np.cross(u, v)
    mini = d.VANE_MINI_BOOM_LENGTH
    beam(model, group, "Vane root mini-boom", "Carbon composite",
         pitch_point, pitch_point+(d.VANE_L+mini)*u, d.VANE_MINI_BOOM_RADIUS)
    act = housing+.57*Z-.87*t
    mid = pitch_point+1.5*u-.61*v
    beam(model, group, "Linear actuator barrel", "Anodized blue", act, (act+mid)*.5, .24)
    beam(model, group, "Actuator piston", "Titanium", (act+mid)*.5, mid, .12)
    half = d.VANE_W/2
    corner_cut = d.VANE_W*.15
    outline = [(mini, -half+corner_cut), (mini+corner_cut, -half),
               (mini+d.VANE_L-corner_cut, -half), (mini+d.VANE_L, -half+corner_cut),
               (mini+d.VANE_L, half-corner_cut), (mini+d.VANE_L-corner_cut, half),
               (mini+corner_cut, half), (mini, half-corner_cut)]
    frame = [pitch_point+x*u+y*v for x, y in outline]
    face = Face(Wire.make_polygon(frame))
    model.add(group, "Vane aluminized membrane", "Aluminized polyimide",
              Solid.extrude(face, d.VANE_T*normal))
    for j, (first, last) in enumerate(zip(frame, frame[1:]+frame[:1])):
        beam(model, group, f"Vane frame rail {j+1}", "Amber reinforcement laminate",
             first, last, d.VANE_FRAME_RADIUS)
    for xx in (.18, .42, .67, .84):
        q = pitch_point+(mini+xx*d.VANE_L)*u+d.VANE_T*normal
        beam(model, group, "Vane film transverse batten", "Bonded seam laminate",
             q-half*v, q+half*v, d.VANE_BATTEN_RADIUS)
    model.anchor("Articulated tip vane", pitch_point+(.68*d.VANE_L+mini)*u)
    model.anchor("Two-axis gimbal", pitch_point-.70*v)
    model.anchor("Spring and cord tie-off", p(corner-1.8, -1.45, 1.15))
    model.anchor("Boom tip housing", housing+.67*Z)
    model.anchor("Vane linear actuator", (act+mid)*.5)
    model.anchor("Corner doubler", p(corner-5, -2.3, .23-d.BOOM_Z))
    if mode == "tip":
        model.anchor("Leaving catenary cord", p(corner-10.2, -8.25, .13-d.BOOM_Z))


def stowed_details(model):
    z = -d.DEPTH/2
    model.tube("Adapter", "Launch adapter separation ring", "Titanium",
               vec(0, 0, z-.30-d.ADAPTER_FLANGE_THICKNESS), vec(0, 0, z-.30), d.ADAPTER_R, d.ADAPTER_R-.22)
    model.tube("Adapter", "Launch adapter transition", "Anodized blue",
               vec(0, 0, z-.32), vec(0, 0, z), d.ADAPTER_R-.04,
               d.ADAPTER_R-.24, d.ADAPTER_R*.86)
    for i in range(24):
        a = i*pi/12
        base = d.ADAPTER_R*.917*vec(cos(a), sin(a))+vec(0, 0, z-.56)
        model.tube("Adapter", "Separation flange fastener",
                   "Brushed aluminum", base, base+.076*Z, .056)
    model.anchor("Launch adapter ring", vec(-d.ADAPTER_R*.7, -d.ADAPTER_R*.7, z-.48))
    # Schematic stack of folded membrane and collapsible frame inside launch restraints.
    for i in range(4):
        a = i*pi/2+pi/4
        r, t = vec(cos(a), sin(a)), vec(-sin(a), cos(a))
        center = d.HUB*.49*r+(.98+d.DEPTH*.25)*Z
        angle = degrees(a)
        foot = center-.49*Z
        for sign in (-1, 1):
            plate(model, "Folded vanes", "Vane pack support bracket", "Titanium",
                  foot+sign*.40*t, (.46, .13, .47), angle)
        for j in range(d.FOLDED_VANE_LAYERS):
            p = center+(j-(d.FOLDED_VANE_LAYERS-1)/2)*d.FOLDED_VANE_LAYER_PITCH*Z
            plate(model, "Folded vanes", "Accordion-folded vane film",
                  "Aluminized polyimide", p, d.FOLDED_VANE_LAYER_SIZE, angle)
            beam(model, "Folded vanes", "Collapsed vane frame rail", "Carbon composite",
                 p+.31*r-.46*t, p+.31*r+.46*t, .034)
        for sign in (-1, 1):
            plate(model, "Folded vanes", "Vane launch lock", "Launch restraint orange",
                  center+sign*.31*t+.05*Z, d.FOLDED_VANE_LOCK_SIZE, angle)
        if i == 2:
            model.anchor("Folded vane packs", center+.25*Z)


def hub_view():
    model = Model()
    hub(model)
    for i in range(4):
        boom(model, i, "root")
    return model


def deployed_view(hero=False):
    model = Model()
    hub(model)
    aperture(model, hero=hero)
    # Build tip 4 first so the overview's vane callout uses the last visible corner.
    for i in (3, 0, 1, 2):
        boom(model, i, "deployed", hero=hero)
    model.anchor("Central spacecraft hub", vec(0, 0, 2))
    return model


def tessellate(model):
    for part in model.parts:
        if part.mesh is not None:
            continue
        try:
            vertices, triangles = part.shape.tessellate(.009, .24)
        except AttributeError as exc:
            raise RuntimeError(f"Tessellation failed for {part.group}: {part.name}") from exc
        mesh = trimesh.Trimesh(np.array([tuple(v) for v in vertices]), triangles)
        part.mesh = mesh


def step(model, title, filename):
    groups = defaultdict(list)
    for part in model.parts:
        if part.shape is not None:
            shape = part.shape.scale(1000)
            shape.label, shape.color = part.name, part.shape.color
            groups[part.group].append(shape)
    assembly = Compound(label=title,
                        children=[Compound(label=group, children=shapes)
                                  for group, shapes in groups.items()])
    if not export_step(assembly, filename):
        raise RuntimeError(f"STEP export failed for {filename}")


def scene(model, file, offsets=None):
    result = trimesh.Scene()
    batches = defaultdict(list)
    for part in model.parts:
        batches[part.group, part.material].append(part.mesh)
    for (group, material), meshes in batches.items():
        mesh = trimesh.util.concatenate(meshes)
        rgb, metallic, roughness = d.MATERIALS[material]
        mesh.visual = trimesh.visual.TextureVisuals(
            material=trimesh.visual.material.PBRMaterial(
                name=material, baseColorFactor=(*srgb_linear(rgb), 1.),
                metallicFactor=metallic, roughnessFactor=roughness))
        if offsets and group in offsets:
            mesh.apply_translation(offsets[group])
        mesh.apply_transform(trimesh.transformations.rotation_matrix(-pi/2, (1, 0, 0)))
        result.add_geometry(mesh, geom_name=f"{group} | {material}")
    result.export(file)


def bill_of_materials(deployed, stowed):
    def inventory(model, step_exported):
        records = {}
        for part in model.parts:
            prefix = part.name.rstrip("0123456789.").rstrip()
            key = (part.group, prefix, part.material, part.shape is not None)
            if key not in records:
                records[key] = {
                    "assembly": part.group, "part": prefix, "material": part.material,
                    "count": 0, "in_step": step_exported and key[-1],
                    "geometry": "CAD solid" if key[-1] else "Detail mesh", "instances": [],
                    "mass_kg": None,
                }
            row = records[key]
            row["count"] += 1
            row["instances"].append({
                "name": part.name,
                "axis_aligned_envelope_m": part.mesh.extents.round(5).tolist(),
            })
        return list(records.values())
    boom_length = d.SIDE/sqrt(2)+d.TIP_LENGTH*.44-(d.HUB*.56+.43)
    return {
        "status": "UNVERIFIED concept CAD - v3",
        "units": {"STEP": "mm", "STL": "mm", "GLB": "m"},
        "nominal_aperture_side_m": d.SIDE,
        "hub_envelope_m": [d.HUB, d.HUB, d.DEPTH],
        "nominal_film_area_m2": d.SIDE**2,
        "film_mass_basis": "Nominal square area × baseline all-film areal loading. "
                           "The scalloped CAD trim does not reduce the baseline budget.",
        "film_areal_density_g_m2": d.LOADING,
        "nominal_film_mass_kg": d.LOADING*d.SIDE**2/1000,
        "physical_equivalent_film_thickness_um": d.THICKNESS_UM,
        "CAD_film_thickness_m": d.FILM,
        "parabolic_edge_midspan_sag_m": d.SAG,
        "edge_cord_CAD_diameter_m": d.CORD,
        "ripstop_pitch_m": d.GRID_PITCH,
        "TRAC_shell_length_m": boom_length,
        "vane_dimensions_m": [d.VANE_L, d.VANE_W, d.VANE_T],
        "vane_pitch_yaw_deg": d.VANE_TILTS,
        "hardware_mass_basis": "Illustrative hardware dimensions. Masses remain unestimated "
                               "without laminate layups, wall sizes and a qualified load case.",
        "stowage": "Illustrative package. No packing, winding length, launch loads or "
                   "deployment sequence verification.",
        "stowed_glb_envelope_m": np.ptp(np.array(
            [part.mesh.bounds for part in stowed.parts]).reshape(-1, 3),
            axis=0).round(4).tolist(),
        "deployed": inventory(deployed, step_exported=True),
        "stowed": inventory(stowed, step_exported=False),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--render-data", type=Path)
    parser.add_argument("--render-only", action="store_true")
    parser.add_argument("--hero-data", type=Path,
                        help="Stage display geometry for just the mirror hero plate")
    args = parser.parse_args()
    if args.hero_data:
        args.hero_data.mkdir(exist_ok=True, parents=True)
        hero = deployed_view(hero=True)
        tessellate(hero)
        scene(hero, args.hero_data / "hero.glb")
        (args.hero_data / "views.json").write_text(json.dumps(
            {"side": d.SIDE, "hub": d.HUB, "pitch": d.GRID_PITCH, "film_um": d.THICKNESS_UM,
             "cad_film": d.FILM, "views": {"hero": hero.anchors}}))
        return
    deployed = deployed_view()
    compact = Model()
    hub(compact, stowed=True)
    stowed_details(compact)
    detail = hub_view()
    if not args.render_only:
        EXPORTS.mkdir(exist_ok=True)
        step(deployed, "M - Solar lifting mirror, deployed", EXPORTS / "mirror_v3.step")
        step(detail, "M - Hub and deployment equipment", EXPORTS / "mirror_hub_v3.step")
    for model in (deployed, compact, detail):
        tessellate(model)
    if not args.render_only:
        # Export independent shells from the same tessellated surfaces used in GLB.
        stl = trimesh.util.concatenate([p.mesh for p in deployed.parts if p.shape is not None])
        stl.apply_scale(1000)
        stl.export(EXPORTS / "mirror_v3.stl")
        scene(deployed, EXPORTS / "mirror_v3.glb")
        scene(compact, EXPORTS / "mirror_stowed_v3.glb")
        (EXPORTS / "mirror_v3_bom.json").write_text(
            json.dumps(bill_of_materials(deployed, compact), indent=2)+"\n")
    if args.render_data:
        args.render_data.mkdir(exist_ok=True, parents=True)
        tip = Model()
        boom(tip, 3, "tip")
        tessellate(tip)
        exploded = Model()
        hub(exploded)
        tessellate(exploded)
        offsets = {
            "Bus": vec(0, 0, -.90), "Patch antennas": vec(0, 0, -.90), "Wheels": vec(1.3, 0, .85),
            "RCS": vec(0, -1.20, -1.52), "Spools": vec(0, 0, -1.90),
            "Canisters": vec(0, 0, -.64), "Avionics": vec(.25, -.45, 1.93),
            "Trackers": vec(-1.15, .0, 2.40), "PV": vec(.55, -.85, 3.06),
            "Antenna": vec(0, 0, 3.38),
        }
        for label, group in (("MLI bus", "Bus"), ("Reaction wheel housings", "Wheels"),
                             ("RCS nozzle quads", "RCS"), ("Deployment spools", "Spools"),
                             ("Avionics modules", "Avionics"), ("Star tracker baffles", "Trackers"),
                             ("PV patch", "PV"), ("High-gain dish", "Antenna"),
                             ("Film roll canisters", "Canisters")):
            exploded.anchors[label] = list(np.array(exploded.anchors[label])+offsets[group])
        hero = deployed_view(hero=True)
        tessellate(hero)
        views = {"hero": hero, "hub_detail": detail, "tip_detail": tip,
                 "stowed": compact, "exploded": exploded}
        for name, model in views.items():
            scene(model, args.render_data / f"{name}.glb",
                  offsets if name == "exploded" else None)
        meta = {"side": d.SIDE, "hub": d.HUB, "film_um": d.THICKNESS_UM,
                "cad_film": d.FILM, "pitch": d.GRID_PITCH, "human": d.HUMAN_HEIGHT,
                "views": {name: model.anchors for name, model in views.items()}}
        (args.render_data / "views.json").write_text(json.dumps(meta))


if __name__ == "__main__":
    main()
