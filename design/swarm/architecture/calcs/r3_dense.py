"""First unique sunlight, cap momentum and crossing tallies on two exterior bands."""
import math
import numpy as np
from numba import njit
from r3_engine import config, export
from r2_io import AU, C, GM, HERE, L, LIGHT, Q_, SWARM, YEAR, peer, read
from photon_transport import advance, diffuse, direction, dot
from scipy.optimize import brentq
from scipy.special import erfcinv


@njit
def trace(n, seed, radii, q, slat, fill, rim, scatter, outward, pv_share):
    np.random.seed(seed)
    sums=np.zeros(12); sq=np.zeros(12); layers=np.zeros((len(q),4))
    # Moments: cap-only recoil; signed difference; unique first photosphere and any;
    # Earth strip scalar irradiance for cap-only SW and all, changes SW and all;
    # all visits, primary photospheric visits.
    for j in range(n):
        norm=direction((0.,0.,1.),2*np.random.random()-1,2*np.pi*np.random.random())
        x=(radii[0]*norm[0],radii[0]*norm[1],radii[0]*norm[2])
        k=diffuse(norm,1.)
        solar=True; sw=True; seen=False; score=np.zeros(12)
        for step in range(500):
            length=math.sqrt(dot(k,k)); k=(k[0]/length,k[1]/length,k[2]/length)
            b=dot(x,k); rr=dot(x,x); near=1e8; idx=-1
            for i,r in enumerate(radii):
                disc=b*b+r*r-rr
                if disc<=0: continue
                d=-b-math.sqrt(disc)
                if d<1e-8: d=-b+math.sqrt(disc)
                if d>1e-8 and d<near: near=d;idx=i
            if idx<0:
                if seen:score[1]=-(k[2]+score[0])
                else:score[0]=-k[2]
                break
            x=advance(x,k,near);r=radii[idx];distance=math.sqrt(dot(x,x));norm=(x[0]/distance,x[1]/distance,x[2]/distance)
            mu=dot(norm,k)
            if idx==0:
                k=diffuse(norm,1.);solar=True;sw=True
            elif idx==1:
                if norm[2]<rim or np.random.random()>=fill:continue
                solar=False
                if sw and np.random.random()<.9:
                    m=direction(norm,math.cos(scatter*math.sqrt(-2*math.log(max(1e-20,np.random.random())))),2*np.pi*np.random.random())
                    k=advance(k,m,-2*dot(k,m))
                else:
                    sign=1 if np.random.random()<.5 else -1
                    if not sw and np.random.random()>.225:sign=-1 if mu>0 else 1
                    sw=False;k=diffuse(norm,sign)
            elif r==1:
                if abs(norm[2])<.02:
                    f=1/(.02*abs(mu))
                    if seen:
                        score[6]+=solar*f;score[7]+=f;score[10]+=sw*f;score[11]+=(not sw)*f
                    else:
                        score[4]+=solar*f;score[5]+=f;score[10]+=sw*f;score[11]+=(not sw)*f
            else:
                i=idx-2
                z=norm[2]
                if abs(z)>=slat:continue
                latcos=math.sqrt(1-z*z)
                h=math.sqrt(max(0.,slat*slat-z*z))/latcos*math.sin(2*np.pi*np.random.random())
                c=math.sqrt(1-h*h); nx,ny,nz=norm
                rackface=((-c*z*nx-h*ny)/latcos,(-c*z*ny+h*nx)/latcos,c*latcos)
                vaneface=direction(norm,math.sqrt(.5),2*np.pi*np.random.random())
                den=max(1e-10,abs(mu))
                weight_pv=pv_share
                weight_vane=(1-pv_share)*abs(dot(vaneface,k))/(math.sqrt(.5)*den)
                weight_rack=pv_share*(156/625)*abs(dot(rackface,k))/den
                weight=weight_pv+weight_vane+weight_rack
                if np.random.random()>=-math.expm1(math.log1p(-q[i])*weight):continue
                surface_draw=np.random.random()*weight
                rack=surface_draw>=weight_pv+weight_vane
                vane=not rack and surface_draw>=weight_pv
                if not seen:
                    seen=True;score[0]=-k[2];score[2]=solar and not vane and not rack;score[3]=1.
                    # Without belt this outward ray then escapes. Add any missing Earth crossing.
                    if r<1:
                        d=-dot(x,k)+math.sqrt(dot(x,k)**2+1-dot(x,x))
                        loc=advance(x,k,d)
                        if abs(loc[2])<.02:
                            f=1/(.02*abs(dot(loc,k)))
                            score[4]+=solar*f; score[5]+=f
                            score[6]-=solar*f;score[7]-=f
                score[8]+=1.;score[9]+=solar and not vane and not rack
                if not vane and not rack: layers[i,0 if solar else 1 if sw else 2]+=1
                if rack:
                    if not solar:layers[i,3]+=1.
                    if sw and np.random.random()<.895:
                        k=diffuse(rackface,-1. if dot(k,rackface)>0 else 1.)
                    else:
                        sw=False;k=diffuse(rackface,1. if np.random.random()<.5 else -1.)
                elif sw and np.random.random()<(.82 if vane else .14):
                    face=vaneface if vane else norm
                    k=advance(k,face,-2*dot(k,face))
                else:
                    sw=False;k=diffuse(norm,1. if np.random.random()<outward else -1.)
                solar=False
        else:raise ValueError('unescaped packet')
        sums+=score;sq+=score*score
    return sums/n,np.sqrt(np.maximum(0,sq/n-(sums/n)**2)/n),layers/n


