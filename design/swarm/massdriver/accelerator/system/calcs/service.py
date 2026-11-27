"""Annual civil freight, thermal service and procurement. Run with the design venv."""
import csv
import hashlib
import json
from math import ceil, floor, isclose
from pathlib import Path

import pint
import yaml
from scipy.constants import Stefan_Boltzmann

SYSTEM = Path(__file__).resolve().parents[1]
ACC = SYSTEM.parent
SWARM = ACC.parents[1]
hashes = {}
Q = pint.UnitRegistry().Quantity


def read(path):
    data = path.read_bytes()
    hashes[str(path.relative_to(SWARM))] = hashlib.sha256(data).hexdigest()
    if path.suffix == '.csv':
        return list(csv.DictReader(data.decode().splitlines()))
    return yaml.safe_load(data) if path.suffix == '.yaml' else json.loads(data)


def lunar():
    p = read(SWARM/'moon/params.yaml')
    m = p['mature']
    ref = read(SWARM/'moon/out/industrial.json')['phases']['phase_3']['reference_design']
    b = read(ACC.parent/'params.yaml')['moon']
    eta = b['grid_to_moving_kinetic']
    hours = ref['process_hours_per_campus_yr']
    offer = Q(ref['campuses'] * m['freight_offer_kg_year'], 'kg')
    kinetic = 0.5 * offer * Q(m['reference_escape_speed_m_s'], 'm/s')**2
    moving = kinetic * (1 + b['additional_moving_mass_fraction'])
    grid = moving/eta
    qconv = grid-moving
    heat_cases = []
    for name, heat in [('conversion loss only', qconv), ('ancillary energy also thermalized locally', grid-kinetic)]:
        for sink in [250, 300, 350]:
            # One-sided area. Effective sink includes all incoming radiation.
            flux = Q(Stefan_Boltzmann,'W/m**2/K**4') * p['thermal']['dusty_emissivity'] * (Q(350,'K')**4-Q(sink,'K')**4)
            heat_cases.append(dict(partition=name, effective_sink_K=sink, effective_face_K=350,
                loss_MWh=heat.m_as('MWh'), work_kW=(heat/Q(hours,'h')).m_as('kW'),
                net_W_m2=flux.m_as('W/m**2'), effective_area_m2=(heat/Q(hours,'h')/flux).m_as('m**2') if flux.magnitude>0 else None))
    assert isclose(grid.m_as('kWh'),ref['freight']['departure_kWh_yr'])
    return dict(gross_t=offer.m_as('t'), expected_net_t=offer.m_as('t')*m['freight_receipt_fraction'],
        gross_for_500_t_net=500/m['freight_receipt_fraction'], calendar_h=p['year_h'], work_h=hours,
        payload_kinetic_MWh=kinetic.m_as('MWh'), ancillary_MWh=(moving-kinetic).m_as('MWh'),
        grid_MWh=grid.m_as('MWh'), conversion_MWh=qconv.m_as('MWh'), calendar_kW=(grid/Q(p['year_h'],'h')).m_as('kW'),
        work_kW=(grid/Q(hours,'h')).m_as('kW'), depot_only_MWh=ref['freight']['post_rendezvous_energy_kWh_yr']/1000,
        assumed_grid_to_moving_eta=eta, radiator_cases=heat_cases)


def regional_demand(manifest, regional):
    history = read(SWARM/'mercury/out/reference_history.json')['annual']['regional_25yr_bounded']
    ages = {int(m['age_yr']):m for m in manifest}
    acceptance = {a['age_yr']:a['acceptance'] for a in regional['manifest_by_service_age']}
    assert min(row['maintenance_service_fraction'] for row in history)==1
    max_site = max_network = 0
    for i, row in enumerate(history):
        old = new = 0
        for age, lot in ages.items():
            if i >= age:
                demand = history[i-age]['dispatched_pair_equivalents']/acceptance[age]
                old += demand * float(lot['prior_gross_kg'])
                new += demand * float(lot['gross_kg'])
        assert isclose(old,row['accepted_surface_freight_kg'],rel_tol=1e-9,abs_tol=1e-5)
        per = new/row['districts']/1000
        if per > max_site:
            max_site, peak_year = per,row['year']
        max_network = max(max_network,new/1000)
    return dict(years=len(history), founding_t=history[0]['accepted_surface_freight_kg']/1000,
        peak_t_per_district=max_site, first_year_at_computed_max=peak_year, network_peak_t=max_network,
        qualification='Fixed original cohort demands, separate whole service stages. Additional manufacturing and energy availability unproven.')


