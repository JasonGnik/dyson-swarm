"""Cohort screen for a Mercury-orbit industrial power supply."""
import math

from common import P, Q_

SETTINGS = P["mercury_power"]
SECONDS_PER_YEAR = Q_(1, "year").m_as("s")


def feedback(target, collector_energy, outbound_surface_energy, seed, pilot_year, mode, link):
    """Track deployed capacity, its upstream energy cost, and commissioning delays."""
    factory = P["manufacturing"]
    launcher = P["launcher"]
    step = SETTINGS["stage_step_yr"]
    years = round(SETTINGS["horizon_yr"] / step)
    delay = 1 + math.ceil(launcher["capture_and_deployment_years"] / step)
    life = math.ceil(P["collector"]["life_scenario_yr"] / step)
    factory_life = math.ceil(SETTINGS["factory_life_yr"] / step)
    rack_delay = 1 + math.ceil(SETTINGS["rack_deployment_yr"] / step)
    seconds = step * SECONDS_PER_YEAR
    specific_power = SETTINGS["orbital_bus_specific_power_W_kg"] * link["mean_bus_to_ground_dc"]
    receiver_ratio = SETTINGS["surface_hardware_kg_per_delivered_kW"] * specific_power / 1000
    factory_energy = factory["factory_specific_energy_MJ_kg"] * 1e6
    # Fabricate both orbital hardware and landed receiver/storage/radiator hardware.
    rack_transport = link["rack_transport_energy_per_kg"].m_as("J/kg")
    power_energy = collector_energy * (link["rack_gross_launch_mass_per_net_kg"] + receiver_ratio) + rack_transport
    beam_ceiling = link["delivered_dc_ceiling"].m_as("W")
    max_racks = beam_ceiling / specific_power
    seed_power = factory["process_power_W_kg_factory"] * seed
    seed_window = SETTINGS["pilot_seed_launch_window_yr"]
    rack_material_ratio = link["rack_gross_launch_mass_per_net_kg"] + receiver_ratio
    seed_racks = min(seed_power * seed_window * SECONDS_PER_YEAR / power_energy,
                     seed * seed_window * factory["collector_throughput_per_yr"] / rack_material_ratio)
    surface_area = 4 * math.pi * P["constants"]["R_mercury_m"]**2
    radiator_flux = (P["thermal"]["radiator_emissivity"] * P["constants"]["sigma_SB"]
                     * SETTINGS["surface_radiator_K"]**4)
    heat_fraction = SETTINGS["minimum_surface_heat_fraction"]
    heat_limited_draw = (surface_area * SETTINGS["surface_radiator_max_planet_fraction"]
                         * radiator_flux / heat_fraction)
    facility, racks, payload = seed, seed_racks, 0.
    new_facility = [0.] * (years + delay + factory_life + 1)
    new_racks = new_facility.copy()
    new_payload = new_facility.copy()
    new_facility[0], new_racks[0] = seed, seed_racks
    imports = peak_import_rate = 0.
    total_payload = 0.
    total_racks = seed_racks
    milestones = []
    peak_surface = peak_beam = peak_heat = peak_utilization = peak_capture = 0.
    capture_energy = Q_(launcher["capture_specific_energy_MJ_kg"], "MJ/kg").m_as("J/kg")
    receiver_heat_per_watt = 1 / SETTINGS["receiver_optical_to_dc"] - 1
    next_report = 1
    reached = None
    for index in range(years + 1):
        if index:
            facility += new_facility[index] - (new_facility[index - factory_life] if index >= factory_life else 0)
            racks += new_racks[index] - (new_racks[index - life] if index >= life else 0)
            payload += new_payload[index] - (new_payload[index - life] if index >= life else 0)
        available_beam = min(beam_ceiling, max(0., racks) * specific_power)
        supplied = available_beam
        if mode in ("surface_heat_cap", "combined_limits"):
            # Duty-cycle transmitters to avoid depositing unused optical power.
            supplied = min(supplied, heat_limited_draw / (1 + receiver_heat_per_watt / heat_fraction))
        peak_beam = max(peak_beam, supplied)
        # The landed generator retires with the original plant. Daughter plants
        # draw from the orbital link and add no surface generation.
        seed_generation = seed_power if index < factory_life else 0.
        surface = seed_generation + supplied
        budget = min(surface, heat_limited_draw) if mode in ("surface_heat_cap", "combined_limits") else surface
        new_power_milestone = surface >= seed_power * 10**next_report
        if index in (0, factory_life - 1, factory_life, years) or new_power_milestone or payload >= target:
            milestones.append({"year_after_bootstrap": Q_(index * step, "yr"),
                               "seed_generation": Q_(seed_generation, "W"),
                               "surface_supply": Q_(surface, "W"),
                               "beam_delivered": Q_(supplied, "W"),
                               "deployed_power_hardware": Q_(racks, "kg"),
                               "active_collector_mass": Q_(payload, "kg")})
            if index and new_power_milestone:
                next_report += 1
        if payload >= target:
            reached = pilot_year + Q_(index * step, "yr")
            break
        if index == years:
            break

        factory_product = min(budget * seconds * SETTINGS["factory_build_share"] / factory_energy,
                              facility * factory["factory_throughput_per_yr"] * step)
        import_share = 1 - factory["factory_mass_closure"]
        if mode in ("landed_import_cap", "combined_limits") and import_share > 0:
            factory_product = min(factory_product, factory["landed_factory_import_t_yr"] * 1000 * step / import_share)
        imports += factory_product * import_share
        peak_import_rate = max(peak_import_rate, factory_product * import_share / step)
        new_facility[index + delay] += factory_product

        # Separate equipment lines for factory hardware and collector products.
        # The two collector products compete for the same fabrication line.
        machine_mass = facility * factory["collector_throughput_per_yr"] * step
        rack_product = min(machine_mass * SETTINGS["power_hardware_throughput_share"] / rack_material_ratio,
                           budget * seconds * SETTINGS["power_build_share"] / power_energy,
                           max(0., max_racks - racks - sum(new_racks[index + 1:index + rack_delay])))
        collector_product = min(
            (budget * seconds - factory_product * factory_energy - rack_product * power_energy)
            / outbound_surface_energy,
            machine_mass - rack_product * rack_material_ratio,
        )
        new_racks[index + rack_delay] += rack_product
        new_payload[index + delay] += collector_product
        total_racks += rack_product
        total_payload += collector_product
        surface_draw = (
            factory_product * factory_energy + rack_product * power_energy
            + collector_product * outbound_surface_energy
        ) / seconds
        received = max(0., surface_draw - seed_generation)
        peak_surface = max(peak_surface, surface_draw)
        if surface > 0:
            peak_utilization = max(peak_utilization, surface_draw / surface)
        peak_heat = max(peak_heat, heat_fraction * surface_draw + receiver_heat_per_watt * received)
        # Outbound endpoint tugs must supply this independently at 0.55 AU.
        peak_capture = max(peak_capture, collector_product * capture_energy / seconds)

    heat = peak_heat
    radiator_area = heat / radiator_flux
    return {
        "scenario_id": f"low_mercury_orbit_{mode}", "selected": mode == "combined_limits",
        "conditional_elapsed": reached, "ramp": milestones,
        "inventory_boundary": "Outbound inventory assumes endpoint tugs are supplied separately. Their power and deployment remain unprovisioned.",
        "operational_milestone_elapsed": None,
        "peak_beam_available_to_industry": Q_(peak_beam, "W"),
        "peak_surface_budget_utilization": peak_utilization,
        "peak_outbound_endpoint_tug_power_unprovisioned": Q_(peak_capture, "W"),
        "rack_total_surface_specific_energy": Q_(power_energy, "J/kg"),
        "outbound_surface_specific_energy": Q_(outbound_surface_energy, "J/kg"),
        "seed_orbital_hardware": Q_(seed_racks, "kg"),
        "seed_surface_receiver_hardware": Q_(seed_racks * receiver_ratio, "kg"),
        "elapsed_after_first_beamed_power": Q_(index * step, "yr"),
        "final_collector_mass": Q_(payload, "kg"),
        "final_factory_mass": Q_(facility, "kg"),
        "final_beam_available_to_industry": Q_(supplied, "W"),
        "final_surface_supply": Q_(surface, "W"),
        "total_power_racks_made": Q_(total_racks, "kg"),
        "total_collector_mass_made": Q_(total_payload, "kg"),
        "peak_factory_import_rate": Q_(peak_import_rate, "kg/yr"),
        "landed_factory_imports": Q_(imports, "kg"),
        "peak_surface_draw": Q_(peak_surface, "W"),
        "surface_heat_limited_draw": Q_(heat_limited_draw, "W"),
        "minimum_surface_heat": Q_(heat, "W"),
        "ideal_surface_radiator_area": Q_(radiator_area, "m^2"),
        "radiator_area_in_Mercury_surfaces": radiator_area / surface_area,
    }


