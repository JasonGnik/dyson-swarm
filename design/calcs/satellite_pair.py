"""Recompute the reference-case paired satellite. Run with project Python, --output PATH."""
import argparse
import json
import math
import os
import sys
from pathlib import Path

# Each full suite may run alongside CAD. Force one numerical worker.
for var in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMBA_NUM_THREADS'):
    os.environ[var]='1'
import numpy as np
import pint
import yaml
from scipy.constants import Stefan_Boltzmann as sigma,c
from scipy.optimize import brentq

DESIGN=Path(__file__).resolve().parents[1]
SAT=DESIGN/'swarm/satellite'
ANALYSIS=SAT/'analysis'
sys.path[:0]=[str(ANALYSIS),str(DESIGN/'swarm/collector/calcs')]
from operations import boot_and_structure,links,steering,warm_box,thrust_allocation,leaf_structure,pod_feed
from radiation import Enclosure
from service import service,spreader_resistance,RMPPT,REND,string_resistance,cell_spreading_resistance
from r3_orbit import planets
U=pint.UnitRegistry()


def read(path):
    return json.loads(path.read_text())


def make():
    base=DESIGN/'swarm/collector/out'
    g=read(base/'industrial_generator.json')
    reg=read(SAT/'materials/installed_register.json')
    mech=yaml.safe_load((SAT/'cad/params.yaml').read_text())
    cut=read(SAT/'cad/routing.json')['routes']
    split=read(SAT/'cad/mppt_wiring.json')['station_paths']
    properties=read(SAT/'cad/mass_properties.json')
    mass=reg['mass_balance_kg']
    assert abs(sum(p['mass_kg'] for p in reg['parts'])-mass['pair_wet'])<1e-7
    joint=mech['joint']
    solar=g['operating_point']['PV_direct_incident_W']/(625*g['operating_point']['cosine'])
    cant=math.radians(mech['thermal_install']['wing_cant_deg'])
    cfg=dict(branch_m=max(r['length_m'] for r in cut if 'high-voltage' in r['family']),
             downlead_m=max(r['length_m'] for r in cut if 'low-voltage' in r['family']),
             cassette_tap_m=mech['thermal_install']['cassette_one_way_mm']/1000,wing_trunk_m=27.48968084,
             split_input_loop_ohm=2*max(r['resistance_ohm'] for r in split if r['kind']=='input'),
             split_output_loop_ohm=2*max(r['resistance_ohm'] for r in split if r['kind']=='output'))
    # Derive a conservative power floor even if every Si cassette is as hot as
    # the loaded limit. Current-hungry tap wires use the worst corresponding MPP V.
    cfg['cell_string']=string_resistance()
    source=625*math.cos(cant)*solar*.174*.9216*.965*math.exp(-.003*2.25)*(1-.0036*(413-298.15))
    Vmp=320*.51*(1-.00405*(413-298.15))
    Imp=source/(500*Vmp)
    # A finite positive input resistance operates on the high-voltage side
    # of the I-V knee when the actual load curtails PV below peak. Use the
    # matched single-diode curve anchored at (Vmp,Imp) and dP/dV=0. Enforce
    # a 2% string-voltage mismatch debit and measured acceptance on each
    # cassette; no V-I prediction from orbit or solver alone qualifies it.
    diode_scale=320*1.380649e-23*413/1.602176634e-19
    voltage=.98*(Vmp+diode_scale*math.log1p(.15*Vmp/diode_scale))
    high_side=500*.85*Imp*voltage
    iv=dict(raw_MPP_V=Vmp,raw_MPP_A=Imp,raw_MPP_W=source,limited_current_A=.85*Imp,
            qualified_dispatch_voltage_V=voltage,qualified_dispatch_source_W=high_side,
            relative_voltage_mismatch_allowance=.02,single_diode_ideality_assumed=1.)
    source=high_side
    cell_mesh=[cell_spreading_resistance(x) for x in [.001,.0005]]
    cell_R=max(cell_mesh)*1.03
    pod_r=2*6.2*4.2e-8/2e-6
    def pod(standby,active):
        # For an average over pulses, use the peak-current duty to bound wire heating.
        burn_I=2400/(1000+math.sqrt(1000**2-4*pod_r*1200))
        idle_I=300/(1000+math.sqrt(1000**2-4*pod_r*150))
        cable=2*(burn_I**2*pod_r*active/2400+idle_I**2*pod_r*standby/300)
        return dict(waste_W=standby+.82*active,jet_W=.18*active,upstream_W=active+standby+cable,
                    cable_W=cable,burn_leg_A=burn_I,usable_thrust_N=2*.18*active*.65/(1800*9.80665))
    av,full=pod(300.,0.),pod(0.,2400.)
    fine=Enclosure(cant,14,solar)
    result={}
    for label,prop,request in [('nominal',av,100000),('full_burn',full,100000),('partial_service',av,50000),('pod_cold_isolated',pod(0.,0.),100000)]:
        draw=220.-16.+18.+prop['upstream_W']
        op=service(fine,draw,prop,voltage,source,request,cfg)
        op['propulsion']=prop
        string=cfg['cell_string'];I=op['string_current_A']
        point_V=voltage-I*(string['internal_string_ohm']+string['fuse_resistance_ohm'])-string['fuse_and_blocking_drop_V']
        point_V-=5*I*(string['cassette_collector_loop_ohm']+2*cfg['cassette_tap_m']*4.2e-8/8e-6)
        point_V-=12.5*I*cfg['split_input_loop_ohm']
        op['MPPT_input_V_lower_bound']=point_V
        op['hot_string_voltage_margin_V']=point_V-string['mppt_minimum_input_V']
        op['cell_source_headroom_W']=source-op['gross_W']
        # A detached tab conducts its heat to the two welded ends. Give each
        # pair of neighbouring lands on one side of a cell the heat of ONE full
        # ribbon (two half-ribbons), plus its own bond losses. Source area is
        # already included in the spatial PV average: overlay all local rise as
        # a conservative peak. No transverse heat sharing through the cover glass.
        one_tab_heat=I**2*string['parallel_tab_resistance_ohm']/(316*2)
        site_heat=one_tab_heat+2*(I/2)**2*.00020
        Rcell=2*cell_R
        cell_hot=op['peak_PV_K']+site_heat*Rcell
        ribbon_rise=(I/2)**2*string['hot_copper_resistivity_ohm_m']*string['flat_link_length_m']**2/(8*320*(.0016*.000060)**2)
        op['local_string_heat']=dict(site_W=site_heat,cell_spreading_K_W=Rcell,
             worst_silicon_contact_K=cell_hot,end_cooled_ribbon_peak_K=cell_hot+ribbon_rise,
             assumed_silicon_k_W_mK=80.,assumed_copper_k_W_mK=320.,copper_screen_K=430.,
             maximum_string_current_A=source/(500*voltage),minimum_terminal_at_source_peak_V=
             voltage-(source/(500*voltage))*(voltage-point_V-string['fuse_and_blocking_drop_V'])/I-string['fuse_and_blocking_drop_V'])
        # Portion of the 220 W flight allocation is on host POL rails (16 W).
        # Active optical power leaves the bus; controls at booms get capped as
        # hot power until measured. All other flight electrical dissipation is heat.
        hub_electronics=220.-16.-.1
        op['hub']=warm_box(solar,hub_electronics+op['feeder_loss_W']*.0006/.0034,op['feeder_loss_W']*(1-.0006/.0034))
        box=op['hub']
        box['minimum_measured_strap_W_K']=(box['heat_to_shield_W']-.035*sigma*(328.**4-box['shield_K']**4))/(328.-box['shield_K'])
        box['measured_installed_conductance']=False
        box['electronics_temperature_qualified']=False
        wire_cases={}
        for wire,current,section,rho,G,sink,limit in [
            ('tile_tap',op['max_tile_input_A'],4e-6,2.2e-8,.45,op['peak_plate_K'],363.),
            ('leaf_trunk',op['max_trunk_A'],210e-6,4.2e-8,2.,op['peak_plate_K'],413.),
            ('downlead',op['max_downlead_A'],105e-6,4.2e-8,2.,op['peak_plate_K'],413.),
            ('wing_taps',op['gross_W']/(100*voltage),8e-6,4.2e-8,.45,op['peak_PV_K'],413.),
            ('wing_trunks',op['bus_W']/4000,30e-6,4.2e-8,.45,op['peak_PV_K'],413.)]:
            heat=current**2*rho/section
            wire_cases[wire]=dict(current_A=current,bulk_heat_W_m=heat,required_bond_W_mK=G,
                                   core_temperature_K=sink+heat/G,hot_resistivity_limit_K=limit)
        # Two 0.3 mm Al return webs, two 5 mm bonded feet and a 180-degree
        # wrap around the existing insulation. Resistances below are per metre.
        for wire_family,area,wall,offset in [('leaf_trunk',210.,1.,12.),('downlead',105.,1.,12.),('tile_tap',4.,.8,4.)]:
            core_r=math.sqrt(area/math.pi)*.001
            outer=core_r+wall*.001
            Rs=[math.log(outer/core_r)/(math.pi*.13),.0002/(math.pi*outer*1.49),
                offset*.001/(2*.0003*160),.0002/(.010*1.49)]
            installed=1./sum(Rs)
            wire_cases[wire_family]['saddle_conductance_W_mK']=installed
            wire_cases[wire_family]['qualification_floor_W_mK']=min(wire_cases[wire_family]['required_bond_W_mK'],installed*.95)
            wire_cases[wire_family]['core_temperature_K']=op['peak_plate_K']+wire_cases[wire_family]['bulk_heat_W_m']/wire_cases[wire_family]['qualification_floor_W_mK']
        # The unpowered trunk stub at |y|<1 m is upstream of all actual
        # injection points and all load taps. Each downlead has a short exposed
        # crimp/penetration before the first tile saddle (max 199 mm). With
        # the cable held at its cooled converter and bonded end, use endpoint
        # bound + q L²/(8 k A). Allow 2 K/W at the joint to the converter.
        span=max((abs(r['path'][0][0]-r['path'][1][0])+abs(r['path'][1][2])-2995)*.001
                 for r in cut if 'low-voltage' in r['family'])
        bound=wire_cases['downlead']
        edge_T=max(bound['core_temperature_K'],op['peak_endpoint_K']+2*op['max_downlead_A']**2*.000012)
        bound['free_end_span_m']=span
        bound['end_bridge_peak_K']=edge_T+bound['bulk_heat_W_m']*span**2/(8*160*105e-6)
        op['wire_temperature_screen']=wire_cases
        op['comms_out_W']=.1
        op['control_heat_W']=18.
        # Whole ordered electrical cascade, including sunlight-derived chemical
        # propulsion and RF/optical output, to all heat-collecting surfaces.
        sinks=(op['tile_and_distribution_heat_W']+sum(op['endpoint_and_fanout_heat_W'])+op['MPPT_loss_W']
               +op['generator_wires_W']+op['split_station_leads_W']+op['feeder_loss_W']+hub_electronics+.1+18
               +prop['waste_W']+prop['jet_W']+prop['cable_W'])
        op['whole_electrical_to_heat_and_exports_residual_W']=float(op['gross_W']-sinks)
        # One failed petal: bound radiation as if environmental irradiation to
        # each survivor were as high as the hottest all-live surface. Add margin
        # for the temperature of the isolated neighbour.
        if label=='full_burn':
            flux=.78*sigma*op['pod_skin_max_K']**4-984/(2*2.)
            op['pod_petals_per_head_screen']=[]
            for live in [4,3,2]:
                qpipe=984/(2*live)
                sk=((flux+984/(live*.5*2))/.78/sigma)**.25
                case=sk+984/(live*.5)*.125**2/(2*160*.0025)+qpipe*.12
                op['pod_petals_per_head_screen'].append(dict(live=live,skin_K=sk,hot_case_K=case,heat_per_pipe_W=qpipe,
                                                           rated=bool(qpipe<=170 and case<=400)))
            op['feed_and_header_screen']=pod_feed(mech['mg_feed'],op['pod_petals_per_head_screen'])
        result[label]=op
    # Fully dark, survival rail only; no solar-powered pod, rack or crosslink
    # performance credited. The 180 W allocation includes battery boost losses
    # only through its measured-required EOL bus efficiency at battery output.
    dark=warm_box(0.,180.)
    coarse=Enclosure(cant,13,solar)
    draw=220.-16+18+av['upstream_W']
    ck=service(coarse,draw,av,voltage,source,1e5,cfg)
    # Re-evaluate the same load map from high-order solve on low-order geometry.
    from service import load_flow,RTIM
    p=np.array(result['nominal']['tile_rail_W'])
    line=load_flow(p,draw,voltage,cfg)
    w=np.zeros(len(coarse.area));idx=coarse.kind
    w[idx['PV']]=(line['gen_wires']-line['dc'])/len(idx['PV']);w[idx['MPPT']]=(line['mppt']+line['station_heat'])/40;w[idx['rack']]=line['tile_heat']
    w[idx['endpoint']]=line['endpoint_heat'];w[idx['pod']]=av['waste_W']/8
    coarse_T,_=coarse.solve(w)
    alternate=float((coarse_T[idx['rack']]+p/64*RTIM).max())
    # Enclose independent ±0.10° hinge encoder, alignment and local flexure
    # in the measured nominal angle; if outside, withdraw 100 kW rating.
    # Use the worst local solar projection on *every* cassette and MPPT fin
    # simultaneously at fixed full-burn dispatch. Rack already uses the
    # more conservative 2° edge incidence and finite solar diameter.
    span=math.radians(.10)
    def hot_angle_peak(enclosure):
        pwr=np.array(result['full_burn']['tile_rail_W'])
        dc=load_flow(pwr,220.-16+18.+full['upstream_W'],voltage,cfg)
        idx=enclosure.kind
        W=np.zeros(len(enclosure.area))
        W[idx['PV']]=(dc['gen_wires']-dc['dc'])/len(idx['PV'])
        W[idx['MPPT']]=(dc['mppt']+dc['station_heat'])/40
        W[idx['rack']]=dc['tile_heat'];W[idx['endpoint']]=dc['endpoint_heat'];W[idx['pod']]=full['waste_W']/8
        for group in ('PV','MPPT'):
            selection=idx[group]
            W[selection]+=enclosure.absorbed[selection]*(math.cos(cant-span)/math.cos(cant)-1)
        T,_=enclosure.solve(W)
        local=result['full_burn']['local_string_heat']['worst_silicon_contact_K']-result['full_burn']['peak_PV_K']
        return float(T[idx['PV']].max()+local)
    hot_grid=[hot_angle_peak(x) for x in (coarse,fine)]
    attitude_screen=dict(wing_normal_declared_tolerance_deg=.10,
                         full_burn_contact_peak_by_grid_K=hot_grid,
                         full_burn_guarded_contact_K=max(hot_grid)+abs(hot_grid[1]-hot_grid[0]))
    # Independently solve a physical hot-enclosure perturbation for the same
    # installed stock, then cap the electrical load or shut it off.
    aged=Enclosure(cant,11,solar,aged=True)
    stress=service(aged,draw,av,voltage,source*.75,1e5,cfg)
    # Under an open circuit, use the actual PV temperatures; the rack is isolated.
    def open_temp(r):
        tt,_=r.solve(np.zeros(len(r.area)))
        return float(max(tt[r.kind['PV']]))
    # Canted load rejection and sun-normal jam. The latter is a bounded
    # one-surface *upper* equilibrium, assuming a hot front/background and
    # reduced cold sky, so compare against the open-circuit survival limit.
    open_oc=open_temp(fine)
    min_sky=float(min(fine.sky[fine.kind['PV']])*2)
    # Bound neighbour self-irradiation by reciprocal diffuse reflection at the
    # hottest system emitter: net heat rejection to space alone gives a valid
    # temperature upper bound at the hottest irradiated surface.
    jam_unqualified=(.86*solar/(.845*sigma*min_sky))**.25
    sheet_check={}
    for label,values,derivative,pads in [
        ('MPPT',(2.,.5,.16,.20,.0007*160+.0008*600),RMPPT,(.275,.4,.004*160)),
        ('endpoint',(.5,.5,.18,.12,.0012*160+.0018*600),REND,None)]:
        cc=1 if label=='MPPT' else 4
        mesh=[(spreader_resistance(*values,step,pad=pads)+.025)/cc for step in [.025,.0125]]
        sheet_check[label]=dict(grid_steps_m=[.025,.0125],resistance_K_W=mesh,dispatch_bound_K_W=derivative,
                               upper_bound_ok=all(v<derivative for v in mesh))
    jam=Enclosure(cant,11,solar,jam=True)
    card_occlusion=Enclosure(cant,11,solar,extra_blocked=.065)
    coldboard=service(card_occlusion,draw,av,voltage,source,1e5,cfg)
    grown=mass['pair_wet']*1.18
    t,pos=planets(180)
    flight=steering(t,pos,grown,mass['mg_propellant'],32.,100.,.00020,mass['pair_wet'])
    trim=thrust_allocation(flight,properties['center_of_mass_mm'],grown)
    # Independent correction for backlash in slew to a fully exposed wing. A
    # conservative short-time adiabatic heat bound allows 35s to interrupt.
    # Use a true geometry solve of a single jammed panel for lasting exposure.
    jam_temp=open_temp(jam)
    life_jam=dict(single_jam_open_K=jam_temp,jam_viewfield='one failed wing at normal incidence, remaining three at nominal cant',
                  aged_canted_open_K=open_temp(aged),canted_open_PV_K=open_oc,open_limit_K=447.,normal_jam_sky_only_screen_K=jam_unqualified,
                  nominal_loaded_limit_K=413.,permanent_normal_jam_qualified=False)
    boot=boot_and_structure({'generator_wet_kg':mass['generator']},joint,source,32.)
    health=dict(electrical_service_candidate_W=result['pod_cold_isolated']['rail_W'],
                qualified_continuous_spacecraft_service_W=0.,qualified_hot_pod_thrust_N=0.,
                reserve_if_propulsion_inhibited_m_s=-max(q['budget_m_s'] for k,q in flight['cases'].items() if k!='uncalibrated'),
                calculated_propulsive_reserve_if_thermal_paths_verified_m_s=flight['clear_reserve_m_s'],
                spacecraft_status='OPEN: platform shield coupling, magnesium standby and hot-line temperature, and PPU/saddle heat transport',
                maneuver_status='Inhibit hot standby and firing. Cold isolated operation has positive electrical budget; bus thermal endurance is unqualified.')
    import hashlib
    key_inputs=['cad/params.yaml','cad/mass_properties.json','cad/routing.json','cad/mppt_wiring.json','cad/saddles.json','cad/photonics.py','cad/bus_support.py','cad/leaf_support.py','materials/installed_register.json']
    hashes={k:hashlib.sha256((SAT/k).read_bytes()).hexdigest() for k in key_inputs}
    fault_string=dict(open_string_current_A=0.,failed_string_ribbon_heat_W=0.,isolated_cassettes=1,
                      usable_cell_source_after_cassette_isolation_W=source*99/100,
                      qualified_fault_customer_W=0.,bypass_contact_acceptance='open or reversed bond isolates its 5-string cassette')
    outputs=dict(operating_admission=health,wing_angle_screen=attitude_screen,cell_mesh_K_W=cell_mesh,string_IV=iv,string_fault=fault_string,input_sha256=hashes,step_sha256=properties['step_sha256'],configuration='32 degree current-grade 1 kV generator, distributed 48 V rack, Sun-only 0.65 AU; ASSUMPTION',
                 mass_kg=mass,budgeted_grown_kg=grown,
                 route_bounds=cfg,solar_W_m2=solar,computed_source_floor_W=source,minimum_hot_string_V=voltage,
                 cases=result,links=links(),leaf_support=leaf_structure(mass['host']),deployment_and_structure=boot,warm_box_dark=dark,load_rejection=life_jam,
                 view_factors=dict(zones=len(fine.area),rays_per_zone=16384,rack_to_wing_two_faces_mean=float(fine.rack_to_pv.mean()),
                     rack_to_wing_two_faces_max=float(fine.rack_to_pv.max()),reciprocity_error_m2=fine.reciprocity_m2,
                     half_sample_peak_junction_fixed_dispatch_K=alternate,half_sample_rescheduled_rail_W=ck['rail_W'],
                     half_sample_peak_endpoint_K=ck['peak_endpoint_K'],half_sample_peak_MPPT_K=ck['peak_MPPT_K']),
                 aged_combined_screen=stress,blocked_board_screen=coldboard,spreader_check=sheet_check,
                 steering=flight,thrust_trim=trim)
    assert abs((U.Quantity(solar,'W/m^2')/U.Quantity(c,'m/s')).to('Pa').magnitude-solar/c)<1e-12
    assert abs((U.Quantity(boot['battery_at_safe_bus_Wh'],'Wh')/U.Quantity(180,'W')).to('h').magnitude-boot['blackout_h'])<1e-8
    for case in result.values():
        assert abs(case['whole_electrical_to_heat_and_exports_residual_W'])<1e-5 and abs(case['radiative_residual_W'])<1e-5
    return outputs


