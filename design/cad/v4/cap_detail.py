"""Run C display geometry. ILLUSTRATIVE concept detail, not sized by calcs.

The macro model uses 1 model metre per AU (1000 CAD mm per AU).
Macro wedges are diagram cells, with seams opened for legibility. The sector
panel is drawn in metres and normalized to one nominal panel side in Blender.
"""
import math

CAD_MM_PER_AU = 1000.
BAND_DEPTH_FRACTION = .0024  # radial display thickness / shell radius
BAND_SEAM_FRACTION = .07    # fraction of each band width left open on rim side
AZIMUTH_CELLS = 72
AZIMUTH_SEAM_FRACTION = .035
COLOR_STOPS = [(79, 125, 180), (58, 170, 186), (118, 211, 180), (233, 215, 128)]
ALPHA_STOPS = [(116, 103, 179), (161, 132, 203), (206, 172, 214), (243, 211, 180)]
SAMPLE_RING = 25  # one-based, from rim
# These items are display geometry, independent of the mass budget.
PANEL = dict(film_depth_m=.30, grid=20, vane_length_fraction=.50,
             vane_offset_fraction=.425, edge_rail_m=5, boom_m=5,
             harness_m=2, hub_width_m=62, hub_depth_m=12, seam_m=1.5,
             clevis_m=9, pin_m=3, blanket_m=3, wrinkle_m=.12)
SHADE_DISPLAY = 480  # diameter of area-equivalent disk, edge-on vertical glyph


def grade_color(weight, weights, palette):
    t = (weight - min(weights)) / (max(weights) - min(weights))
    i = min(int(t * (len(palette)-1)), len(palette)-2)
    f = t*(len(palette)-1)-i
    return tuple(round(a*(1-f)+b*f) for a,b in zip(palette[i],palette[i+1]))


def display_bounds(ring):
    lo, hi = ring['outer_colat_deg'], ring['inner_colat_deg']
    return math.radians(lo - BAND_SEAM_FRACTION*(lo-hi)), math.radians(hi)

# Context symbols, schematic lane and section drawing conventions.
TRAFFIC_REFERENCE_AU = .51
EARTH_DISPLAY = 75
LOCAL_EARTH_DISPLAY = 8
LOCAL_SHADE_DISPLAY = 24