def mercury():
    p = read(ACC/'params.yaml')
    heat = p['heat']
    c = p['source_constants']
    plant = read(SWARM/'mercury/out/mercury.json')['reference']
    service = read(ACC.parent/'out/blk1_service.json')
    parts = read(ACC.parent/'out/blk1_terminal_parts.csv')
    md = read(ACC/'out/procurement.json')
    lots = read(ACC/'out/integer_manifest.csv')
    annual_set_t = sum(float(r['gross_kg']) for r in lots)/1000
    region = regional_demand(lots,plant['customer_energy']['regional'])
    work = Q(plant['base_district']['productive_equivalent_h_yr'] * heat['operating_fraction'],'h')
    grid = Q(heat['surface_grid_MJ_kg'],'MJ/kg')
    radius = Q(c['mercury_radius_km'],'km')
    mu = Q(float(c['mercury_GM_km3_s2']),'km**3/s**2')
    mechanical = (mu/radius - mu/(2*(radius+Q(p['parking']['altitude_km'],'km')))).to('MJ/kg')
    loss = grid-mechanical
    radiator = {int(r['sink_K']):r for r in read(ACC/'out/radiator_design.csv')
                if int(r['channels'])==p['cassette']['revised_channels']}
    old_reserve = service['inventory']['unitemized_procurement_kg']
    ledger = read(ACC/'out/capital_reconciliation.csv')
    fixture_kg = sum(float(r['mass_kg']) for r in ledger if r['earth_kg'])
    fixture_earth = sum(float(r['earth_kg']) for r in ledger if r['earth_kg'])
    apron = read(SYSTEM/'notes/apron.json')
    width = Q(apron['tile_pitch_m'] - apron['joint_m'], 'm')
    tile = width**2 * Q(apron['thickness_m'],'m') * Q(apron['tile_density_kg_m3'],'kg/m**3')
    tiles = apron['aprons'] * apron['tiles_across'] * apron['tiles_deep']
    apron_kg = (tiles * tile).m_as('kg')
    account = service['constrained_operation']
    models = []
    for groups in [20,2,3]:
        inventory = []
        for row in parts:
            count = int(row['count_per_block'])
            if row['component'] in ('shielded cooling panel','pump and shade station'):
                count = count*groups//20
            count *= 2  # two independent utility branches; either may be unavailable
            earth = float(row['district_earth_kg'])/int(row['district_count'])
            earth_bounds = [s['earth_kg_each'] for s in md['constrained_cases']] if row['component']=='shielded cooling panel' else [earth,earth]
            kg = count*float(row['each_kg'])
            inventory.append(dict(part=row['component'],count=count,kg=kg,earth_baseline_kg=count*earth,
                earth_kg_range=[count*x for x in earth_bounds],conditional_local_kg_range=[kg-count*x for x in reversed(earth_bounds)]))
        total = sum(r['kg'] for r in inventory)
        baseline_utility_import = sum(float(r['district_earth_kg'])/3 for r in parts)
        implicit_earth_reserve = account['pilot_capital_earth_kg'] - baseline_utility_import
        imports = [sum(r['earth_kg_range'][i] for r in inventory) for i in (0,1)]
        cases = []
        for earth in imports:
            diff_t = (earth - baseline_utility_import)/1000
            # BLK1 charges both 1.5% overhaul and 20-year replacement on the port import stock.
            years = account['port_replacement_period_yr']
            available = account['available_for_products_earth_t'] - (1/years+.015)*diff_t
            sets = floor(available/md['new_import_t_per_four_visits'])
            cases.append(dict(utility_earth_t=earth/1000, available_product_earth_t=available,
                attempt_sets=sets, tender_t=sets*annual_set_t, expected_pairs=sets*plant['customer_energy']['regional']['manifest_by_service_age'][0]['acceptance']))
        models.append(dict(groups_per_branch=groups, branches=2, rows=inventory, utility_t=total/1000,
            mass_including_old_reserve_t=(total+old_reserve)/1000, legacy_implicit_earth_reserve_t=implicit_earth_reserve/1000,
            utility_earth_pct_range=[100*x/total for x in imports], funding=cases))
    pooled = read(ACC/'out/common_destination_batches.csv')
    pooled_t = sum(float(r['gross_kg']) for r in pooled)/1000
    dispatch_options = dict(
        parking_dedicated=dict(attempts_per_service_age=18, transfers=18*len(lots),
            gross_t=18*annual_set_t, surface_GWh=(18*annual_set_t*Q(1,'t')*grid).m_as('GWh'),
            cruise_GWh=18*sum(float(r['cruise_electric_MWh']) for r in lots)/1000,
            selection='Reference service to individual customers. Orbit insertion and matched delivery unqualified.'),
        parking_pooled=dict(transfers=len(pooled), gross_t=pooled_t,
            surface_GWh=(pooled_t*Q(1,'t')*grid).m_as('GWh'),
            selection='Conditional common-destination alternative. Distribution from shared berth unpriced.'),
        direct=dict(gross_t=None,surface_GWh=None,
            selection='No completed custody or arrival-matching service in the manifest.'))
    demands = {'MD_low':11*annual_set_t, 'MD_high':12*annual_set_t, 'fixed_18_sets':18*annual_set_t,
        'revised_site_funded':max(row['tender_t'] for row in models[-1]['funding']),
        'regional_founding':region['founding_t'],'regional_original_peak':service['port']['R3_peak_t_per_district_year'],
        'regional_repriced_peak':region['peak_t_per_district']}
    screens = []
    for name,t in demands.items():
        cargo = Q(t,'metric_ton')
        useful = cargo*mechanical
        waste = cargo*loss
        for sink,r in radiator.items():
            face = Q(float(r['cassette_signed_kW']),'kW')
            pump = Q(float(r['panel_pump_W']),'W')
            net = face-pump
            n = ceil((waste/work/net).to('').magnitude) if net.magnitude>0 else None
            pump_energy = waste*pump/net if n else None  # proportional full-load panel-hours
            full_work = (grid*cargo + pump_energy)/work if n else None
            working_blocks = max(ceil(n/320),ceil(full_work.m_as('MW')/heat['bus_MW'])) if n else None
            cap = {}
            capacity_t = {}
            for model in models:
                g = model['groups_per_branch']
                online_panels = (g-ceil(g*heat['cooling_group_out_fraction']))*heat['panels_per_group']
                if n:
                    thermal_capacity = (online_panels*net*work/loss).m_as('t')
                    energy_capacity = (Q(heat['bus_MW'],'MW')*work/(grid+loss*pump/net)).m_as('t')
                    capacity_t[str(g)] = min(thermal_capacity,energy_capacity)
                else:
                    capacity_t[str(g)] = 0
                cap[str(g)] = (bool(n and n <= online_panels and full_work.m_as('MW')<=heat['bus_MW']))
            if n:
                assert isclose((grid*cargo+pump_energy).m_as('GWh'),(useful+waste*face/net).m_as('GWh'))
            screens.append(dict(demand=name,t_yr=t,sink_K=sink,grid_service_GWh=(grid*cargo).m_as('GWh'),
                parked_GWh=useful.m_as('GWh'), incremental_pump_GWh=pump_energy.m_as('GWh') if n else None,
                service_heat_GWh=waste.m_as('GWh'),service_heat_work_MW=(waste/work).m_as('MW'),
                work_bus_MW=full_work.m_as('MW') if n else None, calendar_bus_MW=(full_work*work/Q(8766,'h')).m_as('MW') if n else None,
                active_panel_count=n,required_online_face_m2=n*heat['panel_m2'] if n else None,
                full_blocks_with_spare=working_blocks+1 if n else None, two_branch_serviceable=cap,two_branch_capacity_t=capacity_t))
    return dict(work_h=work.magnitude, calendar_h=8766, park_MJ_kg=mechanical.magnitude, heat_MJ_kg=loss.magnitude,
        grid_MJ_kg=grid.magnitude, accounting_efficiency=mechanical.magnitude/grid.magnitude,
        signed_panel_kW_by_sink={k:float(v['cassette_signed_kW']) for k,v in radiator.items()},
        regional_demand=region, dispatch_options=dispatch_options, first_site_designs=models, thermal_cases=screens,selected_groups_per_branch=3,
        dated_capital=dict(original_reserve_t=old_reserve/1000,fixture_t=fixture_kg/1000,fixture_earth_t=fixture_earth/1000,
            apron_tiles=tiles, tile_kg=tile.m_as('kg'), apron_t=apron_kg/1000,
            historic_unresolved_t=(old_reserve-fixture_kg)/1000, unresolved_t=(old_reserve-fixture_kg-apron_kg)/1000,
            unresolved_earth_share=None, apron_local_fraction_if_qualified=1,
            credit_condition='Charge exterior standing areas here only after confirming no overlap with other site civil works. Procurement model retains the existing total residual import reserve.'),
        annual_t_per_four_visit_set=annual_set_t)


if __name__=='__main__':
    data = dict(status='Conditional civil terminal service; qualified receipts zero on both bodies',
        lunar=lunar(),mercury=mercury(), historical_lunar_studies=[
            dict(printed_pages='124–125',pdf_page=137,driver_system_t=3130,annual_t=650000,modeled_efficiency=.964),
            dict(printed_pages='212–213',pdf_page=225,driver_installation_t=250,trim_stations_t=60,solar_array_mirrors_t=130,base_surface_t=800,initial_annual_t=30000)],
        source_pdf='https://ntrs.nasa.gov/api/citations/19790024054/downloads/19790024054.pdf',
        input_sha256=hashes)
    (SYSTEM/'out/accelerator_system.json').write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
