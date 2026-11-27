"""Conservative two-temperature dispatch; trace every sample at simultaneous boundary conditions."""
import math
import numpy as np
from r2_io import *
from r2_host import host

def generator(col):
    return dict(area=col['area_m2'],kg=col['mass_kg'],rated=col['P_electric_W'],
        eta=min(.25,col['P_electric_W']/col['P_sun_intercepted_W']),alpha=.86,eps_front=.75,eps_back=.80,
        max_front=413.,max_open=447.,hotel=1500.,source_bus=1000.)
def common_case(g,h,r,row,cap,mode,ang,failed_wing=False):
    stressed=mode in ['combined','wing_jam','blackout']
    gain=row['solar_multiplier'] if cap else 1.
    if mode=='combined':gain=max(gain,1.65)
    beam=SOL/r**2*gain*row.get('sunlit',1.)
    area=g['area'];board=h['load_design_W'];rad_area=h['radiator_planform_m2'];er=h['radiator_emissivity']
    mutual=.12 if stressed else .035
    # Reciprocal rack-to-blanket view on two radiator faces. Additional wing self-view
    # is a separate escape reduction; neighboring wings assumed at approximately equal T.
    wing_user=min(.3,mutual*rad_area/area)
    loss=.10 if stressed else .025
    faces=row['angle_wing_IR'][str(ang)] if cap else [[0.,0.],[0.,0.]]
    ir=max(sum(ep*i for ep,i in zip([g['eps_front'],g['eps_back']],x)) for x in faces)
    ir+=row.get('extra_wing_absorbed_W_m2',0.)
    if mode=='combined' and cap:
        ir=max(ir,(g['eps_front']+g['eps_back'])*236.3/2)
    # Independent solar-aspect control: for a jam, one of four wings is permanently normal.
    angles=[ang,0] if failed_wing else [ang]
    active=.75 if failed_wing else 1.
    projected=math.cos(math.radians(ang))*active
    available=min(g['rated'],beam*area*projected*g['eta'])*(.75 if failed_wing and beam*area*projected*g['eta']>g['rated'] else 1)
    if mode=='blackout':available=0.
    def root_draw(load):
        end=(load/h['converter_eta']+h['network_aux_W'])
        # Exact smaller root of P_received = P_source - R(P_source/V)^2
        k=h['root_resistance_ohm']/h['root_voltage_V']**2
        return 2*end/(1+math.sqrt(max(0.,1-4*k*end)))
    load=min(board,max(0,(available-g['hotel']-h['network_aux_W'])*h['converter_eta']*.998))
    reject=0.; temps=[0.]; open_T=0.;skin=320.; heat_to_rack=0.
    for _ in range(5):
        drawn=min(available,root_draw(load)+g['hotel']) if load>0 else min(available,g['hotel'])
        em=g['eps_front']+g['eps_back']
        def temp(tilt,extract):
            solar=beam*math.cos(math.radians(tilt))*g['alpha']
            emit=solar+ir+em*wing_user*SIGMA*skin**4-extract
            return (max(0.,emit)/(SIGMA*em*(1-loss)))**.25
        temps=[temp(tilt,drawn/(area*active) if j==0 else 0.) for j,tilt in enumerate(angles)]
        open_T=max(temp(tilt,0.) for tilt in angles)
        # Edge-on radiator solar leakage includes mean finite disk + attitude error.
        edge=beam*h['radiator_SW_alpha']*(math.sin(math.radians(1 if stressed else .25))+2/(3*math.pi)*2*.004651/r)
        cap_ir=sum(row['edge_on_user_IR_W_m2'])*er if cap else 0.
        heat_to_rack=row.get('extra_rack_absorbed_W_m2',0.)+edge+cap_ir+2*er*SIGMA*mutual*max(temps)**4
        emitted=2*er*SIGMA*320**4*(1-(.10 if stressed else .025))
        reject=max(0.,(emitted-heat_to_rack)*rad_area)
        load=min(load,max(0,(reject-h['network_aux_W'])*h['converter_eta']))
    active_junction=320+load/(h['drawers']*4)*h['assumed_card_to_sheet_K_W']
    thermal_ok=(temps[0]<=g['max_front'] and open_T<=g['max_open'] and active_junction<=h['active_card_limit_K'] and (not failed_wing or temps[-1]<=g['max_open']))
    if not thermal_ok or mode=='blackout' or available<root_draw(0)+g['hotel']:load=0.
    D=root_draw(load) if load else 0.
    gen=D+min(available,g['hotel'])
    wire_loss=D**2*h['root_resistance_ohm']/h['root_voltage_V']**2
    fraction=active*math.cos(math.radians(ang))+(1-active)
    return dict(load_W=load,cant_deg=ang,rack_rejection_capacity_W=reject,generator_bus_generation_W=gen,
       source_hotel_W=gen-D,feeder_heat_W=wire_loss,converter_heat_W=max(0.,D-wire_loss-load-(h['network_aux_W'] if load else 0)),
       network_W=h['network_aux_W'] if load else 0.,solar_incident_W=beam*area*fraction,
       absorbed_external_rack_W=heat_to_rack*rad_area,wing_absorbed_IR_W=ir*area,wing_loaded_K=max(temps),open_K=open_T,
       junction_K=active_junction,qualified_under_trial=bool(thermal_ok),available_DC_W=available,
       curtailed_electrical_capability_W=max(0,available-gen),spare_rejection_W=reject-(D-wire_loss),
       energy_residual_W=gen-(gen-D+wire_loss+max(0.,D-wire_loss-load-(h['network_aux_W'] if load else 0))+(h['network_aux_W'] if load else 0)+load))
