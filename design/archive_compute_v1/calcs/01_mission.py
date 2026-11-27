"""Mission sizing for normally illuminated apertures and circular orbit candidates."""
from math import ceil, log1p, pi, sqrt

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from common import P, Q_, phase_radius, read_output, save


CONSTANTS = P["constants"]
BASELINE = P["baseline"]
TARGETS = P["targets"]
L_SUN = Q_(CONSTANTS["L_sun_W"], "W")
GM_SUN = Q_(CONSTANTS["GM_sun_m3_s2"], "m^3/s^2")
C = Q_(CONSTANTS["c_m_s"], "m/s")
SIGMA_SB = Q_(CONSTANTS["sigma_SB"], "W/m^2/K^4")
AU = Q_(CONSTANTS["AU_m"], "m")
MERCURY_MASS = Q_(CONSTANTS["M_mercury_kg"], "kg")
DENSITY = Q_(BASELINE["collector_areal_density_kg_m2"], "kg/m^2")
ELEMENT_AREA = (Q_(BASELINE["collector_side_m"], "m") ** 2).to("km^2")
ETA = BASELINE["collector_conversion_eff"]
BASELINE_RADIUS = BASELINE["orbit_radius_AU"] * AU
INNER_RADIUS = P["comparisons"]["inner_orbit_AU"] * AU
# NASA fact sheets. Mercury's semimajor axis comes from the shared constants.
MERCURY_AXIS = CONSTANTS["a_mercury_AU"] * AU
MERCURY_ECC = CONSTANTS["mercury_eccentricity"]
EARTH_ECC = 0.0167
EARTH_RADIUS = Q_(6371, "km")
WORLD_DEMAND = Q_(CONSTANTS["P_world_primary_TW"], "TW")
PHASE1_LOAD = Q_(TARGETS["phase1_delivered_W"], "W")


def solar_flux(radius):
    return (L_SUN / (4 * pi * radius**2)).to("W/m^2")


EARTH_SUNLIGHT = (solar_flux(AU) * pi * EARTH_RADIUS**2).to("PW")
STATITE_LIMIT = (2 * L_SUN / (4 * pi * C * GM_SUN)).to("g/m^2")


def sizing(radius, intercepted, efficiency, aperture_fraction=None):
    area = (intercepted / solar_flux(radius) if aperture_fraction is None
            else aperture_fraction * 4 * pi * radius**2).to("km^2")
    count = ceil((area / ELEMENT_AREA).to("").magnitude)
    installed_area = (count * ELEMENT_AREA).to("km^2")
    mass = (installed_area * DENSITY).to("kg")
    return {
        "incident_target": intercepted.to("W"),
        "electrical_at_target": (efficiency * intercepted).to("W"),
        "fraction_of_solar_luminosity": (intercepted / L_SUN).to(""),
        "incident_in_earth_sunlight_units": (intercepted / EARTH_SUNLIGHT).to(""),
        "electrical_in_earth_sunlight_units": (efficiency * intercepted / EARTH_SUNLIGHT).to(""),
        "ideal_projected_area": area,
        "installed_projected_area": installed_area,
        "collector_count": count,
        "installed_collector_mass": mass,
        "installed_collector_mass_fraction_of_mercury": (mass / MERCURY_MASS).to(""),
    }


def distance_envelope(radius, semimajor, eccentricity):
    perihelion = semimajor * (1 - eccentricity)
    aphelion = semimajor * (1 + eccentricity)
    # Conservative geometric bounds over all relative longitudes and radial positions.
    return {
        "minimum_radially_allowed": (max(perihelion - radius, radius - aphelion, 0 * AU) / AU).to(""),
        "maximum_radially_allowed": ((radius + aphelion) / AU).to(""),
    }


def orbit(radius):
    flux = solar_flux(radius)
    period = (2 * pi * (radius**3 / GM_SUN) ** 0.5).to("day")
    beta_absorber = (STATITE_LIMIT / (2 * DENSITY)).to("").magnitude
    return {
        "radius_in_au": (radius / AU).to(""),
        "flux": flux,
        "black_two_face_collector_with_electricity_exported": (
            ((1 - ETA) * flux / (2 * SIGMA_SB)) ** 0.25
        ).to("K"),
        "black_two_face_total_local_dissipation": ((flux / (2 * SIGMA_SB)) ** 0.25).to("K"),
        "keplerian_period": period,
        "absorber_period_with_radial_photon_pressure": period / sqrt(1 - beta_absorber),
        "mercury_distance_in_au": distance_envelope(radius, MERCURY_AXIS, MERCURY_ECC),
        "earth_distance_in_au": distance_envelope(radius, AU, EARTH_ECC),
    }


