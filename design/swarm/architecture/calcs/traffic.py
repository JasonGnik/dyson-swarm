"""Slot envelope, debris screen and short heliocentric J2000 initial-value experiment."""
import math
import numpy as np
from scipy.special import log_ndtr
from inputs import *
from nbody import make_sim, GM_PLANETS
from traffic_lanes import planet_tides, mutual_gravity_bound


def layout(bands,sky):
    # Continuum sum; <1 ring of radial roundoff per band and <1 slot per ring.
    side=COL['aperture_m']
    p=side*A['pitch_over_side']
    tau=N=0.
    rows=[]
    for lo,hi in bands:
        nring=math.floor((hi-lo)*AU/p)
        a=lo*AU+p/2
        b=a+(nring-1)*p
        slots=math.pi*(a+b)*nring/p
        depth=COL['area_m2']*math.log((b+p/2)/(a-p/2))/(2*p*p)
        tau+=depth
        N+=slots
        rows.append(dict(bounds_AU=[lo,hi],rings=nring,mean_slots=slots/nring,
                         inner_slots=math.floor(math.pi/math.asin(p/2/a)),outer_slots=math.floor(math.pi/math.asin(p/2/b)),
                         slots_upper_approx=slots,band_depth=depth))
    f=-sky*math.expm1(-tau/sky)
    return dict(bands=rows,sky_fraction=sky,slots_upper_approx=N,tau=tau,capture=f,
                shadow_loss=1-f/tau,whole_fleet_mass_kg=N*COL['mass_kg'])


def run_orbit(beta):
    """Integrate free neighbors. Compute exact cancellation force on separate ideal path."""
    sim=make_sim(integrator='ias15')
    r=sum(A['coexisting_band_AU'])/2
    p=A['pitch_over_side']*COL['aperture_m']
    phases=np.array([0.,2*math.asin(p/(2*r*AU)),math.pi/2,math.pi])
    inc=math.radians(8.)
    n=math.sqrt(sim.G*(1-beta)/r**3)
    def nominal(t):
        phase=phases+n*t
        return r*np.column_stack((np.cos(phase),np.sin(phase)*math.cos(inc),np.sin(phase)*math.sin(inc)))
    for phase,x in zip(phases,nominal(0)):
        v=r*n*np.array([-math.sin(phase),math.cos(phase)*math.cos(inc),math.cos(phase)*math.sin(inc)])
        sim.add(**dict(zip(('x','y','z'),np.array(sim.particles[0].xyz)+x)),
                **dict(zip(('vx','vy','vz'),np.array(sim.particles[0].vxyz)+v)))
    def srp(pointer):
        ps=pointer.contents.particles
        for j in range(9,13):
            body=ps[j]; sun=ps[0]
            x,y,z=body.x-sun.x,body.y-sun.y,body.z-sun.z
            a=sim.G*beta/(x*x+y*y+z*z)**1.5
            body.ax+=a*x; body.ay+=a*y; body.az+=a*z
    sim.additional_forces=srp
    grav=np.array(GM_PLANETS)*1e9
    dv=np.zeros(4); previous=np.zeros(4); max_r=max_error=0.
    min_chord=math.inf
    for day in range(732):
        sim.integrate(day/365.25)
        ps=sim.particles
        pos=np.array([b.xyz for b in ps])-ps[0].xyz
        commanded=nominal(sim.t)
        offset=commanded[:,None,:]-pos[None,1:9,:]
        tide=-np.sum(grav[None,:,None]*(offset/np.linalg.norm(offset,axis=2)[:,:,None]**3+
                         pos[None,1:9,:]/np.linalg.norm(pos[1:9],axis=1)[None,:,None]**3),axis=1)/AU**2
        forcing=np.linalg.norm(tide,axis=1)
        if day: dv+=(previous+forcing)*43200
        previous=forcing
        max_r=max(max_r,max(abs(np.linalg.norm(pos[9:],axis=1)-r))*AU)
        max_error=max(max_error,max(np.linalg.norm(pos[9:]-commanded,axis=1))*AU)
        min_chord=min(min_chord,np.linalg.norm(pos[9]-pos[10])*AU)
    return dict(integrator='REBOUND IAS15; eight massive planets, 4 massless free tracers; daily samples',radius_AU=r,
        inclination_deg=8.,days=731,mean_beta=beta,free_max_radial_error_m=max_r,free_max_slot_error_m=max_error,
        free_neighbor_min_chord_m=min_chord,nominal_chord_m=p,ideal_cancel_planet_dv_m_s_yr=(dv/(731/365.25)).tolist())


