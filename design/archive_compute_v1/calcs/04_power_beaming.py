"""Ideal circular focused apertures and scenario budgets from collector DC onward."""
from math import ceil, pi
from scipy.special import jn_zeros, jv
from common import Q_, P, read_output, save

AU = Q_(P["constants"]["AU_m"], "m")
C = Q_(P["constants"]["c_m_s"], "m/s")
TARGET = Q_(P["targets"]["phase1_delivered_W"], "W")
ORBIT = P["comparisons"]["hot_orbit_AU"]
PHASE1 = P["phase1"]
GEO = Q_(35786, "km")
L1 = Q_(1.5e6, "km")  # Approximate Sun–Earth L1 distance from Earth.
NEAR, FAR = AU * (1 - ORBIT), AU * (1 + ORBIT)
FIRST_NULL = jn_zeros(1, 1)[0]
AIRY_DIAMETER = 2 * FIRST_NULL / pi
CAPTURE = 1 - jv(0, FIRST_NULL)**2
FIRST_SIDELOBE = (2 * jv(1, jn_zeros(2, 1)[0]) / jn_zeros(2, 1)[0])**2
RF_PUBLIC = Q_(1, "mW/cm**2").to("W/m**2")  # 47 CFR 1.1310, general population.
RF_PEAK = Q_(23, "mW/cm**2").to("W/m**2")  # Historical SPS ionospheric design value.
LASER_MPE = Q_(12.75, "mW/cm**2").to("W/m**2")  # FAA short accidental exposure.
LASER_PEAK = Q_(1000, "W/m**2")  # Ground incident, inside a controlled site only.
OPTICAL_EXITANCE = Q_(P["beam"]["optical_exitance_kW_m2"], "kW/m**2")  # Illustrative optics area bound.
SITE = Q_(5, "GW")  # Per-site delivered power, matching historical SPS study scale.
LOCAL_EFF = PHASE1["wired_efficiency"]  # Short wired DC distribution to co-located compute.
GROUND = {
    # wavelength, DC-to-beam, atmosphere, beam-to-DC, DC conditioning,
    # pre-atmosphere peak, aperture areal density, emitter output specific power
    "2.45_GHz": (C / Q_(2.45, "GHz"), .80, .95, .85, .97, RF_PEAK,
                 Q_(5, "kg/m**2"), Q_(1, "kW/kg")),
    "5.8_GHz": (C / Q_(5.8, "GHz"), .75, .90, .85, .97, RF_PEAK,
                Q_(5, "kg/m**2"), Q_(1, "kW/kg")),
    "1064_nm": (Q_(1064, "nm"), .50, .70, .50, .97, LASER_PEAK / .70,
                Q_(20, "kg/m**2"), Q_(1, "kW/kg")),
}


def area(diameter):
    return pi * diameter**2 / 4


def diameter(surface):
    return (4 * surface / pi)**0.5


def spot(wavelength, distance, transmitter):
    return (AIRY_DIAMETER * wavelength * distance / transmitter).to("km")


def link(distance, delivered, config):
    wavelength, tx_eff, atmosphere, rx_eff, dc_eff, peak, density, specific_power = config
    eff = tx_eff * CAPTURE * atmosphere * rx_eff * dc_eff
    beam = delivered * tx_eff / eff
    # I(0)=P_tx*pi*D_tx²/(4*lambda²*d²). Set cap at plane before atmospheric loss.
    rx_area = FIRST_NULL**2 * beam / (4 * peak)
    rx = diameter(rx_area)
    tx = spot(wavelength, distance, rx)
    optical = wavelength < Q_(2, "um")
    # Independent filled pupils focus on the same disk. Incoherent intensities add.
    channels = ceil((beam / (OPTICAL_EXITANCE * area(tx))).m_as("")) if optical else 1
    physical_area = channels * area(tx)
    actual_peak = (beam * area(tx) / (wavelength * distance)**2).to("W/m**2")
    aperture_mass = (physical_area * density).to("kg")
    emitter_mass = (beam / specific_power).to("kg")
    return {
        "distance": distance.to("km"), "delivered": delivered.to("GW"),
        "wavelength": wavelength.to("m"),
        "dc_to_beam": tx_eff, "capture": CAPTURE, "atmosphere": atmosphere,
        "receiver_conversion": rx_eff, "receiver_dc_conditioning": dc_eff,
        "end_to_end": eff, "input_dc": (delivered / eff).to("GW"),
        "emitted_beam": beam.to("GW"), "transmitter_waste_heat": (beam / tx_eff - beam).to("GW"),
        "receiver_waste_heat": (beam * CAPTURE * atmosphere - delivered).to("GW"),
        "receiver_diameter": rx.to("km"), "receiver_projected_area": rx_area.to("km**2"),
        "transmitter_effective_diameter": tx,
        "transmitter_physical_area_equivalent_diameter": diameter(physical_area).to("km"),
        "parallel_incoherent_pupils": channels,
        "beam_per_pupil": (beam / channels).to("W"),
        "exitance_per_pupil": (beam / physical_area).to("W/m**2"),
        "optical_channel_screen_exceeded": optical and channels > P["beam"]["optical_channel_limit"],
        "transmitter_aperture_mass": aperture_mass,
        "emitter_mass": emitter_mass, "transmitter_mass_before_support": aperture_mass + emitter_mass,
        "peak_before_atmosphere": actual_peak,
        "peak_at_receiver": (actual_peak * atmosphere).to("W/m**2"),
        "mean_at_receiver": (beam * CAPTURE * atmosphere / rx_area).to("W/m**2"),
        "first_sidelobe_peak_at_receiver": (FIRST_SIDELOBE * actual_peak * atmosphere).to("W/m**2"),
    }