def model(bins=8, current=False):
    p=config();radial=p['dense_ring_radial_pitch_m'];along=p['dense_ring_along_pitch_m']
    s=math.sin(math.radians(p['inclination_limit_deg']))
    bands=p['outer_bands_AU'];elem=peer('collector/out/industrial_generator.json')
    A=elem['area_m2']
    vane_projected=elem.get('solar_trim_area_m2',0.)/math.sqrt(2)
    pv_share=A/(A+vane_projected)
    shells=[]; tau=[]; N=[]
    for lo,hi in bands:
        edges=np.geomspace(lo,hi,bins+1)
        for a,b in zip(edges[:-1],edges[1:]):
            shells.append(math.sqrt(a*b))
            tau.append((A+vane_projected)*math.log(b/a)/(2*radial*along))
            N.append(math.pi*(b*b-a*a)*AU**2/(radial*along))
    radii=np.r_[C.R_sun.to('m').m/AU,.688,sorted(shells+[1.])]
    tau=np.insert(np.array(tau),bins,0.)
    cap=peer('../sim/out/statite_cap_v3.json')
    slope=math.sqrt(2)*1e-4  # as specified in requested v3, before V11 slope change
    if current:slope=1e-3*math.hypot(cap['slope_sigma_mrad'],cap['pointing_sigma_mrad'])
    def run(u,seed,n,outward=.5,sigma=slope):
        return trace(n,seed,radii,-np.expm1(-u*tau/s),s,cap['active_area_fraction'],
                    math.cos(math.radians(cap['rim_deg'])),sigma,outward,pv_share)
    # Recover band-averaged brightness from a first trial, then refine with independent packets.
    total=tau.sum()
    u=.65
    calib=[]
    for seed,n in [(923,240000),(1027,500000),(1439,2000000),(1487,2000000)]:
        avg,se,_=run(u,seed,n)
        calib.append(dict(fill=u,unique=avg[2],stderr=se[2],packets=n))
        bright=avg[2]/(-s*math.expm1(-u*total/s))
        u=-s*math.log1p(-.10075/(s*bright))/total
    avg,se,w=run(u,2014,2000000)
    # Keep frozen expected occupied count, adjust along-track spacing rather than radial pitch.
    w=np.delete(w,bins,axis=0);N=np.array(N)*u
    counts=N.sum()
    newer,err,unused=run(u,613,600000,sigma=1e-3*math.hypot(cap['slope_sigma_mrad'],cap['pointing_sigma_mrad']))
    historical=read(HERE/'round2/architecture.json')['cap']['graded_thrust_N']
    if current:historical=cap['local']['thrust_N']
    comparison=[]
    for share in [.3,.7]:
        m,e,_=run(u,3014,300000,share)
        comparison.append(dict(outward_thermal_share=share,delta_N=m[1]*L/LIGHT,standard_error_N=e[1]*L/LIGHT,
                               earth_all_over_bare=m[5]+m[7]))
    import sys
    sys.path.insert(0,str(SWARM/'collector/calcs'))
    import r2_physics as col
    levels=[]
    for i,(r,num) in enumerate(zip(shells,N)):
        # Set illumination from transport. Interprets reflected near-IR/IR as secondary
        # heat to keep second-pass optical energy out of the purchased compute ledger.
        gain=w[i,0]*L/(num*A)/(col.S1/r**2)
        sec=(w[i,1]+w[i,2])*L/(num*A)
        rack=w[i,3]*L/(num*156)
        op=col.thermo('Si',col.env(r,gain,(sec,0),(rack,0)),stowed=7.23,fixed_mu=1.)
        if not op['thermal_pass']:
            op=col.thermo('Si',col.env(r,gain,(sec,0),(rack,0)),stowed=7.23,fixed_mu=1.,demand=0.)
        levels.append(dict(radius_AU=r,occupied=num,photospheric_W=w[i,0]*L,secondary_SW_W=w[i,1]*L,
            secondary_IR_W=w[i,2]*L,solar_gain_relative_bare=gain,secondary_wing_W_m2=sec,secondary_rack_W_m2=rack,
            gross_W=num*op['dispatched_gross_W'],bus_W=num*op['bus_W'],eligible_nameplate_rail_W=num*op['eligible_load_W'],
            thermal_pass_at_mean=op['thermal_pass'],open_K=op['open_K'],junction_K=op['junction_K'],
            first_law_residual_per_pair_W=max(abs(op['panel_residual_W']),abs(op['rack_residual_W']))))
    physical=[]
    for lo,hi in bands:
        count=math.pi*(hi**2-lo**2)*AU**2/(radial*along)*u
        vol=4*math.pi*s*((hi*AU)**3-(lo*AU)**3)/3
        speed=.2*math.sqrt(GM/(AU*(lo+hi)/2))
        hit_rate=count/vol*625*speed
        physical.append(dict(band_AU=[lo,hi],radial_rings=math.floor((hi-lo)*AU/radial),
             occupied_slots=count,along_pitch_m=along/u,inner_outer_elements_per_ring=[int(2*math.pi*r*AU/(along/u)) for r in (lo,hi)],
             mixed_fragment_hit_rate_per_day=hit_rate*86400,mixed_fragment_one_day_branching_100=100*(-math.expm1(-hit_rate*86400)),
             max_fragment_residence_s_for_branching_below_one=-math.log(.99)/hit_rate))
    assert se[1] <= 2/math.sqrt(2000000) and 0 < u <= 1, (avg, se, u, calib)
    primary=avg[2]*L
    gross=sum(x['gross_W'] for x in levels);bus=sum(x['bus_W'] for x in levels)
    rail=sum(x['eligible_nameplate_rail_W'] for x in levels)
    # Single-visit sunlight budget; recurrent primary after stellar re-emission is outside it.
    factor=primary/sum(x['photospheric_W'] for x in levels)
    gross*=factor; bus*=factor; rail*=factor
    sankey=dict(photospheric_first_W=primary,reflected_SW_W=.14*primary,absorbed_W=.86*primary,
                PV_heat_and_curtailment_W=.86*primary-gross,dispatched_cell_W=gross,
                generation_distribution_loss_W=gross-bus,regulated_bus_W=bus,hotel_feeder_conversion_W=bus-rail,
                compute_online_W=rail,orbital_factories_W=0.,engine_W=0.,Earth_W=0.,beams_W=0.,
                compute_final_heat_W=rail,local_surface_factory_generation_excluded=True)
    sig_req=(radial-12)/(math.sqrt(2)*math.sqrt(2)*erfcinv(2/(counts*365.25)))
    return dict(status='Conditional reference geometry. Dense deployment fails graceful-degradation admission.',
           capture_definition='Unique first belt encounter with a photospheric photon, divided by intrinsic solar luminosity. Gray, finite Sun, returning cap photons and recurrent belt encounters traced separately.',
           bands=physical,physical_radial_pitch_m=radial,physical_along_track_pitch_m=along/u,
           occupied_template_fraction=u,along_template_m=along,uniform_sin_latitude_limit=s,inclination_limit_deg=p['inclination_limit_deg'],
           plane_sampling='Uniform node and epoch; sin(i)=sin(i_max)*sqrt(1-U^2), U uniform 0..1. This gives a uniform orbital sin(latitude) density.',
           bare_geometric_fraction=-pv_share*s*math.expm1(-u*total/s),bare_full_grid_geometric_fraction=-pv_share*s*math.expm1(-total/s),
           bare_unshadowed_area_sum_fraction=pv_share*u*total,calibration_target_with_reserve=.10075,design_goal_fraction=.1,first_photospheric_fraction=avg[2],
           first_photospheric_se=se[2],first_any_fraction=avg[3],all_photospheric_encounters=avg[9],mean_all_encounters=avg[8],
           PV_share_of_projected_area=pv_share,vane_projected_m2=vane_projected,cap_slope_pair_radians=slope,control_cap_only_MC_N=avg[0]*L/LIGHT,control_cap_only_MC_sigma_N=se[0]*L/LIGHT,contemporary_parent_slope_stress=dict(slope_mrad=cap['slope_sigma_mrad'],baseline_N=cap['local']['thrust_N'],delta_N=newer[1]*L/LIGHT,delta_error_N=err[1]*L/LIGHT,capture=newer[2],capture_se=err[2]),cap_only_baseline_N=historical,delta_north_N=avg[1]*L/LIGHT,delta_se_N=se[1]*L/LIGHT,
           mixed_north_N=historical+avg[1]*L/LIGHT,thermal_direction_sensitivities=comparison,
           earth_mixed_shortwave=avg[10],earth_mixed_longwave=avg[11],earth_mixed_absorbed_relative_to_bare_SW_albedo_0p3=avg[10]+avg[11]/.7,earth_cap_only_photospheric=avg[4],earth_cap_only_all=avg[5],earth_direct_delta=avg[6],earth_direct_delta_se=se[6],
           earth_all_delta=avg[7],earth_all_delta_se=se[7],earth_mixed_photospheric=avg[4]+avg[6],earth_mixed_all=avg[5]+avg[7],
           pairs=counts,area_m2=counts*A,installed_generator_kg=counts*elem.get('reference_mass_kg',elem['mass_kg']),
           installed_generator_and_compute_kg=counts*(elem.get('reference_mass_kg',elem['mass_kg'])+elem['host_incremental_kg']),
           installed_mass_fraction_Mercury=counts*(elem.get('reference_mass_kg',elem['mass_kg'])+elem['host_incremental_kg'])/C.mercury_mass.to('kg').m,
           nominal_radial_surface_clearance_m=radial-12.,one_expected_inward_tail_per_day_year_sigma_per_asset_m=sig_req,
           sampling=dict(radial_bins_per_band=bins,final_packets=2000000,calibration=calib),
           layers=levels,first_sunlight_Sankey_W=sankey,
           boundary='Mean radiation field, circular sun-normal controlled flight, no attitude tumble, finite load duty, discrete occlusion, eclipse restart or site qualification credited. Angular sky strip Earth scalar tally for spherical absorbers, including both directions; no climate approval.')


if __name__=='__main__':
    export('dense_reference',model())
    export('dense_reference_current_cap',model(current=True))
