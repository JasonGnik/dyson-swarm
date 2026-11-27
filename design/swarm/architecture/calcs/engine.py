"""Invert the v3 finite-mass two-jet model for absolute (unassisted) target acceleration."""
import math
from scipy.optimize import brentq
from inputs import *
from power import cap_count,conversion
from network import receiver as beam_receiver


def kinetic(force,mass_rate):
    return force**2/(math.hypot(mass_rate,force/C0)+mass_rate)


def station(a):
    e=P['engine']; k=P['constants']; he=e['helium_feed_fraction']; h=1-he
    defect=1-k['atom_C12_u']/(3*k['atom_He4_u'])
    ash=he*(1-defect)
    gravity=GM/(e['radius_AU']*AU)**2*sum(e['hardware_mass_kg'].values())
    vin=math.hypot(P['rf_lift']['terminal_wind_speed_m_s'],math.sqrt(2*GM/(e['radius_AU']*AU)))
    F=GM/k['G_m3_kg_s2']*a
    def powers(m):
        return kinetic(F,ash*m),kinetic(F+gravity-m*vin,h*m)
    def residual(m):
        j,r=powers(m)
        return j+(1+ENG['faults']['return_power_margin'])*r-e['fusion_to_jet_efficiency']*he*defect*C0**2*m
    m=brentq(residual,F/1e8,F/1e5)
    j,r=powers(m); fus=he*defect*C0**2*m; reserve=ENG['faults']['return_power_margin']*r
    work=(Q_(m,'kg/s')*Q_(ENG['specific_lift_work']['value'],'J/kg')).to('W').m
    assert math.isclose(m,(m*h+m*ash+fus/C0**2),rel_tol=1e-12)
    assert math.isclose(j+r+reserve,fus*e['fusion_to_jet_efficiency'],rel_tol=1e-12)
    return dict(acceleration_m_s2=a,thrust_N=F,gross_kg_s=m,ash_escape_kg_s=ash*m,H_return_kg_s=h*m,
            primary_kinetic_W=j,return_kinetic_W=r,installed_return_kinetic_W=r+reserve,spare_kinetic_W=reserve,
            fusion_W=fus,station_core_waste_W=fus-j-r+.5*m*vin**2,work_in_escaping_flow_W=work,
            flow_over_central_full_shell=m/ENG['full_shell_supply_bound']['value'])


