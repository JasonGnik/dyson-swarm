"""Free multi-epoch eight-planet tracks, control envelopes, transfer crossings and failures."""
import numpy as np
from scipy.integrate import solve_ivp
from r2_io import *
sys.path.insert(0,str(DESIGN/'sim'))
from nbody import make_sim, GM_PLANETS

P=params()
RADII=P['study_radii_AU'][:-1]
BANDS=[(.54,.56),(.64,.66),(.82,.94)]
INC=math.radians(P['active_plane_inclination_deg'])

def service_tracks(epoch,area_per_mass):
    sim=make_sim(integrator='ias15')
    sim.integrate(epoch)
    def sun_state():
        b=sim.particles[0]
        return np.array(b.xyz),np.array(b.vxyz)
    origin,vs=sun_state()
    beta=[]; n=[]; phase=[]
    for i,r in enumerate(RADII):
        proj=min(1,(r/.65)**2)
        b=SOL*area_per_mass*proj*1.15/(LIGHT*(GM/AU**2))
        beta.append(b); n.append(math.sqrt(sim.G*(1-b)/r**3)); phase.append(.45+.46*i)
        ph=phase[-1]
        pos=origin+r*np.array([np.cos(ph),np.sin(ph)*np.cos(INC),np.sin(ph)*np.sin(INC)])
        vel=vs+r*n[-1]*np.array([-np.sin(ph),np.cos(ph)*np.cos(INC),np.cos(ph)*np.sin(INC)])
        sim.add(x=pos[0],y=pos[1],z=pos[2],vx=vel[0],vy=vel[1],vz=vel[2])
    sim.N_active=9
    def srp(pointer):
        ps=pointer.contents.particles
        for i,b in enumerate(beta):
            body=ps[9+i]; sun=ps[0]
            x,y,z=body.x-sun.x,body.y-sun.y,body.z-sun.z
            f=sim.G*b/(x*x+y*y+z*z)**1.5
            body.ax+=f*x;body.ay+=f*y;body.az+=f*z
    sim.additional_forces=srp
    rs=np.asarray(RADII); dv=np.zeros((3,len(rs)));maxerr=np.zeros(len(rs)); prev=None
    for day in range(1097):
        dt=day/365.25
        sim.integrate(epoch+dt)
        ps=sim.particles; origin=np.array(ps[0].xyz)
        planets=np.array([p.xyz for p in ps[1:9]])-origin
        free=np.array([p.xyz for p in ps[9:]])-origin
        ph=np.array(phase)+np.array(n)*dt
        ideal=rs[:,None]*np.stack([np.cos(ph),np.sin(ph)*np.cos(INC),np.sin(ph)*np.sin(INC)],axis=1)
        vec=planets[None,:,:]-ideal[:,None,:]
        acc=np.sum(np.array(GM_PLANETS)[None,:,None]*1e9/AU**2*(vec/np.linalg.norm(vec,axis=2)[:,:,None]**3-planets/np.linalg.norm(planets,axis=1)[:,None]**3),axis=1)
        mag=np.linalg.norm(acc,axis=1)
        if day:
            dv[min(2,(day-1)//365)]+=.5*(prev+mag)*86400
        prev=mag;maxerr=np.maximum(maxerr,np.abs(np.linalg.norm(free,axis=1)-rs)*AU)
    return [dict(epoch_J2000_plus_yr=epoch,r_AU=r,beta=beta[i],years=1096/365.25,
        free_radial_error_km=maxerr[i]/1000,ideal_planet_dv_m_s_yr=dv[:,i].tolist()) for i,r in enumerate(RADII)]

def transfers(epoch):
    # Parking-to-ring conic experiment launched from just outside Mercury's Hill sphere.
    # Kepler positions along leg and moving eight-planet ephemeris, no claim of powered capture.
    sim=make_sim(integrator='ias15');sim.integrate(epoch)
    ps=sim.particles; x=np.array(ps[1].xyz)-ps[0].xyz;v=np.array(ps[1].vxyz)-ps[0].vxyz
    q=np.linalg.norm(x); axis=x/q; h=np.cross(x,v);h/=np.linalg.norm(h); ay=np.cross(h,axis)
    rows=[]
    for r in RADII:
        a=(r+q)/2;e=(r-q)/(r+q)
        E=np.linspace(0,np.pi,400)
        pos=a*((np.cos(E)-e)[:,None]*axis+np.sqrt(1-e*e)*np.sin(E)[:,None]*ay)
        times=(E-e*np.sin(E))*math.sqrt(a**3/sim.G)
        # Geometrical conic from actual Mercury radius and plane. Record lane intersections.
        radii=np.linalg.norm(pos,axis=1)
        caplat=np.rad2deg(np.arcsin(pos[:,2]/radii))
        prox={'Venus':math.inf,'Earth':math.inf}
        local=sim.copy()
        for ti,point in zip(times,pos):
            local.integrate(epoch+ti)
            for j,k in [(2,'Venus'),(3,'Earth')]:
                prox[k]=min(prox[k],float(np.linalg.norm(point-(np.array(local.particles[j].xyz)-local.particles[0].xyz))))
        crossed=[]
        for lo,hi in BANDS:
            inside=(radii>=lo)&(radii<=hi)
            if inside.any():
                sel=np.flatnonzero(inside)
                crossed.append(dict(radial_band_AU=[lo,hi],days_in_band=(times[sel[-1]]-times[sel[0]])*365.25,
                    max_abs_latitude_deg=max(abs(caplat[inside]))))
        j=np.argmin(abs(radii-.688))
        rows.append(dict(epoch=epoch,target_AU=r,departure_mercury_AU=q,transfer_days=times[-1]*365.25,
            crossed_bands=crossed,min_planet_distance_AU=prox,cap_crossing_lat_deg=caplat[j] if r>=.688 else None,
            ideal_arrival_circularization_m_s=(math.sqrt(GM/(r*AU))-math.sqrt(GM/AU*(2/r-1/a))),
            status='unpowered solar two-body leg, eight-planet positions sampled. Mercury escape, capture, thrust, avoidance and checkout external.'))
    return rows

def formation(area_mass,r=.65):
    n=math.sqrt(GM/(r*AU)**3)
    p=2000.; body=P['envelope_radius_m']
    srp=SOL/r**2/LIGHT*area_mass*1.15
    rows=[]
    for name,frac,duration,repair in [('normal',.01,0,True),('sensor_dropout',.05,3600,True),
         ('power_and_attitude_loss',1,86400,True),('one_wing_off',.25,14400,True),('unresponsive_failed_disposal',1,10*86400,False)]:
        # Linear Hill frame for displaced body; second body remains on ideal reference.
        # Measure position relative to its own slot, then distance to both adjacent reserved slots.
        def acc(t,y):
            x,ypos,z,vx,vy,vz=y
            closed=(t>=duration and repair)
            cmd=np.array([-x/240**2-2*vx/240,-ypos/240**2-2*vy/240,-z/240**2-2*vz/240]) if closed else np.zeros(3)
            norm=np.linalg.norm(cmd)
            if norm>1e-4: cmd*=1e-4/norm
            return [vx,vy,vz,3*n*n*x+2*n*vy+srp*(.01 if closed else frac)+cmd[0],-2*n*vx+cmd[1],-n*n*z+cmd[2]]
        end=max(86400,duration+86400 if repair else duration)
        sol=solve_ivp(acc,(0,end),[0]*6,max_step=90,rtol=1e-6,atol=1e-7)
        xyz=sol.y[:3,:].T
        dist=np.linalg.norm(xyz,axis=1)
        gap=np.min([np.min(np.linalg.norm(xyz-v,axis=1)) for v in np.array([[p,0,0],[-p,0,0],[0,p,0],[0,-p,0]])])
        ix=np.flatnonzero(dist>(p/2-body))
        rows.append(dict(case=name,outage_s=duration,max_excursion_m=float(dist.max()),end_excursion_m=dist[-1],minimum_neighbor_center_m=float(gap),
            first_slot_boundary_s=float(sol.t[ix[0]]) if len(ix) else None,collision_with_sampled_neighbor=bool(gap<2*body)))
    return rows

def traffic_limits():
    out=[]
    for lo,hi in BANDS:
        p=P['trial_lane_pitch_m'];s=math.sin(math.radians(12));mid=(lo+hi)/2
        N=math.pi*((hi*AU)**2-(lo*AU)**2)/p**2
        volume=4*math.pi*s*((hi*AU)**3-(lo*AU)**3)/3
        rate=N/volume*math.pi*P['envelope_radius_m']**2*.2*math.sqrt(GM/(mid*AU))*YEAR
        rows=[]
        for days in [1,4,30,365.25,3652.5]:
            for k in [10,100,1000]:
                u=min(1,-math.log1p(-1/k)/(rate*days/365.25))
                rows.append(dict(residence_days=days,damaging_fragments=k,max_subcritical_fraction=u,
                               full_density_one_generation=k*(-math.expm1(-rate*days/365.25))))
        out.append(dict(band_AU=[lo,hi],pitch_m=p,rings=math.floor((hi-lo)*AU/p),geometric_slots=N,
            inner_slots_per_ring=math.floor(2*math.pi*lo*AU/p),outer_slots_per_ring=math.floor(2*math.pi*hi*AU/p),
            full_density_collision_rate_per_fragment_yr=rate,thresholds=rows,demonstrated_dense_admission=0))
    return out

def fragment_orbits(radius=.88,number=8192):
    # Isotropic fragment kicks in the parent RTN frame. Screen complete two-body
    # radial and inclination envelopes, which include returns on every revolution.
    rng=np.random.default_rng(771)
    iso=rng.normal(size=(number,3));iso/=np.linalg.norm(iso,axis=1)[:,None]
    r=radius*AU; v0=math.sqrt(GM/r)
    rt=np.array([1.,0.,0.]);along=np.array([0.,math.cos(INC),math.sin(INC)])
    norm=np.cross(rt,along);ans=[]
    for speed in [1.,10.,100.,1000.]:
        vel=v0*along+speed*(iso[:,0,None]*rt+iso[:,1,None]*along+iso[:,2,None]*norm)
        h=np.cross(r*rt,vel);ecc=np.linalg.norm(np.cross(vel,h)/GM-rt,axis=1)
        a=1/(2/r-(vel*vel).sum(axis=1)/GM)
        per=a*(1-ecc)/AU;apo=a*(1+ecc)/AU
        tilt=np.degrees(np.arccos(h[:,2]/np.linalg.norm(h,axis=1)))
        retained=(per>=.82)&(apo<=.94)&(tilt<=12)&(a>0)
        ans.append(dict(speed_m_s=speed,draws=number,wholly_inside_external_belt_fraction=float(retained.mean()),
            bound_fraction=float(np.mean(a>0)),min_perihelion_AU=min(per),max_aphelion_AU=max(apo),max_inclination_deg=max(tilt)))
    return ans

def main():
    col=peer('collector/out/element.json')
    ratio=col['area_m2']/col['mass_kg']
    put('traffic',dict(ephemeris='JPL mean elements at J2000 integrated with REBOUND IAS15; epochs share the same massive initial system; 3 yr/day samples per epoch',
        mass_basis='generator alone for conservative SRP response',area_mass_m2_kg=ratio,
        orbital_tracks=sum([service_tracks(y,ratio) for y in P['epochs_years_since_J2000']],[]),
        freight_crossings=sum([transfers(y) for y in P['epochs_years_since_J2000']],[]),
        formation_faults=formation(ratio),fragment_ballistic_retention=fragment_orbits(),lanes=traffic_limits(),
        failure_assumptions='2000 m center pitch, 60 m bounding radius. 1e-4 m/s² independent restoration controller saturates. Actual SRP/attitude response, braking authority and fragment spectrum unverified.',
        provenance_inputs={str(p.relative_to(DESIGN)):digest(p) for p in [DESIGN/'sim/nbody.py',SWARM/'collector/out/element.json']}))
if __name__=='__main__':main()
