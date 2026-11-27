"""Shading, directional Earth eccentricity and test-particle retention screens."""
from math import asin, atan2, cos, exp, log1p, pi, sin, sqrt

from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from common import AU, C, GM, M, P, Q_, RS, read_output, save

capture = P["engine"]["realistic_capture"]
r = P["lifting_mirror"]["radius_AU"]*AU
earth_r = C["earth_radius_AU"]*AU
earth_g = (GM/earth_r**2).to("m/s^2")
cases = read_output("03_cases")["cases"]
p = P["planets"]
e0 = p["earth_initial_eccentricity"]
limit = p["earth_max_delta_e"]
stark = 1.5/(GM/earth_r)**0.5
g3 = Q_(p["earth_g3_arcsec_per_yr"], "arcsecond/yr").to("radian/s").m
directions = dict(configured=p["thrust_latitude_deg"], in_plane=p["in_plane_latitude_deg"],
                  alpha_cen=p["alpha_cen_latitude_deg"])


def excursion(phase, projection):
    if not projection:
        return e0 * (1-cos(min(phase, pi/2)))
    amplitude = sqrt(1-e0**2)*projection
    phase = min(phase, pi-atan2(amplitude, e0))
    return e0*(1-cos(phase)) + amplitude*sin(phase)


def screen(case, motion):
    duration = motion["burn_time"].to("s").m
    acceleration = case["acceleration"]
    phase = motion["stark_phase"]
    local_ratio = (acceleration/earth_g).to("").m / motion["remaining_solar_mass_fraction"]**3
    allowance = p["short_period_allowance_factor"]*(e0*local_ratio + local_ratio**2)
    step_response = 2*sin(min(g3*duration, pi)/2)/g3
    results = {}
    for direction, latitude in directions.items():
        projection = abs(cos(Q_(latitude, "degree").to("radian").m)) if abs(latitude) != 90 else 0
        undamped = excursion(phase, projection) + allowance
        precessing = ((stark*acceleration).to("1/s").m*projection*step_response + allowance
                      if projection else undamped)
        # Constant step at present solar mass. Limits use the secular terms.
        phase_limit = brentq(lambda angle: excursion(angle, projection)-limit, 0, pi) if (
            excursion(pi, projection) > limit) else None
        results[direction] = dict(
            latitude=Q_(latitude, "degree"), delta_e=undamped, passes=undamped < limit,
            g3_delta_e=precessing, g3_passes=precessing < limit,
            constant_acceleration_limit=(phase_limit/(stark*Q_(duration, "s"))).to("m/s^2")
            if phase_limit is not None else None,
            g3_constant_acceleration_limit=(limit/(stark*Q_(step_response, "s")*projection)).to("m/s^2")
            if projection else None)
    return results


def screen_cases(group):
    return {key: {time: screen(case, motion) for time, motion in case["trajectory_Myr"].items()}
            for key, case in group.items()}