def ground_network(distance, config):
    count = ceil((TARGET / SITE).to("").magnitude)
    module = link(distance, TARGET / count, config)
    return {
        "site_count": Q_(count, ""), "per_site": module,
        "total_input_dc": (count * module["input_dc"]).to("TW"),
        "total_transmitter_mass_before_support": count * module["transmitter_mass_before_support"],
        "total_projected_receiver_area": count * module["receiver_projected_area"],
    }


def optical_data():
    wavelength = GROUND["1064_nm"][0]
    tx, rx = Q_(.30, "m"), Q_(5, "m")
    beam, bus = Q_(10, "W"), Q_(100, "W")
    detected_fraction_after_geometry = .15  # Clear-path losses, pointing, optics and detector.
    photons_per_bit = Q_(10, "1/bit")  # Engineering assumption including coding margin.
    demand = Q_(1, "Tbit/s")
    duty = .50  # Illustrative recoverable outage/contact factor, excluding conjunction.
    photon_energy = (Q_(6.62607015e-34, "J*s") * C / wavelength).to("J")
    results = {}
    for label, distance in (("near_reference", L1), ("far_geometric", AU * (1 + PHASE1["orbit_radius_AU"]))):
        x = (pi * tx * rx / (2 * wavelength * distance)).to("").magnitude
        capture = x*x / 4  # Small on-axis receiver limit of Airy encircled energy.
        received = beam * capture * detected_fraction_after_geometry
        rate = (received / photon_energy / photons_per_bit).to("Mbit/s")
        terminals = ceil((demand / (duty * rate)).to("").magnitude)
        results[label] = {
            "one_way_light_time": (distance / C).to("min"),
            "received_detected_equivalent_power": received.to("pW"),
            "clear_path_rate": rate, "average_rate": rate * duty,
            "active_bus_energy_per_bit": (bus / rate).to("uJ/bit"),
            "always_powered_bus_energy_per_bit": (bus / (rate * duty)).to("uJ/bit"),
            "terminals_for_demand": Q_(terminals, ""),
            "flight_terminal_mass": Q_(terminals * P["beam"]["flight_data_terminal_kg"], "kg"),
            "always_powered_fleet_bus": (bus * terminals).to("MW"),
        }
    return {
        "tx_diameter": tx, "rx_diameter": rx, "optical_output": beam, "bus_power": bus,
        "post_geometry_detected_fraction": detected_fraction_after_geometry,
        "detected_photons_per_bit": photons_per_bit, "per_terminal_duty": duty,
        "example_aggregate_demand": demand, "links": results,
        "NASA_DSOC_demonstrated": {"rate": Q_(25, "Mbit/s"), "distance": 1.5 * AU},
    }


