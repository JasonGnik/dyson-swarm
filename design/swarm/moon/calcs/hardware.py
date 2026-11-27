"""Physical design screens, in SI unless the field names state another unit."""
import math
from swarm_common import Q_,C


def size(p,flux):
    a=p['production']; t=p['thermal'];w=p['power']
    def cell(area,gap,ceiling,V):
        return {str(k): min(ceiling,(V-a['fixed_polarization_and_decomposition_V']-a['lead_drop_V'])*k*area/gap,5000*area)
                for k in a['measured_range_sensitivity_S_m']}
    I=a['cell_A']; area=a['overlap_m2']; gap=a['gap_m']
    volts={str(k):a['fixed_polarization_and_decomposition_V']+a['lead_drop_V']+I*gap/(k*area) for k in a['measured_range_sensitivity_S_m']}
    gas=(Q_(I*a['cells']*a['FE'],'A')*Q_(31.998,'g/mol')/(4*Q_(96485.33,'C/mol'))).to('kg/h').magnitude
    mre={'selected_A_per_cell':I,'voltage_by_S_m':volts,'current_density_A_cm2':I/area/10000,
         'rectifier_kW_at_15_S_m':I*a['cells']*volts['15']/1000/a['rectifier_eff'],
         'oxygen_evolved_kg_h':gas,'oxygen_captured_kg_h':gas*a['gas_capture'],
         'R1_two_cells_each_A_after_short_gap':cell(.095,.008,4000,4.5),
         'R1_long_gap_required_S_m':3165*.248/(math.pi*.18**2*4.5),
         '16_small_cells_total_A_at_25_A':16*I}
    wall=(4*math.pi/3)*(.805**3-.8**3)*2700
    v=4*math.pi/3*.8**3; gas_R=8.314462618/.031998
    tank={'bore_m':1.6,'shell_OD_m':1.61,'envelope_m':1.65,'wall_kg':wall,'fittings_kg':150-wall,
          'operating_pressure_abs_MPa':1.0,'heel_abs_MPa':.20,'proof_abs_MPa':1.5,
          'service_membrane_MPa':1*.8/(2*.005),'proof_membrane_MPa':1.5*.8/(2*.005),
          'gas_full_kg':v*1e6/(gas_R*300),'usable_kg':v*.8e6/(gas_R*300)}
    warm={}
    for key in ('mre','glass'):
        heat=sum(m*(cp*dt+latent)/3600 for _,m,cp,dt,latent,zone in a['warmup_inputs'] if zone==key)
        electric=heat/a['ramp_net_efficiency'][key]
        warm[key]={'enthalpy_kWh':heat,'electric_kWh':electric,'heater_kW':a['heater_kW'][key],
                   'minimum_h':electric/a['heater_kW'][key]}
    thermal={}
    for loop in ('cold','warm'):
        hi=t[loop+'_in_K'];lo=t[loop+'_out_K']
        skin=[k-t['heat_exchanger_approach_K']-t['panel_bond_drop_K'] for k in (hi,lo)]
        # Uniform flow, linear coolant temperature: integrate T^4 along a panel.
        fourth=(skin[0]**5-skin[1]**5)/(5*(skin[0]-skin[1]))
        capacity=t['dusty_emissivity']*t['sky_view']*C.sigma_SB.magnitude*(fourth-t['sink_stress_K']**4)
        absorbed=t['dusty_absorptance']*flux*t['cap_gain']*math.sin(math.radians(t['horizon_max_deg']))+t['diffuse_leak_W_m2']
        net=capacity-absorbed
        thermal[loop]={'face_endpoints_K':skin,'absorbed_W_m2':absorbed,'net_W_m2':net,
                       'capacity_kW':net*w[loop+'_area_m2']/1000,'failed_tile_capacity_kW':net*(w[loop+'_area_m2']-10)/1000}
    return {'mre':mre,'gas_vessel':tank,'restart':warm,'thermal':thermal,
            'cap_open_wing_K':((.9*flux*t['cap_gain']/(1.35*C.sigma_SB.magnitude))+150**4)**.25}
