"""First-order secular gravity of a static, axisymmetric cap on the planets.
Average Gauss vector equations over a Kepler ellipse, linearize about circular coplanar
orbits and add the direct cap force to the existing relative-acceleration generator.
"""
from planet_screen import (np,ROOT,json,AU,R,G,GM,MYR,a,gm,Y0,NAMES,MISSION,matrices,tune,
                           generator,block_diag,expm,dump)
from scipy.spatial.transform import Rotation

def field(case,axis,subrings,az):
    rings=case['rings_rim_to_pole']
    lo=np.cos(np.deg2rad(case['input']['rim']))
    density=np.repeat(rings['loading_g_m2'],subrings)
    z=lo+(1-lo)*(np.arange(len(density))+.5)/len(density)
    m=case['tile_planform_area_m2']*density/(1000*len(z))
    h=np.sqrt(1-z*z)
    cp=np.cos(np.pi*(np.arange(az)+.5)/az)
    def acceleration(pos):
        # Work in cap radii. Integrate analytically antisymmetric azimuthal component.
        p=pos/R
        height=p@axis
        side=p-height[:,None]*axis
        radius=np.linalg.norm(side,axis=1)
        result=np.empty_like(pos)
        for k in range(0,len(p),16):
            sl=slice(k,k+16)
            b=radius[sl,None,None]
            dz=z[:,None]-height[sl,None,None]
            dx=h[:,None]*cp-b
            d2=1+(p[sl]*p[sl]).sum(axis=1)[:,None,None]-2*(height[sl,None,None]*z[:,None]+b*h[:,None]*cp)
            weights=m[:,None]/d2**1.5
            gravz=(weights*dz).mean(axis=-1).sum(axis=-1)
            gravs=(weights*dx).mean(axis=-1).sum(axis=-1)
            result[sl]=G/R**2*(gravz[:,None]*axis+gravs[:,None]*side[sl]/radius[sl,None])
        return result
    return acceleration

def average(i,state,acc,samples):
    ex,ey,hx,hy=state
    norm=np.array([hx,hy,np.sqrt(1-hx*hx-hy*hy)])
    evec=np.array([ex,ey,-(hx*ex+hy*ey)/norm[2]])
    ecc=np.linalg.norm(evec)
    p=evec/ecc if ecc else np.array([1.,0.,-hx/norm[2]])/np.hypot(1.,hx/norm[2])
    q=np.cross(norm,p)
    E=2*np.pi*(np.arange(samples)+.5)/samples
    den=1-ecc*np.cos(E)
    semiaxis=a[i]*AU
    mu=GM+gm[i]*1e9
    r=semiaxis*((np.cos(E)-ecc)[:,None]*p+np.sqrt(1-ecc**2)*np.sin(E)[:,None]*q)
    vel=np.sqrt(mu/semiaxis)*(-np.sin(E)[:,None]*p+np.sqrt(1-ecc**2)*np.cos(E)[:,None]*q)/den[:,None]
    H=np.cross(r,vel)
    force=acc(r)
    dH=np.cross(r,force)
    de=(np.cross(force,H)+np.cross(vel,dH))/mu
    dh=(dH-(dH@norm)[:,None]*norm)/np.linalg.norm(H,axis=1)[:,None]
    return MYR*np.mean(den[:,None]*np.column_stack((de[:,:2],dh[:,:2])),axis=0)

def secular_field(acc,samples):
    M=np.zeros((33,33))
    for i in range(8):
        idx=np.array([i,i+16,i+8,i+24])
        M[idx,-1]=average(i,np.zeros(4),acc,samples)
        for j,off in enumerate(np.eye(4)*1e-4):
            M[idx,idx[j]]=(average(i,off,acc,samples)-average(i,-off,acc,samples))/2e-4
    return M

def real_matrix(complex_generator):
    D=complex_generator[:-1,:-1]
    out=np.zeros((33,33))
    out[:32,:32]=np.block([[D.real,-D.imag],[D.imag,D.real]])
    out[:32,-1]=np.r_[complex_generator[:-1,-1].real,complex_generator[:-1,-1].imag]
    return out

