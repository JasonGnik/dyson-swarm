"""November review checks on the frozen release. Never run a producer to obtain expected values."""
import csv
import re
from ledger import Q_

BOOT = "blockers/blk1_checks.json"
CAL = "architecture/out/blk1_calendar.json"
POWER = "power_service/out/service.json"
TRAFFIC = "traffic/out/traffic.json"
OPTICS = "traffic/out/optics.json"
SPX = "spacex_baseline/out/schedules.json"
AMB = "spacex_baseline/ambitious/out/schedules_ambitious.json"
MD = "massdriver/accelerator/out/review.json"
MANIFEST = "massdriver/accelerator/out/integer_manifest.csv"
MD2 = "massdriver/accelerator/system/out/accelerator_system.json"
SOURCE_REPORTS = ("BLK1","BLK2","SPX","AMB","MD","MD2")
# Extra inputs outside the original owner/out/*.json snapshot pattern.
EXTRA = [BOOT, MANIFEST, MD, MD2, AMB, "spacex_baseline/ambitious/params.yaml","out/cap_build.json",
         "mercury/out/blk1_growth.csv","blockers/BLOCKERS.md", "evals/review1127.py","out/review_operating_cases.json"]


def material(a):
    path = "moon/out/industrial.json"
    bom = "bom/out/bom.json"
    a.context("bom",path,bom)
    balances = []
    for phase, data in a.read(path)["phases"].items():
        row = data["reference_design"]
        net = (row["raw_feed_kg_yr"] + sum(row["imported_process_makeup_kg_yr"].values())
               - row["first_article_quarantine_kg_yr"] - sum(row["annual_waste_including_witness_kg"].values()))
        published = a.read(bom)["scenarios"]["moon_"+phase+"_annual_products"]["total_mass_kg"]
        balances.append((phase,published,net))
    a.pairs("Lunar products against feed minus rejects",balances,"Independent cross-owner annual mass balance includes accepted Fe equivalent exactly once.")
    path = "out/cap_build.json"
    a.context("cross-subsystem",path,"../calcs/out/07_build.json")
    build = a.read("../calcs/out/07_build.json")["replacement_inventory"]
    scenarios = a.read(path)["scenarios"]
    a.pairs("Cap stock retirement across lifetimes",[(k,r["finished_turnover_kg_s"],
        (Q_(build["stock"]["value"],build["stock"]["unit"]) / Q_(int(k),"yr")).m_as("kg/s")) for k,r in scenarios.items()],
        "Stock divided by retirement age measures finished throughput.")


def operating_cases(a):
    path = "out/review_operating_cases.json"
    independent = "../review1127/swx/steering.json"
    design = a.read(path)
    a.context("collector",path,independent,"../review1127/swx/redesign.json")
    test = design["collector"]
    names = {"clear_worn":"worn","aged_healthy":"aged_wings_nominal_vanes","aged_worn":"aged_wings_worn_vanes",
             "aged_new_slot":"aged_wings_retuned_new_slot"}
    rows = [(k, test["steering_budget_m_s"][k], a.read(independent)["current"][v]["budget_m_s"]) for k,v in names.items()]
    case = a.read("../review1127/swx/redesign.json")["cases"]["nine_endpoint_modules_aged_full_burn_pre_exchange"]
    rows.append(("eligible rail W", test["candidate_end_of_cassette_eligible_W"], case["rail_W"]))
    rows.append(("candidate pair kg",test["candidate_pair_mass_kg"],a.read("../review1127/swx/redesign.json")["provisional_wet_pair_kg"]))
    a.pairs("Thermally commanded steering and 96 V late-life rail",rows,
            "Cross-check owner circuit and orbit solver against SWX's independent simulation.",rtol=2e-5)
    replay = design["service_sensitivity"]
    a.pairs("Customer service under exchange and missed delivery",
            [(k,r["lifetime_ceiling_GWh"],sum(r["annual_thermal_ceiling_GWh"])) for k,r in replay["cases"].items()],
            "Twenty metered years at each stress duty. Actual commissioned operating power remains zero.")
    a.context("mercury",path,"massdriver/out/massdriver.json","../review1127/swx/industry.json")
    scenarios=design["regional"]["growth_scenarios"]
    truth=a.read("../review1127/swx/industry.json")["growth"]["regional"]
    port=a.read("massdriver/out/massdriver.json")["mercury"]
    rows=[("studied terminal",scenarios["studied"]["annual_gross_limit_kg"],port["annual_gross_kg"]),
          ("warm outage",scenarios["outage_350K"]["annual_gross_limit_kg"],port["thermal_cases"]["selected_hotter"]["served_tonnes_with_original_bus_yr"]*1000)]
    for k,v in (("studied","studied_port"),("expanded_R3","published")):
        rows.extend([(k+" population",scenarios[k]["peak_pairs"],truth[v]["peak_live"]),
                     (k+" year",scenarios[k]["peak_year"],truth[v]["peak_year"])])
    funding = design["regional"]
    if funding["contracted_supplier_t_yr"] == 0:
        rows.append(("whole starts on zero contracted supply",funding["funded_first_attempts_from_actual_receipts"],0))
    a.pairs("Regional growth at the purchased port boundary",rows,"Replay the original conditional cohorts at explicit terminal ratings.")
    a.row("KNOWN_LIMIT","Aged fleet admission and paid transition",
          "Aged fixed-slot demand exceeds available delta-v. A vacant-lane transition and a measured failure duty are needed to credit a fleet crossover.")


