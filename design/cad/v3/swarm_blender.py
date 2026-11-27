"""Headless Blender renderer for the X2 heliocentric and local-scale plates."""
import json
import math
import sys
from pathlib import Path
from random import Random
from types import SimpleNamespace

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
EXPORTS = HERE / "exports"
WORK, PLATE = sys.argv[sys.argv.index("--") + 1:]
WORK = Path(WORK)
C = SimpleNamespace(**json.loads((WORK / "config.json").read_text()))
X = Vector((1, 0, 0))
Z = Vector((0, 0, 1))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("Deep space")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (.25, .36, .54, 1)
    bg.inputs["Strength"].default_value = .19
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 64
    scene.cycles.adaptive_threshold = .045
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 8
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "AgX"
    return scene


def camera(scene, center, direction, span, size):
    direction = Vector(direction).normalized()
    center = Vector(center)
    data = bpy.data.cameras.new("Plate camera")
    obj = bpy.data.objects.new(data.name, data)
    scene.collection.objects.link(obj)
    scene.camera = obj
    obj.location = center + direction * span * 2
    obj.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    data.type = "ORTHO"
    # Blender's AUTO fit uses height for portrait frames.
    data.ortho_scale = span * max(1, size[1] / size[0])
    data.lens = 58
    data.clip_start = span * .00005
    data.clip_end = span * 6
    scene.render.resolution_x, scene.render.resolution_y = size
    bpy.context.view_layer.update()
    return obj


def render(scene, key, span, anchors):
    w, h = scene.render.resolution_x, scene.render.resolution_y
    projections = {}
    for label, position in anchors.items():
        v = world_to_camera_view(scene, scene.camera, Vector(position))
        projections[label] = [v.x * w, (1 - v.y) * h]
    scene.render.filepath = str(WORK / (key + ".png"))
    bpy.ops.render.render(write_still=True)
    return {"anchors": projections, "pixels_per_unit": w / span}


def lamp(name, kind, pos, aim, color, power, size):
    data = bpy.data.lights.new(name, kind)
    data.color, data.energy = color, power
    if kind == "SUN":
        data.angle = size
    else:
        data.shape = "DISK"
        data.size = size
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = pos
    obj.rotation_euler = (Vector(aim) - obj.location).to_track_quat("-Z", "Y").to_euler()


def lights(center, span, local=False):
    c = Vector(center)
    lamp("Sunlight", "SUN", c + Vector((-1, -1, 2)), c, (1, .89, .72), 3, .055)
    lamp("Cool fill", "AREA", c + Vector((1, -2, .5)) * span, c,
         (.62, .79, 1), 135 * span**2 if local else 100 * span**2, span * 2)
    lamp("Rim reflection", "AREA", c + Vector((1, 2, 2)) * span, c,
         (.72, .83, 1), 210 * span**2, span * 2.6)


def emissive(name, color, energy):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    shader = nt.nodes.new("ShaderNodeEmission")
    shader.inputs["Color"].default_value = (*color, 1)
    shader.inputs["Strength"].default_value = energy
    nt.links.new(shader.outputs[0], out.inputs[0])
    return mat


