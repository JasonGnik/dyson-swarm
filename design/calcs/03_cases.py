"""Common case table and mass-dependent trajectories with a finite exhaust budget."""
from scipy.integrate import quad, solve_ivp

from common import AU, C, GM, M, P, Q_, polar_step_caps, read_output, save, source_json

p = P["engine"]
s = read_output("01_mirrors")["statite"]
engine = read_output("02_engine")
cap = min(p["fuel_cap_solar_mass"], p["helium_inventory_fraction"])
times = p["report_times_Myr"]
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



zero = Q_(0, "kg/s")
s_accel, _, s_motion = trajectory(s["thrust"], zero, 0)
s.update(acceleration=s_accel, mass_loss=zero, gross_lift=zero,
         trajectory_Myr=s_motion, body_mass_fractions={k: (s["mass"]/v).to("").m for k,v in bodies.items()},
         full_fill_local_acceleration=(s["full_fill_local_thrust"]/M).to("m/s^2"),
         full_fill_uniform_acceleration=(s["full_fill_uniform_thrust"]/M).to("m/s^2"))
s["polar_screen"] = {str(t): dict(cap=limit, fraction_of_cap=(s_accel/limit).to("").m,
                                 passes=s_accel <= limit)
                     for t, limit in polar_step_caps().items()}
assert all(row["passes"] for row in s["polar_screen"].values())

comparator = engine["published_ceiling"]
accel, cutoff, motion = trajectory(comparator["thrust"], comparator["mass_loss"], 0)
comparator.update(acceleration=accel, fuel_cap_time=cutoff, trajectory_Myr=motion)
retired = source_json("archive_v2/calcs/out/03_cases.json")["cases"]
reason = "Requires lift efficiency 0.5, unsupported by sim/SIM_EXPLAINED.md"
save("03_cases", dict(primary_case="S",
    mission_propulsion_cases=["S"], comparator_cases=["C"], research_experiments=["R_RF"],
    cases=dict(S=s, R_RF=dict(status=engine["status"], propulsion_case=False,
                            firm_engine_service=engine["firm_engine_service"], supply_limited=engine["supply_limited"],
                            energy_limited=engine["energy_limited"]), C=comparator),
    retired_v2={name: dict(retirement_reason=reason, **retired[name]) for name in ("R", "R0")},
    model="Continuous polar S at fixed solar mass; C inherits v2 mass-dependent free-space comparison. Galactic motion omitted."))
