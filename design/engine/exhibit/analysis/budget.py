"""Operating budget, service inequality and piecewise constant-acceleration viewer traces."""
from pathlib import Path
import sys,math
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import yaml
P=yaml.safe_load((V5/'params.yaml').read_text())
K={k:float(v) for k,v in yaml.safe_load((DESIGN/'params.yaml').read_text())['constants'].items()}
YEAR=365.25*86400
MYR=1e6*YEAR
LY=YEAR*K['c_m_s']
def track(t,a,turn=None):
    """SI seconds, metres, m/s relative to an unforced Sun."""
    if turn is None or t<=turn:return .5*a*t*t,a*t
    dt=t-turn
    return .5*a*turn**2+a*turn*dt-.5*a*dt**2,a*(turn-dt)
def mission(ref):
    series={}
    for age,polar in [('fresh','polar'),('aged','aged')]:
        for name,case in [('push',ref[polar]),('brake',ref['narrow_rim_'+age])]:
            a=case['thrust_N']/(K['GM_sun_m3_s2']/K['G_m3_kg_s2'])
            turn=math.sqrt(4.37*LY/a) if name=='brake' else None
            end=2*turn if turn else 100*MYR
            data=[]
            for i in range(101):
                t=end*i/100;x,v=track(t,a,turn)
                data.append([t/MYR,x/LY,v])
            series[age+'_'+name]=dict(rim_deg=case['input']['rim'],force_N=case['thrust_N'],acceleration_m_s2=a,
                reversal_Myr=turn/MYR if turn else None,samples=data)
    return dict(frame='Signed displacement along thrust axis relative to the unforced Sun, starting at rest. Ideal reversal at half time.',columns=['time_Myr','position_ly','velocity_m_s'],interpolation='Piecewise quadratic position and linear velocity, with a sample at reversal. Acceleration follows the sign of the current leg.',series=series)
def service(dry,carriage_shell,ref):
    g=K['GM_sun_m3_s2']/(K['AU_m']*P['radius_AU'])**2
    p=P['service']; c=ref['service']
    iso=min(s['min_mean_max_loading_g_m2'][0] for s in ref['commissioning'])*1000
    drygate=iso*(1-p['radial_headroom'])
    # The release actually uses 0.99 times the worst staged insertion ceiling for its bridge.
    nominal=p['dry_kg'];limit=.99*drygate
    cart=p['robot_kg'];batch=c['proposed_borne_kg']-cart
    dx,dy,dz=(55-.235,50-.639-.137,18.4+.8-.033)
    line_length=math.sqrt(dx*dx+dy*dy+dz*dz)
    line_kg=math.pi*.002**2*line_length*1440
    borne=cart+batch+4*line_kg
    # Worst parked rail: conservatively put the whole loaded cart on one midspan rail.
    # Round tube 24x1 mm; simply supported over adjacent shoes, 2.4 m span.
    inertia=math.pi*(.012**4-.011**4)/4
    F=2*(cart+batch)*g;span=2.4;E=70e9
    mature=min(ref['aged']['rings_rim_to_pole']['loading_g_m2'])*1000
    perfect=2*K['L_sun_W']/(4*math.pi*K['c_m_s']*K['GM_sun_m3_s2'])*1e6
    return dict(status='OPEN — external support required',flight_service_pass=False,gravity_m_s2=g,
        carriage_design_load_kg=cart,carriage_geometry_kg=carriage_shell,unresolved_carriage_equipment_allowance_kg=cart-carriage_shell,
        feed_batch_kg=batch,ballast_during_service_kg=0,charged_dry_tile_kg=dry,isolated_support_kg=iso,
        mature_aged_support_kg=mature,insertion_headroom_fraction=p['radial_headroom'],dry_gate_kg=drygate,
        single_tile_reference_margin_kg=drygate-nominal-cart,single_tile_installed_margin_kg=drygate-dry-cart,
        best_possible_isolated_perfect_reflector_kg=perfect,isolated_perfect_empty_margin_kg=perfect-dry,
        reference_four_tile_margin_kg=4*(limit-nominal)-cart-batch,
        four_tile_ledger_basis='release.py uses worst staged aged gate, 1% uniform shadow, 2% loading headroom, four equal reactions, ballast unloaded.',
        bridle=dict(lines=4,length_each_m=line_length,radius_m=.002,density_kg_m3=1440,mass_each_kg=line_kg,
            total_service_kg=borne,sunward_separation_m=dz,static_tension_N=borne*g*line_length/(4*dz),
            description='Square of four independent terminals, carriage suspended 19.167 m sunward of terminal. Equal static reactions assume symmetry. Cable and terminations need test.'),
        four_tile_installed_margin_kg=4*(limit-dry)-borne,
        three_contact_best_possible_margin_kg=3*(limit-dry)-borne,
        minimum_external_reaction_newton_parked_mature=max(0.,(dry+cart+batch-.99*mature)*g),
        rail=dict(case='Main rollers seat against the anti-sunward side of the rails under sunward gravity. Assumed 2x static load carried at the middle of one rail, foil carries zero carriage load.',
            span_m=span,outer_radius_m=.012,wall_m=.001,EI_Nm2=E*inertia,force_N=F,stress_MPa=F*span*.012/(4*inertia)/1e6,
            assumed_allowable_MPa=100,deflection_mm=1000*F*span**3/(48*E*inertia)),
        open=['Installed mass already exceeds perfect isolated radial support. No free-flight carriage service.', 'Four-point bridle dynamics, contact loss, capture and release, rail joints, roller retention, hot material properties and fatigue require testing.', 'Ground handling requires a separate gravity offload fixture.'])