def reflector_trade(mission, materials):
    """Film/converter sizing floor with explicit material and radiation-pressure screens."""
    footprint = mission["installed_projected_area"]
    density = Q_(P["baseline"]["collector_areal_density_kg_m2"], "kg/m^2")
    converter_share = SETTINGS["converter_aperture_share"]
    converter_area = footprint * converter_share
    conversion = converter_area * density
    # Ideal receiver coupling and clear view to space give a cooling floor.
    intercepted = mission["incident_target"]
    optical_input = intercepted * SETTINGS["reflector_reflectivity"] * SETTINGS["reflector_optical_intercept"]
    converter_output = optical_input * SETTINGS["reflector_converter_efficiency"]
    bus_output = converter_output * P["phase1"]["wired_efficiency"]
    heat = optical_input - bus_output
    thermal = P["thermal"]
    radiator_flux = Q_(
        thermal["radiator_faces"] * thermal["radiator_emissivity"] * P["constants"]["sigma_SB"]
        * SETTINGS["reflector_radiator_K"]**4, "W/m^2")
    radiator_area = (heat / radiator_flux).to("m^2")
    radiator_mass = radiator_area * Q_(thermal["radiator_kg_m2"], "kg/m^2")
    surface = materials["surface"]
    grades = surface["mantle_model_elemental_mass_fractions"]
    recovery = P["mercury"]["recovery"]
    life = Q_(P["collector"]["life_scenario_yr"], "yr")
    reflectivity = SETTINGS["reflector_reflectivity"]
    results = []
    for grams in SETTINGS["film_g_m2"]:
        installed_density = SETTINGS["film_support_multiplier"] * Q_(grams, "g/m^2")
        film = installed_density * footprint
        demand = {
            element: film * SETTINGS["reflector_recipe"][element] + (conversion + radiator_mass) * share
            for element, share in P["mercury"]["bulk_mass_fractions"].items()
        }
        feed = max(demand[e] / (grades[e].m_as("") * recovery[e]) for e in demand)
        beta = ((1 + reflectivity) * P["constants"]["L_sun_W"]
                / (4 * math.pi * P["constants"]["c_m_s"] * P["constants"]["GM_sun_m3_s2"]
                   * installed_density.m_as("kg/m^2")))
        inventory = (feed / surface["mantle_inventory_upper_bound"]).m_as("")
        replacements = SETTINGS["reflector_recycling_horizon_yr"] / life.m_as("yr")
        recovery_floor = max(0, 1 - (1 / inventory - 1) / replacements)
        results.append({
            "scenario_id": f"reflector_{grams:g}_g_m2",
            "selected": grams == SETTINGS["reflector_selected_g_m2"],
            "conditional_converter_optical_input": optical_input.to("W"),
            "conditional_bus_output": bus_output.to("W"),
            "average_converter_irradiance": (optical_input / converter_area).to("W/m^2"),
            "converter_and_distribution_heat": heat.to("W"),
            "minimum_clear_view_radiator_footprint": radiator_area,
            "minimum_clear_view_radiator_mass": radiator_mass,
            "replacement_campaign_mantle_feed": (feed * (1 + replacements *
                (1 - SETTINGS["reflector_recovery_fraction"]))).to("kg"),
            "film_only_density": Q_(grams, "g/m^2"),
            "installed_film_and_support_density": installed_density,
            "face_on_lightness_number": beta,
            "reflector_precursor_mass_unqualified": (film * (1 - sum(SETTINGS["reflector_recipe"].values()))).to("kg"),
            "converter_mass": conversion.to("kg"),
            "active_mass": (film + conversion + radiator_mass).to("kg"),
            "annual_steady_mass_turnover": ((film + conversion + radiator_mass) / life).to("kg/yr"),
            "minimum_mantle_feed_ignoring_crust": feed.to("kg"),
            "active_mantle_inventory_multiple": inventory,
            "minimum_closed_loop_recovery_over_horizon": recovery_floor,
            "recycling_horizon": Q_(SETTINGS["reflector_recycling_horizon_yr"], "yr"),
            "ideal_converter_irradiance_multiple": reflectivity / converter_share,
        })
    return results


