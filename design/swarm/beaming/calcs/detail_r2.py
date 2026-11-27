"""Structural and thermal screens, industrial kit ledgers and separately metered small remote services."""
import math
from physics import P, SIGMA
from scipy.optimize import brentq

def structure():
    young=69e9 # ASSUMPTION aluminium
    def tube(d,t,length):
        I=math.pi/64*(d**4-(d-2*t)**4)
        return math.pi**2*young*I/length**2
    area=math.pi/4*(.04**2-.038**2)
    # Equilateral triangular truss, worst cross-axis sum(y²)=side²/2.
    ei=young*area*.5
    # 5 N lateral tip load allocation on free end, chord Euler limit on 2 m unsupported cell.
    tip=5*100**3/(3*ei)
    grad=4.9028e12/(1737400+200000)**3
    # 11 simply supported 10 m ribs under 0.001 m/s² uniform acceleration. One axis carries full load.
    inertia=(.05*.10**3-.048*.098**3)/12
    line=764*.001/(11*10)
    return dict(chord_euler_pinned_N=tube(.04,.001,2),triangle_EI_Nm2=ei,
      tip_lateral_force_N=5,tip_deflection_m=tip,chord_compression_upper_N=5*100/(math.sqrt(3)/2),
      axial_free_expansion_m=23e-6*120*100,one_sliding_end=True,service_acceleration_m_s2=.001,
      gravity_gradient_lunar_half_bay_m_s2=grad*5,gravity_gradient_lunar_half_329km_m_s2=grad*164500,
      bay_lateral_case_deflection_m=5*line*10**4/(384*young*inertia),
      bay_lateral_case_peak_stress_Pa=(line*100/8)*.05/inertia,
      bus_max_power_trial_W=1000,bus_V=48,row_A=1000/48/10,
      conservative_row_and_trunk_loss_W=10*(1000/48/10)**2*(2*4.2e-8*10/4e-6)+(1000/48)**2*(2*4.2e-8*10/35e-6),
      note='Unfactored quasi-static screens. Assumed 5 N slew load, 120 K thermal excursion; joints, modes and launch restraint need test.')
    
def small_services(h,opt,area):
    rows=[]
    for r in area:
        if r['range_km']!=1 or r['side_m'] not in (10,40) or (r['side_m']==10)!=(r['mode']=='individual'):continue
        count=r['bay_count']
        mass=h['regional_source_mass_kg']+count*h['bays']['rf_space']['mass_kg']
        inputs=2500
        watts=r['signed_W']
        rows.append((f"fixed regional {r['side_m']} m field",mass,inputs,watts))
    for r in opt:
        if r['side_m']==50:
            rows.append((f"separated optical, BPP {r['BPP_mm_mrad']:g}",r['incremental_bay_and_source_mass_kg'],
                         h['dedicated_optical_source_DC_W'],r['optimistic_warm_export_W']))
    # A small customer can instead buy its own generator; use same 1 kW metered during contact.
    rows.append(('local 1 kW auxiliary solar kit',15,0,1000))
    result=[]
    for name,mass,input_w,watts in rows:
        used=min(1000,watts)
        # Fixed test on hosts with existing buses, no credit for other use of their common structure.
        # Solar mass for incremental upstream energy allocated at 150 W/kg; 5% initial spares.
        first=1.05*(mass+input_w/150)
        energy=used*.8*8766/1e9*sum(.995**i for i in range(20))
        spend=first*300/1e6
        repairs=.6*spend # two 30% refits at year 8 and 16
        annual=used*.8*8766/1e9
        net=-spend;pay=None
        for i in range(20):
            if i in (8,16): net-=.3*spend
            delta=annual*.995**i
            if pay is None and net+delta>=0 and delta: pay=i-net/delta
            net+=delta
        result.append(dict(option=name,load='up to 1 kW remote instrumentation electronics',source_draw_W=input_w,
                    available_W=watts,customer_W=used,lifetime_useful_GWh=energy,through_life_GWh=spend+repairs,
                    net_GWh=net,payback_after_install_yr=pay,
                    imported_kg_per_conditional_kW=.5*first/(used/1000),qualified_growth_kW_yr=0,
                    incremental_mass_kg=first,qualified_customer_W=0))
    return result
