"""Independent audit of the stellar-engine design snapshots."""
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np
import pint
from scipy.integrate import quad
import yaml
import review1127

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
Q = pint.UnitRegistry().Quantity
REL = 2e-7
STATUSES = ("PASS", "FAIL", "WARN", "KNOWN_LIMIT")


def yaml_file(path):
    return yaml.safe_load(path.read_text())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def at(mapping, path):
    for key in path.split("."):
        mapping = mapping[key]
    return mapping


def parse(value):
    require(set(value) == {"value", "unit"}, f"Malformed quantity {value!r}")
    require(type(value["value"]) in (int, float) and math.isfinite(value["value"]),
            f"Nonfinite or nonnumeric quantity {value!r}")
    require(isinstance(value["unit"], str) and value["unit"].strip(), f"Missing unit in {value!r}")
    return Q(value["value"], value["unit"])


def compare(actual, expected, rel=REL):
    if isinstance(expected, pint.Quantity):
        if isinstance(actual, dict):
            actual = parse(actual)
        require(isinstance(actual, pint.Quantity) or expected.dimensionless,
                f"Missing units for {actual!r}, expected {expected.units}")
        if isinstance(actual, pint.Quantity):
            actual = actual.m_as(expected.units)
        expected = expected.magnitude
    elif isinstance(actual, dict):
        actual = parse(actual).m_as("")
    require(type(actual) in (int, float) and math.isclose(actual, expected, rel_tol=rel),
            f"actual {actual!r}, expected {expected!r}, relative tolerance {rel:g}")


def bound(actual, maximum, message):
    require(actual <= maximum * (1 + REL), f"{message}. Actual {actual:~.6g}, maximum {maximum:~.6g}")


