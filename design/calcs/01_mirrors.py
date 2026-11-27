"""Statite cap geometry, local-reradiation optics and Earth shade sizing."""
from math import asin, ceil, cos, degrees, isclose, pi, radians
import sys

import numpy as np

from common import AU, P, Q_, ROOT, RS, save, source_json

sys.path.insert(0, str(ROOT / "sim"))
import statite_cap as optics

p = P["statite"]
shade = P["sunshade"]
radius = p["radius_AU"] * AU
rim = p["max_rim_deg"]
panel_area = Q_(p["side_m"], "m") ** 2
fill = (p["side_m"] / p["slot_pitch_m"]) ** 2
trace = source_json(p["trace_source"])
for key, value in (("radius_AU", p["radius_AU"]), ("rim_deg", rim),
                   ("active_area_fraction", fill), ("slope_sigma_mrad", p["slope_sigma_mrad"]),
                   ("pointing_sigma_mrad", p["pointing_sigma_mrad"])):
    if not isclose(trace[key], value):
        raise ValueError(f"Re-trace required for changed {key}")

closed = trace["local"]
closed_thrust = Q_(closed["thrust_N"], "N")
solar_allowance = degrees(asin((RS / radius).to("").m))
inclination = p["max_planet_inclination_deg"]


def sky_fraction(angle):
    return (1 - cos(radians(angle))) / 2


def thrust_scale(angle):
    return sky_fraction(angle) / sky_fraction(rim)


def annulus_trace(hole, local=True):
    model = "local" if local else "uniform"
    return optics.slotted_trace(P, rim, p["slope_sigma_mrad"], hole_deg=hole, models=(model,))[model]


baseline_hole = p["axial_hole_half_angle_deg"]
engine_hole = p["engine_axial_hole_half_angle_deg"]
control = annulus_trace(0)
for key in ("thrust_N", "peak_panel_K", "gain", "earth_photospheric_irradiance_over_bare", "panel_loading_g_m2"):
    np.testing.assert_allclose(control[key], closed[key], rtol=1e-10, atol=0)
annular = annulus_trace(engine_hole)
annular_thrust = Q_(annular["thrust_N"], "N")
hole_loss = closed_thrust - annular_thrust

if baseline_hole == 0:
    local, uniform = closed, trace["uniform"]
    # S6 ring_index increases with cos(theta). The JSON edge array runs in
    # the opposite direction. Emit both in rim-to-pole order.
    edges = np.asarray(trace["cap_ring_cos_colatitude_edges"])[::-1]
else:
    local = annular if baseline_hole == engine_hole else annulus_trace(baseline_hole)
    uniform = annulus_trace(baseline_hole, local=False)
    edges = np.linspace(cos(radians(rim)), cos(radians(baseline_hole)), trace["cap_ring_bins"]+1)

thrust = Q_(local["thrust_N"], "N")
loading = local["panel_loading_g_m2"]
density = Q_(np.average(loading, weights=np.diff(edges)), "g/m^2")
density_range = [Q_(value, "g/m^2") for value in (min(loading), max(loading))]
covered_fraction = sky_fraction(rim) - sky_fraction(baseline_hole)
shell_area = (4 * pi * radius**2 * covered_fraction).to("m^2")
active_area = fill * shell_area
count = ceil((active_area / panel_area).to("").m)
trade = {}
for angle in range(30, rim + 1, 5):
    coverage = max(0, sky_fraction(angle) - sky_fraction(baseline_hole))
    returned = p["reflectivity"] * coverage * uniform["return_fraction"]
    trade[str(angle)] = dict(
        covered_sky_fraction=coverage, full_fill_uniform_earth_gain=1/(1-returned),
        slotted_uniform_earth_gain=1/(1-fill*returned),
        slotted_local_thrust=thrust * coverage/covered_fraction,
        full_fill_local_thrust=Q_(p["full_fill_local_thrust_N"], "N") * thrust_scale(angle),
        full_fill_uniform_thrust=Q_(p["full_fill_uniform_thrust_N"], "N") * thrust_scale(angle),
        full_fill_local_earth_gain=p["full_fill_local_earth_gain"] if angle == rim else None)