def main():
    ranges = {"geo_zenith": GEO, "swarm_near": NEAR, "swarm_far_geometric": FAR,
              "l1_to_earth": L1}
    fixed_apertures = {"2.45_GHz": Q_(1, "km"), "5.8_GHz": Q_(1, "km"),
                       "1064_nm": Q_(10, "m")}
    direct = {
        label: {mode: ground_network(distance, config) for mode, config in GROUND.items()}
        for label, distance in ranges.items()
    }
    # Vacuum optical link terminating in a dedicated, uncrewed PV receiver.
    wavelength, tx_eff, _, rx_eff, dc_eff, _, density, specific_power = GROUND["1064_nm"]
    vacuum = (wavelength, tx_eff, 1., rx_eff, dc_eff, Q_(10, "kW/m**2"), density, specific_power)
    relays = {}
    for relay, ground_case, upstream_near, upstream_far in (
        ("sun_earth_L1", "l1_to_earth", NEAR - L1, FAR - L1),
        ("GEO", "geo_zenith", NEAR, FAR),  # GEO offset is neglected on the interplanetary leg.
    ):
        down = direct[ground_case]["2.45_GHz"]["per_site"]
        upstream = {name: link(distance, down["input_dc"], vacuum)
                    for name, distance in (("near", upstream_near), ("far_geometric", upstream_far))}
        relays[relay] = {
            "upstream_vacuum_optical_per_site": upstream, "downstream_microwave_per_site": down,
            "end_to_end": upstream["near"]["end_to_end"] * down["end_to_end"],
            "phase1_input_dc": (TARGET / (upstream["near"]["end_to_end"] * down["end_to_end"])).to("TW"),
        }
    local_wire_input = TARGET / LOCAL_EFF
    phase1 = read_output("02_collector")["phases"]["phase1"]
    aged_bus = phase1["hybrid_eol_scenario"]["bus_dc"]
    local_power_density = aged_bus / phase1["area"]
    availability = PHASE1["illumination_availability"] * PHASE1["bus_margin_factor"]
    local_area = local_wire_input / (local_power_density * availability)
    data = optical_data()
    data_bus = data["links"]["far_geometric"]["always_powered_fleet_bus"]
    recommended_input = (TARGET + data_bus) / LOCAL_EFF
    geo_rf_input = direct["geo_zenith"]["2.45_GHz"]["total_input_dc"]
    geo_collector_area = geo_rf_input / (local_power_density * availability)
    save("04_power_beaming", {
        "phase1_useful": TARGET.to("TW"), "comparison_orbit_radius": Q_(ORBIT, "astronomical_unit"),
        "historical_reference": {"transmitter": Q_(1, "km"), "rectenna_short_axis": Q_(10, "km"),
                                 "rectenna_long_axis": Q_(13, "km"), "delivered": SITE},
        "model": {"airy_null_diameter_factor": AIRY_DIAMETER, "capture": CAPTURE,
                  "fixed_transmitter_diameters": fixed_apertures, "optical_exitance": OPTICAL_EXITANCE,
                  "mass_model": {mode: {"aperture_areal_density": cfg[-2], "emitter_specific_output": cfg[-1]}
                                 for mode, cfg in GROUND.items()}},
        "safety_comparators": {"fcc_public_rf": RF_PUBLIC, "historical_SPS_peak": RF_PEAK,
                               "FAA_CW_1064_nm_accidental_exposure": LASER_MPE,
                               "FAA_example_exposure_duration": Q_(.25, "s"),
                               "laser_controlled_site_scenario": LASER_PEAK,
                               "rf_minimum_projected_capture_area_at_public_cap": {
                                   mode: (TARGET / (RF_PUBLIC * cfg[3] * cfg[4])).to("km**2")
                                   for mode, cfg in GROUND.items() if mode.endswith("GHz")
                               }},
        "fixed_aperture_spots": {
            label: {mode: spot(GROUND[mode][0], distance, tx) for mode, tx in fixed_apertures.items()}
            for label, distance in ranges.items()},
        "ground_networks": direct, "two_hop_ground": relays,
        "near_earth_collectors_geo_rf": {
            "collector_dc": geo_rf_input, "projected_collector_area": geo_collector_area.to("km**2"),
        },
        "local_wired_compute": {"distribution_efficiency": LOCAL_EFF,
                                "collector_dc_without_data": local_wire_input.to("TW"),
                                "collector_dc_with_example_data": recommended_input.to("TW"),
                                "collector_projected_area_without_data": local_area.to("km**2"),
                                "data_terminal_bus": data_bus,
                                "data_terminal_flight_mass": data["links"]["far_geometric"]["flight_terminal_mass"],
                                "collector_projected_area_with_data": (
                                    recommended_input / (local_power_density * availability)
                                ).to("km**2"),
                                "cluster_heat_to_reject_with_example_data": recommended_input.to("TW")},
        "optical_data": data,
    })


if __name__ == "__main__":
    main()
