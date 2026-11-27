"""Render and annotate the Run M views.

Stage inputs with mirror_v3.py --render-data DIRECTORY, then run:
blender -b --factory-startup -t 8 -P mirror_blender.py -- DIRECTORY
Run this file with the design Python and --compose DIRECTORY to regenerate
annotations from existing clean renders and camera projections. For a hero
refresh, use mirror_v3.py --hero-data DIRECTORY, reuse the hub and tip clean
insets in that directory, and pass --views hero to Blender.
"""
import json
from math import pi
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
RENDERS = HERE / "renders"

VIEWS = {
    "hero": {
        "title": "Solar lifting mirror",
        "subtitle": "Deployed aperture  /  reflective surface",
        "direction": (.66, -1.38, 2.25),
        "size": (1240, 760), "origin": (76, 158), "fill": .83, "scale": 1000,
        "labels": ["Aluminized film panel", "Ripstop tape grid", "Bonded diagonal seam",
                   "Parabolic edge cord", "Diagonal TRAC boom", "Spreader and guy lines",
                   "Articulated tip vane", "Central spacecraft hub"],
    },
    "hub_detail": {
        "title": "Central bus and deployment",
        "subtitle": "Deployed spacecraft bus  /  local boom and film roots",
        "direction": (-.75, -1.30, 1.17),
        "size": (1260, 790), "origin": (330, 147), "fill": .94, "scale": 10,
        "labels": ["Reaction wheel housings", "RCS nozzle quads", "Star tracker baffles",
                   "High-gain dish", "PV patch", "Avionics modules", "Deployment spools",
                   "Film roll canisters"],
    },
    "tip_detail": {
        "title": "Articulated boom terminal",
        "subtitle": "Vane trim mechanism  /  aperture corner hardware",
        "direction": (.88, 1.60, 1.85),
        "size": (1260, 790), "origin": (330, 147), "fill": .91, "scale": 10,
        "labels": ["Articulated tip vane", "Two-axis gimbal", "Vane linear actuator",
                   "Boom tip housing", "Spring and cord tie-off", "Corner doubler",
                   "Leaving catenary cord"],
    },
    "stowed": {
        "title": "Stowed launch package",
        "subtitle": "Folded flight hardware  /  separation interface",
        "direction": (-.84, -1.36, .73),
        "size": (1140, 765), "origin": (306, 153), "fill": .86, "scale": 2,
        "labels": ["Folded vane packs", "Film roll canisters", "Coiled TRAC booms",
                   "Folded dish", "MLI bus", "Launch adapter ring"],
    },
    "exploded": {
        "title": "Hub equipment stack",
        "subtitle": "Exploded assembly  /  illustrative part offsets",
        "direction": (-.78, -1.40, .87),
        "size": (1260, 790), "origin": (330, 148), "fill": .90, "scale": 2,
        "labels": ["MLI bus", "Reaction wheel housings", "RCS nozzle quads",
                   "Star tracker baffles", "High-gain dish", "PV patch", "Avionics modules",
                   "Deployment spools", "Film roll canisters"],
    },
}


def node(nt, kind):
    return nt.nodes.new(kind)


