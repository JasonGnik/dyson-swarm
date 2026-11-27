#!/usr/bin/env python3
"""Run independent design checks from any working directory."""
import ast
from dataclasses import asdict, dataclass
from functools import partial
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
import trimesh
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ureg = pint.UnitRegistry()
ureg.define("jansky = 1e-26 * watt / meter**2 / hertz = Jy")
Q = ureg.Quantity
REL = 1e-6
INTERFACE_REL = 1e-9
DIFFRACTION_REL = 5e-4  # 2.44 is rounded from 2.43933978.
ZERO_ATOL = 1e-9  # In the comparison's stated unit.


@dataclass
class Result:
    check: str
    status: str
    message: str


class Missing(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise ValueError(message)


def quantity(value, unit):
    if isinstance(value, dict):
        return Q(value["value"], value["unit"]).to(unit)
    require(type(value) in (int, float) and math.isfinite(value), f"Invalid numeric value {value!r}")
    return Q(value, unit)


def walk(row, path=""):
    yield path, row
    if isinstance(row, dict) and "unit" not in row:
        for key, value in row.items():
            yield from walk(value, f"{path}.{key}" if path else key)
    elif isinstance(row, list):
        for index, value in enumerate(row):
            yield from walk(value, f"{path}[{index}]")


def get(row, *paths, search=True):
    for path in paths:
        node, remainder = row, path
        while isinstance(node, dict):
            if remainder in node:
                return node[remainder]
            prefixes = [key for key in node if remainder.startswith(key + ".")]
            if not prefixes:
                break
            key = max(prefixes, key=len)
            node, remainder = node[key], remainder[len(key)+1:]
    if search:
        aliases = {re.sub(r"[^a-z0-9]", "", path.lower().rsplit(".", 1)[-1]) for path in paths}
        matches = [(path, value) for path, value in walk(row) if path and
                   re.sub(r"[^a-z0-9]", "", path.lower().rsplit(".", 1)[-1]) in aliases]
        if len(matches) == 1:
            return matches[0][1]
        if matches:
            raise Missing(f"ambiguous {paths}: {', '.join(path for path, _ in matches[:6])}; set an exact path in evals/keys.yaml")
    raise Missing(f"{' / '.join(paths)}; export the quantity or update its path in evals/keys.yaml")


def q(row, key, unit):
    return quantity(get(row, key), unit)


def orbit_radius(row):
    value = get(row, "radius_in_au")
    if isinstance(value, dict) and value.get("unit") == "dimensionless":
        return Q(quantity(value, "").m_as(""), "astronomical_unit")
    return quantity(value, "astronomical_unit")


def compare(actual, expected, *, rel=REL, upper=False, lower=False):
    a, b = actual.to(expected.units).magnitude, expected.magnitude
    slack = max(abs(b) * rel, ZERO_ATOL)
    ok = (math.isfinite(a) and math.isfinite(b) and
          (a <= b + slack if upper else a >= b - slack if lower else abs(a - b) <= slack))
    relation = "<=" if upper else ">=" if lower else "~="
    message = f"{a:.9g} {relation} {b:.9g} {expected.units:~}; rtol={rel:g}, atol={ZERO_ATOL:g}"
    require(ok, message)
    return message


class Suite:
    def __init__(self):
        self.results = []
        self.outputs = {}
        self.mapping = yaml.safe_load((HERE / "keys.yaml").read_text())
        limits_path = HERE / "known_limits.yaml"
        self.known_limits = yaml.safe_load(limits_path.read_text()) if limits_path.exists() else {}
        self.params = yaml.safe_load((ROOT / "params.yaml").read_text())
        self.inputs = {k: float(v) for section in ("constants", "baseline", "targets")
                       for group in [self.params.get(section, {})]
                       for k, v in group.items() if isinstance(v, (int, float, str))
                       and re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?", str(v), re.I)}
        self.luminosity = self.param("L_sun_W", "W")
        self.mu = self.param("GM_sun_m3_s2", "m^3/s^2")
        self.sigma = self.param("sigma_SB", "W/m^2/K^4")
        self.au = self.param("AU_m", "m")
        for path in sorted((ROOT / "calcs/out").glob("*.json")):
            self.check(f"Load {path.name}", partial(self.load, path))

    def check(self, name, action):
        try:
            outcome = action()
            status, message = outcome if isinstance(outcome, tuple) else ("PASS", outcome or "Completed the checks in this group")
        except Missing as exc:
            status, message = "FAIL", f"MISSING {exc}"
        except Exception as exc:
            status, message = "FAIL", f"{type(exc).__name__}: {exc}"
        self.results.append(Result(name, status, str(message)))

    def bounded_constraint(self, name, actual, bound, scenario_id):
        """Classify a finite, explicitly documented upper-bound violation."""
        try:
            return compare(actual, bound, upper=True)
        except ValueError as exc:
            if (name not in self.known_limits
                    or not math.isfinite(actual.to(bound.units).magnitude)
                    or not math.isfinite(bound.magnitude)):
                raise
            entry = self.known_limits[name]
            low, high = entry["violation_ratio"]
            if bound.magnitude <= 0:
                raise
            ratio = (actual / bound).m_as("")
            if entry["scenario_id"] != scenario_id or not low <= ratio <= high:
                raise
            return "KNOWN_LIMIT", f"{exc}. {entry['reason']} See {entry['documented']}."

    def load(self, path):
        self.outputs[path.name] = json.loads(path.read_text())
        return "JSON parsed"

    def doc(self, name):
        prefix = self.mapping["files"][name]
        paths = [p for p in self.outputs if p == prefix or p.startswith(prefix + "_")]
        if len(paths) != 1:
            raise Missing(f"expected one calcs/out/{prefix}_*.json for {name}; run the subsystem or update evals/keys.yaml")
        return self.outputs[paths[0]]

    def field(self, row, name):
        return get(row, *self.mapping["keys"][name])

    def mq(self, row, name, unit):
        return quantity(self.field(row, name), unit)

    def param(self, name, unit):
        if "." in name:
            return quantity(get(self.params, name), unit)
        if name not in self.inputs:
            raise Missing(f"numeric params.yaml field {name}")
        return Q(self.inputs[name], unit)

    def flux(self, r):
        return self.luminosity / (4 * math.pi * r**2)

    def period(self, r, beta=0):
        return 2 * math.pi * (r**3 / (self.mu * (1-beta)))**0.5

    def mission_case(self, name):
        cases = self.field(self.doc("mission"), "baseline_cases")
        return self.field(cases, name)

    def mission_power(self, name):
        mission = self.doc("mission")
        if "phases" in mission:
            row = get(mission, "phases.phase1")
            beam = self.doc("beam")
            phase = self.params["phase1"]
            data = q(beam, "local_wired_compute.data_terminal_bus", "W")
            installed = self.mq(row, "installed_area", "m^2")
            radius = orbit_radius(get(row, "orbit"))
            eol = self.collector_bus_limit(get(self.doc("collector"), "phases.phase1"),
                                           "hybrid_eol_scenario")
            collector = get(self.doc("collector"), "phases.phase1")
            capacity = eol * installed / q(collector, "area", "m^2")
            availability = phase["illumination_availability"] * phase["bus_margin_factor"]
            intercepted = self.mq(row, "incident", "W")
            capacity = min(capacity, eol * intercepted / (q(collector, "area", "m^2") * self.flux(radius)))
            electrical = self.mq(row, "electrical", "W")
            compare(electrical, (capacity * availability).to("W"), upper=True)
            return compare(self.mq(row, "delivered", "W"), electrical * phase["wired_efficiency"] - data, upper=True)
        row = self.mission_case(name)
        intercepted = self.mq(row, "incident", "W")
        area = self.mq(row, "installed_area", "m^2")
        radius = orbit_radius(get(row, "orbit"))
        eta = self.param("collector_conversion_eff", "")
        downstream = self.mq(self.doc("mission"), "earth_eta", "") if name == "earth" else 1
        available = min(self.flux(radius) * area, intercepted, self.luminosity)
        compare(self.mq(row, "electrical", "W"), (available * eta).to("W"), upper=True)
        return compare(self.mq(row, "delivered", "W"), (available * eta * downstream).to("W"), upper=True)

    def later_phase_power(self):
        mission = self.doc("mission")
        if "phases" not in mission:
            return "Legacy baseline uses separate incident and delivered power scenarios"
        for phase in ("phase2", "phase3"):
            def limit():
                row = get(get(mission, "phases"), phase)
                collector = get(get(self.doc("collector"), "phases"), phase)
                radius = orbit_radius(get(row, "orbit"))
                installed = self.mq(row, "installed_area", "m^2")
                projected_fraction = (installed/(4*math.pi*radius**2)).m_as("")
                intercepted = self.luminosity * -math.expm1(-projected_fraction)
                compare(self.mq(row, "incident", "W"), intercepted.to("W"), upper=True)
                eta = self.collector_bus_limit(collector, "hybrid_eol_scenario") / (
                    self.flux(radius) * q(collector, "area", "m^2"))
                return compare(self.mq(row, "electrical", "W"),
                               (self.mq(row, "incident", "W") * eta).to("W"), upper=True)
            self.check(f"Physics / intercepted and electrical power {phase}", limit)
        return "Recomputed Poisson capture ceiling and aged electrical conversion"

    def collector_bus_limit(self, row, scenario):
        inputs = self.params.get("collector")
        if inputs is None:
            raise Missing("params.yaml collector inputs for independent PV derating")
        state = get(row, scenario)
        temp = q(state, "temperature", "K").m_as("K")
        alpha_p, alpha_m = inputs["pv_absorptance"], inputs["mirror_absorptance"]
        share = inputs["pv_aperture_fraction"]
        eta_ref = self.param("collector_conversion_eff", "").m_as("")
        eta = max(0, eta_ref * (1 + inputs["relative_temperature_slope_per_K"] *
                                (temp - inputs["reference_temperature_K"])))
        if scenario == "hybrid_eol_scenario":
            eta *= (1-inputs["annual_pv_loss"])**inputs["life_scenario_yr"] * (1-inputs["puncture_reserve"])
        flux = self.flux(self.mq(row, "collector_radius", "m"))
        area = q(row, "area", "m^2")
        epsilon = inputs["rear_emissivity"] + share*inputs["pv_emissivity"] + (1-share)*inputs["mirror_emissivity"]
        heat = share*(alpha_p-eta) + (1-share)*alpha_m
        compare(Q(temp, "K"), (heat*flux/(epsilon*self.sigma))**0.25)
        gross = (flux*area*share*eta).to("W")
        compare(q(state, "gross_dc", "W"), gross, upper=True)
        return gross * (1-inputs["cable_loss"]) * inputs["combiner_efficiency"]

    def collector_power(self):
        row = self.doc("collector")
        if "phases" in row:
            for phase, case in row["phases"].items():
                for scenario in ("hybrid_bol", "hybrid_eol_scenario"):
                    self.check(f"Physics / collector {phase} {scenario}", lambda: compare(
                        q(get(case, scenario), "bus_dc", "W"), self.collector_bus_limit(case, scenario), upper=True))
        flux = self.flux(self.mq(row, "collector_radius", "m"))
        compare(self.mq(row, "collector_flux", "W/m^2"), flux.to("W/m^2"))
        area = q(row, "area", "m^2")
        cell_eta = q(get(row, "hybrid_bol"), "cell_conversion", "")
        gross = self.mq(row, "collector_gross", "W")
        compare(gross, (flux * area * q(row, "pv_aperture_fraction", "") * cell_eta).to("W"), upper=True)
        return compare(self.mq(row, "collector_bus", "W"), gross, upper=True)

    def orbits(self):
        mission = self.doc("mission")
        reflector = (2 * self.luminosity / (4 * math.pi * self.mu * self.param("c_m_s", "m/s"))).to("g/m^2")
        self.check("Physics / statite reflector limit", lambda: compare(self.mq(mission, "statite", "g/m^2"), reflector))
        density = self.param("collector_areal_density_kg_m2", "kg/m^2")
        beta = (reflector / (2 * density)).m_as("")
        def verify(row):
            radius = orbit_radius(row)
            compare(q(row, "flux", "W/m^2"), self.flux(radius).to("W/m^2"))
            compare(q(row, "keplerian_period", "day"), self.period(radius).to("day"))
            return compare(q(row, "absorber_period_with_radial_photon_pressure", "day"), self.period(radius, beta).to("day"))
        rows = [(path, row) for path, row in walk(mission) if isinstance(row, dict) and
                (path.endswith(".orbit") or "keplerian_period" in row)]
        require(rows, "MISSING mission orbit rows with radius, flux and period")
        for path, row in rows:
            self.check(f"Physics / orbit {path}", partial(verify, row))
        swarm = self.doc("swarm")
        radius = q(swarm, "radius", "m")
        compare(q(swarm, "solar_flux", "W/m^2"), self.flux(radius).to("W/m^2"))
        return compare(q(swarm, "period", "day"), self.period(radius, beta).to("day"))

    def thermal(self):
        row = self.doc("thermal")
        inputs = get(row, "inputs")
        for name, site in get(row, "sites").items():
            radius = Q(float(name.removesuffix("_AU")), "astronomical_unit")
            flux = self.flux(radius).to("W/m^2")
            self.check(f"Physics / thermal flux {name}", lambda: compare(q(site, "solar_flux", "W/m^2"), flux))
            for film, (alpha, front, back) in get(inputs, "film_alpha_front_epsilon_back_epsilon").items():
                self.check(f"Physics / film {name} {film}", lambda: compare(
                    q(get(site, "film_temperatures"), film, "K"), (alpha * flux / ((front+back) * self.sigma))**0.25))
            def pv_balance():
                pv = get(site, "pv")
                temp = q(pv, "temperature", "K")
                eta = max(0, q(inputs, "pv_reference_efficiency", "").m_as("") *
                          (1 - (q(inputs, "pv_relative_temperature_derating", "1/K") *
                                (temp - q(inputs, "pv_reference_temperature", "K"))).m_as("")))
                compare(q(pv, "efficiency", ""), Q(eta, ""))
                return compare(temp, ((q(inputs, "pv_absorptance", "") - eta) * flux /
                                      (sum(get(inputs, "pv_face_emissivities")) * self.sigma))**0.25)
            self.check(f"Physics / PV equilibrium {name}", pv_balance)
        radiators = get(row, "radiators_per_TW")
        emissivity = q(inputs, "radiator_emissivity", "")
        def radiator(rad, faces, waste):
            temperature = q(rad, "temperature", "K")
            area = q(rad, "emitting_area", "m^2")
            compare(q(rad, "waste_power", "W"), waste.to("W"))
            compare(q(rad, "footprint", "m^2"), area / faces)
            compare(temperature, (waste / (emissivity * self.sigma * area))**0.25)
            return compare(area, (waste / (emissivity * self.sigma * temperature**4)).to("m^2"))
        for name, variants in radiators.items():
            for label, faces in (("one_face", 1), ("two_faces", 2)):
                self.check(f"Physics / radiator {name} {label}", lambda: radiator(get(variants, label), faces, Q(1, "TW")))
        phase1 = self.param("phase1_delivered_W", "W")
        if "phase1" in self.params:
            phase1 = (phase1 + q(self.doc("beam"), "local_wired_compute.data_terminal_bus", "W")) / self.params["phase1"]["wired_efficiency"]
        for name, waste in (("compute_radiator", phase1), ("converter_radiator_at_500_K",
                             phase1 * (1/q(inputs, "converter_efficiency", "")-1))):
            self.check(f"Physics / {name}", lambda: radiator(get(get(row, "phase1"), name), self.params.get("thermal", {}).get("radiator_faces", 2) if name == "compute_radiator" else 2, waste))
        def cooling_transport():
            settings = self.params["thermal"]
            panel = get(get(row, "phase1"), "installed_compute_radiator")
            transport = get(get(row, "phase1"), "heat_transport")
            flow = q(transport, "aggregate_coolant_flow", "kg/s")
            pump = q(transport, "pump_power_from_bus_reserve", "W")
            heat = phase1 + pump
            cp = Q(settings["coolant_cp_J_kg_K"], "J/kg/K")
            compare((flow * cp * Q(settings["coolant_span_K"], "K")).to("W"), heat)
            expected_pump = (flow / Q(settings["coolant_density_kg_m3"], "kg/m^3")
                             * Q(settings["pump_pressure_drop_Pa"], "Pa") / settings["pump_efficiency"])
            compare(pump, expected_pump.to("W"))
            compare(q(panel, "temperature", "K"), Q(settings["panel_temperature_K"], "K"))
            margin = self.params["phase1"]["bus_margin_factor"]
            compare(pump, phase1 * (1 / margin - 1), upper=True)
            return radiator(panel, settings["radiator_faces"], heat * (1 + settings["failed_loop_spare_fraction"]))
        self.check("Physics / cluster cooling transport and installed radiator", cooling_transport)
        return f"Checked gray-body thermal balance at {len(get(row, 'sites'))} sites"

    def beaming(self):
        beam = self.doc("beam")
        factors = ("dc_to_beam", "capture", "atmosphere", "receiver_conversion", "receiver_dc_conditioning")
        def link(row):
            efficiencies = [q(row, key, "").m_as("") for key in factors]
            require(all(0 < eta <= 1 for eta in efficiencies), "Expected channel efficiencies in (0, 1]")
            return compare(q(row, "delivered", "W"), q(row, "input_dc", "W") * math.prod(efficiencies), upper=True)
        def diffraction(row, fixed=None, spot=None):
            tx = q(row, "transmitter_effective_diameter", "m") if fixed is None else fixed
            rx = q(row, "receiver_diameter", "m") if spot is None else spot
            return compare(tx * rx, 2.44 * q(row, "wavelength", "m") * q(row, "distance", "m"), rel=DIFFRACTION_REL)
        def parallel_pupils(row):
            pupil = q(row, "transmitter_effective_diameter", "m")
            area = math.pi * pupil**2 / 4
            channels = q(row, "parallel_incoherent_pupils", "").m_as("")
            require(channels >= 1 and float(channels).is_integer(), "Invalid pupil count")
            power = q(row, "emitted_beam", "W")
            compare(channels * q(row, "beam_per_pupil", "W"), power)
            equivalent = q(row, "transmitter_physical_area_equivalent_diameter", "m")
            compare(math.pi * equivalent**2 / 4, area * channels)
            exitance = (power / (area * channels)).to("W/m^2")
            compare(q(row, "exitance_per_pupil", "W/m^2"), exitance)
            compare(exitance, Q(self.params["beam"]["optical_exitance_kW_m2"], "kW/m^2").to("W/m^2"), upper=True)
            scale = q(row, "wavelength", "m") * q(row, "distance", "m")
            return compare(q(row, "peak_at_receiver", "W/m^2"),
                           (power * area / scale**2 * q(row, "atmosphere", "")).to("W/m^2"))
        networks = get(beam, "ground_networks")
        for path, row in walk(beam):
            if isinstance(row, dict) and any(k in row for k in ("transmitter_effective_diameter", "dc_to_beam")):
                self.check(f"Physics / beam energy {path}", partial(link, row))
                self.check(f"Physics / diffraction {path}", partial(diffraction, row))
                if q(row, "wavelength", "um").m_as("um") < 2:
                    self.check(f"Physics / optical pupil exitance and peak {path}", partial(parallel_pupils, row))
        for site, modes in networks.items():
            for mode, network in modes.items():
                self.check(f"Physics / fixed aperture {site}/{mode}", lambda: diffraction(
                    get(network, "per_site"),
                    q(get(beam, "model.fixed_transmitter_diameters"), mode, "m"),
                    q(get(get(beam, "fixed_aperture_spots"), site), mode, "m")))
        return f"Evaluated beam links and fixed-aperture spots across {len(networks)} ground geometries"

    def launch(self):
        logistics = self.doc("logistics")
        launch = self.field(logistics, "launcher")
        mu = self.param("GM_mercury_m3_s2", "m^3/s^2")
        radius = self.param("R_mercury_m", "m")
        escape = (2 * mu / radius)**0.5
        materials = self.doc("materials")
        self.check("Physics / Mercury escape speed", lambda: compare(q(materials, "surface.escape_speed", "km/s"), escape.to("km/s")))
        self.check("Physics / Mercury escape kinetic energy", lambda: compare(q(materials, "surface.escape_energy_per_kg", "MJ/kg"), (escape**2/2).to("MJ/kg")))
        if "reference_pilot" not in materials:
            self.check("Physics / Mercury materials launcher electricity", lambda: compare(
            q(materials, "specific_energy.launch_input_per_mercury_product", "MJ/kg"),
            (escape**2/(2*q(materials, "assumptions.escape_launcher_efficiency", ""))).to("MJ/kg")))
        def shot(row):
            speed = (escape**2 + q(row, "mercury_escape_vinf", "m/s")**2)**0.5
            compare(q(row, "muzzle_speed", "m/s"), speed.to("m/s"))
            kinetic = (speed**2/2).to("MJ/kg")
            electrical = q(row, "electrical_energy_per_kg", "MJ/kg")
            compare(q(row, "mechanical_energy_per_kg", "MJ/kg"), kinetic)
            compare(electrical, kinetic, lower=True)
            return compare(electrical, kinetic / q(launch, "launcher_efficiency", ""))
        self.check("Physics / bare Mercury launcher escape", lambda: compare(
            q(get(launch, "bare_escape"), "muzzle_speed", "km/s"), escape.to("km/s")))
        for path, row in walk(launch):
            if isinstance(row, dict) and "muzzle_speed" in row:
                self.check(f"Physics / launcher {path}", partial(shot, row))

        mercury = self.param("a_mercury_AU", "") * self.au
        target = self.param("orbit_radius_AU", "") * self.au
        def vis_viva(start, end):
            axis = (start + end)/2
            return (*( (self.mu*(2/r - 1/axis))**0.5 - (self.mu/r)**0.5 for r in (start, end)),
                    math.pi * (axis**3/self.mu)**0.5)
        def transfer(name, end):
            row = get(launch, name)
            departure, arrival, time = vis_viva(mercury, end)
            compare(q(row, "signed_heliocentric_departure_tangential_dv", "m/s"), departure.to("m/s"))
            compare(q(row, "mercury_escape_vinf", "m/s"), abs(departure).to("m/s"))
            compare(q(row, "collector_circularization_dv", "m/s"), abs(arrival).to("m/s"))
            return compare(q(row, "transfer_time", "day"), time.to("day") if mercury != end else Q(0, "day"))
        for name, end in (("baseline_circular", target), ("one_AU_circular", self.au), ("coorbital_matching_A_M", mercury)):
            self.check(f"Physics / vis-viva {name}", partial(transfer, name, end))
        examples = get(launch, "eccentric_mercury_coplanar_apsidal_examples")
        eccentricity = self.params["constants"].get("mercury_eccentricity", 0.2056)
        end3 = Q(self.params.get("mercury", {}).get("phase3_radius_AU", (target/self.au).m_as("")), "")*self.au
        for phase, end in (("phase2", target), ("phase3", end3)):
            for apsis, sign in (("perihelion", -1), ("aphelion", 1)):
                def apsidal():
                    row = get(get(examples, phase), apsis) if phase in examples else get(examples, apsis)
                    start = mercury*(1 + sign*eccentricity)
                    axis = (start+end)/2
                    vinf = abs((self.mu*(2/start - 1/axis))**0.5 - (self.mu*(2/start - 1/mercury))**0.5)
                    _, arrival, time = vis_viva(start, end)
                    compare(q(row, "mercury_escape_vinf", "km/s"), vinf.to("km/s"))
                    compare(q(row, "collector_circularization_dv", "km/s"), abs(arrival).to("km/s"))
                    return compare(q(row, "transfer_time", "day"), time.to("day"))
                self.check(f"Physics / vis-viva {phase} {apsis}", apsidal)
        departure, arrival, time = vis_viva(self.au, mercury)
        compare(q(logistics, "hohmann.earth_C3", "km^2/s^2"), (departure**2).to("km^2/s^2"))
        compare(q(logistics, "hohmann.mercury_vinf", "km/s"), abs(arrival).to("km/s"))
        return compare(q(logistics, "hohmann.flight_time", "day"), time.to("day"))

    def mass(self):
        mission = self.doc("mission")
        collector_mass = self.param("collector_side_m", "m")**2 * self.param("collector_areal_density_kg_m2", "kg/m^2")
        reconciled = "phases" in mission
        for phase in (("phase1", "phase2", "phase3") if reconciled else ("local", "earth", "phase2", "phase3")):
            def closure():
                row = self.mission_case(phase) if phase in ("local", "earth") else get(self.field(mission, "baseline_cases"), phase)
                count = self.mq(row, "count", "").m_as("")
                require(count > 0 and float(count).is_integer(),
                        f"Collector count must be a positive integer, got {count}")
                return compare(self.mq(row, "installed_mass", "kg"), count * collector_mass)
            self.check(f"Mass / swarm count x unit mass {phase}", closure)

        materials = self.doc("materials")
        phases = self.field(materials, "materials_phases")
        for phase in (("reference_pilot", "phase2", "phase3") if reconciled else ("phase1", "phase2", "phase3")):
            def feed():
                row = get(materials, phase) if phase == "reference_pilot" else get(phases, phase)
                products = get(row, "finished_mercury_products")
                crust = q(row, "crust_first_feed", "kg")
                mantle = q(row, "supplemental_mantle_feed", "kg")
                compare(q(row, "combined_feed", "kg"), crust + mantle)
                recipe = get(materials, "assumptions.collector_mass_recipe")
                mass = q(row, "collector_mass", "kg")
                product_total = Q(0, "kg")
                for element in ("Al", "Si", "Fe"):
                    cooked = q(products, element, "kg")
                    compare(cooked, mass * q(recipe, element, ""))
                    recovery = q(get(materials, "assumptions.overall_elemental_recovery"), element, "")
                    grade_c = q(get(materials, "surface.elemental_mass_fractions"), element, "")
                    grade_m = q(get(materials, "surface.mantle_model_elemental_mass_fractions"), element, "")
                    available = (crust * grade_c + mantle * grade_m) * recovery
                    try:
                        compare(available, cooked, lower=True)
                    except ValueError as exc:
                        raise ValueError(f"{element} recovered mass: {exc}") from exc
                    product_total += cooked
                compare(product_total + quantity(get(row, "imported_material", "specialty_material_requiring_local_equivalent"), "kg"), mass)
                return "Crust and mantle feed supply each elemental demand at the stated grade and recovery"
            self.check(f"Mass / recovered materials {phase}", feed)

        if reconciled:
            return self.reconciled_mass(mission, materials, phases)
        mat1 = get(phases, "phase1")
        total = q(mat1, "collector_mass", "kg")
        domestic = sum((quantity(v, "kg") for v in get(mat1, "finished_mercury_products").values()), Q(0, "kg"))
        factory = self.doc("factory")
        self.check("Mass / 05 domestic products vs launcher", lambda: compare(
            q(materials, "phase1_operations.mercury_products_to_launch", "kg"), domestic))
        self.check("Mass / 05 vs 06 finished collectors", lambda: compare(
            q(self.field(factory, "factory_phases"), "phase1.cumulative_collector_mass", "kg"), total))
        logistics = self.field(self.doc("logistics"), "launcher")
        self.check("Mass / 05 vs 07 Mercury launched payload", lambda: compare(
            q(logistics, "phase1_collector_mass", "kg"), domestic))
        self.check("Mass / 07 flow x delivery window", lambda: compare(
            q(logistics, "phase1_collector_mass", "kg"),
            (q(logistics, "phase1_average_mass_flow", "kg/s") * q(logistics, "delivery_duration", "s")).to("kg")))
        self.check("Mass / 05 vs 09 finished collectors", lambda: compare(
            self.mq(self.doc("integration"), "integration_collector_mass", "kg"), total))
        self.check("Mass / 05 vs 09 launched payload", lambda: compare(
            self.mq(self.doc("integration"), "integration_launched_mass", "kg"), domestic))
        return "Compared matched campaign boundaries and checked elemental material balances"

    def reconciled_mass(self, mission, materials, phases):
        factory = self.field(self.doc("factory"), "factory_phases")
        logistics = self.field(self.doc("logistics"), "launcher")
        pilot = q(materials, "reference_pilot.collector_mass", "kg")
        fraction = self.params["launcher"]["net_payload_fraction"]
        self.check("Mass / 05 vs 07 pilot payload", lambda: compare(q(logistics, "pilot_collector_mass", "kg"), pilot))
        self.check("Mass / 07 pilot gross flow x delivery window", lambda: compare(
            (q(logistics, "pilot_gross_average_mass_flow", "kg/s") * q(logistics, "pilot_delivery_duration", "s")).to("kg"),
            pilot / fraction))
        self.check("Mass / 01 vs 09 Earth collectors", lambda: compare(
            self.mq(self.doc("integration"), "integration_collector_mass", "kg"),
            self.mq(get(mission, "phases.phase1"), "installed_mass", "kg")))
        for phase in ("phase2", "phase3"):
            active = q(get(phases, phase), "collector_mass", "kg")
            self.check(f"Mass / 01 vs 05 active collectors {phase}", lambda: compare(
                self.mq(get(get(mission, "phases"), phase), "installed_mass", "kg"), active))
            growth = get(get(factory, phase), "conditional_unlimited_factory_imports")
            campaign = q(growth, "cumulative_collector_mass", "kg") + pilot
            self.check(f"Mass / 05 vs 06 active collectors {phase}", lambda: compare(
                q(growth, "active_collector_mass", "kg"), active))
            def integrated():
                row = get(get(self.doc("integration"), "mercury_phases"), phase)
                compare(q(row, "mass.active_collectors", "kg"), active)
                compare(q(row, "mass.manufactured_including_retirements_and_pilot", "kg"), campaign)
                compare(q(row, "operations.peak_mass_driver_throughput", "kg/s"),
                        q(growth, "collector_output_rate", "kg/s") / fraction)
                return compare(q(row, "mass.gross_mass_driver_payload", "kg"), campaign / fraction)
            self.check(f"Mass / 05/06/07 vs 09 gross launched mass {phase}", integrated)
        return "Compared net collectors and gross launch payload on matching campaign boundaries"

    def mercury_feasibility(self):
        integration = self.doc("integration")
        materials = self.doc("materials")
        radius = self.param("R_mercury_m", "m")
        orbit = self.param("a_mercury_AU", "") * self.au
        settings = self.params["mercury"]
        aphelion = orbit * (1 + self.params["constants"]["mercury_eccentricity"])
        ceiling = (math.pi * radius**2 * self.flux(aphelion) *
                   settings["surface_pv_efficiency"]).to("W")
        for phase in ("phase2", "phase3"):
            row = get(get(integration, "mercury_phases"), phase)
            key = "operations.disk_equivalent_surface_solar_electric_ceiling_at_aphelion"
            self.check(f"Physics / Mercury surface solar ceiling {phase}", lambda: compare(q(row, key, "W"), ceiling))
            power_check = f"Physics / Mercury surface-only peak power {phase}"
            self.check(power_check, lambda: self.bounded_constraint(power_check,
                q(row, "operations.peak_surface_process_and_launcher_draw", "W"), ceiling, row["scenario_id"]))
            resource_check = f"Mass / Mercury mantle inventory {phase}"
            self.check(resource_check, lambda: self.bounded_constraint(resource_check,
                q(row, "mass.mantle_feed", "kg"), q(materials, "surface.mantle_inventory_upper_bound", "kg"), row["scenario_id"]))
        bootstrap = get(integration, "phase2_orbital_power_bootstrap")
        limited = get(bootstrap, "surface_heat_cap")
        self.check("Physics / Mercury orbital bootstrap heat-limited draw", lambda: compare(
            q(limited, "peak_surface_draw", "W"), q(limited, "surface_heat_limited_draw", "W"), upper=True))
        self.check("Physics / Mercury orbital bootstrap seed delivery", lambda: compare(
            q(get(bootstrap, "unlimited_imports.ramp")[0], "beam_delivered", "W"),
            q(get(bootstrap, "unlimited_imports"), "seed_orbital_hardware", "kg")
            * Q(self.params["mercury_power"]["orbital_bus_specific_power_W_kg"], "W/kg")
            * q(integration, "mercury_orbit_to_surface_link.mean_bus_to_ground_dc", "")))
        return "Checked conditional Mercury campaigns against the surface-only supply and modeled mantle inventory"

    def selected_acceptance(self):
        integration = self.doc("integration")
        phase1 = get(integration, "phase1")
        phase1_params = self.params["phase1"]
        life = Q(self.params["collector"]["life_scenario_yr"], "yr")

        def launch_window():
            require(phase1["selected"] is True, "Phase 1 scenario is not selected")
            total = q(phase1, "mass.total_modeled_payload", "kg")
            launches = math.ceil((total / Q(phase1_params["net_payload_per_launch_kg"], "kg")).m_as(""))
            compare(q(phase1, "launches", ""), Q(launches, ""))
            window = life - Q(phase1_params["commissioning_years"], "yr")
            cadence = Q(phase1_params["surge_launches_per_year"], "1/yr")
            return self.bounded_constraint("Selected / Phase 1 launch window",
                                           launches / cadence, window, phase1["scenario_id"])

        def power_closure():
            count = self.mq(get(self.doc("mission"), "phases.phase1"), "count", "")
            aged = q(self.doc("collector"), "phases.phase1.hybrid_eol_scenario.bus_dc", "W")
            data = q(self.doc("beam"), "local_wired_compute.data_terminal_bus", "W")
            pump = q(self.doc("thermal"), "phase1.heat_transport.pump_power_from_bus_reserve", "W")
            useful = self.param("phase1_delivered_W", "W")
            demand = (useful + data) / phase1_params["wired_efficiency"]
            available = count * aged * phase1_params["illumination_availability"]
            compare(demand, available * phase1_params["bus_margin_factor"], upper=True)
            return compare(demand + pump, available, upper=True)

        def mercury_power():
            settings = self.params["mercury_power"]
            row = get(integration, "mercury_orbit_to_surface_link")
            run = get(integration, "phase2_orbital_power_bootstrap.combined_limits")
            require(run["selected"] is True and row["selected"] is True, "Missing selected Mercury cases")
            radius = self.param("R_mercury_m", "m")
            r = radius + Q(settings["rack_orbit_altitude_km"], "km").to("m")
            compare(q(row, "orbit_radius", "m"), r)
            angle = math.radians(settings["receiver_min_elevation_deg"])
            slant = (r**2 - (radius * math.cos(angle))**2)**0.5 - radius * math.sin(angle)
            compare(q(row, "slant_range", "m"), slant)
            wavelength = Q(settings["laser_wavelength_nm"], "nm").to("m")
            pupil = q(row, "filled_pupil", "m")
            compare(q(row, "first_null_ground_diameter", "m"), 2.44 * wavelength * slant / pupil)
            exitance = (q(row, "emitted_per_channel", "W") / (math.pi * pupil**2 / 4)).to("W/m^2")
            compare(q(row, "pupil_exitance", "W/m^2"), exitance)
            compare(exitance, Q(self.params["beam"]["optical_exitance_kW_m2"], "kW/m^2").to("W/m^2"), upper=True)
            contact = (math.acos((radius / r).m_as("") * math.cos(angle)) - angle) / math.pi
            sunlit = 1 - math.asin((radius / r).m_as("")) / math.pi
            link_eff = contact * sunlit * settings["laser_dc_to_optical"] * 0.837784869 * settings["receiver_optical_to_dc"]
            compare(q(row, "mean_bus_to_ground_dc", ""), Q(link_eff, ""))
            aphelion = self.param("a_mercury_AU", "") * self.au * (1 + self.params["constants"]["mercury_eccentricity"])
            geometric = (math.pi * (r**2 - radius**2) * self.flux(aphelion)
                       * settings["rack_solar_to_bus_efficiency"] * link_eff).to("W")
            slots = math.floor(math.pi / math.asin((Q(settings["rack_center_spacing_m"], "m") / (2 * r)).m_as("")))
            compare(q(row, "rack_slots", ""), Q(slots, ""))
            power_per_rack = Q(settings["rack_unit_kg"] * settings["orbital_bus_specific_power_W_kg"], "W")
            panel_area = (power_per_rack / (self.flux(aphelion) * settings["rack_solar_to_bus_efficiency"])).to("m^2")
            compare(q(row, "rack_sun_normal_collecting_area", "m^2"), panel_area)
            compare(panel_area**0.5, Q(settings["rack_center_spacing_m"], "m"), upper=True)
            compare(q(row, "geometric_annulus_dc_ceiling", "W"), geometric)
            ceiling = min(geometric, slots * power_per_rack * link_eff)
            compare(q(row, "delivered_dc_ceiling", "W"), ceiling)
            for case in get(integration, "phase2_orbital_power_bootstrap").values():
                compare(q(case, "peak_beam_available_to_industry", "W"), ceiling, upper=True)
            compare(q(run, "peak_surface_budget_utilization", ""), Q(1, ""), upper=True)
            compare(q(run, "ideal_surface_radiator_area", "m^2"),
                    4 * math.pi * radius**2 * settings["surface_radiator_max_planet_fraction"], upper=True)
            compare(q(run, "peak_factory_import_rate", "t/yr"),
                    Q(self.params["manufacturing"]["landed_factory_import_t_yr"], "t/yr"), upper=True)
            mu = self.param("GM_mercury_m3_s2", "m^3/s^2")
            # Conservation of angular momentum at the apsides of the injection arc.
            launch = (2 * mu * r / (radius * (radius + r)))**0.5
            dv = (mu / r)**0.5 - launch * radius / r
            compare(q(row, "rack_muzzle_speed", "m/s"), launch)
            compare(q(row, "rack_insertion_delta_v", "m/s"), dv)
            exhaust = Q(settings["rack_insertion_isp_s"], "s") * Q(1, "standard_gravity")
            fuel_ratio = math.expm1((dv / exhaust).m_as(""))
            compare(q(row, "rack_gross_launch_mass_per_net_kg", ""),
                    Q((1 + fuel_ratio) / settings["rack_package_payload_fraction"], ""))
            rail = (1 + fuel_ratio) * launch**2 / (2 * self.params["launcher"]["electrical_efficiency"])
            kick = fuel_ratio * exhaust**2 / (2 * settings["rack_insertion_efficiency"])
            transport = ((rail + kick) / settings["rack_package_payload_fraction"]).to("J/kg")
            compare(q(row, "rack_transport_energy_per_kg", "J/kg"), transport)
            process = q(self.doc("materials"), "phases.phase2.plant_specific_energy", "J/kg")
            receiver_ratio = settings["surface_hardware_kg_per_delivered_kW"] * settings["orbital_bus_specific_power_W_kg"] * link_eff / 1000
            compare(q(run, "rack_total_surface_specific_energy", "J/kg"), process * (q(row, "rack_gross_launch_mass_per_net_kg", "").m_as("") + receiver_ratio) + transport)
            seed_budget = self.param("seed_mass_kg", "kg") * Q(self.params["manufacturing"]["process_power_W_kg_factory"], "W/kg") * Q(settings["pilot_seed_launch_window_yr"], "yr")
            return compare((q(run, "seed_orbital_hardware", "kg") * (process * (q(row, "rack_gross_launch_mass_per_net_kg", "").m_as("") + receiver_ratio) + transport)).to("J"),
                           seed_budget.to("J"), upper=True)

        def seed_retirement():
            settings = self.params["mercury_power"]
            step = settings["stage_step_yr"]
            retirement = math.ceil(settings["factory_life_yr"] / step) * step
            seed_power = self.param("seed_mass_kg", "kg") * Q(
                self.params["manufacturing"]["process_power_W_kg_factory"], "W/kg")
            for case in get(integration, "phase2_orbital_power_bootstrap").values():
                elapsed = q(case, "elapsed_after_first_beamed_power", "yr").m_as("yr")
                ramp = {q(row, "year_after_bootstrap", "yr").m_as("yr"): row for row in case["ramp"]}
                for year in (0, retirement - step, retirement, elapsed):
                    if year <= elapsed:
                        require(year in ramp, f"{case['scenario_id']} is missing the year {year:g} checkpoint")
                for year, row in ramp.items():
                    expected = seed_power if year < retirement else Q(0, "W")
                    compare(q(row, "seed_generation", "W"), expected)
                    compare(q(row, "surface_supply", "W"), q(row, "beam_delivered", "W") + expected)
                compare(q(case, "final_surface_supply", "W"), q(ramp[elapsed], "surface_supply", "W"))
                compare(q(case, "final_beam_available_to_industry", "W"), q(ramp[elapsed], "beam_delivered", "W"))
            return f"All bootstrap cases stop crediting the landed generator at year {retirement:g}"

        def replacement_launcher():
            run = get(integration, "phase2_orbital_power_bootstrap.combined_limits")
            target = self.mq(get(self.doc("mission"), "phases.phase2"), "installed_mass", "kg")
            logistics = self.field(self.doc("logistics"), "launcher")
            specific = q(logistics, "eccentric_mercury_coplanar_apsidal_examples.phase2.aphelion.electrical_energy_per_kg", "J/kg")
            power = (target * specific / (life * self.params["launcher"]["net_payload_fraction"])).to("W")
            ceiling = q(integration, "mercury_orbit_to_surface_link.delivered_dc_ceiling", "W")
            return self.bounded_constraint("Selected / Phase 2 replacement launcher power",
                                           power, ceiling, run["scenario_id"])

        def coverage():
            row = get(self.doc("swarm"), "baseline_cases.phase2")
            require(row["selected"] is True, "Missing selected radial-lane scenario")
            capacity = q(row, "max_nominal_aperture_fraction_using_unique_lanes", "")
            compare(q(row, "shading.nominal_aperture_fraction", ""), capacity, upper=True)
            compare(q(row, "shading.analytic_captured_fraction", ""), capacity, upper=True)
            target = self.param("phase2_fraction_Lsun", "")
            return self.bounded_constraint("Selected / Phase 2 coverage under separation",
                                           target, capacity, row["scenario_id"])

        def reflector():
            rows = get(integration, "phase3_reflector_trade")
            selected = [row for row in rows if row["selected"] is True]
            require(len(selected) == 1, "Expected exactly one selected reflector")
            row = selected[0]
            settings = self.params["mercury_power"]
            density = Q(settings["reflector_selected_g_m2"], "g/m^2")
            compare(q(row, "film_only_density", "g/m^2"), density)
            mission = get(self.doc("mission"), "phases.phase3")
            incident = q(mission, "incident_target", "W") * settings["reflector_reflectivity"] * settings["reflector_optical_intercept"]
            output = incident * settings["reflector_converter_efficiency"] * phase1_params["wired_efficiency"]
            compare(q(row, "conditional_bus_output", "W"), output)
            thermal = self.params["thermal"]
            flux = self.sigma * thermal["radiator_emissivity"] * thermal["radiator_faces"] * Q(settings["reflector_radiator_K"], "K")**4
            panels = ((incident - output) / flux * Q(thermal["radiator_kg_m2"], "kg/m^2")).to("kg")
            compare(q(row, "minimum_clear_view_radiator_mass", "kg"), panels)
            aperture = q(mission, "installed_projected_area", "m^2")
            films = (aperture * density * settings["film_support_multiplier"]).to("kg")
            converters = aperture * settings["converter_aperture_share"] * self.param("collector_areal_density_kg_m2", "kg/m^2")
            compare(q(row, "active_mass", "kg"), films + converters + panels)
            surface = get(self.doc("materials"), "surface")
            recipe = self.params["mercury"]
            feed = max((films * settings["reflector_recipe"][e] + (converters + panels) * share)
                       / (recipe["recovery"][e] * q(surface, f"mantle_model_elemental_mass_fractions.{e}", ""))
                       for e, share in recipe["bulk_mass_fractions"].items())
            replacement = 1 + (Q(settings["reflector_recycling_horizon_yr"], "yr") / life).m_as("") * (1 - settings["reflector_recovery_fraction"])
            compare(q(row, "replacement_campaign_mantle_feed", "kg"), feed * replacement)
            return self.bounded_constraint("Selected / Phase 3 reflector feedstock", feed * replacement,
                                           q(surface, "mantle_inventory_upper_bound", "kg"), row["scenario_id"])

        for label, action in (
            ("Phase 1 launch window", launch_window), ("Phase 1 average power closure", power_closure),
            ("Mercury bootstrap power and transport closure", mercury_power),
            ("Mercury bootstrap seed generator retirement", seed_retirement),
            ("Phase 2 coverage under separation", coverage), ("Phase 2 replacement launcher power", replacement_launcher), ("Phase 3 reflector feedstock", reflector),
        ):
            self.check(f"Selected / {label}", action)

    def ring_clearance(self):
        swarm = self.doc("swarm")
        settings = self.params["swarm_ops"]
        side = self.param("collector_side_m", "m")
        minimum = side * (settings["keep_out_sides"] + 2 * settings["position_error_sides_per_unit"])
        lane_pitch = side * settings["lane_pitch_sides"]
        compare(lane_pitch, minimum, lower=True)
        for row in get(swarm, "baseline_cases").values():
            slots = q(row, "slots_per_full_ring", "").m_as("")
            inner = q(row, "inner_lane", "m")
            outer = q(row, "outer_lane", "m")
            radius = (inner + outer) / 2
            chord = 2 * inner * math.sin(math.pi / slots)
            compare(q(row, "same_slot_spacing", "m"), chord)
            compare(chord, minimum, lower=True)
            width = radius * settings["reference_band_fraction"]
            lanes = 1 + math.floor((width / lane_pitch).m_as(""))
            compare(q(row, "lanes_available_in_reference_band", ""), Q(lanes, ""))
            compare(q(row, "max_nominal_aperture_fraction_using_unique_lanes", ""),
                    (lanes * slots * side**2 / (4 * math.pi * radius**2)).to(""))
        return "Enforces center clearance under the paired position-error allowance"

    def retirement_factory(self, row, seed, power, energy):
        settings = self.params["manufacturing"]
        rate = min((power/energy).to("1/year"), Q(settings["factory_throughput_per_yr"], "1/year"),
                   math.log(2)/self.param("doubling_time_yr", "year"))
        compare(q(row, "engineering_doubling", "year"), (math.log(2)/rate).to("year"))
        share = settings["replication_capacity_share"]
        growth = share * rate.m_as("1/year")
        life = self.params["collector"]["life_scenario_yr"]
        seed_kg = seed.m_as("kg")
        closure = settings["factory_mass_closure"]
        cap = settings["landed_factory_import_t_yr"] * 1000 / (1-closure) if closure < 1 else math.inf
        materials = self.doc("materials")
        def balance(phase, case, cap_rate):
            phase_row = get(self.field(row, "factory_phases"), phase)
            design_energy = q(get(get(materials, "phases"), phase), "plant_specific_energy", "J/kg")
            compare(q(phase_row, "collector_rate_design_specific_energy", "J/kg"), design_energy)
            output_per_kg = (1-share) * min((power/design_energy).m_as("1/year"),
                                            settings["collector_throughput_per_yr"])
            milestone = get(phase_row, case)
            time = q(milestone, "time_after_pilot_at_factory_gate", "year").m_as("year")
            switch = max(0, math.log(cap_rate / (growth*seed_kg)) / growth)
            def mass(t):
                end = min(t, switch)
                exponential = seed_kg * math.exp(growth * end)
                return exponential + cap_rate*(t-switch) if t > switch else exponential
            def production(start, end):
                first = min(end, switch)
                integral = 0.0
                if start < first:
                    integral += mass(start) * math.expm1(growth*(first-start)) / growth
                if end > switch:
                    later = max(start, switch)
                    integral += (mass(later)+mass(end))/2 * (end-later)
                return Q(integral*output_per_kg, "kg")
            compare(q(milestone, "factory_mass_including_seed", "kg"), Q(mass(time), "kg"))
            compare(q(milestone, "collector_output_rate", "kg/year"), Q(mass(time)*output_per_kg, "kg/year"))
            compare(q(milestone, "cumulative_collector_mass", "kg"), production(0, time))
            target = q(get(get(materials, "phases"), phase), "collector_mass", "kg")
            window = min(time, life)
            linear_duration = max(0, min(window, time-switch))
            exp_duration = window - linear_duration
            end_mass = mass(time)
            active_integral = linear_duration * (end_mass - cap_rate*linear_duration/2) if linear_duration else 0
            if exp_duration:
                exp_end_mass = mass(min(time, switch))
                active_integral += exp_end_mass * -math.expm1(-growth*exp_duration) / growth
            compare(q(milestone, "active_collector_mass", "kg"), target)
            return compare(Q(active_integral*output_per_kg, "kg"), target)
        for phase in ("phase2", "phase3"):
            for case, limit in (("conditional_unlimited_factory_imports", math.inf),
                                ("landed_factory_import_cap_case", cap)):
                self.check(f"Mass / factory output vs timeline {phase} {case}", partial(balance, phase, case, limit))
        return "Recomputed factory growth and production inside the collector service window"

    def factory(self):
        row = self.doc("factory")
        seed = self.param("seed_mass_kg", "kg")
        power = q(row, "net_electrical_power_per_factory_mass", "W/kg")
        energy = q(row, "factory_specific_electrical_energy", "J/kg")
        if "replication_capacity_share" in row:
            return self.retirement_factory(row, seed, power, energy)
        rate = min(power / energy, q(row, "seed_throughput_limited_factory_output", "kg/year") / seed)
        compare(q(row, "seed_energy_limited_factory_output", "kg/year"), (seed * power / energy).to("kg/year"))
        compare(q(row, "engineering_doubling", "year"), (math.log(2) / rate).to("year"))
        collector_energy = q(row, "collector_specific_electrical_energy", "J/kg")
        closure = q(row, "factory_mass_closure_assumed", "").m_as("")
        cap = q(row, "landed_import_rate_cap_assumed", "kg/year")
        for phase in ("phase1", "phase2", "phase3"):
            target = get(self.field(row, "factory_phases"), phase)
            for label in ("engineering_unconstrained_optimal_switch", "engineering_import_capped_optimal_switch",
                          "provisional_equal_rates_optimal_switch"):
                def delivery():
                    run = get(target, label)
                    factory_mass = q(run, "switch_factory_mass", "kg")
                    growth = q(run, "switch_time", "year")
                    production = q(run, "post_switch_production_time", "year")
                    output = q(run, "collector_output_at_switch", "kg/year")
                    early = q(run, "collector_mass_made_before_switch", "kg")
                    replication = rate
                    if label.startswith("provisional"):
                        replication = math.log(2) / self.param("doubling_time_yr", "year")
                        compare(output, (factory_mass * replication).to("kg/year"))
                    else:
                        compare(output, (factory_mass * power / collector_energy).to("kg/year"), upper=True)
                    if "import_capped" in label and closure < 1:
                        cap_rate = cap / (1 - closure)
                        cap_mass = cap_rate / replication
                        transition = max(seed, min(factory_mass, cap_mass))
                        growth_expected = math.log((transition / seed).m_as("")) / replication + (factory_mass-transition)/cap_rate
                        spare_time = (factory_mass-transition)/cap_rate
                        spare_capacity = ((factory_mass+transition)/2-cap_mass)*spare_time
                        compare(early, (output/factory_mass * spare_capacity).to("kg"))
                    else:
                        growth_expected = math.log((factory_mass/seed).m_as("")) / replication
                        compare(early, Q(0, "kg"))
                    compare(growth, growth_expected.to("year"))
                    compare(q(run, "total_time", "year"), growth + production)
                    return compare(output * production + early, q(target, "cumulative_collector_mass", "kg"))
                self.check(f"Mass / factory output vs timeline {phase} {label}", delivery)
        return "Seed process power and throughput independently bound factory growth"

    def units(self):
        def validate(row):
            errors = []
            count = 0
            for path, value in walk(row):
                if isinstance(value, dict) and ("unit" in value or set(value) == {"value"}):
                    count += 1
                    try:
                        require(isinstance(value.get("unit"), str) and type(value.get("value")) in (int, float)
                                and math.isfinite(value["value"]), "expected finite numeric value and unit string")
                        Q(value["value"], ureg.parse_units(value["unit"])).to_base_units()
                    except Exception as exc:
                        errors.append(f"{path}: {exc}")
            require(count and not errors, "; ".join(errors) or "MISSING unit-bearing quantities")
            return f"Parsed {count} unit-bearing quantities"
        for name, row in self.outputs.items():
            self.check(f"Units / {name}", partial(validate, row))

    def interfaces(self):
        canonical = self.mapping["interfaces"]
        for name, spec in canonical.items():
            locations = spec["paths"]
            for doc, paths in locations.items():
                def verify():
                    row = self.doc(doc)
                    unit = spec["unit"]
                    expected = self.param(name, unit)
                    messages = []
                    for path in paths:
                        path = path.format(**self.inputs)
                        value = get(row, *path.split(" | "), search=False)
                        if path.startswith("sites.") and isinstance(value, dict):
                            actual = Q(float(path.removeprefix("sites.").removesuffix("_AU")), "astronomical_unit")
                        elif unit == "m" and path.endswith("collector_area"):
                            actual = quantity(value, "m^2")**0.5
                        elif doc == "swarm" and path == "collector_mass":
                            actual = quantity(value, "kg") / q(row, "collector_side", "m")**2
                        elif isinstance(value, dict) and value.get("unit") == "dimensionless" and unit == "astronomical_unit" and "radius_in_au" in path:
                            actual = Q(quantity(value, "").m_as(""), unit)
                        else:
                            actual = quantity(value, unit)
                        messages.append(compare(actual, expected, rel=INTERFACE_REL))
                    return "; ".join(messages)
                self.check(f"Interfaces / {doc} {name}", verify)

        for file, row in self.outputs.items():
            for path, value in walk(row):
                # A canonical field name declares its units through params.yaml.
                leaf = path.rsplit(".", 1)[-1]
                if leaf not in canonical or "." in leaf:
                    continue
                phase_override = f"phase1.{leaf}"
                name = phase_override if path.startswith("phase1.") and phase_override in canonical else leaf
                unit = canonical[name]["unit"]
                self.check(f"Interfaces / {file}:{path}", lambda: compare(
                    quantity(value, unit), self.param(name, unit), rel=INTERFACE_REL))

        def literal_hits(path):
            groups = {
                "orbit_radius_AU": r"radius|orbit|target",
                "collector_side_m": r"side|width|length|size",
                "collector_areal_density_kg_m2": r"density|sigma",
                "collector_conversion_eff": r"eta|eff|conversion",
                "seed_mass_kg": r"seed",
                "phase1_delivered_W": r"phase1|target|load",
                "phase2_fraction_Lsun": r"phase2|fraction|coverage",
                "phase3_fraction_Lsun": r"phase3|fraction|coverage",
            }
            hits = []
            for node in ast.walk(ast.parse(path.read_text())):
                if not isinstance(node, (ast.Assign, ast.AnnAssign, ast.keyword)):
                    continue
                expr = node.value
                if expr is None or not isinstance(expr, (ast.Constant, ast.Call)):
                    continue
                names = node.targets if isinstance(node, ast.Assign) else []
                label = (node.arg or "" if isinstance(node, ast.keyword) else
                         " ".join(ast.unparse(target) for target in names or [node.target])).lower()
                first = expr.args[0] if isinstance(expr, ast.Call) and expr.args else expr
                if isinstance(first, ast.Constant) and type(first.value) in (int, float):
                    for field, pattern in groups.items():
                        if not re.search(pattern, label):
                            continue
                        number = first.value
                        if (isinstance(expr, ast.Call) and len(expr.args) >= 2 and
                                isinstance(expr.args[1], ast.Constant) and isinstance(expr.args[1].value, str)):
                            try:
                                number = Q(number, expr.args[1].value).m_as(canonical[field]["unit"])
                            except (pint.PintError, ValueError):
                                continue
                        if math.isclose(number, self.inputs[field], rel_tol=INTERFACE_REL):
                            hits.append(f"{path.name}:{node.lineno} {label}={ast.unparse(expr)} ({field})")
            return ("WARN", "; ".join(hits)) if hits else "No baseline-valued numeric assignments in matching names"
        for path in sorted((ROOT / "calcs").glob("*.py")):
            self.check(f"Interfaces / literals {path.name}", partial(literal_hits, path))

    def literature(self):
        table = yaml.safe_load((HERE / "literature_bounds.yaml").read_text())
        for name, entry in table.items():
            def bound():
                unit = entry["unit"]
                value = (self.param(entry["param"], unit) if "param" in entry else
                         q(self.doc(entry["doc"]), entry["path"], unit)).m_as(unit)
                low, high = float(entry["min"]), float(entry["max"])
                status = "PASS" if low <= value <= high else entry["severity"]
                return status, f"{value:.8g} {unit} vs [{low:g}, {high:g}]. {entry['basis']}"
            self.check(f"Literature / {name}", bound)
        # Reachability is advisory and can differ across networks.
        from concurrent.futures import ThreadPoolExecutor
        urls = sorted({entry["source"] for entry in table.values()})
        with ThreadPoolExecutor(max_workers=6) as pool:
            probes = {url: pool.submit(probe_url, url) for url in urls}
            for url, future in probes.items():
                self.check(f"Source / {url}", future.result)

    def reproducibility(self):
        with tempfile.TemporaryDirectory(prefix="dyson-eval-") as directory:
            copy = Path(directory) / "design"
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(
                ".git", ".agents", ".aws", ".codex", ".venv*", "evals", "runs", "__pycache__", "out",
                "*.step", "*.stp", "*.stl", "*_render.png"))
            env = {**os.environ, "PATH": str(Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", ""),
                   "PYTHON": sys.executable, "MPLBACKEND": "Agg", "PYTHONHASHSEED": "0",
                   "SOURCE_DATE_EPOCH": "0", "MPLCONFIGDIR": str(Path(directory) / "mpl")}
            has_makefile = (copy / "Makefile").exists()
            has_make = shutil.which("make") is not None
            if has_makefile and not has_make:
                self.check("Reproducibility / make availability", lambda: (
                    "WARN", "make is unavailable; exercising calcs/run_all.py directly"))
            if has_makefile and has_make:
                cmd = ["make", "all", f"PYTHON={sys.executable}"]
            elif (copy / "calcs/run_all.py").exists():
                cmd = [sys.executable, "calcs/run_all.py"]
            else:
                raise Missing("Makefile or calcs/run_all.py; add an official build entry point")
            # Support recipes that use a workspace-relative venv.
            executable = Path(sys.executable)
            if executable.parent.name == "bin" and executable.parent.parent.name.startswith(".venv"):
                (copy / executable.parent.parent.name).symlink_to(executable.parent.parent, target_is_directory=True)
            run = subprocess.run(cmd, cwd=copy, env=env, text=True, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, timeout=180)
            require(run.returncode == 0, f"{cmd[:2]} exited {run.returncode}: {' '.join(run.stdout.splitlines()[-10:])}")
            regenerated = {p.name: json.loads(p.read_text()) for p in sorted((copy / "calcs/out").glob("*.json"))}
            missing = [prefix for prefix in self.mapping["files"].values()
                       if not any(name.startswith(prefix + "_") or name == prefix for name in regenerated)]
            require(not missing, f"MISSING rebuilt JSON prefixes {missing}")
            require(regenerated.keys() == self.outputs.keys(),
                    f"Snapshot/rebuild JSON filenames differ: {sorted(regenerated.keys() ^ self.outputs.keys())}")
            changed = [key for key, value in regenerated.items() if value != self.outputs[key]]
            require(not changed, f"Clean build changes parsed JSON in {', '.join(changed)}; refresh workspace outputs")
            for pattern in ("*.step", "*.stl", "*_render.png"):
                require(any(p.stat().st_size for p in (copy / "cad").glob(pattern)),
                        f"MISSING regenerated cad/{pattern}")
            return f"Clean {cmd[0]} rebuilt {len(regenerated)} matching JSON outputs and all CAD artifact types"

    def cad(self):
        for pattern in ("*.step", "*.stl", "*_render.png"):
            paths = sorted((ROOT / "cad").glob(pattern))
            if not paths:
                self.check(f"CAD / {pattern}", lambda: ("FAIL", f"MISSING cad/{pattern}; build CAD"))
            for path in paths:
                def validate():
                    require(path.stat().st_size > 0, "Empty CAD artifact")
                    if path.suffix == ".stl":
                        mesh = trimesh.load_mesh(path)
                        require(len(mesh.faces) > 0, "STL contains no triangles")
                        result = f"{len(mesh.faces)} triangles, watertight={mesh.is_watertight}, winding_consistent={mesh.is_winding_consistent}"
                        return ("PASS" if mesh.is_watertight and mesh.is_winding_consistent else "WARN", result)
                    if path.suffix == ".png":
                        with path.open("rb") as image:
                            require(image.read(8) == b"\x89PNG\r\n\x1a\n", "Invalid PNG signature")
                    return f"{path.stat().st_size} bytes"
                self.check(f"CAD / {path.name}", validate)

    def completeness(self):
        config = self.mapping["rubric"]
        design = ROOT / "DESIGN.md"
        headings = list(re.finditer(r"^(#{2,6})\s+(.+)$", design.read_text(), re.M)) if design.exists() else []
        body = design.read_text() if design.exists() else ""
        def score(content):
            words = "one two three four five six seven eight nine ten eleven twelve".split()
            content = re.sub(r"\b(" + "|".join(words) + r")(?=[ -]+(?:years?|months?|days?|hours?))",
                             lambda match: str(words.index(match[0].lower()) + 1), content, flags=re.I)
            content = re.sub(r"10[⁰¹²³⁴⁵⁶⁷⁸⁹]+", "10", content)
            result = {}
            for name, patterns in config["signals"].items():
                result[name] = all(re.search(pattern, content, re.I | re.M) for pattern in patterns)
            passed = sum(result.values())
            missing = ", ".join(name for name, found in result.items() if not found)
            return ("FAIL", f"{passed}/{len(result)}; missing evidence for {missing}") if missing else (
                "PASS", f"{passed}/{len(result)} evidence signals present")
        for path in sorted((ROOT / "notes").glob("[0-9][0-9]_*.md")):
            if path.name[:2] not in config["sections"]:
                self.check(f"Rubric / {path.name}", lambda: score(path.read_text()))
        for number, title in config["sections"].items():
            notes = sorted((ROOT / "notes").glob(f"{number}_*.md"))
            if not notes and number not in config.get("design_only", []):
                self.check(f"Rubric / notes {number}", lambda: ("FAIL", f"MISSING notes/{number}_*.md"))
            for path in notes:
                self.check(f"Rubric / {path.name}", lambda: score(path.read_text()))
            def subsystem():
                for index, heading in enumerate(headings):
                    label = heading[2]
                    if re.match(rf"^(?:(?:subsystem|section)\s+)?{number}\b", label, re.I) or re.search(title, label, re.I):
                        end = next((later.start() for later in headings[index+1:] if len(later[1]) <= len(heading[1])), len(body))
                        return score(body[heading.end():end])
                raise Missing(f"DESIGN.md section {number} ({title}); name the section or update the rubric heading pattern")
            self.check(f"Rubric / DESIGN.md {number}", subsystem)

    def run(self):
        if any("provisional_radius" in row for row in self.outputs.values() if isinstance(row, dict)):
            self.check("Physics / Earth delivery", partial(self.mission_power, "earth"))
        self.check("Selected / audit", self.selected_acceptance)
        for name, fn in (
            ("Physics / local delivery", partial(self.mission_power, "local")),
            ("Physics / later phase power", self.later_phase_power),
            
            ("Physics / collector electrical power", self.collector_power),
            ("Physics / swarm orbit", self.orbits),
            ("Physics / ring pair clearance and capacity", self.ring_clearance),
            ("Physics / thermal", self.thermal), ("Physics / beam links", self.beaming),
            ("Physics / Earth–Mercury Hohmann transfer", self.launch),
            ("Mass / closure", self.mass), ("Mass / factory rate", self.factory),
            ("Physics / Mercury campaign constraints", self.mercury_feasibility),
            ("Units / audit", self.units), ("Interfaces / audit", self.interfaces),
            ("Literature / audit", self.literature), ("Reproducibility / clean build", self.reproducibility),
            ("CAD / audit", self.cad), ("Rubric / audit", self.completeness),
        ):
            self.check(name, fn)


def probe_url(url):
    try:
        run = subprocess.run(["curl", "-fsSL", "--connect-timeout", "4", "--max-time", "10",
                              "-o", os.devnull, "-w", "%{http_code}", url],
                             capture_output=True, text=True, timeout=12)
        if run.returncode:
            return "WARN", f"curl HTTP {run.stdout or 'unknown'}; {run.stderr.strip()}"
        return "PASS", f"curl GET HTTP {run.stdout}"
    except (OSError, subprocess.TimeoutExpired) as exc:
        return "WARN", f"Could not verify source with curl: {exc}"


def main():
    try:
        suite = Suite()
    except Exception as exc:
        results = [Result("Configuration", "FAIL", f"{type(exc).__name__}: {exc}")]
    else:
        suite.run()
        results = suite.results
    counts = {status: sum(row.status == status for row in results) for status in ("PASS", "FAIL", "WARN", "KNOWN_LIMIT")}
    summary = " / ".join(f"{count} {status}" for status, count in counts.items())
    (HERE / "results.json").write_text(json.dumps({"summary": counts, "checks": [asdict(row) for row in results]},
                                                  indent=2, ensure_ascii=False) + "\n")
    table = ["| Status | Check | Message |", "| --- | --- | --- |"]
    def cell(value):
        return " ".join(value.splitlines()).replace("|", r"\|").replace("<", "&lt;").replace(">", "&gt;")
    table.extend(f"| {row.status} | {cell(row.check)} | {cell(row.message)} |" for row in results)
    (HERE / "results.md").write_text("# Dyson swarm evaluation\n\n" + summary + "\n\n" + "\n".join(table) + "\n")
    print(f"{'Status':<6} {'Check':<54} Message")
    for row in results:
        print(f"{row.status:<6} {row.check:<54} {' '.join(row.message.splitlines())}")
    print(f"\n{summary}")
    return int(bool(counts["FAIL"]))


if __name__ == "__main__":
    sys.exit(main())
