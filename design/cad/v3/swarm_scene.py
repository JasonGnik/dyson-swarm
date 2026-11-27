"""Dimensions and plate compositor for the X2 swarm context study.

Run with design/.venv-dyson/bin/python swarm_scene.py. Blender writes clean
passes and projection data to a temporary directory before compositing.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import tempfile
from pathlib import Path

from v3_params import BLENDER, EXPORTS, P, RENDERS, V3

AU = P["constants"]["AU_m"]
SUN = P["constants"]["R_sun_m"] / AU
ORBIT = P["lifting_mirror"]["radius_AU"]
ENGINE = P["engine"]["radius_AU"]
SIDE = P["lifting_mirror"]["side_m"]
BUS = P["cad"]["mirror"]["hub_width_m"]
THICKNESS_UM = (P["lifting_mirror"]["areal_density_g_m2"] * 1000
                / P["cad"]["mirror"]["film_density_kg_m3"])

# ILLUSTRATIVE concept detail, not sized by calcs. Display spans in AU,
# point count, shell coverage, and local mirror staging are view choices.
MIRROR_DISPLAY = .00185
STATION_DISPLAY = .045
MIRROR_COUNT = 2800
LOCAL_MIRRORS = ((-20, -8, 11), (-12, -5, 15), (7, -11, 13),
                 (18, 9, -10), (-7, 13, -14), (10, -14, -13))
CONTEXT_SIZE = (1792, 768)
PANEL_SIZE = (336, 448)
# ILLUSTRATIVE concept detail, not sized by calcs. The tracker dimensions
# match the baffle in mirror_detail.py and the reused mirror GLB.
TRACKER_APERTURE = .29

W, H = 1920, 1080
ACC = "#8fe0e8"
INK = "#edf5fa"
PALE = "#abc0cf"
LINE = "#587989"
BORDER = "#304958"
GOLD = "#ffd18b"
FONTS = Path("/usr/share/fonts/truetype/dejavu")


def station_info():
    return json.loads((EXPORTS / "station_v3_bom.json").read_text())


def font(size, bold=False, mono=False):
    from PIL import ImageFont

    family = "DejaVuSansMono" if mono else "DejaVuSans"
    return ImageFont.truetype(str(FONTS / (family + ("-Bold" if bold else "") + ".ttf")), size)


def base(title, subtitle, number):
    import numpy as np
    from PIL import Image, ImageDraw
    from random import Random

    y, x = np.ogrid[:H, :W]
    cloud = np.exp(-((x - 960) / 880)**2 - ((y - 570) / 510)**2)
    rgb = np.stack([b + d * cloud for b, d in [(6, 8), (13, 14), (23, 21)]], axis=-1)
    plate = Image.fromarray(rgb.astype("uint8")).convert("RGBA")
    d = ImageDraw.Draw(plate)
    rng = Random(240)
    for _ in range(310):
        x, y = rng.randint(65, 1855), rng.randint(156, 919)
        v = rng.randint(27, 70)
        d.point((x, y), (v, v + 8, v + 17, 255))
    d.text((56, 29), "STELLAR ENGINE  /  SOLAR LIFTING ARRAY", font=font(16, mono=True), fill=ACC)
    d.text((55, 53), title, font=font(48, bold=True), fill=INK)
    d.text((58, 114), subtitle, font=font(20), fill=PALE)
    d.text((1864, 43), f"X2–{number:02d}  /  02", font=font(19, mono=True), fill=ACC, anchor="ra")
    d.text((1864, 77), "JASON KING  /  CONCEPT STUDY", font=font(15, mono=True), fill=PALE, anchor="ra")
    d.line((56, 152, 1864, 152), fill=BORDER)
    d.line((56, 976, 1864, 976), fill=BORDER)
    d.text((56, 1017), "UNVERIFIED concept CAD - v3", font=font(21, bold=True), fill=INK)
    return plate


def scale_bar(draw, x, y, width, label):
    mid = x + width / 2
    draw.line((x, y, x + width, y), fill=INK, width=2)
    draw.line((mid, y, x + width, y), fill=ACC, width=2)
    for tx in (x, mid, x + width):
        draw.line((tx, y - 5, tx, y + 5), fill=INK)
    draw.text((mid, y + 12), label, font=font(15, mono=True), fill=INK, anchor="mt")


def callout(draw, title, detail, at, elbow, target, color=ACC):
    x, y = at
    draw.text((x, y), title, font=font(20, bold=True), fill=INK)
    draw.text((x, y + 27), detail, font=font(16), fill=PALE)
    start_y = y + 51 if elbow[1] > y else y - 8
    draw.line(((x, start_y), elbow, target), fill=LINE, width=1)
    tx, ty = target
    draw.ellipse((tx - 3, ty - 3, tx + 3, ty + 3), fill="#101c29", outline=color)


def arrow(draw, a, b, color=ACC):
    ax, ay = a
    bx, by = b
    angle = math.atan2(by - ay, bx - ax)
    draw.line((a, b), fill=color, width=1)
    tip = [(bx - 8 * math.cos(angle + v), by - 8 * math.sin(angle + v)) for v in (-.55, .55)]
    draw.polygon([b, *tip], fill=color)


def context_plate(data, meta):
    from PIL import Image, ImageDraw, ImageFilter

    plate = base("Solar lifting swarm", "Heliocentric context  /  Caplan-type station and material flows", 1)
    origin = (64, 164)
    clean = Image.open(data / "context.png").convert("RGBA")

    def point(name):
        x, y = meta["anchors"][name]
        return x + origin[0], y + origin[1]

    sx, sy = point("sun")
    glow = Image.new("RGBA", plate.size)
    for radius, blur, alpha in [(15, 21, 155), (10, 6, 185)]:
        layer = Image.new("RGBA", plate.size)
        ImageDraw.Draw(layer).ellipse((sx-radius, sy-radius, sx+radius, sy+radius),
                                      fill=(255, 132, 46, alpha))
        glow.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))
    plate.alpha_composite(glow)
    plate.alpha_composite(clean, origin)
    d = ImageDraw.Draw(plate)
    callout(d, "Solar lifting mirrors", f"{ORBIT:g} AU orbit · {MIRROR_COUNT:,} illustrated apertures",
            (128, 211), (233, 307), point("mirrors"))
    callout(d, "Reflected sunlight", "Selected optical paths", (474, 192), (591, 314), point("optics"), GOLD)
    callout(d, "Heated photosphere", "Lift patch on the sunward axis", (808, 192), (818, 371), point("spot"), GOLD)
    callout(d, "Lifted plasma", "Illustrated flow to magnetic intake", (1158, 220), (1215, 365), point("plume"))
    callout(d, "Engine station", f"{ENGINE:g} AU · magnetic intake faces the Sun", (1493, 308),
            (1493, 413), point("station"))
    callout(d, "Hydrogen return", "−X · toward the Sun", (1006, 780), (1006, 695), point("return"))
    callout(d, "Helium-fed exhaust", "+X · away from the Sun", (1562, 702), (1588, 621), point("exhaust"), GOLD)

    mirror_factor = MIRROR_DISPLAY * AU / SIDE
    station_factor = STATION_DISPLAY * AU / (1000 * station_info()["nominal_axial_span_km"])
    d.text((56, 910), f"Objects enlarged for visibility · mirrors ≈{round(mirror_factor, -3):,.0f}× · "
           f"station ≈{round(station_factor, -3):,.0f}×", font=font(19, bold=True), fill=INK)
    d.text((56, 937), "Sun and orbit radius to scale · orbit plane tilted in view · flow widths and mirror distribution schematic",
           font=font(16), fill=PALE)
    scale_bar(d, 1837 - .1 * meta["pixels_per_unit"], 924, .1 * meta["pixels_per_unit"], "0.1 AU")
    area = station_info()["radiators"]["required_footprint_m2"] / 1e21
    d.text((1864, 1019), f"Representative radiator panels, not to required area · {area:.2g} × 10²¹ m²",
           font=font(17), fill=PALE, anchor="ra")
    plate.convert("RGB").save(RENDERS / "swarm_context.png")


def ladder_plate(data, meta):
    from PIL import Image, ImageDraw, ImageFilter

    nominal = station_info()["nominal_axial_span_km"]
    plate = base("From orbit to optics", "Five orthographic views  /  each panel has its own scale",
                 2)
    d = ImageDraw.Draw(plate)
    stride, left, top, width, bottom = 365, 56, 176, 348, 896
    views = [
        ("orbit", "Solar orbit", f"{ORBIT:g} AU radius", .1, "0.1 AU",
         ("Sun and orbit radius to scale.", "Station and mirrors enlarged.")),
        ("station", "Engine station", f"{nominal:g} km axial span", 10, "10 km",
         ("Nearby mirrors at local scale.", "Placement is illustrative.")),
        ("mirror", "Lifting mirror", f"{SIDE / 1000:g} km film side", .5, "500 m",
         (f"Aluminized film ≈{THICKNESS_UM:.1f} µm equivalent.",
          f"CAD film exaggerated to {P['cad']['mirror']['visual_film_thickness_m']:g} m.")),
        ("hub", "Avionics hub", f"{BUS:g} m bus", 2, "2 m",
         ("Avionics, attitude control", "and deployment mechanisms.")),
        ("tracker", "Star tracker", f"Ø {TRACKER_APERTURE:g} m clear aperture", .2, "0.2 m",
         ("Optical baffle and lens", "isolated from the hub.")),
    ]
    projected = {}
    for i, (key, title, dimension, bar, label, description) in enumerate(views):
        x = left + i * stride
        d.rectangle((x, top, x + width, bottom), fill="#0d1926", outline=BORDER)
        d.text((x + 17, top + 19), title, font=font(25, bold=True), fill=INK)
        d.text((x + 17, top + 57), dimension, font=font(18, mono=True), fill=ACC)
        d.line((x + 16, top + 95, x + width - 16, top + 95), fill=BORDER)

        clean = Image.open(data / f"{key}.png").convert("RGBA")
        xy = x + (width - clean.width) // 2, top + 104
        if key == "orbit":
            cx, cy = meta[key]["anchors"]["sun"]
            glow = Image.new("RGBA", clean.size)
            ImageDraw.Draw(glow).ellipse((cx-2, cy-2, cx+2, cy+2), fill=(255, 143, 48, 230))
            plate.alpha_composite(glow.filter(ImageFilter.GaussianBlur(3)), xy)
        plate.alpha_composite(clean, xy)
        d = ImageDraw.Draw(plate)
        if i < len(views) - 1:
            ax, ay = meta[key]["anchors"]["zoom"]
            qx, qy = ax + xy[0], ay + xy[1]
            edge = 10 if key != "station" else 8
            d.rectangle((qx-edge, qy-edge, qx+edge, qy+edge), outline=ACC, width=1)
            # Keep links at the edge of each image to leave the part unobstructed.
            projected[key] = (qx, qy, edge, x)
        length = bar * meta[key]["pixels_per_unit"]
        scale_bar(d, x + (width - length) / 2, top + 568, length, label)
        d.line((x + 16, top + 623, x + width - 16, top + 623), fill=BORDER)
        for j, line in enumerate(description):
            d.text((x + 17, top + 644 + j * 24), line, font=font(16), fill=PALE)

    for key, (x, y, r, panel) in projected.items():
        # Pull the locator toward the panel edge before crossing the gutter.
        rail = top + 542
        d.line(((x, y+r), (x, rail), (panel+width, rail)), fill=LINE)
        arrow(d, (panel+width-4, rail), (panel+stride+10, rail))

    d.text((56, 921), "Zoom boxes locate the next subject. Optical aperture is measured across the star tracker bore.",
           font=font(17), fill=PALE)
    area = station_info()["radiators"]["required_footprint_m2"] / 1e21
    d.text((1864, 1019), f"Representative radiator panels, not to required area · {area:.2g} × 10²¹ m²",
           font=font(17), fill=PALE, anchor="ra")
    plate.convert("RGB").save(RENDERS / "swarm_scale_ladder.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plate", choices=("context", "ladder", "all"), default="all", nargs="?")
    parser.add_argument("--workdir", type=Path, help="Retain clean passes in a directory under /tmp")
    options = parser.parse_args()
    RENDERS.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="swarm-x2-") as tmp:
        work = (options.workdir or Path(tmp)).resolve()
        if not work.is_relative_to("/tmp"):
            parser.error("--workdir must be under /tmp")
        work.mkdir(parents=True, exist_ok=True)
        config = {key: globals()[key] for key in (
            "SUN", "ORBIT", "ENGINE", "SIDE", "BUS", "MIRROR_DISPLAY", "STATION_DISPLAY",
            "MIRROR_COUNT", "LOCAL_MIRRORS", "CONTEXT_SIZE", "PANEL_SIZE", "TRACKER_APERTURE",
        )}
        config["station_m"] = station_info()["nominal_axial_span_km"] * 1000
        (work / "config.json").write_text(json.dumps(config))
        subprocess.run([BLENDER, "-b", "--factory-startup", "-t", "8", "--python-exit-code", "1",
                        "-P", str(V3 / "swarm_blender.py"), "--", str(work), options.plate],
                       check=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        meta = json.loads((work / "projection.json").read_text())
        if options.plate in ("context", "all"):
            context_plate(work, meta["context"])
        if options.plate in ("ladder", "all"):
            ladder_plate(work, meta)


if __name__ == "__main__":
    main()
