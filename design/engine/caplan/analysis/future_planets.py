"""Two-leg, eight-planet response, including a differential mass-loss sensitivity."""
import sys
import numpy as np
from scipy.linalg import block_diag
import ladder as l
from future import A, EX, save
import schedule


def screen(case):
    sys.path.insert(0,str(l.ROOT/'design/engine/cap_v5/calcs'))
    import planet_screen as ll
    a,b=ll.matrices()
    m=case['mission']
    axis=-np.array(l.read(A/'caplan_design.json')['control']['outward_axis_ecliptic'])
    total=m['clock_Myr']
    command=axis*m['thrust_N']/l.M
    rows={}
    for name,g,s in [('nominal',None,None),
                     ('tuned',[.673021,3.087951,4.257452,5.59,7.452,17.368,17.916,28.245],
                      [-26.347855,-18.850,-17.755,-7.05,-5.59,-2.9925259,-.691736,0])]:
        modes=block_diag(ll.tune(a,g),ll.tune(b,s))
        # For adiabatic a_orbit ~ 1/M, leading-order Laplace-Lagrange
        # frequencies scale as M. Test both free twins explicitly; the nominal
        # project screen isolates thrust, and the other also counts phase drift.
        forced=ll.Y0.copy()
        control=forced.copy()
        same_mass=forced.copy()
        trimmed=forced.copy()
        controlled_peaks=np.zeros(16)
        trim_peaks=np.zeros(8)
        peaks=np.zeros(16)
        phase=np.zeros(16)
        coarse=np.zeros(16)
        elapsed=0.
        events=m['acceleration_events_SI']
        legs=[(acc/schedule.CAP,(stop-start)/l.MYR) for (start,acc),(stop,_) in zip(events,events[1:])]
        for leg,duration in [*legs,(0,2.)]:
            for _ in range(64):
                dt=duration/64
                mid=elapsed+dt/2
                nat=1-m['natural_loss_kg']/l.M*mid/total
                epoch=min(mid,total)*l.MYR
                relative=schedule.mass_ratio(epoch,events,m['mass_decay_k_s'],m['background_b'])
                spent_system=m['inertial_mass_kg']*(1-relative)-m['natural_loss_kg']*epoch/m['arrival_s']
                fraction=spent_system/m['mission_loss_kg']
                mass=nat-case['climate']['engine_solar_mass_loss_fraction']*fraction
                runs=[]
                for state,ratio,drive in [(forced,mass,command*leg/mass),(same_mass,mass,0*axis),
                                          (control,nat,0*axis)]:
                    # v_circ scales as M. Common mass-feedback force per solar
                    # mass stays nearly constant; correction below 1e-6 relative.
                    runs.append(ll.propagate(ll.generator(modes*ratio,drive),state,dt,.00025))
                x,y,z=runs
                de=np.abs(x[:,:16]-y[:,:16])
                peaks=np.maximum(peaks,de.max(axis=0))
                coarse=np.maximum(coarse,de[::2].max(axis=0))
                phase=np.maximum(phase,np.abs(x[:,:16]-z[:,:16]).max(axis=0))
                forced,same_mass,control=x[-1],y[-1],z[-1]
                # Compress each orbit relative to the passively expanding orbit.
                # With a/a_free = (M/M_free)^(-1/3), Newtonian secular rates
                # scale as 1/sqrt(M*a^3) and retain their unforced common factor.
                ratio=mass/nat
                # Include differential 1PN apsidal precession and Jupiter's
                # depletion in the residual trim budget. The diagonal degrees
                # of freedom in the tuned calibration retain the same baseline.
                jloss=-case['fuel_supply']['Jovian_D_mission_kg']/1.898e27*fraction
                da=np.zeros((8,8))
                db=np.zeros((8,8))
                for i in range(8):
                    if i!=4:
                        da[i,4]=a[i,4]*jloss
                        db[i,4]=b[i,4]*jloss
                        da[i,i]=db[i,4]
                        db[i,i]=-db[i,4]
                precession=3*ll.v**3/(l.C**2*ll.a*l.AU*(1-ll.e**2))*l.MYR
                da+=np.diag(precession*(ratio**(7/3)-1))
                perturb=block_diag(da,db)
                corrected=ll.generator(modes*nat+.02*perturb,command*leg/ratio**(2/3))
                hist=ll.propagate(corrected,trimmed,dt,.00025)
                controlled_peaks=np.maximum(controlled_peaks,np.abs(hist[:,:16]-z[:,:16]).max(axis=0))
                # Peak radial and normal sinusoidal acceleration needed for the
                # vector correction. Factor of two is the orbit mean of sin^2;
                # sum magnitudes gives a conservative actuator envelope.
                rates=np.abs(hist[:,:16]@perturb.T).max(axis=0)*.98/l.MYR
                tangential=(case['climate']['engine_solar_mass_loss_fraction']/m['effective_full_rate_seconds']*abs(leg)*relative/3/mass) if leg else 0.
                trim_peaks=np.maximum(trim_peaks,ll.v*(tangential+2*(rates[:8]+rates[8:])))
                trimmed=hist[-1]
                elapsed+=dt
        def result(v):
            return dict(peak_delta_e=v[:8].tolist(),peak_plane_change_deg=np.rad2deg(v[8:]).tolist(),
                        Neptune_with_margin=bool(v[7]<=.007 and np.rad2deg(v[15])<=.7),
                        all_planets_with_margin=bool(max(v[:8])<=.007 and np.rad2deg(max(v[8:]))<=.7))
        limit=np.array([case['planetary_trim']['planets'][k]['rated_acceleration_m_s2'] for k in ll.NAMES])
        rows[name]=dict(with_orbital_trim=result(controlled_peaks),required_trim_m_s2=trim_peaks.tolist(),
                        trim_capacity_fraction=(trim_peaks/limit).tolist(),thrust_only=result(peaks),including_secular_phase_drift=result(phase),
                        eccentricity_sample_refinement=float(max(peaks[:8]-coarse[:8])))
    return dict(models=rows,planets=ll.NAMES,coast_after_cutoff_Myr=2,sample_spacing_max_yr=250,
                inputs=dict(acceleration_events_SI=events,engine_solar_loss_fraction=case['climate']['engine_solar_mass_loss_fraction'],
                            mass_decay_k_s=m['mass_decay_k_s'],Jovian_D_mission_kg=case['fuel_supply']['Jovian_D_mission_kg'],
                            trim_ratings_m_s2=limit.tolist()),
                assumed_e_limit=.01,assumed_plane_limit_deg=1.,operating_fraction=.7,
                source_sha256=l.sha(l.ROOT/'design/engine/cap_v5/calcs/planet_screen.py'),
                scope='Linear secular vectors. Approximate adiabatic mass scaling applied at 64 midpoints/leg. Tuned frequencies scaled together; Trim includes differential 1PN precession and Jovian isotope removal to first order. Encounters, nonlinear secular chaos and realizable tug control require follow-up.')


if __name__=='__main__':
    d=l.read(EX/'caplan_design.json')
    planets=l.read(A/'planetary_screen.json')
    for key in ('future','outflow_working'):
        planets[key]=screen(d[key])
    save('planetary_screen.json',planets)
    print(planets['future']['models'])