def make():
    ref=read(V5/'out/cap_v5.json');opt=read(EXPORT/'optical_cases.json');native=read(EXPORT/'native.json')
    sums=defaultdict(lambda:[0.,0.])
    for q in native['parts'].values():
        line=sums[q['subsystem']]
        for i,key in enumerate(('mass_kg','stock_kg')):line[i]+=q[key]*q['quantity']
    dry=sum(x[0] for k,x in sums.items() if k not in ('ballast','repair carriage'))
    drawn=sum(x[1] for k,x in sums.items() if k not in ('ballast','repair carriage'))
    car=service(dry,sums['repair carriage'][0],ref)
    publish(EXPORT/'carriage.json',car)
    trace=mission(ref);publish(EXPORT/'mission_trace.json',trace)
    stock=opt['fresh']['mass_supported_kg']/P['service']['availability']
    cases={age:{k:c[k] for k in ('thrust_N','mass_supported_kg','equilibrium_tile_kg_min_max','min_steering_reserve','peak_K','film_K','vane_K','front_back_emissivity','earth_equatorial','shade_fraction_range')} for age,c in opt.items()}
    for age in cases:
        row=trace['series'][age+'_brake']
        cases[age].update(braking_clock_Myr=row['samples'][-1][0],mission_rim_deg=row['rim_deg'],mission_force_N=row['force_N'])
    area=read(LEGACY/'interface.json')
    sys.path.insert(0,str(V5/'panel/analysis'))
    from mechanics import structural,controls
    from thermal import power_thermal
    flux=K['L_sun_W']/(4*math.pi*(P['radius_AU']*K['AU_m'])**2)
    loads=structural(flux,K['c_m_s'],car['gravity_m_s2'],dry,1e6,area['physical_film_m2'],area['stock_inputs'])
    controls_case=controls(area['groups'],flux,K['c_m_s'],car['gravity_m_s2'],dry,car['isolated_support_kg'])
    thermal=power_thermal(area,flux,K['sigma_SB'],cases['aged']['peak_K'])
    publish(EXPORT/'panel_screens.json',dict(structure=loads,controls=controls_case,local_electrical_and_thermal=thermal,
        restrictions=['The 10 m local membrane slope requires fixed anchors. The deep grid has 50 m reference spacing. Mesh stiffness and global deployment remain open.', 'The four short service rail stations do not brace the main diagonals between their original stations. No global stiffness improvement is credited.', 'New trolley power, electronics, and process heat operate on an external service supply. No operational rate is assigned.']))
    m=dict(cad_dry_kg=dry,stock_drawing_dry_kg=drawn,installed_difference_pct=100*(dry/drawn-1),reference_dry_kg=P['service']['dry_kg'],aged_dry_ceiling_kg=car['dry_gate_kg'],
        dry_kg_per_m2=dry/1e6,dry_g_per_m2=dry/1000,ceiling_g_per_m2=car['dry_gate_kg']/1000,margin_to_ceiling_kg=car['dry_gate_kg']-dry,
        CAD_removable_ballast_kg=sums['ballast'][0],CAD_carriage_kg=sums['repair carriage'][0],cad_total_as_shown_kg=sum(q[0] for q in sums.values()),
        four_tile_service_margin_kg=car['four_tile_installed_margin_kg'],v5_stock_with_availability_kg=stock,
        installed_full_footprint_dry_extrapolation_kg=dry*opt['fresh']['physical_tile_equivalents'],credited_flight_thrust_N=0,
        by_subsystem={k:dict(measured_CAD_kg=v[0],net_cut_estimate_kg=v[1]) for k,v in sums.items()})
    sources=[V5/'params.yaml',V5/'out/cap_v5.json',V5/'out/optical_study.json',V5/'notes/method.md',V5/'calcs/release.py',V5/'calcs/transport.py',V5/'calcs/study.py',V5/'calcs/observer.py',DESIGN/'params.yaml',LEGACY/'panel.step',LEGACY/'mass_properties.json',LEGACY/'stock.json',DESIGN/'review1127/ENG.md']
    budget=dict(run='Phase 3 A',source_sha256={str(p.relative_to(DESIGN.parent)):digest(p) for p in sources},bay_step_sha256=native['step_sha256'],
        mass=m,conditional_cases=cases,geometry=dict(radius_AU=P['radius_AU'],rings=P['rings'],rim_deg=P['rim_deg'],panel_m=P['panel_m'],slot_pitch_m=P['pitch_m'],fold_deg=P['selected_pair_deg'],ridge_mm=1000*area['fold_height_m'],
        tear_stop_cells=area['bays'],facet_count=area['facet_count'],reference_coated_fraction=P['aperture'],native_physical_film_m2=area['physical_film_m2'],native_projected_m2=area['projected_m2']),
        thermal_model='The fixed film and the steering film each share one temperature through their thickness at each ring. The two faces have distinct emissivities and fluxes.',
        qualification='Externally supported exhibit. Conditional optical and mission clocks use reviewed v5 aperture and ideal mass balance. Whole-cap rail, service shadow and wrinkles have no separate flight credit.')
    publish(EXPORT/'budget.json',budget)
    publish(EXPORT/'budget.md',f"""# How much can sunlight hold?

Light reflected south gives the Sun a northward push. Each kilometre-wide mirror also needs that light to keep it from falling toward the Sun. The exhibit tile weighs **{dry:,.2f} kg dry**. The aged loading limit is **{car['dry_gate_kg']:,.2f} kg**. Even with the ballast unloaded, this tile and its repair carriage need an external support.

| Reviewed operating case | Fresh | Aged |
|---|---:|---:|
| Northward force, 75° rim | {cases['fresh']['thrust_N']:.4e} N | {cases['aged']['thrust_N']:.4e} N |
| Operating mass supported by light | {cases['fresh']['mass_supported_kg']:.4e} kg | {cases['aged']['mass_supported_kg']:.4e} kg |
| Light-supported mass per full-cap tile | {min(opt['fresh']['rings']['equilibrium_tile_kg']):.2f}–{max(opt['fresh']['rings']['equilibrium_tile_kg']):.2f} kg | {min(opt['aged']['rings']['equilibrium_tile_kg']):.2f}–{max(opt['aged']['rings']['equilibrium_tile_kg']):.2f} kg |
| Steering force held in reserve | {cases['fresh']['min_steering_reserve']:.1%} | {cases['aged']['min_steering_reserve']:.1%} |
| Peak film temperature | {cases['fresh']['peak_K']:.2f} K | {cases['aged']['peak_K']:.2f} K |
| Direct solar disk attenuation at Earth | 0.854–2.655% | 1.109–3.450% |
| 4.37 ly with ideal braking, 34.25° rim | {cases['fresh']['braking_clock_Myr']:.2f} Myr | {cases['aged']['braking_clock_Myr']:.2f} Myr |

The full reference stock, including the 5% availability allowance, is **{stock:.4e} kg**. The 75° cap can push continuously. The travel case has a smaller rim and assumes an instantaneous reversal halfway. Its endpoint is a displacement relative to an unforced Sun. [Engine review](../../../review1127/ENG.md) · [Model and assumptions](../../cap_v5/notes/method.md)

### What the drawings weigh

The native dry density is **{dry/1000:.4f} g/m²** over the tile footprint, against an aged insertion ceiling of **{car['dry_gate_kg']/1000:.4f} g/m²**. The separate cut-stock calculation gives {drawn:,.2f} kg. Removable ballast accounts for another {sums['ballast'][0]:.2f} kg in the STEP. The parked carriage contains {sums['repair carriage'][0]:.2f} kg of modeled hardware. The service calculation charges the entire 100 kg machine plus a 10 kg feed batch. At the reference tile count the fitted dry design alone extrapolates to {m['installed_full_footprint_dry_extrapolation_kg']:.3e} kg.

Four rail stations per tile transfer tool loads into the perimeter booms. Changing the load path leaves the light-pressure limit in force. The published four-tile study has +15.16 kg margin on the 1,285 kg allocation. With the installed hardware and temporary lines the signed margin is **{car['four_tile_installed_margin_kg']:,.2f} kg**. Even a perfect isolated reflector covering the full square could support only {car['best_possible_isolated_perfect_reflector_kg']:,.2f} kg. This exhibit earns zero flight thrust. [Service check](carriage.json) · [Independent review](../../cap_v5/panel/review/ROUND3.md)

### Where the heat goes

The same thin film emits on both sides. The reviewed front and back emissivities are 0.03 and 0.42. The ring table gives separate temperatures for fixed and steering film. At an equatorial Earth at 1 AU the fresh cap adds {cases['fresh']['earth_equatorial']['cap_ir_over_bare']:.4%} of bare sunlight as infrared. The shade acts on direct disk light. Balancing incident power leaves the climate response open. [Ring temperatures and sampled Earth flux](optical_cases.json)

The native film covers {area['physical_film_m2']:,.2f} m² of coated surface and {area['projected_m2']:,.2f} m² in projection. The optical replay uses the reviewed {P['aperture']:.8f} coated-area fraction. The taper, tear stops, service shadows, global figure, survival and usable-material recovery require testing. [CAD layout](../../cap_v5/panel/cad/interface.json) · [Photon momentum](photon_flow.json) · [Mission samples](mission_trace.json)
""".replace('Four rail stations','Four rail stations'))
    return budget
if __name__=='__main__':make()
