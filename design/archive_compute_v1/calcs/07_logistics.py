"""Deterministic patched conics and first-order low-thrust logistics estimates."""
from pathlib import Path
from math import ceil, cos, pi, sin
import os
from tempfile import TemporaryDirectory

import astropy.units as au
from astropy.constants import GM_earth
from astropy.coordinates import get_body_barycentric_posvel
from astropy.time import Time
import numpy as np
from lamberthub import izzo2015
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

from common import ureg, Q_, P, phase_radius, read_output, save


NAME = "07_logistics"
LAUNCHER = P["launcher"]
C, B = P["constants"], P["baseline"]
AU = Q_(C["AU_m"], "m")
MU = Q_(C["GM_sun_m3_s2"], "m^3/s^2")
MU_M = Q_(C["GM_mercury_m3_s2"], "m^3/s^2")
MU_E = Q_(GM_earth.value, "m^3/s^2")
R_M = Q_(C["R_mercury_m"], "m")
R_E = Q_(6378.137, "km")  # WGS 84 equatorial radius
A_M = C["a_mercury_AU"] * AU
TARGET = B["orbit_radius_AU"] * AU
V = ureg.km / ureg.s
G0 = Q_(1, "standard_gravity")
SEED = Q_(B["seed_mass_kg"], "kg")
CARGO_TO_LEO = Q_(LAUNCHER["earth_payload_to_LEO_t"], "t")  # floor of SpaceX's advertised 100+ t
STARSHIP_TANK = Q_(LAUNCHER["injection_tank_t"], "t")
STARSHIP_DRY = Q_(LAUNCHER["injection_dry_t"], "t")
STARSHIP_ISP = Q_(LAUNCHER["injection_isp_s"], "s")
BURN_MARGIN = Q_(LAUNCHER["burn_margin_km_s"], V)
TANKER_NET = Q_(LAUNCHER["tanker_net_t"], "t")  # assumed after transfer losses and tanker reserves
LEO = R_E + Q_(LAUNCHER["leo_altitude_km"], "km")
PARK = R_M + Q_(LAUNCHER["mercury_parking_altitude_km"], "km")


def circular(radius):
    return (MU / radius)**0.5


def period(radius):
    return (2*pi * radius / circular(radius)).to("day")


def hohmann(r1, r2):
    axis = (r1+r2)/2
    burns = [(circular(r) * ((2-r/axis)**0.5-1)).to(V) for r in (r1, r2)]
    return *burns, period(axis)/2


def planetary_budget(departure_vinf, arrival_vinf):
    injection = (departure_vinf**2 + 2*MU_E/LEO)**0.5 - (MU_E/LEO)**0.5
    capture = (arrival_vinf**2 + 2*MU_M/PARK)**0.5 - (MU_M/PARK)**0.5
    descent_axis = (PARK+R_M)/2
    deorbit = (MU_M/PARK)**0.5 - (MU_M*(2/PARK-1/descent_axis))**0.5
    braking = (MU_M*(2/R_M-1/descent_axis))**0.5
    return {
        "earth_C3": departure_vinf**2, "mercury_vinf": arrival_vinf,
        "LEO_injection": injection.to(V), "mercury_capture": capture.to(V),
        "mercury_deorbit": deorbit.to(V), "mercury_touchdown_braking": braking.to(V),
        "capture_plus_landing": (capture+deorbit+braking).to(V),
        "LEO_to_surface_ideal_dv": (injection+capture+deorbit+braking).to(V),
    }


def states(body, time):
    position, velocity = get_body_barycentric_posvel(body, time, ephemeris="builtin")
    sun_position, sun_velocity = get_body_barycentric_posvel("sun", time, ephemeris="builtin")
    return ((position-sun_position).xyz.to_value(au.km).T,
            (velocity-sun_velocity).xyz.to_value(au.km/au.s).T)


