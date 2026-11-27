"""Render station GLB with Blender; finish projected drawing overlays with Pillow.

Blender: blender -b --factory-startup -t 6 -P station_blender.py -- /tmp/run hero side ...
Overlay: ../../.venv-dyson/bin/python station_blender.py /tmp/run hero side ...
"""

import json
from math import pi
from pathlib import Path
import random
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
# Blender ships its own Python. PyYAML's Python implementation is portable.
DESIGN = HERE.parents[1]
sys.path.extend(str(p) for p in (DESIGN / ".venv-dyson/lib").glob("python*/site-packages"))
import station_detail as S
from v3_params import EXPORTS, RENDERS

W, H = 1920, 1080
D = S.D
RC = D["collector_outer_diameter"] / 2
RR = S.RADIATOR_ROOT
RW = D["radiator_width"]
RI = D["core_diameter"] / 2
RN = D["nozzle_exit_diameter"] / 2
SX = S.SEP[0]
NX = S.NOZZLE[1]
RX = S.RETURN[0]
IX = S.INTAKE[0]
INTAKE_AFT_RADIUS = D["collector_inner_diameter"] / 2
INTAKE_COILS = S.intake_coil_centers()
INTAKE_FIRST_X, INTAKE_FIRST_RADIUS = INTAKE_COILS[0]
INTAKE_MID_X, INTAKE_MID_RADIUS = INTAKE_COILS[len(INTAKE_COILS) // 2]
# Midpoint of the upper cryogenic supply segment running to the separator.
FEED_X = (S.INTAKE[1] - .08 + SX + .32) / 2
FEED_RADIUS = (INTAKE_AFT_RADIUS + .22 + 5.65) / 2

ANCHORS = {
    "intake": (1, (IX + .25, -RC * .59, RC * .79)),
    "separator": (2, (SX + 3.28, -2.35, D["separator_diameter"] * .405)),
    "core": (3, (.66, -2.05, RI * .88)),
    "exploded_core": (3, (-3.45, -2.05, RI * .92)),
    "nozzle": (4, (NX - 2.53, -3.50, RN * .68)),
    "return": (5, (RX + 1.1, -1.67, -1.78)),
    "radiator": (6, (2.9, -RR - RW * .75, S.RADIATOR_Z + .15)),
    "spine": (8, (-2.45, -RI * .375, -RI * .375)),
    "power": (9, (-2.15, -5.92, 6.82)),
    "dock": (9, (3.75, -6.80, 6.28)),
    "cryoplant": (9, (-4.72, 5.7, 5.88)),
    "throat": (4, (S.NOZZLE[0] + 1.22, -2.41, 3.15)),
    "blanket": (3, (.17, -4.56, 3.71)),
    "feed": (2, (S.SEP[1] + .04, -5.54, .42)),
    "injector": (3, (2.65, -5.50, 5.50)),
    "liner_petal": (1, S.polar(IX + .48, RC - .59 + .31 *
                               (INTAKE_AFT_RADIUS - .23 - (RC - .59)) /
                               (D["collector_length"] - .33), -.48)),
    "coil_case": (1, S.polar(INTAKE_MID_X, INTAKE_MID_RADIUS + .19, 2.10)),
    "collector_jacket": (1, S.polar(INTAKE_FIRST_X - .125, INTAKE_FIRST_RADIUS + .025, .88)),
    "collector_node": (1, S.polar(INTAKE_FIRST_X - .04, INTAKE_FIRST_RADIUS + .31, 7 * pi / 8)),
    "collector_feed": (1, S.polar(FEED_X, FEED_RADIUS, pi / 2)),
    "separator_interface": (2, S.polar(SX + .067, D["separator_diameter"] / 2 - .49, -.69)),

    "far_wing": (7, (0, RR + RW * .68, S.RADIATOR_Z + .15)),
    "separator_length": (2, (sum(S.SEP) / 2, 0, 5.2)),
    "core_length": (3, (0, 0, RI * .97)),
    "nozzle_length": (4, (S.NOZZLE[0] + .7 * D["nozzle_length"], 0, RN * .75)),
}
TITLES = {
    "hero": ("Caplan engine station", "ASSEMBLED  /  SOLAR-FACING THREE-QUARTER"),
    "side": ("Station side elevation", "ORTHOGRAPHIC  /  LOOKING ALONG +Y"),
    "core_detail": ("Separation & fusion", "LINEAR REACTOR  /  SELECTED SUBASSEMBLIES"),
    "intake_detail": ("Magnetic intake funnel", "COLLECTOR  /  SUNWARD THREE-QUARTER"),
    "exploded": ("Station assembly breakdown", "AXIAL OFFSETS  /  RADIATOR WINGS DISPLACED LATERALLY"),
}

# Each item gives the anchor, primary label and optional second line.
LABELS = {
    "hero": (
        [("intake", "Magnetic intake", "Liner petals and cryostats"),
         ("separator", "H / He separator", "Three magnetic stages"),
         ("cryoplant", "Cryoplant", "Dewar bank"),
         ("core", "Linear fusion core", "Exposed axial field coils"),
         ("power", "Power conditioning", "Gold-wrapped converters"),
         ("nozzle", "Magnetic nozzle", "+X helium exhaust")],
        [("return", "H return accelerator", "−X beam toward the Sun"),
         ("spine", "Structural spine", "Cross-braced box truss"),
         ("radiator", "Representative radiator", "Heat-pipe tile cassettes"),
         ("dock", "Habitat & maintenance berths", "160 m collars · 230 m tender")]),
    "side": (
        [("intake", "Magnetic intake", f'{D["collector_outer_diameter"]:g} / {D["collector_inner_diameter"]:g} km Ø · {D["collector_length"]:g} km long'),
         ("separator_length", "H / He separator", f'{D["separator_diameter"]:g} km Ø · {D["separator_length"]:g} km long'),
         ("core_length", "Linear fusion core", f'{D["core_diameter"]:g} km Ø · {D["core_length"]:g} km long'),
         ("nozzle_length", "Magnetic nozzle", f'{D["nozzle_inlet_diameter"]:g} → {D["nozzle_exit_diameter"]:g} km Ø · {D["nozzle_length"]:g} km long')],
        [("return", "H return accelerator", f'{D["return_diameter"]:g} / {D["return_bore"]:g} km Ø · {D["return_length"]:g} km long'),
         ("radiator", "Representative wings", f'{D["radiator_length"]:g} × {D["radiator_width"]:g} km each · edge-on')]),
    "core_detail": (
        [("separator", "Separator drums", "Three stages with winding spacers"),
         ("cryoplant", "Cryoplant", "Dewar bank and retaining bands"),
         ("core", "Axial field coils", "Copper / REBCO winding packs"),
         ("dock", "Maintenance berths", "Collars and docked tender")],
        [("feed", "Helium feed crossovers", "Paired separator-to-vessel routes"),
         ("blanket", "Blanket cassettes", "Segmented around vacuum vessel"),
         ("injector", "Radial injectors", "Flanged service penetrations")]),
    "intake_detail": (
        [("coil_case", "Coil cases", f"{S.INTAKE_COILS} rings step down toward the throat"),
         ("collector_jacket", "Cryostat jackets", "Annular shells with flange beads"),
         ("collector_feed", "Cryostat feed lines", "Supply lines to the rear interface")],
        [("liner_petal", "Plasma-facing liner", f"{S.INTAKE_PETALS} segmented petals"),
         ("collector_node", "Space-frame nodes", "Longerons, diagonals and chords"),
         ("separator_interface", "Separator interface", "Forward flange of the H / He separator")]),
    "exploded": (
        [("return", "Hydrogen accelerator", "RF cells and sunward emitter"),
         ("intake", "Intake funnel", "Cryostat array and segmented liner"),
         ("separator", "H / He separator", "Staged separation vessels"),
         ("exploded_core", "Fusion core", "Linear reactor module"),
         ("dock", "Station services", "Habitat, cryogenics and power"),
         ("nozzle", "Helium nozzle", "Throat and diverging field hoops")],
        [("spine", "Structural spine", "Offset downward for clarity"),
         ("radiator", "Port radiator", "Independent panel wing"),
         ("far_wing", "Starboard radiator", "Independent panel wing")]),
}


def configure_materials(bpy, intake=False):
    for material in bpy.data.materials:
        if not material.use_nodes or material.name not in S.MATERIALS:
            continue
        nodes, links = material.node_tree.nodes, material.node_tree.links
        shader = next(node for node in nodes if node.type == "BSDF_PRINCIPLED")
        if intake:
            palette = {
                S.BLUE: ((.030, .15, .23), .58, .32),
                S.DARK: ((.095, .063, .036), .67, .31),
                S.TI: ((.33, .40, .46), .72, .33),
                S.SILVER: ((.50, .56, .59), .78, .31),
                S.COOLANT: ((.085, .37, .32), .46, .29),
                S.COPPER: ((.55, .20, .077), .70, .28),
            }
            if material.name in palette:
                color, metal, roughness = palette[material.name]
                shader.inputs["Base Color"].default_value = (*color, 1)
                shader.inputs["Metallic"].default_value = metal
                shader.inputs["Roughness"].default_value = roughness
        coordinates = nodes.new("ShaderNodeTexCoord")
        noise = nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 0.005 if material.name == "Gold polyimide MLI" else .018
        noise.inputs["Detail"].default_value = 2.4
        links.new(coordinates.outputs["Object"], noise.inputs["Vector"])
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = .22 if material.name == "Gold polyimide MLI" else .11
        bump.inputs["Distance"].default_value = .018
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], shader.inputs["Normal"])


