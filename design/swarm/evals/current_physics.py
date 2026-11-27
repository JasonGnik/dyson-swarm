"""Typed checks for R2 ledgers that are published independently of their top-level interfaces."""
import math
import numpy as np
from ledger import SIG, YEAR
from industry import gibbs,JANAF

def dictionaries(value,path=""):
    if isinstance(value,dict):
        yield path,value
        for key,item in value.items():
            if isinstance(item,(dict,list)):yield from dictionaries(item,path+"/"+key)
    elif isinstance(value,list):
        for i,item in enumerate(value):
            if isinstance(item,(dict,list)):yield from dictionaries(item,path+"/"+str(i))

def architecture(a):
    path="architecture/out/thermal.json"
    if not (a.root/path).exists():return
    host="architecture/out/service_host.json"
    a.context("architecture",path,host,"architecture/calcs/r2_thermal.py")
    d=a.read(path);h=a.read(host)
    g=d["generator"]
    temp=[];dc=[];excess=[];at_radius=[]
    er=g["eps_front"]+g["eps_back"]
    area=g["area"]
    rackarea=h["radiator_planform_m2"]
    view=min(.3,.035*rackarea/area)
    radiator=h["rated_surface_K"]
    for i,x in enumerate(d["phase_samples"]):
        available=x["generator_bus_generation_W"]
        dc.append((i,available,sum(x[k] for k in ("load_W","network_W","source_hotel_W","converter_heat_W","feeder_heat_W"))))
        heat=(g["alpha"]*x["solar_incident_W"]+x["wing_absorbed_IR_W"])/area+er*view*SIG*radiator**4
        open_T=(heat/(SIG*er*(1-.025)))**.25
        loaded=((heat-available/area)/(SIG*er*(1-.025)))**.25
        rack_load=available-x["source_hotel_W"]-x["feeder_heat_W"]
        rack_T=((max(0,rack_load)+x["absorbed_external_rack_W"])/(2*rackarea*h["radiator_emissivity"]*.975*SIG))**.25
        junction=radiator+x["load_W"]/(4*h["drawers"])*h["assumed_card_to_sheet_K_W"]
        # For accepted states with positive export, the thermal and electrical records share the same load.
        if x["load_W"]>0:
            temp.extend([(f"{i} open K",x["open_K"],open_T),(f"{i} loaded K",x["wing_loaded_K"],loaded),
                         (f"{i} junction K",x["junction_K"],junction)])
            excess.append(max(rack_T-radiator,loaded-g["max_front"],open_T-g["max_open"],junction-h["active_card_limit_K"]))
            if math.isclose(x["r_AU"],a.read("collector/out/element.json")["orbit_radius_AU"]):
                at_radius.append([loaded,rack_T,junction])
    a.pairs("Wired generator and user DC conservation",dc,"Sum all consumption and losses in each normal-mode phase sample.")
    a.pairs("Wired thermal equilibria",temp,"Projected absorption, cap IR and reciprocal rack exchange give PV temperature. Electrical load and card resistance give junction temperature.")
    if excess:
        a.check("Emitting area and active material limits",max(excess)<.1,
                "Invert net two-face rack radiation for necessary surface temperature and test active samples against material limits. Setpoint regulation can keep the radiator warmer.",
                dict(active_samples=len(excess),largest_excess_K=max(excess),baseline_samples=len(at_radius),
                     max_baseline_PV_radiator_minimum_junction_K=np.max(at_radius,axis=0).tolist() if at_radius else []))

