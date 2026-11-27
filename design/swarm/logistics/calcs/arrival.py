"""Powered parking, site phasing and modular cargo stage sizing; km, s, tonnes."""
from math import ceil, exp, pi, sqrt
import numpy as np
from scipy.integrate import solve_ivp
from numpy.linalg import norm
from trajectories import MERC, RP, DAY, POLE, state, unit, iso
from verification import descent

def maneuver(mu,r,vinf,a,inbound):
    """Back-integrate a velocity-opposed capture, or integrate a prograde departure."""
    sign=-1 if inbound else 1
    def rhs(t,y):
        p=y[:2];v=y[2:]
        return np.r_[v,-mu*p/norm(p)**3+sign*a*unit(v)]
    def asymptote(t,y):
        return np.dot(y[2:],y[2:])-2*mu/norm(y[:2])-vinf**2
    asymptote.terminal=True
    initial=[r,0,0,sqrt(mu/r)]
    flow=solve_ivp(rhs,(0,sign*5000),initial,rtol=2e-10,atol=1.e-10,events=asymptote,method='DOP853')
    if not flow.t_events[0].size: raise ArithmeticError('failed energy match')
    dt=flow.t[-1]; y=flow.y[:,-1];p,v=y[:2],y[2:]
    evec=((v@v-mu/norm(p))*p-(p@v)*v)/mu
    nu=sign*np.arccos(-1/norm(evec));e=unit(evec);q=np.array([-e[1],e[0]])
    direction=unit(-np.sin(nu)*e+(norm(evec)+np.cos(nu))*q)
    reverse=solve_ivp(rhs,(dt,0),y,rtol=2e-10,atol=1e-10,method='DOP853').y[:,-1]
    assert norm(reverse[:2]-initial[:2])<.001
    return dict(command_kms=a*abs(dt),duration_s=abs(dt),ignition_or_cutoff_radius_km=norm(p),closure_m=1000*norm(reverse[:2]-initial[:2]),angle_rad=np.arctan2(direction[1],direction[0]))

def stage(load,dv,kind,accel=12):
    # Identical tank pairs; 2.0% ullage included in the geometry; 0.4% unusable propellant.
    hydro=kind=='hydrolox'; isp=445 if hydro else 320
    cap=12 if hydro else 10
    engine=.52 if hydro else .14
    thrust=450 if hydro else 100
    pods=engines=1
    for _ in range(100):
        rows={'tank_pair':pods*(.72 if hydro else .53),'valves_and_feeds':pods*.12,
              'pod_truss':pods*.18,'engine':engines*engine,'avionics_power_and_thermal':.42,'separation_ring':.22}
        dry=sum(rows.values()); ratio=exp(dv/(.00980665*isp))
        prop=(ratio-1)*(load+dry)/(1-.004*ratio)
        wet=load+dry+prop
        p=max(pods,ceil(prop/cap)); n=max(engines,ceil(wet*accel/thrust))
        if (p,n)==(pods,engines):break
        pods,engines=p,n
    else:raise ArithmeticError('tank sizing diverged')
    assert prop<=pods*cap and engines*thrust>=wet*accel and abs(.00980665*isp*np.log(wet/(load+dry+.004*prop))-dv)<1e-8
    return dict(kind=kind,downstream_t=load,command_kms=dv,stage_dry_t=dry,prop_t=prop,wet_stack_t=wet,tank_pairs=pods,engines=engines,component_t=rows,trapped_t=.004*prop)

def stack(load,dv,kind,n,accel):
    stages=[]
    for _ in range(n):
        s=stage(load,dv/n,kind,accel);load=s['wet_stack_t']; stages.append(s)
    return stages

def lander():
    # 10 t net industrial module; add crane and independently dark-surviving supplies.
    final=10+6.4+1.2+.65+1.35+2.1
    engines=14
    # Landed tanks, engines, fed structure and their trapped mass remain on the surface.
    for _ in range(15):
        land=stage(final,3.75,'storable',0)
        land['engines']=engines
        if abs(land['component_t']['engine']-engines*.14)>.001:
            land=stage(final+(engines-1)*.14,3.75,'storable',0)
        break
    # Stage counted 1 engine; extra engines are physical payload in this calculation.
    land['engines']=engines
    land['component_t']['engine']=engines*.14
    land['stage_dry_t']+=(engines-1)*.14
    land['downstream_t']=final
    touchdown=land['stage_dry_t']+final+land['trapped_t']
    # verification.descent uses ideal final mass at design dv; include trapped prop there.
    burn=descent(MERC,RP-300,RP,touchdown,320,.00980665,(engines-1)*100,3.75)
    assert burn['ideal_commanded_dv_kms']+.08<=3.75
    return land,burn

def site(route,cap,burn):
    incoming=unit(np.array(route['arrival_vinf_vector']));normal=unit(np.cross(incoming,POLE))
    along=unit(np.cross(normal,incoming));a=cap['angle_rad']
    ex=np.cos(a)*incoming-np.sin(a)*along;ey=np.sin(a)*incoming+np.cos(a)*along
    phi=np.arctan2(POLE@ey,POLE@ex)
    lat=np.deg2rad(85);r=RP-300; omega=sqrt(MERC/RP**3)
    coast=pi*sqrt(((RP+r+30)/2)**3/MERC)
    node=unit(np.cross([0,0,1],POLE));ortho=np.cross(POLE,node)
    candidates=[]
    for angle in [phi+pi/2-lat,phi-pi/2+lat]:
        direction=np.cos(angle)*ex+np.sin(angle)*ey
        longitude=np.arctan2(direction@ortho,direction@node)
        first=(angle-pi-burn['downrange_km']/r)%(2*pi)
        t=(first+2*pi*np.arange(1,3500))/omega+coast+burn['duration_s']
        jd=route['arrival_JD']+t/DAY
        w=np.deg2rad(329.5988+6.1385108*(jd-2451545))
        err=np.angle(np.exp(1j*(longitude-w)))
        sun=-state('mercury',jd)[0]
        sun/=norm(sun,axis=1)[:,None]
        elevation=np.rad2deg(np.arcsin(sun@direction))
        separation=abs(err)*r*np.cos(lat)
        valid=np.where((separation<2.5)&(elevation>2)&(t/DAY<190))[0]
        for i in valid[:1]:
            candidates.append(dict(site_deg=[85,0],JD_TDB=jd[i],date=iso(jd[i]),wait_days=t[i]/DAY,
              crossrange_km=separation[i],solar_elevation_deg=elevation[i],assumed_divert_kms=.08,
              polar_inclination_deg=90,orbit_count=int(i+1)))
    return min(candidates,key=lambda c:c['wait_days']) if candidates else None

def solve(route,landing,burn):
    capture=maneuver(MERC,RP,route['arrival_vinf_kms'],.012,True)
    departure=maneuver(398600.4355,6778.14,route['departure_vinf_kms'],.018,False)
    target=site(route,capture,burn)
    stages=stack(landing['wet_stack_t'],capture['command_kms']+.20,'storable',3,12)
    stages+=stack(stages[-1]['wet_stack_t'],departure['command_kms']+.16,'hydrolox',3,18)
    return dict(route=route['route'],departure=route['departure'],arrival=route['arrival'],departure_burn=departure,capture=capture,site=target,stages_from_payload=stages,initial_LEO_t=stages[-1]['wet_stack_t'],year=route['year'])
