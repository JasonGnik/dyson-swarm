"""Per-kg mirror production and optical energy return."""
from common import AU, C, L, P, Q_, read_output, save

p = P["industry"]
mirror = read_output("01_mirrors")["lifting"]
launch = read_output("05_logistics")["mercury_driver"]["electrical"]
inputs = {k: Q_(v, "MJ/kg") for k, v in p["build_energy_MJ_kg"].items()}
inputs["launch"] = launch
build = sum(inputs.values())
life = Q_(p["mirror_life_yr"], "yr")
reflected = (mirror["reflected_power"]/mirror["mass"]*p["availability"]).to("W/kg")
hotspot = reflected*(1-p["factory_beam_share"])*P["lifting_mirror"]["intercept"]
factory = reflected*p["factory_beam_share"]*p["factory_intercept"]*p["factory_conversion"]


def balance(power):
    delivered = (power*life).to("MJ/kg")
    return dict(power_per_mass=power, lifetime_energy=delivered, eroi=(delivered/build).to(""),
                payback=(build/power).to("day") if power.m else None)


mercury_disk_power = (L/4*(Q_(C["R_mercury_m"], "m")/(C["a_mercury_AU"]*AU))**2).to("W")
cases = read_output("03_cases")["cases"]
real_mass = cases["R"]["mirror_mass"]
real_factory_beam = real_mass*factory/p["factory_conversion"]
replace_power = (real_mass*build/life).to("W")
seed_process_power = (Q_(p["seed_kg"], "kg")*build*Q_(p["specific_throughput_per_yr"], "1/yr")).to("W")
save("06_energy", dict(inputs=inputs, total_build=build, reflected=balance(reflected),
                       hotspot=balance(hotspot), factory=balance(factory),
                       min_factory_share_for_mirror_energy=(build/life/reflected/
                           (p["factory_intercept"]*p["factory_conversion"])).to(""),
                       mercury_natural_disk_power=mercury_disk_power,
                       R_factory_beam_over_disk_power=(real_factory_beam/mercury_disk_power).to(""),
                       R_replacement_electric_power=replace_power,
                       R_replacement_beam_over_disk_power=(replace_power/p["factory_conversion"]/mercury_disk_power).to(""),
                       seed_mirror_process_power=seed_process_power,
                       separate_mirror_radiator_mass=mirror["separate_radiator_mass"]))
