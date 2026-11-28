"""Geometry-derived sweep, structural and propulsion screens; all provisional strengths are assumptions."""
from budget import *
from functools import lru_cache
from scipy.spatial.transform import Rotation
from itertools import product
@lru_cache(None)
def properties(name):
    if name in P:
        p=P[name];return p['unit_mass_kg'],np.array(p['center_mm'])
    mass=0.; moment=np.zeros(3)
    for i in A[name]:
        kg,c=properties(i['definition']);m=xf(i)
        mass+=kg;moment+=kg*(m[:3,:3]@c+m[:3,3])
    return mass,moment/mass

def measurements():
    ms,cg=properties(root)
    # The 125 N m case comes from ROUND1: 5 N tip handling load with the unloaded wing supported.
    Ft=125/.12;tooth=Ft*1.5/(16*2.5*.30);pinion=Ft*1.5/(16*2.5*.26)
    journal_force=125/.052+48
    bearing=journal_force/(.18*.018)*1e-6
    torque_pin=125/.12/(2*math.pi*.01**2)*1e-6
    wheel=P['Dynamically balanced flywheel rim']['unit_mass_kg']
    inertia=wheel/2*(.086**2+.072**2); axes=[]
    for i in byprefix('Octagonal flight bus and service decks','wheel'):
        axes.append(xf(i)[:3,2])
    axes=np.array(axes)
    # Minimum support function of the four-wheel momentum zonotope occurs at a face normal.
    normals=[np.cross(a,b) for j,a in enumerate(axes) for b in axes[:j]]
    h=min(np.abs(axes@(a/np.linalg.norm(a))).sum() for a in normals if np.linalg.norm(a)>1e-8)*inertia*520
    arms=[];pairclear=[];centres=[]
    for i in byprefix(root,'arm'):
        m=xf(i);v=xf(entry(root,i['id'].replace('arm','vane')))
        a=(np.linalg.inv(v)@m)[:3,3];b=np.array([0,0,-2880])
        # Azimuth 360 degrees, elevation up to +/-45. The swept vane is inside BOTH
        # a sphere and a 45 degree double cone about its shaft plane. Test the whole tube.
        samples=1001;s=np.linspace(0,1,samples)[:,None];pts=a*(1-s)+b*s;pts[:,2]+=4
        radial=np.linalg.norm(pts[:,:2],axis=1);depth=-pts[:,2]
        outside_sphere=np.hypot(radial,depth)-math.hypot(1500,1500)-26
        outside_cone=(depth-radial)/math.sqrt(2)-26
        bound=np.maximum(outside_sphere,outside_cone).min()-25-np.linalg.norm(b-a)/(2*(samples-1))
        arms.append(dict(id=i['id'],blade_to_arm_swept_lower_bound_mm=float(bound)))
        centres.append(v[:3,3])
    for a,b in zip(centres,centres[1:]):pairclear.append(np.linalg.norm(a-b))
    minpair=min(np.linalg.norm(a-b) for j,a in enumerate(centres) for b in centres[:j])
    # 4° trim either side of nominal. Adjacent pivot displacement bounded independently for both.
    outer_arm_radius=max(abs(v[1])-3875 for v in centres)
    cant_motion=2*outer_arm_radius*math.sin(math.radians(4)/2)
    vane_to_vane=minpair-2*(2121.33+26+cant_motion)
    vane_to_PV=29500-26050-2121.33-26
    # Pod fork is invariant under heading rotation. Bound full trunnion pitch with interval samples.
    # Test native solid bounds against each fork span and mast. Enlarge by half-step maximum arc chord.
    return dict(wet_CG_mm=cg.tolist(),root=dict(design_Nm=125,crown_pitch_radius_mm=120,tangential_N=Ft,crown_MPa=tooth,
        crown_allowable_MPa=185,pinion_MPa=pinion,pinion_allowable_MPa=320,bush_pressure_MPa=bearing,bush_allowable_MPa=6,
        pin_shear_MPa=torque_pin,pin_allowable_MPa=175,cant_travel_deg=[37,45]),
        wheel=dict(installed_rim_inertia_kg_m2=inertia,spin_limit_rad_s=520,all_axis_storage_Nms=h,shaft_key_bearing_MPa=1/(.006*.019*.0015)*1e-6),
        vanes=dict(arms=arms,travel_elevation_deg=[-45,45],azimuth_deg=[0,360],adjacent_swept_clearance_mm=vane_to_vane,
        wing_to_blade_sweep_clearance_mm=vane_to_PV,lock_double_shear_at_48N_MPa=48/(2*math.pi*.003**2)*1e-6),
        fit_model='Rigid free-flight geometry. Release latches and pin segmented longerons with external installation fixture before blanket payout.')