def retention(case, thrust_fraction=1):
    settings = p["retention"]
    # Use the nominal saddle and its inverse Kepler frequency as units.
    # All orbital phases of a perpendicular circular ring are equivalent.
    acceleration = case["acceleration"]*thrust_fraction
    saddle = (GM/acceleration)**0.5
    time_unit = (saddle**3/GM)**0.5
    ramp = (Q_(settings["ramp_Myr"], "Myr")/time_unit).to("").m/thrust_fraction
    powered = (Q_(p["mission_burn_Myr"], "Myr")/time_unit).to("").m/thrust_fraction
    coast = (Q_(settings["coast_Myr"], "Myr")/time_unit).to("").m
    rate = (case["mass_loss"]*thrust_fraction*time_unit/M).to("").m
    share = case["solar_return_share"]
    engine = P["engine"]
    exponent = engine["luminosity_mass_exponent"]
    binding_exponent = 1-engine["radius_mass_exponent"]
    minimum_mass = 1-min(engine["fuel_cap_solar_mass"], engine["helium_inventory_fraction"])

    # Cylindrical coordinates eliminate the ignorable azimuth. Its
    # conserved angular momentum still sets the tangential speed.
    def rhs(power, angular_momentum_squared):
        def derivative(t, state):
            radius, z, radial_speed, vz, mass = state
            gravity = -mass/(radius*radius+z*z)**1.5
            flow = power(t)*mass**exponent/((1-share)*mass**binding_exponent+share)
            return (radial_speed, vz, angular_momentum_squared/radius**3+gravity*radius,
                    gravity*z-flow/mass, -rate*flow)
        return derivative

    def cutoff(t, state):
        return state[4]-minimum_mass

    cutoff.terminal = True
    cutoff.direction = -1
    samples = []
    for radius in settings["radii_AU"]:
        initial = (radius*AU/saddle).to("").m
        state = (initial, 0, 0, 0, 1)
        angular_momentum_squared = initial
        start = 0
        for stop, power in ((ramp, lambda t: t/ramp), (powered, lambda t: 1)):
            if stop > start and state[4] > minimum_mass + 1e-12:
                solution = solve_ivp(rhs(power, angular_momentum_squared), (start, stop), state, method="DOP853",
                                     events=cutoff, rtol=2e-10, atol=2e-12)
                assert solution.success, solution.message
                state, start = solution.y[:, -1], solution.t[-1]
        shutdown = start
        solution = solve_ivp(rhs(lambda t: 0, angular_momentum_squared), (start, start+coast), state, method="DOP853",
                             rtol=2e-10, atol=2e-12)
        assert solution.success, solution.message
        radius_cyl, z, radial_speed, vz, mass = map(float, solution.y[:, -1])
        distance = sqrt(radius_cyl**2+z*z)
        speed = sqrt(radial_speed**2+vz*vz+angular_momentum_squared/radius_cyl**2)
        samples.append(dict(initial_radius_AU=radius, bound=speed**2/2 < mass/distance,
                            shutdown=(shutdown*time_unit).to("Myr"),
                            final_distance=(distance*saddle).to("astronomical_unit"),
                            final_speed=(speed*saddle/time_unit).to("km/s"),
                            final_escape_speed=(sqrt(2*mass/distance)*saddle/time_unit).to("km/s"),
                            remaining_mass_fraction=mass))
    # The zero-velocity lobe opens where the initial circular energy
    # -GM/(2r) equals the frozen-acceleration saddle energy -2GM/r_s.
    lost = next((i for i, sample in enumerate(samples) if not sample["bound"]), len(samples))
    return dict(nominal_initial_acceleration=acceleration, saddle=saddle.to("astronomical_unit"),
                initial_closed_lobe_radius=(saddle/4).to("astronomical_unit"),
                last_contiguous_bound_sample_AU=samples[lost-1]["initial_radius_AU"] if lost else None,
                first_lost_sample_AU=samples[lost]["initial_radius_AU"] if lost < len(samples) else None,
                ramp=(ramp*time_unit).to("Myr"), commanded_burn=(powered*time_unit).to("Myr"),
                coast=(coast*time_unit).to("Myr"), samples=samples)


retention_params = p["retention"]
retention_cases = {name: retention(cases[name]) for name in ("R", "R0", "S", "C")}
gentle = retention(cases[retention_params["primary_case"]], retention_params["gentle_thrust_fraction"])


baseline = screen_cases(cases)
mission = str(p["mission_burn_Myr"])
tau = -log1p(-capture)
save("04_planets", dict(
    retention=dict(requirement=retention_params["required_population"],
                   outer_cloud_disposition=retention_params["outer_cloud_disposition"],
                   cases=retention_cases, gentler_primary=gentle),
    earth_max_delta_e=limit, mission_burn=Q_(p["mission_burn_Myr"], "Myr"),
    eccentricity_baseline=baseline,
    eccentricity_ideal_lift=screen_cases(read_output("03_cases")["ideal_lift_cases"]),
    mission_pass={key: rows[mission]["configured"]["passes"] for key, rows in baseline.items()},
    primary_direction_constraint_flagged=any(not baseline["R"][mission][direction]["passes"]
                                             for direction in ("in_plane", "alpha_cen")),
    opaque_equatorial_band_half_width=Q_(asin(capture), "radian").to("degree"),
    solar_disk_ray_spread_at_band=Q_(asin((RS*(1-r/earth_r)/r).to("").m), "radian").to("degree"),
    coplanar_earth_direct_blocked_opaque_band=1.0,
    isotropic_random_mean_direct_blocked=capture,
    isotropic_random_blocked_same_aperture=1-exp(-capture),
    isotropic_aperture_over_sphere_for_target=tau,
    earth_solar_gravity=earth_g,
    acceleration_over_earth_solar_gravity={k: (v["acceleration"]/earth_g).to("").m for k,v in cases.items()}))
