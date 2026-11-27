"""Refresh quantitative sections of the three Mercury handoff documents."""
if __name__ == "__main__":
    from r3_report import render
    render()
    raise SystemExit
from pathlib import Path
import csv
import json
import math
import sys
from collections import defaultdict

BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE.parent/"calcs"))
from swarm_common import save_json,load_params
p=load_params(BASE/"params.yaml")
d=json.loads((BASE/"out/mercury.json").read_text())
c,t=d["collector"],d["transfer"]
k=d["collector_and_transfer_recipe_per_kg_installed_before_losses"]
f=d["plant_recipe_per_kg"]
m=c["mass"]
sc=d["scenarios"]
central=sc["central"]["summary"]
first=d["targets"][0]
s=d["site_stresses"]

def update(file,token,lines):
    path=BASE/"notes"/file
    start=f"<!-- {token} -->"
    end=f"<!-- END {token} -->"
    before,rest=path.read_text().split(start)
    _,after=rest.split(end)
    path.write_text(before+start+"\n\n"+"\n".join(lines)+"\n\n"+end+after)

def table(head, rows):
    def row(cells):
        return "| "+" | ".join(map(str,cells))+" |"
    return [row(head),row(["---"]*len(head)),*[row(cells) for cells in rows]]

def sci(x):
    return f"{x:.3g}"

labels={"single_seed":"Hold one cell","build_to_maintenance_cap":"Grow to repair-import ceiling","match_imports_and_demonstrate_one_copy":"Match outbound production and demonstrate one daughter"}
growth=table(["Policy, central supply","Cell limit","First capture, year","Complete kits / 300 yr"],
             [[labels[key],v["cell_limit"],f'{v["first_capture_year"]:.2f}',v["complete_kits_in_300_yr"]] for key,v in d["replication_policy_trade"].items()])
