"""Phase 1 near-Sun collector sizing; run from calcs/."""
from math import ceil, cos, pi, sin, sqrt

from scipy.optimize import brentq

from common import ureg, Q_, P, phase_radius, save

# Deployed geometry shared with the CAD model.
COLLECTOR = P["collector"]
GEOMETRY = COLLECTOR["geometry"]
SIDE = Q_(P["baseline"]["collector_side_m"], "m")
FILM = Q_(GEOMETRY["film_um"], "um")
FOIL = Q_(GEOMETRY["foil_um"], "um")
BOOM_DIAMETER = Q_(GEOMETRY["boom_diameter_m"], "m")
BOOM_WALL = Q_(GEOMETRY["boom_wall_mm"], "mm")
EDGE_DIAMETER = Q_(GEOMETRY["edge_diameter_m"], "m")
EDGE_WALL = Q_(GEOMETRY["edge_wall_mm"], "mm")
HUB_WIDTH = Q_(GEOMETRY["hub_width_m"], "m")
HUB_DEPTH = Q_(GEOMETRY["hub_depth_m"], "m")
VANE_WIDTH = Q_(GEOMETRY["vane_width_m"], "m")
VANE_LENGTH = Q_(GEOMETRY["vane_length_m"], "m")
VANE_DEPTH = Q_(GEOMETRY["vane_depth_mm"], "mm")  # Conceptual blade envelope
VANE_COUNT = 4
PITCH = Q_(GEOMETRY["strip_pitch_mm"], "mm")
PV_SHARE = COLLECTOR["pv_aperture_fraction"]