def porkchop(synodic):
    start = Time("2028-01-01", scale="tdb")  # illustrative epoch
    departures = np.arange(0, 2*ceil(synodic.m_as("day")/2)+1, 2)
    flight_days = np.arange(60, 201, 4)
    r_e, v_e = states("earth", start+departures*au.day)
    arrival_days = departures[:, None]+flight_days
    r_m, v_m = states("mercury", start+arrival_days.ravel()*au.day)
    r_m = r_m.reshape(*arrival_days.shape, 3)
    v_m = v_m.reshape(*arrival_days.shape, 3)
    time_seconds = Q_(flight_days, "day").m_as("s")
    mu = MU.m_as("km^3/s^2")
    c3 = np.full(arrival_days.shape, np.nan)
    vinf = c3.copy()
    departure_velocity = np.empty_like(r_m)
    # Rotate ICRS coordinates into the mean J2000 ecliptic so prograde refers to its pole.
    tilt = Q_(23.4392911, "degree").m_as("radian")
    rotation = np.array([[1, 0, 0], [0, cos(tilt), sin(tilt)], [0, -sin(tilt), cos(tilt)]])
    for i in range(len(departures)):
        for j, seconds in enumerate(time_seconds):
            try:
                v1, v2 = izzo2015(mu, rotation@r_e[i], rotation@r_m[i, j], seconds,
                                  M=0, prograde=True)
            except (ValueError, RuntimeError):
                continue
            departure_velocity[i, j] = rotation.T@v1
            c3[i, j] = np.linalg.norm(v1-rotation@v_e[i])**2
            vinf[i, j] = np.linalg.norm(v2-rotation@v_m[i, j])
    budgets = planetary_budget(Q_(np.sqrt(c3), V), Q_(vinf, V))
    total = budgets["LEO_to_surface_ideal_dv"].m_as(V)
    best = np.unravel_index(np.nanargmin(total), total.shape)
    i, j = best

    def dynamics(_, state):
        position = state[:3]
        return np.r_[state[3:], -mu*position/np.linalg.norm(position)**3]

    end = solve_ivp(dynamics, (0, time_seconds[j]), np.r_[r_e[i], departure_velocity[best]],
                    method="DOP853", rtol=1e-11, atol=1e-10).y[:3, -1]
    endpoint_error = Q_(np.linalg.norm(end-r_m[best]), "km")
    if endpoint_error > Q_(1, "km"):
        raise RuntimeError(f"Lambert endpoint residual {endpoint_error}")

    out = Path(__file__).resolve().parent / "out"
    out.mkdir(exist_ok=True)
    draw_porkchop(out, start, departures, flight_days, c3, vinf, best)

    def point(index):
        row, col = index
        return {
            "departure_TDB": (start+departures[row]*au.day).isot,
            "arrival_TDB": (start+arrival_days[index]*au.day).isot,
            "flight_time": Q_(flight_days[col], "day"),
            **{key: value[index] if np.ndim(value.magnitude) else value
               for key, value in budgets.items()},
        }

    return {
        "synodic_period": synodic, "grid_span": Q_(departures[-1], "day"),
        "grid_departure_step": Q_(2, "day"), "grid_flight_time_step": Q_(4, "day"),
        "grid_flight_time_min": Q_(flight_days[0], "day"),
        "grid_flight_time_max": Q_(flight_days[-1], "day"),
        "grid_solved": Q_(np.isfinite(c3).sum(), ""), "grid_attempted": Q_(c3.size, ""),
        "minimum_total_dv": point(best), "minimum_C3": point(np.unravel_index(np.nanargmin(c3), c3.shape)),
        "minimum_arrival_vinf": point(np.unravel_index(np.nanargmin(vinf), vinf.shape)),
        "minimum_total_dv_endpoint_residual": endpoint_error.to("m"),
    }


def draw_porkchop(out, start, departures, flight_days, c3, vinf, best):
    with TemporaryDirectory(prefix=".07_mpl_", dir=out) as config:
        old_config = os.environ.get("MPLCONFIGDIR")
        os.environ["MPLCONFIGDIR"] = config
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.dates as mdates
            import matplotlib.pyplot as plt

            i, j = best
            x = mdates.date2num((start+departures*au.day).datetime)
            fig, ax = plt.subplots(figsize=(10, 5), layout="constrained")
            color = ax.contourf(x, flight_days, c3.T, levels=[0, 40, 60, 90, 130, 200, 350, 600],
                               extend="max", cmap="viridis")
            lines = ax.contour(x, flight_days, vinf.T, levels=[6, 8, 10, 15, 20, 30, 45],
                               colors="white", linewidths=0.8)
            ax.clabel(lines, fmt="%g", fontsize=8)
            ax.plot(x[i], flight_days[j], "r*", ms=12, label="Minimum LEO-to-surface Δv")
            ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))
            ax.set(xlabel="Earth departure date (TDB)", ylabel="Flight time (days)",
                   title="Earth → Mercury | Earth C3 fill and Mercury arrival v∞ contours (km/s)")
            ax.legend(loc="upper right")
            fig.colorbar(color, ax=ax, label="Earth departure C3 (km²/s²)")
            fig.savefig(out/"07_porkchop.png", dpi=180)
            plt.close(fig)
        finally:
            if old_config is None:
                os.environ.pop("MPLCONFIGDIR")
            else:
                os.environ["MPLCONFIGDIR"] = old_config


