"""All-planet profile comparisons and conservative minor-body retention scales."""
import sys

from common import AU, GM, M, P, Q_, ROOT, read_output, save, source_json

p = P["planets"]
s = read_output("03_cases")["cases"][p["retention"]["primary_case"]]
profiles = source_json("sim/out/mission_profile.json")
alpha_trace = read_output("alpha_cap_trace")
alpha_thrust = Q_(alpha_trace["local"]["thrust_N"], "N")
alpha_accel = (alpha_thrust / M).to("m/s^2")


def push_brake(distance):
    return (2 * (distance/alpha_accel)**0.5).to("Myr")


# Evaluate the longer S schedule using the same published secular machinery.
# Read-only import from sim; run_all disables bytecode and uses /tmp for Matplotlib.
sys.path.insert(0, str(ROOT / "sim"))
import mission_profile as mission

alpha = {}
for name, distance in (
    ("benchmark", Q_(P["statite"]["alpha_benchmark_ly"], "light_year")),
    ("present_distance", Q_(P["statite"]["alpha_present_distance_pc"], "parsec")),
):
    time = push_brake(distance)
    duration = time.to("Myr").m
    axis = mission.ll.direction(p["alpha_cen_latitude_deg"])
    pulses = [mission.pulse(0, duration/2, axis), mission.pulse(duration/2, duration/2, -axis)]
    result = mission.record(pulses, alpha_accel.m, (duration,), poles=False, verify=True)
    alpha[name] = dict(distance=distance.to("light_year"), push_brake_time=time,
                       orbit_screen=result, passes=result["worst_fraction_bound"] <= profiles["margin_fraction"])

alpha_caps = {str(row["burn_Myr"]): Q_(row["profiles"]["straight_brake"][0]["a_max_m_s2"], "m/s^2")
              for row in profiles["alpha_caps"]}
saddle = (GM/s["acceleration"])**0.5
# For an initially circular perpendicular ring the thrust potential starts at zero.
# A frozen step keeps the initial energy below the saddle for r < r_s/4.
closed_lobe = saddle/4
earth_r = P["constants"]["earth_radius_AU"] * AU
oort_threshold = Q_(p["oort_reference_acceleration_m_s2"], "m/s^2")
save("04_planets", dict(
    primary_case=p["retention"]["primary_case"], polar_latitude=Q_(p["thrust_latitude_deg"], "degree"),
    polar_screen=s["polar_screen"], allowed_fraction_of_project_orbital_limits=profiles["margin_fraction"],
    mission_source="sim/out/mission_profile.json",
    alpha_cen=dict(
        acceleration=alpha_accel, thrust=alpha_thrust, rim=Q_(alpha_trace["rim_deg"], "degree"),
        trace_source="calcs/out/alpha_cap_trace.json",
        step_brake_caps_Myr=alpha_caps, below_every_tabulated_step_brake_cap=alpha_accel < min(alpha_caps.values()),
        tabulated_caps_cover_trip_duration=all(
            trip["push_brake_time"].m <= max(map(float, alpha_caps)) for trip in alpha.values()),
        reference_verified_fastest_step=profiles["alpha_cen"]["straight"][0], trips=alpha,
        status="Fixed displacement relative to the unforced Sun, with instantaneous thrust reversal. Rendezvous, target motion, Galactic dynamics and cap reorientation are UNVERIFIED."),
    retention=dict(
        source="research/novel/C_oort/RESULT.md", saddle=saddle.to("astronomical_unit"),
        initially_closed_lobe_radius=closed_lobe.to("astronomical_unit"),
        requirement=p["retention"]["required_population"],
        required_radius_inside_lobe=p["retention"]["required_outer_AU"]*AU < closed_lobe,
        samples=[dict(initial_radius_AU=r, initially_closed_lobe=r*AU < closed_lobe)
                 for r in p["retention"]["radii_AU"]],
        status="Isolated Sun with a continuous polar step; circular ecliptic test particles. Open lobe allows escape, with outcome depending on phase and dynamics.",
        outer_cloud_disposition=p["retention"]["outer_cloud_disposition"],
        oort_reference_threshold=oort_threshold, multiple_of_oort_reference=(s["acceleration"]/oort_threshold).to("").m,
        oort_effect="Expect enhanced comet injection and potential outer-cloud erosion. Quantitative flux and stripping for 1–100 Myr are UNVERIFIED.")))