def plume(bpy, x, direction, length, radius, far_radius, color, strength):
    from math import pi
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=radius, radius2=far_radius,
                                    depth=length, location=(x + direction * length / 2, 0, 0),
                                    rotation=(0, direction * pi / 2, 0))
    obj = bpy.context.object
    obj.name = "Helium exhaust visualization" if direction > 0 else "Hydrogen return visualization"
    material = bpy.data.materials.new(obj.name)
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    nodes.clear()
    output = nodes.new("ShaderNodeOutputMaterial")
    volume = nodes.new("ShaderNodeVolumePrincipled")
    volume.inputs["Density"].default_value = 0
    volume.inputs["Emission Color"].default_value = (*color, 1)
    coordinates = nodes.new("ShaderNodeTexCoord")
    separate = nodes.new("ShaderNodeSeparateXYZ")
    links.new(coordinates.outputs["Generated"], separate.inputs[0])
    axial = nodes.new("ShaderNodeValToRGB")
    axial.color_ramp.elements[0].color = (strength, strength, strength, 1)
    axial.color_ramp.elements[1].color = (0, 0, 0, 1)
    axial.color_ramp.elements.new(.28).color = (.42 * strength,) * 3 + (1,)
    links.new(separate.outputs["Z"], axial.inputs[0])
    radial = nodes.new("ShaderNodeVectorMath")
    radial.operation = "MULTIPLY"
    radial.inputs[1].default_value = (1, 1, 0)
    links.new(coordinates.outputs["Generated"], radial.inputs[0])
    distance = nodes.new("ShaderNodeVectorMath")
    distance.operation = "DISTANCE"
    distance.inputs[1].default_value = (.5, .5, 0)
    links.new(radial.outputs[0], distance.inputs[0])
    edge = nodes.new("ShaderNodeMapRange")
    edge.inputs["From Min"].default_value = .08
    edge.inputs["From Max"].default_value = .43
    edge.inputs["To Min"].default_value = 1
    edge.inputs["To Max"].default_value = 0
    links.new(distance.outputs["Value"], edge.inputs["Value"])
    falloff = nodes.new("ShaderNodeMath")
    falloff.operation = "MULTIPLY"
    links.new(edge.outputs[0], falloff.inputs[0])
    links.new(axial.outputs["Color"], falloff.inputs[1])
    links.new(falloff.outputs[0], volume.inputs["Emission Strength"])
    links.new(volume.outputs[0], output.inputs["Volume"])
    obj.data.materials.append(material)
    return obj


