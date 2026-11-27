"""Time-ordered 200 km polar overflight screen and receiving-site comparison."""
import math
import numpy as np
from physics import AU, P
from interface import HERE
from scipy.special import j0,j1

def pass_screen(name,process,survive,step=60,owner_hours=None,clearance_deg=10):
    # Deliberate conservative test site at pole. Two circular heliocentric paths and
    # gateway polar plane, including sunlight mask, body occultation and fixed receiver face.
    moon=name=='Moon'
    rad,gm,a,year,pole=(1737400,4.9028e12,1,365.25,-1) if moon else (2439700,2.2032e13,.3871,87.969,1)
    t=np.arange(0,35*86400,step)
    deg=math.pi/180
    ang=t*math.sqrt(gm/(rad+2e5)**3)+.49
    orb=np.stack((np.cos(ang),np.zeros(len(t)),np.sin(ang)),axis=1)
    slant=(rad+2e5)*orb
    slant[:,2]-=pole*rad
    length=np.linalg.norm(slant,axis=1)
    mu=np.maximum(0,pole*slant[:,2]/length)
    planetphase=t*2*math.pi/(year*86400)
    body=a*np.stack((np.cos(planetphase),np.sin(planetphase),np.zeros(len(t))),axis=1)
    ph=t*2*math.pi/(365.25*.94**1.5*86400)+.49
    src=.94*np.stack((np.cos(ph),np.sin(ph)*math.cos(8*deg),np.sin(ph)*math.sin(8*deg)),axis=1)
    gateway=body+(rad+2e5)/AU*orb
    direction=gateway-src
    dd=(direction**2).sum(axis=1)
    b=(src*direction).sum(axis=1)
    tau=np.clip(-b/dd,0,1)
    visible=np.linalg.norm(src+tau[:,None]*direction,axis=1)>.08
    disc=b*b-dd*((src**2).sum(axis=1)-.688**2)
    for sign in (-1,1):
        q=(-b+sign*np.sqrt(np.maximum(0,disc)))/dd
        visible &= ~((disc>0)&(q>0)&(q<1)&(src[:,2]+q*direction[:,2]>.688*math.cos(75*deg)))
    cos=(-direction*orb).sum(axis=1)/np.sqrt(dd)
    body_clear=(cos>=0)|((rad+2e5)*np.sqrt(np.maximum(0,1-cos*cos))>=rad)
    receiver_face=cos>=0   # fixed outward face, explicit separate surface-side RF emitter
    terrain_deg=np.full(len(t),clearance_deg,dtype=float)
    if moon:
        with np.load(HERE.parent/'moon/calcs/site/ridge.npz') as site:
            ridge=np.max(site['split_horizon_deg'],axis=(0,1))
        # Polar tangent-plane azimuth with an assumed local longitude phase; take the
        # highest surveyed horizon among the local split-mast samples in that bin.
        az=(np.arctan2(slant[:,1],-pole*slant[:,0])/deg-t/86400*360/27.3217+222.8524)%360
        terrain_deg=np.maximum(terrain_deg,ridge[az.astype(int)])
    terrain=(mu>0)&(mu>np.sin(terrain_deg*deg))
    first=visible&body_clear&receiver_face
    rear=b>0
    # Deliberately optimistic normalized DC at zenith; constant conversion and no spill credit outside footprint.
    # Monotone small-collector irradiance envelope, valid only for an underfilled central footprint.
    normalized=first*terrain*mu*(2e5/length)**2
    power=normalized*process
    hrs=step/3600
    days=(t//86400).astype(int)
    hours=8 if owner_hours is None else np.asarray(owner_hours)[days%len(owner_hours)]
    demand=np.where((t%86400)<hours*3600,process,survive)
    soc=0.; used=direct=charge=discharge=loss=curtailed=0.
    cap=max(1,process) # 1 h at full process input Wh
    for available,load in zip(power,demand):
        directnow=min(available,load)
        out=min((load-directnow)*hrs,soc*.95)
        store=min((cap-soc)/.94,(available-directnow)*hrs)
        soc+=store*.94-out/.95
        direct+=directnow*hrs
        charge+=store
        discharge+=out
        curtailed+=(available-directnow)*hrs-store
    residual=power.sum()*hrs-(direct+discharge+curtailed+soc+charge*(1-.94)+discharge*(1/.95-1))
    return dict(name=name,duration_days=35,step_s=step,slant_overhead_m=200000,
                slant_horizon_m=math.sqrt((rad+2e5)**2-rad**2),unmasked_visible_fraction=float((mu>0).mean()),
                terrain_and_first_hop_fraction=float((first&terrain).mean()),
                standard_R1_deck_and_all_masks_fraction=float((rear&first&terrain).mean()),
                all_angle_relative_mean=float(normalized.mean()),first_hop_and_fixed_deck_relative_mean=float((rear*normalized).mean()),
                mean_before_storage_W=float(power.mean()),served_mean_W=(direct+discharge)/(35*24),
                demand_mean_W=float(demand.mean()),storage_Wh=cap,storage_end_Wh=soc,curtailed_Wh=curtailed,
                storage_loss_Wh=charge*.06+discharge*(1/.95-1),ledger_residual_Wh=float(residual),
                firm_W=0,production_test_window='8 hours/day' if owner_hours is None else 'owner daily or monthly productive hours distributed at start of each day; chronology within each day assumed',terrain_clearance_deg=clearance_deg,
                first_hop='counterfactual independently facing source to outward gateway face; second face at user always horizontal; terrain clearance as specified')
    
def geo_site():
    # 1 MW diffuse ground delivery concept; priced receiver area follows from an assumed flux ceiling, NOT a transmitter design.
    e=P['round2']['economics']
    load=1e6
    # Hypothesis mean surface spectral flux 1 W/m², optimistic uniform .30 receiver efficiency.
    area=load/(1*.3*.96-.002)
    costs={k:v*area for k,v in e['site_USD_per_m2'].items()}
    total=sum(costs.values())+e['site_fixed_USD']
    return dict(site='illustrative controlled terrestrial receiving parcel, no selected location',
        ground_export_W=load,ground_mean_W_m2=1,aggregate_trial_max_W_m2=2,
        ground_area_m2=area,ground_field_side_m=math.sqrt(area),mean_RF_at_ground_W=area,
        assumed_atmosphere=.95,assumed_capture=.85,assumed_RF_source_eff=.55,
        minimum_GEO_DC_W=area/(.95*.85*.55),ground_USD=costs,
        site_fixed_USD=e['site_fixed_USD'],total_site_USD=total,range_site_USD=[.5*total,2*total],
        source_orbit_m=35786000,simultaneous_links=1,priced_site_only=True,
        ground_PV_assumed_average_W_m2=40,ground_PV_area_for_same_average_m2=25000,
        ground_PV_site_sensitivity_USD=25000*100+1.5e6,
        ground_PV_14h_DC_storage_Wh=14e6/.95,ground_PV_battery_sensitivity_USD=14e6/.95*.20,
        GEO_24h_reserve_Wh=24e6/.95,qualified_earth_export_W=0)
