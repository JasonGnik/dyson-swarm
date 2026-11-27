"""Independent audit of the stellar-engine design snapshots."""
import ast
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import pint
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq
import trimesh
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
Q = pint.UnitRegistry().Quantity
REL = 2e-7
INTERFACE_REL = 1e-12
ESCAPE_REL = 0.003  # Configured planetary speeds are rounded.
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
        self.literature = yaml_file(HERE / "literature_bounds.yaml")
        self.parameter_text = (ROOT / "params.yaml").read_text()
        self.params = yaml.safe_load(self.parameter_text)
        self.data = {}
        for alias, path in self.keys["files"].items():
            self.check(f"Input / {path}", self.load, alias, path)
        self.constants = self.params["constants"]
        self.mirror = self.params["lifting_mirror"]
        self.statite = self.params["statite"]
        self.engine = self.params["engine"]
        self.industry = self.params["industry"]
        self.L = self.constant("L_sun_W", "W")
        self.GM = self.constant("GM_sun_m3_s2", "m^3/s^2")
        self.G = self.constant("G_m3_kg_s2", "m^3/kg/s^2")
        self.M = (self.GM / self.G).to("kg")
        self.R = self.constant("R_sun_m", "m")
        self.c = self.constant("c_m_s", "m/s")
        self.au = self.constant("AU_m", "m")
        self.sb = self.constant("sigma_SB", "W/m^2/K^4")
        self.speed = self.c * self.engine["primary_speed_over_c"]
        self.cap = min(self.engine["fuel_cap_solar_mass"], self.engine["helium_inventory_fraction"])
        self.binding = self.GM / self.R
        self.loading = (self.L / (2 * math.pi * self.c * self.GM)).to("g/m^2")
        self.r = self.engine["radius_AU"] * self.au
        self.lift = self.binding - self.GM / self.r
        self.mirror_r = self.mirror["radius_AU"] * self.au
        self.he_mass = Q(3 * self.constants["atom_He4_u"], "u")
        self.fusion_q = (self.he_mass - self.constant("atom_C12_u", "u")) * self.c**2

    def add(self, name, status, message):
        self.results.append({"check": name, "status": status, "message": message})

    def check(self, name, action, *args):
        try:
            result = action(*args)
            if isinstance(result, tuple):
                status, message = result
                require(status in STATUSES, f"Unknown result {status}")
            else:
                status, message = "PASS", result or f"Within tolerance ({REL:g} relative unless specified)"
        except Exception as exc:
            status, message = "FAIL", f"{type(exc).__name__}: {exc}"
        self.add(name, status, message)

    def load(self, alias, path):
        self.data[alias] = json.loads((ROOT / path).read_text())
        return "Loaded snapshot"

    def constant(self, name, unit):
        return Q(self.constants[name], unit)

    def reference(self, name):
        row = self.literature[name]
        return Q(row["value"], row["unit"])

    def fields(self, row, **expected):
        errors = []
        for name, value in expected.items():
            try:
                compare(row[name], value)
            except (KeyError, ValueError, pint.PintError) as exc:
                errors.append(f"{name}: {exc}")
        require(not errors, " | ".join(errors))

    def flux(self, radius):
        return self.L / (4 * math.pi * radius**2)

    def optical_factor(self, optics):
        return optics["reflectivity"] + optics["absorptance"] / 2

    def temperature(self, radius, optics):
        return (self.flux(radius) * optics["absorptance"] / (self.sb * optics["total_emissivity"]))**0.25

    def statite_solution(self, rim):
        s = self.statite
        fraction = math.sin(rim/2)**2
        photospheric_power = self.L/(1-s["reflectivity"]*fraction)
        radius = (photospheric_power*s["absorptance"] /
                  (4*math.pi*self.sb*s["total_emissivity"]*Q(s["temperature_limit_K"], "K")**4))**0.5
        irradiance = photospheric_power/(4*math.pi*radius**2)
        density = irradiance*(1+s["reflectivity"])*radius**2/(self.c*self.GM)
        clearance = math.pi/2-rim-math.radians(s["max_planet_inclination_deg"])-math.asin((self.R/radius).m_as(""))
        thrust = photospheric_power*math.sin(rim)**2/(4*self.c)
        return fraction, radius, density, Q(clearance, "radian"), thrust, photospheric_power

    def orbit(self, row, density):
        sigma = Q(density, "g/m^2")
        beta = (self.loading * self.optical_factor(self.mirror) / sigma).m_as("")
        require(beta < 1, f"No circular SRP orbit for beta={beta:g}")
        gravity = self.GM * (1 - beta)
        self.fields(row, areal_density=sigma, beta=beta,
                    mass=sigma * Q(self.mirror["side_m"], "m")**2,
                    period=2 * math.pi * (self.mirror_r**3 / gravity)**0.5,
                    circular_speed=(gravity / self.mirror_r)**0.5,
                    characteristic_acceleration=2 * self.optical_factor(self.mirror) *
                    self.flux(self.mirror_r) / (self.c * sigma))

    def mirrors(self):
        m = self.mirror
        s = self.statite
        rows = self.data["mirrors"]
        lifting = rows["lifting"]
        statite = rows["statite"]
        rim = parse(statite["rim"]).m_as("radian")
        fraction, radius, density, clearance, thrust, photospheric = self.statite_solution(rim)
        max_rim = math.radians(s["max_rim_deg"])
        bound(Q(rim, "radian"), Q(max_rim, "radian"), "Cap exceeds configured coverage")
        require(clearance.m >= -1e-12, "The cap blocks planet sightlines")
        if rim < max_rim - 1e-12:
            compare(clearance.m, 0)
        self.fields(rows, ideal_loading_limit=self.loading)
        actual_radius = parse(statite["radius"])
        incident_flux = photospheric/(4*math.pi*actual_radius**2)
        temperature = (incident_flux*s["absorptance"]/(self.sb*s["total_emissivity"]))**0.25
        photon_pressure = incident_flux*(1+s["reflectivity"])/self.c
        weight_per_area = parse(statite["areal_density"])*self.GM/actual_radius**2
        compare(photon_pressure, weight_per_area)
        self.fields(statite, radius=radius, areal_density=density, adjusted_loading_limit=density,
                    normal_incidence_beta=1.0, radial_force_fraction_for_hover=1.0,
                    temperature=temperature, recycling_gain=(photospheric/self.L).m_as(""),
                    gross_incidence=photospheric*fraction, sightline_clearance=clearance,
                    thrust=thrust, ideal_eq34_upper_bound=self.L*fraction/self.c)
        bound(temperature, Q(s["temperature_limit_K"], "K"), "Statite thermal limit exceeded")
        bound(parse(statite["foil_loading"]), density, "Foil exceeds total hover density")
        self.check("Mirrors / lifting orbit and sail acceleration", self.orbit, lifting, m["areal_density_g_m2"])
        for row, sigma in zip(lifting["sensitivity"], m["sensitivity_g_m2"], strict=True):
            self.check(f"Mirrors / orbit sensitivity {sigma} g/m²", self.orbit, row, sigma)
        area = Q(m["side_m"], "m")**2
        flux = self.flux(self.mirror_r)
        self.fields(lifting, radius=self.mirror_r, area=area, flux=flux,
                    adjusted_loading_limit=self.loading * self.optical_factor(m),
                    temperature=self.temperature(self.mirror_r, m),
                    reflected_power=flux * area * m["reflectivity"],
                    absorbed_power=flux * area * m["absorptance"])
        self.check("Mirrors / lifting orbit classification", self.orbit_flag, lifting)
        self.check("Mirrors / lifting material limit", self.material_limit)

    def orbit_flag(self, lifting):
        if parse(lifting["areal_density"]) > self.loading * self.optical_factor(self.mirror):
            description = (ROOT / "DESIGN.md").read_text()
            explicit = re.search(r"lifting mirrors? orbit\b|orbiting (?:thin[- ])?(?:lifting )?mirrors?\b",
                                 description, re.I)
            require(lifting.get("orbiting") is True or lifting.get("regime") == "orbiting" or explicit,
                    "Explicitly classify the lifting mirror as orbiting in the output or design")
            require(lifting.get("orbiting") is not False and lifting.get("regime", "orbiting") == "orbiting",
                    "Lifting mirror output contradicts its orbiting regime")
            return "Explicit orbit classification agrees with beta below unity and the circular period"

    def material_limit(self):
        require("temperature_limit_K" in self.mirror,
                "Specify a justified design temperature limit for the lifting mirror in params.yaml and verify margin")
        bound(self.temperature(self.mirror_r, self.mirror),
              Q(self.mirror["temperature_limit_K"], "K"), "Lifting mirror thermal limit exceeded")

    def active_engine(self, row, capture, delivery, eff, fusion_return):
        p = self.engine
        delivered = self.L * capture * delivery
        gross = parse(row["gross_lift"])
        helium = gross * p["helium_feed_fraction"]
        returned = gross - helium
        fraction = parse(row["helium_burn_fraction"]).m_as("")
        require(0 <= fraction <= 1, "Burned fraction outside [0, 1]")
        ash = helium - helium * self.fusion_q / (self.he_mass * self.c**2) if fusion_return else helium

        def jet(flow, field):
            speed = parse(row[field])
            beta = (speed/self.c).m_as("")
            inverse_gamma = math.sqrt(1-beta**2)
            momentum = flow*speed/inverse_gamma
            kinetic = momentum*speed/(1+inverse_gamma)
            return momentum, kinetic

        thrust, primary = jet(ash, "primary_speed")
        back, counter = jet(returned, "return_speed")
        if not fusion_return:
            compare(thrust, helium*self.speed)
        dry = Q(sum(p["hardware_mass_kg"].values()), "kg")
        weight = dry * self.GM / self.r**2
        compare(back, thrust + weight)
        compare(back - weight, thrust)
        require(back > returned * self.reference("caplan_return_speed") * self.c,
                "Return jet should exceed the published speed")
        self.fields(row, station_mass=dry, gravity_on_station=weight,
                    station_pull_on_sun=weight, sunward_jet_momentum=back,
                    thrust=thrust, mass_loss=helium, escaping_ash=ash, hydrogen_return=returned)
        fusion = helium * self.fusion_q/self.he_mass * fraction
        directed = primary + counter if fusion_return else primary
        power_limit = fusion * p["fusion_to_jet_efficiency"]
        bound(directed, power_limit, "Jet kinetic power exceeds directed fusion allowance")
        compare(directed, power_limit)
        if fusion_return:
            compare(fraction, 1)
        solar_return = counter if not fusion_return else Q(0, "W")
        compare(gross*self.binding/eff + solar_return, delivered)
        waste = fusion - directed
        flux = p["radiator_faces"] * p["radiator_emissivity"] * self.sb * Q(p["radiator_K"], "K")**4
        area = waste/flux
        mass = area * Q(p["radiator_kg_m2"], "kg/m^2")
        self.fields(row, captured_power=self.L*capture, delivered=delivered, lift_work=gross*self.binding,
                    primary_kinetic=primary, return_kinetic=counter, fusion_power=fusion, waste_heat=waste,
                    solar_return_power=solar_return, radiator_area=area, radiator_mass=mass,
                    station_and_radiators_mass=dry+mass)
        require(row["radiator_support"] == p["radiator_support"] == "independent",
                "Hover balance requires independently supported radiators")

    def engine_checks(self):
        rows = self.data["engine"]
        p, m = self.engine, self.mirror
        capture = p["realistic_capture"]
        delivery = m["reflectivity"] * m["intercept"]
        ideal = p["ideal_lift_efficiency"]
        for name, source, optics, eff, fusion_return in (
            ("R", capture, delivery, p["lift_efficiency"], True),
            ("R0", capture, delivery, p["lift_efficiency"], False),
            ("R ideal", capture, 1, ideal, True),
            ("R0 ideal", capture, 1, ideal, False),
            ("C corrected", 1, 1, ideal, False),
        ):
            key = self.keys["engine_checks"][name]
            self.check(f"Engine / {name} fusion, hover, solar and heat budgets",
                       self.active_engine, rows[key], source, optics, eff, fusion_return)
        sensitivity = rows["realistic_lift_sensitivity"]
        require(set(sensitivity) == {str(eff) for eff in p["lift_efficiency_sensitivity"]},
                "Lift-efficiency sensitivity cases differ from params.yaml")
        for eff, row in sensitivity.items():
            self.check(f"Engine / lift efficiency {eff} budgets",
                       self.active_engine, row, capture, delivery, float(eff), True)
        self.fields(rows, lift_to_station=self.lift, lift_to_infinity=self.binding,
                    triple_alpha_energy=self.fusion_q.to("MeV"), energy_per_helium_mass=self.fusion_q / self.he_mass,
                    primary_speed=self.speed)
        ceiling = rows["published_ceiling"]
        require("unclosed" in ceiling["status"].lower(), "Label the published ceiling as unclosed")
        ideal_loss = self.L/self.binding
        self.fields(ceiling, captured_power=self.L, lift_work=self.L, gross_lift=ideal_loss,
                    mass_loss=ideal_loss, thrust=ideal_loss*self.speed)

    def scenario(self, case, ideal=False):
        if case == "S":
            rim = parse(self.data["mirrors"]["statite"]["rim"]).m_as("radian")
            fraction, radius, density, _, thrust, photospheric = self.statite_solution(rim)
            optics = dict(self.statite, areal_density_g_m2=density.m_as("g/m^2"),
                          incidence_gain=(photospheric/self.L).m_as(""))
            return fraction, radius, optics, Q(0, "kg/s"), Q(0, "kg/s"), thrust
        key = self.keys["engine_checks"][f"{case} ideal"] if ideal else self.keys["case_sources"][case]
        row = self.data["engine"][key]
        fraction = (parse(row["captured_power"])/self.L).m_as("")
        return fraction, self.mirror_r, self.mirror, *(parse(row[field]) for field in ("gross_lift", "mass_loss", "thrust"))

    def case_budget(self, case, row, ideal=False):
        fraction, radius, optics, gross, loss, thrust = self.scenario(case, ideal)
        area = 4 * math.pi * radius**2 * fraction
        mass = area * Q(optics["areal_density_g_m2"], "g/m^2")
        self.fields(row, captured_fraction=fraction, sphere_area_fraction=fraction,
                    captured_power=self.L * fraction, radius=radius, mirror_area=area, mirror_mass=mass.to("kg"),
                    temperature=self.temperature(radius, optics)*optics.get("incidence_gain", 1)**0.25,
                    gross_lift=gross, mass_loss=loss,
                    thrust=thrust, acceleration=thrust / self.M,
                    solar_masses_per_year=(loss * Q(1, "yr") / self.M).m_as(""))
        for name, key in (("Mercury", "M_mercury_kg"), ("Moon", "M_moon_kg"), ("main_belt", "M_main_belt_kg")):
            compare(row["body_mass_fractions"][name], (mass / self.constant(key, "kg")).m_as(""))
        if case in self.keys["case_sources"]:
            source = self.data["engine"][self.keys["engine_checks"][f"{case} ideal"] if ideal
                                         else self.keys["case_sources"][case]]
            for field in ("captured_power", "gross_lift", "mass_loss", "thrust"):
                compare(row[field], parse(source[field]), rel=INTERFACE_REL)

    def motion(self, case, row, ideal=False):
        *_, loss, thrust = self.scenario(case, ideal)
        rate = (loss / self.M).m_as("1/s")
        share = 0
        if case in ("R0", "C_corrected"):
            key = self.keys["engine_checks"][f"{case} ideal"] if ideal else self.keys["case_sources"][case]
            engine = self.data["engine"][key]
            share = (parse(engine["solar_return_power"])/parse(engine["delivered"])).m_as("")
        exponent = self.engine["luminosity_mass_exponent"]

        def clock(x):
            # Integrate reciprocal flow analytically using the two power laws.
            def integral(power):
                return -math.expm1(power*math.log(x))/power if power else -math.log(x)

            return ((1-share)*integral(2-self.engine["radius_mass_exponent"]-exponent)
                    + share*integral(1-exponent))/rate

        cutoff = clock(1-self.cap) if rate else math.inf
        if rate:
            compare(row["fuel_cap_time"], Q(cutoff, "s"))
            compare(row["luminosity_change_at_fuel_cap"], (1-self.cap)**exponent-1)
        else:
            require(row["fuel_cap_time"] is None and row["luminosity_change_at_fuel_cap"] is None,
                    "A passive cap has no exhaust fuel cutoff")
        horizon = set(self.engine["report_times_Myr"]) | {self.params["planets"]["mission_burn_Myr"]}
        require(set(row["trajectory_Myr"]) == {str(t) for t in horizon}, "Horizon keys differ from params.yaml")
        orbital_speed = (self.GM/(self.constants["earth_radius_AU"]*self.au))**0.5
        for time in horizon:
            seconds = Q(time, "Myr").m_as("s")
            active = min(cutoff, seconds)
            sampled = row["trajectory_Myr"][str(time)]
            if rate:
                remaining = brentq(lambda x: clock(x)-active, 1-self.cap, 1, xtol=1e-15)
                exhaust = (thrust/loss).m_as("m/s")
                dv = -exhaust*math.log(remaining)
                distance = exhaust*quad(lambda x: (seconds-clock(x))/x, remaining, 1)[0]
                phase_dv = exhaust*(1/remaining-1)
            else:
                remaining = 1
                dv = (thrust/self.M).m_as("m/s^2")*seconds
                distance = dv*seconds/2
                phase_dv = dv
            self.fields(sampled, dv=Q(dv, "m/s"), displacement=Q(distance, "m"), burn_time=Q(active, "s"),
                        stark_phase=(1.5*Q(phase_dv, "m/s")/orbital_speed).m_as(""),
                        remaining_solar_mass_fraction=remaining,
                        luminosity_change_fraction=remaining**exponent-1)

    def cases(self):
        rows = self.data["cases"]
        compare(rows["effective_cap_solar_mass_fraction"], self.cap)
        require(set(rows["cases"]) == {"S", *self.keys["case_sources"]}, "Unexpected or missing design case")
        for case, row in rows["cases"].items():
            self.check(f"Cases / {case} aperture, mass and thrust", self.case_budget, case, row)
            self.check(f"Cases / {case} fuel and kinematics", self.motion, case, row)
        require(set(rows["ideal_lift_cases"]) == {"R", "R0"}, "Missing ideal comparison")
        for case, row in rows["ideal_lift_cases"].items():
            self.check(f"Cases / {case} ideal aperture, mass and thrust", self.case_budget, case, row, True)
            self.check(f"Cases / {case} ideal fuel and kinematics", self.motion, case, row, True)
        upper = rows["ideal_BC_Eq34_upper_bound"]
        fraction, *_, thrust = self.scenario("S")
        ideal_thrust = self.L*fraction/self.c
        self.fields(upper, thrust=ideal_thrust, acceleration=ideal_thrust/self.M)
        require(thrust < ideal_thrust, "Lossy hardware must sit below ideal Eq. 34")
        for time, point in upper["trajectory_Myr"].items():
            self.fields(point, displacement=ideal_thrust/self.M*Q(float(time), "Myr")**2/2)
        for name, factor in (("BC_hemisphere", 1/2), ("Caplan_parabolic", 2/3), ("integrated_parabolic_bound", 3/4)):
            thrust = factor * self.L / self.c
            self.fields(rows["ideal_passive_comparisons"][name], thrust=thrust, acceleration=thrust/self.M)
        require("straight-line" in rows["model"].lower() and "ignores the galactic potential" in rows["model"].lower(),
                "Label the displacement model as straight-line and ignoring the Galactic potential")

    def planets(self):
        r = self.constant("earth_radius_AU", "") * self.au
        gravity = self.GM / r**2
        capture = self.engine["realistic_capture"]
        row = self.data["planets"]
        self.fields(row, earth_solar_gravity=gravity, opaque_equatorial_band_half_width=Q(math.asin(capture), "rad"),
                    solar_disk_ray_spread_at_band=Q(math.asin((self.R * (1 - self.mirror_r/r) / self.mirror_r).m_as("")), "rad"),
                    isotropic_random_blocked_same_aperture=-math.expm1(-capture),
                    isotropic_aperture_over_sphere_for_target=-math.log1p(-capture))
        for name, value in row["acceleration_over_earth_solar_gravity"].items():
            compare(value, (self.scenario(name)[-1] / self.M / gravity).m_as(""))

    def earth_screen(self):
        p = self.params["planets"]
        row = self.data["planets"]
        mission = str(p["mission_burn_Myr"])
        compare(row["earth_max_delta_e"], p["earth_max_delta_e"])
        baseline = row["eccentricity_baseline"]
        ideal = row["eccentricity_ideal_lift"]
        limit = p["earth_max_delta_e"]
        e0 = p["earth_initial_eccentricity"]
        gravity = parse(row["earth_solar_gravity"])
        orbital_speed = (gravity * (self.constants["earth_radius_AU"]*self.au))**0.5
        frequency = Q(p["earth_g3_arcsec_per_yr"], "arcsecond/year").m_as("radian/s")
        for group, cases in ((baseline, self.data["cases"]["cases"]),
                             (ideal, self.data["cases"]["ideal_lift_cases"])):
            for case, horizons in group.items():
                for time, directions in horizons.items():
                    motion = cases[case]["trajectory_Myr"][time]
                    phase = motion["stark_phase"]
                    duration = parse(motion["burn_time"]).m_as("s")
                    a = parse(cases[case]["acceleration"])
                    ratio = (a/gravity).m_as("") / motion["remaining_solar_mass_fraction"]**3
                    short = p["short_period_allowance_factor"] * ratio * (e0 + ratio)
                    for direction, latitude_key in (("configured", "thrust_latitude_deg"),
                                                     ("in_plane", "in_plane_latitude_deg"),
                                                     ("alpha_cen", "alpha_cen_latitude_deg")):
                        result = directions[direction]
                        compare(result["latitude"], Q(p[latitude_key], "degree"))
                        beta = Q(p[latitude_key], "degree").m_as("radian")
                        projection = round(abs(math.cos(beta)), 15)
                        amplitude = math.sqrt(1-e0**2)*projection
                        maximum_angle = math.pi/2 + math.atan2(e0, amplitude) if projection else math.pi/2
                        angle = min(phase, maximum_angle)
                        expected = 2*e0*math.sin(angle/2)**2 + amplitude*math.sin(angle) + short
                        compare(result["delta_e"], expected)
                        require(result["passes"] == (expected < limit), "Incorrect strict Earth verdict")
                        # A rotating eccentricity vector integrates a constant in-plane drive
                        # to a chord, with its maximum reached at half a precession cycle.
                        drive = (1.5*a/orbital_speed).m_as("1/s")*projection
                        response_time = min(duration, math.pi/frequency)
                        chord = abs(complex(math.cos(frequency*response_time)-1,
                                            math.sin(frequency*response_time)))
                        g3_expected = drive*chord/frequency + short if projection else expected
                        compare(result["g3_delta_e"], g3_expected)
                        require(result["g3_passes"] == (result["g3_delta_e"] < limit), "Incorrect g3 verdict")
        for case, horizons in baseline.items():
            require(row["mission_pass"][case] == horizons[mission]["configured"]["passes"],
                    f"Mission verdict disagrees with configured direction for {case}")
        require(baseline["R"][mission]["configured"]["passes"] and ideal["R"][mission]["configured"]["passes"],
                "Primary burn fails Earth screen")
        for direction in ("in_plane", "alpha_cen"):
            result = baseline["R"][mission][direction]
            require(not result["passes"] and result["g3_passes"], f"Direction dependency lost for {direction}")
        require(row["primary_direction_constraint_flagged"], "Primary direction constraint missing")
        require(not baseline["C"][mission]["configured"]["passes"], "Case C must fail the Earth screen")

    def retention(self):
        settings = self.params["planets"]["retention"]
        record = self.data["planets"]["retention"]
        primary = settings["primary_case"]
        require(primary == "R", "Primary retention case must be R")
        require(set(record["cases"]) == {"R", "R0", "S", "C"}, "Missing retention case")
        groups = [(case, 1, row) for case, row in record["cases"].items()]
        groups.append((primary, settings["gentle_thrust_fraction"], record["gentler_primary"]))
        for case, fraction, row in groups:
            acceleration = fraction*self.scenario(case)[-1]/self.M
            saddle = (self.GM/acceleration)**0.5
            burn = Q(self.params["planets"]["mission_burn_Myr"]/fraction, "Myr")
            self.fields(row, nominal_initial_acceleration=acceleration, saddle=saddle,
                        initial_closed_lobe_radius=saddle/4, commanded_burn=burn,
                        ramp=Q(settings["ramp_Myr"]/fraction, "Myr"),
                        coast=Q(settings["coast_Myr"], "Myr"))
            samples = row["samples"]
            require([sample["initial_radius_AU"] for sample in samples] == sorted(settings["radii_AU"]),
                    "Missing or unordered retention samples")
            for sample in samples:
                radius = parse(sample["final_distance"])
                escape = (2*self.GM*sample["remaining_mass_fraction"]/radius)**0.5
                compare(sample["final_escape_speed"], escape)
                require(sample["bound"] == (parse(sample["final_speed"]) < escape),
                        "Incorrect post-coast binding verdict")
            lost = next((i for i, sample in enumerate(samples) if not sample["bound"]), len(samples))
            require(row["last_contiguous_bound_sample_AU"] ==
                    (samples[lost-1]["initial_radius_AU"] if lost else None), "Wrong lower boundary")
            require(row["first_lost_sample_AU"] ==
                    (samples[lost]["initial_radius_AU"] if lost < len(samples) else None),
                    "Wrong upper boundary")
        row = record["cases"][primary]
        required = settings["required_outer_AU"]
        require(any(s["initial_radius_AU"] == required for s in row["samples"]), "No Kuiper edge test")
        require(all(s["bound"] for s in row["samples"] if s["initial_radius_AU"] <= required),
                "Primary case loses a required orbit")
        require(parse(row["initial_closed_lobe_radius"]) > required*self.au,
                "Required region lies outside the initial closed lobe")
        require(not row["samples"][-1]["bound"] and row["first_lost_sample_AU"] > required,
                "Expected outer-cloud loss was not quantified")
        require(record["gentler_primary"]["last_contiguous_bound_sample_AU"] >=
                row["last_contiguous_bound_sample_AU"], "Gentler option reduces retained extent")
        design = (ROOT / "DESIGN.md").read_text()
        require(record["requirement"] == settings["required_population"] and record["requirement"] in design,
                "Missing documented mission retention population")
        require(record["outer_cloud_disposition"] == settings["outer_cloud_disposition"] and
                record["outer_cloud_disposition"] in design, "Missing declared Oort loss")
        require(str(row["first_lost_sample_AU"]) in design and str(row["samples"][-1]["initial_radius_AU"]) in design,
                "Missing quantitative primary Oort loss")
        # Independently integrate the requirement edge and review counterexample
        # in Cartesian coordinates and AU/yr. R has a fusion-funded return.
        burn = Q(self.params["planets"]["mission_burn_Myr"], "Myr").m_as("yr")
        ramp = Q(settings["ramp_Myr"], "Myr").m_as("yr")
        coast = Q(settings["coast_Myr"], "Myr").m_as("yr")
        *_, loss, thrust = self.scenario(primary)
        a = (thrust/self.M).m_as("au/yr^2")
        rate = (loss/self.M).m_as("1/yr")
        gm = self.GM.m_as("au^3/yr^2")
        power = self.engine["luminosity_mass_exponent"]+self.engine["radius_mass_exponent"]-1
        duty_time = burn-ramp/2
        cap_duty = -math.expm1((1-power)*math.log1p(-self.cap))/((1-power)*rate) if power != 1 else (
            -math.log1p(-self.cap)/rate)
        require(duty_time < cap_duty, "Primary retention history hits the fuel cutoff")

        def integrate(sample):
            radius = sample["initial_radius_AU"]

            def derivative(t, state, throttle):
                x, y, z, vx, vy, vz = state
                duty = t*t/(2*ramp) if t < ramp else min(t-ramp/2, duty_time)
                mass = ((1+(power-1)*rate*duty)**(1/(1-power)) if power != 1 else
                        math.exp(-rate*duty))
                gravity = -gm*mass/math.hypot(x, y, z)**3
                return vx, vy, vz, gravity*x, gravity*y, gravity*z-a*throttle(t)*mass**(power-1)

            state = (radius, 0, 0, 0, math.sqrt(gm/radius), 0)
            intervals = ((0, ramp, lambda t: t/ramp), (ramp, burn, lambda t: 1),
                         (burn, burn+coast, lambda t: 0))
            for start, stop, throttle in intervals:
                if stop > start:
                    solution = solve_ivp(derivative, (start, stop), state, args=(throttle,),
                                         method="DOP853", rtol=5e-10, atol=1e-12)
                    require(solution.success, solution.message)
                    state = solution.y[:, -1]
            compare(sample["final_distance"], Q(math.hypot(*state[:3]), "au"), rel=5e-5)
            compare(sample["final_speed"], Q(math.hypot(*state[3:]), "au/yr"), rel=5e-5)

        for sample in row["samples"]:
            if sample["initial_radius_AU"] in (required, row["samples"][-1]["initial_radius_AU"]):
                integrate(sample)
        return f"R retains sampled required orbits through {required:g} AU; first tested loss at {row['first_lost_sample_AU']:g} AU"

    def escape(self, body):
        radius = self.reference("moon_mean_radius") if body == "moon" else self.constant("R_mercury_m", "m")
        return (2 * self.G * self.constant(f"M_{body}_kg", "kg") / radius)**0.5

    def launch(self, body, row):
        speed = parse(row["escape_speed"])
        configured = self.constant(f"{body}_escape_km_s", "km/s")
        compare(speed, configured, rel=INTERFACE_REL)
        escape = self.escape(body).to("km/s")
        compare(speed, escape, rel=ESCAPE_REL)
        efficiency = self.industry["mass_driver_efficiency"]
        kinetic = configured**2 / 2
        self.fields(row, kinetic=kinetic, electrical=kinetic/efficiency)
        compare(row["kinetic"], escape**2/2, rel=2 * ESCAPE_REL)
        compare(row["electrical"], escape**2/(2 * efficiency), rel=2 * ESCAPE_REL)

    def transfer(self, row, start, end):
        axis = (start + end) / 2
        # Ratios of transfer speeds to the local circular speed at each apsis.
        departure = (self.GM/start)**0.5 * abs((end/axis).m_as("")**0.5 - 1)
        arrival = (self.GM/end)**0.5 * abs((start/axis).m_as("")**0.5 - 1)
        sigma = Q(self.mirror["areal_density_g_m2"], "g/m^2")
        sail = (2 * self.optical_factor(self.mirror) * self.flux(max(start, end)) /
                (self.c * sigma)) * self.industry["sail_tangential_fraction"]
        self.fields(row, departure=departure, arrival=arrival, delta_v=departure+arrival,
                    hohmann_coast=math.pi * (axis**3/self.GM)**0.5, sail_tangential_acceleration=sail)

    def logistics(self):
        rows = self.data["logistics"]
        p = self.industry
        earth = self.constants["earth_radius_AU"] * self.au
        mercury = self.constants["a_mercury_AU"] * self.au
        self.check("Logistics / Moon escape and launch energy", self.launch, "moon", rows["lunar_driver"])
        self.check("Logistics / Mercury escape and launch energy", self.launch, "mercury", rows["mercury_driver"])
        self.check("Logistics / Earth–Mercury Hohmann and sail", self.transfer, rows["earth_to_mercury"], earth, mercury)
        self.check("Logistics / Mercury–swarm Hohmann and sail", self.transfer, rows["mercury_to_swarm"], mercury, self.mirror_r)
        compare(rows["baseline_lunar_payload_flights"], math.ceil(p["seed_kg"]/p["lunar_payload_kg"]))
        usable = p["lunar_payload_kg"]*p["lunar_payload_derate"]
        self.fields(rows, derated_lunar_payload_allowance=Q(usable, "kg"),
                    derated_lunar_payload_flights=math.ceil(p["seed_kg"]/usable))
        for row, seed in zip(rows["lunar_payload_flight_sensitivity"], p["seed_sensitivity_kg"], strict=True):
            self.fields(row, seed=Q(seed, "kg"), flights=math.ceil(seed/p["lunar_payload_kg"]), derated_flights=math.ceil(seed/usable))
        return "Starship landed payload counts use the modeled refilled payload allowance"

    def payoff(self, row, build, power, lifetime):
        credit = power * lifetime
        bound(build, credit, "Lifetime delivered energy is below build energy")
        self.fields(row, power_per_mass=power, lifetime_energy=credit, eroi=credit/build, payback=build/power)

    def energy(self):
        m, p = self.mirror, self.industry
        rows = self.data["energy"]
        inputs = {key: Q(value, "MJ/kg") for key, value in p["build_energy_MJ_kg"].items()}
        inputs["launch"] = self.constant("mercury_escape_km_s", "km/s")**2 / (2 * p["mass_driver_efficiency"])
        require(set(inputs) == set(rows["inputs"]), "Missing or unexpected build-energy terms")
        self.fields(rows["inputs"], **inputs)
        build = sum(inputs.values()).to("MJ/kg")
        compare(rows["total_build"], build)
        reflected = (self.flux(self.mirror_r) / Q(m["areal_density_g_m2"], "g/m^2") *
                     m["reflectivity"] * p["availability"]).to("W/kg")
        lifetime = Q(p["mirror_life_yr"], "yr")
        powers = {"reflected": reflected,
                  "hotspot": reflected * (1 - p["factory_beam_share"]) * m["intercept"],
                  "factory": reflected * p["factory_beam_share"] * p["factory_intercept"] * p["factory_conversion"]}
        for name, power in powers.items():
            self.check(f"Payback / {name} lifetime balance", self.payoff, rows[name], build, power, lifetime)
        compare(rows["inputs"]["launch"], parse(self.data["logistics"]["mercury_driver"]["electrical"]), rel=INTERFACE_REL)
        return "Build inputs reconcile with params.yaml and Mercury launch energy"

    def assumption(self):
        require(re.search(r"doubling time[^\n]*speculative assumption", (ROOT/"notes/07_build.md").read_text(), re.I),
                "Identify the doubling-time assumption in notes/07_build.md")
        require(re.search(r"^ +doubling_time_yr:.*#.*(?:assum|unverified)|"
                          r"^ *#.*(?:assum|unverified).*\n +doubling_time_yr:",
                          self.parameter_text, re.I | re.M),
                "Label industry.doubling_time_yr in params.yaml as a speculative assumption")

    def build_schedule(self, rows, doubling):
        p = self.industry
        seed = Q(p["seed_kg"], "kg")
        growth = math.log(2)/Q(doubling, "yr")
        lifetime = Q(p["mirror_life_yr"], "yr")
        scale = seed * Q(p["specific_throughput_per_yr"], "1/yr") / growth
        targets = {}
        for case in ("S", *self.keys["case_sources"]):
            fraction, radius, optics, *_ = self.scenario(case)
            targets[case] = (4 * math.pi * radius**2 * fraction * Q(optics["areal_density_g_m2"], "g/m^2"), True)
        for case in ("R", "R0", "C_corrected"):
            # Station schedules take the reported station mass, audited by engine closure.
            station = self.data["engine"][self.keys["case_sources"][case]]
            targets[f"{case}_station"] = (parse(station["station_and_radiators_mass"]), False)
        require(set(rows) == set(targets), "Build targets differ from the stellar-engine case map")
        for case, (mass, replace) in targets.items():
            row = rows[case]
            first = math.log1p((mass/scale).m_as(""))/growth
            completion = first
            if replace:
                # Integrate active stock analytically over only the latest lifetime.
                if first > lifetime:
                    completion = math.log((mass/scale).m_as("") /
                                          (-math.expm1(-(growth*lifetime).m_as(""))))/growth
                compare(row["with_replacement"], completion)
            else:
                require(row["with_replacement"] is None, f"{case} is a one-off station")
            factory = seed * 2**(completion / Q(doubling, "yr")).m_as("")
            self.fields(row, first_pass=first, factory_at_completion=factory,
                        cumulative_output=scale * (factory/seed - 1),
                        factory_imports=(factory-seed) * (1 - p["factory_mass_closure"]),
                        linear_first_pass=mass / (seed * Q(p["specific_throughput_per_yr"], "1/yr")))

    def build(self):
        rows = self.data["build"]
        p = self.industry
        self.check("Build / doubling time labeled speculative", self.assumption)
        self.check("Build / baseline mass-ratio schedule", self.build_schedule, rows["baseline"], p["doubling_time_yr"])
        require(set(rows["doubling_sensitivity"]) == {str(dt) for dt in p["doubling_sensitivity_yr"]},
                "Doubling sensitivities differ from params.yaml")
        for dt, row in rows["doubling_sensitivity"].items():
            self.check(f"Build / {dt} yr mass-ratio schedule", self.build_schedule, row, float(dt))
        limits = p["commissioning_sensitivity"]
        candidates = rows["commissioning_sensitivity"]
        target = parse(self.data["cases"]["cases"]["R"]["mirror_mass"])/p["availability"]
        for label, multiplier in (("tight_ore", 1), ("relaxed_ore", limits["relaxed_mirror_ore_multiplier"])):
            row = candidates[label]
            cap = Q(float(limits["max_mirror_ore_kg_s"])*multiplier*p["mirror_recovery"], "kg/s")
            stock = cap*Q(p["mirror_life_yr"], "yr")
            self.fields(row, max_active_mirror_stock=stock, finished_output_cap=cap,
                        availability_adjusted_target=target)
            if stock < target:
                require(row["commissioned"] is None, "Stock below target cannot commission")
            else:
                ready = parse(row["mirror_inventory_ready"])
                require(ready > parse(row["station_mass_equivalent_complete"]), "Inventory precedes station")
                compare(row["commissioned"], ready+Q(limits["checkout_yr"], "yr"))
        return "Build schedule coverage matches the configured sensitivities"

    def units(self, alias):
        def scan(value, path):
            if isinstance(value, dict):
                if "value" in value or "unit" in value:
                    try:
                        parse(value).to_base_units()
                    except Exception as exc:
                        raise ValueError(f"{path}: {exc}") from exc
                    return 1
                return sum(scan(item, f"{path}.{key}") for key, item in value.items())
            if isinstance(value, list):
                return sum(scan(item, f"{path}[{index}]") for index, item in enumerate(value))
            if type(value) is float:
                require(math.isfinite(value), f"{path}: nonfinite number")
            return 0

        count = scan(self.data[alias], alias)
        return f"Parsed {count} tagged quantities. CAD numeric fields carry units in their keys"

    def interface(self, path, spec):
        unit, *locations = spec
        expected = Q(at(self.params, path), unit)
        for location in locations:
            actual = at(self.data, location)
            if not isinstance(actual, dict):  # Explicit unit in the CAD field name or mapping.
                actual = Q(actual, unit)
            compare(actual, expected, rel=INTERFACE_REL)

    def cad_interfaces(self):
        mirror = self.data["mirror_cad"]
        station = self.data["station_cad"]
        for model, row, unit in (("mirror", mirror, "m"), ("engine_station", station, "km")):
            for key, value in self.params["cad"][model].items():
                if key.endswith(f"_{unit}"):
                    compare(row[f"dimensions_{unit}"][key.removesuffix(f"_{unit}")], value, rel=INTERFACE_REL)
        optical = self.data["mirrors"]["lifting"]
        engine = self.data["engine"]["realistic"]
        for actual, expected, unit in (
            (mirror["film_area_m2"], optical["area"], "m^2"),
            (mirror["film_mass_kg"], optical["mass"], "kg"),
            (mirror["dimensions_m"]["pv_side"]**2, optical["pv_area"], "m^2"),
            (station["radiator"]["waste_heat_W"], engine["waste_heat"], "W"),
            (station["radiator"]["required_footprint_m2"], engine["radiator_area"], "m^2"),
        ):
            compare(Q(actual, unit), parse(expected), rel=INTERFACE_REL)
        density = Q(self.params["cad"]["mirror"]["film_density_kg_m3"], "kg/m^3")
        compare(Q(mirror["assumed_film_density_kg_m3"], "kg/m^3"), density, rel=INTERFACE_REL)
        compare(Q(mirror["film_true_equivalent_thickness_um"], "um"),
                Q(self.mirror["areal_density_g_m2"], "g/m^2")/density, rel=INTERFACE_REL)

    def literals(self, path):
        # Search executable numeric tokens, ignoring comments and string literals.
        # Small integers and simple fractions overlap formula coefficients. Match
        # those only in plain assignments/arguments whose names resemble parameters.
        def numbers(mapping, prefix=""):
            for key, value in mapping.items():
                name = f"{prefix}.{key}" if prefix else key
                if isinstance(value, dict):
                    yield from numbers(value, name)
                elif type(value) in (int, float):
                    yield name, value
                elif isinstance(value, list):
                    for item in value:
                        if type(item) in (int, float):
                            yield name, item

        params = list(numbers(self.params))
        tree = ast.parse(path.read_text())
        hits = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and type(node.value) in (int, float) and abs(node.value) >= 100:
                for key, value in params:
                    if node.value == value:
                        hits.add(f"{path.name}:{node.lineno} {node.value:g} matches {key}")
            if not isinstance(node, (ast.Assign, ast.AnnAssign, ast.keyword)):
                continue
            names = ([ast.unparse(t) for t in node.targets] if isinstance(node, ast.Assign) else
                     [node.arg or ""] if isinstance(node, ast.keyword) else [ast.unparse(node.target)])
            expr = node.value
            literal = expr.args[0] if isinstance(expr, ast.Call) and expr.args else expr
            if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Mult):
                terms = (expr.left, expr.right)
                for unit, scalar in (terms, terms[::-1]):
                    if isinstance(unit, ast.Name) and unit.id == "AU" and isinstance(scalar, ast.Constant):
                        for key, value in params:
                            if key.endswith("_AU") and scalar.value == value:
                                hits.add(f"{path.name}:{node.lineno} {ast.unparse(expr)} matches {key}")
            if not isinstance(literal, ast.Constant) or type(literal.value) not in (int, float):
                continue
            for key, value in params:
                stem = re.sub(r"_(?:g_m2|kg_m2|kg_m3|m_s|kg|AU|km|m|W|K|yr)$", "", key.split(".")[-1])
                if literal.value == value and any(len(stem) >= 3 and stem.lower() in name.lower() for name in names):
                    hits.add(f"{path.name}:{node.lineno} {literal.value:g} matches {key}")
        return ("WARN", " | ".join(sorted(hits))) if hits else "No candidate hard-coded baseline literals found"

    def literature_bound(self, row):
        source = f"{row['basis']} {row['source']}"
        if "at" not in row:
            return f"Reference context only. {source}"
        lookup = {**self.data, "params": self.params,
                  "derived": {"solar_mass": self.M, "solar_escape": (2*self.binding)**0.5}}
        actual = at(lookup, row["at"])
        if isinstance(actual, dict):
            actual = parse(actual)
        number = actual.m_as(row["unit"]) if isinstance(actual, pint.Quantity) else actual
        limits = float(row["min"]), float(row["max"])
        message = f"{number:.7g} {row['unit']} against [{limits[0]:g}, {limits[1]:g}]. {source}"
        return ("PASS" if limits[0] <= number <= limits[1] else row.get("severity", "FAIL"), message)

    def literature_context(self):
        historical = self.reference("shkadov_quoted")
        maximum = (self.L / (4 * self.c * self.M)).to("m/s^2")
        wind_upper = Q(float(self.literature["solar_wind"]["max"]), "kg/s")
        _, _, _, lift, *_ = self.scenario("R")
        ratio = (lift/wind_upper).m_as("")
        return ("WARN", f"Quoted Shkadov acceleration {historical:~.4g} exceeds the original formula's "
                f"maximum {maximum:~.4g}. Case R demands {ratio:.3g} times the upper natural-wind reference rate")

    def completeness(self, content):
        missing = [label for label, pattern in self.keys["rubric"].items()
                   if not re.search(pattern, content, re.I | re.M)]
        require(not missing, f"Add evidence for {', '.join(missing)}")
        return "All seven evidence signals present"

    def design_section(self, title):
        body = (ROOT / "DESIGN.md").read_text()
        parts = re.split(r"^##\s+([^\n]+)\n", body, flags=re.M)
        sections = dict(zip(parts[1::2], parts[2::2], strict=True))
        return self.completeness(sections[title])

    def cad(self, root, model):
        step = root / "cad" / f"{model}.step"
        stl = root / "cad" / f"{model}.stl"
        render = root / "cad" / f"{model}_render.png"
        for path in (step, stl, render):
            require(path.is_file() and path.stat().st_size > 0, f"Missing or empty {path.name}")
        with step.open("rb") as handle:
            require(handle.read(13) == b"ISO-10303-21;", f"Invalid STEP header in {step.name}")
        with render.open("rb") as handle:
            require(handle.read(8) == b"\x89PNG\r\n\x1a\n", f"Invalid PNG header in {render.name}")
        mesh = trimesh.load_mesh(stl)
        require(len(mesh.faces) > 0 and mesh.is_watertight and mesh.is_winding_consistent,
                f"{stl.name} is empty, open, or has inconsistent winding")
        return f"STEP and render present. STL has {len(mesh.faces)} watertight triangles with consistent winding"

    def reproduce(self):
        with tempfile.TemporaryDirectory(prefix=".stellar-eval-", dir=HERE) as directory:
            copy = Path(directory)
            shutil.copy2(ROOT / "params.yaml", copy)
            for subdir in ("calcs", "cad"):
                (copy / subdir).mkdir()
                for script in (ROOT / subdir).glob("*.py"):
                    shutil.copy2(script, copy / subdir)
            env = dict(os.environ, MPLBACKEND="Agg", PYTHONHASHSEED="0", SOURCE_DATE_EPOCH="0",
                       XDG_CACHE_HOME=str(copy / "cache"), TMPDIR=str(copy))
            run = subprocess.run([sys.executable, "calcs/run_all.py"], cwd=copy, env=env, text=True,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180)
            require(run.returncode == 0, "run_all.py failed: " + " ".join(run.stdout.splitlines()[-12:]))
            expected = {path for path in self.keys["files"].values() if path.startswith("calcs/out/")}
            rebuilt = {str(path.relative_to(copy)) for path in (copy/"calcs/out").glob("*.json")}
            require(rebuilt == expected, f"Calculation output filenames differ: {sorted(rebuilt ^ expected)}")
            changed = [path for alias, path in self.keys["files"].items()
                       if json.loads((copy/path).read_text()) != self.data[alias]]
            require(not changed, f"Clean build differs from saved JSON: {', '.join(changed)}")
            for model in ("mirror", "engine_station"):
                self.check(f"CAD / rebuilt {model}", self.cad, copy, model)
            return f"Clean run_all.py reproduced {len(rebuilt)} calculation JSONs and both CAD JSONs"

    def sim_snapshot(self, module):
        path = ROOT / self.keys["sim_files"][module]
        require(path.is_file(), f"Missing simulation snapshot {path.relative_to(ROOT)}. Run sim/{module}.py.")
        return json.loads(path.read_text())

    def sim_light(self):
        light = self.sim_snapshot("light_delivery")
        optics = self.mirror["intercept"] * self.mirror["reflectivity"]
        design_w = parse(self.data["engine"]["realistic"]["delivered"]).m_as("W")
        broad = light["radial_return_ratio_to_design_delivered_power"]
        aimed = light["patch_aimed_baseline_whole_sun_ratio_to_design_delivered_power"]
        status = "FAIL" if broad < 0.5 else "WARN" if broad < 1 else "PASS"
        return (status, f"Design optics product {optics:.3f}, {design_w:.4g} W delivered to the Sun. "
                f"Ray trace: broad radial return puts {broad:.3g}× design watts anywhere on the Sun; "
                f"patch-aimed flat facets {aimed:.3g}× (the rest misses the limb or is shadowed). "
                "Delivery onto the Sun is roughly as assumed only if the light is spread over a hemisphere.")

    def sim_concentration(self):
        light = self.sim_snapshot("light_delivery")
        bound = light["radiance_bound_W_m2"]
        cap = light["min_cap_radius_full_R_power_Rsun"]
        need = light["compact_cap_full_power_required_flux_over_radiance_bound"]
        spot = next(s for s in light["patch_aimed_baseline_spots"] if abs(s["spot_radius_over_R_sun"] - 0.1) < 1e-9)
        ratio = spot["delivered_W"] / light["design_delivered_W"]
        return ("FAIL", f"Passive optics using sunlight cannot add more than {bound:.3g} W/m² (radiance/etendue bound), "
                f"so full Case R power needs a cap of at least {cap:.2f} R_sun; a 0.1 R_sun hotspot would need {need:.3g}× the bound. "
                f"Flat-facet ray trace puts {ratio:.3g}× design watts into a 0.1 R_sun patch. The design's concentrated hotspot is not achievable.")

    def sim_lift(self):
        lift = self.sim_snapshot("hotspot_lift")
        assumption = self.engine["lift_efficiency"]
        upper = max(lift["photospheric_thermal_efficiency_range"])
        coronal = max(lift["ideal_direct_coronal_Parker_efficiency_range"])
        need = lift["conditions_for_design_efficiency_at_radiance_bound"][0]
        status = "FAIL" if max(upper, coronal) < 0.5 * assumption else "PASS"
        return (status, f"Quiet-Sun-prescription thermal lift efficiency up to {upper:.3g} ({upper / assumption:.3g}× the {assumption:g} assumed); "
                f"even 100% deposition at quiet-Sun base densities gives at most {coronal:.3g}. Reaching {assumption:g} needs >50% deposition "
                f"and a base density {need['base_density_over_quiet_high']:.3g}× quiet Sun. Screening model, not radiation-MHD.")

    def sim_mirror_orbit(self):
        mirror = self.sim_snapshot("mirror_dynamics")["lifting"]
        design = self.data["mirrors"]["lifting"]
        beta = design["beta"]
        period_s = parse(design["period"]).m_as("s")
        compare(mirror["beta"], beta, rel=1e-6)
        compare(mirror["period_s"], period_s, rel=1e-6)
        return (f"Beta {mirror['beta']:.10g} and period {mirror['period_s'] / 86400:.8g} d. "
                f"Sim/design ratios {mirror['beta'] / beta:.9f} and {mirror['period_s'] / period_s:.9f}.")

    def sim_swarm(self):
        encounters = self.sim_snapshot("mirror_dynamics")["encounters"]
        rate = encounters["sphere_simulated_rate_per_mirror_year"]
        distance_km = encounters["sphere_close_approach_distance_m"] / 1000
        return ("WARN" if rate > 1 else "PASS",
                f"{rate:.3g} close passes per mirror-year within {distance_km:.3f} km ({rate:.3g}× the rate threshold).")

    def sim_station(self):
        station = self.sim_snapshot("station_dynamics")["cases"]
        evidence, failed = [], False
        for name in ("R", "R0"):
            row = station[name]
            sc = row["scenarios"]
            balanced = sc["balanced"]["solar_acceleration_history"]["acceleration_m_s2"][-1][0]
            design = parse(self.data["cases"]["cases"][name]["acceleration"]).m_as("m/s^2")
            balanced = abs(balanced)  # frame +x points Sun->station; the Sun is pushed away from the station
            compare(balanced, design, rel=1e-6)
            out = sc["feed_interruption"]
            short = sc["short_feed_interruption"]
            failed |= not out["recovered_under_power_cap"]
            evidence.append(f"{name}: balanced solar acceleration sim/design {balanced / design:.9f}; with return-jet power capped at the nominal "
                            f"(throttle margin {row['nominal_return_cap_over_hover']:.2f}×) a 1 h return outage hits the Sun after {out['impact_s'] / 60:.0f} min "
                            f"and a {row['short_outage_s']:.0f} s outage after {short['impact_s'] / 3600:.2f} h; lateral offset recovers in "
                            f"{sc['lateral_offset']['recovery_s'] / 86400:.1f} d")
        return ("FAIL" if failed else "PASS"), ". ".join(evidence) + ". The dry station has no control margin: it needs spare return-jet power."

    def sim_station_radiator(self):
        att = self.sim_snapshot("station_dynamics")["attached_R"]
        feed = self.sim_snapshot("station_dynamics")["patch_feed_R"]
        return "WARN", (f"Attached radiators: no operating point (needs {att['minimum_power_over_available']:.2f}× available jet power); "
                        f"radiators must be separately supported. Thermal-lift feed from S1/S5 is {feed['feed_over_minimum']:.2f}× the minimum "
                        "needed just to hold up the dry station.")

    def sim_earth(self):
        earth = self.sim_snapshot("nbody")["runs"]["R_polar"]["earth_max_abs_delta_e"]
        planets = self.params["planets"]
        limit = planets["earth_max_delta_e"]
        screen = at(self.data["planets"], "eccentricity_baseline.R")[str(planets["mission_burn_Myr"])]
        estimate = screen["configured"]["delta_e"]
        ratio = earth / estimate
        status = "FAIL" if earth >= limit else "WARN" if ratio > 2 else "PASS"
        return (status, f"Peak scalar |Δe| {earth:.6g} ({earth / limit:.3g}× the {limit:g} limit). "
                f"Sim/screen {ratio:.3g}× against {estimate:.6g}."
                + (" The screen underestimates the response." if ratio > 2 else ""))

    def sim_planets(self, direction, profile):
        secular = self.sim_snapshot("planets8")
        row = secular["cases"]["R"][direction][profile]
        peak = row["peak_delta_e"]
        limit = self.params["planets"]["earth_max_delta_e"]
        passed = peak <= limit
        message = f"Secular {row['peak_delta_e_planet']} max |Δe_vec| {peak:.6g} ({peak / limit:.4g}× the {limit:g} limit)."
        if (direction, profile) == ("polar", "step_coast"):
            polar_run = self.sim_snapshot("nbody")["runs"]["R_polar"]
            require("per_planet" in polar_run, "sim/out/nbody.json lacks per-planet results. Run sim/nbody.py.")
            neptune = polar_run["per_planet"]["Neptune"]["max_delta_e_vec"]
            secular_neptune = row["peak_delta_e_by_planet"][secular["planets"].index("Neptune")]
            passed = passed and neptune <= limit
            message += (f" Full 1 Myr N-body Neptune {neptune:.6g} ({neptune / limit:.4g}× limit, "
                        f"{neptune / secular_neptune:.4g}× secular).")
        if direction == "alpha":
            message += " The design's primary thrust direction is polar."
            if not passed:
                message += " The Alpha Cen trip exceeds the orbital limit."
        return ("PASS" if passed else "FAIL"), message

    def sim_oort(self):
        oort = self.sim_snapshot("planets8")["oort"]
        polar = oort["by_case"]["R"]["polar"]
        threshold = oort["reference_acceleration_m_s2"]
        return ("WARN", f"Case R polar model consequence for 3 Myr thrust plus 2 Myr coast. "
                f"{polar['operationally_unbound_fraction']:.2%} operationally unbound and "
                f"{polar['direct_q_lt_1_AU_over_control']:,.0f}× tide-only passages inside 1 AU. "
                f"Acceleration is {polar['acceleration_m_s2'] / threshold:,.0f}× the {threshold:g} m/s² threshold.")

    def sim_analytic_validation(self):
        python = ROOT / ".venv-dyson" / "bin" / "python"
        env = dict(os.environ, OMP_NUM_THREADS="1", NUMBA_NUM_THREADS="2",
                   PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1")
        run = subprocess.run([python, "-m", "pytest", "-q", "-p", "no:cacheprovider", "sim/tests"],
                             cwd=ROOT, env=env, text=True, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, timeout=15 * 60)
        require(run.returncode == 0, "Analytic validation failed. " + " ".join(run.stdout.splitlines()[-15:]))
        return run.stdout.strip().splitlines()[-1]

    def simulation_checks(self):
        for name, action, args in (
            ("light delivery vs optics assumption", self.sim_light, ()),
            ("hotspot concentration (radiance bound)", self.sim_concentration, ()),
            ("lift efficiency", self.sim_lift, ()),
            ("mirror orbit", self.sim_mirror_orbit, ()),
            ("swarm close-approach rate", self.sim_swarm, ()),
            ("station hover under jet-power cap", self.sim_station, ()),
            ("station operating points (radiators, feed)", self.sim_station_radiator, ()),
            ("Earth eccentricity N-body vs analytic screen", self.sim_earth, ()),
            ("all-planet eccentricity, R polar 1 Myr step", self.sim_planets, ("polar", "step_coast")),
            ("all-planet eccentricity, R polar accelerate+brake 1 Myr", self.sim_planets, ("polar", "brake")),
            ("all-planet eccentricity, R toward Alpha Cen", self.sim_planets, ("alpha", "step_coast")),
            ("Oort shower consequence", self.sim_oort, ()),
            ("analytic validation suite", self.sim_analytic_validation, ()),
        ):
            self.check(f"Sim / {name}", action, *args)

    def run(self):
        for name, action in (
            ("Mirrors / flux, optics and thermal equilibrium", self.mirrors),
            ("Engine / shared inputs and published ceiling", self.engine_checks),
            ("Cases / model and passive comparisons", self.cases),
            ("Planets / illumination and gravity", self.planets),
            ("Planets / Earth eccentricity and direction constraint", self.earth_screen),
            ("Planets / required retention and outer Oort loss", self.retention),
            ("Logistics / Starship landed flights", self.logistics),
            ("Payback / manufacturing and launch inputs", self.energy),
            ("Build / configured sensitivity coverage", self.build),
        ):
            self.check(name, action)
        for alias in self.keys["files"]:
            self.check(f"Units / {alias}", self.units, alias)
        for path, spec in self.keys["interfaces"].items():
            self.check(f"Interface / {path}", self.interface, path, spec)
        self.check("Interface / CAD dimensions and shared physics", self.cad_interfaces)
        for folder in ("calcs", "cad"):
            for path in sorted((ROOT / folder).glob("*.py")):
                self.check(f"Interface / baseline literals {folder}/{path.name}", self.literals, path)
        for label, row in self.literature.items():
            self.check(f"Literature / {label}", self.literature_bound, row)
        self.check("Literature / historical Shkadov and natural wind context", self.literature_context)
        for name, row in yaml_file(HERE / "known_limits.yaml").items():
            require(row["reason"].strip() and row["retire_when"].strip(), f"Incomplete known limit {name}")
            self.add(f"Model limit / {name}", "KNOWN_LIMIT", f"{row['reason']} Retirement criterion: {row['retire_when']}")
        for note in self.keys["notes"]:
            self.check(f"Rubric / notes/{note}", lambda: self.completeness((ROOT / "notes" / note).read_text()))
        for title in self.keys["design_sections"]:
            self.check(f"Rubric / DESIGN.md / {title}", self.design_section, title)
        for model in ("mirror", "engine_station"):
            self.check(f"CAD / saved {model}", self.cad, ROOT, model)
        self.check("Reproducibility / clean run_all.py", self.reproduce)
        self.simulation_checks()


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
    lines = ["# Stellar-engine evaluation", "", summary, "", "| Status | Check | Evidence |", "| --- | --- | --- |"]
    for row in results:
        cells = [markdown_cell(row[key]) for key in ("status", "check", "message")]
        lines.append("| " + " | ".join(cells) + " |")
        if row["status"] in {"FAIL", "WARN"}:
            print(f"{row['status']} {row['check']} — {row['message']}")
    (output_dir / "results.md").write_text("\n".join(lines) + "\n")
    print(summary)
    return int(counts["FAIL"] > 0)


if __name__ == "__main__":
    sys.exit(main())