def render_view(name, temp):
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    import numpy as np

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(EXPORTS / "station_v3.glb"))
    scene = bpy.context.scene
    offsets = {}
    keep = range(1, 10)
    if name == "core_detail":
        keep = (2, 3, 9)
    elif name == "intake_detail":
        keep = (1, 2)
    elif name == "exploded":
        offsets = {1: (-9, 0, 0), 2: (-5, 0, 0), 4: (8, 0, 0),
                   5: (-19, 0, 0), 6: (18, -5, -7), 7: (-34, 7, -21),
                   8: (-1, 0, -21.5), 9: (6, -5, 9)}
    objects = []
    for obj in list(scene.objects):
        group = int(obj.name[:2])
        if group not in keep:
            bpy.data.objects.remove(obj, do_unlink=True)
            continue
        obj.scale *= .001
        obj.location += Vector(offsets.get(group, (0, 0, 0)))
        objects.append(obj)
    configure_materials(bpy, intake=name == "intake_detail")
    if name == "hero":
        objects.extend([
            plume(bpy, NX - .06, 1, 8.7, 2.9, 5.7, (.29, .53, 1), .085),
            plume(bpy, RX, -1, 7.0, .69, .24, (.37, .73, 1), .125),
        ])

    eye = {
        "hero": (-.37, -1, .67),
        "side": (0, -1, 0),
        "core_detail": (-.32, -1, .48),
        "intake_detail": (-.65, -1, .40),
        "exploded": (-.22, -1, .55),
    }[name]
    direction = Vector(eye).normalized()
    orientation = (-direction).to_track_quat("-Z", "Y")
    right = orientation @ Vector((1, 0, 0))
    up = orientation @ Vector((0, 1, 0))
    bpy.context.view_layer.update()
    def world_vertices(obj):
        values = np.empty(len(obj.data.vertices) * 3, dtype=np.float32)
        obj.data.vertices.foreach_get("co", values)
        matrix = np.asarray(obj.matrix_world)
        return values.reshape(-1, 3) @ matrix[:3, :3].T + matrix[:3, 3]

    coords = np.concatenate([world_vertices(obj) for obj in objects])
    horizontal = coords @ np.asarray(right)
    vertical = coords @ np.asarray(up)
    width = max(horizontal) - min(horizontal)
    height = max(vertical) - min(vertical)
    center = right * ((max(horizontal) + min(horizontal)) / 2)
    center += up * ((max(vertical) + min(vertical)) / 2)
    camera = bpy.data.objects.new("Orthographic documentation camera", bpy.data.cameras.new("Station camera"))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.location = center + direction * 110
    camera.rotation_euler = orientation.to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = max(width / .87, height * W / H / (.56 if name == "side" else .63))
    camera.data.clip_end = 360
    if name == "intake_detail":
        camera.location += right * camera.data.ortho_scale * .105
    if name == "side":
        # Reserve room below the elevation for the full-length dimension line.
        camera.location -= up * 1.0

    def light(label, kind, position, energy, color, size):
        data = bpy.data.lights.new(label, kind)
        obj = bpy.data.objects.new(label, data)
        scene.collection.objects.link(obj)
        obj.location = position
        obj.rotation_euler = (Vector((0, 0, 0)) - obj.location).to_track_quat("-Z", "Y").to_euler()
        data.color = color
        data.energy = energy
        if kind == "SUN":
            data.angle = size
        else:
            data.shape = "DISK"
            data.size = size

    light("Sunward key, −X", "SUN", (-40, -14, 26), 2.7, (1, .85, .70), .065)
    if name == "intake_detail":
        light("Warm separator rim", "AREA", (-1, 15, -12), 21500, (1, .71, .45), 17)
    light("Cool soft fill", "AREA", (13, -29, 18), 17500, (.59, .79, 1), 27)
    light("Upper rim", "AREA", (7, 18, 28), 31000, (.70, .84, 1), 22)
    light("Lower bounce", "AREA", (-2, -12, -24), 4700, (.61, .73, .92), 24)
    scene.world = bpy.data.worlds.new("Neutral sky fill")
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (.42, .48, .57, 1)
    scene.world.node_tree.nodes["Background"].inputs[1].default_value = .32

    scene.render.engine = "CYCLES"
    scene.cycles.samples = 64
    scene.cycles.adaptive_threshold = .045
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 5
    scene.cycles.volume_bounces = 0
    scene.render.film_transparent = True
    scene.render.resolution_x, scene.render.resolution_y = W, H
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.render.filepath = str(temp / f"{name}.png")

    bpy.context.view_layer.update()

    def project(point):
        screen = world_to_camera_view(scene, camera, Vector(point))
        return round(screen.x * W), round((1 - screen.y) * H)

    projected = {key: project(Vector(point) + Vector(offsets.get(group, (0, 0, 0))))
                 for key, (group, point) in ANCHORS.items() if group in keep}
    if name == "hero":
        projected["glow_bounds"] = []
        for obj in objects[-2:]:
            xs, ys = zip(*(project(obj.matrix_world @ Vector(v)) for v in obj.bound_box))
            projected["glow_bounds"].append((min(xs) - 2, min(ys) - 2, max(xs) + 2, max(ys) + 2))
    projected["station_ends"] = [project((x, 0, 0))[0] for x in (RX, NX)]
    projected["pixels_per_km"] = W / camera.data.ortho_scale
    (temp / f"{name}.json").write_text(json.dumps(projected))
    bpy.ops.render.render(write_still=True)