def propellant_multiplier(dv, isp):
    return np.expm1((dv/(G0*isp)).m_as(""))


def starship(budget):
    multiplier = propellant_multiplier(budget["LEO_to_surface_ideal_dv"]+BURN_MARGIN, STARSHIP_ISP)
    maximum_cargo = min(CARGO_TO_LEO, STARSHIP_TANK/multiplier-STARSHIP_DRY)
    fleet = {
        "LEO_payload_design_floor": CARGO_TO_LEO, "tank_design_capacity": STARSHIP_TANK,
        "assumed_dry_mass": STARSHIP_DRY, "assumed_isp": STARSHIP_ISP,
        "assumed_dv_margin": BURN_MARGIN, "assumed_net_propellant_per_tanker": TANKER_NET,
        "seed_mass": SEED.to("t"),
        "single_ship_full_seed_propellant_required": ((STARSHIP_DRY+SEED)*multiplier).to("t"),
        "modeled_maximum_cargo_per_ship": max(Q_(0, "t"), maximum_cargo),
        "feasible": bool(maximum_cargo > Q_(0, "t")),
        "cargo_ships": None, "tanker_flights": None, "total_earth_launches": None,
    }
    if maximum_cargo > Q_(0, "t"):
        ships = ceil((SEED/maximum_cargo).m_as(""))
        propellant = ((STARSHIP_DRY+SEED/ships)*multiplier).to("t")
        tankers_per_ship = ceil((propellant/TANKER_NET).m_as(""))
        fleet.update({"cargo_ships": Q_(ships, ""), "propellant_per_cargo_ship": propellant,
                      "tankers_per_cargo_ship": Q_(tankers_per_ship, ""),
                      "tanker_flights": Q_(tankers_per_ship*ships, ""),
                      "total_earth_launches": Q_(ships*(1+tankers_per_ship), "")})
    return fleet


def sep():
    # Prograde circular endpoints in one plane. Chemical legs bracket the SEP leg.
    isp = Q_(LAUNCHER["sep_isp_s"], "s")  # Dawn heritage
    efficiency = Q_(LAUNCHER["sep_efficiency"], "")
    tug_dry = Q_(LAUNCHER["sep_tug_dry_t"], "t")  # includes array, thrusters and empty propellant tanks
    power = Q_(LAUNCHER["sep_power_kW"], "kW")  # rated at Earth, capped through the spiral
    exhaust = isp*G0
    dv = (circular(A_M)-circular(AU)).to(V)
    planetary = planetary_budget(Q_(0, V), Q_(0, V))
    lander_dry = Q_(LAUNCHER["lander_dry_t"], "t")
    lander_isp = Q_(LAUNCHER["lander_isp_s"], "s")
    landing_multiplier = propellant_multiplier(planetary["capture_plus_landing"]+BURN_MARGIN, lander_isp)
    sep_multiplier = propellant_multiplier(dv, isp)
    injection_multiplier = propellant_multiplier(planetary["LEO_injection"]+BURN_MARGIN, STARSHIP_ISP)
    max_stack = STARSHIP_TANK/injection_multiplier-STARSHIP_DRY
    fixed_stack = (tug_dry+lander_dry*(1+landing_multiplier))*(1+sep_multiplier)
    max_seed_per_stack = (max_stack-fixed_stack)/((1+landing_multiplier)*(1+sep_multiplier))
    if max_seed_per_stack <= Q_(0, "kg"):
        raise ValueError("Empty SEP stack exceeds the assumed injection capacity")
    stacks = ceil((SEED/max_seed_per_stack).m_as(""))
    seed_per_stack = SEED/stacks
    landing_prop = (seed_per_stack+lander_dry)*landing_multiplier
    final_mass = seed_per_stack+lander_dry+landing_prop+tug_dry
    sep_prop = (final_mass*sep_multiplier).to("t")
    thrust = (2*efficiency*power/exhaust).to("N")
    heliocentric_time = (sep_prop*exhaust/thrust).to("day")
    start_mass = (final_mass+sep_prop).to("t")
    injection_prop = ((STARSHIP_DRY+start_mass)*injection_multiplier).to("t")
    # Each injection Starship carries one cargo load. Assemble the remaining stack in LEO.
    cargo_flights = ceil((start_mass/CARGO_TO_LEO).m_as(""))*stacks
    tankers = ceil((injection_prop/TANKER_NET).m_as(""))*stacks
    return {"isp": isp, "power_electric_per_tug": power, "efficiency": efficiency,
            "assumed_tug_dry_mass": tug_dry, "heliocentric_dv": dv,
            "thrust_per_tug": thrust, "propellant_per_tug": sep_prop,
            "heliocentric_start_mass_per_stack": start_mass,
            "continuous_thrust_time": heliocentric_time, "continuous_thrust_years": heliocentric_time.to("yr"),
            "lander_dry_mass": lander_dry, "lander_isp": lander_isp,
            "landing_propellant_per_lander": landing_prop.to("t"), "injection_propellant_per_ship": injection_prop,
            "independent_stacks": Q_(stacks, ""), "seed_per_lander": seed_per_stack.to("t"),
            "maximum_seed_per_lander": max_seed_per_stack.to("t"),
            "cargo_flights": Q_(cargo_flights, ""), "tanker_flights": Q_(tankers, ""),
            "total_earth_launches": Q_(cargo_flights+tankers, ""),
            "ideal_planetary_legs_at_zero_vinf": planetary}