def surface_link():
    """Equatorial circular racks and one equatorial receiving site."""
    constants = P["constants"]
    radius = constants["R_mercury_m"]
    orbital_radius = radius + SETTINGS["rack_orbit_altitude_km"] * 1000
    elevation = math.radians(SETTINGS["receiver_min_elevation_deg"])
    angle = math.acos(radius / orbital_radius * math.cos(elevation)) - elevation
    slant = math.sqrt(orbital_radius**2 - radius**2 * math.cos(elevation)**2) - radius * math.sin(elevation)
    contact = angle / math.pi
    # Maximum equatorial eclipse, averaged over receiver local times.
    sunlit = 1 - math.asin(radius / orbital_radius) / math.pi
    aphelion = constants["a_mercury_AU"] * constants["AU_m"] * (1 + constants["mercury_eccentricity"])
    flux = constants["L_sun_W"] / (4 * math.pi * aphelion**2)
    # The annulus provides a separate sunlight ceiling. Limit the actual
    # inventory to one equatorial ring with the selected slot chord.
    aperture_cap = math.pi * (orbital_radius**2 - radius**2)
    rack_count = math.floor(math.pi / math.asin(SETTINGS["rack_center_spacing_m"] / (2 * orbital_radius)))
    ring_mass = rack_count * SETTINGS["rack_unit_kg"]
    bus_eff = SETTINGS["rack_solar_to_bus_efficiency"]
    bus_power = SETTINGS["orbital_bus_specific_power_W_kg"]
    rack_collecting_area = SETTINGS["rack_unit_kg"] * bus_power / (flux * bus_eff)
    ring_bus_ceiling = ring_mass * bus_power
    geometric_bus_ceiling = flux * aperture_cap * bus_eff
    capture = 0.837784869
    efficiency = contact * sunlit * SETTINGS["laser_dc_to_optical"] * capture * SETTINGS["receiver_optical_to_dc"]

    mu = constants["GM_mercury_m3_s2"]
    axis = (radius + orbital_radius) / 2
    muzzle = math.sqrt(mu * (2 / radius - 1 / axis))
    insertion = math.sqrt(mu / orbital_radius) - math.sqrt(mu * (2 / orbital_radius - 1 / axis))
    exhaust = SETTINGS["rack_insertion_isp_s"] * Q_(1, "standard_gravity").m_as("m/s^2")
    propellant_ratio = math.expm1(insertion / exhaust)
    gross_ratio = (1 + propellant_ratio) / SETTINGS["rack_package_payload_fraction"]
    rail_energy = gross_ratio * muzzle**2 / (2 * P["launcher"]["electrical_efficiency"])
    insertion_energy = gross_ratio * (1 - math.exp(-insertion / exhaust)) * exhaust**2 / (2 * SETTINGS["rack_insertion_efficiency"])
    wavelength = SETTINGS["laser_wavelength_nm"] * 1e-9
    pupil = SETTINGS["laser_pupil_m"]
    output = SETTINGS["laser_channel_W"]
    # Size a pupil that meets exitance, then check the worst-range receiving disk.
    pupil = max(pupil, math.sqrt(4 * output / (math.pi * P["beam"]["optical_exitance_kW_m2"] * 1000)))
    area = math.pi * pupil**2 / 4
    return {
        "scenario_id": "equatorial_low_mercury_orbit", "selected": True,
        "orbit_radius": Q_(orbital_radius, "m"), "slant_range": Q_(slant, "m"),
        "orbital_period": Q_(2 * math.pi * math.sqrt(orbital_radius**3 / mu), "s"),
        "contact_duty": contact, "sunlit_duty": sunlit, "first_null_capture": capture,
        "filled_pupil": Q_(pupil, "m"), "first_null_ground_diameter": Q_(2.44 * wavelength * slant / pupil, "m"),
        "emitted_per_channel": Q_(output, "W"), "pupil_exitance": Q_(output / area, "W/m^2"),
        "on_axis_irradiance_at_max_range": Q_(output * area / (wavelength * slant)**2, "W/m^2"),
        "mean_bus_to_ground_dc": efficiency,
        "aphelion_solar_flux": Q_(flux, "W/m^2"), "projected_aperture_ceiling": Q_(aperture_cap, "m^2"),
        "rack_slots": rack_count,
        "rack_sun_normal_collecting_area": Q_(rack_collecting_area, "m^2"),
        "ring_sun_normal_aperture": Q_(rack_count * rack_collecting_area, "m^2"),
        "geometric_annulus_dc_ceiling": Q_(geometric_bus_ceiling * efficiency, "W"),
        "delivered_dc_ceiling": Q_(min(geometric_bus_ceiling, ring_bus_ceiling) * efficiency, "W"),
        "rack_muzzle_speed": Q_(muzzle, "m/s"), "rack_insertion_delta_v": Q_(insertion, "m/s"),
        "rack_gross_launch_mass_per_net_kg": gross_ratio,
        "rack_insertion_propellant_per_net_kg": gross_ratio * (1 - math.exp(-insertion / exhaust)),
        "rack_track_length": {
            str(g): Q_(muzzle**2 / (2 * g * Q_(1, "standard_gravity").m_as("m/s^2")), "m")
            for g in P["launcher"]["acceleration_g"]},
        "rack_rail_pulse_buffer": Q_(
            P["launcher"]["shot_mass_kg"] * muzzle**2 / (2 * P["launcher"]["electrical_efficiency"]), "J"),
        "rack_transport_energy_per_kg": Q_(rail_energy + insertion_energy, "J/kg"),
    }
