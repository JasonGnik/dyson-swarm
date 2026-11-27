"""Mercury feedstock, plant sizing and resource limits. Run from calcs/."""

from math import pi

from scipy.integrate import quad

from common import P, Q_, read_output, save, ureg

C, B = P["constants"], P["baseline"]
L = Q_(C["L_sun_W"], "W")
au = Q_(C["AU_m"], "m")
mass = Q_(C["M_mercury_kg"], "kg")
radius = Q_(C["R_mercury_m"], "m")
gm = Q_(C["GM_mercury_m3_s2"], "m^3/s^2")
areal_density = Q_(B["collector_areal_density_kg_m2"], "kg/m^2")
M = P["mercury"]


def flux(distance):
    return (L / (4 * pi * distance**2)).to("kW/m^2")


def fraction(value):
    return Q_(value, ureg.dimensionless)


# Nittler et al. (2018), table 2.1. Element/Si mass ratios (XRS where available,
# northern GRS for O, Na and Cl); C and K enter as absolute abundances.
ratios = {"Si": 1, "Mg": 0.436, "Al": 0.268, "S": 0.076, "Ca": 0.165,
          "Ti": 0.012, "Cr": 0.006, "Mn": 0.004, "Fe": 0.053,
          "Na": 0.12, "Cl": 0.0057, "O": 1.2}
absolute = {"C": 0.014, "K": 0.001288}
si = (1 - sum(absolute.values())) / sum(ratios.values())
surface = {element: si * ratio for element, ratio in ratios.items()} | absolute

# Hauck et al. (2013), two uniform layers on either side of the liquid-core
# boundary. Infer core density by mass closure with the outer-shell density.
# The outer shell can include solid sulfide, so its mass is an inventory ceiling.
core_radius = Q_(2020, "km").to("m")
shell_density = Q_(3380, "kg/m^3")
shell_mass = 4 * pi / 3 * (radius**3 - core_radius**3) * shell_density
core_fraction = ((mass - shell_mass) / mass).to_base_units().magnitude
crust_depth = Q_(26, "km")
crust_density = Q_(2974, "kg/m^3")
crust_mass = (4 * pi / 3 * (radius**3 - (radius - crust_depth)**3)
              * crust_density).to("kg")
mantle_cap = shell_mass - crust_mass

# Integrate G M(<r) dm/r. Use normalized radius x = r/R and mass m = M(<r)/M.
x_core = (core_radius / radius).to_base_units().magnitude
outer_coefficient = (1 - core_fraction) / (1 - x_core**3)


def shell_integrand(x):
    enclosed = core_fraction + outer_coefficient * (x**3 - x_core**3)
    return enclosed * 3 * outer_coefficient * x


binding_uniform = (3 / 5 * gm * mass / radius).to("J")
binding_layered = (
    gm * mass / radius
    * (3 / 5 * core_fraction**2 / x_core + quad(shell_integrand, x_core, 1)[0])
).to("J")
escape_energy = (gm / radius).to("MJ/kg")
escape_speed = (2 * gm / radius) ** 0.5

# Nittler table 2.2 / experimental pre-melting mantle analogues. Convert mean
# oxide wt% to metals and reserve 7 wt% S + 1 wt% elemental Fe (Fig. 2.6).
molar_mass = {"Al": Q_(26.982, "g/mol"), "Si": Q_(28.085, "g/mol"),
              "Fe": Q_(55.845, "g/mol"), "O": Q_(15.999, "g/mol")}
mantle = {}
for element, oxide_wt_pct, metal_atoms, oxygen_atoms in (
    ("Al", (4.57 + 4.24) / 2, 2, 3),
    ("Si", (53.67 + 51.98) / 2, 1, 2),
    ("Fe", (0.02 + 0.03) / 2, 1, 1),
):
    metal = metal_atoms * molar_mass[element]
    metal_share = (metal / (metal + oxygen_atoms * molar_mass["O"])).magnitude
    mantle[element] = 0.92 * oxide_wt_pct / 100 * metal_share
mantle["Fe"] += 0.01

# Engineering scenarios, pending a bill of materials and pilot assay. Recovery
# includes all separation, purification and fabrication losses. Imports include
# trace dopants, electronics and polymers; their production is out of scope.
recipe = M["bulk_mass_fractions"]
specialty_share = M["specialty_mass_fraction"]
if abs(sum(recipe.values()) + specialty_share - 1) > 1e-9:
    raise ValueError("Collector recipe must sum to one")
