"""One free element + a separate prescribed-path control calculation. J2000 initial states."""
import math
import numpy as np
import rebound
import reboundx
from ledger import AU, GM, LIGHT, YEAR

ELEMENTS="https://ssd.jpl.nasa.gov/planets/approx_pos.html"
MASSES="https://ssd.jpl.nasa.gov/astro_par.html"
FORCE="https://reboundx.readthedocs.io/en/latest/effects.html#radiation-forces"
# Table 1: a, e, I, L, longitude of perihelion, node; final column GM (km^3/s^2).
PLANETS=[
    (.38709927,.20563593,7.00497902,252.25032350,77.45779628,48.33076593,22031.868551),
    (.72333566,.00677672,3.39467605,181.97909950,131.60246718,76.67984255,324858.592),
    (1.00000261,.01671123,-.00001531,100.46457166,102.93768193,0.,403503.235625),
    (5.202887,.04838624,1.30439695,34.39644051,14.72847983,100.47390909,126712764.1)]
def integrate(r,beta,years=100,steps=180,planet_rows=PLANETS):
    s=rebound.Simulation()
    s.G=GM*YEAR**2/AU**3
    s.integrator="ias15"
    s.add(m=1)
    sun=s.particles[0]
    for a,e,i,lon,peri,node,mu in planet_rows:
        s.add(primary=sun,m=mu*1e9/GM,a=a,e=e,inc=math.radians(i),Omega=math.radians(node),
              omega=math.radians(peri-node),M=math.radians(lon-peri))
        sun=s.particles[0]
    inclination=math.radians(8) # test assumption, zero node and zero initial longitude
    normal=np.array([0,math.cos(inclination),math.sin(inclination)])
    xaxis=np.array([1.,0.,0.])
    omega=math.sqrt(s.G*(1-beta)/r**3)
    s.add(x=r,vy=r*omega*normal[1],vz=r*omega*normal[2])
    s.move_to_com()
    rx=reboundx.Extras(s)
    f=rx.load_force("radiation_forces")
    f.params["c"]=LIGHT*YEAR/AU
    rx.add_force(f)
    s.particles[s.N-1].params["beta"]=beta
    gm=np.array([p[-1]*1e9 for p in planet_rows])
    acceleration=[]
    radial=phase=0.
    for j in range(years*steps+1):
        t=j/steps
        s.integrate(t)
        ps=s.particles
        origin=np.array(ps[0].xyz)
        pos=np.array(ps[s.N-1].xyz)-origin
        c,si=math.cos(t*omega),math.sin(t*omega)
        nominal=r*(c*xaxis+si*normal)
        radial=max(radial,abs(np.linalg.norm(pos)-r)*AU)
        phase=max(phase,np.linalg.norm(pos-nominal)*AU)
        tide=np.zeros(3)
        for k,mu in enumerate(gm,1):
            planet=np.array(ps[k].xyz)-origin
            d=planet-nominal
            tide+=mu/AU**2*(d/np.linalg.norm(d)**3-planet/np.linalg.norm(planet)**3)
        vel=omega*r*AU/YEAR*(-si*xaxis+c*normal)
        drag=-beta*GM/(r*AU)**2*vel/LIGHT
        acceleration.append(np.linalg.norm(tide+drag))
    x=np.array(acceleration)
    def demand(stride):
        y=x[::stride]
        dt=YEAR*stride/steps
        return ((y[1:]+y[:-1])*.5*dt).reshape(years,-1).sum(axis=1)
    fine,coarse=demand(1),demand(2)
    return dict(years=years,samples=len(x),inclination_deg=8,beta=beta,radius_AU=r,max_free_radial_m=radial,
                max_free_slot_separation_m=phase,final_free_radial_m=(np.linalg.norm(pos)-r)*AU,
                mean_ideal_dv_m_s_yr=float(fine.mean()),peak_ideal_dv_m_s_yr=float(fine.max()),
                worst_year_ending=int(fine.argmax()+1),quadrature_change_m_s_yr=float(max(abs(fine-coarse))),
                annual_dv_m_s=fine.tolist())

def evaluate(a):
    el="collector/out/element.json"
    par="collector/params.yaml"
    a.context("collector",el,par,ELEMENTS,MASSES,FORCE)
    e=a.read(el)
    b=e["end_of_life_balance"]
    r=e["orbit_radius_AU"]
    beta=(e["P_sun_intercepted_W"]+b["reflected_W"])/LIGHT/(e["mass_kg"]*GM/(r*AU)**2)
    d=integrate(r,beta)
    budget=a.read(par)["mission"]["dv_slot_m_s_yr"]
    d["budget_m_s_yr"]=budget
    d["element_lifetime_yr"]=e["lifetime_yr"]
    err=d["quadrature_change_m_s_yr"]
    ok=d["peak_ideal_dv_m_s_yr"]+err<=budget
    a.row("PASS" if ok else "WARN","Century station-keeping screen",
          "IAS15 with Mercury, Venus, Earth–Moon barycentre, Jupiter, radiation pressure and PR drag. Free drift is a distance. On a separate circular reference, integrate the vector cancellation acceleration each year. Fixed wet mass, continuous sunlight, no feedback transients or propellant depletion. The 100-year trajectory spans multiple hardware lives.",d)