def launcher_and_transfers():
    eta = Q_(LAUNCHER["electrical_efficiency"], "")
    shot_mass = Q_(LAUNCHER["shot_mass_kg"], "kg")
    pilot = read_output("05_mercury_materials")["reference_pilot"]
    mass = pilot["collector_mass"]
    area = pilot["area"]
    duration = Q_(LAUNCHER["capture_and_deployment_years"], "yr")
    rate = (mass / (duration * LAUNCHER["net_payload_fraction"])).to("kg/s")
    escape = (2*MU_M/R_M)**0.5

    def launch(vinf):
        muzzle = (escape**2+vinf**2)**0.5
        mechanical = (muzzle**2/2).to("MJ/kg")
        electrical = mechanical/eta
        return {"muzzle_speed": muzzle.to(V), "mercury_escape_vinf": abs(vinf).to(V),
                "mechanical_energy_per_kg": mechanical, "electrical_energy_per_kg": electrical,
                "mean_electrical_power": (electrical*rate).to("MW"),
                "electrical_energy_per_shot": (electrical*shot_mass).to("MJ"),
                "mean_power_during_shot": {
                    str(g): (electrical*shot_mass*g*G0/muzzle).to("MW") for g in LAUNCHER["acceleration_g"]},
                "track": {str(g): {"length": (muzzle**2/(2*g*G0)).to("km"),
                                   "acceleration_time": (muzzle/(g*G0)).to("s")}
                          for g in LAUNCHER["acceleration_g"]}}

    def transfer(radius):
        departure, endpoint, tof = hohmann(A_M, radius)
        return {**launch(departure), "signed_heliocentric_departure_tangential_dv": departure,
                "collector_circularization_dv": abs(endpoint),
                "transfer_time": tof if radius != A_M else Q_(0, "day")}

    # At each Mercury apsis, use its actual elliptical speed as the heliocentric departure state.
    eccentricity = C["mercury_eccentricity"]
    def apsidal_cases(target):
        apsides = {}
        for label, sign in (("perihelion", -1), ("aphelion", 1)):
            r = A_M*(1+sign*eccentricity)
            departure, endpoint, tof = hohmann(r, target)
            mercury_v = (MU*(2/r-1/A_M))**0.5
            apsides[label] = {**launch(circular(r)+departure-mercury_v),
                             "mercury_radius": (r/AU).to(""),
                             "collector_circularization_dv": abs(endpoint), "transfer_time": tof}
        return apsides

    inclination = Q_(7, "degree")  # approximate Mercury-to-ecliptic plane change
    return {"pilot_collector_area": area.to("km^2"), "pilot_collector_mass": mass,
            "pilot_delivery_duration": duration, "pilot_gross_average_mass_flow": rate,
            "net_payload_fraction": LAUNCHER["net_payload_fraction"],
            "shot_mass_gross": shot_mass,
            "average_shot_interval": (shot_mass/rate).to("min"), "launcher_efficiency": eta,
            "bare_escape": launch(Q_(0, V)), "coorbital_matching_A_M": transfer(A_M),
            "baseline_circular": transfer(TARGET), "one_AU_circular": transfer(AU),
            "eccentric_mercury_coplanar_apsidal_examples": {
                phase: apsidal_cases(phase_radius(phase)) for phase in ("phase2", "phase3")
            },
            "assumed_mercury_eccentricity": Q_(eccentricity, ""),
            "target_plane_changes": {str(angle): (2*circular(TARGET)*sin(
                Q_(angle, "degree").m_as("radian")/2)).to(V)
                for angle in (1, inclination.m_as("degree"), 30)}}