recovery = M["recovery"]
feed_factors = {e: recipe[e] / (surface[e] * recovery[e]) for e in recipe}
limiting = max(feed_factors, key=feed_factors.get)
oxygen_yield = fraction(M["oxygen_yield_kg_per_kg_ore"])
excavation = Q_(M["excavation_kWh_kg_ore"], "kWh/kg")
beneficiation = Q_(M["beneficiation_kWh_kg_ore"], "kWh/kg")
# Optimistic bulk-reactor sensitivity per kg O2 evolved, including melt heat.
mre_low, mre_high = Q_(10, "kWh/kg"), Q_(30, "kWh/kg")
mre_nominal = Q_(M["reduction_kWh_kg_oxygen"], "kWh/kg")
faraday = Q_(96485.33212, "C/mol")
mre_voltage = Q_(4, "V")
mre_current_efficiency = fraction(0.70)
mre_electrolysis_only = (
    4 * faraday * mre_voltage / (2 * molar_mass["O"] * mre_current_efficiency)
).to("kWh/kg")
# Incremental purification of tapped products, per kg finished element.
# Excludes primary metal reduction (already charged to MRE).
refining = {metal: Q_(energy, "kWh/kg") for metal, energy in M["refining_kWh_kg_metal"].items()}
film_energy = Q_(M["aperture_fabrication_kWh_m2"], "kWh/m^2")
pv_efficiency = fraction(M["surface_pv_efficiency"])
illumination = fraction(M["surface_illumination"])
eccentricity = fraction(C["mercury_eccentricity"])
a = C["a_mercury_AU"] * au
peri_flux = flux(a * (1 - eccentricity))
aph_flux = flux(a * (1 + eccentricity))


def resource_budget(area, accessible_crust=crust_mass):
    collector = (area * areal_density).to("kg")
    demand = {e: collector * recipe[e] for e in recipe}
    crust_only = collector * feed_factors[limiting]
    crust = min(crust_only, accessible_crust)
    shortfall = {e: max(Q_(0, "kg"), demand[e] - crust * surface[e] * recovery[e])
                 for e in recipe}
    mantle_needed = max(shortfall[e] / (mantle[e] * recovery[e]) for e in recipe)
    return {
        "area": area.to("km^2"),
        "collector_mass": collector,
        "finished_mercury_products": demand,
        "specialty_material_requiring_local_equivalent": collector * specialty_share,
        "crust_equivalent_feed": crust_only,
        "crust_equivalent_fraction_of_inventory": (crust_only / crust_mass).to("percent"),
        "crust_first_feed": crust,
        "supplemental_mantle_feed": mantle_needed,
        "combined_feed": crust + mantle_needed,
        "mantle_fraction_of_upper_inventory": (mantle_needed / mantle_cap).to("percent"),
        "mantle_only_equivalent_feed": collector * max(
            recipe[e] / (mantle[e] * recovery[e]) for e in recipe
        ),
    }


def operations(budget):
    ore = budget["combined_feed"]
    metals = budget["finished_mercury_products"]
    energy = {
        "excavation": ore * excavation,
        "beneficiation": ore * beneficiation,
        "bulk_reduction": ore * oxygen_yield * mre_nominal,
        "refining": sum(metals[e] * refining[e] for e in recipe),
        "aperture_fabrication": budget["area"] * film_energy,
        "specialty_fabrication_allowance": (
            budget["specialty_material_requiring_local_equivalent"]
            * Q_(M["specialty_fabrication_MJ_kg"], "MJ/kg")
        ),
    }
    total = sum(energy.values()).to("PJ")
    return {
        **budget,
        "oxygen_coproduct": (ore * oxygen_yield).to("kg"),
        "energy_by_process": {key: value.to("PJ") for key, value in energy.items()},
        "plant_energy": total,
        "plant_specific_energy": (total / budget["collector_mass"]).to("MJ/kg"),
    }


moon_escape = Q_(2.38, "km/s")  # NASA Moon fact sheet
bennu_escape = Q_(0.2, "m/s")  # Bierhaus et al. (2020), classical estimate
# NASA 2025 review: >20 g O2/kWh thermal, reciprocal gives an upper threshold
# for measured reactor heat alone. Fluorinated plasma paper gives lab power/rate.
carbothermal_threshold = (1 / Q_(20, "g/kWh")).to("kWh/kg")
fluorine_lab = Q_(4, "kWh/g").to("kWh/kg")
mit_mre = (Q_(14, "kW") * Q_(1, "yr") / Q_(1000, "kg")).to("kWh/kg")