def industry(a):
    path = "mercury/out/blk1_growth.csv"
    a.context("blockers",BOOT,CAL,path)
    with (a.root/path).open() as f:
        rows = list(csv.DictReader(f))
    c = a.read(CAL)
    total = sum(float(r["earth_landed_kg"]) for r in rows)
    issued = sum(c[k] for k in ("overhaul_earth_t","tool_kits_earth_t","annual_port_renewal_earth_t","steady_annual_earth_product_t"))
    a.pairs("BLK1 Earth purchases and annual growth",[
        ("Earth receipts plus 110 t founder",a.read(BOOT)["total_earth_including_founder_t"],110+Q_(total,"kg").m_as("t")),
        ("steady inbound",a.read(BOOT)["steady_inbound_t_per_year"],issued),
        *((r["year"],float(r["new_kg"]),float(r["build_earth_kg"])+float(r["build_mercury_kg"])) for r in rows)],
        "Build purchases, maintenance and renewal are paid from finite Earth freight.")
    years=[c["pilot_year"],*(v for k,v in sorted(c["conditional_stock_gates_t"].items(),key=lambda x:int(x[0]))),
           c["port_procurement_gate"],c["first_dispatch_batch_year"],c["first_meter_year_if_qualified"]]
    a.check("BLK1 ordered commissioning gates",all(x<y for x,y in zip(years,years[1:])) and issued<=c["inbound_cap_t"]
            and c["real_first_meter_year"] is None,"Factory, port, dispatch and customer occur in that order in this scenario.",{"years":years})


def surface(a):
    a.context("power_service",POWER)
    p = a.read(POWER)
    balances=[]
    for row in p["dispatch"]:
        k=row["config"]
        balances.extend([(k+" generation",row["generated_kWh"],row["source_to_link_kWh"]+row["unused_source_and_remote_kWh"]),
                         (k+" assay kWh",row["assay_kWh"],(Q_(p["conditional_interruptible_assay_W"],"W")*Q_(row["assay_hours"],"h")).m_as("kWh"))])
    wire = p["trade"][0]
    balances.append(("cable source kW", wire["dc_input_kW"],wire["delivered_kW"]+sum(wire["heat"].values())))
    a.pairs("Lunar assay energy and feeder heat",balances,"Annual dispatch and short cable losses cross-foot, including unsuccessful trial configurations.")
    a.context("traffic",TRAFFIC,OPTICS)
    t = a.read(TRAFFIC)
    checks=[(k,r["number_density_m3"],r["count"]/r["volume_m3"]) for k,r in t["population_cases"].items()]
    a.pairs("Population per occupied volume",checks,"Number density in each declared volume.",atol=1e-35)
    balances=[]
    for case in a.read(OPTICS)["cases"]:
        for radius,bands in case["observer_by_radius_and_sine_latitude"].items():
            for lat,r in bands.items():
                sw=r["disk"]["mean"]+r["other_SW"]["mean"]
                ir=r["IR"]["mean"]
                label=f"{case['case']} {radius} AU {lat}"
                balances.extend([(label+" incident",r["incident"]["mean"],sw+ir),
                                 (label+" absorbed",r["absorbed_proxy"]["mean"],sw+ir/.70)])
    a.pairs("Planet light by spectral band",balances,"Incident and absorbed proxies use distinct normalizations.")
    if t["ten_percent_deployment_admitted"] or t["qualified_dense_pairs"] != 0:
        a.row("FAIL","Dense admission evidence","Nonzero admission requires a replacement debris and failure qualification record.")
    else:
        a.row("KNOWN_LIMIT","Dense admission evidence","Sampled recovery and illumination studies supply no qualified dense deployment.")


