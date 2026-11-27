"""Transverse heat conduction in one half-pitch of a single emitting skin."""
import math
import numpy as np
from scipy.integrate import solve_bvp
from scipy.constants import Stefan_Boltzmann
from review import p, q, csvout, load

def area_flux(n, root, sink):
    c=p['cassette']
    pitch=c['side_m']/n
    width=c['channel_width_m']
    half=(pitch-width)/2
    x=np.linspace(0,half,51)
    radiation=lambda T:p['heat']['eps']*Stefan_Boltzmann*(T**4-sink**4)
    kA=c['face_conductivity_W_mK']*c['face_thickness_m']
    def ode(x,y):
        return np.array([y[1],radiation(y[0])/kA])
    sol=solve_bvp(ode,lambda left,right:[left[0]-root,right[1]],x,
                  np.array([np.full_like(x,root),np.zeros_like(x)]),tol=1e-5)
    assert sol.success
    # Energy via root conduction compared with integral over emitting strip.
    t,slope=sol.sol(np.linspace(0,half,501))
    fin=-kA*slope[0]
    integral=np.trapezoid(radiation(t),dx=half/(len(t)-1))
    assert math.isclose(integral,fin,abs_tol=0.0002,rel_tol=5e-6)
    effective=c['active_run_m']*n*(2*fin+width*radiation(root))
    return effective,float(t[-1])

def main():
    c=p['cassette']; h=p['heat']; rows=[]
    w=c['channel_width_m']-2*c['channel_wall_m']
    height=c['channel_height_m']-2*c['channel_wall_m']
    dia=2*w*height/(w+height)
    hours=load('mercury/out/mercury.json')['reference']['base_district']['productive_equivalent_h_yr']*h['operating_fraction']
    from review import transfer
    waste=h['surface_grid_MJ_kg']-transfer()['parking_cargo_energy_MJ_kg']
    for n in (c['initial_channels'],c['revised_channels']):
        for sink in h['temperatures_K']:
            # Linear longitudinal ROOT profile is an assumption. Simpson average across the 10 K span.
            T=h['face_K']; dt=c['coolant_drop_K']
            vals=[area_flux(n,k,sink) for k in (T-dt/2,T,T+dt/2)]
            heat=sum(i*v[0] for i,v in zip((1,4,1),vals))/6
            flow=max(0,heat)/(c['fluid_cp_J_kgK']*dt)
            v=flow/(n*c['fluid_density_kg_m3']*w*height)
            dp=(c['channel_darcy_f']*c['active_run_m']/dia+c['minor_loss_K'])*c['fluid_density_kg_m3']*v*v/2
            pump=dp*flow/(c['fluid_density_kg_m3']*c['pump_efficiency'])
            useful=max(0,heat-pump)*320
            # Pump electricity is additional to the 45 MJ/kg service in this incremental sensitivity.
            pump_frac=pump/heat if heat>0 else 0
            thermal_t=(q(useful,'W')*q(hours,'h')/q(waste,'MJ/kg')).m_as('metric_ton')
            grid_specific=h['surface_grid_MJ_kg']+waste*pump_frac/(1-pump_frac)
            power_t=(q(h['bus_MW'],'MW')*q(hours,'h')/q(grid_specific,'MJ/kg')).m_as('metric_ton')
            rows.append(dict(channels=n,sink_K=sink,cassette_signed_kW=heat/1000,
                 tip_at_cold_end_K=vals[0][1],flow_kg_s=flow,channel_drop_kPa=dp/1000,
                 panel_pump_W=pump,working_t_yr=min(thermal_t,power_t),
                 coolant_inventory_kg=c['fluid_density_kg_m3']*(n*w*height*c['active_run_m']+2*(c['inlet_bore_m']**2)*c['side_m'])))
    csvout('radiator_design.csv',rows)

if __name__=='__main__':
    main()
