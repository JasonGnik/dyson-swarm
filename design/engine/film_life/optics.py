"""Case S finite-Sun re-trace with independently variable face IR emissivities."""
import sys
from pathlib import Path
import numpy as np
from scipy.stats import qmc

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'sim'))
import statite_cap as cap


def trace_cases(p, seed=6, selected=None):
    k, cfg = p['constants'], p['statite']
    samples = qmc.Sobol(d=7, scramble=True, seed=seed).random_base2(19)
    rim=np.deg2rad(cfg['max_rim_deg'])
    radius=cfg['radius_AU']*k['AU_m']
    bare=k['L_sun_W']/(4*np.pi*radius**2)
    gravity=k['GM_sun_m3_s2']/radius**2
    bins=64
    edges=np.linspace(np.cos(rim),1,bins+1)
    first=1-(1-edges[0])*samples[:,0]
    second=1-(1-edges[0])*samples[:,5]
    phi=2*np.pi*samples[:,6]
    length=np.sqrt(2*np.maximum(1e-30,1-first*second-
                      np.sqrt((1-first**2)*(1-second**2))*np.cos(phi)))
    direction_z=(second-first)/length
    emitter=cap.ring_index(first,edges[0],bins)
    receiver=cap.ring_index(second,edges[0],bins)
    counts=np.bincount(receiver)
    fill0=(cfg['side_m']/cfg['slot_pitch_m'])**2
    cases=[('baseline',.90,.225,.225,2.,fill0), ('absorbing_87',.87,.225,.225,2.,fill0),
           ('absorbing_85',.85,.225,.225,2.,fill0), ('restore_area_times_R',.85,.225,.225,2.,fill0*.90/.85),
           ('larger_slope',.90,.225,.225,3.,fill0), ('bare_shiny_metal',.90,.02,.02,2.,fill0),
           ('protected_metal_target',.90,.03,.42,2.,fill0), ('protected_metal_aged',.87,.03,.42,2.,fill0),
           ('protected_offset_fresh',.90,.03,.42,3.,fill0), ('protected_offset_aged',.87,.03,.42,3.,fill0)]
    if selected is not None:
        cases=[row for row in cases if row[0] in selected]
    rows={}
    for slope in sorted({r[4] for r in cases}):
        rays=cap.trace(samples,k['R_sun_m']/radius,rim,slope/1000,cfg['pointing_sigma_mrad']/1000,bins)
        for key,rho,ei,eo,_,fill in (r for r in cases if r[4]==slope):
            f=fill*(1-edges[0])/2
            area=4*np.pi*radius**2*f
            alpha=1-rho
            light=cap.optical_balance(rays,bins,k['L_sun_W'],rho,alpha,f,k['c_m_s'],True)
            illum=light['illumination']
            absorbed=alpha*bare*illum
            eps=ei+eo
            # H = f <J_front>. B is blackbody exitance, J includes reflected IR.
            H=f*(ei/eps)*absorbed.mean()/(1-f*(1-ei+ei**2/eps))
            B=(absorbed+ei*H)/eps
            inner=ei*B+(1-ei)*H
            outer=eo*B
            assert np.isclose(f*inner.mean(),H)
            assert np.allclose(inner+outer-H,absorbed)
            temp=(B/k['sigma_SB'])**.25
            incoming=f*np.bincount(receiver,weights=inner[emitter]*length/2)/counts
            ir_pressure=((2/3)*(inner-outer)+incoming)/k['c_m_s']
            loading=(light['force_factor']*bare/k['c_m_s']+ir_pressure)/gravity*1000
            escaped_ir_pz=(2/3)*np.mean((outer[emitter]-inner[emitter])*first)-f*np.mean(inner[emitter]*direction_z)
            thrust=light['solar_plus_specular_thrust_N']-area*escaped_ir_pz/k['c_m_s']
            earth=cap.direct_brightening(light['brightness'],k['R_sun_m']/k['AU_m'],0)
            earth_ir=sum(cap.earth_cap_ir(inner,outer,edges,cfg['radius_AU'],fill,bare*cfg['radius_AU']**2).values())
            bare_pressure=bare/k['c_m_s']*(1+rho+(2/3)*alpha*(ei-eo)/eps)
            rows[key]=dict(R_spec=rho, absorptance=alpha, front_eps=ei, back_eps=eo, slope_mrad=slope,
                fill=fill, area_m2=area, ring_illum_min_mean_max=[illum.min(),illum.mean(),illum.max()],
                temperature_min_max_K=[temp.min(),temp.max()], thrust_N=thrust, earth_direct_ratio=earth,
                earth_IR_ratio=earth_ir, shade_block_fraction=1-(1-earth_ir)/earth,
                loading_min_mean_max_g_m2=[loading.min(),loading.mean(),loading.max()],
                full_cap_supported_mass_kg=area*loading.mean()/1000,
                trimmed_bare_loading_g_m2=bare_pressure/gravity*1000*(1-cfg['radial_force_trim_fraction']))
    return rows