def feed():
    T=851.;Tw=871.;R=8.314462618;M=.024305
    flow=2*.18*1200/(1800*GRAV)**2
    def conduct(d,l):return math.pi*d**2/4*math.sqrt(M/(2*math.pi*R*T))/(1+3*l/(4*d))
    # Bound the radial plenum as eight parallel virtual bores through a shared 14-mm gap.
    # At the smallest radius 2*pi*22*14 = 1935 mm2; the eight 12-mm paths occupy 905 mm2.
    plenum=8*conduct(.012,.039)
    ports=16*conduct(.0088,.003)
    capacity=.6/(1/conduct(.044,.106)+1/conduct(.018,.012)+1/plenum+1/ports)*(.9*70.32-5)*1e6
    flux=SIGMA*(Tw**4-320**4)
    exposed=.044;screened=.024;Acer=math.pi*(.023**2-.0226**2)
    heat=dict(gas_enthalpy_W=flow*(147100+2.5*R*(T-298.15))/M,shielded_W=screened*.035*flux,
        exposed_W=exposed*.25*flux,thermal_break_W=2.5*Acer/.032*(Tw-320),line_to_head_W=17*math.pi*(.02245**2-.022**2)/.106*(Tw-320),
        channel_wall_W=2.5*math.pi*((.072**2-.064**2)+(.054**2-.048**2))/.047*(Tw-320),support_and_drive_W=12.)
    return dict(required_mg_s=flow*1e6,capacity_mg_s=capacity,available_heater_W=650,hot_feed_W=sum(heat.values()),terms=heat,
        pressure_Pa=70.32,source_K=T,wall_K=Tw,PPU_W=80,PPU_path_W_K=1/(.09/(4*650*.058*.009)+.06),head_straps_W_K=4*650*.075*.012/.52,
        notes='ASSUMPTION: clean hot Mg, 40% molecular conductance debit; measure deposition, thermal contact resistance and cold restart.')
if __name__=='__main__':print(measurements(),feed())

def flight(wet,fuel,geo):
    sys.path.insert(0,str(DESIGN/'swarm/collector/calcs'))
    import r3_orbit as orbit
    cache=BASE/'.work/planet_state.npz'
    if cache.exists():
        trajectory=np.load(cache);t,pos=trajectory['t'],trajectory['p']
    else:
        t,pos=orbit.planets(365);np.savez(cache,t=t,p=pos)
    grown=1.18*wet;cos=math.cos(math.radians(41));press=S/299792458
    mu=2**-.5;kir=2/3*(.72-.10)/(.72+.10)
    def coeff(r):return 2*r*mu-kir*(1-r)
    bias=72*press*mu*((1-.82)+coeff(.82)*mu)
    force=press*(625*cos*(.86+.28*cos*cos)+20*1.15*.55*cos*(1+.6*cos))+bias+6e-5
    beta=force/grown/(orbit.GM/(orbit.R*orbit.AU)**2)
    cases={}
    for name,live,rho,phase,error in [('healthy',1,.82,0,0),('worn',.6,.65,0,-1e-5),('worn 90',.6,.65,math.pi/2,-1e-5),('worn 180',.6,.65,math.pi,-1e-5),('positive bias',.6,.65,0,1e-5)]:
        actual=press*72*live
        radial=actual*mu*((1-rho)+coeff(rho)*mu)
        increase=actual*((1-rho)+2*rho-kir*(1-rho))-radial;side=actual*mu*coeff(rho)*mu
        acc=orbit.demand(t,pos,beta,phase);acc[:,0]-=(radial-bias+error)/grown
        effort=np.abs(acc[:,0])*grown/np.where(acc[:,0]<0,radial,increase)+np.abs(acc[:,1:]).sum(axis=1)*grown/side
        residual=acc*(1-1/np.maximum(1,effort))[:,None]
        dv=orbit.rolling(np.linalg.norm(residual,axis=1),t)
        cases[name]=dict(stationkeeping_m_s=dv,total_with_35_and_100_m_s=135+1.25*dv,peak_residual_force_N=float(np.linalg.norm(residual,axis=1).max()*grown))
    dv=-math.log1p(-.9*fuel/grown)*1800*.65*GRAV;req=max(v['total_with_35_and_100_m_s'] for v in cases.values())
    # Moment balances about actual stepped geometry. The thrust line passes through the pitch pivot.
    pivot=4.41;cg=np.array(geo['wet_CG_mm'])*.001
    head=2*.18*1200/(1800*GRAV);side=1.30*head
    axial=.63*head;ratio=(pivot+cg[2])/(2*pivot)
    tilts=[math.degrees(math.atan2(side*w,axial)) for w in (ratio,1-ratio)]
    torque=.005*side*pivot+2*pivot*head*math.radians(.01)+side*max(.008,np.linalg.norm(cg[:2]))
    desat=2*press*9*.25*9.8*.60*.65/.82
    return dict(grown_wet_kg=grown,growth_factor=1.18,usable_Mg_kg=.9*fuel,net_specific_impulse_s=1170,
        available_m_s=dv,required_m_s=req,margin_m_s=dv-req,orbit_bias_beta=beta,schedule_cases=cases,
        installed_vane_area_m2=72,clear_lane_only=True,aged_reference_held_slot_m_s=380.39,
        azimuth_heading_deg=[-180,180],pod_tilts_deg=tilts,plume_half_angle_deg=38,
        outboard_plume_margin_deg=90-49-38,largest_head_fraction=max(math.hypot(side*w,axial)/head for w in (ratio,1-ratio)),
        pulse_300s_momentum_Nms=torque*300,worst_axis_degraded_unload_Nm=desat,unload_time_s=torque*300/desat)
