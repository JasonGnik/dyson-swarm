"""Run M dimensions in metres and degrees."""
import json
from math import sqrt

from v3_params import P, DESIGN

CAD = P["cad"]["mirror"]
LIFT = P["lifting_mirror"]
SIDE = LIFT["side_m"]
HUB = CAD["hub_width_m"]
DEPTH = CAD["hub_depth_m"]
FILM = CAD["visual_film_thickness_m"]
CORD = CAD["edge_cord_diameter_m"]
VANE_L = CAD["vane_length_m"]
VANE_W = CAD["vane_width_m"]
VANE_T = CAD["vane_thickness_m"]
GAP = CAD["assembly_clearance_m"]
PV_T = CAD["pv_thickness_m"]
PV = sqrt(json.loads((DESIGN / "calcs/out/01_mirrors.json").read_text())
          ["lifting"]["pv_area"]["value"])
LOADING = LIFT["areal_density_g_m2"]
THICKNESS_UM = 1000 * LOADING / CAD["film_density_kg_m3"]

# All values below are ILLUSTRATIVE concept detail, not sized by calcs.
SAG = SIDE * 0.026
GRID_PITCH = 40
GRID_WIDTH = 0.92
SEAM_WIDTH = 2.4
DOUBLER = 21
# ILLUSTRATIVE concept detail, not sized by calcs. Hero display only.
HERO_GRID_WIDTH = 2.9
HERO_SEAM_WIDTH = 8.0
HERO_CORD_DIAMETER = 4.0
HERO_BOOM_WIDTH = 3.2
HERO_SPREADER_WIDTH = 18
HERO_SPREADER_RADIUS = 1.65
HERO_GUY_RADIUS = 1.0
FILM_ROOT = HUB * 0.75
BOOM_WIDTH = 1.5
BOOM_WEB = 0.10
BOOM_Z = -0.22
ROOT_SAMPLE = 2.30
SPREADER_PITCH = 48
SPREADER_WIDTH = 7.4
TIP_LENGTH = 6.4
HINGE_SPAN = 2.25
SPRING_RADIUS = .30
SPRING_WIRE_RADIUS = .058
SPRING_TURNS = 8
DISH_WALL = .048
DISH_MERIDIAN_STEPS = 12
DISH_AZIMUTH_STEPS = 96
VANE_TILTS = ((-26, 12), (33, -14), (-12, 23), (44, 8))
SPOOL_R = HUB * 0.143
SPOOL_SPAN = HUB * 0.31
WHEEL_R = HUB * 0.105
CANISTER_L = HUB * 0.32
CANISTER_R = HUB * 0.10
DISH_R = HUB * 0.20
ADAPTER_R = HUB * 0.43
HUMAN_HEIGHT = 1.8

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
GIMBAL_YAW_RADII = (1.04, .67)
GIMBAL_PITCH_PIN_RADIUS = .27
GIMBAL_PITCH_ARM_RADIUS = .24
VANE_MINI_BOOM_LENGTH = 3.4
VANE_MINI_BOOM_RADIUS = .28
VANE_FRAME_RADIUS = .28
VANE_BATTEN_RADIUS = .09
ADAPTER_FLANGE_THICKNESS = .22
FOLDED_VANE_LAYERS = 7
FOLDED_VANE_LAYER_PITCH = .056
FOLDED_VANE_LAYER_SIZE = (.53, .92, .041)
FOLDED_VANE_LOCK_SIZE = (.65, .095, .49)
