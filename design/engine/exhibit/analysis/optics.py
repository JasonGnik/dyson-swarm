"""Replay the released finite-disk / two-face IR solution at the published trim angles."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
sys.path.insert(0,str(V5/'calcs'))
from transport import state, trace, Design, geometry, FLUX, R, GM, L, C, P, FILL
from observer import observe
import numpy as np
from math import sqrt, sin, cos, radians
from dataclasses import replace

def calculate():
    ref=read(V5/'out/cap_v5.json')
    cases={}; flows={}
    for age,key in [('fresh','polar'),('aged','aged')]:
        c=ref[key];rings=c['rings_rim_to_pole']
        d=Design(**c['input']); cmd=np.radians(rings['vane_deg'])
        s=state(d,cmd,19,1127,192)
        lo,z,h,_,_=geometry(d,len(cmd))
        area=2*np.pi*R**2*(1-lo)*FILL
        e=observe(d,cmd,s,0.,1.,nz=1024,naz=512)
        grid=c['earth_latitude_radius_grid']
        shade=[(row['direct_over_bare']+row['cap_ir_over_bare']-1)/row['direct_over_bare'] for row in grid]
        pos=np.array(rings['plus_stop_over_bare']);neg=np.array(rings['minus_stop_over_bare'])
        op=trace(d,cmd,19,1127)
        caught,in_z,escaped,escape_z,return_z,returned=op['out']@s['sol']['lum']
        eq=s['load']*1000
        ir=s['ir']; fixed,vane=ir['temperatures']
        cases[age]=dict(thrust_N=s['force'],mass_supported_kg=area*np.mean(s['load'])*.001,
            physical_tile_equivalents=area/1e6,footprint_area_m2=area,coated_area_m2=area*d.aperture,
            equilibrium_tile_kg_min_max=[min(eq),max(eq)],min_steering_reserve=min(2*np.minimum(pos,-neg)/(pos-neg)),
            peak_K=float(ir['temperatures'].max()),film_K=[min(fixed),max(fixed)],vane_K=[min(vane),max(vane)],
            front_back_emissivity=list(d.eps),earth_equatorial=e,shade_fraction_range=[min(shade),max(shade)],
            earth_grid=grid,ring_order='rim to pole',rings=dict(cos_colatitude=list(z),equilibrium_tile_kg=eq.tolist(),
            fixed_film_K=fixed.tolist(),steering_film_K=vane.tolist(),vane_deg=rings['vane_deg'],
            collective_reserve=(2*np.minimum(pos,-neg)/(pos-neg)).tolist()))
        flows[age]=dict(incident_intercepted_W=caught*L,reflected_escaping_W=escaped*L,
            intercepted_axial_momentum_N=in_z*L/C,escaped_reflection_axial_momentum_N=escape_z*L/C,
            solar_contribution_N=s['sol']['solar_force']*L/C,thermal_contribution_N=ir['force']*L/C,
            net_north_N=s['force'],solar_recoil_correction_N=(s['sol']['solar_force']-in_z+escape_z)*L/C,
            direct_escape_fraction_L=s['sol']['direct'],reflected_escape_fraction_L=escaped,
            infrared_escape_fraction_L=ir['escape'],ring_pressure_Pa=(eq*GM/R**2/1e6).tolist(),
            ring_gravity_force_N=(eq*GM/R**2).tolist(),temperature_model='Front and back share the temperature of each thin facet. Their emitted powers differ.')
    # One central ray at the centre of the rim-most ring. World (outward equatorial, east, north).
    mu=cases['fresh']['rings']['cos_colatitude'][0];h=sqrt(1-mu*mu)
    radial=np.array([h,0,mu]);poleward=np.array([-mu,0,h]);east=np.array([0,1,0])
    rays=[]
    for sign in (-1,1):
        n=radial+np.tan(radians(P['selected_rim_bias_deg'])*h/sin(radians(P['rim_deg'])))*poleward+sign*np.tan(radians(P['selected_pair_deg']))*east
        n/=np.linalg.norm(n);out=radial-2*(n@radial)*n
        rays.append(dict(incident=radial.tolist(),normal=n.tolist(),reflected=out.tolist()))
    publish(EXPORT/'photon_flow.json',dict(axis='+Z solar rotation north',units='signed axial momentum rate in N; positive north',cases=flows,
        rays=rays,ray_basis='Two illustrative central rays on fixed facets in the rim-most ring. Integrated momenta use finite-disk transport.',
        gravity_m_s2=GM/R**2,bare_flux_W_m2=FLUX,condition='At each ring, supported kg/m² = outward radial pressure in Pa divided by solar gravity in m/s². Ballast must close the actual force balance. Solar gravity on the cap transmits a northward reaction to the Sun.'))
    publish(EXPORT/'optical_cases.json',cases)
if __name__=='__main__':calculate()