def history(op,y,time,dt):
    count=int(np.ceil(time/dt))
    step=expm(op*(time/count))
    jump=np.linalg.matrix_power(step,128)
    arr=np.empty(((count//128+1)*128,len(y)))
    arr[0]=y
    for k in range(1,128):
        arr[k]=step@arr[k-1]
    for k in range(128,len(arr),128):
        arr[k:k+128]=arr[k-128:k]@jump.T
    return arr[:count+1]

def main():
    data=json.loads((ROOT/'out/optical_study.json').read_text())
    cases=data['cases']
    # NAIF pole in ICRF, rotated to J2000 ecliptic with JPL obliquity.
    ra,dec=np.deg2rad([286.13,63.87])
    spin=Rotation.from_euler('x',-23.439291111,degrees=True).apply(
        [np.cos(ra)*np.cos(dec),np.sin(ra)*np.cos(dec),np.sin(dec)])
    axes={'ecliptic':np.array([0.,0.,1.]),'solar_spin':spin,'push':MISSION,'brake':-MISSION}
    field_matrices={}
    sensitivity={}
    for label,axis in axes.items():
        case=cases['narrow_fresh' if label in ('push','brake') else 'fresh']
        lower=secular_field(field(case,axis,1,64),64)
        finer=secular_field(field(case,axis,2,128),128)
        field_matrices[label]=finer
        sensitivity[label]=float(np.max(abs(lower-finer))/np.max(abs(finer)))
    # Uniform direct acceleration is equivalent to the negative of the star's acceleration.
    test_acc=np.array([1e-13,-.4e-13,.8e-13])
    test=secular_field(lambda r:np.broadcast_to(-test_acc,r.shape),64)
    expected=real_matrix(generator(np.zeros((16,16)),test_acc))
    assert np.max(abs(test-expected))/np.max(abs(expected))<1e-7
    A,B=matrices()
    start=np.r_[Y0[:-1].real,Y0[:-1].imag,1.]
    peaks={}
    def collect(name,diff):
        delta=np.hypot(diff[:,:16],diff[:,16:32]).max(axis=0)
        peaks[name]=np.maximum(peaks.get(name,0),delta)
    for observed in (False,True):
        g=[.673021,3.087951,4.257452,5.59,7.452,17.368,17.916,28.245] if observed else None
        s=[-26.347855,-18.850,-17.755,-7.05,-5.59,-2.9925259,-.691736,0] if observed else None
        for shift in .02*np.cos(np.linspace(0,np.pi,25)):
            system=block_diag(tune(A,g,shift),tune(B,s))
            free=real_matrix(generator(system,[0,0,0]))
            dt=.001
            ref=history(free,start,100,dt)
            for label in ['ecliptic','solar_spin']:
                op=real_matrix(generator(system,axes[label]*cases['fresh']['acceleration_m_s2']))+field_matrices[label]
                track=history(op,start,100,dt)
                for t in [1,10,100]:
                    count=round(t/dt)+1
                    collect(f'{label}_{t}_Myr',track[:count]-ref[:count])
            forced=control=start
            for label in ['push','brake']:
                op=real_matrix(generator(system,axes[label]*cases['narrow_fresh']['acceleration_m_s2']))+field_matrices[label]
                half=data['mission']['fresh']['ideal_4_37_ly_brake_time_Myr']/2
                track=history(op,forced,half,dt)
                reference=history(free,control,half,dt)
                collect('mission_through_cutoff',track-reference)
                forced,control=track[-1],reference[-1]
    results={}
    for label,d in peaks.items():
        i,j=np.argmax(d[:8]),np.argmax(d[8:])
        results[label]=dict(eccentricity_binding=NAMES[i],peak_delta_e_by_planet=d[:8],
            fraction_of_eccentricity_limit=d[i]/.01,plane_binding=NAMES[j],
            peak_plane_deg=np.rad2deg(d[8+j]),plane_deg_by_planet=np.rad2deg(d[8:]),
            sampled_pass=bool(max(d[i]/.01,np.rad2deg(d[8+j]))<.70))
    dump('distributed_gravity.json',dict(results=results,spin_axis=spin,matrix_quadrature_relative_change=sensitivity,
        assumptions='linearized about circular J2000 ecliptic orbits; full static cap, no repositioning interval',
        includes_direct_cap_field=True,includes_solar_acceleration_exactly_once=True,uniform_field_check=True))
if __name__=='__main__':
    main()