def sail():
    density = Q_(B["collector_areal_density_kg_m2"], "kg/m^2")
    flux = Q_(C["L_sun_W"], "W")/(4*pi*AU**2)
    accel = (2*flux/(Q_(C["c_m_s"], "m/s")*density)).to("m/s^2")
    # Max transverse thrust for specular reflection: cos²(alpha) sin(alpha).
    transverse = 2/(3*3**0.5)
    speed = circular(AU)
    rate_at_au = (2*transverse*accel/speed).to("1/day")
    origin = (A_M/AU).m_as("")
    target = (TARGET/AU).m_as("")

    def spiral(r1, r2):
        return (2*abs(r2**1.5-r1**1.5)/(3*rate_at_au)).to("day")

    # Outside drift orbit falls behind the target. Include secular phase during both spiral legs.
    drift = target*1.01
    target_motion = 2*pi/period(TARGET)
    leg_lag = 2*quad(lambda r: (target_motion*(1-(target/r)**1.5)
                               *r**0.5/rate_at_au).m_as(""), target, drift)[0]
    lag_goal = Q_(30, "degree").m_as("radian")
    if leg_lag > lag_goal:
        drift = brentq(lambda r: 2*quad(
            lambda x: (target_motion*(1-(target/x)**1.5)*x**0.5/rate_at_au).m_as(""),
            target, r)[0]-lag_goal, target, drift)
        leg_lag = lag_goal
    drift_time = ((lag_goal-leg_lag)/(target_motion*(1-(target/drift)**1.5))).to("day")
    # Gauss plane-change rate at fixed circular radius with normal-thrust sign switched each half orbit.
    plane_rate = (2/pi)*transverse*accel/target**2/circular(TARGET)
    return {"characteristic_accel_at_1_AU": accel.to("mm/s^2"),
            "characteristic_accel_at_target": (accel/target**2).to("mm/s^2"),
            "lightness_number": (accel/(MU/AU**2)).to(""),
            "max_transverse_fraction": Q_(transverse, ""),
            "spiral_Mercury_mean_to_target": spiral(origin, target),
            "spiral_target_to_1_AU": spiral(target, 1),
            "rephase_lag_goal": Q_(30, "degree"), "drift_radius_offset": Q_(drift/target-1, ""),
            "phase_while_spiraling": Q_(leg_lag, "radian").to("degree"),
            "rephase_coast": drift_time, "rephase_total": 2*spiral(target, drift)+drift_time,
            "plane_raise_angle": Q_(7, "degree"),
            "plane_raise_time": (Q_(7, "degree").m_as("radian")/plane_rate).to("day")}


def main():
    dv_e, dv_m, tof = hohmann(AU, A_M)
    reference = {**planetary_budget(abs(dv_e), abs(dv_m)), "flight_time": tof}
    synodic = 1/(1/period(A_M)-1/period(AU))
    window = porkchop(synodic)
    best = window["minimum_total_dv"]
    save(NAME, {"parking_orbit_altitudes": {"earth": Q_(LAUNCHER["leo_altitude_km"], "km"), "mercury": Q_(LAUNCHER["mercury_parking_altitude_km"], "km")},
                "hohmann": reference, "lambert": window,
                "starship_lambert": starship(best), "starship_hohmann": starship(reference),
                "solar_electric": sep(), "launcher_and_transfers": launcher_and_transfers(),
                "sail": sail()})


if __name__ == "__main__":
    main()