class Suite:
    def __init__(self):
        self.results = []
        self.keys = yaml_file(HERE / "keys.yaml")
        self.params = yaml_file(ROOT / "params.yaml")
        self.data = {}
        for alias, path in self.keys["files"].items():
            self.check(f"Input / {path}", self.load, alias, path)
        self.p = self.params
        c = self.p["constants"]
        self.L = Q(c["L_sun_W"], "W")
        self.GM = Q(c["GM_sun_m3_s2"], "m^3/s^2")
        self.M = self.GM / Q(c["G_m3_kg_s2"], "m^3/kg/s^2")
        self.R = Q(c["R_sun_m"], "m")
        self.au = Q(c["AU_m"], "m")
        self.c = Q(c["c_m_s"], "m/s")
        self.sb = Q(c["sigma_SB"], "W/m^2/K^4")

    def check(self, name, action, *args):
        try:
            value = action(*args)
            status, message = value if isinstance(value, tuple) else ("PASS", value or "Independent results agree.")
        except Exception as exc:
            status, message = "FAIL", f"{type(exc).__name__}: {exc}"
        self.results.append(dict(check=name, status=status, message=message))

    def load(self, alias, path):
        self.data[alias] = self.read(path)
        return "Loaded snapshot."

    @staticmethod
    def read(path):
        source = ROOT / path
        require(source.is_file(), f"missing {path}")
        return json.loads(source.read_text())

    @property
    def s(self):
        return self.data["mirrors"]["statite"]

    @property
    def shade(self):
        return self.data["mirrors"]["earth_sunshade"]

    @property
    def mission(self):
        return self.data["mission"]

    @staticmethod
    def fields(row, **expected):
        for key, value in expected.items():
            try:
                compare(row[key], value)
            except (KeyError, ValueError, pint.PintError) as exc:
                raise ValueError(f"{key}: {exc}") from exc

    def statite(self):
        p, row = self.p["statite"], self.s
        trace = self.data["statite"]
        theta = math.radians(p["max_rim_deg"])
        hole = math.radians(p["axial_hole_half_angle_deg"])
        require(0 <= hole < theta, "Baseline axial hole outside the cap.")
        sky = (math.cos(hole) - math.cos(theta))/2
        radius = p["radius_AU"] * self.au
        sun_angle = math.asin((self.R/radius).m_as(""))
        clearance = Q(math.pi/2 - theta - sun_angle, "rad") - Q(p["max_planet_inclination_deg"], "degree")
        require(clearance.m > 0, "Polar cap blocks planetary sightlines.")
        fill = (p["side_m"]/p["slot_pitch_m"])**2
        shell = 4*math.pi*radius**2*sky
        area = shell*fill
        segment = Q(p["side_m"], "m")**2
        edges = row["ring_cos_colatitude_edges_rim_to_pole"]
        loading = row["ring_loading_g_m2_rim_to_pole"]
        compare(edges[0], math.cos(theta))
        compare(edges[-1], math.cos(hole))
        weights = [b-a for a, b in zip(edges, edges[1:])]
        require(all(w > 0 for w in weights) and min(loading) > 0, "Invalid ring areas or loading.")
        density = Q(sum(w*d for w, d in zip(weights, loading, strict=True))/sum(weights), "g/m^2")
        self.fields(row, axial_hole_half_angle_deg=math.degrees(hole), radius=radius, rim=Q(theta, "rad"),
                    polar_clearance=clearance, captured_sky_fraction=sky, fill=fill, active_sky_fraction=sky*fill,
                    shell_area=shell, area=area, segment_area=segment, areal_density=density, mass=area*density,
                    segment_mass=segment*density, element_count=math.ceil((area/segment).m_as("")))
        for actual, value in zip(row["areal_density_range"], (min(loading), max(loading)), strict=True):
            compare(actual, Q(value, "g/m^2"))
        thrust = parse(row["thrust"])
        temperature = parse(row["peak_temperature"])
        bound(temperature, Q(p["temperature_limit_K"], "K"), "Peak slotted panel temperature")
        compare(self.data["cases"]["cases"]["S"]["acceleration"], thrust/self.M)
        return (f"{thrust:~.5g} at {p['radius_AU']} AU, peak {temperature:~.5g}, area-weighted film "
                f"{density:~.5g} over {trace['cap_ring_bins']} rings.")

    def hover_loading(self):
        row = self.s
        lo, hi = [parse(q).m_as("g/m^2") for q in row["areal_density_range"]]
        for density, mass in zip((lo, hi), row["segment_mass_range"], strict=True):
            compare(mass, Q(density, "g/m^2")*parse(row["segment_area"]))
        return "WARN", (f"Graded film provides static radial balance at {lo:.3f}–{hi:.3f} g/m². "
                        "Dynamic trim and flight control remain unverified.")

    def independent_cap_ir(self):
        """Midpoint surface quadrature in Cartesian geometry, from absorbed optical flux."""
        cfg, k = self.p["statite"], self.p["constants"]
        fill = (cfg["side_m"]/cfg["slot_pitch_m"])**2
        lo, hi = [math.cos(math.radians(cfg[key])) for key in ("max_rim_deg", "axial_hole_half_angle_deg")]
        r = cfg["radius_AU"]/k["earth_radius_AU"]  # Earth at (1, 0, 0)
        sky = fill*(hi-lo)/2
        # Use flux units of the bare Sun at Earth and solve the inner reflection sum.
        incident = np.array(self.data["statite"]["local"]["ring_illumination_over_bare"])/r**2
        absorbed = cfg["absorptance"]*incident
        emissivity = cfg["total_emissivity"]/2
        inner_mean = absorbed.mean()/(2-(2-emissivity)*sky)
        outer = (absorbed+emissivity*sky*inner_mean)/2
        inner = outer+(1-emissivity)*sky*inner_mean
        phi = 2*np.pi*(np.arange(2048)+.5)/2048
        azimuth = np.cos(phi)
        results = np.zeros(2)
        for j in range(len(incident)):
            mu = lo+(hi-lo)*(j+(np.arange(16)+.5)/16)/len(incident)
            nx = np.sqrt(1-mu[:, None]**2)*azimuth
            distance = np.sqrt(1+r*r-2*r*nx)
            cosine = (nx-r)/distance
            # Follow the outgoing chord for -2 R (normal · ray) to the exit.
            exit_z = r*mu[:, None]+(-2*r*cosine)*(-r*mu[:, None]/distance)
            clear = 1-fill*((exit_z >= r*lo) & (exit_z <= r*hi))
            results[0] += inner[j]*np.mean(np.maximum(-cosine, 0)*clear/distance**2)
            results[1] += outer[j]*np.mean(np.maximum(cosine, 0)/distance**2)
        return dict(zip(("inner", "outer"), map(float, results*2*r*r*(hi-lo)*fill/len(incident))))

    def shade_sizing(self):
        p = self.p["sunshade"]
        trace = self.data["statite"]
        uniform = trace["uniform"]["earth_photospheric_irradiance_over_bare"]
        gain = trace["local"]["earth_photospheric_irradiance_over_bare"]
        independent_ir = self.independent_cap_ir()
        for face, value in independent_ir.items():
            compare(self.shade["earth_cap_ir_over_bare"][face], value, rel=2e-4)
        ir = sum(independent_ir.values())
        block = self.shade["blocking_fraction"]
        compare(block, 1-(1-ir)/gain, rel=5e-5)
        photo_area = math.pi*Q(p["earth_mean_radius_m"], "m")**2
        area_factor = (Q(p["reference_area_m2"], "m^2")/photo_area).m_as("")/p["reference_blocking_fraction"]
        area = photo_area*area_factor*block
        density = Q(p["areal_density_g_m2"], "g/m^2")
        flyer = math.pi*Q(p["flyer_optical_diameter_m"], "m")**2/4
        residual = p["max_residual_fraction"]
        actual_block = parse(self.shade["area"]).m_as("m^2")/p["reference_area_m2"]*p["reference_blocking_fraction"]
        net = gain*(1-actual_block)+ir
        compare(self.shade["net_flux_ratio"], net, rel=1e-5)
        compare(self.shade["unshaded_bolometric_ratio"], gain+ir, rel=1e-5)
        self.fields(self.shade, earth_gain_uniform=uniform, earth_gain_local_design=gain,
                    blocking_fraction=block, penumbra_and_transmission_factor=area_factor,
                    area=area, mass=area*density, flyer_area=flyer, flyer_mass=flyer*density,
                    earth_distance=Q(p["reference_earth_distance_m"], "m"),
                    idealized_flyer_count=math.ceil((area/flyer).m_as("")))
        require(abs(net-1) <= residual, "Shade residual exceeds the configured limit.")
        for actual, expected in zip(self.shade["allowed_blocking_fraction"],
                                    (1-(1+residual-ir)/gain, 1-(1-residual-ir)/gain), strict=True):
            compare(actual, expected, rel=5e-5)
        return "WARN", (f"Independently integrated IR {ir:.6f} bare Suns. Design gain {gain:.4g} requires {block:.3%} blocking, {area:~.4g} and "
                        f"{(area*density).to('kg'):~.4g}. Integrated net {net:.8f} at the saved shade area, within ±{residual:.2%}. "
                        "Area extrapolation, spectral and climate equivalence remain UNVERIFIED.")

    def rf_bounds(self):
        row = self.data["engine"]
        power = parse(row["design_target_RF_power"])
        escape = (2*self.GM/self.R)**0.5
        force = power/escape
        self.fields(row["energy_limited"], optimum_terminal_speed=escape, thrust=force,
                    acceleration=force/self.M, north_acceleration_for_northbound_escape=-force/self.M,
                    fraction_of_S=(force/parse(self.s["thrust"])).m_as(""))
        return f"At the saved {row['relay_revision']} RF power, the ideal ceiling is {force.to('N'):~.4g}."

    def rf_geometry(self):
        row = self.data["engine"]
        trial = self.read(self.p["rf_lift"]["wind_trial_interface"])
        r = trial["station_AU"]*self.au
        diameter = Q(trial["illustrative_aperture_m"], "m")
        frequency = Q(trial["illustrative_frequency_Hz"], "Hz")
        power = parse(row["design_target_RF_power"])
        peak = power*math.pi*(diameter*frequency/(2*r*self.c))**2
        demand = Q(trial["incident_RF_flux_W_m2"], "W/m^2")
        shell = 4*math.pi*(self.R + Q(self.p["rf_lift"]["trial_base_height_m"], "m"))**2
        self.fields(row, ideal_peak_irradiance=peak, trial_required_irradiance=demand, rf_range=r,
                    rf_aperture=diameter, rf_frequency=frequency, deposition_shell_area=shell)
        require(row["reaches_trial_peak"] is (peak >= demand), "RF diffraction verdict inconsistent.")
        if power.m > 0:
            self.fields(row, aperture_diameter_to_reach_trial_peak=diameter*math.sqrt((demand/peak).m_as("")),
                        design_target_illuminated_area=power/peak, target_area_over_full_shell=(power/peak/shell).m_as(""))
        return "KNOWN_LIMIT", (f"Saved relay experiment gives {peak.to('kW/m^2'):~.4g} peak versus "
                               f"{demand.to('kW/m^2'):~.4g} required. Open-column supply is unqualified.")

    def rf_credit(self):
        ledger = self.data["cases"]
        rf = ledger["cases"]["R_RF"]
        require(ledger["mission_propulsion_cases"] == ["S"] and ledger["comparator_cases"] == ["C"]
                and "R_RF" in ledger["research_experiments"] and rf["propulsion_case"] is False
                and "research" in rf["status"].lower(), "R_RF must be labelled research and excluded from propulsion.")
        self.fields(rf, firm_engine_service=Q(0, "W"))
        self.fields(rf["supply_limited"], gross_lift=Q(0, "kg/s"), thrust=Q(0, "N"), acceleration=Q(0, "m/s^2"))
        return "Only S supplies mission thrust. R_RF is a research experiment with zero qualified feed, thrust and acceleration."

    def passive(self):
        ledger = self.data["cases"]
        require(ledger["primary_case"] == self.data["planets"]["primary_case"] ==
                self.p["planets"]["retention"]["primary_case"] == "S", "S must be primary.")
        require(set(ledger["cases"]) == {"S", "R_RF", "C"} and set(ledger["retired_v2"]) == {"R", "R0"},
                "Incorrect active/retired case ledger.")
        row = ledger["cases"]["S"]
        self.fields(row, gross_lift=Q(0, "kg/s"), mass_loss=Q(0, "kg/s"),
                    acceleration=parse(self.s["thrust"])/self.M)
        for time in self.p["engine"]["report_times_Myr"]:
            duration = Q(time, "Myr")
            acceleration = parse(row["acceleration"])
            self.fields(row["trajectory_Myr"][str(time)], burn_time=duration, dv=acceleration*duration,
                        displacement=acceleration*duration**2/2, remaining_solar_mass_fraction=1)
        return "S thrust comes from photon momentum. Gross lift and mass loss are both zero."

    def comparator(self):
        row = self.data["cases"]["cases"]["C"]
        p, c = self.p["engine"], self.p["constants"]
        flow = self.L*self.R/self.GM
        thrust = flow*self.c*p["primary_speed_over_c"]
        cap = min(p["fuel_cap_solar_mass"], p["helium_inventory_fraction"])
        exponent = p["luminosity_mass_exponent"] + p["radius_mass_exponent"] - 1
        cutoff = self.M/flow * quad(lambda x: x**(-exponent), 1-cap, 1)[0]
        self.fields(row, captured_power=self.L, gross_lift=flow, mass_loss=flow,
                    thrust=thrust, acceleration=thrust/self.M, fuel_cap_time=cutoff)
        require("ideal" in row["status"].lower() and "C" in self.data["cases"]["comparator_cases"],
                "Ideal comparator designation missing.")
        return f"Ideal work bound {flow.to('kg/s'):~.4g} and fuel cutoff {cutoff.to('Myr'):~.4g}."

    def orbital_fraction(self, row):
        return max(row["peak_delta_e_bound"]/self.mission["eccentricity_limit"],
                   row["peak_plane_deg_bound"]/self.mission["plane_limit_deg"])

    def mission_caps(self):
        mission = self.mission
        compare(mission["margin_fraction"], 0.7)
        compare(mission["eccentricity_limit"], self.keys["criteria"]["eccentricity"])
        compare(mission["plane_limit_deg"], self.keys["criteria"]["plane_deg"])
        planets = self.data["planets"]
        compare(planets["allowed_fraction_of_project_orbital_limits"], 0.7)
        candidates = [(row["burn_Myr"], row["profiles"]) for row in mission["polar_caps"]]
        candidates.extend((row["horizon_Myr"], row["continuous_variants"]) for row in mission["polar_distance_search"])
        acc = parse(self.data["cases"]["cases"]["S"]["acceleration"])
        evidence = []
        for time in self.p["engine"]["report_times_Myr"]:
            profile = next(profile for horizon, rows in candidates if horizon == time
                           for profile in rows if len(profile["pulses"]) == 1
                           and profile["pulses"][0]["ramp_kyr"] == 0)
            compare(profile["pulses"][0]["stop_Myr"]-profile["pulses"][0]["start_Myr"], time)
            require(self.orbital_fraction(profile) <= 0.7, f"{time} Myr step cap misses the 30% margin.")
            cap = Q(profile["a_max_m_s2"], "m/s^2")
            bound(acc, cap, f"S {time} Myr step")
            row = planets["polar_screen"][str(time)]
            self.fields(row, cap=cap, fraction_of_cap=(acc/cap).m_as(""))
            require(row["passes"] is True, "S polar pass flag disagrees with acceleration cap.")
            bound_row = self.data["engine"]["energy_limited"]
            self.fields(bound_row["polar_command"][str(time)], cap=cap,
                        acceleration=min(parse(bound_row["acceleration"]), cap))
            evidence.append(f"{time} Myr S uses {(acc/cap).m_as(''):.3%} of {cap:~.4g}")
        recommended = mission["recommended_v3"]
        require(self.orbital_fraction(recommended["screen"]) <= 0.7, "Ramped mission exceeds the margin.")
        return ". ".join(evidence) + ". Recommended ramp also clears the 30% margin."

    def alpha(self):
        p = self.p["statite"]
        row = self.data["planets"]["alpha_cen"]
        radius = parse(self.s["radius"])
        rim = abs(self.p["planets"]["alpha_cen_latitude_deg"])-p["max_planet_inclination_deg"]-math.degrees(math.asin((self.R/radius).m_as("")))
        require(rim > 0, "No Alpha Cen cap can preserve planetary clearance.")
        mission_trace = self.read("calcs/out/alpha_cap_trace.json")
        self.fields(mission_trace, rim_deg=rim, slope_sigma_mrad=p["slope_sigma_mrad"],
                    pointing_sigma_mrad=p["pointing_sigma_mrad"], active_area_fraction=self.s["fill"])
        local = mission_trace["local"]
        thrust = Q(local["solar_plus_specular_thrust_N"]+local["film_ir_thrust_N"], "N")
        compare(local["thrust_N"], thrust.m_as("N"))
        check = self.resample_trace(rim, p["slope_sigma_mrad"])
        compare(local["thrust_N"], check["thrust_N"], rel=.005)
        for actual, expected in zip(local["panel_loading_g_m2_min_mean_max"],
                                    check["panel_loading_g_m2_min_mean_max"], strict=True):
            compare(actual, expected, rel=.005)
        acceleration = thrust/self.M
        self.fields(row, rim=Q(rim, "degree"), thrust=thrust, acceleration=acceleration)
        for item in self.mission["alpha_caps"]:
            cap = Q(item["profiles"]["straight_brake"][0]["a_max_m_s2"], "m/s^2")
            compare(row["step_brake_caps_Myr"][str(item["burn_Myr"])], cap)
        evidence = []
        for name, distance in (("benchmark", Q(p["alpha_benchmark_ly"], "light_year")),
                               ("present_distance", Q(p["alpha_present_distance_pc"], "parsec"))):
            time = 2*(distance/acceleration)**0.5
            trip = row["trips"][name]
            self.fields(trip, distance=distance, push_brake_time=time)
            screen = trip["orbit_screen"]
            peak = self.orbital_fraction(screen)
            require(peak <= 0.7 and trip["passes"] is True, f"{name} misses the 30% orbital margin ({peak:.4g}× project limit).")
            first, second = screen["pulses"]
            compare(first["stop_Myr"], time.to("Myr").m/2)
            compare(second["stop_Myr"], time.to("Myr").m)
            evidence.append(f"{name} {time.to('Myr'):~.4g} at {peak:.3%} of orbital limit")
        return ". ".join(evidence) + ". Fixed-direction push and brake relative to an unforced Sun."

    def retention(self):
        row = self.data["planets"]["retention"]
        acc = parse(self.data["cases"]["cases"]["S"]["acceleration"])
        saddle = (self.GM/acc)**0.5
        p = self.p["planets"]
        reference = Q(p["oort_reference_acceleration_m_s2"], "m/s^2")
        self.fields(row, saddle=saddle, initially_closed_lobe_radius=saddle/4,
                    oort_reference_threshold=reference, multiple_of_oort_reference=(acc/reference).m_as(""))
        for sample, distance in zip(row["samples"], p["retention"]["radii_AU"], strict=True):
            compare(sample["initial_radius_AU"], distance)
            require(sample["initially_closed_lobe"] is (distance*self.au < saddle/4), "Retention sample mismatch.")
        require(p["retention"]["required_outer_AU"]*self.au < saddle/4 and row["required_radius_inside_lobe"],
                "Required retention radius lies outside the closed lobe.")
        return f"Required {p['retention']['required_outer_AU']} AU lies inside the {saddle.to('astronomical_unit')/4:~.5g} closed lobe."

    def logistics(self):
        p, c = self.p["industry"], self.p["constants"]
        row = self.data["logistics"]
        cap, shade = parse(self.s["mass"]), parse(self.shade["mass"])
        payload = Q(p["lunar_payload_kg"]*p["lunar_payload_derate"], "kg")
        self.fields(row, statite_segment_mass=parse(self.s["segment_mass"]), cap_film_mass=cap,
                    earth_shade_mass=shade, combined_finished_mass=cap+shade,
                    first_pass_cap_ore_mass=cap/p["mirror_recovery"], derated_lunar_payload_allowance=payload,
                    finished_mass_fraction_of_mercury=((cap+shade)/Q(c["M_mercury_kg"], "kg")).m_as(""),
                    derated_lunar_payload_flights=math.ceil((Q(p["seed_kg"], "kg")/payload).m_as("")))
        for body, speed_key in (("lunar", "moon"), ("mercury", "mercury")):
            speed = Q(c[f"{speed_key}_escape_km_s"], "km/s")
            self.fields(row[f"{body}_driver"], escape_speed=speed, kinetic=speed**2/2,
                        electrical=speed**2/(2*p["mass_driver_efficiency"]))
        mercury = c["a_mercury_AU"]*self.au
        for name, start, end in (("earth_to_mercury", c["earth_radius_AU"]*self.au, mercury),
                                 ("mercury_to_cap_radius_circular_parking", mercury, parse(self.s["radius"]))):
            axis = (start+end)/2
            burns = [abs((self.GM*(2/r-1/axis))**0.5-(self.GM/r)**0.5) for r in (start, end)]
            self.fields(row[name], departure=burns[0], arrival=burns[1], delta_v=sum(burns),
                        hohmann_coast=math.pi*(axis**3/self.GM)**0.5)
            if name == "earth_to_mercury":
                ratio = math.exp((sum(burns)/Q(c["g0_m_s2"]*p["sep_Isp_s"], "m/s")).m_as(""))
                self.fields(row[name], sep_mass_ratio=ratio, sep_propellant_for_seed=Q(p["seed_kg"]*(ratio-1), "kg"))
        return f"Mass, two-leg transfer, driver and seed launch ledgers close. Finished cap and shade total {cap+shade:~.4g}."

    def energy(self):
        p, c = self.p["industry"], self.p["constants"]
        row = self.data["energy"]
        build = {key: Q(value, "MJ/kg") for key, value in p["build_energy_MJ_kg"].items()}
        build["launch"] = Q(c["mercury_escape_km_s"], "km/s")**2/(2*p["mass_driver_efficiency"])
        self.fields(row["inputs"], **build)
        total = sum(build.values())
        cap, segment, life = parse(self.s["mass"]), parse(self.s["segment_mass"]), Q(p["mirror_life_yr"], "yr")
        gain = self.s["recycling_gain"]
        reflected = self.L*gain*self.p["statite"]["reflectivity"]/(4*math.pi*parse(self.s["radius"])**2*parse(self.s["areal_density"]))
        factory = reflected*p["factory_beam_share"]*p["factory_intercept"]*p["factory_conversion"]*p["availability"]
        self.fields(row, total_build_per_kg=total, build_per_segment=total*segment, cap_build_energy=total*cap,
                    cap_replacement_electric_power=total*cap/life, gross_reflected_power_per_kg=reflected,
                    baseline_harvested_power=Q(0, "W"))
        require(row["baseline_electric_payback"] is None, "Zero electrical generation has no payback.")
        self.fields(row["factory_diversion_sensitivity"], electrical_power_per_kg=factory, payback=total/factory,
                    lifetime_eroi=(factory*life/total).m_as(""))
        return f"Cap production uses {(total*cap).to('J'):~.4g}. At {life:~.3g} replacement needs {(total*cap/life).to('W'):~.4g}."

    def build_schedule(self):
        d, p = self.data["build"], self.p["industry"]
        seed, throughput = Q(p["seed_kg"], "kg"), Q(p["specific_throughput_per_yr"], "1/yr")
        self.fields(d, seed=seed, throughput=throughput, assumed_lifetime=Q(p["mirror_life_yr"], "yr"),
                    closure_fraction=p["factory_mass_closure"])
        for doubling, scenarios in [(p["doubling_time_yr"], d["baseline"]),
                                    *((t, d["doubling_sensitivity"][str(t)]) for t in p["doubling_sensitivity_yr"])]:
            growth = math.log(2)/Q(doubling, "yr")
            for name, artifact in (("S_cap", self.s), ("Earth_shade_mass_equivalent", self.shade)):
                target = parse(artifact["mass"])
                first = math.log1p((target*growth/(seed*throughput)).m_as(""))/growth
                compare(scenarios[name]["first_pass"], first)
                if name == "S_cap":
                    life = Q(p["mirror_life_yr"], "yr")
                    window = seed*throughput/growth*math.expm1((life*growth).m_as(""))
                    active = first if first <= life else life+math.log((target/window).m_as(""))/growth
                    compare(scenarios[name]["with_replacement"], active)
        return "Unconstrained factory growth and rolling replacement schedules agree."

    def resample_trace(self, rim, slope, fill=None):
        from scipy.stats import qmc
        if str(ROOT/"sim") not in sys.path:
            sys.path.insert(0, str(ROOT/"sim"))
        from statite_cap import slotted_trace
        return slotted_trace(self.p, rim, slope, fill=fill, models=("local",),
                             hole_deg=self.p["statite"]["axial_hole_half_angle_deg"],
                             samples=qmc.Sobol(7, scramble=True, seed=21).random_base2(17),
                             bins=32)["local"]

    def slope_trade(self):
        cfg = self.p["statite"]
        trade = self.data["statite"]["slope_trade"]
        rows = trade["rows"]
        require([r["slope_sigma_mrad"] for r in rows] == [0.1, 0.3, 1, 2], "Missing slope trial.")
        compare(trade["pointing_sigma_mrad"], .1)
        eligible = []
        for row in rows:
            sample = self.resample_trace(cfg["max_rim_deg"], row["slope_sigma_mrad"])
            for key in ("thrust_N", "peak_panel_K"):
                compare(row[key], sample[key], rel=.005)
            for a, b in zip(row["panel_loading_g_m2_min_mean_max"],
                            sample["panel_loading_g_m2_min_mean_max"], strict=True):
                compare(a, b, rel=.005)
            g = sample["earth_photospheric_irradiance_over_bare"]
            compare(row["earth_direct_gain"], g, rel=.005)
            compare(row["bolometric_blocking_fraction"], 1-(1-sum(sample["earth_cap_ir_over_bare"].values()))/g, rel=.01)
            supported = min(sample["panel_loading_g_m2"]) >= trade["dry_loading_requirement_g_m2"]
            require(row["hover_feasible"] == supported, "Static hover discrepancy.")
            if supported and sample["peak_panel_K"] <= cfg["temperature_limit_K"]:
                eligible.append((sample["thrust_N"], row["slope_sigma_mrad"]))
        compare(cfg["slope_sigma_mrad"], max(eligible)[1])
        compare(trade["best_slope_mrad"], cfg["slope_sigma_mrad"])
        return "Separate 32-ring Sobol runs reproduce the four candidate scores and the selected feasible maximum."

    def deployment(self):
        cfg = self.p["statite"]
        ledger = self.data["statite"]["commissioning"]
        bare = ((1+cfg["reflectivity"])*self.L/(4*math.pi*self.c*self.GM)).m_as("g/m^2")
        dry = ledger["all_up_dry_ceiling_g_m2"]
        compare(dry, bare*(1-cfg["radial_force_trim_fraction"]))
        stages = ledger["schedule"]
        fills = np.array([stage["optical_fill"] for stage in stages])
        compare(fills[0].item(), 0)
        compare(fills[-1].item(), self.s["fill"])
        require(len(fills) > 2 and np.all(np.diff(fills) > 0), "Incomplete or unordered deployment.")
        for model in ("local", "uniform"):
            missing = []
            for stage in stages:
                d = stage[model]
                supported = np.array(d["equilibrium_loading_g_m2"])
                require(len(supported) == self.data["statite"]["cap_ring_bins"], "Missing panel rings.")
                np.testing.assert_allclose(supported-dry, d["required_ballast_g_m2"])
                passes = bool(min(supported) >= dry)
                require(d["dry_supported_in_all_rings"] is passes, "Wrong support flag.")
                if not passes:
                    missing.append(stage["optical_fill"])
            require(missing == ledger["unsupported_optical_fills"][model], "Missing unsupported stage.")
            np.testing.assert_allclose(stages[0][model]["equilibrium_loading_g_m2"], bare, rtol=.0001)
            np.testing.assert_allclose(stages[-1][model]["equilibrium_loading_g_m2"],
                                       self.data["statite"][model]["panel_loading_g_m2"])
        for stage in stages[1:-1]:
            sample = self.resample_trace(cfg["max_rim_deg"], cfg["slope_sigma_mrad"], stage["optical_fill"])
            lo, _, hi = sample["panel_loading_g_m2_min_mean_max"]
            profile = stage["local"]["equilibrium_loading_g_m2"]
            compare(min(profile), lo, rel=.005)
            compare(max(profile), hi, rel=.005)
        require("BLOCKING OPEN" in ledger["status"], "Unqualified hardware lacks deployment flag.")
        return "KNOWN_LIMIT", ledger["status"]

    def inventory(self):
        d, cfg = self.data["build"]["replacement_inventory"], self.p["industry"]
        stock = parse(self.s["mass"])/cfg["availability"]
        initial = stock/cfg["mirror_recovery"]
        life = Q(cfg["mirror_life_yr"], "yr")
        horizon = Q(10, "Myr")
        mercury = Q(self.p["constants"]["M_mercury_kg"], "kg")
        self.fields(d, initial_virgin_ore=initial, stock=stock, replacement_rate=stock/life,
                    budget=mercury, horizon=horizon, selected_recycle_fraction=cfg["retired_panel_recycle_fraction"])
        scenarios = d["scenarios"]
        require({0, .9, .99} <= {r["retired_panel_recycle_fraction"] for r in scenarios}, "Missing recovery case.")
        for row in scenarios:
            recovery = row["retired_panel_recycle_fraction"]
            ore = parse(row["virgin_ore_rate"])
            compare(ore*cfg["mirror_recovery"]+recovery*stock/life, stock/life)
            ratio = ((initial+ore*horizon)/mercury).m_as("")
            self.fields(row, mercury_masses_per_Myr=(ore*Q(1,"Myr")/mercury).m_as(""),
                        total_mercury_masses_in_first_10_Myr=ratio)
            require(row["within_first_10_Myr_budget"] is (ratio <= 1), "Wrong ore budget flag.")
            for key, debit in (("minimum_life_including_first_stock", initial),
                               ("minimum_life_replacements_only", 0*initial)):
                if recovery == 1:
                    compare(row[key], Q(0, "yr"))
                else:
                    compare(debit+initial*(1-recovery)*horizon/parse(row[key]), mercury)
        compare(initial+initial*(1-d["minimum_recycle_at_required_life"])*horizon/life, mercury)
        selected, = [r for r in scenarios if r["retired_panel_recycle_fraction"] == d["selected_recycle_fraction"]]
        passes = selected["within_first_10_Myr_budget"]
        return ("PASS" if passes else "FAIL",
                f"Conditional on the UNVERIFIED {d['selected_recycle_fraction']:.1%} recovery, cap stock plus 10 Myr replacements "
                f"consume {selected['total_mercury_masses_in_first_10_Myr']:.3f} Mercury masses against a budget of one.")

    def min_life(self, name):
        p = self.p["industry"]
        config = p["commissioning_sensitivity"]
        target = parse(self.s["mass"])/p["availability"]
        multiplier = 1 if name == "tight" else config["relaxed_mirror_ore_multiplier"]
        output = Q(float(config["max_mirror_ore_kg_s"])*p["mirror_recovery"]*multiplier, "kg/s")
        threshold = (target/output).to("yr")
        life = Q(p["mirror_life_yr"], "yr")
        row = self.data["build"]["commissioning_sensitivity"][f"{name}_ore"]
        self.fields(row, finished_output_cap=output, availability_adjusted_target=target,
                    minimum_lifetime_at_output_cap=threshold, max_active_element_stock=output*life)
        return row, life, threshold

    def commissioning(self, name):
        row, life, threshold = self.min_life(name)
        compare(life, Q(50, "yr"))
        require("REQUIREMENT" in self.data["build"]["lifetime_status"] and "UNVERIFIED" in self.data["build"]["lifetime_status"],
                "Film life must be labelled an unverified design requirement.")
        require(row["feasible"] is (life >= threshold), "Commissioning feasibility flag contradicts the ore budget.")
        compare(row["lifetime_margin"], life-threshold)
        if life < threshold:
            require(row["commissioned"] is None, "Commissioning claimed below the replacement threshold.")
            return "FAIL", f"Assumed {life:~.4g} film life falls below {threshold:~.4g} required at the {name} ore cap."
        require(row["commissioned"] is not None, "Feasible lifetime lacks a commissioning schedule.")
        checkout = Q(self.p["industry"]["commissioning_sensitivity"]["checkout_yr"], "yr")
        compare(row["commissioned"], parse(row["element_inventory_ready"])+checkout)
        return (f"Conditional on meeting the unverified {life.m_as('yr'):g}-yr durability requirement, "
                f"the {name} ore floor is {threshold.m_as('yr'):.1f} yr and commissioning takes "
                f"{parse(row['commissioned']).m_as('yr'):.2f} yr.")

    def retired(self, topic):
        require("R" in self.data["cases"]["retired_v2"] and "R" not in self.data["cases"]["cases"],
                "Retirement exception requires R to be retired.")
        if topic == "delivery":
            d = self.data["light"]
            message = (f"Broad return delivers {d['radial_return_ratio_to_design_delivered_power']:.3g}× design "
                       f"power to the Sun. Flat-facet patch aiming delivers "
                       f"{d['patch_aimed_baseline_whole_sun_ratio_to_design_delivered_power']:.3g}× anywhere on the Sun.")
        elif topic == "concentration":
            d = self.data["light"]
            message = (f"Passive added flux ceiling {d['radiance_bound_W_m2']:.4g} W/m². The compact spot "
                       f"would require {d['compact_cap_full_power_required_flux_over_radiance_bound']:.3g}× that ceiling.")
        else:
            d = self.data["hotspot"]
            low, high = d["photospheric_thermal_efficiency_range"]
            message = f"Photospheric lift efficiency {low:.3g} to {high:.3g} versus 0.5 assumed."
        return "KNOWN_LIMIT", f"Retired case R. {message}"

    def legacy_orbit(self):
        row = self.data["mirror_dynamics"]["lifting"]
        archive = self.read("archive_v2/calcs/out/01_mirrors.json")["lifting"]
        compare(row["beta"], archive["beta"], rel=1e-6)
        compare(row["period_s"], parse(archive["period"]).m_as("s"), rel=1e-6)
        return f"Retired mirror model cross-check agrees with archived SRP beta {row['beta']:.5g}."

    def station_faults(self):
        d = self.data["station_fault"]
        rf = self.p["rf_lift"]["fault"]
        self.fields(d["architecture"], n_modules=rf["active_pairs"], station_count=rf["station_count"],
                    return_power_margin=rf["return_power_margin"], trip_latency_s=rf["trip_latency_s"],
                    sensor_latency_s=rf["sensor_latency_s"], throttle_slew_per_s=rf["throttle_slew_per_s"])
        evidence = []
        for case in ("R", "R0"):
            row = d["cases"][case]
            faults = row["faults"]
            require(faults and row["all_screened_faults_pass_with_requested_reserve"] is True,
                    f"{case} fault-tolerant screen found a failure.")
            failed = [name for name, fault in faults.items() if fault["passes"] is not True]
            require(not failed, f"{case} fault failures: {', '.join(failed)}")
            evidence.append(f"{case} {len(faults)}/{len(faults)} survived")
        return ". ".join(evidence) + f". Screened at {(rf['trip_latency_s']*1000):g} ms trip latency and {rf['return_power_margin']:.0%} return reserve."

    def traffic(self):
        row = self.data["traffic"]["organised"]
        limit = self.keys["criteria"]["traffic_per_element_year"]
        worst = max(row["nominal_log10_close_pair_intervals_per_element_year_upper"],
                    row["fast_recovery_log10_close_pair_intervals_per_element_year_upper"])
        require(row["nominal_geometric_crossings"] == 0 and worst < math.log10(limit),
                f"{row['nominal_geometric_crossings']} nominal crossings and upper rate 10^{worst:.3g} against <{limit:g}.")
        random = self.data["traffic"]["random_annulus_control"]["sphere_simulated_rate_per_mirror_year"]
        return f"Zero nominal crossings. Worst tile bound 10^{worst:.3f} per element-year versus <{limit:g}. Random control {random:.3g}."

    def statite_trace(self):
        p = self.p["statite"]
        data = self.data["statite"]
        full_fill = self.read("sim/out/statite_cap.json")
        rim_cos = math.cos(math.radians(full_fill["rim_deg"]))
        self.fields(full_fill["eq34_N"], rim_75=(self.L*(1-rim_cos)/(2*self.c)).m_as("N"),
                    rim_90=(self.L/(2*self.c)).m_as("N"), zero=0)
        old = next(r for r in full_fill["scenarios"] if r["slope_sigma_mrad"] == 0.1  # archived full-fill comparison
                   and r["pointing_sigma_mrad"] == p["pointing_sigma_mrad"])
        compare(p["local_full_fill_min_radius_AU"], old["local"]["radius_AU_for_400K_fixed_gain"], rel=1e-5)
        compare(p["uniform_min_radius_AU"], old["uniform"]["radius_AU_for_400K_fixed_gain"], rel=1e-5)
        require(self.s["source"] == p["trace_source"] == self.keys["files"]["statite"], "Trace provenance differs.")
        self.fields(data, radius_AU=p["radius_AU"], rim_deg=p["max_rim_deg"],
                    active_area_fraction=self.s["fill"], slope_sigma_mrad=p["slope_sigma_mrad"],
                    pointing_sigma_mrad=p["pointing_sigma_mrad"])
        local = data["local"]
        trade = self.s["engine_hole_trade"]
        hole = p["engine_axial_hole_half_angle_deg"]
        compare(trade["half_angle_deg"], hole)
        require(0 <= hole < p["max_rim_deg"], "Invalid experimental hole angle.")
        removed = (math.sin(math.radians(hole)/2)/math.sin(math.radians(p["max_rim_deg"])/2))**2
        closed = Q(local["thrust_N"], "N")
        loss = closed-parse(trade["thrust"])
        self.fields(trade, removed_area_fraction=removed, closed_cap_thrust=closed, thrust_loss=loss,
                    thrust_loss_fraction=(loss/closed).m_as(""))
        compare(self.s["axial_hole_half_angle_deg"], 0)  # Photon-only mission reference
        self.fields(self.s, thrust=closed, peak_temperature=Q(local["peak_panel_K"], "K"),
                    recycling_gain=local["gain"], return_probability=local["return_fraction"])
        for a, b in zip(self.s["ring_loading_g_m2_rim_to_pole"], local["panel_loading_g_m2"], strict=True):
            compare(a, b)
        for a, b in zip(self.s["ring_cos_colatitude_edges_rim_to_pole"],
                        reversed(data["cap_ring_cos_colatitude_edges"]), strict=True):
            compare(a, b)
        return (f"Closed-cap trace returns {local['return_fraction']:.3%}. Opening the {hole:g}° experimental "
                f"hole costs {trade['thrust_loss_fraction']:.3%} of thrust.")

    def v3(self):
        if "v3" not in self.data:
            self.load("v3", self.keys["v3_sim"])
        return self.data["v3"]

    def historical_sim(self):
        # This exact pre-V8b artifact is documented in sim/notes_v3_checks.md.
        # Any replacement must agree with the current inputs to receive a pass.
        path = ROOT/self.keys["v3_sim"]
        return hashlib.sha256(path.read_bytes()).hexdigest() == self.keys["pre_v8b_sim_sha256"]

    def v3_orbit(self, name, time=None):
        row = self.v3()[name]
        if time is not None:
            row = row[time]
        cases = self.data["cases"]["cases"]
        if name == "S_polar":
            acceleration = parse(cases["S"]["acceleration"])
            duration = float(time)
        elif name == "S_alpha_cen":
            alpha = self.data["planets"]["alpha_cen"]
            acceleration = parse(alpha["acceleration"])
            duration = parse(alpha["trips"]["benchmark"]["push_brake_time"]).m_as("Myr")
        else:
            command = cases["R_RF"]["energy_limited"]["polar_command"]["1"]
            acceleration = parse(command["acceleration"])
            duration = 1
        historical = self.historical_sim()
        if not historical:
            compare(row["acceleration_m_s2"], acceleration.m_as("m/s^2"))
            compare(row["burn_Myr"], duration)
        peak = max(row["peak_ratio"], row["tilt_deg"]/self.keys["criteria"]["plane_deg"])
        require(row["peak_ratio"] >= 0 and row["tilt_deg"] >= 0 and math.isfinite(peak), "Invalid orbital metric.")
        # A miss of the reserved margin is visible even within the hard orbital limits.
        expected = "PASS" if peak <= 0.7 else "WARN" if peak <= 1 else "FAIL"
        require(row["status"] == expected, "Simulation status disagrees with the orbital thresholds.")
        if historical:
            return "WARN", (f"Pre-V8b screen used {row['acceleration_m_s2']:.5g} m/s² for {row['burn_Myr']:.5g} Myr "
                            f"({expected}). Current input is {acceleration.m_as('m/s^2'):.5g} m/s² for "
                            f"{duration:.5g} Myr. This snapshot cannot qualify the updated command.")
        return expected, (f"{row['planet']} sets the binding metric. Eccentricity uses {row['peak_ratio']:.3%} "
                          f"of its limit, maximum tilt {row['tilt_deg']:.5g}°, allowed fraction 70%.")

    def nbody(self):
        row = self.v3()["nbody_S_polar"]
        limit = self.keys["criteria"]["eccentricity"]
        earth = row["earth_max_abs_delta_e"]
        require(0 <= earth <= limit, f"Earth |Δe| {earth:.5g} exceeds project limit {limit:g}.")
        require(row["years"] > 0 and row["neptune_ratio_nbody_over_secular"] > 0, "Invalid N-body comparison.")
        direct = max((r["nbody_peak_delta_e_xy"]/limit for r in row.get("by_planet", {}).values()), default=0)
        require(direct <= 1, f"N-body planetary |Δe| exceeds its limit by ratio {direct:.4g}.")
        scope = "Pre-V8b S acceleration. " if self.historical_sim() else ""
        message = scope + (f"{row['years']:,.0f} yr. Neptune N-body/secular {row['neptune_ratio_nbody_over_secular']:.4g}×, "
                   f"max ratio deviation {row['max_abs_ratio_dev']:.3%}, Earth |Δe| {earth:.4g}.")
        if max(direct, earth/limit) > 0.7 or scope or row["max_abs_ratio_dev"] > self.keys["criteria"]["nbody_ratio_deviation"]:
            return "WARN", message + " The comparison misses the orbital reserve or the v2 agreement benchmark."
        return message

    def v3_retention(self):
        row = self.v3()["retention_S"]
        require(row["30AU_bound"] is True and row["50AU_bound"] is True and row["min_binding_margin"] > 0,
                f"Required populations did not all stay bound: {row}.")
        if self.historical_sim():
            return "WARN", "30 and 50 AU samples stayed bound at the pre-V8b S acceleration. Updated integration pending."
        return f"30 and 50 AU samples stay bound with minimum binding margin {row['min_binding_margin']:.5g}."

    def oort(self):
        row = self.v3()["oort_S"]
        unbound, shower = row["unbound_fraction"], row["shower_ratio_q1"]
        require(unbound is None or 0 <= unbound <= 1, "Invalid Oort unbound fraction.")
        require(shower is None or math.isfinite(shower) and shower >= 0, "Invalid Oort shower ratio.")
        unbound_text = "unverified" if unbound is None else f"{unbound:.3%}"
        shower_text = "unverified" if shower is None else f"{shower:.3g}×"
        scope = "Pre-V8b S acceleration. " if self.historical_sim() else ""
        return "WARN", scope + f"Unbound fraction {unbound_text}, q<1 AU shower {shower_text}. {row['note']}"

    def v3_brightening(self):
        row = self.v3()["earth_brightening"]
        if self.historical_sim():
            return "WARN", (f"Pre-V8b snapshot used {row['earth_gain_local_design']:.4f}× Earth irradiance. "
                            f"Current trace gives {self.shade['earth_gain_local_design']:.4f}×. See Earth shade sizing.")
        for key in ("earth_gain_uniform", "earth_gain_local_design", "net_flux_ratio",
                    "max_residual_fraction", "blocking_fraction"):
            compare(row[key], self.shade[key])
        for face, value in self.independent_cap_ir().items():
            compare(row["earth_cap_ir_over_bare"][face], value, rel=2e-4)
        residual = abs(row["earth_gain_local_design"]*(1-row["blocking_fraction"])
                       +sum(self.independent_cap_ir().values())-1)
        require(residual <= self.p["sunshade"]["max_residual_fraction"], "Earth net irradiance exceeds the residual limit.")
        return "WARN", (f"Nominal residual {residual:.3%} passes ±{row['max_residual_fraction']:.2%}. "
                        "Snapshot agrees with the design gain ledger. Shade deployment and modulation remain open.")

    def v3_film(self):
        snapshot = self.v3()["film_life_required_yr"]
        if self.historical_sim():
            return "WARN", (f"Pre-V8b simulation floors were {snapshot['tight']:.1f}/{snapshot['relaxed']:.1f} yr "
                            "(tight/relaxed). Current mass and throughput are checked under Build.")
        evidence = []
        for name in ("tight", "relaxed"):
            _, _, threshold = self.min_life(name)
            compare(snapshot[name], threshold.m_as("yr"))
            evidence.append(f"{name} {threshold:~.4g}")
        return f"Simulation agrees with the manufacturing thresholds ({', '.join(evidence)}). Feasibility is scored under Build."

    def units(self, alias):
        def walk(node, path):
            if isinstance(node, dict):
                if "value" in node or "unit" in node:
                    parse(node)
                else:
                    for key, item in node.items():
                        walk(item, f"{path}.{key}")
            elif isinstance(node, list):
                for index, item in enumerate(node):
                    walk(item, f"{path}[{index}]")
            elif isinstance(node, float):
                require(math.isfinite(node), f"Nonfinite value at {path}.")
        walk(self.data[alias], alias)
        return "Quantity records parse. Independent equations check dimensions of audited fields."

    def interface(self, source, destinations):
        for destination in destinations:
            require(at(self.data, destination) == at(self.data, source), f"{destination} differs from {source}.")
        return "Identical source and downstream records."

    def literature(self, row):
        if row.get("unverified"):
            return "WARN", f"UNVERIFIED. {row['basis']} {row['source']}"
        if "at" not in row:
            return f"Source context. {row['basis']} {row['source']}"
        value = at({"params": self.p, **self.data}, row["at"])
        if isinstance(value, dict):
            value = parse(value).m_as(row["unit"])
        require(float(row["min"]) <= value <= float(row["max"]),
                f"{value:g} {row['unit']} outside [{float(row['min']):g}, {float(row['max']):g}]. {row['source']}")
        return f"{value:g} {row['unit']} within source bounds. {row['basis']} {row['source']}"

    def documentation(self):
        design = (ROOT/"DESIGN.md").read_text()
        if "primary Case R." in design:
            return "WARN", "DESIGN.md still names Case R as primary in the retention requirement. V3 inputs and the case ledger designate S."
        require("R_RF" in design and "statite" in design.lower(), "Design narrative lacks the v3 case identifiers.")
        return "Design narrative identifies the v3 statite and RF cases."

    def cad(self):
        for name in ("mirror", "engine_station"):
            path = ROOT/"cad"/f"{name}.step"
            with path.open("rb") as artifact:
                require(artifact.read(13) == b"ISO-10303-21;", f"Invalid STEP header at {path}.")
        return "WARN", "Legacy STEP exports exist. V3 hardware alignment is under separate CAD review."

    def reproduce(self, saved_revision=False):
        revision = self.data["engine"]["relay_revision"]
        relay_path = self.p["rf_lift"]["relay_interface"]
        use_archive = saved_revision and self.read(relay_path)["revision"] != revision
        with tempfile.TemporaryDirectory(prefix="stellar-v3-eval-") as directory:
            copy = Path(directory)/"design"
            inputs = ["params.yaml", self.keys["files"]["statite"], self.keys["files"]["mission"],
                      self.keys["files"]["lift"], "archive_v2/calcs/out/03_cases.json", "archive_v2/params.yaml",
                      self.p["rf_lift"]["relay_interface"], self.p["rf_lift"]["wind_trial_interface"],
                      "swarm/architecture/out/architecture.json"]
            inputs += [str(path.relative_to(ROOT)) for folder in ("calcs", "sim")
                       for path in (ROOT/folder).glob("*.py")]
            for item in inputs:
                (copy/item).parent.mkdir(parents=True, exist_ok=True)
                source = ROOT/item
                if use_archive and source.parent == ROOT/"swarm/architecture/out":
                    source = source.parent.parent/"round1"/source.name
                    if item == relay_path:
                        require(json.loads(source.read_text())["revision"] == revision, "Missing matching archived relay revision.")
                shutil.copy2(source, copy/item)
            # The long Alpha Cen secular check imports its research model.
            (copy.parent/"research").symlink_to(ROOT.parent/"research", target_is_directory=True)
            env = dict(os.environ, MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1")
            run = subprocess.run([sys.executable, "-B", "calcs/run_all.py"], cwd=copy, env=env,
                                 capture_output=True, text=True, timeout=180)
            if run.returncode:
                errors = [line for line in run.stderr.splitlines() if "Error:" in line]
                stage = run.stdout.strip().splitlines()
                raise ValueError(f"Clean calculation stopped at {stage[-1] if stage else 'startup'}. "
                                 + (errors[0] if errors else run.stderr[-1200:]))
            if not saved_revision and self.read(self.p["rf_lift"]["relay_interface"])["revision"] != self.data["engine"]["relay_revision"]:
                return "Current DS-10 inputs complete the calculation. Saved JSONs are checked at their recorded revision."
            changed = [path for alias, path in self.keys["files"].items() if path.startswith("calcs/out/")
                       and json.loads((copy/path).read_text()) != self.data[alias]]
            alpha_path = "calcs/out/alpha_cap_trace.json"
            if json.loads((copy/alpha_path).read_text()) != self.read(alpha_path):
                changed.append(alpha_path)
            require(not changed, f"Clean outputs differ from saved snapshots: {', '.join(changed)}")
        return f"Clean run reproduced all eight calculation JSONs at {self.data['engine']['relay_revision']}."

    def yield_comparison(self, efficiency, push):
        """Compare an aligned research operating point at the common sunlight boundary."""
        require(math.isfinite(efficiency) and efficiency >= 0 and math.isfinite(push) and push >= 0,
                "Invalid escape-work efficiency or thrust yield.")
        cap = (parse(self.s["thrust"])/(self.L*self.s["active_sky_fraction"])).m_as("N/W")
        lo, hi = self.data["station"]["ds10"]["direct_sunlight_to_incident_range"]
        require(0 < lo <= hi <= 1, "Invalid direct sunlight-to-delivered chain.")
        ratios = [push*chain/cap for chain in (lo, hi)]
        verdict = "below" if ratios[1] < 1 else "above" if ratios[0] > 1 else "straddles"
        return (f"η={100*efficiency:.4g}%, {push:.3g} N/W delivered. At {lo:g}–{hi:g} delivery, "
                f"{push*lo:.3g}–{push*hi:.3g} N/W intercepted ({ratios[0]:.3g}–{ratios[1]:.3g}×, "
                f"{verdict} photon break-even).")

    def ds10(self):
        port = self.read(self.p["rf_lift"]["relay_interface"])
        for name in ("optical", "RF", "station_bus"):
            compare(port["ports"][name]["firm_W"], 0)
        compare(port["firm_induced_lift_kg_s"], 0)
        compare(port["S"]["nominal_external_propulsive_W"], 0)
        require(port["S"]["central_station_required"] is False, "S requires a central station.")
        cap = (parse(self.s["thrust"])/(self.L*self.s["active_sky_fraction"])).m_as("N/W")
        return (f"{port['port_id']} has 0 W firm at the optical, RF and station bus ports. Firm active thrust "
                f"is zero. Delivered efficiency is undefined at zero power. S supplies {cap:.3g} N per "
                "first-pass sunlight watt intercepted by active film.")

    def laser(self):
        data = self.read("engine/lift_laser/out/summary.json")
        model = data["best_high_on_grid"]
        push = model["mdot_kg_s"]*model["v_inf_m_s"]/model["power_W"]
        compare(model["eta"], model["mdot_kg_s"]*(data["binding_J_kg"]+model["v_inf_m_s"]**2/2)/model["power_W"])
        return "KNOWN_LIMIT", (f"E1 low/central grid maxima {data['max_eta_by_scenario']['low']:.2%}/"
                               f"{data['max_eta_by_scenario']['central']:.2%}. Favorable grid maximum at "
                               f"{model['power_W']:.3g} W under the imposed hot-inlet closure. "
                               + self.yield_comparison(model["eta"], push))

    def rf_lift(self):
        data = self.read("engine/lift_em/out/results.json")
        trial = self.read(self.p["rf_lift"]["wind_trial_interface"])
        compare(trial["credited_station_feed_kg_s"], 0)
        root, = [r for r in data["cold_boundary_roots"] if math.isclose(
            r["freq_Hz"], trial["illustrative_frequency_Hz"]) and math.isclose(
                r["required_W_m2"], trial["incident_RF_flux_W_m2"])]
        work = data["specific_work_J_kg"]
        compare(root["eta_on"], root["mdot_kg_s"]*work/root["power_W"])
        speed = math.sqrt(2*(work-(self.GM/self.R).m_as("J/kg")))
        push = root["mdot_kg_s"]*speed/root["power_W"]
        return "KNOWN_LIMIT", (f"E2 {root['freq_Hz']/1e9:.3g} GHz conditional root. "
                               + self.yield_comparison(root["eta_on"], push)
                               + f" Required layer depth is {root['min_TR_depth_over_trial']:.3g}× the trial. Zero credit.")

    def atmosphere(self, laser):
        # Apply the atmospheric solver's native-wind debit and steady-flow tests to its
        # saved JSON. Isolate its unqualified 'import model' from the other modules.
        folder = ROOT/"engine/atmos"
        paths = (sorted((folder/"out/step").glob("n48_a1_f0_p*.json")) if laser else
                 [folder/"out/continue_step/n144_a1_f3_p3e+07.json", folder/"out/relaxed/n384_a1_f3_p3e+07.json"])
        require(paths, "Missing atmospheric optical snapshots.")
        reducer = """import json, sys
from summarize import metrics
for path in sys.argv[1:]:
    with open(path) as stream:
        row = metrics(json.load(stream))
    print(json.dumps({k: row[k] for k in ('steady','cells','GHz','actual_W_m2','eta_del_lower',
                      'push_lower_N_W','intermediate_front_cells')}))
"""
        env = dict(os.environ, NUMBA_CACHE_DIR="/tmp/dyson-eval-numba")
        run = subprocess.run([sys.executable, "-B", "-c", reducer, *paths], cwd=folder, env=env,
                             capture_output=True, text=True, timeout=60)
        require(run.returncode == 0, run.stderr[-1000:])
        rows = [json.loads(line) for line in run.stdout.splitlines()]
        require(len(rows) == len(paths), "Atmosphere reduction incomplete.")
        if laser:
            require(all(r["GHz"] == 0 for r in rows), "Non-optical snapshot in the laser sweep.")
            steady = [r for r in rows if r["steady"]]
            if steady:
                return "KNOWN_LIMIT", "Optical steady-flow trials, zero mission credit. " + " ".join(
                    f"{r['actual_W_m2']:.3g} W/m². " + self.yield_comparison(r["eta_del_lower"], r["push_lower_N_W"])
                    for r in steady)
            return "KNOWN_LIMIT", (f"Atmos laser, {len(rows)} full-power quiet-start trials. No sustained incremental "
                                   "escape detected. Efficiency and push are unmeasured. Credited η=0 and "
                                   "0 N/W delivered or intercepted, below photon break-even.")
        evidence = []
        for label, r in zip(("Quiet", "Hot"), rows, strict=True):
            require(r["steady"] and r["GHz"] > 0, "Selected RF run lacks a steady escaping flux.")
            evidence.append(f"{label} start ({r['cells']} cells, {r['GHz']:g} GHz). "
                            + self.yield_comparison(r["eta_del_lower"], r["push_lower_N_W"])
                            + f" Resolved centres in the mass-loading front: {r['intermediate_front_cells']}.")
        return "KNOWN_LIMIT", " ".join(evidence) + " RF mass loading remains unconverged. Zero propulsion credit."

    def alfven(self):
        data = self.read("engine/alfven/out/results.json")
        row, = [r for r in data["sweep"] if r["extra_flux"] == 1000]
        control = data["control"]
        eta = (row["work"]-control["work"])/row["extra_flux"]
        push = (row["momentum"]-control["momentum"])/row["extra_flux"]
        compare(row["eta_wave"], eta)
        compare(row["push_per_W"], push)
        current = data["current_DS10"]
        compare(current["delta_material_force_N"], 0)
        compare(current["additional_wave_power_W"], 0)
        return "WARN", ("R2d incremental 1D wind response per added basal wave watt. At unit coupling and "
                        "ideal projection, " + self.yield_comparison(eta, push)
                        + " Electrical coupling and collimation remain unverified. Zero mission credit.")

    def antenna(self):
        path = Path("engine/alfven_antenna/out/results.json")
        if not (ROOT/path).exists():
            return "WARN", f"R3a antenna coupling pending. Awaiting {path}. Zero credit."
        model = self.read(path)
        receiver = model["article"]["receiver_eff"]
        wave = self.read("engine/alfven/out/results.json")
        reference, = [r for r in wave["sweep"] if r["extra_flux"] == 1000]
        evidence = []
        for key, label in (("single_pass_step_no_cascade", "No cascade"), ("single_pass_step_10Mm_cascade", "10 Mm cascade")):
            trial = model["cases"][key]
            coupling = trial["eta_c_basal_bus"]
            compare(trial["eta_optical_basal"], receiver*coupling)
            # R3a uses the R2d coefficients rounded to three significant figures.
            compare(trial["escape_work_per_optical_W"], trial["eta_optical_basal"]*reference["eta_wave"], rel=.005)
            compare(trial["axial_N_per_optical_W"], trial["eta_optical_basal"]*reference["push_per_W"]
                    *model["geometry_projection"], rel=.005)
            evidence.append(f"{label}, bus-to-basal coupling {coupling:.3g}, {trial['axial_N_per_bus_W']:.3g} N/W bus. "
                            + self.yield_comparison(trial["escape_work_per_optical_W"], trial["axial_N_per_optical_W"]))
        compare(self.read(path.with_name("engine_interface.json"))["firm_requested_W"], 0)
        return "KNOWN_LIMIT", (f"R3a single-pass trials, {receiver:.1%} optical receiver. " + " ".join(evidence)
                               + " Wave return and actuator hardware remain unverified.")

    def hover_station(self):
        ref = self.data["station"]["reference"]["balanced_electric"]
        caught = ref["escaping_N"]
        bypass = ref["bypass_escaping_N"]
        lift = ref["minimum_lift_work_W"]
        power = lift+ref["nominal"]["beam_W"]
        terminal = caught/ref["primary_kg_s"]
        eta = ref["primary_kg_s"]*((self.GM/self.R).m_as("J/kg")+terminal**2/2)/power
        return "KNOWN_LIMIT", (f"E3 at {self.data['station']['design']['arrival_m_s']/1000:g} km/s unbound arrival. "
                               f"Direct escape gives {bypass:.4g} N versus {caught:.4g} N caught ({bypass/caught:.1f}×). "
                               "With ideal upstream lift, bypass "
                               + self.yield_comparison(1., bypass/lift) + " Catcher "
                               + self.yield_comparison(eta, caught/power)
                               + " One-hour restart remains unqualified.")

    def tug_ring(self):
        data = self.read("engine/tug/out/ledger.json")
        design = data["design_target"]
        ring, = [r for r in data["ring"] if math.isclose(r["mass_per_flow_s"], design["retained_kg"]/design["q_kg_s"])]
        hover, = [r for r in data["hover"] if r["u_km_s"] == ring["u_km_s"]]
        input_work = ring["beam_J_per_kg"]+ring["lift_J_per_kg"]
        push = ring["escape_north_N_per_kg_s"]/input_work
        compare(ring["combined_N_W"], push)
        # Zero azimuthal exhaust momentum under torque trim gives <v²> = u² - vphi².
        wind = self.p["rf_lift"]["terminal_wind_speed_m_s"]
        local_escape_squared = (ring["vi_km_s"]*1000)**2-wind**2
        terminal_squared = (ring["u_km_s"]**2-ring["vphi_km_s"]**2)*1e6-local_escape_squared
        eta = ((self.GM/self.R).m_as("J/kg")+terminal_squared/2)/input_work
        mass_ratio = design["head_and_processor_kg"]/design["retained_kg"]
        compare(design["head_mass_over_available"], mass_ratio)
        return "KNOWN_LIMIT", (f"E4 full-capture ring at {ring['u_km_s']:g} km/s. " + self.yield_comparison(eta, push)
                               + f" Light-frame hover comparator {hover['combined_N_W']:.3g} N/W delivered. "
                               f"Accelerator heads and power processing units alone need {mass_ratio:.1f}× retained "
                               "mass. Feed interception and supported mass prevent mission credit.")

    def diagrams(self):  # six PNGs since D2 (loop verdict chart)
        expected = {"01_photon_cap.png", "02_lifting_gas.png", "03_active_lift_flow.png",
                    "04_station_and_tugs.png", "05_push_per_joule.png", "06_loop_verdict.png"}
        paths = sorted((ROOT/"engine/diagrams/out").glob("*.png"))
        require({p.name for p in paths} == expected, f"Expected six named engine PNGs, found {[p.name for p in paths]}.")
        for path in paths:
            with path.open("rb") as image:
                require(image.read(8) == b"\x89PNG\r\n\x1a\n" and path.stat().st_size > 8, f"Empty or invalid {path.name}.")
        return f"All {len(paths)} engine diagrams exist with PNG signatures and non-empty payloads."

    def pytest(self, paths, timeout):
        env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", NUMBA_NUM_THREADS="2",
                   PYTHONDONTWRITEBYTECODE="1", NUMBA_CACHE_DIR="/tmp/dyson-eval-numba", MPLCONFIGDIR="/tmp/dyson-eval-mpl")
        run = subprocess.run([ROOT/".venv-dyson/bin/python", "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", *paths],
                             cwd=ROOT, env=env, capture_output=True, text=True, timeout=timeout)
        if run.returncode:
            lines = run.stdout.strip().splitlines()
            details = [line for line in lines if line.startswith(("FAILED ", "ERROR "))]
            modules = sorted({line.split("::", 1)[0].split()[-1] for line in details})
            raise ValueError(f"{lines[-1] if lines else run.stderr.strip()} {', '.join(modules)}")
        return run.stdout.strip().splitlines()[-1]

    def analytic_validation(self):
        return self.pytest(["sim/tests"], 420)

    def engine_validation(self):
        # Several suites import their own sibling as 'model'. Use one interpreter per module.
        deadline = time.monotonic()+900
        evidence, failures, pending = [], [], []
        for module in sorted((ROOT/"engine").iterdir()):
            paths = sorted(module.glob("test_*.py"))
            if (module/"tests").is_dir() and any((module/"tests").rglob("test_*.py")):
                paths.append(module/"tests")
            if not paths and module.name == "alfven_antenna" and not (module/"REPORT.md").exists():
                pending.append("R3a pytest suite pending.")
                continue
            if not paths and not any((module/file).exists() for file in ("REPORT.md", "model.py", "make_diagrams.py")):
                continue
            try:
                require(paths, f"Missing pytest suite in {module.name}")
                remaining = deadline-time.monotonic()
                require(remaining > 0, "15-minute engine pytest deadline exceeded.")
                evidence.append(f"{module.name} {self.pytest(paths, remaining)}")
            except (ValueError, subprocess.TimeoutExpired) as exc:
                failures.append(f"{module.name} {exc}")
        require(evidence or failures, "No engine suites discovered.")
        return ("FAIL" if failures else "WARN" if pending else "PASS", ". ".join(failures+evidence+pending))

    def run(self):
        review1127.evaluate(self, Q)
        for name, action in (
            ("Statite / independent geometry, thrust, acceleration and temperature", self.statite),
            ("Statite / flight hover loading", self.hover_loading),
            ("Earth / brightening and L1 shade sizing", self.shade_sizing),
            ("Statite / constrained slope trade", self.slope_trade),
            ("Statite / commissioning support", self.deployment),
            ("Build / ten-Myr virgin ore budget", self.inventory),
            ("Engine / RF energy and supply bounds", self.rf_bounds),
            ("Engine / RF deposition geometry", self.rf_geometry),
            ("Cases / C ideal comparator", self.comparator),
            ("Planets / continuous step and ramp 30% margin caps", self.mission_caps),
            ("Planets / Alpha Cen clock and orbital screen", self.alpha),
            ("Planets / retention and Oort reference", self.retention),
            ("Logistics / launch, mass and transfer", self.logistics),
            ("Energy / production, replacement and payback", self.energy),
            ("Build / factory growth and replacement schedule", self.build_schedule),
            ("Rubric / DESIGN.md case naming", self.documentation),
            ("CAD / concept exports and renders", self.cad),
            ("Reproducibility / clean run_all.py with current DS-10 inputs", self.reproduce),
        ):
            self.check(name, action)
        self.check("Reproducibility / saved calculation at its recorded relay revision", self.reproduce, True)
        for name in ("tight", "relaxed"):
            self.check(f"Build / {name} ore commissioning feasibility", self.commissioning, name)
        for alias in self.keys["calculation_aliases"]:
            self.check(f"Units / {alias}", self.units, alias)
        for source, destinations in self.keys["interfaces"].items():
            self.check(f"Interface / {source}", self.interface, source, destinations)
        for name, row in yaml_file(HERE/"literature_bounds.yaml").items():
            self.check(f"Literature / {name}", self.literature, row)
        for name, row in yaml_file(HERE/"known_limits.yaml").items():
            self.results.append(dict(check=f"Model limit / {name}", status="KNOWN_LIMIT",
                                     message=f"{row['reason']} Closure criterion. {row['retire_when']}"))
        for topic in ("delivery", "concentration", "lift"):
            self.check(f"Sim / retired R {topic}", self.retired, topic)
        for name, action in (
            ("primary S has no lift dependency", self.passive),
            ("archived lifting mirror orbit", self.legacy_orbit),
            ("archived modular station credible faults", self.station_faults),
            ("organised traffic lanes", self.traffic),
            ("statite return, thrust and re-trace", self.statite_trace),
            ("N-body S polar comparison", self.nbody),
            ("S outer-cloud consequence", self.oort),
            ("S 30 and 50 AU retention", self.v3_retention),
            ("Earth brightening and shade residual", self.v3_brightening),
            ("commissioning film-life cross-check", self.v3_film),
            ("analytic validation suite", self.analytic_validation),
        ):
            self.check(f"Sim / {name}", action)
        for time in self.p["engine"]["report_times_Myr"]:
            self.check(f"Sim / S polar {time} Myr", self.v3_orbit, "S_polar", str(time))
        for name in ("S_alpha_cen", "R_RF_polar"):
            self.check(f"Sim / {name}", self.v3_orbit, name)
        for name, action, args, source in (
            ("baseline propulsion credit", self.rf_credit, (), self.keys["files"]["cases"]),
            ("DS-10 firm deliverable and photon benchmark", self.ds10, (), self.p["rf_lift"]["relay_interface"]),
            ("E1 laser", self.laser, (), "engine/lift_laser/out/summary.json"),
            ("atmos laser", self.atmosphere, (True,), "engine/atmos/out/step"),
            ("E2 RF", self.rf_lift, (), "engine/lift_em/out/results.json"),
            ("atmos RF", self.atmosphere, (False,), "engine/atmos/REPORT.md"),
            ("R2d Alfvén wind", self.alfven, (), "engine/alfven/out/results.json"),
            ("R3a antenna coupling", self.antenna, (), "engine/alfven_antenna/out/results.json"),
            ("E3 direct escape and hover station", self.hover_station, (), self.keys["files"]["station"]),
            ("E4 tug ring and hover comparator", self.tug_ring, (), "engine/tug/out/ledger.json"),
            ("six diagrams", self.diagrams, (), "engine/diagrams/out"),
            ("module pytest suites", self.engine_validation, (), "engine"),
        ):
            self.check(f"Engine loop / {name}", action, *args)
            if (ROOT/source).exists():
                self.results[-1]["source"] = source


