"""Two-leg secular screening on the actual polar axis using the reviewed v5 solver."""
from pathlib import Path
import sys
import numpy as np
from scipy.linalg import block_diag
import ladder as l

def screen(design):
    sys.path.insert(0,str(l.ROOT/'design/engine/cap_v5/calcs'))
    import planet_screen as ll
    A,B=ll.matrices()
    cases={k:design[k]['live'] for k in ('electric','helium_ideal')}
    cases.update({k:design[k]['mission'] for k in ('loaded_parallel_ceiling','packed_polar_case')})
    result={}
    for key,m in cases.items():
        # Apply F to the Sun; the planets respond gravitationally. The quoted
        # duration already includes planetary inertia in barycentre translation.
        axis=-np.array(design['control']['outward_axis_ecliptic'])
        command=axis*m['thrust_N']/l.M
        duration=m['clock_Myr']/2
        cases_out={}
        for name,g,s in [('nominal',None,None),
                         ('tuned',[.673021,3.087951,4.257452,5.59,7.452,17.368,17.916,28.245],
                          [-26.347855,-18.850,-17.755,-7.05,-5.59,-2.9925259,-.691736,0])]:
            system=block_diag(ll.tune(A,g),ll.tune(B,s))
            forced=ll.Y0.copy(); free=ll.Y0.copy(); peaks=np.zeros(16); coarse=np.zeros(16)
            for direction in [command,-command]:
                x=ll.propagate(ll.generator(system,direction),forced,duration,.00025)
                reference=ll.propagate(ll.generator(system,np.zeros(3)),free,duration,.00025)
                delta=np.abs(x[:,:16]-reference[:,:16]);peaks=np.maximum(peaks,delta.max(axis=0))
                coarse=np.maximum(coarse,delta[::2].max(axis=0))
                forced,free=x[-1],reference[-1]
            cases_out[name]=dict(peak_delta_e=peaks[:8].tolist(),peak_plane_change_deg=np.rad2deg(peaks[8:]).tolist(),
                endpoint_delta_e=np.abs(forced[:8]-free[:8]).tolist(),
                largest_e_peak_refinement=float(max(peaks[:8]-coarse[:8])),
                largest_plane_peak_refinement_deg=float(np.rad2deg(max(peaks[8:]-coarse[8:]))),
                within_nominal_tolerances=bool(max(peaks[:8])<=.01 and max(np.rad2deg(peaks[8:]))<=1),
                within_30pct_margin=bool(max(peaks[:8])<=.007 and max(np.rad2deg(peaks[8:]))<=.7))
        result[key]=cases_out
    return dict(source='design/engine/cap_v5/calcs/planet_screen.py, matrices, generator and propagate; J2000, present solar mass and both force legs',
                source_sha256=l.sha(l.ROOT/'design/engine/cap_v5/calcs/planet_screen.py'),
                planets=ll.NAMES,maximum_peak_sample_spacing_yr=250,
                scope='Linear secular differences from an unforced twin. Initial epoch and bearing fixed. Omits nonlinear dynamics, evolving mass, local hardware gravity, plume drag and climate.',cases=result)
if __name__=='__main__':
    data=screen(l.read(l.EXPORT/'caplan_design.json'))
    l.save('planetary_screen.json',data)
    for k,variants in data['cases'].items():
        print(k,[(v,max(row['peak_delta_e']),row['peak_delta_e'][-1],max(row['peak_plane_change_deg'])) for v,row in variants.items()])