def evaluate(layout):
    mass,side=COL['mass_kg'],COL['aperture_m']
    pitch=A['pitch_over_side']*side
    depth=side*A['body_depth_over_side']
    diameter=math.hypot(math.sqrt(2)*side,depth)
    margin=(pitch-diameter)/2
    sigma=A['sigma_m']
    def risk(sigma):
        x=(margin-A['bridge_m'])/sigma
        if x<=0: return 0.
        tail=np.logaddexp(math.log(2)+log_ndtr(-x),math.log(math.sqrt(2/math.pi)*x)-.5*x*x)
        return min(0.,(math.log(layout['slots_upper_approx']*math.ceil(YEAR/A['tracking_period_s']))+tail)/math.log(10))
    lo,hi=A['coexisting_band_AU']
    mean_gain=CAP['local']['earth_photospheric_irradiance_over_bare']
    cr=1+COL['end_of_life_balance']['reflected_W']/COL['P_sun_intercepted_W']
    beta=L*cr*mean_gain*COL['area_m2']/(4*math.pi*C0*GM*mass)
    nring=layout['bands'][0]['rings']
    mutual=mutual_gravity_bound(mass,lo*AU,hi*AU,pitch,nring,P['constants']['G_m3_kg_s2'])
    dv=[]
    for r in [lo,(lo+hi)/2,hi]:
        g=GM/(r*AU)**2
        sunlight=L*COL['area_m2']*mean_gain/(4*math.pi*(r*AU)**2)
        # Worst all emission in one direction; 1% mismatch after local balancing.
        beam=COL['P_beamed_W']/COL['P_sun_intercepted_W']*sunlight/mass/C0
        terms=dict(planet=sum(planet_tides(r*AU,AU).values()),mutual=mutual,
                   srp_residual=.01*beta*g,velocity_light=2*beta*g*math.sqrt(GM/(r*AU))/C0,
                   beam_residual=.01*beam)
        dv.append(dict(r_AU=r,each_m_s_yr={k:v*YEAR for k,v in terms.items()},total_m_s_yr=sum(terms.values())*YEAR,
                       unbalanced_beam_extra_m_s_yr=.99*beam*YEAR,dark_hold_N=mass*beta*g))
    duration=math.sqrt(2*(margin-A['bridge_m'])/(beta*GM/(lo*AU)**2))
    v=math.sqrt(GM/(((lo+hi)/2)*AU))
    vol=4*math.pi/3*layout['sky_fraction']*((hi*AU)**3-(lo*AU)**3)
    # A small fragment crossing mixed phases, representative projected area and relative speed.
    freq=layout['slots_upper_approx']/vol*COL['area_m2']*.2*v
    taucrit=-math.log1p(-1/100)/freq
    y=dv[1]['total_m_s_yr']
    flight=yml(SWARM/'collector/params.yaml')['mission']
    ve=flight['exhaust_m_s']; vect=flight['vector_eff']; eta=flight['ep_eff']
    peak=dv[-1]['total_m_s_yr']
    useful=COL['end_of_life_balance']['EP_bus_W']*2*eta*vect/ve
    at_growth=COL['wet_with_growth_kg']*peak/YEAR
    return dict(edge_grown_mass_required_thrust_N=at_growth,COL_useful_thrust_N=useful,edge_thrust_utilization=at_growth/useful,
        midpoint_COL_mass_fraction_per_year=1-math.exp(-y/(ve*vect)),midpoint_COL_EP_electric_W=mass*y/YEAR*ve/(2*eta*vect),body_bounding_diameter_m=diameter,pitch_m=pitch,single_body_margin_m=margin,
        log10_global_probability_bound_sigma1=risk(sigma),log10_global_bound_double_sigma=risk(2*sigma),
        log10_global_bound_five_sigma=risk(5*sigma),fault_from_rest_full_dark_margin_s=duration,
        control_bounds=dv,full_belt_mutual_acceleration_bound_m_s2=mutual,mean_beta=beta,
        standalone_one_day_dark_constant_acceleration_excursion_m=.5*beta*GM/(lo*AU)**2*86400**2,
        debris=dict(full_belt_mixed_fragment_hit_rate_yr=freq*YEAR,assumed_damaging_fragments=100,
                   relative_speed_m_s=.2*v,max_residence_s_for_mean_secondary_below_one=taucrit,
                   one_year_reproduction=100*(-math.expm1(-freq*YEAR)),annual_uncontained_rate_per_element_for_one_fleet_loss=1/layout['slots_upper_approx']),
        midpoint_equivalent_propellant_fraction_per_yr=1-math.exp(-y/30000),
        midpoint_thruster_electric_W_at_30km_s_60pct=mass*(y/YEAR)*30000/(2*.6))

if __name__=='__main__':
    belt=layout([A['coexisting_band_AU']],math.sin(math.radians(A['latitude_limit_deg'])))
    result=evaluate(belt)
    result['rebound']=run_orbit(result['mean_beta'])
    publish('traffic',result)
