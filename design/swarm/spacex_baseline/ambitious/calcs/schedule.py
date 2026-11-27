"""Annual capacity-constrained dispatch and commissioning model for AMB."""
from collections import defaultdict
from math import ceil, exp, floor, log
from pathlib import Path
import json
import yaml
from transport import electric, route

ROOT = Path(__file__).resolve().parents[1]
P = yaml.safe_load((ROOT/"params.yaml").read_text())
MILESTONES = ("moon_pilot", "lunar_plant", "earth_fleet", "space_built_fleet", "GW", "TW", "PW",
              "mercury_seed", "mercury_district", "mercury_port", "mercury_pair",
              "capture_1e-6", "capture_1e-3", "capture_0.1", "engine_cap_start")


def interpolate(knots, year):
    first = min(knots)
    if year <= first:
        return knots[first]
    for end in sorted(knots)[1:]:
        if year <= end:
            return knots[first]*exp(log(knots[end]/knots[first])*(year-first)/(end-first))
        first = end
    return knots[first]


def run(case, changes=None):
    v = dict(cadence=1, payload=1, refills=1, cost=1, chips=1, doubling=1, closure=1,
             power=1, driver=1, precision=1, transit=0, bulk=P["bulk"]["booking_share"], earth_bulk=P["earth_bulk"]["booking_share"])
    v.update(changes or {})
    c, i, prod, bulk = P["cases"][case], P["industry"], P["products"], P["bulk"]
    power = c["power_factor"]*v["power"]
    local = min(0.95,c["core_local"]*v["closure"])
    ebulk = P["earth_bulk"]
    earth_sep = electric(P,ebulk["sep_kms"],ebulk["burn_years"])
    ages = [prod["earth_life"],prod["moon_life"],prod["mercury_life"]]
    incoming, live_delta = defaultdict(float), defaultdict(lambda:[0,0,0])
    lunar_stock = merc_stock = cumulative_receipts = 0.
    campuses = seed = core = port = 0.
    pilot = False
    yards = ready_yards = 0
    orbital_build_stock = 0.0
    aux = 0.
    seed_started = None
    commissioned = defaultdict(float)
    gates = {key:None for key in MILESTONES}
    rows = []
    routes = {}
    prev_live = [0,0,0]
    earth_start, moon_start, mercury_start = c["access"]
    bulk_sep = electric(P,bulk["sep_kms"],bulk["burn_years"])
    for year in range(P["start"],P["end"]+1):
        payload = (100 if year<c["v4"] else c["mature_payload_t"])*v["payload"]
        if payload not in routes:
            r = route(P,payload,v["refills"])
            r["earth_bulk_sep"] = earth_sep
            r["bulk_sep"] = bulk_sep
            r["bulk_net_t"] = payload/(bulk_sep["wet_multiple"]*r["land_MULT"]*P["cargo"]["surface_pack"])
            routes[payload] = r
        r = routes[payload]
        fleet = floor(interpolate(c["fleet"],year)*v["cadence"])
        price = payload*1000*c["usd_kg"]*v["cost"]
        slots = min(floor(fleet*c["project_share"]),floor(c["budget_Busd_yr"]*1e9/price))
        # Cargo launches can share a calendar, never a flight. Unused slots return to the product line.
        m_slots = floor(slots*c["moon_share"])
        l_sorts = min(m_slots//r["moon_flights"],c["ship_builds_yr"]) if year>=moon_start else 0
        prev_camp = campuses
        # Import entire campuses as pre-tested skids, including their power train; spare line separate.
        # Avoid permanently shipping surplus inventory after either service or policy ceiling binds.
        sustainable = min(c["moon_factory_limit"],floor(max(0,l_sorts*r["moon_payload_t"]-2)/i["campus_upkeep_t"]))
        demand = max(0,i["moon_initial_t"]*(not pilot)+i["moon_rail_yard_t"]*max(0,ceil(sustainable/10)-yards)
                     + max(0,sustainable-campuses)*i["campus_t"] + campuses*i["campus_upkeep_t"]+2-lunar_stock)
        lunar_sorties = min(l_sorts,ceil(demand/r["moon_payload_t"]))
        moon_received = lunar_sorties*r["moon_payload_t"]
        lunar_stock += moon_received
        if not pilot and lunar_stock>=i["moon_initial_t"]:
            lunar_stock -= i["moon_initial_t"]
            pilot = True
        upkeep = min(lunar_stock, (2+prev_camp*i["campus_upkeep_t"]) if pilot else 0)
        lunar_stock -= upkeep
        moon_online = min(prev_camp,max(0,(upkeep-2)/i["campus_upkeep_t"]))
        yard_gap = max(0,ceil(prev_camp/10)-yards)
        new_yards = min(yard_gap,floor(lunar_stock/i["moon_rail_yard_t"]))
        yards += new_yards
        lunar_stock -= new_yards*i["moon_rail_yard_t"]
        install_budget = 0 if new_yards<yard_gap else lunar_stock
        add = min(int(install_budget/i["campus_t"]), max(0,sustainable-campuses),
                  max(1,floor(2**min(16,max(0,year-moon_start)/c["lunar_commission_double"]))))
        campuses += add
        lunar_stock -= add*i["campus_t"]

        merc_slots = floor(slots*c["mercury_share"]) if year>=mercury_start else 0
        # Bounded orders including in-flight stock, allowing for seed and next build years.
        expected = 0
        if merc_slots:
            long_lead = max(P["cargo"]["burn_years"]+1,c["inward_years"]+v["transit"])+bulk["extra_years"]
            pipeline = sum(incoming[t] for t in range(year,year+long_lead+1))
            expected = merc_slots*(v["bulk"]*r["bulk_net_t"]+(1-v["bulk"])*r["mercury_net_t"]/r["mercury_flights"])
            remaining_seed = max(0,c["seed_t"]+i["mercury_seed_aux_t"]-seed-aux)
            order_room = max(0,remaining_seed+(long_lead+i["inbound_buffer_years"])*expected-merc_stock-pipeline)
            # Keep an even regular service for critical SKUs; inventories above target have a matching return of slots.
            merc_slots = min(merc_slots,ceil(merc_slots*order_room/expected))
        bulk_slots = floor(merc_slots*v["bulk"]) if year>=mercury_start+bulk["readiness_lag"] else 0
        express = (merc_slots-bulk_slots)//r["mercury_flights"]
        express_t = express*r["mercury_net_t"]
        bulk_t = bulk_slots*r["bulk_net_t"]
        lead = max(P["cargo"]["burn_years"]+1,c["inward_years"]+v["transit"])
        incoming[year+lead] += express_t
        incoming[year+lead+bulk["extra_years"]] += bulk_t
        receipts = incoming[year]
        cumulative_receipts += receipts
        opening_stock = merc_stock
        merc_stock += receipts
        earth_pool = slots-lunar_sorties*r["moon_flights"]-express*r["mercury_flights"]-bulk_slots

        # Send the receiving station directly to escape on separate flights. Include consumable-equivalent
        # station upkeep and a replacement reserve before commissioning additional receiver sets.
        prior_ready = ready_yards
        dest_capacity = payload/r["earth_kick_MULT"]
        orbital_need = max(0,(yards-ready_yards)*i["moon_orbital_shop_t"]+ready_yards*i["moon_orbital_shop_t"]/20-orbital_build_stock)
        orbital_flights = min(earth_pool,ceil(orbital_need/dest_capacity))
        earth_pool -= orbital_flights
        orbital_build_stock += orbital_flights*dest_capacity
        op_due = ready_yards*i["moon_orbital_shop_t"]/20
        station_op = min(op_due,orbital_build_stock)
        orbital_build_stock -= station_op
        new_stations = min(yards-ready_yards,floor(orbital_build_stock/i["moon_orbital_shop_t"]))
        orbital_build_stock -= new_stations*i["moon_orbital_shop_t"]
        ready_yards += new_stations
        operating_yards = prior_ready*(station_op/op_due if op_due else 1)
        # Wafer equivalents account for different die footprints. Memory, packaging and radiation yields
        # are included in the assumed usable quota. Commit all Mercury replacement orders at founding.
        fraction_fab = min(1,2**max(-40,(year-c["fab_full"])/2))
        wafers = prod["max_wafer_yr"]*c["fab_share"]*v["chips"]*fraction_fab
        chip_watts = prod["max_fab_W_yr"]*c["fab_share"]*v["chips"]*fraction_fab
        initial_wafers = wafers
        initial_chips_W = chip_watts
        cost_waf_e = prod["earth_rail_W"]/prod["large_pkg_W"]*prod["large_spare_factor"]/prod["large_good_per_wafer"]
        cost_waf_l = cost_waf_e*prod["lunar_rail_W"]/prod["earth_rail_W"]
        per_merc_waf = prod["pkg_small_per_attempt"]/prod["small_good_per_wafer"]
        # One terminal and matched precision kit per outward attempt. BLK1 acceptance included exactly once.
        old_core,old_port = core,port
        take_aux = min(merc_stock,i["mercury_seed_aux_t"]-aux)
        aux += take_aux
        merc_stock -= take_aux
        # Independent 1 kt industrial trains can operate while later trains are in transit.
        maintenance_due = old_core*(i["overhaul"]*(1-local)+i["wear_t_t"]) + old_port*((1-i["port_local"])*(i["overhaul"]+1/i["renewal_years"]))
        pre_seed = seed
        uncommitted = max(0,merc_stock-maintenance_due)
        next_delivery = uncommitted*(1 if old_core==0 else 0.65)
        take_seed = min(next_delivery,c["seed_t"]-seed)
        seed += take_seed
        merc_stock -= take_seed
        train = 1000  # ten 100 t production/support cells, including utilities
        built_trains = floor((seed+1e-7)/train)-floor((pre_seed+1e-7)/train)
        commissioned[year+P["seed_accept_years"][case]] += built_trains*train
        if seed>=c["seed_t"]-1e-7 and seed_started is None:
            seed_started = year
        core += commissioned[year]
        maint = min(merc_stock,maintenance_due)
        merc_stock -= maint
        oper = 1 if maintenance_due==0 else maint/maintenance_due
        avail_core = old_core*oper
        energy_TJ = avail_core*(i["power_MJ_t"]/1e6)*power
        overhaul_TJ = avail_core*i["overhaul"]*i["gross_work_MJ_kg"]/1000
        # Renew the site over its assumed 20 y life, including locally made mass.
        overhaul_TJ += old_port*oper*(i["overhaul"]+1/i["renewal_years"])*i["gross_work_MJ_kg"]/1000
        energy_left = max(0,energy_TJ-overhaul_TJ)
        active_ports = min(floor((old_port+1e-7)/i["port_t"]), floor((old_core+1e-7)/i["mercury_core_t"]))
        # Product first at one half of spare supply, remainder for the next district.
        initial_kg_attempt = i["initial_kg"]*v["precision"]*i["acceptance"]
        spares_kg_attempt = (i["service_kg"]-i["initial_kg"])*v["precision"]*i["acceptance"]
        kg_attempt = initial_kg_attempt+spares_kg_attempt+i["additional_stage_import_kg_attempt"]
        port_attempt_t = i["port_lifetime_kg_attempt"]/1000
        room = dict(precision=merc_stock*0.5*1000/kg_attempt, terminal=active_ports*i["port_t_yr"]*oper*min(1,v["driver"])/port_attempt_t,
                    power=energy_left/(i["product_TJ"]*i["acceptance"]), chip=wafers/per_merc_waf,
                    fab_watts=chip_watts/(prod["mercury_rail_W"]*3))
        tries = floor(min(room.values()))
        received_pairs = floor(tries*i["acceptance"])
        wafers -= tries*per_merc_waf
        chip_watts -= tries*prod["mercury_rail_W"]*3
        part_t = tries*kg_attempt/1000
        merc_stock -= part_t
        product_TJ = tries*i["product_TJ"]*i["acceptance"]
        energy_left -= product_TJ
        # A 100 kt site is commissioned before each separately funded outward port.
        complete = floor((old_core+1e-7)/i["mercury_core_t"])
        port_gap = max(0,complete*i["port_t"]-port)
        work = min(avail_core*(2**(1/(c["core_double"]*v["doubling"]))-1),
                   energy_left*1000/i["gross_work_MJ_kg"],
                   max(0,avail_core*(0.2476-i["overhaul"]))) # BLK1 refining ceiling 377.859/15.261 per 100t
        port_add = min(port_gap,work,merc_stock/(1-i["port_local"]))
        merc_stock -= port_add*(1-i["port_local"])
        port += port_add
        work -= port_add
        # Recurring imports alone must cover industrial upkeep plus at least 30% product headroom.
        # Size whole viable districts from the present annual receiving service (rounding down).
        recurring_per_site = i["mercury_core_t"]*(i["overhaul"]*(1-local)+i["wear_t_t"])+i["port_t"]*(1-i["port_local"])*(i["overhaul"]+1/i["renewal_years"])
        viable_sites = floor(expected*0.70/recurring_per_site)
        # A sub-district may still grow as a research works with enough freight for its own upkeep.
        viable_core = max(c["seed_t"],min(i["mercury_core_t"]-100,expected*0.70/(i["overhaul"]*(1-local)+i["wear_t_t"])),viable_sites*i["mercury_core_t"])
        core_add = min(work,merc_stock/(1-local),max(0,min(viable_core,(complete+1)*i["mercury_core_t"])-core))
        core += core_add
        merc_stock -= core_add*(1-local)
        # Lunar-made wing, frame and radiator meet imported active kit at cislunar escape.
        # 625 m2 per unit; 50t/campus tender at 90% receipt; port resource also bounds the product.
        local_t = prod["lunar_laminate_t"]+prod["lunar_metal_t"]
        working_campuses = min(moon_online,10*operating_yards)
        moon_room = dict(area=working_campuses*4032/625*i["moon_receipt"], metal=working_campuses*13.666/prod["lunar_metal_t"]*i["moon_receipt"],
                         driver=min(i["driver_ceiling_t"],working_campuses*50*v["driver"])*i["moon_receipt"]/local_t,
                         kit=earth_pool*payload*0.25/r["lunar_kit_LEO_t"],
                         wafers=wafers/cost_waf_l, fab_watts=chip_watts/prod["lunar_rail_W"])
        moon_pairs = floor(min(moon_room.values()) + 1e-8) if yards and year>=moon_start+4 else 0
        # Fully funded flight units. Packing losses modeled directly for the bulk Earth product.
        kit_flights = ceil(moon_pairs*r["lunar_kit_LEO_t"]/payload)
        earth_pool -= kit_flights
        wafers -= moon_pairs*cost_waf_l
        chip_watts -= moon_pairs*prod["lunar_rail_W"]
        per_flight = floor(payload/(r["earth_kick_MULT"]*c["earth_pack_t"]))
        fast_slots = earth_pool
        slow_slots = 0
        if year >= earth_start+ebulk["ready_lag"]:
            slow_slots = floor(earth_pool*v["earth_bulk"])
            fast_slots -= slow_slots
        per_slow = floor(payload/(earth_sep["wet_multiple"]*c["earth_pack_t"]))
        # Separate dated qualification gate and progression from a fraction of a Redmond-rate line.
        line = min(c["line_cap_yr"],floor(365*2**min(30,(year-earth_start)/c["earth_line_double"])))
        earth_room = dict(launch=fast_slots*per_flight+slow_slots*per_slow, line=line, wafers=wafers/cost_waf_e, fab_watts=chip_watts/prod["earth_rail_W"])
        earth_pairs = max(0,floor(min(earth_room.values()))) if year>=earth_start else 0
        fast_count = min(earth_pairs,fast_slots*per_flight)
        slow_count = earth_pairs-fast_count
        earth_flights = ceil(fast_count/per_flight)+ceil(slow_count/per_slow)
        live_delta[year+ebulk["transit"]][0] += slow_count
        live_delta[year+ebulk["transit"]+ages[0]][0] -= slow_count
        wafers -= earth_pairs*cost_waf_e
        chip_watts -= earth_pairs*prod["earth_rail_W"]
        used = slots-earth_pool+earth_flights
        counts = (earth_pairs,moon_pairs,received_pairs)
        for idx,(count,lag) in enumerate(zip((fast_count,moon_pairs,received_pairs),[1,3,max(4,4+v["transit"])])):
            live_delta[year+lag][idx] += count
            live_delta[year+lag+ages[idx]][idx] -= count
        live = [a+b for a,b in zip(prev_live,live_delta[year])]
        watts = prod["duty"]*sum(n*prod[k+"_rail_W"] for n,k in zip(live,["earth","lunar","mercury"]))
        light = sum(n*prod[k+"_capture_W"] for n,k in zip(live,["earth","lunar","mercury"]))/P["sun_W"]
        flags = [pilot,campuses>=10,live[0]>=10,live[1]>=10,watts>=1e9,watts>=1e12,watts>=1e15,
                 seed_started is not None,core+1e-7>=i["mercury_core_t"],port+1e-7>=i["port_t"],live[2]>=1,
                 light>=1e-6,light>=1e-3,light>=0.1,False]
        for key,flag in zip(MILESTONES,flags):
            if flag and gates[key] is None:
                gates[key] = year
        upkeep_heat_TJ = (overhaul_TJ+product_TJ+(port_add+core_add)*i["gross_work_MJ_kg"]/1000)
        row = dict(year=year, fleet=fleet,slots=slots,used=used,usd=used*price,payload_t=payload,
                   moon_sorties=lunar_sorties,moon_flights=lunar_sorties*r["moon_flights"],moon_received_t=moon_received,
                   moon_stock_t=lunar_stock,moon_upkeep_t=upkeep,moon_campuses=campuses,moon_add=add,moon_yards=yards,moon_orbital_stations=ready_yards,station_flights=orbital_flights,
                   moon_active=moon_online,mercury_express=express,mercury_express_flights=express*r["mercury_flights"],
                   mercury_bulk_flights=bulk_slots,express_dispatch_t=express_t,bulk_dispatch_t=bulk_t,receipts_t=receipts,
                   total_received_t=cumulative_receipts,mercury_stock_t=merc_stock,aux_t=aux,seed_t=seed,core_t=core,port_t=port,
                   mercury_maint_t=maint,mercury_maint_due_t=maintenance_due,mercury_product_import_t=part_t,
                   founding_kit_t=tries*initial_kg_attempt/1000,spares_kit_t=tries*spares_kg_attempt/1000,
                   whole_stage_increment_t=tries*i["additional_stage_import_kg_attempt"]/1000,
                   prefab_commissioned_t=commissioned[year],core_add_t=core_add,port_add_t=port_add,local_core_fraction=local,local_port_fraction=i["port_local"],
                   surface_TJ=upkeep_heat_TJ,surface_available_TJ=energy_TJ,attempts=tries,terminal_t=tries*port_attempt_t,
                   active_ports=active_ports,port_capacity_t=active_ports*i["port_t_yr"]*oper*min(1,v["driver"]),
                   kit_flights=kit_flights,earth_fast=fast_count,earth_slow=slow_count,earth_flights=earth_flights,dispatch=list(counts),live=live,
                   wafer_budget=initial_wafers,wafer_used=initial_wafers-wafers,chip_W_budget=initial_chips_W,chip_W_used=initial_chips_W-chip_watts,
                   rail_W=watts,solar_fraction=light,earth_limit=min(earth_room,key=earth_room.get),
                   lunar_limit=min(moon_room,key=moon_room.get),mercury_limit=min(room,key=room.get))
        assert used<=slots<=fleet and min(live)>=0 and min(merc_stock,lunar_stock,wafers)>=-1e-5
        assert row["usd"]<=c["budget_Busd_yr"]*1e9+1
        assert upkeep_heat_TJ<=energy_TJ+1e-5
        assert abs(opening_stock+receipts-merc_stock-take_aux-take_seed-maint-part_t-core_add*(1-local)-port_add*(1-i["port_local"]))<1e-6
        rows.append(row)
        prev_live = live
    return dict(milestones=gates,peak_rail_W=max(x["rail_W"] for x in rows),
                peak_capture=max(x["solar_fraction"] for x in rows),routes=routes,annual=rows)


if __name__=="__main__":
    cases = {name:run(name) for name in P["cases"]}
    output = dict(schema_version=1,as_of="2026-11-27", horizon=P["end"], measured_operating_W=0,
                  status="Conditional scenario results. Null = no funded/qualified crossing in model.",
                  fleet_order=["Earth","Moon","Mercury"],cases=cases)
    out = ROOT/"out/schedules_ambitious.json"
    out.write_text(json.dumps(output,separators=(",",":"),allow_nan=False)+"\n")
    for name,x in cases.items():
        print(name,x["milestones"],x["peak_rail_W"],x["peak_capture"])
