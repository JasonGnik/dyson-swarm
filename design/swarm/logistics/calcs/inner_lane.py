"""Time-dependent modified Kepler orbits, inverse-dynamics electric thrust and propellant."""
from math import sqrt, acos, pi
import numpy as np
from scipy.integrate import cumulative_trapezoid, solve_ivp
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation, Slerp
from numpy.linalg import norm
from trajectories import MU, DAY, AU, jan, state, iso, unit

def electric(origin,year,radius,years,final_kg,ve=29.42,eta=.57,boosted=False):
    # Match a two-body outgoing hyperbola at a finite planetary patch radius.
    earth=origin=='earth';gm,rp,soi=(398600.4355,6778.14,924000) if earth else (22031.87,2739.7,112000)
    departure=jan(year)+120
    vinf=.9
    tilt=np.deg2rad(23.439291+8)
    normal=np.array([0,-np.sin(tilt),np.cos(tilt)])
    if boosted:
        from scipy.optimize import brentq
        departure=brentq(lambda jd:state(origin,jd)[0]@normal,jan(year)+55,jan(year)+115)
        pos,vel=state(origin,departure)
        transfer_a=(norm(pos)+.70*AU)/2
        target=sqrt(MU*(2/norm(pos)-1/transfer_a))*unit(np.cross(normal,pos))
        excess=target-vel
        vinf=norm(excess)
    h=rp*sqrt(vinf**2+2*gm/rp)
    ecc=1+rp*vinf**2/gm; ah=gm/vinf**2
    hyp=np.arccosh((soi/ah+1)/ecc)
    escape_days=(ecc*np.sinh(hyp)-hyp)*sqrt(ah**3/gm)/DAY
    epoch=departure+escape_days
    pos,vel=state(origin,epoch)
    ru=unit(excess) if boosted else unit(vel)*( -1 if earth else 1)
    transverse=unit(np.cross(unit(np.cross(pos,vel)),ru))
    r0=pos+soi*ru;v0=vel+sqrt(vinf**2+2*gm/soi-(h/soi)**2)*ru+h/soi*transverse
    a0=1/(2/norm(r0)-v0@v0/MU)
    k=unit(np.cross(r0,v0));ev=np.cross(v0,np.cross(r0,v0))/MU-unit(r0)
    e0=norm(ev);x=unit(ev);y=np.cross(k,x)
    E0=np.arctan2((r0@y)/(a0*sqrt(1-e0*e0)),(r0@x)/a0+e0)
    M0=E0-e0*np.sin(E0)
    # ARCH's lane ascending node is the vernal equinox in the ecliptic.
    tilt=np.deg2rad(23.439291+8)
    normal=np.array([0,-np.sin(tilt),np.cos(tilt)])
    # Rotate initial axes without twisting the argument of periapsis.
    axis=np.cross(k,normal);rot=Rotation.from_rotvec(unit(axis)*acos(np.clip(k@normal,-1,1)))
    base=np.stack((x,y,k),axis=1)
    frames=Slerp([0,1],Rotation.from_matrix([base,rot.as_matrix()@base]))
    n=int(np.ceil(years*365.25*4))+1
    t=np.linspace(0,years*365.25*DAY,n);u=t/t[-1]
    blend=u**3*(10+u*(-15+6*u))
    a=a0+(radius*AU-a0)*blend;e=e0*(1-blend)
    motion=np.sqrt(MU/a**3);mean=M0+cumulative_trapezoid(motion,t,initial=0)
    E=mean.copy()
    for _ in range(7): E-=(E-e*np.sin(E)-mean)/(1-e*np.cos(E))
    axes=frames(np.clip(blend,0,1)).as_matrix()
    r=axes[:,:,0]*(a*(np.cos(E)-e))[:,None]+axes[:,:,1]*(a*np.sqrt(1-e*e)*np.sin(E))[:,None]
    vf=unit(np.cross(normal,r[-1]))*sqrt(MU/(radius*AU))
    spline=CubicSpline(t,r,bc_type=((1,v0),(1,vf)))
    # Inverse commands include continuous steering to rendezvous in position AND velocity.
    v=spline(t,1);g=-MU*r/norm(r,axis=1)[:,None]**3
    acc=spline(t,2)-g
    # Planetary differential gravity and sunlight on the deployed collector enter the demand.
    gravities={'earth':398600.4355,'mercury':22031.87,'venus':324858.59}
    def disturbance(rr,positions):
        out=4.56e-9*1.15*(625/final_kg)*AU**2*rr/norm(rr,axis=-1,keepdims=True)**3
        for body,rb in positions.items():
            sep=rb-rr
            out+=gravities[body]*(sep/norm(sep,axis=-1,keepdims=True)**3-rb/norm(rb,axis=-1,keepdims=True)**3)
        return out
    planets={b:state(b,epoch+t/DAY)[0] for b in gravities}
    acc-=disturbance(r,planets)
    # Independent fourth-order integration of command plus natural acceleration.
    # Pre-sample each spline polynomial; internal steps land on every spline knot.
    fine=np.linspace(0,t[-1],(len(t)-1)*8+1); step=2*(fine[1]-fine[0])
    track=spline(fine); nat=-MU*track/norm(track,axis=1)[:,None]**3
    pp={b:state(b,epoch+fine/DAY)[0] for b in gravities}
    cmd=spline(fine,2)-nat-disturbance(track,pp)
    # Integrate the identical external acceleration table, updating solar gravity at actual position.
    external=cmd+disturbance(track,pp)
    rr=r0.copy();vv=v0.copy()
    def force(point,idx):
        return external[idx]-MU*point/(point@point)**1.5
    for i in range(0,len(fine)-2,2):
        k1=force(rr,i);p2=vv+step*k1/2
        k2=force(rr+step*vv/2,i+1);p3=vv+step*k2/2
        k3=force(rr+step*p2/2,i+1);p4=vv+step*k3
        k4=force(rr+step*p3,i+2)
        rr+=step*(vv+2*p2+2*p3+p4)/6
        vv+=step*(k1+2*k2+2*k3+k4)/6
    residual=norm(rr-r[-1]);vres=norm(vv-vf)
    magnitude=norm(acc,axis=1);imp=cumulative_trapezoid(magnitude,t,initial=0);dv=imp[-1]
    m=(final_kg*np.exp((dv-imp+.15)/ve))
    power=m*magnitude*1000*ve*1000/(2*eta)
    flux_radius=norm(r,axis=1)/AU
    clear={}
    for body in ['earth','venus','mercury']:
        rb,_=state(body,epoch+t/DAY)
        use=t>10*DAY if body==origin else np.ones(n,bool)
        clear[body]=float(np.min(norm(r[use]-rb[use],axis=1)))
    return dict(origin=origin,departure_C3_km2_s2=vinf**2,boosted=boosted,parking_departure=iso(epoch-escape_days),escape_coast_days=escape_days,departure_patch_JD=epoch,arrival_JD=epoch+t[-1]/DAY,arrival=iso(epoch+t[-1]/DAY),
        years=years,ring_AU=radius,lane_inclination_ecliptic_deg=8,impulse_kms=dv,reserve_kms=.15,
        flight_gas_kg=m[0]-final_kg,peak_thruster_kW=max(power)/1000,peak_at_1AU_equivalent_kW=max(power*flux_radius**2)/1000,
        peak_thrust_N=max(m*magnitude)*1000,electric_MWh=(m[0]-final_kg)*(ve*1000)**2/(2*eta)/3.6e9,
        final_stack_kg=final_kg,minimum_solar_distance_AU=min(flux_radius),closest_body_after_patch_km=clear,
        propagated_position_error_km=residual,velocity_error_ms=vres*1000,arrival_position_km=r[-1].tolist(),arrival_velocity_kms=vf.tolist(),
        approach='one co-manifested generator, feeder and customer; circular local velocity and phase matched',patch_escape_kms=sqrt(vinf**2+2*gm/rp)-sqrt(gm/rp))
