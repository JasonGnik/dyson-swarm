"""Architecture-owned receiver host envelope and interfaces. Component masses in kg."""
import math
from inputs import *
from power import block

def build():
    link=block('compute',B['network']['compute_separation_AU'],1e4)
    rx=link['optical_receiver']; rows=[]
    def add(name,material,dims,count,each,source):
        rows.append(dict(name=name,material=material,dimensions=dims,count=count,unit_mass_kg=each,total_kg=count*each,basis=source))
    for p in rx['tile_parts']:
        add(p['name'],p['material'],p['dimensions_m'],rx['tile_count']*p['count'],p['unit_kg'],'BEAM replicated receiver tile')
    for p in BEAM['cad_parts']:
        add('Forward terminal '+p['name'],p['material'],p['dimensions_m'],p['count'],p['unit_kg'],'BEAM packaged 40 kW rated terminal, operated at up to 10 kW')
    for p in COL['parts']:
        if p['subsystem'] in ('bus','propulsion','avionics') or 'reaction wheel' in p['name'].lower():
            add(p['name'],p['material'],p['dims'],p['count'],p['unit_mass_kg'],'COL flight bus component, identical installed package')
    # Independent supports and hotel power, within a 40 m radius service envelope.
    alu=2700.; altruss=(.12**2-.114**2)*alu
    add('orthogonal backing chords','Al square tube','53 m, 120 mm square, 3 mm wall (assembled segments)',24,53*altruss,'beam volume, assumed density 2700 kg/m3')
    add('panel hinge and node fittings','Al and Ti','0.22 × 0.22 × 0.14 m envelope',144,2.,'ASSUMPTION joint allowance')
    add('deployable solar shade','aluminized polyimide','55 × 8 m × 50 µm equivalent',1,55*8*.00005*1420,'ASSUMPTION effective density 1420 kg/m3')
    add('shade perimeter booms','carbon composite','55 m long, 80 mm OD, 2 mm wall',2,55*math.pi*(.08**2-.076**2)*.25*1600,'ASSUMPTION density 1600 kg/m3')
    add('hotel PV blanket modules','covered III-V on polyimide','2 × 5 × 0.004 m tray',20,18.,'ASSUMPTION 1.8 kg/m2 including mounting, 18% bus efficiency')
    add('isolated hotel power converters','SiC, Al, Cu','0.6 × 0.5 × 0.3 m, 15 kW each',4,22.,'ASSUMPTION packaged')
    add('service power harness','Cu and polyimide','0.035 m OD × 24 m branches',12,5.,'ASSUMPTION packaged')
    add('compute load interface drawers','Si boards on Al cold plates','0.50 × 0.40 × 0.15 m, 1 kW electrical acceptance',10,15.,'ASSUMPTION user mass allowance; processor design external')
    add('auxiliary radiator','coated Al fluid panel','2 × 2 × 0.03 m',16,24.,'BEAM gateway panel mass and dimensions')
    add('pumped loop module','Al exchanger, steel pump, fluid','0.8 × 0.5 × 0.4 m, duty/standby',2,30.,'ASSUMPTION packaged, 1 kW combined electrical allowance')
    add('transfer pipes and coolant','Al plus water equivalent','20 m × 25 mm OD insulated',8,12.,'ASSUMPTION installed')
    add('hotel battery','lithium-ion modules in Al','0.50 × 0.40 × 0.26 m, 5 kWh',4,50.,'ASSUMPTION 100 Wh/kg installed')
    m=sum(p['total_kg'] for p in rows)
    pv=200*.18*L/(4*math.pi*(.94*AU)**2); heat=1e4+4e4*(1-.62)+6500+1000
    q=2*.72*C.sigma_SB.to('W/m^2/K^4').m*(310**4-200**4)*64
    # Worst signed addition of differential photon acceleration, planetary trim and
    # offset circular-orbit acceleration. Give the host a perfectly reflecting 80 m disk.
    track=read(HERE/'out/traffic.json')
    flight=yml(SWARM/'collector/params.yaml')['mission']
    cases=[]
    for bound in track['control_bounds']:
        r=bound['r_AU']*AU
        pressure=1.65*L/(4*math.pi*r*r*C0)
        host_accel=2*math.pi*40**2*pressure/m
        col_accel=track['mean_beta']*GM/r**2
        required_dv=bound['total_m_s_yr']+(host_accel+col_accel+3*GM*200/r**3)*YEAR
        peak=m*required_dv/YEAR*flight['exhaust_m_s']/(2*flight['vector_eff']*flight['ep_eff'])
        cases.append(dict(r_AU=bound['r_AU'],conservative_dv_m_s_yr=required_dv,EP_electric_W=peak))
    worst=max(v['conservative_dv_m_s_yr'] for v in cases)
    prop=m*(-math.expm1(-(5*worst+225)/(flight['vector_eff']*flight['exhaust_m_s'])))
    available=next(p['total_kg'] for p in rows if p['name']=='Loaded xenon')*(1-flight['propellant_residual_fraction'])
    assert max(v['EP_electric_W'] for v in cases)<40000 and prop<available
    assert pv>47500 and q>heat and m<COL['mass_kg']
    return dict(status='conditional local 10 kW service block; load electronics are a customer allowance',parts=rows,
         projected_receiver_side_m=rx['projected_square_side_m'],tiles=rx['tile_count'],receiver_mass_kg=rx['installed_tile_mass_kg'],
         other_hardware_kg=m-rx['installed_tile_mass_kg'],wet_mass_kg=m,allowed_bounding_diameter_m=80,
         dark_survival_h_at_2400W=20*.8/2.4,outer_edge_bare_hotel_PV_W=pv,aux_and_compute_heat_W=heat,
         paired_host_control_bounds=cases,conservative_five_year_xenon_use_kg=prop,usable_xenon_kg=available,
         two_face_radiator_capacity_W=q,component_mass_sum_residual_kg=m-sum(p['count']*p['unit_mass_kg'] for p in rows),
         supply_boundary='External customer/industrial cargo separate from collector-only growth; dry dynamic and thermal interfaces unqualified.')