def surface_details(bpy, aperture=False):
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        key = mat.name.split(".")[0]
        if aperture and key in {"Aluminized polyimide", "Bonded ripstop tape",
                                 "Bonded seam laminate", "Braided edge cord"}:
            bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            color, metal, roughness = {
                "Aluminized polyimide": ((.65, .74, .83), .98, .145),
                "Bonded ripstop tape": ((.080, .042, .019), .22, .46),
                "Bonded seam laminate": ((.23, .109, .040), .40, .40),
                "Braided edge cord": ((.36, .154, .045), .42, .40),
            }[key]
            bsdf.inputs["Base Color"].default_value = (*color, 1)
            bsdf.inputs["Metallic"].default_value = metal
            bsdf.inputs["Roughness"].default_value = roughness
            if key == "Aluminized polyimide":
                bsdf.inputs["Anisotropic"].default_value = .38
                bsdf.inputs["Thin Film Thickness"].default_value = 95
        if key not in {"Aluminized polyimide", "Gold Kapton MLI", "Carbon composite",
                       "Brushed aluminum", "Solar cells"}:
            continue
        nt = mat.node_tree
        bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        coord = node(nt, "ShaderNodeTexCoord")
        noise = node(nt, "ShaderNodeTexNoise")
        scale, strength, distance, stretch = {
            "Aluminized polyimide": (13, .20, .019, (1.8, .75, 1)),
            "Gold Kapton MLI": (17, .30, .025, (1.6, .73, 1.2)),
            "Carbon composite": (100, .20, .005, (3, 3, 1)),
            "Brushed aluminum": (65, .11, .004, (5, .4, 1)),
            "Solar cells": (48, .16, .001, (2, 8, 1)),
        }[key]
        if aperture and key == "Aluminized polyimide":
            scale, strength, distance, stretch = 16, .42, 1.45, (2.6, .68, 1)
        mapping = node(nt, "ShaderNodeVectorMath")
        mapping.operation = "MULTIPLY"
        mapping.inputs[1].default_value = stretch
        nt.links.new(coord.outputs["Generated"], mapping.inputs[0])
        nt.links.new(mapping.outputs[0], noise.inputs["Vector"])
        noise.inputs["Scale"].default_value = scale
        noise.inputs["Detail"].default_value = 3
        bump = node(nt, "ShaderNodeBump")
        bump.inputs["Strength"].default_value = strength
        bump.inputs["Distance"].default_value = distance
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        if key == "Gold Kapton MLI":
            ramp = node(nt, "ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].position = .18
            ramp.color_ramp.elements[0].color = (.23, .070, .014, 1)
            ramp.color_ramp.elements[1].position = .82
            ramp.color_ramp.elements[1].color = (.77, .42, .10, 1)
            nt.links.new(noise.outputs["Fac"], ramp.inputs[0])
            nt.links.new(ramp.outputs[0], bsdf.inputs["Base Color"])


def illuminate(bpy, scene, center, span, camera_dir, aperture):
    from mathutils import Vector

    def luminaire(name, kind, position, color, power, size):
        lamp = bpy.data.lights.new(name, kind)
        lamp.color, lamp.energy = color, power
        if kind == "AREA":
            lamp.shape, lamp.size = "DISK", size
        else:
            lamp.angle = size
        ob = bpy.data.objects.new(name, lamp)
        scene.collection.objects.link(ob)
        ob.location = center+Vector(position)*span
        ob.rotation_euler = (center-ob.location).to_track_quat("-Z", "Y").to_euler()

    if aperture:
        luminaire("Solar key", "SUN", (-.20, -.65, 1.3), (1.0, .90, .75), 1.8, .045)
        luminaire("Cool rim", "AREA", (.67, -.35, .65), (.67, .83, 1), span**2*.58, span*.42)
        reflected = Vector((-camera_dir.x, -camera_dir.y, camera_dir.z))
        luminaire("Warm reflected sunlight", "AREA",
                  reflected*.54+Vector((.11, -.07, 0)), (1.0, .38, .105), span**2*.043, span*.22)
    else:
        luminaire("Solar key", "SUN", (-.20, -.65, 1.3), (1.0, .90, .75), 2.20, .065)
        luminaire("Cool fill", "AREA", (-.48, -.64, .58), (.64, .81, 1), span**2*23, span*.8)
        luminaire("Rim reflector", "AREA", (.63, .30, .65), (.67, .83, 1), span**2*37, span*.51)
        luminaire("Bounce card", "AREA", (-.51, -.65, -.36), (.89, .93, 1), span**2*13, span*.79)

    scene.world = bpy.data.worlds.new("Reflection environment")
    scene.world.use_nodes = True
    nt = scene.world.node_tree
    bg = nt.nodes.get("Background")
    normal = node(nt, "ShaderNodeTexCoord").outputs["Normal"]

    def highlight(direction, power, color):
        dot = node(nt, "ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        dot.inputs[1].default_value = Vector(direction).normalized()
        nt.links.new(normal, dot.inputs[0])
        positive = node(nt, "ShaderNodeMath")
        positive.operation = "MAXIMUM"
        nt.links.new(dot.outputs["Value"], positive.inputs[0])
        lobe = node(nt, "ShaderNodeMath")
        lobe.operation = "POWER"
        lobe.inputs[1].default_value = power
        nt.links.new(positive.outputs[0], lobe.inputs[0])
        tint = node(nt, "ShaderNodeVectorMath")
        tint.operation = "SCALE"
        tint.inputs[0].default_value = color
        nt.links.new(lobe.outputs[0], tint.inputs["Scale"])
        return tint.outputs[0]

    if aperture:
        reflected = Vector((-camera_dir.x, -camera_dir.y, camera_dir.z))
        glint = highlight(reflected+Vector((.09, .03, 0)), 24, (.19, .29, .43))
        soft = highlight((.30, -.79, .55), 8, (.10, .075, .060))
        stars = node(nt, "ShaderNodeTexVoronoi")
        stars.inputs["Scale"].default_value = 280
        nt.links.new(normal, stars.inputs["Vector"])
        pinpoints = node(nt, "ShaderNodeMath")
        pinpoints.operation = "LESS_THAN"
        pinpoints.inputs[1].default_value = .065
        nt.links.new(stars.outputs["Distance"], pinpoints.inputs[0])
        reflection = node(nt, "ShaderNodeVectorMath")
        reflection.operation = "ADD"
        nt.links.new(glint, reflection.inputs[0])
        nt.links.new(soft, reflection.inputs[1])
        night = node(nt, "ShaderNodeVectorMath")
        night.operation = "ADD"
        nt.links.new(reflection.outputs[0], night.inputs[0])
        night.inputs[1].default_value = (.125, .162, .220)
        star_glow = node(nt, "ShaderNodeVectorMath")
        star_glow.operation = "SCALE"
        star_glow.inputs[0].default_value = (.22, .28, .38)
        nt.links.new(pinpoints.outputs[0], star_glow.inputs["Scale"])
        sky = node(nt, "ShaderNodeVectorMath")
        sky.operation = "ADD"
        nt.links.new(night.outputs[0], sky.inputs[0])
        nt.links.new(star_glow.outputs[0], sky.inputs[1])
        nt.links.new(sky.outputs[0], bg.inputs[0])
        return

    glint = highlight((-camera_dir.x, -camera_dir.y, camera_dir.z), 7, (.50, .66, .84))
    soft = highlight((.8, -.38, .40), 5, (.27, .37, .49))
    combine = node(nt, "ShaderNodeVectorMath")
    combine.operation = "ADD"
    nt.links.new(glint, combine.inputs[0])
    nt.links.new(soft, combine.inputs[1])
    ambient = node(nt, "ShaderNodeVectorMath")
    ambient.operation = "ADD"
    nt.links.new(combine.outputs[0], ambient.inputs[0])
    ambient.inputs[1].default_value = (.16, .19, .24)
    nt.links.new(ambient.outputs[0], bg.inputs[0])


def render(data, keys, samples):
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector

    metadata = json.loads((data / "views.json").read_text())
    for key in keys:
        view = VIEWS[key]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        bpy.ops.import_scene.gltf(filepath=str(data / f"{key}.glb"))
        meshes = [o for o in scene.objects if o.type == "MESH"]
        for ob in meshes:
            # Preserve facet normals on panels and broad hard surfaces.
            if any(name in ob.name for name in ("film", "Aperture", "Ripstop", "Seams", "TRAC")):
                continue
            ob.data.set_sharp_from_angle(angle=pi/5)
        surface_details(bpy, aperture=key == "hero")

        direction = Vector(view["direction"]).normalized()
        orientation = (-direction).to_track_quat("-Z", "Y")
        right = orientation @ Vector((1, 0, 0))
        up = orientation @ Vector((0, 1, 0))
        bounds = [ob.matrix_world @ v.co for ob in meshes for v in ob.data.vertices]
        axes = right, up, direction
        ranges = [(min(p.dot(a) for p in bounds), max(p.dot(a) for p in bounds)) for a in axes]
        midpoint = sum((a*((lo+hi)/2) for a, (lo, hi) in zip(axes, ranges)),
                       Vector((0, 0, 0)))
        width, height = view["size"]
        span = max(ranges[0][1]-ranges[0][0],
                   (ranges[1][1]-ranges[1][0])*width/height) / view["fill"]
        bpy.ops.object.camera_add(location=midpoint+direction*span*2)
        camera = bpy.context.object
        camera.rotation_euler = orientation.to_euler()
        camera.data.type = "ORTHO"
        camera.data.lens = 58
        camera.data.ortho_scale = span
        camera.data.clip_start = max(.003, span*.0001)
        camera.data.clip_end = span*6
        scene.camera = camera
        illuminate(bpy, scene, midpoint, span, direction, key == "hero")
        bpy.context.view_layer.update()
        # Orthographic scale is one horizontal viewport width in scene units.
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = samples
        scene.cycles.use_adaptive_sampling = True
        scene.cycles.adaptive_threshold = .038
        scene.cycles.use_denoising = True
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.max_bounces = 6
        scene.render.threads_mode = "FIXED"
        scene.render.threads = 8
        scene.render.resolution_x = width
        scene.render.resolution_y = height
        scene.render.resolution_percentage = 100
        scene.render.film_transparent = True
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_mode = "RGBA"
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.view_settings.exposure = -.33
        scene.render.filepath = str(data / f"{key}_clean.png")
        # Projection uses render aspect ratio, so evaluate anchors after setting resolution.
        coords = {}
        for label in view["labels"]:
            p = world_to_camera_view(scene, camera, Vector(metadata["views"][key][label]))
            coords[label] = [p.x, 1-p.y]
        (data / f"{key}_projection.json").write_text(
            json.dumps({"points": coords, "span": span}))
        bpy.ops.render.render(write_still=True)


def compose(data, keys):
    from random import Random

    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    RENDERS.mkdir(exist_ok=True)
    meta = json.loads((data / "views.json").read_text())
    font_dir = Path("/usr/share/fonts/truetype/dejavu")
    acc = "#8fe0e8"
    ink = "#edf5fa"
    pale = "#abc0cf"
    leader = "#7597a8"
    border = "#304958"
    dark = "#0a1720"

    def font(size, bold=False, mono=False):
        name = "DejaVuSansMono" if mono else "DejaVuSans"
        return ImageFont.truetype(str(font_dir / (name+("-Bold" if bold else "")+".ttf")), size)

    yy, xx = np.mgrid[0:1080, 0:1920]
    cloud = np.exp(-((xx-940)/760)**2-((yy-525)/490)**2)
    rgb = np.stack([base+lift*cloud for base, lift in [(5, 11), (12, 19), (21, 25)]], axis=-1)
    backdrop = Image.fromarray(rgb.astype("uint8")).convert("RGBA")
    pen = ImageDraw.Draw(backdrop)
    rnd = Random(816)
    for _ in range(280):
        x, y = rnd.randrange(35, 1885), rnd.randrange(162, 951)
        level = rnd.randrange(31, 73)
        pen.point((x, y), (level, level+9, level+15))
        if level > 69:
            pen.point((x+1, y), (level-25, level-15, level-5))

    def clean(key):
        return Image.open(data / f"{key}_clean.png").convert("RGBA")

    for key in keys:
        view = VIEWS[key]
        if not (data / f"{key}_projection.json").exists() or not (data / f"{key}_clean.png").exists():
            continue
        idx = list(VIEWS).index(key)+1
        plate = backdrop.copy()
        x, y = view["origin"]
        w, h = view["size"]
        plate.alpha_composite(clean(key), (x, y))
        pen = ImageDraw.Draw(plate)
        pen.text((56, 29), "STELLAR ENGINE  /  SOLAR LIFTING ARRAY", font=font(16, mono=True), fill=acc)
        pen.text((56, 54), view["title"], font=font(48, bold=True), fill=ink)
        pen.text((59, 116), view["subtitle"], font=font(20), fill=pale)
        pen.text((1864, 43), f"M–{idx:02d}  /  05", font=font(19, mono=True), fill=acc, anchor="ra")
        pen.text((1864, 77), "JASON KING  /  CONCEPT STUDY", font=font(15, mono=True), fill=pale, anchor="ra")
        pen.line((56, 152, 1864, 152), fill=border, width=2)
        pen.line((56, 975, 1864, 975), fill=border, width=2)
        pen.text((56, 1017), "UNVERIFIED concept CAD - v3", font=font(21, bold=True), fill=ink)
        footer = {
            "hero": (f'{meta["side"]:,.0f} m nominal square  /  {meta["pitch"]:g} m ripstop pitch  /  '
                     f'≈{meta["film_um"]:.1f} µm equivalent film, CAD thickness exaggerated to {meta["cad_film"]:g} m'),
            "hub_detail": f'{meta["hub"]:g} m bus  /  Boom and film roots shown locally',
            "tip_detail": "Corner detail  /  Parabolic cord geometry and hinge hardware are illustrative",
            "stowed": "Packing volume, deployment sequence and launch loads are unverified",
            "exploded": "Illustrative offsets  /  Scale applies to individual components",
        }[key]
        pen.text((1864, 1019), footer, font=font(17), fill=pale, anchor="ra")

        if key == "hero":
            pen.text((1864, 1045), "Tapes, seams, cords and boom rigging enlarged for visibility in this view",
                     font=font(15), fill=pale, anchor="ra")

        projection = json.loads((data / f"{key}_projection.json").read_text())
        points = {label: (x+u*w, y+v*h) for label, (u, v) in projection["points"].items()}
        ppm = w/projection["span"]

        def scale_bar(length, start=(56, 936)):
            a, b = start
            width = length*ppm
            for i in range(4):
                x0, x1 = a+width*i/4, a+width*(i+1)/4
                pen.rectangle((x0, b, x1, b+6), outline=acc, fill=ink if i%2==0 else dark)
            pen.text((a+width+13, b+3), f"{length:g} m", font=font(16, mono=True),
                     fill=ink, anchor="lm")

        def callout(label, target, stop, side, elbow):
            tx, ty = target
            a, b = stop
            pen.line([target, elbow, stop], fill=leader, width=1)
            pen.ellipse((tx-4, ty-4, tx+4, ty+4), outline=dark, fill=acc, width=1)
            offset = 10 if side == "right" else -10
            pen.text((a+offset, b), label, font=font(19), fill=ink,
                     anchor="lm" if side == "right" else "rm")

        scale_bar(view["scale"])
        if key == "hero":
            pen.line((1341, 175, 1341, 944), fill=border, width=1)
            # The insets use the same model and material treatment at independent scales.
            for inset, panel_top, label, sub in [
                ("hub_detail", 188, "HUB  /  DEPLOYED", "Avionics and deployment mechanisms"),
                ("tip_detail", 566, "BOOM TIP  /  ARTICULATED", "Vane bearing, anchor and take-up hardware"),
            ]:
                if not (data / f"{inset}_clean.png").exists():
                    continue
                pen.rectangle((1372, panel_top, 1864, panel_top+342), outline=border, fill="#0b1723")
                inset_image = clean(inset)
                inset_image.thumbnail((464, 280), Image.Resampling.LANCZOS)
                plate.alpha_composite(inset_image, (1618-inset_image.width//2, panel_top+35))
                pen.text((1390, panel_top+14), label, font=font(15, bold=True, mono=True), fill=acc)
                pen.text((1390, panel_top+316), sub, font=font(15), fill=pale)
            # Dedicated top and bottom callout lanes keep the aperture readable.
            top = ["Ripstop tape grid", "Spreader and guy lines", "Bonded diagonal seam", "Articulated tip vane"]
            bottom = [label for label in view["labels"] if label not in top]
            for labels, ty, turn in [(top, 190, 60), (bottom, 881, -60)]:
                labels = sorted(labels, key=lambda label: points[label][0])
                for i, label in enumerate(labels):
                    pos = (93+i*304, ty)
                    target = points[label]
                    pen.line([target, (pos[0], ty+turn), (pos[0], ty+13*(1 if turn>0 else -1))],
                             fill=leader, width=1)
                    u, v = target
                    pen.ellipse((u-4, v-4, u+4, v+4), fill=acc, outline=dark)
                    pen.text(pos, label, font=font(18), fill=ink, anchor="lm")
        else:
            ordered = sorted(points, key=lambda label: points[label][0])
            cut = (len(ordered)+1)//2
            for side, labels, rail, elbow_x in [
                ("left", ordered[:cut], 312, 401),
                ("right", ordered[cut:], 1608, 1519),
            ]:
                if key == "stowed" and side == "right":
                    rail, elbow_x = 1480, 1395
                labels.sort(key=lambda label: points[label][1])
                top = 294 if key == "stowed" else 261
                for row, label in enumerate(labels):
                    h0 = top+row*(130 if len(labels) < 5 else 124)
                    target = points[label]
                    bend = min(elbow_x, target[0]-26) if side == "left" else max(elbow_x, target[0]+26)
                    callout(label, target, (rail, h0), side, (bend, h0))
            if key == "stowed":
                # Screen-space reference silhouette uses the same metres-to-pixels scale.
                bx, by = 1733, 871
                height = meta["human"]
                profile = [(-.09,.00),(-.15,.03),(-.13,.60),(-.17,.93),(-.24,.73),
                           (-.30,.77),(-.25,1.06),(-.20,1.34),(-.14,1.42),
                           (-.07,1.46),(-.09,1.57),(-.10,1.67),(-.06,1.76),
                           (0,1.80),(.062,1.76),(.10,1.67),(.09,1.57),(.07,1.46),
                           (.20,1.38),(.23,1.11),(.31,.78),(.23,.74),(.16,.99),
                           (.14,.70),(.17,.04),(.11,.00),(.055,.02),(.01,.64),
                           (-.02,.64),(-.06,.03)]
                pen.polygon([(bx+a*ppm, by-b*ppm*height/1.8) for a,b in profile], fill="#99b9c9")
                pen.line((bx-72, by, bx+72, by), fill=border, width=2)
                pen.text((bx, by+18), f"{height:g} m human", font=font(18),
                         fill=ink, anchor="mt")
        plate.convert("RGB").save(RENDERS / f"mirror_{key}.png", optimize=True)


def main():
    import argparse

    if "--compose" in sys.argv:
        data = Path(sys.argv[sys.argv.index("--compose")+1]).resolve()
        compose(data, sys.argv[sys.argv.index("--compose")+2:] or list(VIEWS))
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--views", nargs="+", choices=VIEWS,
                        default=["hub_detail", "tip_detail", "stowed", "exploded", "hero"])
    parser.add_argument("--samples", type=int, default=64)
    args = parser.parse_args(sys.argv[sys.argv.index("--")+1:])
    data = args.directory.resolve()
    render(data, args.views, args.samples)
    import subprocess
    design_python = HERE.parents[1] / ".venv-dyson/bin/python"
    subprocess.run([str(design_python), str(Path(__file__).resolve()), "--compose", str(data), *args.views],
                   check=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})


if __name__ == "__main__":
    main()
