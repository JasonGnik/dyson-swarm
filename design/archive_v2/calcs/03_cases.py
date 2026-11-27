"""Common case table and mass-dependent trajectories with a finite exhaust budget."""
from math import pi

from scipy.integrate import quad, solve_ivp

from common import AU, C, GM, L, M, P, Q_, c, read_output, save

p = P["engine"]
mirrors = read_output("01_mirrors")
s = mirrors["statite"]
l = mirrors["lifting"]
engine = read_output("02_engine")
cap = min(p["fuel_cap_solar_mass"], p["helium_inventory_fraction"])
times = sorted(set(p["report_times_Myr"]) | {P["planets"]["mission_burn_Myr"]})
bodies = {name: Q_(C[key], "kg") for name, key in [
    ("Mercury", "M_mercury_kg"), ("Moon", "M_moon_kg"), ("main_belt", "M_main_belt_kg")]}


def trajectory(thrust, loss, solar_return_share):
    # Use Myr, km/s and light-years to condition the ODE.
    rate = (loss*Q_(1, "Myr")/M).to("").m
    exponent = p["luminosity_mass_exponent"]
    binding_exponent = 1 - p["radius_mass_exponent"]

    def flow_factor(x):
        return x**exponent / ((1-solar_return_share)*x**binding_exponent + solar_return_share)

    cutoff = quad(lambda x: 1/flow_factor(x), 1-cap, 1)[0]/rate if rate else None
    initial_a = thrust/M
    dv_per_myr = (initial_a*Q_(1, "Myr")).to("km/s").m
    ly_per_myr = (Q_(1, "km/s")*Q_(1, "Myr")).to("light_year").m
    orbital_speed = (GM/(C["earth_radius_AU"]*AU))**0.5
    phase_per_dv = (1.5*Q_(1, "km/s")/orbital_speed).to("").m

    def rhs(t, state):
        x, dv, _, _ = state
        flow = flow_factor(x)
        acceleration = dv_per_myr * flow / x
        return [-rate*flow, acceleration, ly_per_myr*dv, phase_per_dv*acceleration/x]

    end = min(max(times), cutoff) if cutoff is not None else max(times)
    solution = solve_ivp(rhs, (0, end), (1, 0, 0, 0), rtol=1e-10, atol=1e-12, dense_output=True)
    assert solution.success, solution.message
    rows = {}
    for t in times:
        active = min(t, end)
        remaining, dv, distance, phase = solution.sol(active)
        distance += (t-active)*ly_per_myr*dv
        rows[str(t)] = dict(dv=Q_(dv, "km/s"), displacement=Q_(distance, "light_year"),
                            burn_time=Q_(active, "Myr"), stark_phase=phase,
                            remaining_solar_mass_fraction=remaining,
                            luminosity_change_fraction=remaining**exponent-1)
    return initial_a.to("m/s^2"), Q_(cutoff, "Myr") if cutoff is not None else None, rows


def case(power, mirror, thrust, gross, loss, status, engine_row=None):
    fraction = (power/L).to("").m
    area = (4*pi*mirror["radius"]**2*fraction).to("m^2")
    mass = (area*mirror["areal_density"]).to("kg")
    solar_return = engine_row.get("solar_return_power", Q_(0, "W")) if engine_row else Q_(0, "W")
    share = (solar_return / engine_row["delivered"]).to("").m if solar_return.m else 0
    accel, cutoff, motion = trajectory(thrust, loss, share)
    thermal_units = dict(station_mass="kg", station_and_radiators_mass="kg", fusion_power="W",
                         waste_heat="W", radiator_area="m^2", radiator_mass="kg")
    thermal = {key: engine_row.get(key) if engine_row else Q_(0, unit)
               for key, unit in thermal_units.items()}
    return dict(**thermal, status=status, captured_power=power, captured_fraction=fraction,
                radius=mirror["radius"], mirror_area=area, sphere_area_fraction=fraction,
                mirror_mass=mass, body_mass_fractions={k: (mass/v).to("").m for k, v in bodies.items()},
                temperature=mirror["temperature"], gross_lift=gross, mass_loss=loss,
                luminosity_change_at_fuel_cap=(1-cap)**p["luminosity_mass_exponent"]-1 if cutoff else None,
                solar_masses_per_year=(loss*Q_(1, "yr")/M).to("").m, thrust=thrust,
                acceleration=accel, solar_return_share=share, fuel_cap_time=cutoff, trajectory_Myr=motion)

fraction = s["captured_fraction"]
zero = Q_(0, "kg/s")
cases = {"S": case(L*fraction, s, s["thrust"], zero, zero,
                   "Recycling-corrected hardware sizing; finite-disk optics and controls unverified")}
active_cases = {"R": "realistic", "R0": "fallback", "C": "published_ceiling",
                "C_corrected": "corrected_ceiling"}
for name, key in active_cases.items():
    row = engine[key]
    cases[name] = case(row["captured_power"], l, row["thrust"], row["gross_lift"], row["mass_loss"],
                       row.get("status", "Conditional on collection, fusion and distributed heat rejection"),
                       row)
ideal_cases = {}
for name, key in [("R", "realistic_ideal"), ("R0", "fallback_ideal")]:
    row = engine[key]
    ideal_cases[name] = case(row["captured_power"], l, row["thrust"], row["gross_lift"],
                            row["mass_loss"], "Speed-up benchmark with lossless delivery and ideal lift", row)
save("03_cases", dict(cases=cases, ideal_lift_cases=ideal_cases, effective_cap_solar_mass_fraction=cap,
                      aperture_over_sphere_to_deliver_one_L_at_baseline_optics=1/(P["lifting_mirror"]["reflectivity"]*P["lifting_mirror"]["intercept"]),
                      model="Straight-line evolving solar mass and luminosity, then coast; ignores the Galactic potential",
                      ideal_BC_Eq34_upper_bound=dict(
                          thrust=s["ideal_eq34_upper_bound"],
                          acceleration=s["ideal_eq34_upper_bound"]/M,
                          trajectory_Myr=trajectory(s["ideal_eq34_upper_bound"], zero, 0)[2]),
                      ideal_passive_comparisons={
                          key: dict(thrust=(factor*L/c).to("N"), acceleration=(factor*L/(c*M)).to("m/s^2"))
                          for key, factor in [("BC_hemisphere", 1/2), ("Caplan_parabolic", 2/3),
                                              ("integrated_parabolic_bound", 3/4)]}))
