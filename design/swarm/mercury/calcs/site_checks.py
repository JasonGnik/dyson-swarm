"""Passive dormancy and site stress cases (synthetic horizon, no survey)."""
import math
from pathlib import Path
import sys
import numpy as np
from scipy.integrate import solve_ivp
from scipy.constants import physical_constants

BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE.parent/"calcs"))
from swarm_common import C, Q_, load_params

def assess(params):
    c,f=params["civil"],params["factory"]
    capacity=Q_(c["local_thermal_store_kg_per_cell"],"kg")*Q_(c["storage_heat_capacity_J_kg_K"],"J/kg/K")
    sigma=C.sigma_SB.to("W/m^2/K^4").magnitude
    T0,Tenv=c["startup_K"],c["ground_K"]
    def soak(mult, days=88):
        def loss(_,state):
            T=state[0]
            rad=c["blanket_effective_emissivity"]*c["vault_external_area_m2"]*sigma*(T**4-Tenv**4)
            cond=c["effective_conductance_W_K"]*(T-Tenv)
            return [-mult*(rad+cond)/capacity.to("J/K").magnitude]
        sol=solve_ivp(loss,(0,days*86400),[T0],rtol=1e-9,atol=1e-7)
        return float(sol.y[0,-1])
    warm,cold=soak(1),soak(2)
    r=f["cap_radius_m"]
    # Equatorial angular rate is a mean, near perihelion apparent Sun may reverse.
    lat=89
    az=np.linspace(0,2*math.pi,176*24,endpoint=False)
    elev=np.arcsin(math.cos(math.radians(lat))*np.cos(az))
    def ridge(horizon):
        light=elev>math.radians(horizon)
        count=longest=0
        for lit in np.tile(light,2):
            count=0 if lit else count+1
            longest=max(count,longest)
        return dict(horizon_deg=horizon,sun_center_visible_fraction=float(np.mean(light)),longest_contiguous_dark_days=longest/24)
    # Approximate vacuum sidewalls plus sky thermal equilibrium on the PV gimbal.
    def array_T(flux,eff):
        return ((.87-eff)*flux/(1.55*sigma)+.15*200**4)**.25
    # Faraday lower bound for aluminium production at the common-ore limit.
    al_kg_h=2*f["mre_feed_kg_h_per_vessel"]*params["feed_mass_fractions"]["Al"]*params["recovery"]["Al"]
    current=(Q_(al_kg_h,"kg/hour")/Q_(0.0269815,"kg/mol")*3*Q_(physical_constants["Faraday constant"][0],"C/mol")).to("A")
    return dict(single_enclosure_store_K_after_88d=warm,doubled_leak_K_after_88d=cold, doubled_leak_K_after_112d=soak(2,112),minimum_unpowered_vault_K=c["cold_floor_K"],
                energy_reload_after_88d_GJ=(capacity*Q_(T0-warm,"K")).to("GJ").magnitude,
                full_charge_from_100K_GJ=(capacity*Q_(T0-Tenv,"K")).to("GJ").magnitude,
                ridge_horizon_sweep=[ridge(h) for h in [-.4,0,.4]],equator_terminator_mean_m_s=2*math.pi*r/(176*86400),
                latitude_89_terminator_mean_m_s=2*math.pi*r*math.cos(math.radians(lat))/(176*86400),
                sun_limited_panel_loaded_K=array_T(2800,.20),sun_limited_panel_open_K=array_T(2800,0),
                perihelion_normal_panel_open_K=array_T((C.L_sun/(4*math.pi*(.3075*C.AU)**2)).to("W/m^2").magnitude,0),
                Al_at_nameplate_kg_h=al_kg_h,Al_only_ideal_current_A=current.magnitude,
                Al_only_current_A_if_70pct_faradic=current.magnitude/.70)
