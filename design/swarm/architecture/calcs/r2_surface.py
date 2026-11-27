"""Time-correlated archived surface-route screen. Local factories buy zero external power."""
import numpy as np
from r2_io import *
sys.path.insert(0,str(DESIGN/'sim'))
from nbody import ELEMENTS, GM_PLANETS

def position(name,days):
    a,e,i,l,w,node=ELEMENTS[name]; inc,peri,nod=np.deg2rad([i,w-node,node])
    m=np.deg2rad(l-w)+days*86400*math.sqrt(GM/(a*AU)**3)
    E=m.copy()
    for _ in range(5): E-=(E-e*np.sin(E)-m)/(1-e*np.cos(E))
    x=a*(np.cos(E)-e);y=a*math.sqrt(1-e*e)*np.sin(E)
    xp=x*np.cos(peri)-y*np.sin(peri);yp=x*np.sin(peri)+y*np.cos(peri)
    return np.column_stack([xp*np.cos(nod)-yp*np.cos(inc)*np.sin(nod),xp*np.sin(nod)+yp*np.cos(inc)*np.cos(nod),yp*np.sin(inc)])

def assess(name,radius,days):
    r=.94; q0=phase0=0.49
    ph=days*86400*math.sqrt(GM/(r*AU)**3)+phase0
    inc=np.deg2rad(8);x=r*np.stack([np.cos(ph),np.sin(ph)*np.cos(inc),np.sin(ph)*np.sin(inc)],axis=1)
    pole=-1 if name=='Moon' else 1
    if name=='Moon':
        mphase=2*np.pi*days/27.3217
        planet=position('Earth',days)+.00257*np.stack([np.cos(mphase),np.sin(mphase)*math.cos(.09),np.sin(mphase)*math.sin(.09)],axis=1)
        gm=4.9028e12
    else:
        planet=position('Mercury',days);gm=GM_PLANETS[0]*1e9
    alt=2e5
    u=days*86400*math.sqrt(gm/(radius+alt)**3)+q0
    az=.12
    radial=np.stack([np.cos(u)*math.cos(az),np.cos(u)*math.sin(az),np.sin(u)],axis=1)
    gateway=planet+(radius+alt)/AU*radial
    surface=planet.copy();surface[:,2]+=pole*radius/AU
    slant=(gateway-surface)*AU;dist=np.linalg.norm(slant,axis=1)
    projection=np.maximum(0,pole*slant[:,2]/dist)
    vec=gateway-x; dd=(vec*vec).sum(axis=1);b=(x*vec).sum(axis=1)
    t=np.clip(-b/dd,0,1);clear=np.linalg.norm(x+t[:,None]*vec,axis=1)>.08
    disc=b*b-dd*(r*r-.688**2)
    for sign in [-1,1]:
        t=(-b+sign*np.sqrt(np.maximum(0,disc)))/dd
        clear &= ~((disc>0)&(t>0)&(t<1)&(x[:,2]+t*vec[:,2]>.688*math.cos(math.radians(75))))
    # Body occultation of the interplanetary leg at the receiving gateway.
    unit=-vec/np.sqrt(dd)[:,None]
    cos=(unit*radial).sum(axis=1)
    clear &= (cos>=0)|((radius+alt)*np.sqrt(np.maximum(0,1-cos*cos))>=radius)
    peak=old('architecture')['scheduled_service']['routes'][name]
    reference=old('architecture')['routes'][name]['max_distance_AU']
    # R1 peak optical input sized at reference range, then fixed. Fractions only fall below one.
    optical=np.minimum(1,reference**2/dd)
    surface_fraction=np.minimum(1,(alt/dist)**2)*projection
    rel=clear*optical*surface_fraction
    r1_load=227550 if name=='Moon' else 1e6
    priced=peak['net_DC_W_per_block']
    return dict(source_radius_AU=r,site='polar surface beneath circular 200 km polar gateway orbit',simultaneous_fraction=float(np.mean(clear&(projection>0))),
       farthest_sampled_AU=float(np.sqrt(dd).max()),max_visible_slant_m=float(dist[projection>0].max()),
       mean_service_fraction_before_availability=float(rel.mean()),full_contact_source_DC_W=peak['full_contact_source_W_per_block'],
       demand_as_test_block_W=peak['net_DC_W_per_block'],conditional_legacy_generator_substitution_W=float(.8*rel.mean()*priced),
       legacy_operating_demand_ceiling_W=r1_load,conditional_mean_W=float(.8*np.minimum(r1_load,rel*priced).mean()),
       r1_published_W=peak['service_DC_W'],selected_source_to_remote_W=0.,selected_surface_service_W=0.,
       max_sampled_nonocculted_distance_AU=float(np.sqrt(dd[clear]).max()))
def main():
    # Common samples of source, planet and gateway at the same instants. A jittered grid avoids aliasing.
    rng=np.random.default_rng(4092); n=2**19
    days=(np.arange(n)+rng.random(n))*20*365.25/n
    result={name:assess(name,r,days) for name,r in [('Moon',1737400),('Mercury',2439700)]}
    put('surface_contacts',dict(method='Twenty years simultaneous orbital sample, 80% conditional availability. Fixed remote equipment, Gaussian/Airy profile and low-flux nonlinear conversion excluded. Results are optimistic test-block estimates. No such source or gateway installed.',sites=result))
if __name__=='__main__':main()