def markdown_cell(value):
    return " ".join(value.splitlines()).replace("|", r"\|").replace("<", "&lt;").replace(">", "&gt;")


def main():
    suite = None
    try:
        suite = Suite()
        suite.run()
    except Exception as exc:
        failure = {"check": "Suite configuration", "status": "FAIL", "message": f"{type(exc).__name__}: {exc}"}
        results = [failure] if suite is None else [*suite.results, failure]
    else:
        results = suite.results
    counts = {status: sum(row["status"] == status for row in results) for status in STATUSES}
    summary = " / ".join(f"{n} {status}" for status, n in counts.items())
    output_dir = Path(os.environ.get("STELLAR_EVAL_OUTPUT_DIR", HERE))
    (output_dir / "results.json").write_text(json.dumps({"summary": counts, "checks": results},
                                                  indent=2, ensure_ascii=False) + "\n")
    lines = ["# Stellar-engine v3 evaluation", "", summary, "", "| Status | Check | Evidence |", "| --- | --- | --- |"]
    for row in results:
        if row["check"] == "Engine loop / baseline propulsion credit":
            lines.extend(["", "## Engine loop", "", "| Status | Check | Evidence |", "| --- | --- | --- |"])
        cells = [markdown_cell(row[key]) for key in ("status", "check", "message")]
        if "source" in row:
            source = ROOT/row["source"]
            cells[2] += f" [{source.name}]({os.path.relpath(source, output_dir)})"
        lines.append("| " + " | ".join(cells) + " |")
        if row["status"] in {"FAIL", "WARN"}:
            print(f"{row['status']} {row['check']} — {row['message']}")
    (output_dir / "results.md").write_text("\n".join(lines) + "\n")
    print(f"V3 evaluation completed with {len(results)} checks")
    for status in STATUSES:
        print(f"{status} checks {counts[status]}")
    print(f"Reports written to {output_dir / 'results.json'} and {output_dir / 'results.md'}")
    return int(counts["FAIL"] > 0)


if __name__ == "__main__":
    sys.exit(main())