def industrial(a,owner):
    """Discover matching detailed records by fields. Historical R1 comparisons have separate scope."""
    import re
    from collections import defaultdict
    found=defaultdict(list)
    for f in sorted((a.root/owner/"out").glob("*.json")):
        if re.search(r'(?:r1|first_pass)',f.name):continue
        filename=str(f.relative_to(a.root))
        d=a.read(filename)
        if not isinstance(d,dict):continue
        for path,r in dictionaries(d):
            if re.search(r"/(?:r1|legacy|round1)[^/]*",path,re.I):continue
            prefix=filename+path
            def group(name,x,y):found[(name,filename)].append((prefix,x,y))
            if {"received","issued","expired","remaining"}<=r.keys():
                group("Purchased parts stock closure",r["received"],r["issued"]+r["expired"]+r["remaining"])
            if {"each_kg","children","count"}<=r.keys():
                group("Machine-level daughter BOM",r["each_kg"],sum(c["kg_per_machine"] for c in r["children"]))
            if {"total_feed_kg","annual","first_granddaughter_acceptance","stock_balance_by_SKU"}<=r.keys():
                group("Annual industrial flow and genealogy",r["total_feed_kg"],sum(x["ore_kg"] for x in r["annual"]))
                group("Annual industrial flow and genealogy",r["total_process_MWh"],sum(x["process_MJ"] for x in r["annual"])/3600)
                dates=[e["year"] for e in r["genealogy"] if e["generation"]>=2 and e["event"].startswith("accepted")]
                group("Annual industrial flow and genealogy",r["first_granddaughter_acceptance"] or 0,min(dates,default=0))
            if {"electrolyte_reduced_metals_kg","process_electric_MJ"}<=r.keys():
                floor=gibbs(r["electrolyte_reduced_metals_kg"])
                if floor>0:
                    a.context(owner,filename,*JANAF)
                    a.check("Recipe electrochemical work "+path,r["process_electric_MJ"]>=floor,
                            "1900 K standard-state oxide benchmark; total booked process energy must cover at least the matched Al, Si, Ti and Fe reduction screen.",
                            dict(energy_MJ=r["process_electric_MJ"],matched_reference_MJ=floor))
            if {"face_endpoints_K","absorbed_W_m2","net_W_m2","capacity_kW"}<=r.keys():
                params=a.read("moon/params.yaml")
                config=next(x["thermal"] for _,x in dictionaries(params) if "thermal" in x and "dusty_emissivity" in x["thermal"])
                lo,hi=r["face_endpoints_K"]
                # Two-panel Gauss quadrature integrates the quartic exactly with three nodes.
                nodes,weights=np.polynomial.legendre.leggauss(3)
                t=(hi+lo)/2+nodes*(hi-lo)/2
                q=config["dusty_emissivity"]*config["sky_view"]*SIG*(np.dot(weights,t**4)/2-config["sink_stress_K"]**4)
                group("Lunar radiator flux",r["net_W_m2"],q-r["absorbed_W_m2"])
            if {"shell_OD_m","bore_m","wall_kg"}<=r.keys():
                group("Lunar oxygen buffer shell mass",r["wall_kg"],math.pi/6*(r["shell_OD_m"]**3-r["bore_m"]**3)*2700)
            if {"oxygen_evolved_kg_h","oxygen_captured_kg_h","rectifier_kW_at_15_S_m"}<=r.keys():
                # Published gas output apportions mixed products. Compare to a conservative pure-oxide envelope.
                refs=[570.178/.031998,1066.426/.047997,153.831/.015999,603.489/.031998]
                reference=max(refs)/3600
                actual=r["rectifier_kW_at_15_S_m"]/r["oxygen_evolved_kg_h"]
                a.context(owner,filename,*JANAF)
                a.row("PASS" if actual>=reference else "WARN","Lunar cell electricity per evolved oxygen",
                      "Compare with the highest pure-oxide 1900 K reference per kg of released O₂, before process heat, mixing and downstream gas losses.",
                      dict(rectifier_kWh_kg_O2=actual,highest_reference_kWh_kg_O2=reference))
    if owner=="moon":
        src="moon/out/balances.json"
        d=a.read(src)
        mp=d["annual_products"]
        pilot=a.read("moon/out/moon.json")
        a.context(owner,src,"moon/out/moon.json")
        a.pairs("Lunar buyer and plant throughput",[(k,v["conditional_received_kg"],v["unit_kg"]*v["accepted_units_if_tests_pass"]) for k,v in mp["local_buyer"].items()],
                "Extend buyer-accepted article counts by their per-piece masses.")
        a.row("KNOWN_LIMIT","Lunar plant mass per throughput","Normalize the complete seed by modeled annual feed and conditional local sales. Qualified orbital exports are zero.",dict(seed_kg=pilot["seed_mass_kg"],feed_kg_yr=mp["raw_feed_kg_yr"],conditional_local_kg_yr=mp["conditional_displaced_landed_kg_yr"],seed_kg_per_annual_feed_kg=pilot["seed_mass_kg"]/mp["raw_feed_kg_yr"]))
    else:
        src="mercury/out/mercury.json"
        if a.read(src).get("revision")=="r3":
            src="mercury/out/mercury_r2.json"
        d=a.read(src);a.context(owner,src,"mercury/out/replication.json")
        cy=d.get("conditional_dated_growth",{})
        if cy.get("first_granddaughter_acceptance") and cy.get("first_seed_commission"):
            t=cy["first_granddaughter_acceptance"]-cy["first_seed_commission"]
            rate=math.expm1(math.log(3)/t)
            reported=cy["net_factory_growth_pct_yr_to_granddaughter"]
            a.check("Conditional factory doubling",abs(rate*100-reported)<.01,
                    "From one seed to three accepted generations, constant-rate equivalent growth from the first seed to first granddaughter. Event dates are rounded to thousandths of a year.",
                    dict(elapsed_yr=t,reconstructed_percent_yr=100*rate,published_percent_yr=reported,equivalent_doubling_yr=math.log(2)/math.log1p(rate)))
        rec=d["generator_recipe"];inputs=d["physical_inputs"]["collector"]
        a.row("KNOWN_LIMIT","Precision imports and plant throughput","Ratio of 100 tonne plant seed to possible normal-site annual feed at the cell current limit. Off-world flight parts and fluid fill still require their modeled imports.",dict(purchased_kg_per_generator=rec["purchased_kg"],generator_kg=inputs["mass_kg"],seed_kg_per_annual_feed_kg=d["seed_mass_kg"]/(d["site"]["normal"]["productive_h_yr"]*rec["current_limited_feed_kg_h"])))
        port=d.get("owned_freight_terminal",{})
        if port:
            a.pairs("Mercury terminal energy floor",[("reference MJ/kg",port["reference_escape_ideal_MJ_kg"],.5*4250**2/1e6),
                         ("120t/year W",port["reference_120t_per_year_ideal_average_W"],120000*.5*4250**2/YEAR)],
                    "Surface mass-flow kinetic energy only, before handling and electrical loss.")
            a.row("KNOWN_LIMIT","Accelerator length, pulse and cadence","No commissioned accelerator or published acceleration profile, electrical pulse waveform, coil impedance or rated packet. Track length v²/(2a), pulses and throughput cannot be qualified.",dict(installed_kg=port["accelerator_installed_kg"],accepted_flights=port["accelerator_accepted_flights"],qualified_throughput_kg_yr=port["accelerator_commissioned_kg_yr"]))
    for (name,filename),pairs in found.items():
        a.context(owner,filename)
        a.pairs(name,pairs,"Independent component extensions, physical balances or discrete event accounting.")