def main():
    mission = read_output("01_mission")["phases"]
    accessible_crust_fraction = fraction(M["accessible_crust_fraction"])
    phases = {
        phase: operations(resource_budget(mission[phase]["installed_projected_area"],
                                          accessible_crust_fraction * crust_mass))
        for phase in ("phase2", "phase3")
    }
    pilot = operations(resource_budget(
        Q_(B["collector_side_m"], "m")**2 * P["manufacturing"]["reference_pilot_collectors"]
    ))
    save("05_mercury_materials", {
        "surface": {
            "sunlight_intercepted_by_planet_at_aphelion": (aph_flux * pi * radius**2).to("W"),
            "surface_solar_electric_ceiling_at_aphelion": (
                aph_flux * pi * radius**2 * pv_efficiency
            ).to("W"),
            "elemental_mass_fractions": {e: fraction(x) for e, x in surface.items()},
            "contained_per_tonne": {e: (x * Q_(1, "metric_ton")).to("kg") for e, x in surface.items()},
            "recoverable_metal_per_tonne": {
                e: (surface[e] * recovery[e] * Q_(1, "metric_ton")).to("kg") for e in recipe
            },
            "mantle_model_elemental_mass_fractions": {e: fraction(x) for e, x in mantle.items()},
            "core_mass_fraction": fraction(core_fraction),
            "outer_shell_mass": shell_mass.to("kg"),
            "crust_inventory": crust_mass,
            "mantle_inventory_upper_bound": mantle_cap.to("kg"),
            "uniform_sphere_binding_energy": binding_uniform,
            "two_layer_binding_energy": binding_layered,
            "escape_speed": escape_speed.to("km/s"),
            "escape_energy_per_kg": escape_energy,
            "dayside_surface_temperature_nominal": Q_(700, "K"),
            "nightside_surface_temperature_nominal": Q_(100, "K"),
            "polar_radar_bright_temperature_peaks": {
                "annual_average": Q_(100, "K"), "annual_maximum": Q_(170, "K")
            },
            "sun_normal_flux": {"perihelion": peri_flux, "at_semimajor_axis": flux(a),
                                "aphelion": aph_flux},
        },
        "comparison": {
            "earth_orbit_flux": flux(au),
            "moon_escape_speed": moon_escape,
            "moon_escape_energy_per_kg": (moon_escape**2 / 2).to("MJ/kg"),
            "bennu_escape_speed": bennu_escape,
            "bennu_escape_energy_per_kg": (bennu_escape**2 / 2).to("J/kg"),
        },
        "assumptions": {
            "collector_mass_recipe": {e: fraction(x) for e, x in recipe.items()} |
                                     {"specialty": fraction(specialty_share)},
            "overall_elemental_recovery": {e: fraction(x) for e, x in recovery.items()},
            "crust_feed_per_finished_collector_by_element": {
                e: fraction(x) for e, x in feed_factors.items()
            },
            "limiting_element": limiting,
            "surface_pv_efficiency": pv_efficiency,
            "effective_illumination": illumination,
            "oxygen_yield_per_ore": oxygen_yield,
            "phase2_and_3_target_basis": "net intercepted sunlight via mission coverage proxy",
            "phase3_crust_access_sensitivity_fraction": accessible_crust_fraction,
        },
        "specific_energy": {
            "excavation_per_ore": excavation,
            "beneficiation_per_ore": beneficiation,
            "MRE_per_oxygen_low_nominal_high": [mre_low, mre_nominal, mre_high],
            "MRE_nominal_per_ore": mre_nominal * oxygen_yield,
            "MRE_electrolysis_only_Faraday_check": mre_electrolysis_only,
            "MRE_Faraday_check_cell_voltage": mre_voltage,
            "MRE_Faraday_check_current_efficiency": mre_current_efficiency,
            "MIT_small_MRE_plant_per_oxygen": mit_mre,
            "carbothermal_thermal_only_per_oxygen_upper_threshold": carbothermal_threshold,
            "fluorinated_plasma_lab_per_oxygen": fluorine_lab,
            # Maharaj et al. (2020) lunar flowsheet, co-producing silicon and O2.
            "fluorine_flowsheet_electricity_per_ore": Q_(29, "MJ/kg").to("kWh/kg"),
            "fluorine_flowsheet_cooling_duty_per_ore": Q_(17, "MJ/kg").to("kWh/kg"),
            "fluorine_flowsheet_electricity_per_oxygen": (
                Q_(29, "MJ/kg") / fraction(0.32)
            ).to("kWh/kg"),
            "incremental_refining_per_finished_element": refining,
            "terrestrial_primary_reduction_benchmarks": {
                "Al_US_DOE_smelting": Q_(15.58, "kWh/kg"),
                "Si_metallurgical_grade_range": [Q_(10.5, "kWh/kg"), Q_(13, "kWh/kg")],
            },
            "thin_film_fabrication_per_area": film_energy,
            "thin_film_fabrication_per_collector_mass": (film_energy / areal_density).to("kWh/kg"),
        },
        "phases": phases,
        "reference_pilot": pilot,
    })


if __name__ == "__main__":
    main()
