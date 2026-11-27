"""First-order signed escaping momentum per sparse wired customer against the same cap alone."""
import numpy as np
from numba import njit
from r2_io import *
from r2_light import Sky
from photon_transport import dot,diffuse,direction,advance

@njit
def escape(x,k,sw,rs,rc):
    for steps in range(256):
        b=dot(x,k);rr=dot(x,x)
        best=1e5;surface=-1
        for i,r in enumerate((rs,rc)):
            disc=b*b+r*r-rr
            if disc<=0:continue
            d=-b-math.sqrt(disc)
            if d<1e-8:d=-b+math.sqrt(disc)
            if d>1e-8 and d<best:best=d;surface=i
        if surface<0:return k[2]
        x=advance(x,k,best)
        d=math.sqrt(dot(x,x));n=(x[0]/d,x[1]/d,x[2]/d)
        if surface==0:k=diffuse(n,1.);sw=True
        elif n[2]>=math.cos(math.radians(75)) and np.random.random()<1/1.1**2:
            mu=dot(k,n)
            if sw and np.random.random()<.9:
                normal=direction(n,math.cos(.00014142*math.sqrt(-2*math.log(max(1e-20,np.random.random())))),2*math.pi*np.random.random())
                k=advance(k,normal,-2*dot(k,normal))
            elif not sw and np.random.random()>.225:k=diffuse(n,-1 if mu>0 else 1)
            else:k=diffuse(n,1 if np.random.random()<.5 else -1);sw=False
        nn=math.sqrt(dot(k,k));k=(k[0]/nn,k[1]/nn,k[2]/nn)
    return np.nan

@njit
def sample(x,ki,ni,ur,origin,solar,shift,seed,rs,rc,back):
    np.random.seed(seed)
    dz=np.zeros(len(ki))
    for j in range(len(ki)):
        k=(ki[j,0],ki[j,1],ki[j,2]);n=(ni[j,0],ni[j,1],ni[j,2])
        before=escape(x,k,solar[j],rs,rc)
        if solar[j] and np.random.random()<.14:
            k=advance(k,n,-2*dot(k,n));sw=True
        else:
            if origin[j]==0 and solar[j] and np.random.random()<shift:
                n=(ur[0],ur[1],ur[2])
            k=diffuse(n,1 if np.random.random()<back else -1);sw=False
        after=escape(x,k,sw,rs,rc);dz[j]=before-after
    return dz

def main():
    sky=Sky();rng=np.random.default_rng(921)
    thermal=read(HERE/'out/selected_dispatch.json');host=peer('collector/out/hosts.json')
    out=[]
    for radius in [.55,.65,.82,.88,.94]:
        phases=[v for v in thermal['phase_history'] if v['cap'] and v['r_AU']==radius]
        area=peer('collector/out/element.json')['area_m2']
        for front in [.5,.65]:
            forces=[];var=[]
            for j,row in enumerate(phases):
                phi=math.radians(row['phase_deg']);inc=math.radians(8)
                rv=np.array([np.cos(phi),np.sin(phi)*np.cos(inc),np.sin(phi)*np.sin(inc)])
                ut=np.array([-np.sin(phi),np.cos(phi)*np.cos(inc),np.cos(phi)*np.sin(inc)])
                a=math.radians(row['cant_deg'])
                normals=np.stack([-rv*math.cos(a)-ut*math.sin(a),-rv*math.cos(a)+ut*math.sin(a),ut])
                rays,w=sky.ir(rv*radius)
                weights=np.stack([w*np.abs(rays@n)*A for n,A in zip(normals,[area/2,area/2,host['thermal_area_m2']])])
                direct=np.array([row['direct_W']/2,row['direct_W']/2,0.])
                field=np.column_stack([direct,weights])
                total=field.sum();N=4096
                idx=np.searchsorted(np.cumsum(field.ravel())/total,rng.random(N))
                surface,source=np.divmod(idx,field.shape[1]);solar=source==0
                ki=np.where(solar[:,None],rv,-rays[np.maximum(0,source-1)])
                shift=min(1.,row['generator_W']/(.86*row['direct_W']))
                dz=sample(tuple(rv*radius),ki,normals[surface],ut,(surface==2).astype(int),solar,shift,
                          j+5138,sky.rs,sky.R,front)
                assert np.all(np.isfinite(dz))
                forces.append(float(dz.mean()*total/LIGHT));var.append(float(dz.var()/N*(total/LIGHT)**2))
            out.append(dict(radius_AU=radius,front_thermal_probability=front,phase_count=len(phases),packets_per_phase=N,
                north_photon_delta_N_per_asset=float(np.mean(forces)),statistical_1sigma_N=math.sqrt(sum(var))/len(phases),
                phase_min_N=min(forces),phase_max_N=max(forces),cap_only_north_N=sky.cap['local']['thrust_N']))
    put('recoil',dict(sparse_differential=out,scope='First interaction with one wired assembly sampled conditional on incident energy, propagated to escape with and without the vehicle through the solar photosphere and closed gray cap. Nominal cap-on operating intervals; detached fragments, other vehicles and L1 shade diffraction excluded. Linear superposition only at dilute optical depth.',unoccupied_increment_N=0.))
if __name__=='__main__':main()