lines=[
    f'**The operating plan reaches none of the five requested capture fractions.** For the smallest, the first fill takes {first["ideal_nonoverlap_kit_count"]:.3g} complete collectors and {first["first_fill_surface_ore_kg"]:.3g} kg of treated feed. This exceeds the shallow planning inventory by {first["ore_over_planning_accessible"]:.1f} times. Even the optimistic supply case has an all-time active-stock upper bound of {sc["optimistic"]["summary"]["import_lifetime_upper_bound_fraction"]:.3g} solar luminosities under a constant import contract.',
    "",
    f'The live collector is {m/1000:.2f} t installed wet at {c["ring"]:.2f} AU. It intercepts {c["gross"]/1e6:.2f} MW across its projected silhouette and {(c["pv_intercept_W"] or 0)/1e6:.2f} MW on the PV area. The element supplies {c["dc"]/1e6:.3f} MW gross electrical and {c["beam"]/1e6:.3f} MW at the transmitting aperture. The separately reported grown wet allowance is {c["wet_with_growth_kg"]/1000:.2f} t. Year arrays use installed wet mass and exclude unallocated growth reserve. The source is {c["revision"].split(".")[0]}.',
    "",
    "### Growth, commissioning and power",
    "",
    *table(["Case", "Assumed imports t/yr","First daughter after commissioning, yr","Operating cell ceiling","First complete kit, yr from landing","First ring capture, yr","Peak gross MW","Peak fraction of L☉"],
           [[key,p["cases"][key]["import_kg_yr"]/1000,f'{v["summary"]["first_seed_doubling_after_commission_yr"]:.2f}',v["summary"]["installed_cell_cap"],f'{v["summary"]["first_complete_kit_year"]:.2f}',f'{v["summary"]["first_capture_year"]:.2f}',sci(v["summary"]["peak_capture_fraction"]*3.828e20),sci(v["summary"]["peak_capture_fraction"])] for key,v in sc.items()]),
    "",
    "The first daughter doubles installed machinery. Later copies face import and maintenance limits. Year zero means the complete landed seed has landed. Production starts at year three. The tables assume unqualified freight and an uninterrupted supply contract beyond the dated LOG campaign. A qualified-service-only run gives zero delivered power. Current LOG phase windows and deliveries are in the JSON alongside these independent long-horizon cases.",
    "",
    *growth,"",
    f'The finite LOG manifest lands the seed racks in {min(d["peer_campaign"]["seed_arrival_years"])}–{max(d["peer_campaign"]["seed_arrival_years"])} and conditionally delivers to the ring in {", ".join(str(y)+" ("+str(n)+" kit)" for y,n in d["peer_campaign"]["ring_arrivals_by_year"].items()) or "none"}. The longer growth study measures independently from the completed landing. Cargo inventory, order dates and receipt timing explain the difference between the two first-light estimates.',
    "",
    f'One copy takes {f["ore_kg"]*100:.1f} t of treated feed plus 280 t of civil movement, including 180 t of thermal storage. Its landed-machine equivalent is {d["local_replica_mass_closure"]*100:.2f}% locally manufacturable by dry mass. A copy uses {f["import_kg"]["precision_parts"]*100:.2f} t of imported equipment and {f["imported_wear_to_scrap_kg"]*100:.2f} t of additional spent process supplies. Initial construction must also supply the 29 GJ warm-vault charge. The installed workshop consumes {f["factory_electric_MJ"]:.1f} MJ per kg in fabrication and treatment. Its bus-energy payback at mean generated power is {d["factory_embodied_bus_payback_days"]:.0f} days, before civil startup or Earth-side embedded energy.',
    "",
    "### Material and freight balance per attempted element",
    "",
    *table(["Flow","Metric tonnes"],[
      ["Useful installed collector, including slot propellant",f"{m/1000:.3f}"],
      ["Dedicated tug dry hardware",f'{t["tug_kg_per_kg"]*m/1000:.3f}'],
      ["Surface packaging",f'{t["packaging_kg_per_kg"]*m/1000:.3f}'],
      ["Tug propellant, separate from collector fill",f'{t["propellant_kg_per_kg_kit"]*m/1000:.3f}'],
      ["Local O₂ for parking-orbit handoff",f'{t["local_O2_kg_per_kg"]*m/1000:.3f}'],
      ["Total gross freight",f'{k["freight_kg"]*m/1000:.3f}'],
      ["Mercury feed treated",f'{k["ore_kg"]*m/1000:,.1f}'],
      ["Mixed residue in lined stockpiles",f'{sum(k["mixed_residue_kg"].values())*m/1000:,.1f}'],
      ["Byproducts retained in separate streams",f'{sum(k["coproduct_kg"].values())*m/1000:,.1f}'],
      ["Hardware and fluid imports, plus purchased process wear",f'{(sum(k["import_kg"].values())+k["imported_wear_to_scrap_kg"])*m/1000:,.1f}']]),"",
    f'The ore limiter is **{k["limiting_element"]}**. Lunar factories can potentially provide glass and alloy stock. The Moon team publishes {d["peer_campaign"]["moon_conditional_freight_capacity_kg_yr"]:,.0f} kg/year conditional gross freight capacity and {d["peer_campaign"]["moon_qualified_freight_kg_yr"]} kg/year qualified. Critical finished parts and inert propellant are booked as landed imports from the Earth–Moon chain. Planetary crustal abundance does not qualify a valve or a radiation-tolerant die.',
    "",
    f'Per kilogram of installed kit the surface plant spends {k["factory_electric_MJ"]:.1f} MJ in treatment and fabrication and {k["freight_electric_MJ"]:.1f} MJ on surface freight. The in-space tug requires another {t["sep_electric_MJ_per_kg_kit"]:.1f} MJ. The corresponding energy-equivalent payback per accepted kit is {d["collector_electric_energy_payback_days"]:.0f} days at gross collector DC. Power delivered at a user takes longer to pay back. The low-inclination tug consumes {t["tug_mean_electric_W_per_kit"]/1000:.1f} kW calendar-average per kit for at least {t["transit_yr"]:.2f} years. Circular coplanar Hohmann impulses sum to {t["circular_reference_dv_m_s"]/1000:.2f} km/s. The LOG parking, plane and spiral budget is {t["budget_dv_m_s"]/1000:.2f} km/s. Conditional ring service requires {c["transfer_time_yr"]:.2f} years stowed/commissioning followed by {c["life"]} operating years. A five-year limit from departure yields {max(d["central_total_life_debited_capture_W"])/1e6:.2f} MW peak in the central case.',
    "",
    f'Gross handling capacity at a single customer port corresponds to {p["delivery"]["service_kg_per_cell_yr"]/(k["freight_kg"]*m):.3f} complete collector-equivalent consignments per year before other limits. A 10 t logistics accounting batch represents {10000/(k["freight_kg"]*m):.4f} of a complete gross consignment. There is no demonstrated delivery cadence.',
    "",
    *table(["Recovered chemical constituent","kg / new 100 t workshop","kg / attempted kit incl. service hardware and coproducts","kg remaining in kit-batch residue"],[[el,f'{f["recovered_kg"][el]*100000:,.1f}',f'{k["recovered_kg"][el]*m:,.1f}',f'{k["mixed_residue_kg"][el]*m:,.1f}'] for el in k["recovered_kg"]]),
    "",
    "### First fill at each requested capture milestone","",
    *table(["First-pass fraction","Active kits","Installed kg","Installed / Mercury mass","Feed / Mercury mass","Feed / shallow inventory","Annual replacement import floor, kg"],[[r["capture_fraction"],sci(r["ideal_nonoverlap_kit_count"]),sci(r["installed_mass_kg"]),sci(r["installed_fraction_mercury"]),sci(r["first_fill_surface_ore_fraction_mercury"]),sci(r["ore_over_planning_accessible"]),sci(r["annual_replacement_import_floor_kg"])] for r in d["targets"]]),
    "",
    f'Shallow planning inventory is {d["material_inventory"]["planning_accessible_ore_kg"]:.3g} kg. The deeper sensitivity gives {d["material_inventory"]["deep_sensitivity_ore_kg"]:.3g} kg. Feed is surface mass disturbed and treated. Only part leaves the planet. Per-target imported mass, mixed residue and separate surface and in-space electricity appear in the JSON. More distant or heavily shadowed collectors require additional area for the same capture.',
    "",
    f'The Al grade/recovery stress changes treated rock per attempted kit from {d["Al_assay_trade"][0]["fixed_recipe_common_feed_kg_per_kit"]/1000:,.0f} t at 4% / 50% to {d["Al_assay_trade"][2]["fixed_recipe_common_feed_kg_per_kit"]/1000:,.0f} t at 8% / 75%, holding the bill fixed. Complete imported flight assemblies weigh {sum(c["whole_import_by_flight_unit_kg"].values())/1000:.1f} t per kit. This is already included in its purchased-material ledger. The LOG tug parts imply {100*t["tug_dry_import_fraction"]:.1f}% imported by dry mass. Field sites cannot replace a missing conversion head with an equal mass of metal.',
    "",
    f'At the central maximum observed over the 300-year run, the most heavily loaded radiator loop reaches {central["peak_loop_capacity_fraction"]:.1%} of its rejection allowance, the process/hotel bus reaches {central["peak_bus_capacity_fraction"]:.1%}, and the refinery reaches {central["peak_refinery_feed_capacity_fraction"]:.1%} of feed capacity. These are separate maxima. Imported inventory and discrete commissioning slow output before the seed uses its full electrical nameplate.',
    "",
    "### Calendar sensitivity if hard constraints are removed","",
    *table(["Capture","Constrained arrival","Optimistic perpetual doubling, yr","Central perpetual doubling, yr","Pessimistic perpetual doubling, yr"],[[r["capture_fraction"],"Unreachable",*[f'{sc[name]["summary"]["counterfactual_unlimited_imports_sites_and_ore_milestone_yr"][str(r["capture_fraction"])]:.1f}' for name in sc]] for r in d["targets"]]),
    "",
    "The three right-hand columns deliberately remove supply, site and accessible-ore caps. They apply each measured model first-copy time T indefinitely, accepting q₀ exp(gt) kits/year where g = ln(2)/T. Integrate the last five service years with a transit lag. These dates illustrate the error from extending the early growth rate. The import bound uses annual imported kilograms divided by imports per commissioned unit, multiplied by service life, with two kits of rounding/WIP slack.",
]
update("design.md","RESULTS",lines)
with (BASE/"calcs/parts.csv").open() as stream:
    parts=list(csv.DictReader(stream))