def publish_summary(data):
    report=ANALYSIS/'README.md'
    start='<!-- BEGIN COMPUTED SERVICE SUMMARY -->'
    end='<!-- END COMPUTED SERVICE SUMMARY -->'
    before, rest=report.read_text().split(start,1)
    _, after=rest.split(end,1)
    mass=data['mass_kg'];flight=data['steering'];trim=data['thrust_trim']
    nom,full=(data['cases'][name] for name in ['nominal','full_burn'])
    rows=[('Cell DC before string losses, kW','gross_W',1e-3),
          ('Ribbon and collector heat, kW','cell_interconnect_loss_W',1e-3),
          ('Fuse and blocking heat, kW','cell_terminal_protection_loss_W',1e-3),
          ('Generator bus, kW','bus_W',1e-3),('Package rails, kW','rail_W',1e-3),
          ('MPPT input after string and lead losses, V','MPPT_input_V_lower_bound',1.),
          ('Hottest PV cassette, K','peak_PV_K',1.),('Hottest MPPT case, K','peak_MPPT_K',1.),
          ('Hottest endpoint case, K','peak_endpoint_K',1.),('Hottest package, K','peak_junction_K',1.)]
    text=[f"The installed pair weighs **{mass['pair_wet']:,.3f} kg wet**, comprising a {mass['generator']:,.3f} kg generator and a {mass['host']:,.3f} kg host. The {mass['mg_propellant']:.0f} kg magnesium fill would provide **{flight['capacity_m_s']:.3f} m/s** at the assumed thruster performance after usable fuel, vector efficiency and mass growth. The worst sampled clear-lane budget is **{flight['capacity_m_s']-flight['clear_reserve_m_s']:.3f} m/s**.",
          '', '| Quantity | Hot standby with compute | Full burn with compute |','|---|---:|---:|']
    text.extend(f"| {label} | {nom[key]*scale:,.3f} | {full[key]*scale:,.3f} |" for label,key,scale in rows)
    text+=['',f"With an ideal pod heat path, full-burn silicon contact temperature reaches **{full['local_string_heat']['worst_silicon_contact_K']:.2f} K** against a 413 K limit. The hot ribbon bound is **{full['local_string_heat']['end_cooled_ribbon_peak_K']:.2f} K**. The alternate board-obstruction case delivers **{data['blocked_board_screen']['rail_W']/1000:.2f} kW**. Equal workloads give a {nom['uniform_trial_max_junction_K']:.2f} K package peak in nominal service. The tile-specific map limits the package peak to {nom['peak_junction_K']:.2f} K, with {data['view_factors']['half_sample_peak_junction_fixed_dispatch_K']:.2f} K on the half-size ray sample.",
          '',f"One jammed wing facing the Sun reaches {data['load_rejection']['single_jam_open_K']:.2f} K at open circuit with fresh optics. A 300 s pulse stores {trim['conservative_pulse_momentum_Nms']:.3f} N·m·s against {trim['wheel_capacity_Nms']:.3f} N·m·s available. At the recorded centre of mass the lateral translation commands require {trim['gimbal_command_max_deg']:.2f}° gimbal travel. The assumed plume footprint and calibrated thrust-line accuracy require testing."]
    feed=full['feed_and_header_screen'];h=data['operating_admission']
    text+=['',f"**Integrated disposition is OPEN.** The cold-isolated electrical case delivers {h['electrical_service_candidate_W']/1000:.3f} kW. The bus thermal calculation requires at least {full['hub']['minimum_measured_strap_W_K']:.3f} W/K of verified deck-to-shield conductance. The installed deck has no verified bridge at that conductance. The full-burn feed geometry screens at {feed['factored_molecular_capacity_mg_s']:.3f} mg/s against {feed['required_magnesium_mg_s']:.3f} mg/s at 851 K, subject to heated-line qualification. The exposed bellows and evaporator raise estimated hot feed power to {feed['heater_and_feed_W']:.1f} W per pod against 150 W standby. The cold hoop carries about {feed['cases'][0]['PPU_limit_through_counted_path_W']:.2f} W of allocated 80 W processor dissipation to the assumed root temperature. The four-petal calculation assumes uniform transfer at the pipe roots. That distribution and the articulated heater are unverified. Retain zero rated thrust and a {abs(h['reserve_if_propulsion_inhibited_m_s']):.2f} m/s clear-lane impulse shortfall. The earlier impulse and component temperature calculations are conditional engineering budgets."]
    report.write_text(before+start+'\n\n'+'\n'.join(text)+'\n\n'+end+after)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ANALYSIS/'results.json')
    path=parser.parse_args().output
    data=make()
    path.write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+'\n')
    if path.resolve()==(ANALYSIS/'results.json').resolve():
        publish_summary(data)
    print(f"{path} | nominal {data['cases']['nominal']['rail_W']:.1f} W, full burn {data['cases']['full_burn']['rail_W']:.1f} W")