def calculate(phase="phase1"):
    constants, baseline = P["constants"], P["baseline"]
    radius = phase_radius(phase)
    flux = (Q_(constants["L_sun_W"], "W") / (4 * pi * radius**2)).to("W/m^2")
    sigma = Q_(constants["sigma_SB"], "W/(m^2*K^4)")
    light_speed = Q_(constants["c_m_s"], "m/s")
    area = SIDE**2
    pv_abs, mirror_abs = COLLECTOR["pv_absorptance"], COLLECTOR["mirror_absorptance"]
    pv_em, mirror_em, rear_em = (COLLECTOR[key] for key in ("pv_emissivity", "mirror_emissivity", "rear_emissivity"))
    eta_ref = baseline["collector_conversion_eff"]  # Independent cold active-cell target, before aperture and bus losses
    tref = Q_(COLLECTOR["reference_temperature_K"], "K")
    beta = Q_(COLLECTOR["relative_temperature_slope_per_K"], "1/K")  # Relative Pmax slope, screening extrapolation
    cable_loss = COLLECTOR["cable_loss"]
    collection_eff = COLLECTOR["combiner_efficiency"]  # Allocated MPPT/combiner efficiency

    def thermal_case(pv_share, retention=1.0):
        absorptance = pv_share * pv_abs + (1 - pv_share) * mirror_abs
        emissivity = pv_share * pv_em + (1 - pv_share) * mirror_em + rear_em

        def eta(temperature):
            return max(0.0, float(eta_ref * (1 + beta * (temperature - tref)))) * retention

        def balance(kelvin):
            temperature = Q_(kelvin, "K")
            return (sigma * emissivity * temperature**4
                    - flux * (absorptance - pv_share * eta(temperature))).m_as("W/m^2")

        temp = Q_(brentq(balance, 100, 1000), "K")
        dc = (area * flux * pv_share * eta(temp)).to("W")
        return {"temperature": temp, "cell_conversion": eta(temp) * ureg.dimensionless,
                "gross_dc": dc, "bus_dc": dc * (1 - cable_loss) * collection_eff,
                "membrane_heat": (area * sigma * emissivity * temp**4).to("W"),
                "absorptance": absorptance, "emissivity_sum": emissivity}

    hybrid = thermal_case(PV_SHARE)
    bus = hybrid["bus_dc"]
    # One-dimensional periodic spreader model with fixed local radiation at mean T.
    pv_net = flux * (pv_abs - hybrid["cell_conversion"]) - sigma * pv_em * hybrid["temperature"]**4
    mirror_net = flux * mirror_abs - sigma * mirror_em * hybrid["temperature"]**4
    k_al = Q_(160, "W/(m*K)")
    temperature_ripple = ((pv_net - mirror_net) * PV_SHARE * (1 - PV_SHARE) * PITCH**2 / (8 * k_al * FOIL)).to("K")

    rho_al, rho_pi = Q_(2700, "kg/m^3"), Q_(1420, "kg/m^3")
    boom_span = (SIDE - HUB_WIDTH) / sqrt(2)
    outer = BOOM_DIAMETER / 2
    inner = outer - BOOM_WALL
    tubes = VANE_COUNT * boom_span * pi * (outer**2 - inner**2) * rho_al
    edge_outer = EDGE_DIAMETER / 2
    edge_inner = edge_outer - EDGE_WALL
    edges = 4 * SIDE * pi * (edge_outer**2 - edge_inner**2) * rho_al
    # Equivalent hot Al trunk pairs. Local traces and insulation are allowances.
    voltage = Q_(1000, "V")
    trunks = 8
    trunk_run = SIDE / 2
    current = (hybrid["gross_dc"] / (trunks * voltage)).to("A")
    conductor = (Q_(4.5e-8, "ohm*m") * 2 * trunk_run * current / (voltage * cable_loss)).to("mm^2")
    harness = trunks * 2 * trunk_run * conductor * rho_al
    budget = {
        "polyimide_film": area * FILM * rho_pi,
        "pv_and_coatings": area * (
            PV_SHARE * Q_(30, "g/m^2") + Q_(5, "g/m^2") + FOIL * rho_al),
        "wiring": harness + area * Q_(8, "g/m^2"),
        "structure": tubes + edges + Q_(22, "kg"),  # Hub frame, struts and deployment
        "attitude_control": Q_(16, "kg"),  # Blades, hinges, motors and acquisition hardware
        "redundant_sensing_and_safing": Q_(P["swarm_ops"]["redundant_control_kg_per_unit"], "kg"),
        "comms_avionics": Q_(15, "kg"),   # Includes lightweight distributed MPPT/combiner allocation
    }
    budget = {key: mass.to("kg") for key, mass in budget.items()}
    mass = sum(budget.values())
    areal = (mass / area).to("kg/m^2")

    # Absorption plus specular reflection; normal incidence with vanes flat.
    pressure = (flux / light_speed).to("Pa")
    cr = 2 - hybrid["absorptance"]
    vane_r = COLLECTOR["vane_reflectivity"]
    vane_area = VANE_WIDTH * VANE_LENGTH
    lever = (SIDE + VANE_LENGTH) / 2
    force = (pressure * (area * cr + VANE_COUNT * vane_area * (1 + vane_r))).to("N")
    front_em = PV_SHARE * pv_em + (1 - PV_SHARE) * mirror_em
    # First-order Lambertian thermal recoil, positive away from the Sun.
    thermal_recoil = (2 * area * sigma * hybrid["temperature"]**4
                      * (front_em - rear_em) / (3 * light_speed)).to("N")
    offset = Q_(10, "mm")  # Assumed residual in-plane center-of-pressure offset
    disturbance = (force * offset).to("N*m")
    cant = Q_(45, "degree").m_as("rad")
    # Radial hinges. Equal local cant on opposite
    # edges adds yaw while cancelling tangential force; normal force is even in cant.
    normal_delta = pressure * vane_area * (
        (1 - vane_r) * (1 - cos(cant)) + 2 * vane_r * (1 - cos(cant)**3))
    pitch_torque = (normal_delta * lever).to("N*m")
    yaw_torque = (VANE_COUNT * lever * 2 * vane_r * pressure * vane_area
                  * cos(cant)**2 * sin(cant)).to("N*m")
    sheet_mass = sum(budget[key] for key in ("polyimide_film", "pv_and_coatings", "wiring"))
    in_plane_inertia = ((sheet_mass + tubes) * SIDE**2 / 12
                        + edges * SIDE**2 / 6
                        + budget["attitude_control"] * lever**2 / 2).to("kg*m^2")
    pitch_net = ((pitch_torque - disturbance) / in_plane_inertia).to("rad/s^2")
    wheel_momentum = Q_(10, "N*m*s")  # Illustrative wheel bank only
    pointing = Q_(5, "degree")
    gravity = (Q_(constants["GM_sun_m3_s2"], "m^3/s^2") / radius**2).to("m/s^2")

    tension = Q_(1, "N/m")
    # Square membrane bound by a one-way loaded taut strip; assumes fixed support out of plane.
    sag = (pressure * cr * SIDE**2 / (8 * tension)).to("mm")
    boom_load = tension * SIDE / sqrt(2)
    inertia = pi * (outer**4 - inner**4) / 4
    modulus = Q_(69, "GPa")
    buckling = (pi**2 * modulus * inertia / boom_span**2).to("N")
    edge_inertia = pi * (edge_outer**4 - edge_inner**4) / 4
    edge_deflection = (5 * tension * SIDE**4 / (384 * modulus * edge_inertia)).to("m")

    # Sensitivity envelope, not a calibrated damage law or qualified lifetime.
    life = Q_(COLLECTOR["life_scenario_yr"], "yr")
    rate = Q_(COLLECTOR["annual_pv_loss"], "1/yr")
    puncture_reserve = COLLECTOR["puncture_reserve"]
    retention = (1 - float(rate * Q_(1, "yr")))**life.m_as("yr") * (1 - puncture_reserve)
    eol = thermal_case(PV_SHARE, retention)
    target = Q_(P["targets"]["phase1_delivered_W"], "W")
    receiver_dc = (area * flux * (1 - mirror_abs) * 0.85 * 0.30).to("W")
    return {
        "side": SIDE, "area": area, "mass": mass, "areal_density": areal,
        "mass_by_item": budget, "areal_by_item": {key: value / area for key, value in budget.items()},
        "baseline_conversion_eff": baseline["collector_conversion_eff"] * ureg.dimensionless,
        "cell_reference_efficiency": eta_ref * ureg.dimensionless,
        "baseline_side": Q_(baseline["collector_side_m"], "m"),
        "baseline_areal_density": Q_(baseline["collector_areal_density_kg_m2"], "kg/m^2"),
        "solar_flux": flux, "orbit_radius": radius.to("astronomical_unit"),
        "hybrid_bol": hybrid, "aperture_to_bus_efficiency": (bus / (area * flux)).to("percent"),
        "hybrid_open_circuit": thermal_case(PV_SHARE, 0),
        "hybrid_eol_scenario": eol, "scenario_years": life, "scenario_loss_rate": rate,
        "scenario_puncture_loss": puncture_reserve * ureg.dimensionless,
        "full_pv_bol": thermal_case(1),
        "mirror_temperature": thermal_case(0)["temperature"],
        "mirror_receiver_dc_example": receiver_dc,
        "mirror_optical_intercept_assumption": 0.85, "receiver_efficiency_assumption": 0.30,
        "spread_pitch": PITCH, "temperature_ripple": temperature_ripple,
        "temperature_coefficient": beta, "cell_reference_temperature": tref,
        "trunk_voltage": voltage, "trunk_current": current, "trunk_conductor_area": conductor,
        "bus_losses": (hybrid["gross_dc"] - bus).to("kW"),
        "srp_pressure": pressure, "srp_force": force, "srp_acceleration": (force / mass).to("m/s^2"),
        "thermal_recoil_radial": thermal_recoil,
        "net_radial_acceleration": ((force + thermal_recoil) / mass).to("m/s^2"),
        "wheel_only_saturation_example": (wheel_momentum / disturbance).to("hour"),
        "wheel_momentum_example": wheel_momentum,
        "max_single_axis_pressure_offset": (pitch_torque / force).to("mm"),
        "pv_aperture_fraction": PV_SHARE * ureg.dimensionless,
        "vane_count": VANE_COUNT, "vane_width": VANE_WIDTH, "vane_length": VANE_LENGTH,
        "vane_cant_for_torque": Q_(cant, "rad").to("degree"),
        "srp_to_solar_gravity": (force / mass / gravity).to("dimensionless"),
        "pressure_center_offset": offset, "disturbance_torque": disturbance,
        "vane_pitch_torque": pitch_torque, "vane_yaw_torque": yaw_torque,
        "pitch_inertia": in_plane_inertia, "net_pitch_accel": pitch_net,
        "yaw_accel": (yaw_torque / (2 * in_plane_inertia)).to("rad/s^2"),
        "assumed_pointing_error": pointing,
        "pointing_cosine_loss": (1 - cos(pointing.m_as("rad"))) * ureg.dimensionless,
        "pitch_slew_ideal": Q_(2 * sqrt(pointing.m_as("rad") / pitch_net.m_as("rad/s^2")), "s"),
        "membrane_tension": tension, "one_way_sag": sag, "boom_compression": boom_load,
        "ideal_boom_euler_load": buckling, "edge_in_plane_deflection": edge_deflection,
        "ideal_bol_count_for_target_at_dc_bus": ceil(float(target / bus)),
        "ideal_eol_count_for_target_at_dc_bus": ceil(float(target / eol["bus_dc"])),
    }


if __name__ == "__main__":
    phases = {phase: calculate(phase) for phase in ("phase1", "phase2", "phase3")}
    save("02_collector", {**phases["phase1"], "phases": phases})
