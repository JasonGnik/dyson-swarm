"""Prepare licensed display maps and a magnitude-limited HYG 4.1 extract."""
import csv
import io
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import urlopen
from PIL import Image, ImageFilter, ImageOps

DEST = Path(__file__).resolve().parents[3] / "web/sim/assets"
MAPS = {"mercury": "mercury", "venus": "venus_atmosphere", "earth": "earth_daymap",
        "mars": "mars", "jupiter": "jupiter", "saturn": "saturn", "uranus": "uranus",
        "neptune": "neptune", "saturn_rings": "saturn_ring_alpha", "sky": "stars_milky_way",
        "earth_clouds": "earth_clouds", "solar_activity": "sun"}
MIRROR = "https://raw.githubusercontent.com/GemB1123/gemb-planet-textures/HEAD/"

def prepare_map(row):
    name, original = row
    suffix = ".png" if name == "saturn_rings" else ".jpg"
    filename = "2k_" + original + suffix
    for url in ["https://www.solarsystemscope.com/textures/download/" + filename,
                MIRROR + (filename if name == "sky" else ("sun" if name == "solar_activity" else name) + suffix)]:
        try:
            with urlopen(url, timeout=45) as response:
                pic = Image.open(io.BytesIO(response.read()))
                pic.load()
            break
        except (OSError, ValueError):
            continue
    else:
        raise RuntimeError(filename)
    if name == "solar_activity":
        pic = ImageOps.autocontrast(pic.convert("L"), cutoff=1)
    if name == "sky":
        # Keep the diffuse dust and unresolved starlight below the HYG points.
        pic = pic.filter(ImageFilter.MedianFilter(3))
    pic.thumbnail((2048 if name in ("sky","saturn_rings","earth","jupiter","saturn") else 1024, 1024))
    pic.save(DEST / (name + suffix), optimize=True, quality=85)
    print(name, pic.size, flush=True)

def catalog():
    path = "https://raw.githubusercontent.com/astronexus/HYG-Database/main/hyg/CURRENT/hygdata_v41.csv"
    with urlopen(path) as source:
        rows = [[round(float(s["ra"]),6),round(float(s["dec"]),5),float(s["mag"]),
                 float(s["ci"] or .65),int(s["hip"] or 0)] for s in csv.DictReader(io.TextIOWrapper(source))
                if s["id"] != "0" and float(s["mag"]) <= 6.5]
    (DEST / "hyg-bright.json").write_text(json.dumps(rows, separators=(",",":")))
    print(len(rows), "stars", flush=True)

if __name__ == "__main__":
    DEST.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(prepare_map, MAPS.items()))
    catalog()