def principled(name, color, metal, roughness, emission=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Emission Color"].default_value = (*color, 1)
    shader.inputs["Emission Strength"].default_value = emission
    return mat


def mesh(name, vertices, faces, materials):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    for mat in materials:
        data.materials.append(mat)
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def aperture_template():
    film = principled("Aluminized film", (.43, .66, .84), .86, .27, .10)
    alternate = principled("Aluminized film · alternate quadrant", (.35, .48, .64), .87, .28, .065)
    backing = principled("Carbon composite perimeter", (.075, .16, .23), .38, .43, .05)
    # Camera-distance proxy for the 1 km square GLB aperture. Quads share one mesh.
    vertices = [(-.5, -.5, -.018), (.5, -.5, -.018), (.5, .5, -.018), (-.5, .5, -.018)]
    faces = [(0, 1, 2, 3)]
    for x in (-.475, .013):
        for y in (-.475, .013):
            i = len(vertices)
            vertices.extend([(x, y, 0), (x+.462, y, 0), (x+.462, y+.462, 0), (x, y+.462, 0)])
            faces.append((i, i+1, i+2, i+3))
    obj = mesh("Square aperture template", vertices, faces, [backing, film, alternate])
    for face, index in zip(obj.data.polygons, [0, 1, 2, 2, 1]):
        face.material_index = index
    data = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    return data


def place_mirror(data, location, normal, side, roll, label):
    obj = bpy.data.objects.new(label, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = normal.to_track_quat("Z", "Y")
    obj.rotation_quaternion @= Matrix.Rotation(roll, 3, "Z").to_quaternion()
    obj.scale = (side,) * 3


def orbit_point(theta, lat=0):
    return Vector((math.cos(theta) * math.cos(lat), math.sin(theta) * math.cos(lat),
                   math.sin(lat))) * C.ORBIT


def tubes(name, paths, radius, mat, sides=5, end_taper=1):
    vertices, faces = [], []
    for path in paths:
        base = len(vertices)
        for i, p in enumerate(path):
            tangent = (path[min(i+1, len(path)-1)] - path[max(i-1, 0)]).normalized()
            u = tangent.cross(Z)
            if u.length < 1e-5:
                u = tangent.cross(X)
            u.normalize()
            v = tangent.cross(u)
            scale = radius * (1 + (end_taper - 1) * i / (len(path) - 1))
            for j in range(sides):
                theta = math.tau * j / sides
                vertices.append(p + scale * (math.cos(theta) * u + math.sin(theta) * v))
                if i:
                    a = base + (i - 1) * sides + j
                    b = base + (i - 1) * sides + (j + 1) % sides
                    faces.append((a, b, b+sides, a+sides))
    return mesh(name, vertices, faces, [mat])


def field_particles(name, points, mat):
    vertices, faces = [], []
    for point, width, length in points:
        i = len(vertices)
        vertices.extend([point + Vector((x*length, y*width, z*width))
                         for x, y, z in [(-1, 0, 0), (0, -1, -1), (0, 1, -1),
                                         (0, 0, 1), (1, 0, 0)]])
        faces.extend(tuple(i + j for j in face)
                     for face in [(0, 2, 1), (0, 3, 2), (0, 1, 3), (4, 1, 2), (4, 2, 3), (4, 3, 1)])
    mesh(name, vertices, faces, [mat])


def solar_sphere():
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=C.SUN)
    sun = bpy.context.object
    sun.name = "Photosphere · true radius"
    for face in sun.data.polygons:
        face.use_smooth = True
    mat = emissive("Photosphere · procedural granulation and limb darkening", (1, .38, .06), 7)
    sun.data.materials.append(mat)
    nt = mat.node_tree
    layer = nt.nodes.new("ShaderNodeLayerWeight")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 28
    noise.inputs["Detail"].default_value = 3
    nt.links.new(coord.outputs["Generated"], noise.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMath")
    mix.operation = "MULTIPLY_ADD"
    nt.links.new(layer.outputs["Facing"], mix.inputs[0])
    mix.inputs[1].default_value = -.65
    nt.links.new(noise.outputs["Fac"], mix.inputs[2])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (.34, .043, .003, 1)
    ramp.color_ramp.elements[1].color = (1, .67, .19, 1)
    nt.links.new(mix.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], next(n for n in nt.nodes if n.type == "EMISSION").inputs[0])


def import_asset(name, transform=None, keep=lambda _: True):
    scene = bpy.context.scene
    previous = set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(EXPORTS / f"{name}_v3.glb"))
    objects = list(set(scene.objects) - previous)
    bpy.context.view_layer.update()
    kept = []
    for obj in objects:
        if obj.type != "MESH" or not keep(obj.name):
            continue
        matrix = obj.matrix_world.copy()
        obj.parent = None
        obj.matrix_world = transform @ matrix if transform is not None else matrix
        kept.append(obj)
    for obj in objects:
        if obj not in kept:
            bpy.data.objects.remove(obj, do_unlink=True)
    bpy.context.view_layer.update()
    return kept


