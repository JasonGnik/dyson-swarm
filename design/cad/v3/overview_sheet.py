"""Compose a 1920 × 1080 overview from the six finished CAD plates."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


RENDERS = Path(__file__).resolve().parent / "renders"
FONTS = Path("/usr/share/fonts/truetype/dejavu")

VIEWS = (
    ("station_hero", "Caplan engine station",
     "44 km axial span · intake, fusion core and exhaust"),
    ("mirror_hero", "Solar lifting mirror",
     "1 km square · tensioned aperture and attitude vanes"),
    ("mirror_hub_detail", "Central bus and deployment",
     "4 m bus · avionics, reaction wheels and payout hardware"),
    ("station_exploded", "Station assembly breakdown",
     "Axial subsystems, service spine and radiator wings"),
    ("swarm_context", "Solar lifting swarm",
     "0.4 AU · mirrors and station enlarged for visibility"),
    ("station_intake_detail", "Magnetic intake funnel",
     "24 / 20 km diameters · coil stack and axial half-section"),
)


def main():
    sheet = Image.new("RGB", (1920, 1080), "#0b1420")
    draw = ImageDraw.Draw(sheet)
    title_font = ImageFont.truetype(str(FONTS / "DejaVuSans-Bold.ttf"), 46)
    view_font = ImageFont.truetype(str(FONTS / "DejaVuSans-Bold.ttf"), 24)
    body_font = ImageFont.truetype(str(FONTS / "DejaVuSans.ttf"), 16)
    status_font = ImageFont.truetype(str(FONTS / "DejaVuSansMono-Bold.ttf"), 17)
    ink, pale, amber = "#eef4fa", "#abc0d1", "#f0b879"
    rule = "#2a4256"

    draw.text((48, 44), "Stellar engine - concept CAD v3",
              font=title_font, fill=ink, anchor="lt")
    draw.text((1872, 59), "UNVERIFIED concept CAD - v3",
              font=status_font, fill=amber, anchor="rt")
    draw.line((48, 116, 1871, 116), fill=rule)

    for index, (stem, title, caption) in enumerate(VIEWS):
        x = 48 + (index % 3) * 612
        y = 142 + (index // 3) * 420
        draw.rectangle((x, y, x + 599, y + 395), fill="#111e2c", outline=rule)
        draw.text((x + 16, y + 17), title, font=view_font, fill=ink, anchor="lt")
        with Image.open(RENDERS / f"{stem}.png") as plate:
            # The card title replaces the plate masthead. Retain the callout rails
            # and scale bars below it, and crop the empty side margins.
            top = 154 if stem.startswith(("mirror_", "swarm_")) else 130
            detail = plate.convert("RGB").crop((23, top, 1897, 1067))
            height = round(detail.height * 598 / detail.width)
            sheet.paste(detail.resize((598, height), Image.Resampling.LANCZOS),
                        (x + 1, y + 353 - height))
        draw.text((x + 16, y + 368), caption, font=body_font, fill=pale, anchor="lt")

    draw.line((48, 997, 1871, 997), fill=rule)
    draw.text((48, 1020), "Equivalent film ≈4.2 µm · CAD thickness 0.3 m · hero rigging enlarged",
              font=body_font, fill=pale, anchor="lt")
    draw.text((1872, 1020), "Representative radiators · required footprint ≈1.6 × 10²¹ m²",
              font=body_font, fill=pale, anchor="rt")
    sheet.save(RENDERS / "overview_sheet.png", optimize=True)


if __name__ == "__main__":
    main()
