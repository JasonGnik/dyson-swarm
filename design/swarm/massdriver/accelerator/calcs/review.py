"""Recompute service requirements from project inputs. All quantities SI except as labeled."""
import csv
import hashlib
import json
import math
from pathlib import Path

import pint
import yaml
from scipy.constants import Stefan_Boltzmann

ROOT = Path(__file__).resolve().parents[1]
SWARM = ROOT.parents[1]
OUT = ROOT / 'out'
u = pint.UnitRegistry()
q = u.Quantity
p = yaml.safe_load((ROOT / 'params.yaml').read_text())
files = {}

def load(rel):
    path = SWARM / rel
    files[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
    return json.loads(path.read_text()) if path.suffix == '.json' else yaml.safe_load(path.read_text())

def csvout(name, rows):
    with (OUT / name).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def moon():
    project = load('moon/params.yaml')['mature']
    phase = load('moon/out/industrial.json')['phases']['phase_3']['reference_design']
    d = p['moon_depot']
    offer = phase['campuses'] * project['freight_offer_kg_year']
    received = offer * project['freight_receipt_fraction']
    h = phase['process_hours_per_campus_yr']
    kgph = received / h
    net = d['example_paver_kg'] * d['pieces_per_tray']
    gross = net + d['handling_tray_budget_kg']
    per_rack = math.floor(d['rack_limit_kg'] / gross)
    stock = per_rack * net * d['loaded_racks']
    stock_rows = []
    for nr in (40, 39):
        capacity = per_rack * net * nr
        for start in (0, d['working_start_fraction']):
            arrivals = kgph * d['blocked_hours']
            reserve = capacity * (1 - start)
            held = max(0, arrivals - reserve)
            stock_rows.append(dict(available_racks=nr, initial_fill=start, usable_net_kg=capacity,
                                   hours_to_full=reserve/kgph, received_during_outage_kg=arrivals-held,
                                   held_upstream_kg=held))
            assert math.isclose(min(arrivals, reserve)+held, arrivals)
    csvout('moon_outages.csv', stock_rows)
    compare = load('massdriver/params.yaml')['moon']
    def grid(v):
        specific = (.5*q(v,'km/s')**2*(1+compare['additional_moving_mass_fraction'])
                    /compare['grid_to_moving_kinetic'])
        return (q(offer,'kg')*specific).m_as('MWh')
    assert math.isclose(grid(2.5), phase['freight']['departure_kWh_yr']/1000)
    return dict(offered_kg_yr=offer, expected_received_kg_yr=received, receipt_kg_per_work_h=kgph,
                packaged_handlings_yr=received/net, reference_grid_MWh_yr=grid(2.5),
                escape_only_comparison_MWh_yr=grid(2.38), tray_net_kg=net, tray_gross_limit_kg=gross,
                stock_trays=per_rack*d['loaded_racks'], net_stock_kg=stock,
                additional_tray_allowance_kg=(per_rack*d['loaded_racks']+d['empty_trays_in_transfer'])*d['handling_tray_budget_kg'],
                depot_existing_kg=phase['freight']['post_rendezvous_depot_hardware_kg'])

def transfer():
    c = p['source_constants']
    gm = q(float(c['solar_GM_m3_s2']),'m**3/s**2')
    r1 = q(c['mercury_a_au']*c['au_m'],'m')
    r2 = q(p['parking']['destination_au']*c['au_m'],'m')
    a = (r1+r2)/2
    def arc_v(r):
        return (gm*(2/r-1/a))**0.5
    departure = (arc_v(r1)-(gm/r1)**0.5).m_as('km/s')
    arrival = ((gm/r2)**0.5-arc_v(r2)).m_as('km/s')
    R = q(c['mercury_radius_km'],'km')
    mu = q(c['mercury_GM_km3_s2'],'km**3/s**2')
    parking = (mu/R - mu/(2*(R+q(p['parking']['altitude_km'],'km')))).m_as('MJ/kg')
    return dict(transfer_departure_excess_km_s=departure, arrival_match_km_s=arrival,
                comparator_days=(math.pi*(a**3/gm)**0.5).m_as('day'),
                parking_cargo_energy_MJ_kg=parking)

def manifest(ref):
    d = p['cargo']
    old = ref['customer_energy']['regional']
    base = old['manifest_by_service_age'][0]
    stage = sum(item[1] for item in old['stages'])
    tare = (base['stage_dry_kg']-stage)/d['drum_count_reference']
    hardware = base['packaging_kg']/d['rack_count_first']
    net_cap = min(d['working_limit_fraction']*d['static_interface_kg']-tare,
                  math.pi*d['drum_clear_radius_m']**2*d['drum_clear_height_m']
                  *d['bulk_kg_m3']*d['usable_volume_fraction'])
    # MERC R3 selected magnesium scenario uses 24 km/s and 0.40 as model hypotheses.
    z = math.expm1(ref['reference_parameters']['electric_transfer_dv_km_s']/24)
    out = []
    for age in old['manifest_by_service_age']:
        year = age['age_yr']
        load_kg = age['article']['mass_kg']
        racks = d['rack_count_first'] if year==0 else 1
        bare = load_kg + racks*hardware + stage
        if net_cap <= z*tare:
            raise ValueError('Added tank consumes all additional propellant capacity')
        drums = math.ceil(z*bare/(net_cap-z*tare))
        dry = bare+drums*tare
        mg = z*dry
        gross = dry+mg
        assert (drums-1)*net_cap < z*(bare+(drums-1)*tare)
        assert mg/drums <= net_cap and math.isclose(24*math.log(gross/dry), 13)
        out.append(dict(age_yr=year, product_kg=load_kg, racks=racks, empty_rack_kg=racks*hardware,
                        indivisible_stage_kg=stage, drums=drums, drum_tare_total_kg=drums*tare,
                        magnesium_kg=mg, gross_kg=gross, prior_gross_kg=age['surface_departure_cargo_kg'],
                        cruise_electric_MWh=(q(mg,'kg')*q(24,'km/s')**2/(2*.40)).m_as('MWh')))
    assert math.isclose(out[0]['gross_kg'],base['surface_departure_cargo_kg'])
    csvout('integer_manifest.csv',out)
    return out,dict(per_drum_tare_budget_kg=tare, drum_net_cap_kg=net_cap, min_founding_bulk_density_kg_m3=
                    out[0]['magnesium_kg']/(out[0]['drums']*math.pi*d['drum_clear_radius_m']**2*d['drum_clear_height_m']*d['usable_volume_fraction']))

def thermal(ref, route, blk, tender):
    h = p['heat']
    hours = ref['base_district']['productive_equivalent_h_yr']*h['operating_fraction']
    area = h['panel_m2']*h['panels_per_group']*(20-math.ceil(20*h['cooling_group_out_fraction']))
    specific = h['surface_grid_MJ_kg']
    heat = specific-route['parking_cargo_energy_MJ_kg']
    rows = []
    for sink in h['temperatures_K']:
        flux = h['eps']*Stefan_Boltzmann*(h['face_K']**4-sink**4)
        for partition, heat_per_kg in [('BLK1',specific*h['old_heat_fraction']),('parking_only_export',heat)]:
            reject = (q(area,'m**2')*q(flux,'W/m**2')).m_as('MW')
            working = max(0,min(h['bus_MW'], reject/(heat_per_kg/specific)))
            capacity = (q(working,'MW')*q(hours,'h')/q(specific,'MJ/kg')).m_as('metric_ton')
            def blocks(need):
                return 1+math.ceil(need/capacity) if capacity>0 else None
            rows.append(dict(sink_K=sink, partition=partition, signed_rejection_MW=reject,
                grid_MW=working, working_t_yr=capacity, first_site_blocks=blocks(tender),
                regional_founding_blocks=blocks(blk['port']['first_district_t']),
                regional_peak_blocks=blocks(blk['port']['R3_peak_t_per_district_year'])))
            assert working*heat_per_kg/specific <= max(0,reject)+1e-9
    csvout('heat_capacity.csv', rows)
    return dict(working_hours=hours, net_surface_heat_if_only_parking_cargo_export_MJ_kg=heat,
        unattributed_in_old_partition_MJ_kg=heat-specific*h['old_heat_fraction'],
        break_even_sink_for_25MW_K=(h['face_K']**4-h['bus_MW']*1e6*(heat/specific)/(h['eps']*Stefan_Boltzmann*area))**.25,
        old_budget_t=blk['inventory']['unitemized_procurement_kg']/1000)

def main():
    ref = load('mercury/out/mercury.json')['reference']
    blk = load('massdriver/out/blk1_service.json')
    m, drums = manifest(ref)
    n = blk['constrained_operation']['attempts_per_nonempty_service_age_yr']
    cargo = sum(x['gross_kg'] for x in m)*n/1000
    prior = sum(x['prior_gross_kg'] for x in m)*n/1000
    assert math.isclose(prior,blk['constrained_operation']['steady_annual_surface_t'])
    energy = sum(x['cruise_electric_MWh'] for x in m)
    power = ref['reference_parameters']['transit_electric_kW']*ref['reference_parameters']['transit_power_duty']
    route = transfer()
    data = dict(moon=moon(), route=route, mercury=dict(**drums, consignments_per_age=n,
        old_steady_t_yr=prior, integer_steady_t_yr=cargo, integer_surface_GWh_yr=(q(cargo,'metric_ton')*q(p['heat']['surface_grid_MJ_kg'],'MJ/kg')).m_as('GWh'),
        cruise_energy_MWh_per_four_visits=energy, equivalent_cruise_years_per_founding_power_source=
        (q(energy,'MWh')/q(power,'kW')).m_as('year'), historical_GWh_per_four_visits=
        sum(e['SEP_MJ'] for e in ref['customer_energy']['regional']['manifest_by_service_age'])/3.6e6),
        thermal=thermal(ref,route,blk,cargo), input_sha256=files,
        qualified_annual_receipts_t={'Moon':0,'Mercury':0})
    (OUT/'review.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps({k:v for k,v in data.items() if k!='input_sha256'},indent=2))

if __name__=='__main__':
    main()
