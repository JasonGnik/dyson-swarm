"""Synchronize the numerical tables in design and CAD notes with the checked JSON."""
raise SystemExit("Historical Round 1 implementation. Use calcs/model.py for the current release.")
from pathlib import Path
import json

here = Path(__file__).resolve().parents[1]
out = here / "out"
result = json.loads((out / "logistics.json").read_text())
bom = json.loads((out / "vehicle_bom.json").read_text())
phases = result["phases"]
total = result["totals"]
ring = result["mercury_to_ring"]
trade = result["trade"]

def table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"]*len(headers)) + " |"]
    lines.extend("| " + " | ".join(map(str,row)) + " |" for row in rows)
    return "\n".join(lines)

def write_section(filename, content):
    path = here / "notes" / filename
    marker = "<!-- derived from checked logistics outputs -->"
    original = path.read_text().split(marker)[0].rstrip()
    path.write_text(original+"\n\n"+marker+"\n\n"+content.strip()+"\n")

def number(value):
    return f"{value:,.1f}"

def windows(p):
    return ["–".join(map(str,[a,b-1])) for a,b in (p["years_half_open"][s] for s in ("optimistic","central","pessimistic"))]

date_table = table(["Phase","Optimistic","Central","Pessimistic","Operational milestone"],[
    [p["phase"],*windows(p),p["name"]] for p in phases])
flight_keys = ["earth_surface_cargo_ships","earth_staging_freighters","crew_HLS_sorties","depots","tanker_launches","SLS_Orion_launches","total_dedicated_earth_launches"]
flight_table = table(["Phase","Cargo to surface","Cargo to lunar orbit","HLS","Depots","Tankers","SLS/Orion","Earth launches"],
                     [[p["phase"],*[p[k] for k in flight_keys]] for p in phases]+[["Total",*[total[k] for k in flight_keys]]])
mass_keys = ["earth_to_lunar_surface_cargo_t","earth_to_lunar_staging_orbit_cargo_t","moon_surface_to_staging_useful_t",
             "lunar_staging_to_mercury_gross_t","landed_Mercury_seed_this_phase_t","landed_Mercury_support_this_phase_t",
             "mercury_surface_to_driver_gross_t","ring_delivered_by_date_t"]
mass_table=table(["Phase","Earth → Moon ground t","Earth → staging t","Moon ground → staging net t","Staging → Mercury wet t",
                  "Mercury seed received t","Mercury support received t","Ring freight committed gross t","In slots by phase end, incremental t"],
                 [[p["phase"],*[number(p[k]) for k in mass_keys]] for p in phases]+[["Total",*[number(total[k]) for k in mass_keys]]])
def supplies(p):
    return [number(p[k]/scale) for k,scale in [
        ("ground_methalox_full_load_t",1000),("refill_requirement_t",1000),("lunar_water_feed_t",1),("lunar_ascent_hydrolox_t",1),
        ("cruise_xenon_t",1),("mercury_storable_t",1),("lunar_propulsion_plant_MWh",1000),("seed_SEP_MWh",1000),("earth_to_surface_indicative_USD",1e9)]]
supply_table=table(["Phase","Earth methalox kt","LEO refill kt","Water feed t","Ascent hydrolox t","Cruise Xe t","Mercury storable t",
                     "Propellant plant GWh","Cruise SEP GWh","Surface cargo at offer, USD bn"],
                   [[p["phase"],*supplies(p)] for p in phases]+[["Total",*supplies(total)]])
peak=max(result["annual_freight"],key=lambda row:row["tankers"])
batches=ring["transport_batches"]
arrivals=", ".join(f"{n} in {yr}" for yr,n in ring["arrivals_by_year"].items()) or "none"
case_table=table(["Transfer case","Δv km/s","Tug buses","Xe t","Gross surface freight t","Electrical energy GWh","SEP time at duty, yr"],
                 [[name,number(v["tug_total_kms"]),v.get("tug_bus_count","no finite fleet under sizing limits"),
                   *[number(v[k]) if k in v else "—" for k in ["SEP_propellant_t","driver_gross_t"]],
                   number(v["SEP_electric_MWh"]/1000) if "SEP_electric_MWh" in v else "—",
                   number(v["minimum_power_limited_years"]) if "minimum_power_limited_years" in v else "—"]
                  for name,v in [("Live collector, 7°",ring),("Collector including dry growth, 7°",trade["collector_with_growth_ring"]),
                                 ("Additional eccentricity allowance",trade["eccentricity_allowance_ring"]),("60° inclination",trade["ring_high_inclination"])]])