def run_engine(belt,photo,routes,terminal_W):
    rp=P['rf_lift']; hotel=A['station_hotel_W']; pv,tx=conversion()
    gain=photo['all_photospheric_power_fraction']/belt['capture']
    full_sun=belt['capture']*L*gain
    per=full_sun/belt['slots_upper_approx']
    # Ceiling at full belt density (no involuntary curtailment among users).
    live=B['network']['service_availability_trial']*routes['engine']['with_cap_clear']
    eff_opt=BEAM['dc_to_beam_efficiency']*B['link']['capture']
    rx=B['receivers']['kinds']['optical_space'][0]; eff_bus=eff_opt*rx*B['link']['bus_eff']
    tx=terminal_W/full_sun
    reference_rx=beam_receiver('optical_space',1e19,0.)
    eff_bus=eff_opt*reference_rx['required_output_W']/reference_rx['incident_W']
    service=tx*live*eff_bus
    incident=service*.5*.8
    peak=1.4e25
    rows=[]
    for a in [1e-12,1e-11,4.5e-11]:
        row=station(a); work=row['work_in_escaping_flow_W']
        mechanisms={}
        for name,eta in [('RF_low',0),('RF_central',ENG['efficiency_incident_RF_to_lift']['central']),
                         ('RF_high',ENG['efficiency_incident_RF_to_lift']['high']),('EM_25',.25),('EM_50',.5)]:
            chain=incident if name.startswith('RF') else service
            if not eta:
                mechanisms[name]=dict(finite_solution=False,required_target_W=None,reason='zero induced lift for all finite input')
                continue
            power=work/eta
            demand=power/chain+hotel/service
            external_reserve=row['spare_kinetic_W']/A['reserve_drive_efficiency']
            mechanisms[name]=dict(finite_solution=True,required_target_W=power,target_over_L=power/L,
                    total_external_delivered_steady_W=power+hotel,total_external_delivered_if_peak_reserve_W=power+hotel+external_reserve,
                    external_reserve_DC_W=external_reserve,required_intercepted_W=demand,required_intercepted_over_L=demand/L,
                    equivalent_full_belt_elements=math.ceil(demand/per),full_belt_power_ratio_required_over_available=demand/full_sun,
                    equivalent_elements_with_external_reserve=math.ceil((demand+external_reserve/service)/per),
                    native_v3_dedicated_RF_intercept_over_L=power/(rp['eta_chain']*L) if name.startswith('RF') else None,
                    central_column_shells_at_reference_flux=power/(rp['central_target_incident_RF_W_m2']*ENG['deposition_shell_area']['value']) if name.startswith('RF') else None)
        row['mechanisms']=mechanisms
        rows.append(row)
    panels=cap_count()
    # Receiver thermal closure using BEAM space tile design at admitted incident flux.
    rec=B['receivers']['kinds']['optical_space']
    rec_eff=rx*B['link']['bus_eff']; flux=rec[1]
    flux_rad=(2*A['receiver_radiator_emissivity']*C.sigma_SB*(Q_(A['receiver_radiator_K'],'K')**4-Q_(rec[4],'K')**4)).to('W/m^2').m
    def receiver(dc):
        module=beam_receiver('optical_space',dc,0.)
        area=module['face_area_m2']; inc=module['incident_W']; heat=inc-dc+module['environment_heat_W']
        return dict(dc_W=dc,incident_W=inc,receiver_area_m2=area,receiver_conversion_heat_W=inc-dc,external_parasitic_heat_W=module['environment_heat_W'],
                    equivalent_two_face_radiating_planform_m2=heat/flux_rad,mean_incident_flux_W_m2=inc/area,installed_tile_mass_kg=module['installed_tile_mass_kg'])
    return dict(revision='2 integrated',R_RF=[dict(acceleration_m_s2=x['acceleration_m_s2'],approximate_feed_kg_s=x['gross_kg_s'],central_incident_RF_W=x['mechanisms']['RF_central']['required_target_W'],primary_kinetic_W=x['primary_kinetic_W'],return_kinetic_W=x['return_kinetic_W']) for x in rows],status='conditional design screens, no demonstrated active-lift operating point',S=dict(thrust_N=CAP['local']['thrust_N'],
                panel_count=panels,control_W_per_panel=A['control_panel_W'],full_control_DC_W=panels*A['control_panel_W'],
                assumed_control_range_DC_W=[panels*.1,panels*10],nominal_external_propulsive_W=0,
                local_PV_area_m2_per_panel=A['control_panel_W']/(.2*L/(4*math.pi*(CAP['radius_AU']*AU)**2)),
                central_station_required=False), targets=rows,full_shell_feed_ceiling_kg_s=ENG['full_shell_supply_bound']['value'],
                v3_supply_limited_acceleration_m_s2=ENG['supply_limited']['acceleration']['value'],
                specific_lift_work_J_kg=ENG['specific_lift_work']['value'],full_belt_collected_W=full_sun,
                representative_collected_W_per_element=per,routes=dict(station_receiver_DC_per_collected_W=service,
                optical_gateway_RF_at_column_per_collected_W=incident,dedicated_native_RF_per_collected_W=rp['eta_chain'],
                dedicated_native_RF_status='v3 trial separate payload, no installed element/BOM',requested_optical_target_per_collected_W=tx*live*eff_opt),
                capacity_if_dedicated=dict(station_DC_W=full_sun*service,RF_W=full_sun*incident,direct_optical_target_W=full_sun*tx*live*eff_opt,
                native_RF_sensitivity_W=full_sun*rp['eta_chain']), station=dict(hotel_range_W=[1e18,1e20],hotel_planning_W=hotel,
                hotel_receiver=receiver(hotel),legacy_peak_receiver=receiver(peak),faults=ENG['faults'],
                reference_peak_external_DC_W=peak,peak_source='engine v0 legacy return allowance, separate from target-specific reserves',
                max_reserve_as_DC_by_target=[x['spare_kinetic_W']/A['reserve_drive_efficiency'] for x in rows],
                receiver_parasitic='Heat ledger assumes shaded optics and an effective cold sink, independent radiator support and no transport loss.'),
                engine_v0_demands=[dict(target_W=w,optical_dedicated_elements=math.ceil(w/(per*tx*live*eff_opt)),
                optical_gateway_RF_elements=math.ceil(w/(per*incident)),EM_receiver_elements=math.ceil(w/(per*service))) for w in (1e24,1e25,4e25)])
