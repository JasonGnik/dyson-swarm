"""Eight-planet linear secular variational screen, direct quadrature & matrix exponential.
Input epoch and masses: JPL Table 1 J2000 base elements, DE440 system GMs.
Maximum over heliographic azimuth uses complex linear response to in-plane forcing.
"""
from study import ROOT, np, dump, YEAR, GM, G, R, json
from transport import AU
from scipy.integrate import quad
from scipy.linalg import block_diag,expm

NAMES='Mercury Venus EMB Mars Jupiter Saturn Uranus Neptune'.split()
a,e,inc,per,node,gm=np.array([
 [.38709927,.20563593,7.00497902,77.45779628,48.33076593,22031.868551],
 [.72333566,.00677672,3.39467605,131.60246718,76.67984255,324858.592],
 [1.00000261,.01671123,-.00001531,102.93768193,0,403503.235625],
 [1.52371034,.09339410,1.84969142,-23.94362959,49.55953891,42828.375816],
 [5.202887,.04838624,1.30439695,14.72847983,100.47390909,126712764.1],
 [9.53667594,.05386179,2.48599187,92.59887831,113.66242448,37940584.8418],
 [19.18916464,.04725744,.77263783,170.95427630,74.01692503,5794556.4],
 [30.06992276,.00859048,1.77004347,44.96476227,131.78422574,6836527.100580]]).T
v=np.sqrt((GM+gm*1e9)/(a*AU))
MYR=1e6*YEAR
Y0=np.r_[e*np.exp(1j*np.deg2rad(per)),-1j*np.deg2rad(inc)*np.exp(1j*np.deg2rad(node)),1.]
MISSION=np.array([-.3741287110,-.6339295144,-.6768759697])

def matrices():
    A=np.zeros((8,8))
    B=np.zeros((8,8))
    for i in range(8):
        for j in range(8):
            if i==j:
                continue
            x=min(a[i],a[j])/max(a[i],a[j])
            f=MYR*v[i]/(4*a[i]*AU)*gm[j]*1e9/(GM+gm[i]*1e9)*x
            f*=x if a[i]<a[j] else 1.
            def laplace(k):
                return 2/np.pi*quad(lambda t:np.cos(k*t)/(1+x*x-2*x*np.cos(t))**1.5,0,np.pi)[0]
            B[i,j]=f*laplace(1)
            A[i,j]=-f*laplace(2)
        A[i,i]=B[i].sum()
        B[i,i]=-A[i,i]
    assert abs(B.sum(axis=1)).max()<1e-11
    return A,B

def tune(arr,freq,shift=0.):
    val,vec=np.linalg.eig(arr)
    ids=np.argsort(val)
    val=val[ids].copy() if freq is None else np.asarray(freq)*np.deg2rad(1/3600)*1e6
    val[0]*=1+shift
    return (vec[:,ids]*val)@np.linalg.inv(vec[:,ids])

def generator(f,acc):
    # e_x+i e_y and h_x+i h_y; the last component holds the constant drive.
    M=np.zeros((17,17),complex)
    M[:16,:16]=f
    gain=1.5*MYR/v
    M[:8,8:16]=M[8:16,:8]=np.diag(-gain*acc[2])
    M[:8,16]=gain*(acc[0]+1j*acc[1])
    return 1j*M

