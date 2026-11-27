"""Conservative angular exclusion for the core of the specular distribution.
Integrate no flux into a planet unless there is angular overlap. An overlap only
identifies a ray-trace requirement, it cannot establish a planet's received flux.
"""
from planet_screen import a,e,inc,node,per,NAMES,MISSION
from transport import np,Design,RS,R,AU,geometry,normals
from study import ROOT,dump,json

def screen(case,axis):
    d=Design(**case['input'])
    angles=np.deg2rad(case['rings_rim_to_pole']['vane_deg'])
    n=len(angles)
    norm=normals(d,angles)
    lo,*_=geometry(d,n)
    edges=np.arccos(np.linspace(lo,1,n+1))
    # Exact extrema of A*cos(colatitude)+B*sin(colatitude) on each ring.
    def max_abs_lat_margin(A,B,far):
        # Near cap starts north; forward escaping rays on the far side start south.
        sign=-1 if far else 1
        A=A*sign
        B=B*sign
        f0=A*np.cos(edges[:-1])+B*np.sin(edges[:-1])
        f1=A*np.cos(edges[1:])+B*np.sin(edges[1:])
        minimum=np.minimum(f0,f1)
        stationary=np.mod(np.arctan2(B,A)+np.pi,2*np.pi)
        minimum=np.where((stationary>=edges[1:])&(stationary<=edges[:-1]),-np.hypot(A,B),minimum)
        return np.arcsin(np.clip(minimum.min(axis=-1),-1,1))
    error=np.arcsin(RS/R)+2*6*np.hypot(d.slope,.1)*.001
    result={}
    for name,r,exc,tilt,omega in zip(NAMES,a,e,inc,node):
        i,om=np.deg2rad([tilt,omega])
        pole=[np.sin(i)*np.sin(om),-np.sin(i)*np.cos(om),np.cos(i)]
        latitude=np.arccos(np.clip(abs(axis@pole),0,1))
        ds=np.linspace(r*(1-exc)*AU/R,r*(1+exc)*AU/R,33)
        core_gap=np.pi
        for nr,nt,ne in norm:
            rr,rt=1-2*nr**2,-2*nr*nt
            beta=np.arccos(-rr).max()
            # The angular map to an intersection sphere stretches changes of polar
            # angle by |1 +/- ratio cos(beta)/sqrt(1-ratio² sin²(beta))|;
            # the azimuthal stretch is bounded by the same upper envelope.
            ratio=1/ds[0]
            amplify=1+ratio/np.sqrt(1-(ratio*np.sin(beta+error))**2)
            radius_pad=np.max(abs(np.diff(np.arcsin(np.sin(beta)/ds))))
            for D in ds:
                root=np.sqrt(rr**2+D**2-1)
                for sign in ([1,-1] if D<1 else [1]):
                    t=-rr+sign*root
                    lower=max_abs_lat_margin((1+t*rr)/D,t*rt/D,sign>0)
                    core_gap=min(core_gap,lower-amplify*error-radius_pad-latitude)
        # For an inconclusive all-periapse screen test the actual J2000 periapse.
        coupled=None
        if core_gap<=0:
            count=2048
            f=np.arange(count)*2*np.pi/count
            arg=f+np.deg2rad(per[NAMES.index(name)]-omega)
            direction=np.column_stack((np.cos(om)*np.cos(arg)-np.sin(om)*np.sin(arg)*np.cos(i),
                np.sin(om)*np.cos(arg)+np.cos(om)*np.sin(arg)*np.cos(i),np.sin(arg)*np.sin(i)))
            obs_lat=np.arcsin(direction@axis)
            D=r*(1-exc**2)*AU/R/(1+exc*np.cos(f))
            coupled=np.pi
            for nr,nt,ne in norm:
                rr,rt=1-2*nr**2,-2*nr*nt
                beta=np.arccos(-rr).max()
                ratio=1/ds[0]
                amplify=1+ratio/np.sqrt(1-(ratio*np.sin(beta+error))**2)
                # Between adjacent anomaly samples |d(1/D)/df| <= e/[a(1-e²)].
                pad=(1+exc*R/(r*AU*(1-exc**2))*np.sin(beta)/np.sqrt(1-(ratio*np.sin(beta))**2))*np.pi/count
                for sign in ([1,-1] if D[0]<1 else [1]):
                    t=-rr+sign*np.sqrt(rr**2+D[:,None]**2-1)
                    lower=max_abs_lat_margin((1+t*rr)/D[:,None],t*rt/D[:,None],sign>0)
                    coupled=min(coupled,(lower+sign*obs_lat).min()-amplify*error-pad)
        result[name]=dict(J2000_phase_coupled_gap_deg=None if coupled is None else np.rad2deg(coupled),
              orbit_latitude_limit_deg=np.rad2deg(latitude),
              core_clearance_lower_deg=np.rad2deg(core_gap),core_excluded=bool(core_gap>0))
    return result

if __name__=='__main__':
    study=json.loads((ROOT/'out/optical_study.json').read_text())
    gravity=json.loads((ROOT/'out/distributed_gravity.json').read_text())
    spin=np.array(gravity['spin_axis'])
    c=study['cases']
    cases={label:screen(c[key],axis) for label,key,axis in [
        ('ecliptic_fresh','fresh',np.array([0,0,1])),('solar_spin_fresh','fresh',spin),
        ('solar_spin_aged','aged',spin),('mission_push','narrow_fresh',MISSION),
        ('mission_brake','narrow_fresh',-MISSION)]}
    cases['solar_spin_sparse_one_leaf']=screen(study['facet_trade']['one_meridional_leaf_sparse'],spin)
    for label,key,axis in [('previous_35deg_mission','legacy_narrow_protected',MISSION),
               ('previous_sparse_bias','larger_bias_one_leaf_sparse',spin),
               ('solar_spin_aged_one_leaf','one_meridional_leaf_aged',spin)]:
        cases[label]=screen(study['facet_trade'][key],axis)
    cases['mission_aged']=screen(c['narrow_aged'],MISSION)
    dump('glint.json',dict(cases=cases,normal_error_radius_sigma=6,gaussian_number_fraction_outside=np.exp(-18.),
        limits='Finite-disk, two-body J2000 osculating orbital planes and full perihelion/aphelion intervals. Tail power density and diffuse scatter unqualified.'))