report=f"""
## Calculated freight and dates

{date_table}

Intervals include both displayed years. Central seed departures span {min(result['seed_departure_years'])}–{max(result['seed_departure_years'])}. Two loads arrive per year from {min(result['seed_arrival_years'])} to {max(result['seed_arrival_years'])}. Support arrives every year from {result['support_arrival_years'][0]} to {result['support_arrival_years'][-1]}. The model books operating imports after all seed equipment arrives.

{flight_table}

The peak year is {peak['year']}, with {peak['tankers']} tanker launches. At six days per tanker and 70% pad availability this requires {peak['required_effective_tanker_lanes']} parallel tanker launch streams, plus access for recipient cargo vehicles. Two streams supply about 85 tankers/year under the assumption. The small remaining margin makes a multiyear procurement schedule more credible than recovery within a single season.

{mass_table}

A tonne on successive legs is the same material moving through the chain. The two Earth cargo columns add to {number(total['earth_to_LEO_manifest_cargo_t'])} t of manifested cargo through LEO. The separately booked tanker offload is {number(total['tanker_gross_offload_t'])} t. Luna-origin gross liftoff is {number(total['moon_departure_gross_t'])} t. All 50 Mercury landers also leave {number(total['mercury_surface_lander_hardware_t'])} t of hardware on the planet. Industrial spares brought to Mercury and later packed for the ring count once as imports.

{supply_table}

Earth ground figures are full stack loads. At assumed O/F 3.6 and methane lower heating value 50 MJ/kg, they correspond to {number(total['earth_methane_LHV_input_TJ']/1000)} PJ chemical energy. This is a thermal energy reference. It excludes cryogen production, pad operations, the separately counted SLS missions and industrial facility embodied energy. The two electrical columns cover lunar propellant preparation and interplanetary thrust. The port and tug energy for one separate ring shipment appear below. Leave production and customer beam energy to their respective subsystem ledgers.

## Current ring placement and failure envelope

{case_table}

The live collector is {number(ring['ring_useful_t'])} t at {ring['orbit_AU']:.2f} AU. The pilot uses {ring['tug_bus_count']} bus assemblies delivering {ring['tug_power_kW']:,.0f} kW to thrusters. It needs {number(ring['cold_gas_O2_t'])} t of circularization oxygen and {number(ring['packaging_t'])} t of carriers. Surface launch electricity is {number(ring['driver_electric_MWh'])} MWh. Loading a single assumed {ring['conditional_port_t_yr']:.0f} t/year service line takes {ring['port_loading_years_per_kit']:.2f} years, then the tug takes at least {ring['minimum_power_limited_years']:.2f} years at 65% duty. The ledger conservatively starts port work once a whole kit and its imports are ready. Concurrent partial loading could shorten the schedule. Procurement charges the full ring transfer when committed, even if arrival falls outside the booked horizon.

A sail-only comparison starts after Mercury escape on a circular solar orbit. Even granting perfect reflection over the existing collector footprint gives about {trade['ring_sail']['ideal_years_if_existing_area_perfect_mirror']:.0f} years of ideal coplanar spiral. A separate 15 g/m² sail including supports would require {trade['ring_sail']['area_m2']:,.0f} m² and {trade['ring_sail']['additional_sail_t']:.1f} t for a seven-year ideal spiral. This omits plane steering, capture and final slot insertion. Folded industrial freight therefore uses metered SEP in the pilot ledger.

The Mercury parts recipe supplies a tug dry import fraction of {ring['tug_import_fraction_used']:.1%}. With the two explicit import allocations and whole-unit manufacturing limits, conditional slot receipts are **{arrivals}**. The program commissions **{total['ring_delivered_by_date_t']/ring['ring_useful_t']:.0f}** collectors before its 2110 cutoff. Qualified Mercury-to-slot throughput and firm engine delivery both remain zero. A last usable-time check must include storage at Mercury, transit and the collector's separate service interval. The 60° case exceeds the throughput or tank capacity achievable by adding more of the selected buses. The extra 9.5 km/s stress case alone needs {number(trade['eccentricity_allowance_ring']['SEP_propellant_t'])} t Xe against 200 t available for all collector imports in the booked program.

## Reproduction

Run the following from the swarm root. The first command reads live Moon, Mercury, architecture and collector files, evaluates {len(result['automated_checks'])} explicit pass/fail checks and commits the ledger only after those checks pass. Its separate stowage calculation fits the ten racks geometrically. The second updates these tables and the CAD tables.

```sh
PYTHONDONTWRITEBYTECODE=1 ../.venv-dyson/bin/python logistics/calcs/model.py
PYTHONDONTWRITEBYTECODE=1 ../.venv-dyson/bin/python logistics/calcs/render_tables.py
```

The machine ledger records input hashes and revision strings. A refreshed upstream model can change the ring result independently of Earth–Moon launch counts. [Parameters](../params.yaml) · [Physics and program model](../calcs/model.py) · [Independent checks](../calcs/verification.py) · [Machine ledger](../out/logistics.json)
"""
write_section("design.md",report)
parts_table=table(["Stage","Part","Count","Material and contents","Envelope m","Each kg","Line kg"],
                  [[r["stage"],r["part"],r["count"],r["material_and_function"],r["envelope_m"],f'{r["each_kg"]:g}',f'{r["line_mass_kg"]:g}'] for r in bom["parts"]])
mass_breakdown=table(["Stage","Allocated hardware t","18% growth t","Dry design t"],
                     [[s,number(m),number(bom["design_dry_t"][s]-m),f'{bom["design_dry_t"][s]:.3f}'] for s,m in bom["base_t"].items()])
write_section("cad_spec.md",f"""
## Dimensioned hardware inventory

{parts_table}

{mass_breakdown}

## Build-sequence labels

{date_table}

{mass_table}

Use a solid arrow for each booked freight stream and a dashed arrow for the proposed ring and engine handoffs. The first conditional ring slot is **{arrivals}**. For the ring inset label {number(ring['driver_gross_t'])} t gross at Mercury, {number(ring['ring_useful_t'])} t in the working slot and {ring['orbit_AU']:.2f} AU. Show the assumed {ring['conditional_port_t_yr']:.0f} t/year assembly-port service and {ring['minimum_power_limited_years']:.2f}-year minimum powered transit at duty. For the Earth inset label each full 75 t landed load with 14 tankers and one cargo ship, plus a separately shared depot.
""")