def propagate(M,y,duration,dt):
    n=int(np.ceil(duration/dt))
    step=expm(M*(duration/n))
    # Compute a 128-row basis of exact grid states and advance it in blocks.
    block=np.linalg.matrix_power(step,128)
    result=np.empty(((n//128+1)*128,len(y)),complex)
    result[0]=y
    for k in range(1,128):
        result[k]=step@result[k-1]
    for k in range(128,len(result),128):
        result[k:k+128]=result[k-128:k]@block.T
    return result[:n+1]

def survey(A,B,ap,am,trip,nodes,dt):
    peaks={}
    def record(key,arr):
        m=arr.max(axis=0)
        peaks[key]=np.maximum(peaks.get(key,0),m)
    for observed in [False,True]:
        g=[.673021,3.087951,4.257452,5.59,7.452,17.368,17.916,28.245] if observed else None
        s=[-26.347855,-18.850,-17.755,-7.05,-5.59,-2.9925259,-.691736,0] if observed else None
        for shift in .02*np.cos(np.linspace(0,np.pi,nodes)):
            f=block_diag(tune(A,g,shift),tune(B,s))
            zero=np.zeros(3)
            free=generator(f,zero)
            ref=propagate(free,Y0,100,dt)
            for sign in [-1,1]:
                for tilt,label in [(0.,'ecliptic'),(7.25,'solar_spin_all_azimuths')]:
                    angle=np.deg2rad(tilt)
                    vert=np.array([0,0,sign*ap*np.cos(angle)])
                    op=generator(f,vert)
                    base=propagate(op,Y0,100,dt)
                    delta=np.abs(base[:,:16]-ref[:,:16])
                    if tilt:
                        # The response to a horizontal drive times exp(i phi) simply
                        # rotates by phi for any fixed vertical component.
                        hor=np.zeros(17,complex)
                        hor[-1]=1
                        in_plane=propagate(generator(f,vert+[ap*np.sin(angle),0,0]),hor,100,dt)
                        delta+=abs(in_plane[:,:16])
                    for window in (1,10,100):
                        record(f'{label}_{window}_Myr',delta[:round(window/dt)+1])
            forced=control=Y0
            for acc in [am*MISSION,-am*MISSION,zero]:
                coast=(acc==0).all()
                duration=3. if coast else trip/2
                forced_hist=propagate(generator(f,acc),forced,duration,dt)
                free_hist=propagate(free,control,duration,dt)
                diff=abs(forced_hist[:,:16]-free_hist[:,:16])
                record('brake_including_3_Myr_coast',diff)
                if not coast:
                    record('brake_through_cutoff',diff)
                forced,control=forced_hist[-1],free_hist[-1]
    out={}
    for label,value in peaks.items():
        ie,ip=value[:8].argmax(),value[8:].argmax()
        efrac=value[ie]/.01
        plane=np.rad2deg(value[8+ip])
        out[label]=dict(peak_delta_e_by_planet=value[:8],peak_plane_change_deg_by_planet=np.rad2deg(value[8:]),
            eccentricity_binding=NAMES[ie],fraction_of_eccentricity_limit=efrac,peak_plane_deg=plane,
            plane_binding=NAMES[ip],pass_sampled=bool(max(efrac,plane)<.70))
    return out

def cap_field(case):
    ns=case['rings_rim_to_pole']
    z=np.array(ns['cos_colatitude'])
    h=np.sqrt(1-z*z)
    mass=case['tile_planform_area_m2']*np.array(ns['loading_g_m2'])/1000/len(z)
    phi=2*np.pi*(np.arange(1024)+.5)/1024
    x=R*h[:,None]*np.cos(phi)
    results={}
    for label,r in [('Sun',0),*zip(NAMES,a)]:
        separation=r*AU
        inv_cube=(separation**2+R**2-2*separation*x)**-1.5
        acc=[G*np.mean(mass@(c*inv_cube)) for c in (x-separation,R*z[:,None])]
        results[label]=dict(x_z_m_s2=acc,magnitude_m_s2=np.linalg.norm(acc))
    return results

def main():
    study=json.loads((ROOT/'out/optical_study.json').read_text())
    A,B=matrices()
    c=study['cases']
    args=A,B,c['fresh']['acceleration_m_s2'],c['narrow_fresh']['acceleration_m_s2'],study['mission']['fresh']['ideal_4_37_ly_brake_time_Myr']
    coarse=survey(*args,9,.002)
    fine=survey(*args,25,.001)
    assert all(v['pass_sampled'] for v in fine.values())
    assert all(v['eccentricity_binding']=='Neptune' for v in fine.values())
    out=dict(names=NAMES,e_limit=.01,plane_limit_deg=1.,allowed_fraction=.70,
        tested='fresh accel, static mass; thrust-only, both ecliptic signs, true solar pole all azimuths, fixed mission direction then reverse',
        coarse_9_nodes_2000yr=coarse,fine_25_nodes_1000yr=fine,
        separate_equatorial_cap_field=cap_field(c['fresh']),
        upper_bound_Neptune_direct_field_m_s2=G*c['fresh']['mass_kg']/(a[-1]*(1-e[-1])*AU-R)**2)
    dump('planet_screen.json',out)

if __name__=='__main__':
    main()