def run():
    col=peer('collector/out/element.json')
    g=generator(col);h=host();light=read(HERE/'out/photon_transport.json')
    cases=[]; detail=[]
    for r in params()['study_radii_AU']:
        hist=light['history'][str(r)]
        for cap in (False,True):
            for mode in ('normal','combined','wing_jam','blackout'):
                samples=[]
                # Cap-off irradiance is phase-independent under this circular, unobstructed sky.
                for row in (hist if cap else hist[:1]):
                    if mode=='blackout': angles=[0]
                    else: angles=range(0,81,5)
                    choices=[common_case(g,h,r,row,cap,mode,a,mode=='wing_jam') for a in angles]
                    # Prefer the most feathered solution meeting full demand with >=10% DC margin.
                    def merit(v):
                        return (v['load_W']>=.99999*h['load_design_W'] and v['available_DC_W']>=1.10*v['generator_bus_generation_W'],
                                round(v['load_W']),v['cant_deg'])
                    v=max(choices,key=merit)
                    samples.append(v)
                    if mode=='normal':detail.append(dict(r_AU=r,cap=cap,phase=row['phase_deg'],**v))
                cases.append(dict(r_AU=r,cap=cap,mode=mode,mean_user_W=float(np.mean([v['load_W'] for v in samples])),
                    min_user_W=min(v['load_W'] for v in samples),max_user_W=max(v['load_W'] for v in samples),
                    zero_fraction=sum(v['load_W']==0 for v in samples)/len(samples),
                    max_loaded_K=max(v['wing_loaded_K'] for v in samples),max_open_K=max(v['open_K'] for v in samples),
                    cant_range_deg=[min(v['cant_deg'] for v in samples),max(v['cant_deg'] for v in samples)],
                    mean_projected_area_m2=g['area']*sum(math.cos(math.radians(v['cant_deg'])) for v in samples)/len(samples),
                    minimum_rack_capacity_W=min(v['rack_rejection_capacity_W'] for v in samples),
                    maximum_DC_residual_W=max(abs(v['energy_residual_W']) for v in samples)))
    put('thermal',dict(generator=g,host_mass_kg=h['mass_kg'],case_definitions={
        'normal':'nominal tracking, 3.5% wing-to-rack hot view, 2.5% blocked cold view',
        'combined':'simultaneous 1.65x direct, 10% lost cold view, 12% hot rack view, one-degree radiator error, and cap-mode minimum 236.3 W/m² aggregated background on wing faces',
        'wing_jam':'one normal-open quarter, three active quarters, degraded views, actual directional sunlight',
        'blackout':'all wings normal and open, no load credit. Stored heat/time and passive safe release not proven'},
        phase_samples=detail,cases=cases,component_assumptions='ARCH envelope, EOL bus efficiency taken from selected COL intercepted power. Thermal constants and pointing assumptions are study parameters. A single selected load has a 100 kW acceptance. Failure cases carry no assumed statistical frequency.'))
if __name__=='__main__':run()
