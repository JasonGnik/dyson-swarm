"""Installed-relay RF experiment, direct-wind upper bound and C comparator."""
from math import pi, sqrt

from common import AU, GM, L, M, P, Q_, RS, c, polar_step_caps, read_output, save, source_json

rf = P["rf_lift"]
relay = source_json(rf["relay_interface"])
capacity = relay["installed_relay_field_capacity"]
trial = source_json(rf["wind_trial_interface"])
review = "engine/runs/R2c-last.md"
target_rf = Q_(capacity["coronal_RF_W"], "W")
firm = source_json("swarm/architecture/out/architecture.json")["external_firm_service_W"]["engine"]
aperture = Q_(trial["illustrative_aperture_m"], "m")
frequency = Q_(trial["illustrative_frequency_Hz"], "Hz")
distance = trial["station_AU"] * AU
wavelength = c/frequency
aperture_area = pi*aperture**2/4
peak = (target_rf * aperture_area / (wavelength*distance)**2).to("W/m^2")
required = Q_(trial["incident_RF_flux_W_m2"], "W/m^2")
# DS-10 r2+ installs no relay capacity (0 W). Report that honestly
# instead of dividing by zero: no aperture reaches the trial flux.
no_relay = target_rf.m == 0
minimum_diameter = None if no_relay else aperture*sqrt((required/peak).to("").m)
shell = (4*pi*(RS + Q_(rf["trial_base_height_m"], "m"))**2).to("m^2")
# P/I_peak is the equivalent beam area. Nonuniform beams need a larger
# footprint to contain the same power. No part reaches the E2 trial flux.
area = Q_(0, "m^2") if no_relay else (target_rf/peak).to("m^2")

# For cold surface material escaping axially, thrust per delivered watt
# is bounded by 2v/(v_esc^2 + v^2), maximized at v_inf = v_esc.
escape = (2*GM/RS)**0.5
thrust_bound = (target_rf/escape).to("N")
accel_bound = (thrust_bound/M).to("m/s^2")
s_thrust = read_output("01_mirrors")["statite"]["thrust"]
relative = (thrust_bound/s_thrust).to("").m
zero = Q_(0, "m/s^2")
energy_bound = dict(
    status="Perfect collimation, conversion and optimal terminal speed. Magnitude for an orbital sensitivity only.",
    acceleration=accel_bound, thrust=thrust_bound,
    north_acceleration_for_northbound_escape=-accel_bound,
    fraction_of_S=relative, optimum_terminal_speed=escape.to("km/s"),
    polar_command={str(t): dict(cap=cap, acceleration=min(accel_bound, cap))
                   for t, cap in polar_step_caps().items()})
qualified = dict(gross_lift=Q_(trial["credited_station_feed_kg_s"], "kg/s"),
                 thrust=Q_(0, "N"), acceleration=zero,
                 status="Zero qualified induced flow or mission thrust. Open-column response UNVERIFIED.")
published_flow = (L / (GM / RS)).to("kg/s")
benchmark_speed = P["engine"]["primary_speed_over_c"] * c

# Preserve the station and full-shell reference inputs used by DS-10's
# separate inverted-demand study. They provide no RF experiment allocation.
legacy = source_json("v3/out/lift_compare.json")
save("02_engine", dict(
    status="Research experiment (not a propulsion case). No firm engine service or qualified wind.",
    source=[rf["relay_interface"], rf["wind_trial_interface"], review],
    relay_revision=relay["revision"], relay_installed=not no_relay, design_target_RF_power=target_rf,
    alternative_optical_relay_power=Q_(capacity["optical_incident_W"], "W"),
    firm_engine_service=Q_(firm, "W"), rf_frequency=frequency, rf_aperture=aperture,
    rf_range=distance.to("astronomical_unit"), ideal_peak_irradiance=peak,
    trial_required_irradiance=required, reaches_trial_peak=peak >= required,
    **({} if no_relay else dict(aperture_diameter_to_reach_trial_peak=minimum_diameter.to("km"))),
    design_target_illuminated_area=area, deposition_shell_area=shell,
    target_area_over_full_shell=(area/shell).to("").m,
    area_definition="P/I_peak equivalent beam area at ideal diffraction peak. Accessible open flux and deposition UNVERIFIED.",
    energy_limited=energy_bound, supply_limited=qualified,
    specific_lift_work=Q_(rf["specific_work_J_kg"], "J/kg"),
    full_shell_supply_bound=Q_(legacy["central_supply_if_all_surface_open_kg_s"], "kg/s"),
    efficiency_incident_RF_to_lift=rf["eta_delivered"], faults=rf["fault"],
    station_reference_status="Legacy station sensitivity inputs for DS-10 demand comparisons only.",
    published_ceiling=dict(source="https://doi.org/10.1016/j.actaastro.2019.08.027",
                           status="Ideal all-stream comparator normalized to Caplan's lift scale. Literature normalization UNVERIFIED.",
                           captured_power=L, gross_lift=published_flow, mass_loss=published_flow,
                           thrust=(published_flow*benchmark_speed).to("N"))))