earth_gain = local["earth_photospheric_irradiance_over_bare"]
earth_ir = local["earth_cap_ir_over_bare"]
ir_total = sum(earth_ir.values())
block = 1 - (1-ir_total) / earth_gain
earth_area = pi * Q_(shade["earth_mean_radius_m"], "m")**2
reference_area = Q_(shade["reference_area_m2"], "m^2")
penumbra = (reference_area / (shade["reference_blocking_fraction"] * earth_area)).to("").m
shade_area = (block * earth_area * penumbra).to("m^2")
shade_density = Q_(shade["areal_density_g_m2"], "g/m^2")
flyer_area = pi * Q_(shade["flyer_optical_diameter_m"], "m")**2 / 4
alpha_rim = abs(P["planets"]["alpha_cen_latitude_deg"]) - inclination - solar_allowance
alpha_trace = optics.slotted_trace(P, alpha_rim, p["slope_sigma_mrad"], hole_deg=baseline_hole)
reference_slope = 0.1
if p["slope_sigma_mrad"] != reference_slope:
    alpha_trace["reference_0p1_mrad"] = optics.slotted_trace(
        P, alpha_rim, reference_slope, hole_deg=baseline_hole, models=("local",))["local"]
save("alpha_cap_trace", alpha_trace)
save("01_mirrors", dict(
    statite=dict(
        source=p["trace_source"], deployment_status=trace["commissioning"]["status"],
        status="v3 neutral-vane comparison. All-up supported mass includes foil, hardware and ballast. Static radial balance by ring; lateral IR remains untrimmed.",
        radius=radius.to("astronomical_unit"), temperature_limit=Q_(p["temperature_limit_K"], "K"),
        peak_temperature=Q_(local["peak_panel_K"], "K"), recycling_gain=local["gain"],
        return_probability=local["return_fraction"], rim=Q_(rim, "degree"),
        axial_hole_half_angle_deg=baseline_hole,
        engine_hole_trade=dict(half_angle_deg=engine_hole, removed_area_fraction=thrust_scale(engine_hole),
                               thrust=annular_thrust, closed_cap_thrust=closed_thrust,
                               thrust_loss=hole_loss, thrust_loss_fraction=(hole_loss/closed_thrust).m,
                               status="Local-reradiation and film-IR annular trace. Plume clearance UNVERIFIED."),
        solar_angular_allowance=Q_(solar_allowance, "degree"),
        polar_clearance=Q_(90 - rim - inclination - solar_allowance, "degree"),
        captured_sky_fraction=covered_fraction, fill=fill, active_sky_fraction=fill*covered_fraction,
        shell_area=shell_area, area=active_area, mass=(active_area * density).to("kg"),
        ring_cos_colatitude_edges_rim_to_pole=edges.tolist(), ring_loading_g_m2_rim_to_pole=loading,
        areal_density=density, areal_density_range=density_range,
        element_count=count, segment_area=panel_area, segment_mass=(panel_area*density).to("kg"),
        segment_mass_range=[(panel_area*value).to("kg") for value in density_range],
        slot_gap=Q_(p["slot_pitch_m"]-p["side_m"], "m"),
        vane_area=panel_area*p["vane_area_fraction"], vane_max_tilt=Q_(p["vane_max_tilt_deg"], "degree"),
        trim_equivalent_area_plus_minus=panel_area*p["radial_force_trim_fraction"],
        thrust=thrust, full_fill_local_thrust=trade[str(rim)]["full_fill_local_thrust"],
        full_fill_uniform_thrust=trade[str(rim)]["full_fill_uniform_thrust"],
        alpha_rim=Q_(alpha_rim, "degree"), alpha_thrust=Q_(alpha_trace["local"]["thrust_N"], "N")),
    rim_trade=trade,
    rim_trade_status="ASSUMPTION: normalized Eq. 34 angular scaling. Full-fill thrusts and local gain refer to the earlier 0.559 AU trace.",
    earth_sunshade=dict(
        source=shade["source"], status="Equatorial bolometric balance. The shade attenuates the photospheric disk. Extended cap IR bypasses the shade. Area extrapolation, spectral and climate equivalence UNVERIFIED.",
        earth_gain_uniform=uniform["earth_photospheric_irradiance_over_bare"], earth_gain_local_design=earth_gain,
        blocking_fraction=block, penumbra_and_transmission_factor=penumbra,
        earth_cap_ir_over_bare=earth_ir, unshaded_bolometric_ratio=earth_gain+ir_total,
        net_flux_ratio=earth_gain*(1-block)+ir_total, max_residual_fraction=shade["max_residual_fraction"],
        allowed_blocking_fraction=[1-(1+shade["max_residual_fraction"]-ir_total)/earth_gain,
                                  1-(1-shade["max_residual_fraction"]-ir_total)/earth_gain],
        area=shade_area, mass=(shade_area*shade_density).to("kg"), areal_density=shade_density,
        flyer_area=flyer_area, flyer_mass=(flyer_area*shade_density).to("kg"),
        idealized_flyer_count=ceil((shade_area/flyer_area).to("").m),
        earth_distance=Q_(shade["reference_earth_distance_m"], "m"))))
