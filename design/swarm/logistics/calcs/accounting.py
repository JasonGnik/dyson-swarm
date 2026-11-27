"""Campaign-level physical flows, return sensitivity, receipt dates and handling checks."""
from datetime import date,timedelta
from math import ceil, sqrt,log
import numpy as np
from campaign import assemble
from services import F9_INPUT,FH_INPUT,SHIP_INPUT,replacements

def reconcile(book,bom):
    phases=book['phases'];shipments=book['mercury_sorties'];land=bom['parking_lander']
    ports={0:{},1:book['earth_to_moon']['pilot'],2:book['earth_to_moon']['expansion']}
    for p in phases:
        i=p['phase'];l=ports.get(i,{})
        p['launch_breakdown']={'Starship_tankers':l.get('tankers',0),'Starship_cargo':l.get('recipients',0),'Starship_depots':l.get('depots',0),
             'orbital_assembly_freighters':sum(s['assembly']['dry_launches'] for s in shipments) if i==3 else 0,
             'orbital_stage_fluid_deliveries':sum(s['assembly']['propellant_launches'] for s in shipments) if i==3 else 0,'Falcon9':int(i==1),'FalconHeavy':int(i==4)}
        mix=p['launch_breakdown']
        p['launch_energy_GWh']=(p['incremental_project_launches']-mix['Falcon9']-mix['FalconHeavy'])*SHIP_INPUT+mix['Falcon9']*F9_INPUT+mix['FalconHeavy']*FH_INPUT
        p['Earth_pad_methalox_t']=(p['incremental_project_launches']-mix['Falcon9']-mix['FalconHeavy'])*5250
        p['Earth_pad_kerolox_upper_bound_t']=549.054*(mix['Falcon9']+3*mix['FalconHeavy'])
        p['lunar_transfer_methalox_loaded_t']=l.get('loaded_t',0)
        p['spacecraft_propellants_t']={k:sum(s['stage_mixture_t'][k] for s in shipments) if i==3 else 0 for k in ['hydrolox','storable']}
        p['LEO_to_Moon_net_t']=p.get('lunar_landed_t',0)
        p['moon_surface_to_Mercury_net_t']=0
        assert sum(mix.values())==p['incremental_project_launches']
    r=book['inner_lane']['10'];phases[4]['spacecraft_propellants_t']['tug_Xe']=r['stacks']*r['transfer']['flight_gas_kg']/1000
    phases[4]['electric_transfer_GWh']=r['transfer_input_GWh']
    book['totals']=dict(Earth_pad_methalox_t=sum(p['Earth_pad_methalox_t'] for p in phases),Earth_pad_kerolox_upper_bound_t=sum(p['Earth_pad_kerolox_upper_bound_t'] for p in phases),
       pad_and_allocated_launch_input_GWh=sum(p['launch_energy_GWh'] for p in phases),Earth_to_Moon_net_t=sum(p.get('lunar_landed_t',0) for p in phases),
       Earth_to_LEO_Mercury_workshop_stack_t=sum(s['LEO_t'] for s in shipments),LEO_to_Mercury_surface_net_t=40,moon_to_mercury_t=0,mercury_export_t=0,
       Earth_to_ring_generator_and_host_t=r['stacks']*(r['generator_installed_t']/r['stacks']+r['incremental_host_each_kg']/1000),
       accepted_t=0,probabilistic_expected_launches_if_full_mission_lost_probability_5pct=book['campaign_launches']/.95)
    for sh in shipments:
        alternatives=[]
        for alt in bom['mission_windows']:
            # Price a complete replacement started after the intended departure was lost.
            if alt['departure']<=sh['departure'] or not alt['site']:continue
            delta=(date.fromisoformat(alt['departure'])-date.fromisoformat(sh['departure'])).days
            if delta<=150:continue
            assembly=assemble(alt['stages_from_payload'],land,alt['departure'])
            if assembly['port_days']<=delta:
                alternatives.append(dict(departure=alt['departure'],landing=alt['site']['date'],LEO_t=alt['initial_LEO_t'],launches=assembly['launches'],days_to_departure=delta,build_days=assembly['port_days']))
        sh['missed_window_next_evaluated_candidate']=min(alternatives,key=lambda a:a['departure']) if alternatives else None
    # Seed size comparison. At most one newly assembled lander per year; two pads total.
    # Occupancy intervals may not overlap; all materials imported; a 30-t set only qualifies after the last checkout.
    windows=[]
    for rec in bom['mission_windows']:
        w=assemble(rec['stages_from_payload'],land,rec['departure'])
        dep=date.fromisoformat(rec['departure']);arrival=date.fromisoformat(rec['site']['date'])+timedelta(days=1)
        windows.append((dep-timedelta(days=w['port_days']),dep,arrival,w['launches']))
    selected=[];prev=date(2034,1,1)
    for st,dep,arr,n in sorted(windows,key=lambda q:q[1]):
        if st>=prev:
            selected.append(dict(assembly_start=st.isoformat(),departure=dep.isoformat(),checkout=arr.isoformat(),launches=n))
            prev=dep
    book['reference_factory_size_trade']=[]
    for tonnes in [30,100,300]:
        k=tonnes//10;occ=selected[:k]
        book['reference_factory_size_trade'].append(dict(target_t=tonnes,priced_flights=occ,net_reserved_t=len(occ)*10,
             launches=sum(o['launches'] for o in occ),earliest_all_hardware_on_site=max(o['checkout'] for o in occ) if len(occ)==k else None,
             operating_factory_acceptance=None,
             caveat='Alternative cargo assignment replaces independent LOG workshops; NET payload comprises exact MERC sequence beginning with its boot rack; location map, SKU-to-flight fit and full commissioning await acceptance.'))
    # Pressure and handling constraints are requirements on parts purchased, not qualification evidence.
    book['handling']=dict(cranes=2,individual_tested_by_design_load_t=3,heaviest_removable_item_t=2.45,reach_m=8,
       unload_hours=8,landed_total_t=land['wet_stack_t']-land['prop_t']+land['trapped_t'],
       design_touchdown_max_t=land['wet_stack_t']/np.exp(bom['powered_descent']['ideal_commanded_dv_kms']/(.00980665*320)),
       touchdown_g=3,reference_leg_design_kN=130,stability_half_foot_base_m=6.5,assumed_max_vertical_CG_m=5.0,
       pressure_tanks='Unloaded engine stage remains with empty or residual tanks; leg and deck must support as-flown reserve. Ground crane loads limited to one 2.45 t article, not a 10 t rack.')
    # All useful inventory remains on the ground until custody is signed; campaign can discontinue after first flight.
    book['estimated_cost']=dict(Falcon9_standard_2026_USD=74000000,SpaceX_lunar_offer_USD_for_100t=100*100000000,
       Artemis_appendix_H_potential_USD=4300000000,early_SLS_Orion_production_ops_estimate_USD=4100000000,
       finite_program_total_USD=None,reason='No public mission-specific bulk Starship/cryogen transport, integration, site or industrial procurement prices. The lunar offer is for service and includes its transport chain.')

    # A single receiver can take a second transfer from the same depot AFTER one additional tanker.
    # Enforce actual six-day spacing and both receiver/berth occupancies in the alternative crew case.
    crew=book['crew_two_depot_topup'];target=crew['loaded_t']
    day=0;stock=0.;attempt=0;events=[(0,'depot launch',0.)];carried=0.
    while stock*.98<target:
        day+=6;stock*=.9995**6;attempt+=1
        if attempt%8==0:
            events.append((day,'scrub',stock));continue
        if stock>=1480:break
        stock=min(1600.,stock+77.6);events.append((day,'tanker docking',stock))
    first=stock*.98;carried=first;stock=0.;events.append((day,'crew recipient docks after tanker clears',stock))
    while carried<target:
        day+=6;carried*=.9995**6;stock*=.9995**6
        stock+=77.6;send=min(stock,(target-carried)/.98);carried+=send*.98;stock-=send
        events.append((day,'tanker docks second berth; service transfer to waiting recipient',stock))
    crew['events']=events;crew['two_berths_required']=True;crew['loaded_achieved_t']=carried
    crew['tankers']=sum('tanker dock' in x[1] for x in events)
    crew['Starship_launches_excluding_Orion']=crew['tankers']+2;crew['duration_days']=day
    # Age hardware before dispatch and at customer receipt. Long-stowed spare parts have a separate qualification gate.
    for s in shipments:
        start=date.fromisoformat(s['assembly']['events'][0]['date']);end=date.fromisoformat(s['workcell_test'])
        s['maximum_ground_to_checkout_calendar_yr']=(end-start).days/365.25
        s['assumed_equipment_acceptance_shelf_limit_yr']=5
        s['individual_flight_shelf_pass']=s['maximum_ground_to_checkout_calendar_yr']<5
    book['aging']=dict(near_Earth_prelaunch_assumption_yr=.5,inner_ring_launch_to_acceptance_yr=r['transfer']['years']+r['transfer']['escape_coast_days']/365.25+1/365.25,
         selected_10y_last_spare_maximum_age_yr=.5+r['transfer']['years']+8,
         long_term_spare_shelf_qualification='An active generator life is distinct from stowed spares. The 10/20 y energy cases require electronics, batteries and fluid seals qualified to their actual storage and exchange ages. None is certified.',
         soil_warehousing_credit_yr=0)
    # Independent tank/shield thermal design screen, including low orbit pointing constraint.
    sigma=5.670374419e-8;solar=1361/.30**2
    shield=(.15*solar/(2*.8*sigma))**.25
    input_heat=.025*sigma*13*(shield**4-293**4)+.002*.16*13*solar+75
    out_heat=3*.86*sigma*(.90*293**4-.06*shield**4)
    book['storable_pod_heat']=dict(outer_shield_K=shield,leak_plus_control_W=input_heat,
        radiator_available_W=out_heat,pass_screen=out_heat>input_heat,
        convention='3 m² actively oriented cold face; Mercury always behind panel. Movable shade blocks Sun with shield view <= 0.06. 10% sky derate, effective MLI emissivity 0.025. Gimbal collision and joint tracking require test.')
    assert out_heat>input_heat

    # Discrete assembly occupancy; pads are six-day slots, berths are independently reusable after two days.
    for s in shipments:
        occupied={1:-8,2:-8};dock=[]
        for ev in s['assembly']['events']:
            assert ev['day']-occupied[ev['pad']]>=6
            occupied[ev['pad']]=ev['day']
            if ev['dock_days']:
                dock=[t for t in dock if t>ev['day']]
                assert len(dock)<2
                dock.append(ev['day']+ev['dock_days'])
    assert all(s['individual_flight_shelf_pass'] for s in shipments)
    assert book['cargo_fit']['high_stack_gear_load_kN_each']<130
    assert book['cargo_fit']['crane_far_corner_m']<book['cargo_fit']['one_crane_reach_m']
    assert all(0<s['expected_energy_GWh_per_accepted_t'] for s in shipments)
    assert all(s['days_to_departure']>=s['build_days'] for s in (r['missed_window_next_evaluated_candidate'] for r in shipments) if s)
    assert all((s['transfer']['propagated_position_error_km']<1 and s['transfer']['velocity_error_ms']<.01) for s in book['inner_lane_date_cases'])
    assert book['mercury_to_ring']['port']['surface_t']+book['mercury_to_ring']['port']['orbit_t']==20.8
    book['checks'].update(pad_and_berth_capacity=True,all_replacement_windows_have_build_time=True,
        all_scheduled_flights_shelf_check=True,reference_lander_support_and_reach=True,
        finite_ring_position_velocity=True,port_manifest_once=True,storable_heat_screen=True)
