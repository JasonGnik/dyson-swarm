"""Directional direct/gray-cap irradiance on moving wing and rack faces, extended-source shade."""
import numpy as np
from scipy.stats import qmc
from scipy.optimize import brentq
from r2_io import *
sys.path.insert(0,str(DESIGN/'sim'))
import statite_cap as opt

class Sky:
    def __init__(self,hole=0):
        self.cap=peer('../sim/out/statite_cap_v3.json')
        self.R=self.cap['radius_AU']; self.rs=C.R_sun.to('m').m/AU
        rim=math.radians(self.cap['rim_deg'])
        self.lo=math.cos(rim); self.hi=math.cos(math.radians(hole))
        self.fill=self.cap['active_area_fraction']
        f=self.fill*(self.hi-self.lo)/2
        bins=self.cap['cap_ring_bins']
        u=qmc.Sobol(7,scramble=True,seed=6).random_base2(19)
        mu=u[:,0].copy()
        u[:,0]=(1-self.hi+(self.hi-self.lo)*mu)/(1-self.lo)
        rays=opt.trace(u,self.rs/self.R,rim,.0001,.0001,bins)
        rays=(*rays[:3],np.minimum(((1-mu)*bins).astype(int),bins-1),*rays[4:])
        d=opt.optical_balance(rays,bins,L,.9,.1,f,LIGHT,True)
        self.bright=d['brightness']
        absorbed=SOL/self.R**2*.1*d['illumination']
        eps=.225
        J=.5*absorbed.mean()/(1-f*(1-eps/2))
        M=(absorbed+eps*f*J)/2
        # Equal-area annular hover loading from normal incident/reflected and gray IR momentum.
        second,_=opt.ring_frame(self.hi-(self.hi-self.lo)*u[:,5])
        psi=2*np.pi*u[:,6]
        second[:,1]=second[:,0]*np.sin(psi);second[:,0]*=np.cos(psi)
        length=np.linalg.norm(second-rays[4],axis=1)
        recv=np.minimum(((1-u[:,5])*bins).astype(int),bins-1)
        ins=M+(1-eps)*f*J
        incoming=f*np.bincount(recv,weights=ins[rays[3]]*length/2)/np.bincount(recv)
        pressure=(d['force_factor']*SOL/self.R**2+(2/3)*(ins-M)+incoming)/LIGHT
        self.hover_mass=4*np.pi*(self.R*AU)**2*f*np.mean(pressure)/(GM/(self.R*AU)**2)
        self.Jout=M
        self.Jin=M+(1-eps)*f*J
        mua=self.lo+(self.hi-self.lo)*(np.arange(bins)+.5)/bins
        phi=2*np.pi*(np.arange(96)+.5)/96
        t,p=np.meshgrid(mua,phi,indexing='ij')
        self.n=np.stack([np.sqrt(1-t*t)*np.cos(p),np.sqrt(1-t*t)*np.sin(p),t],axis=-1).reshape(-1,3)
        self.area=4*np.pi*self.R**2*f/len(self.n)
        self.patches=self.R*self.n
        self.mass_per_bin=4*np.pi*(self.R*AU)**2*f/bins
        self.Jout=np.repeat(self.Jout,96); self.Jin=np.repeat(self.Jin,96)
    def ir(self,rvec):
        ray=self.patches-rvec
        dist=np.linalg.norm(ray,axis=1); ray/=dist[:,None]
        # Source normal points to the observer for an outer-face emission.
        mu=-np.einsum('ij,ij->i',ray,self.n)
        em=np.where(mu>0,self.Jout,self.Jin)
        # An inner-face ray from a far patch can encounter the near side of the cap.
        d2=-2*self.R*mu
        z2=(self.patches[:,2]-d2*ray[:,2])/self.R
        visible=np.where((mu<0)&(d2<dist)&(z2>self.lo)&(z2<self.hi),1-self.fill,1.)
        w=em*np.abs(mu)*self.area/(np.pi*dist**2)*visible
        return ray,w
    def direct(self,r):
        return opt.direct_brightening(self.bright,self.rs/np.linalg.norm(r),math.asin(r[2]/np.linalg.norm(r)))
    def history(self,radius,samples=96):
        inc=math.radians(params()['active_plane_inclination_deg'])
        ref=math.acos(min(1,(radius/.65)**2))
        rows=[]
        for ang in np.arange(samples)*2*np.pi/samples:
            r=np.array([np.cos(ang),np.sin(ang)*np.cos(inc),np.sin(ang)*np.sin(inc)])
            along=np.array([-np.sin(ang),np.cos(ang)*np.cos(inc),np.cos(ang)*np.sin(inc)])
            ray,w=self.ir(r*radius)
            gain=self.direct(r*radius)
            # Wings point to the Sun, canted in opposite along-track directions.
            normals=[-r*np.cos(ref)+sg*along*np.sin(ref) for sg in (-1,1)]
            def faces(n):
                p=ray@n
                return [float(w@np.maximum(p,0)),float(w@np.maximum(-p,0))]
            angles=list(range(0,81,5))
            angle_faces={str(a):[faces(-r*np.cos(np.deg2rad(a))+sg*along*np.sin(np.deg2rad(a))) for sg in (-1,1)] for a in angles}
            rows.append(dict(angle_wing_IR=angle_faces,phase_deg=math.degrees(ang),solar_multiplier=gain,
                wing_IR_W_m2=[faces(n) for n in normals],edge_on_user_IR_W_m2=faces(along),
                mean_spherical_IR_W_m2=float(w.sum()/4)))
        return rows
    def earth(self):
        hardware=peer('../calcs/out/01_mirrors.json')['earth_sunshade']
        d=hardware['earth_distance']['value']
        re=6371008.4
        points=qmc.Sobol(4,scramble=True,seed=774).random_base2(19)
        def disk(q,ang):
            return np.sqrt(q)[:,None]*np.stack([np.cos(2*np.pi*ang),np.sin(2*np.pi*ang)],axis=1)
        # Projected uniform solar disk at observer normal to Earth-Sun line, latitude in y.
        sd=disk(*points[:,:2].T); ed=disk(*points[:,2:].T)
        # Small-angle perspective correction for near hemisphere surface latitude.
        star_lat=np.clip(sd[:,1]*(1-self.rs*np.sqrt(1-(sd*sd).sum(axis=1))),-1,1)
        w=self.bright[np.minimum(((star_lat+1)*len(self.bright)/2).astype(int),len(self.bright)-1)]
        w*=self.direct(np.array([1.,0.,0.]))/w.mean()
        b=np.linalg.norm(ed*re*(1-d/AU)+sd*(self.rs*d),axis=1)
        ray,ir=self.ir(np.array([1.,0.,0.]))
        sphereIR=float(ir.sum()/SOL)
        actual=math.sqrt(hardware['area']['value']/math.pi)
        result=[]
        for albedo in [0.,.3]:
            for efficiency in [1.,.8]:
                ordered=np.argsort(b)
                cw=np.cumsum(w[ordered])/len(w)
                needed=w.mean()+sphereIR/(1-albedo)-1
                ix=min(len(b)-1,int(np.searchsorted(cw,needed/efficiency)))
                rad=b[ordered[ix]]
                blocked=efficiency*float(np.mean(w*(b<actual)))
                result.append(dict(assumed_SW_albedo=albedo,assumed_exclusion_efficiency=efficiency,
                    parent_area_disk_post_SW_ratio=float(w.mean()-blocked),parent_area_disk_post_absorbed_over_bare=(w.mean()-blocked)+sphereIR/(1-albedo),
                    tuned_disk_radius_m=rad,tuned_area_m2=np.pi*rad**2,tuned_shade_mass_kg=np.pi*rad**2*.0042,
                    tuned_residual_over_bare=float(w.mean()-efficiency*np.mean(w*(b<=rad))+sphereIR/(1-albedo)-1)))
        return dict(direct_solar_over_bare=float(w.mean()),all_spectrum_spherical_over_bare=float(w.mean()+sphereIR),
            cap_IR_spherical_over_bare=sphereIR,cap_IR_radial_over_bare=float(ir@(-ray[:,0])/SOL),
            distance_m=d,parent_area_disk_radius_m=actual,shade_designs=result,
            method='Extended solar and terrestrial disks, energy-weighted occultation. SW albedo and IR absorptivity (unity) sensitivities. Gray cap radiosity, zero credited shade backscatter/IR. No atmosphere, surface climatology, seasonal control or lifetime validation.')
def main():
    cap=Sky(); ann=Sky(5)
    base=peer('../calcs/out/01_mirrors.json')['statite']
    trace=cap.cap['local']
    geometry=dict(graded_cap_mass_kg=base['mass']['value'],graded_thrust_N=base['thrust']['value'],
        procurement_hover_force_over_gravity=[min(trace['panel_loading_g_m2'])/cap.cap['procurement_loading_g_m2'],
            max(trace['panel_loading_g_m2'])/cap.cap['procurement_loading_g_m2']],
        grade_g_m2=trace['panel_loading_g_m2'],open_five_deg_graded_mass_kg=ann.hover_mass,closed_quadrature_mass_kg=cap.hover_mass,open_five_deg_thrust_N=base['engine_hole_trade']['thrust']['value'],
        procurement_film_kg=base['area']['value']*cap.cap['procurement_loading_g_m2']*.001)
    put('photon_transport',dict(cap=geometry,earth_closed=cap.earth(),earth_open_5deg=ann.earth(),
        history={str(r):cap.history(r) for r in params()['study_radii_AU']},legacy_r1_recoil_N=old('photon_transport')['service_slots']['delta_north_N']))
if __name__=='__main__':
    main()