bom=[]
for r in parts:
    count=int(r["count"])
    mass=float(r["each_kg"])
    share=float(r["import_share"])
    mix=p["local_material_classes"][r["local_mix_class"]]
    bom.append(dict(group=r["group"],name=r["item"],count=count,envelope_m=[float(r[x]) for x in ["length_m","width_m","height_m"]],material=r["material"],
             unit_mass_kg=mass,total_mass_kg=count*mass,unit_imported_mass_kg=mass*share,
             unit_local_material_kg={k:mass*(1-share)*v for k,v in mix.items()}))
assert math.isclose(sum(r["total_mass_kg"] for r in bom),d["seed_mass_kg"])
save_json(BASE/"out"/"parts.json",dict(seed_hardware=bom,total_dry_kg=d["seed_mass_kg"],local_thermal_store_kg=p["civil"]["local_thermal_store_kg_per_cell"],
                local_cut_and_fill_kg=p["civil"]["local_cut_and_fill_kg_per_cell"],basis="Unqualified supplier-level allocations. Dimensions stowed only if specified; external transport infrastructure excluded."))
update("cad_spec.md","PARTS",table(["Group / hardware","Qty","L × W × H (m)","kg each","Installed kg","Imported kg each","Material / purchased content"],
    [[r["group"]+" / "+r["name"],r["count"]," × ".join(f"{v:g}" for v in r["envelope_m"]),f'{r["unit_mass_kg"]:g}',f'{r["total_mass_kg"]:g}',f'{r["unit_imported_mass_kg"]:.1f}',r["material"]] for r in bom])+
    ["",f'Total **{d["seed_mass_kg"]:,.0f} kg**. The element-by-element local mass for each line is in `out/parts.json`. Imported internals are purchased assemblies. Local products use assumed alloy and ceramic blends.'])