def context(key, overview=False):
    scene = reset()
    span = .99 if overview else 1.15
    size = tuple(C.PANEL_SIZE if overview else C.CONTEXT_SIZE)
    view = (.27, -1, .38 if overview else .275)
    camera(scene, (0 if overview else .058, 0, 0), view, span, size)
    solar_sphere()
    station = X * C.ENGINE
    spot = X * C.SUN * .998
    intake = station - X * C.STATION_DISPLAY * .30
    exhaust = station + X * C.STATION_DISPLAY * .443
    # The station follows the Sun / engine axis even when camera yaw exposes the nozzle.
    transform = Matrix.Translation(station) @ Matrix.Scale(C.STATION_DISPLAY / C.station_m, 4)
    import_asset("station", transform)
    lights((0, 0, 0), span)
    template = aperture_template()
    rng = Random(33289)
    optics_start = [orbit_point(a, b) for a, b in
                    [(2.83, .13), (2.70, .22), (2.54, .28), (2.36, .23), (2.20, .27),
                     (1.97, .23), (1.80, .25), (-2.78, -.22), (-2.50, -.28), (-2.26, -.25)]]
    # The scattered inclinations and gaps are an illustrative partial shell only.
    for i in range(C.MIRROR_COUNT - (0 if overview else len(optics_start))):
        angle = rng.uniform(-math.pi, math.pi)
        latitude = rng.triangular(-.34, .34)
        position = orbit_point(angle, latitude)
        normal = (-position.normalized() + Vector(tuple(rng.uniform(-.72, .72)
                     for _ in range(3)))).normalized()
        place_mirror(template, position, normal, C.MIRROR_DISPLAY, rng.uniform(0, math.tau),
                     f"Lifting aperture {i+1:04d}")
    orbit_mat = emissive("Orbit datum", (.067, .22, .34), .65)
    orbit_paths = [[orbit_point(math.tau * (j + t * .52 / 5) / 180)
                    for t in range(6)] for j in range(180)]
    tubes("0.4 AU orbit reference", orbit_paths, .00023 if not overview else .00075, orbit_mat)
    if not overview:
        for i, location in enumerate(optics_start):
            place_mirror(template, location, -location.normalized(), C.MIRROR_DISPLAY, i * .23,
                         f"Optical path source {i+1}")
        tubes("Selected reflected light rays", [[a, spot] for a in optics_start], .00022,
              emissive("Optical rays · warm gold", (.85, .48, .11), 1.10), end_taper=.45)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=C.SUN * .21, location=spot)
        bpy.context.object.name = "Schematic lift patch"
        bpy.context.object.data.materials.append(emissive("Heated photospheric patch", (1, .55, .17), 16))

        lift_bands = []
        for _ in range(25):
            a = rng.uniform(0, math.tau)
            spread = rng.uniform(.004, .025)
            lift_bands.append([
                spot.lerp(intake, t) + Vector((0, math.cos(a), math.sin(a))) *
                (spread * math.sin(math.pi * t)**1.1 + .0015 * t)
                + Z * (.040 * math.sin(math.pi * t) + .004 * t)
                for t in (j / 65 for j in range(66))
            ])
        tubes("Lifted plasma · converging filaments", lift_bands, .00039,
              emissive("Lifted plasma · teal", (.074, .60, .54), .56), end_taper=.35)
        plasma = []
        for _ in range(1000):
            t = rng.uniform(.015, .99)
            spread = math.sin(math.pi * t)
            p = spot.lerp(intake, t) + Vector((0, rng.gauss(0, .007) * spread,
                                               (.040 + rng.gauss(0, .009)) * spread + .004 * t))
            plasma.append((p, rng.uniform(.00017, .00058), rng.uniform(.00019, .0016)))
        field_particles("Lifted plasma tracers", plasma, emissive("Plasma tracers", (.08, .78, .62), .90))
        r0 = station - X * C.STATION_DISPLAY * .557
        tubes("Sunward hydrogen return", [[r0, spot]], .00043,
              emissive("Hydrogen return blue", (.12, .32, 1), .72), end_taper=.45)
        jet = []
        for _ in range(950):
            t = rng.random()**1.65
            spread = .002 + .011 * t
            p = exhaust + Vector((.165 * t, rng.gauss(0, spread), rng.gauss(0, spread)))
            jet.append((p, rng.uniform(.00015, .00055) * (1 - .65*t), rng.uniform(.0005, .0025)))
        field_particles("Exhaust jet efflux", jet, emissive("Helium-fed exhaust · copper", (1, .23, .06), 1.45))
        jet_lines = [[exhaust + Vector((0, y * .0018, z * .0018)),
                      exhaust + Vector((.09 + rng.random() * .064, y * .006, z * .006))]
                     for y, z in [(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(12)]]
        tubes("Directed exhaust streaks", jet_lines, .00034,
              emissive("Exhaust core orange", (1, .47, .15), 1.18), end_taper=.12)

    anchors = dict(sun=(0, 0, 0), zoom=station, station=station + Z * .007,
                   mirrors=optics_start[0], optics=optics_start[3].lerp(spot, .35), spot=spot,
                   plume=spot.lerp(intake, .52) + Z * .043,
                   **{"return": r0.lerp(spot, .43) if not overview else spot,
                      "exhaust": exhaust + X * .067})
    return render(scene, key, span, anchors)


def bounds(objects, edited=False):
    if edited:
        # Mesh bounds cached by the importer can retain the unclipped envelope.
        points = [o.matrix_world @ v.co for o in objects for v in o.data.vertices]
    else:
        points = [o.matrix_world @ Vector(corner) for o in objects for corner in o.bound_box]
    lo = Vector(tuple(min(p[i] for p in points) for i in range(3)))
    hi = Vector(tuple(max(p[i] for p in points) for i in range(3)))
    return lo, hi


def cut_region(objects, predicate):
    """Drop selected off-subject faces and loose vertices from imported meshes."""
    import bmesh

    result = []
    for obj in objects:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        discard = [v for v in bm.verts if not predicate(obj.matrix_world @ v.co)]
        bmesh.ops.delete(bm, geom=discard, context="VERTS")
        if bm.faces:
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
            bm.to_mesh(obj.data)
            obj.data.update()
            result.append(obj)
        else:
            bpy.data.objects.remove(obj, do_unlink=True)
        bm.free()
    bpy.context.view_layer.update()
    return result


def local(key):
    scene = reset()
    if key == "station":
        objects = import_asset("station", Matrix.Scale(.001, 4))
        template = aperture_template()
        for i, p in enumerate(C.LOCAL_MIRRORS):
            place_mirror(template, p, Vector((.3, -.7, 1)), C.SIDE / 1000, i * .8,
                         f"Lifting mirror {i+1}")
        direction, span = (-.44, -1, .67), 53
        anchor = {"zoom": C.LOCAL_MIRRORS[5]}
    elif key == "mirror":
        objects = import_asset("mirror", Matrix.Scale(.001, 4))
        direction, span = (.28, -.54, 1), 1.61
        anchor = {"zoom": (0, 0, 0)}
    elif key == "hub":
        objects = import_asset("mirror", keep=lambda name: not name.startswith(
            ("Tip", "Boom", "Aperture", "Ripstop", "Cords", "Seams")))
        direction, span = (-.78, -.69, .83), 6.5
        anchor = {"zoom": (-1.60, -.46, 1.35)}
    elif key == "tracker":
        objects = import_asset("mirror", keep=lambda name: name.startswith("Trackers")
                               and "Anodized blue" not in name)
        objects = cut_region(objects, lambda p: p.x < 0)
        direction, span = (-1, -.47, .76), .91
        anchor = {}
    low, high = bounds(objects, edited=(key == "tracker"))
    center = .5 * (low + high)
    camera(scene, center, direction, span, C.PANEL_SIZE)
    if key == "mirror":
        lamp("Sunlight", "SUN", center + Vector((-.2, -.65, 1.3)), center, (1, .89, .72), 2, .045)
        reflection = center + Vector((-.28, .72, 1.0)) * span
        lamp("Broad film reflection", "AREA", reflection, center, (.72, .85, 1),
             7 * span**2, span * 1.3)
        for mat in bpy.data.materials:
            if not mat.name.startswith("Aluminized polyimide") or not mat.use_nodes:
                continue
            nt = mat.node_tree
            shader = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
            noise = nt.nodes.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value = 20
            noise.inputs["Detail"].default_value = 3
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = .19
            bump.inputs["Distance"].default_value = .008
            nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    else:
        lights(center, span, local=True)
    return render(scene, key, span, anchor)


def main():
    result = {}
    if PLATE in ("context", "all"):
        result["context"] = context("context")
    if PLATE in ("ladder", "all"):
        result["orbit"] = context("orbit", overview=True)
        for key in ("station", "mirror", "hub", "tracker"):
            result[key] = local(key)
    (WORK / "projection.json").write_text(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