def draw_intake_section(draw, sans, mono, ice, faint, rule):
    """Upper half of the meridional section, using the CAD coordinate scale."""
    left, top, right, bottom = 1248, 305, 1818, 764
    draw.rectangle((left, top, right, bottom), fill="#0d1926", outline=rule)
    draw.text((left + 25, top + 21), "INTAKE  /  AXIAL HALF-SECTION", font=mono(16), fill="#8ab5ce")
    draw.line((left + 25, top + 53, right - 25, top + 53), fill="#2d4558")

    pixels_per_km = 22
    x_origin, axis_y = 1400, 666

    def point(x, r):
        return x_origin + (x - IX) * pixels_per_km, axis_y - r * pixels_per_km

    def part(x0, r0, x1, r1, fill, outline):
        draw.rectangle([point(x0, r1), point(x1, r0)], fill=fill, outline=outline)

    for radius in range(0, 13, 2):
        _, y = point(IX, radius)
        draw.line((x_origin - 32, y, right - 32, y), fill="#304455" if radius == 0 else "#1b3041")
        draw.text((x_origin - 46, y), str(radius), font=mono(13), fill=faint, anchor="rm")
    draw.text((left + 25, 388), "r / km", font=mono(13), fill=faint)
    draw.text((right - 32, axis_y - 8), "AXIS", font=mono(12), fill=faint, anchor="rb")

    start, end = S.INTAKE
    for x, r in INTAKE_COILS:
        part(x - .125, r - .19, x + .125, r + .17, "#35839b", "#8bc7d0")
        part(x - .0575, r + .13, x + .0575, r + .19, "#c48c54", "#c48c54")
    draw.line([point(start + .17, RC - .59),
               point(end - .16, INTAKE_AFT_RADIUS - .23)], fill="#dde7e7", width=2)
    draw.line([point(end - .15, INTAKE_AFT_RADIUS), point(SX + .21, 5.28)],
              fill="#a0b6c4", width=2)

    radius = D["separator_diameter"] / 2
    pitch = D["separator_length"] / S.SEPARATOR_STAGES
    for i in range(S.SEPARATOR_STAGES):
        x = SX + (i + .5) * pitch
        r = radius * (1 - .055 * i)
        part(x - .445 * pitch, r * .5, x + .445 * pitch, r - .73, "#20364b", "#6b8da5")
        for j in range(6):
            coil_x = x + (j - 2.5) * pitch * .132
            part(coil_x - .045, r - .73, coil_x + .045, r - .555, "#c17e50", "#c17e50")

    for y, color, label in ((440, "#8bc7d0", "Jacketed coils"),
                            (467, "#dde7e7", "Liner petals"),
                            (494, "#a0b6c4", "Support struts"),
                            (521, "#c17e50", "Separator stages")):
        draw.line((1650, y, 1671, y), fill=color, width=2)
        draw.text((1681, y), label, font=sans(13), fill=ice, anchor="lm")

    for distance in range(0, 11, 2):
        x, y = point(IX + distance, 0)
        draw.line((x, y - 3, x, y + 4), fill=rule)
        draw.text((x, y + 10), str(distance), font=mono(12), fill=faint, anchor="mt")
    draw.text((right - 32, axis_y + 10), "Axial distance / km", font=mono(12), fill=faint, anchor="rt")

    draw.text((left + 25, 711), "←  SUNWARD", font=mono(14), fill=ice)
    draw.text((right - 25, 711), "TO FUSION CORE  →", font=mono(14), fill=ice, anchor="ra")
    draw.text((left + 25, 737), "Collector stack, liner and separator shown at equal axial and radial scale",
              font=sans(13), fill=faint)

