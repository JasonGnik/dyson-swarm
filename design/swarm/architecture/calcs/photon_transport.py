"""Paired cap-only and mixed cap/belt photon histories in AU. Local solar reradiation.
Each packet is one equal portion of intrinsic stellar luminosity. Gray belt compressed
into logarithmically spaced surfaces. Hemispheric view factors emerge from ray hits.
"""
import math
import numpy as np
from numba import njit
from inputs import A, CAP, COL, C, AU, C0, L, publish


@njit
def dot(a,b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


@njit
def direction(normal, mu, phi):
    x,y,z = normal
    r = math.hypot(x,y)
    if r < 1e-15:
        return (math.sqrt(1-mu*mu)*math.cos(phi), math.sqrt(1-mu*mu)*math.sin(phi),z*mu)
    t = math.sqrt(max(0.,1-mu*mu))
    u,v = t*math.cos(phi),t*math.sin(phi)
    return (mu*x+u*z*x/r-v*y/r, mu*y+u*z*y/r+v*x/r, mu*z-u*r)


@njit
def diffuse(normal,sign):
    return direction(normal,sign*math.sqrt(np.random.random()),2*math.pi*np.random.random())


@njit
def advance(x,k,d):
    return (x[0]+d*k[0],x[1]+d*k[1],x[2]+d*k[2])


@njit
def earth(x,k):
    b=dot(x,k)
    t=-b+math.sqrt(max(0.,b*b+1-dot(x,x)))
    point=advance(x,k,t)
    # Equatorial strip |sin(latitude)|<0.015; plane normal radial for flux.
    return (abs(point[2]) < .015)/.015


@njit
def simulate(n,seed,radii,qhit,limit,fill,edge,sigma,albedo,specular,outward,service_fraction):
    np.random.seed(seed)
    # cap-alone recoil, delta recoil, cap-alone/direct Earth, perturbed/direct Earth,
    # cap alone/all-spectrum Earth, perturbed/all-spectrum Earth, first optical hits,
    # all first hits, recurrent optical hits, all encounters
    layer_light=np.zeros(len(radii)-2)
    layer_other=np.zeros(len(radii)-2)
    cap_bins=np.zeros((4,8))  # cap-only absorbed heat and radial impulse, then increments due to belt
    totals=np.zeros(11)
    sums2=np.zeros(11)
    for j in range(n):
        normal=direction((0.,0.,1.),2*np.random.random()-1,2*np.pi*np.random.random())
        x=(radii[0]*normal[0],radii[0]*normal[1],radii[0]*normal[2])
        k=diffuse(normal,1.)
        optical=True
        photosphere=True
        first=False
        before_kz=0.
        before_earth=0.
        before_direct=0.
        row=np.zeros(11)
        for step in range(512):
            norm=math.sqrt(dot(k,k))
            k=(k[0]/norm,k[1]/norm,k[2]/norm)
            b=dot(x,k)
            rr=dot(x,x)
            shortest=1e5
            surface=-1
            for idx,r in enumerate(radii):
                disc=b*b+r*r-rr
                if disc <= 0: continue
                d=-b-math.sqrt(disc)
                if d<1e-9: d=-b+math.sqrt(disc)
                if d>1e-9 and d<shortest:
                    shortest,surface=d,idx
            if surface<0:
                e=earth(x,k)
                row[0]=-(before_kz if first else k[2])
                row[1]=before_kz-k[2] if first else 0.
                row[2]=before_direct if first else e*photosphere
                row[3]=e*photosphere
                row[4]=before_earth if first else e
                row[5]=e
                row[10]=row[3]-row[2]
                break
            x=advance(x,k,shortest)
            r=math.sqrt(dot(x,x))
            normal=(x[0]/r,x[1]/r,x[2]/r)
            if surface==0:
                optical=True
                photosphere=True
                k=diffuse(normal,1.)
            elif surface==1:
                if normal[2]<edge or np.random.random()>fill: continue
                photosphere=False
                mu_in=dot(k,normal)
                ib=min(7,int(8*(normal[2]-edge)/(1-edge)))
                offset=2 if first else 0
                if optical and np.random.random()<.9:
                    # Isotropic Gaussian slope error in tangent plane.
                    angle=sigma*math.sqrt(-2*math.log(max(1e-20,np.random.random())))
                    m=direction(normal,math.cos(angle),2*np.pi*np.random.random())
                    k=advance(k,m,-2*dot(k,m))
                else:
                    sign=1. if np.random.random()<.5 else -1.
                    if not optical and np.random.random()>.225:
                        sign=-1. if dot(k,normal)>0 else 1.
                    else:
                        cap_bins[offset,ib]+=1
                    optical=False
                    k=diffuse(normal,sign)
                cap_bins[offset+1,ib]+=mu_in-dot(k,normal)
            elif abs(normal[2])<limit:
                # Opaque equivalent 80 m diameter servicing node, against 100 m collector.
                # The radial-projected planar opacity cancels slant path length; sphere opacity does not.
                weight=service_fraction*math.pi*.4**2/max(1e-8,abs(dot(normal,k)))
                total=1-service_fraction+weight
                chance=-math.expm1(math.log1p(-qhit)*total)
                if np.random.random()>=chance: continue
                service=service_fraction>0 and np.random.random()<weight/total
                if not first:
                    # First belt encounter is outward, exterior to the cap.
                    first=True
                    before_kz=k[2]
                    before_earth=earth(x,k)
                    before_direct=before_earth*photosphere
                    row[6]=int(photosphere)
                    row[7]=1.
                if not service:
                    if photosphere: layer_light[surface-2]+=1.
                    else: layer_other[surface-2]+=1.
                row[8]+=int(photosphere)
                row[9]+=1
                photosphere=False
                if service:
                    optical=False
                    k=direction((0.,0.,1.),2*np.random.random()-1,2*np.pi*np.random.random())
                elif optical and np.random.random()<albedo:
                    if specular:
                        k=advance(k,normal,-2*dot(k,normal))
                    else:
                        k=diffuse(normal,-1. if dot(k,normal)>0 else 1.)
                else:
                    optical=False
                    k=diffuse(normal,1. if np.random.random()<outward else -1.)
        else:
            raise ValueError('photon walk truncated')
        totals+=row
        sums2+=row**2
    return totals/n, np.sqrt(np.maximum(0.,sums2/n-(totals/n)**2)/n),layer_light/n,layer_other/n,cap_bins/n


def run():
    lo,hi=A['coexisting_band_AU']
    s=math.sin(math.radians(A['latitude_limit_deg']))
    side=COL['aperture_m']
    active=COL['area_m2']/side**2
    tau=active/(2*A['pitch_over_side']**2)*math.log(hi/lo)
    results={}
    albedo=COL['end_of_life_balance']['reflected_W']/COL['P_sun_intercepted_W']
    cases=[('reference',8,True,.5),('finer',16,True,.5),('diffuse',8,False,.5),('inward_heat',8,True,.3),('outward_heat',8,True,.7),('service_slots',8,True,.5)]
    for label,bins,specular,outward in cases:
        n=A['mc_rays'] if label=='reference' else A['mc_rays']//2
        r=lo*(hi/lo)**((np.arange(bins)+.5)/bins)
        radii=np.r_[C.R_sun.to('m').m/AU,CAP['radius_AU'],r]
        mean,se,light,other,cap=simulate(n,A['mc_seed']+bins,radii,-math.expm1(-tau/s/bins),s,
                         CAP['active_area_fraction'],math.cos(math.radians(CAP['rim_deg'])),
                         1e-3*math.hypot(CAP['slope_sigma_mrad'],CAP['pointing_sigma_mrad']),albedo,specular,outward,.01 if label=='service_slots' else 0.)
        area=4*math.pi*(CAP['radius_AU']*AU)**2*CAP['active_sky_fraction']/8
        temperature=((cap[0]+cap[2])*L/(area*.45*C.sigma_SB.to('W/m^2/K^4').m))**.25
        results[label]=dict(cap_bin_order='equal area, rim to north pole',cap_incremental_radial_force_fraction=(cap[3]/cap[1]).tolist(),
             peak_bin_mean_cap_temperature_K=float(max(temperature)),cap_bin_mean_temperature_K=temperature.tolist(),layer_optical_L=light.tolist(),layer_other_L=other.tolist(),samples=n,shells=bins,optical_albedo=albedo,specular=specular,thermal_fraction_outward=outward,service_slot_fraction=.01 if label=='service_slots' else 0.,
            cap_alone_N=mean[0]*L/C0,cap_standard_error_N=se[0]*L/C0,delta_north_N=mean[1]*L/C0,
            delta_standard_error_N=se[1]*L/C0,cap_plus_belt_N=CAP['local']['thrust_N']+mean[1]*L/C0,
            cap_earth_direct=mean[2],combined_earth_direct=mean[3],combined_earth_direct_se=se[3],
            earth_direct_calibrated_to_v3=CAP['local']['earth_photospheric_irradiance_over_bare']+mean[10],earth_direct_paired_se=se[10],
            cap_earth_all_radial_flux=mean[4],combined_earth_all_radial_flux=mean[5],
            combined_earth_all_se=se[5],first_photospheric_power_fraction=mean[6],
            first_any_power_fraction=mean[7],all_photospheric_power_fraction=mean[8],all_encounters_per_packet=mean[9])
    assert all(abs(v['cap_alone_N']-CAP['local']['thrust_N']) < 6*v['cap_standard_error_N'] for v in results.values())
    publish('photon_transport',results)
if __name__=='__main__':
    run()