def plot_trade(radii, phase1_incident, efficiency):
    geometry = [orbit(radius * AU) for radius in radii]
    phase1 = [sizing(radius * AU, phase1_incident, efficiency) for radius in radii]
    fig, axes = plt.subplots(2, 3, figsize=(12, 7), layout="constrained", sharex=True)
    axes = axes.ravel()

    def line(axis, rows, key, label=None):
        axis.plot(radii, [row[key].magnitude for row in rows], label=label)

    line(axes[0], geometry, "flux")
    axes[0].set_yscale("log")
    axes[0].set_ylabel("Solar flux [W/m²]")
    line(axes[1], phase1, "ideal_projected_area")
    axes[1].set_ylabel("Projected area, fixed efficiency [km²]")
    line(axes[2], phase1, "installed_collector_mass")
    axes[2].set_ylabel("Collector mass, fixed efficiency [kg]")
    for axis in axes[1:3]:
        axis.set_yscale("log")
    line(axes[3], geometry, "black_two_face_collector_with_electricity_exported", "Electricity exported")
    line(axes[3], geometry, "black_two_face_total_local_dissipation", "All power dissipated locally")
    axes[3].set_ylabel("Black sheet equilibrium [K]")
    axes[3].legend(fontsize="small")
    for planet in ("mercury", "earth"):
        bounds = [row[f"{planet}_distance_in_au"] for row in geometry]
        axes[4].fill_between(
            radii,
            [row["minimum_radially_allowed"].magnitude for row in bounds],
            [row["maximum_radially_allowed"].magnitude for row in bounds],
            alpha=0.30,
            label=planet.title(),
        )
    axes[4].set_ylabel("Planet distance envelope [AU]")
    axes[4].legend(fontsize="small")
    line(axes[5], geometry, "keplerian_period", "Gravity only")
    line(axes[5], geometry, "absorber_period_with_radial_photon_pressure", "Absorbing collector")
    axes[5].set_ylabel("Circular period [days]")
    axes[5].legend(fontsize="small")
    for axis in axes:
        axis.axvline((phase_radius("phase1") / AU).magnitude, color="0.35")
        axis.axvline((INNER_RADIUS / AU).magnitude, color="0.35", linestyle=":")
        axis.axvline((BASELINE_RADIUS / AU).magnitude, color="0.35", linestyle="--")
        axis.grid(alpha=0.2)
    for axis in axes[3:]:
        axis.set_xlabel("Heliocentric radius [AU]")
    fig.suptitle("Orbit trade for a 1 TW local electrical load\n"
                 "Fixed Phase 1 conversion across sweep. Solid: Phase 1; dashed: Phase 2.")
    fig.savefig("out/01_orbit_trade.png", dpi=170)
    plt.close(fig)


def main():
    radii = np.linspace(0.1, 1.5, 141)
    collectors = read_output("02_collector")["phases"]
    links = read_output("04_power_beaming")
    phase1 = P["phase1"]
    dc = links["local_wired_compute"]["collector_dc_with_example_data"]
    efficiencies = {
        phase: (case["hybrid_eol_scenario"]["bus_dc"] /
                (case["solar_flux"] * case["area"])).m_as("")
        for phase, case in collectors.items()
    }
    phase1_incident = dc / (efficiencies["phase1"] * phase1["illumination_availability"]
                            * phase1["bus_margin_factor"])
    phases = {"phase1": {
        **sizing(phase_radius("phase1"), phase1_incident, efficiencies["phase1"]),
        "orbit": orbit(phase_radius("phase1")),
        "electrical_at_target": dc.to("W"),
        "delivered_power": PHASE1_LOAD,
        "architecture": phase1["architecture"],
        "delivery_path": phase1["delivery_path"],
    }}
    for phase, fraction in (
        ("phase2", TARGETS["phase2_fraction_Lsun"]),
        ("phase3", P["mercury"]["near_full_fraction"]),
    ):
        radius = phase_radius(phase)
        aperture_fraction = -log1p(-fraction)
        phases[phase] = {
            **sizing(radius, fraction * L_SUN, efficiencies[phase], aperture_fraction),
            "orbit": orbit(radius),
            "nominal_aperture_fraction": aperture_fraction,
            "coverage_model": "Independent opaque rays, Poisson sizing proxy",
        }
    save("01_mission", {
        "reference": {
            "earth_intercepted_sunlight": EARTH_SUNLIGHT,
            "world_energy_demand_iea_2025": WORLD_DEMAND,
            "phase1_load_fraction_of_world_demand": (PHASE1_LOAD / WORLD_DEMAND).to(""),
            "collector_area": ELEMENT_AREA, "collector_areal_density": DENSITY,
            "aged_aperture_to_bus_efficiencies": efficiencies,
        },
        "statite": {"ideal_reflector_limit": STATITE_LIMIT,
                    "baseline_beta_perfect_reflector": (STATITE_LIMIT / DENSITY).to("")},
        "phases": phases,
        "phase3_full_capture": {
            "target_fraction": TARGETS["phase3_fraction_Lsun"],
            "geometric_mass_floor": sizing(phase_radius("phase3"), L_SUN, efficiencies["phase3"]),
            "finite_random_overlap_solution": None,
        },
    })
    plot_trade(radii, phase1_incident, efficiencies["phase1"])


if __name__ == "__main__":
    main()