def annotate(name, temp):
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np

    coords = json.loads((temp / f"{name}.json").read_text())
    bom = json.loads((EXPORTS / "station_v3_bom.json").read_text())
    y, x = np.ogrid[:H, :W]
    gradient = np.exp(-(((x - W * .47) / (W * .61)) ** 2 + ((y - H * .45) / (H * .58)) ** 2) * 1.45)
    tint = np.array([8, 13, 21]) + gradient[..., None] * np.array([11, 19, 29])
    canvas = Image.fromarray(tint.astype("uint8")).convert("RGBA")
    backdrop = ImageDraw.Draw(canvas)
    rng = random.Random(24)
    if name in ("hero", "intake_detail"):
        for _ in range(220):
            px, py = rng.randrange(W), rng.randrange(130, 980)
            value = rng.randrange(32, 70)
            backdrop.point((px, py), (value, value + 9, value + 17, 255))
    else:
        for px in range(56, W - 55, 32):
            for py in range(145, 965, 32):
                backdrop.point((px, py), (43, 57, 72, 255))
    render = Image.open(temp / f"{name}.png").convert("RGBA")
    canvas.alpha_composite(render)
    if "glow_bounds" in coords:
        # Cycles stores pure volume emission in RGB under zero alpha.
        pixels = np.asarray(render, dtype=np.float32)
        glow = np.maximum(0, pixels[..., :3] - 5) * (pixels[..., 3, None] == 0)
        mask = np.zeros((H, W), dtype=bool)
        for x0, y0, x1, y1 in coords["glow_bounds"]:
            mask[max(0, y0):y1, max(0, x0):x1] = True
        glow *= mask[..., None]
        flattened = np.asarray(canvas).copy()
        flattened[..., :3] = np.minimum(255, flattened[..., :3] + glow * .39)
        canvas = Image.fromarray(flattened)
    draw = ImageDraw.Draw(canvas)
    fonts = Path("/usr/share/fonts/truetype/dejavu")
    sans = lambda size: ImageFont.truetype(str(fonts / "DejaVuSans.ttf"), size)
    bold = lambda size: ImageFont.truetype(str(fonts / "DejaVuSans-Bold.ttf"), size)
    mono = lambda size: ImageFont.truetype(str(fonts / "DejaVuSansMono.ttf"), size)
    ice, faint, rule, amber = "#edf4f7", "#9eb3c3", "#486174", "#edb879"

    draw.text((54, 38), TITLES[name][0], font=bold(41), fill=ice)
    draw.text((56, 97), TITLES[name][1], font=mono(15), fill="#8ab5ce")
    draw.text((W - 55, 51), "UNVERIFIED concept CAD - v3", font=mono(19), fill=amber, anchor="ra")
    draw.text((W - 55, 94), "CAPLAN ENGINE  /  " + name.replace("_", " ").upper(),
              font=mono(15), fill=faint, anchor="ra")
    draw.line((55, 127, W - 55, 127), fill=rule)
    draw.line((55, 984, W - 55, 984), fill=rule)

    if name == "intake_detail":
        draw_intake_section(draw, sans, mono, ice, faint, rule)

    for top, entries in zip((True, False), LABELS[name]):
        entries = sorted(entries, key=lambda row: coords[row[0]][0])
        widths = [int(max(draw.textlength(title, font=bold(19)),
                          draw.textlength(subtitle, font=sans(15)))) + 38
                  for _, title, subtitle in entries]
        lefts = []
        for (key, _, _), width in zip(entries, widths):
            x = coords[key][0]
            lefts.append(max(64 if not lefts else lefts[-1] + widths[len(lefts) - 1],
                             min(x - width // 2, W - 64 - width)))
        max_right = 1220 if name == "intake_detail" else W - 64
        for i in reversed(range(len(lefts))):
            lefts[i] = min(lefts[i], max_right - widths[i])
            max_right = lefts[i]
        baseline = 145 if top else 929
        lead = baseline + 53 if top else baseline - 8
        for index, (key, title, subtitle) in enumerate(entries):
            px, py = coords[key]
            tx = lefts[index]
            start_x = tx + (widths[index] - 38) / 2
            el_y = lead + (12 if top else -12)
            draw.line([(start_x, lead), (start_x, el_y), (px, py)], fill="#92b2c5", width=1)
            draw.ellipse((px - 3, py - 3, px + 3, py + 3), fill=amber, outline="#182431")
            draw.text((tx, baseline), title, font=bold(19), fill=ice)
            draw.text((tx, baseline + 26), subtitle, font=sans(15), fill=faint)

    if name == "side":
        xl, xr = coords["station_ends"]
        yy = 855
        draw.line((xl, yy, xr, yy), fill="#a1c3d6", width=1)
        for edge, sign in ((xl, 1), (xr, -1)):
            draw.line((edge, yy - 13, edge, yy + 13), fill="#a1c3d6", width=2)
            draw.polygon([(edge, yy), (edge + sign * 9, yy - 4), (edge + sign * 9, yy + 4)],
                         fill="#a1c3d6")
        draw.text(((xl + xr) / 2, yy - 20), f"{S.SPAN:g} km axial span",
                  font=mono(17), fill=ice, anchor="mm")
        draw.text((xl, yy + 30), "← Sun / hydrogen return (−X)", font=sans(16), fill=faint)
        draw.text((xr, yy + 30), "Helium exhaust (+X) →", font=sans(16), fill=faint, anchor="ra")

    radiator = bom["radiators"]
    area = f'{radiator["required_footprint_m2"]:.1e}'.replace("e+21", " × 10²¹")
    fraction = f'{100 * radiator["sphere_area_fraction"]:.1f}'
    if name in ("hero", "side", "exploded"):
        foot = "REPRESENTATIVE RADIATORS"
        detail = f'Required footprint {area} m² · ≈{fraction}% of a sphere at {radiator["radius_AU"]:g} AU · beyond drawable scale'
    else:
        foot, detail = "CONCEPT HARDWARE", "Component geometry and internal routing are illustrative."
    if name == "intake_detail":
        foot = (f'COLLECTOR  /  {D["collector_outer_diameter"]:g} / {D["collector_inner_diameter"]:g} km Ø  ×  '
                f'{D["collector_length"]:g} km AXIAL ENVELOPE')
        detail = "Coil, liner, support and feed geometry are illustrative."
    draw.text((56, 1000), foot, font=mono(15), fill="#8ab5ce")
    draw.text((56, 1027), detail, font=sans(17), fill=ice)
    scale = 2 if name == "core_detail" else 5 if name != "exploded" else 10
    scale_width = round(coords["pixels_per_km"] * scale)
    bx, by = W - 56 - scale_width, 1033
    draw.line((bx, by, bx + scale_width, by), fill=ice, width=2)
    for dx in (0, scale_width):
        draw.line((bx + dx, by - 5, bx + dx, by + 5), fill=ice, width=2)
    draw.text((bx + scale_width / 2, by - 18), f"{scale} km", font=mono(16), fill=ice, anchor="mm")
    canvas.convert("RGB").save(RENDERS / f"station_{name}.png")


if __name__ == "__main__":
    in_blender = "--" in sys.argv
    args = sys.argv[sys.argv.index("--") + 1:] if in_blender else sys.argv[1:]
    scratch = Path(args[0])
    scratch.mkdir(parents=True, exist_ok=True)
    RENDERS.mkdir(exist_ok=True)
    for view in args[1:] or TITLES:
        (render_view if in_blender else annotate)(view, scratch)