update("iterations.md","ITER",[
  f'Final live interface uses a {m/1000:.2f} t wet collector at {c["ring"]:.2f} AU. It yields {c["gross"]/1e6:.2f} MW gross optical capture and {c["dc"]/1e6:.2f} MW DC. {k["limiting_element"]} limits feed in this build. Additional marginal Ti purchased is {d["titanium_trade"]["added_Ti_import_kg_per_kit"]:.1f} kg per attempted kit. Assembly-specific local alloys give {f["local_kg"]["Al"]*100:.2f} t Al per daughter and move the central first-copy interval to {d["early_doubling_time_yr"]["central"]:.2f} years from commissioning.',
  "",*growth,"",
  f'Monthly versus half-month resolution gives first completed daughter at year {central["first_copy_service_year"]:.3f} versus {d["checks"]["half_step_first_copy_yr"]:.3f} after landing. The corresponding peak fractions are {central["peak_capture_fraction"]:.3g} and {d["checks"]["half_step_peak_fraction"]:.3g}. Doubling leakage and lengthening darkness to 112 days leaves {s["doubled_leak_K_after_112d"]-s["minimum_unpowered_vault_K"]:.1f} K of modeled vault margin. Checks run in seconds with the shared design interpreter.',
  "",f'The long-horizon central scenario includes {p["cases"]["central"]["import_kg_yr"]/1000:.0f} t/year of resupply. The LOG campaign has dated receipts only through its published phase windows. SHA-256 input fingerprints, conditional kit receipts, commissioned stock, stowed-life sensitivity and exact monthly resource-check residuals are retained in `out/mercury.json`.'])
