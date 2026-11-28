"""Full-duration orbit envelope and analytic control and failure checks."""
import sys
import numpy as np
from scipy.linalg import block_diag
from active_control import (l,G,EX,NAMES,M0,SUN0,LOW,HIGH,ORBIT,ORBIT_E_BOUND,REFLEX_M,
                            ALPHA,FINAL,A,T,RAMP,DV,engineering,save)


def evaluate():
    sys.path.insert(0,str(l.ROOT/'design/engine/cap_v5/calcs'))
    import planet_screen as ll
    raw_a,raw_b=ll.matrices()
    ages=(T+2*l.MYR)/l.MYR
    modes={}
    for name,a,b in [('nominal',raw_a,raw_b),('tuned',
        ll.tune(raw_a,[.673021,3.087951,4.257452,5.59,7.452,17.368,17.916,28.245]),
        ll.tune(raw_b,[-26.347855,-18.850,-17.755,-7.05,-5.59,-2.9925259,-.691736,0]))]:
        gen=ll.generator(block_diag(a,b),np.zeros(3))
        free=ll.propagate(gen,ll.Y0,ages,.00005)
        m=np.max(abs(free[:,:8]),axis=0)
        modes[name]=dict(peak_twin_e=m.tolist(),fits_orbit_envelope=bool(np.all(m<ORBIT_E_BOUND)),
                         sample_refinement_delta=max(m-np.max(abs(free[::2,:8]),axis=0)))
    d=engineering()
    # Bound the difference of the target's osculating vectors and the unforced
    # orbit at every instant. The exact Newtonian feed-forward cancels secular
    # forcing. Local feedback is critically damped in each Cartesian component.
    vrock=np.sqrt(l.GM*(1+ORBIT_E_BOUND[:4])/LOW[:4])+100
    dreflex=(1/FINAL-1)*sum(M0[:4]*vrock)/SUN0+ALPHA*sum(M0[:4]*(HIGH[:4]+.02*l.AU))/SUN0
    steady=1.1e-5*A
    out={}
    for i,name in enumerate(NAMES):
        f=d['planets'][name]
        w=f['reference_feedback_omega_rad_s']
        s_sun=2*np.pi/l.YR
        dr=REFLEX_M+steady*(1/w**2+1/s_sun**2)
        dv=dreflex+ALPHA*HIGH[i]/3+2*steady*(1/w+1/s_sun)
        k=FINAL**(1/3)
        rmin,rmax=k*LOW[i],HIGH[i]
        v_lo=k*np.sqrt(l.GM*(1-ORBIT_E_BOUND[i])/HIGH[i])
        v_hi=np.sqrt(l.GM*(1+ORBIT_E_BOUND[i])/LOW[i])
        er=dr/rmin
        ev=dv/v_lo
        em=(1/FINAL-1)*M0[i]/SUN0 if i<4 else 0.
        eq=rmax*v_hi**2/(FINAL*l.GM)*(er*(1+ev)**2+2*ev+ev**2+em)+2*er/(1-er)
        eh=(er+ev+er*ev)*rmax*v_hi/(k**2*np.sqrt(l.GM*ORBIT[i]*(1-ORBIT_E_BOUND[i]**2)))
        # Binding energy -mu/2a, compared at equal scaled r/v. Use a
        # conservative maximum absolute error for an arbitrary true anomaly.
        energy=(v_hi**2*(2*ev+ev**2)/2+l.GM/rmin*(er/(1-er)+em))
        rel_energy=energy/(FINAL*l.GM/(2*rmax))
        out[name]=dict(bound_delta_e=eq,bound_plane_deg=np.rad2deg(np.arcsin(eh)),
            bound_fractional_a_change=1-k+(em+rel_energy)/(1-rel_energy),
            tracking_position_plus_reflex_m=dr,tracking_velocity_plus_scale_m_s=dv)
    return dict(duration_Myr=ages,literature_secular_matrices_sha256=l.sha(l.ROOT/'design/engine/cap_v5/calcs/planet_screen.py'),
        reference_e_envelope=ORBIT_E_BOUND.tolist(),modes=modes,planets=out,
        stellar_reflex_shift_bound_m=REFLEX_M,stellar_reflex_speed_bound_m_s=dreflex,
        persistent_error_m_s2=steady,e_limit=.007,plane_limit_deg=.7,
        scope='Cartesian inverse dynamics about an evolving untouched twin. Bounds assume the radial shells, specified non-saturation and bounded navigation/force error. Linear secular replay checks the unforced eccentricity envelope. Full nonlinear long-term ephemeris, close-encounter and multipole uncertainty remain separate.')


if __name__=='__main__':
    save('active_secular.json',evaluate())