def calendars(a):
    a.context("spacex_baseline",SPX)
    for name,case in a.read(SPX)["cases"].items():
        annual=case["annual"]
        years=[r["year"] for r in annual]
        m=case["milestones"]
        gates=[m[k] for k in ("mercury_workshop","mercury_seed","mercury_daughter","mercury_district","mercury_first_pair")]
        a.check(name+" SPX chronology",years==list(range(years[0],years[-1]+1)) and all(x<y for x,y in zip(gates,gates[1:])),
                "Continuous annual rows and ordered customer prerequisites.",{"gates":gates})
        a.pairs(name+" SPX landed tonnes and flights",[(k,case["totals"][k],sum(r[k] for r in annual))
            for k in ("project_launches","mercury_earth_landed_t","mercury_regional_received_t","moon_earth_landed_t")],
            "Accumulate Earth and regional receipts separately.")
    params="spacex_baseline/ambitious/params.yaml"
    a.context("spacex_baseline",AMB,params)
    products=a.read(params)["products"]
    rates=[products[k+"_rail_W"] for k in ("earth","lunar","mercury")]
    for name,case in a.read(AMB)["cases"].items():
        annual=case["annual"]
        powers=[sum(n*rate for n,rate in zip(row["live"],rates,strict=True))*products["duty"] for row in annual]
        a.pairs(name+" AMB live rail service",[(r["year"],r["rail_W"],w) for r,w in zip(annual,powers)]
                +[("peak",case["peak_rail_W"],max(powers))],"Reconstruct calendar-average customer watts from all live cohorts.")
        crossings={key:next((r["year"] for r,w in zip(annual,powers) if w>=threshold),None)
                   for key,threshold in (("GW",1e9),("TW",1e12),("PW",1e15))}
        years=[r["year"] for r in annual]
        ok=years==list(range(years[0],years[-1]+1)) and all(r["used"]<=r["slots"]<=r["fleet"] for r in annual)
        a.check(name+" AMB launch allocation and first crossings",ok and all(case["milestones"][k]==v for k,v in crossings.items()),
                "Each year fits the global launch budget. Unreached thresholds have null dates.",crossings)


def terminals(a):
    a.context("massdriver",MD,MANIFEST,MD2)
    md=a.read(MD)
    with (a.root/MANIFEST).open() as f:
        visits=list(csv.DictReader(f))
    pairs=[]
    for r in visits:
        total=sum(float(r[k]) for k in ("product_kg","empty_rack_kg","indivisible_stage_kg","drum_tare_total_kg","magnesium_kg"))
        pairs.append((r["age_yr"],float(r["gross_kg"]),total))
    annual=Q_(sum(float(r["gross_kg"]) for r in visits)*md["mercury"]["consignments_per_age"],"kg").m_as("tonne")
    pairs.append(("annual tender",md["mercury"]["integer_steady_t_yr"],annual))
    moon=md["moon"]
    pairs.append(("depot net kg",moon["net_stock_kg"],moon["stock_trays"]*moon["tray_net_kg"]))
    a.pairs("MD whole visits and depot net stock",pairs,"Cross-foot actual procurement masses and net tray capacity.")
    system=a.read(MD2)
    lunar=system["lunar"]
    capital=system["mercury"]["dated_capital"]
    pairs=[("lunar grid MWh",lunar["grid_MWh"],sum(lunar[k] for k in ("conversion_MWh","ancillary_MWh","payload_kinetic_MWh"))),
           ("work kW",lunar["work_kW"],(Q_(lunar["grid_MWh"],"MWh")/Q_(lunar["work_h"],"h")).m_as("kW")),
           ("capital reconciliation",capital["original_reserve_t"],sum(capital[k] for k in ("fixture_t","apron_t","unresolved_t")))]
    for config in system["mercury"]["first_site_designs"]:
        pairs.append((config["groups_per_branch"],config["utility_t"],sum(row["kg"] for row in config["rows"])/1000))
    a.pairs("MD2 terminal energy and capital",pairs,"Reconstruct work-hour draw, all procurement variants and unassigned capital.")
    if any(md["qualified_annual_receipts_t"].values()):
        a.row("FAIL","Civil freight delivery qualification","Published positive receipts need evidence of end-to-end delivery.")
    else:
        a.row("KNOWN_LIMIT","Civil freight delivery qualification","No commissioned delivery at either body. The civil estimate carries unassigned capital.")


def sources(a):
    missing=[]
    paths=["../review1127/"+name+".md" for name in SOURCE_REPORTS]
    a.context("cross-subsystem",*paths)
    for path in paths:
        _,_,refs=(a.root/path).read_text().partition("## SOURCES")
        if not re.search(r'https://[\w.-]+/\S+',refs):
            missing.append(path)
    a.check("Review primary-source references",not missing,"Each scoped report must include an external reference in its sources section. This checks attribution presence.",{"missing":missing})
