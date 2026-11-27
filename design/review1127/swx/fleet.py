"""Independent fleet count, finite-Sun/cap transport and dense traffic scale checks."""
import math
import numpy as np
from scipy.constants import astronomical_unit as AU
from common import U, data, save
from collector import AREA, L, GEN, HOST, LOC, point

MERCURY=3.3011e23  # project normalization; JPL rounding difference shown in report
RS=695700000/AU
RC=.688
SIN_BELT=math.sin(math.radians(12))
BANDS=[(.87,.94),(1.08,1.32)]


def direction(normal,cosine,phi):
    """Rotate local polar cosines around each given normal."""
    ref=np.zeros_like(normal);ref[:,2]=1
    polar=np.abs(normal[:,2])>.9
    ref[polar]=[1.,0.,0.]
    e1=np.cross(normal,ref);e1/=np.linalg.norm(e1,axis=1)[:,None]
    e2=np.cross(normal,e1)
    tangent=np.cos(phi)[:,None]*e1+np.sin(phi)[:,None]*e2
    return cosine[:,None]*normal+np.sqrt(np.maximum(0,1-cosine**2))[:,None]*tangent


def rays(n,slope,along,rng):
    """Lambertian photosphere including local re-emission on a returning ray.
    On escape integrate virgin rays across thin annuli, using radial incidence for the
    fractional PV/vane interception. The solar angular radius in these annuli is <0.31 deg.
    A first non-PV encounter ends eligibility. No Earth heat is inferred from these scores.
    """
    random=rng.random
    def diffuse(axis):
        return direction(axis,np.sqrt(random(len(axis))),2*math.pi*random(len(axis)))
    initial=rng.normal(size=(n,3));initial/=np.linalg.norm(initial,axis=1)[:,None]
    pos=initial*RS;velocity=diffuse(initial);bare=np.ones(n,dtype=bool);short=bare.copy()
    area=AREA+72/math.sqrt(2)
    bins=[]
    for lo,hi in BANDS:
        edges=np.geomspace(lo,hi,17)
        for a,b in zip(edges[:-1],edges[1:]):
            bins.append((math.sqrt(a*b),-math.expm1(-area*math.log(b/a)/(2*16*along*SIN_BELT))))
    score=0.;second=0.;returned=0
    for _ in range(150):
        if len(pos)==0:break
        b=np.einsum('ij,ij->i',pos,velocity)
        rr=np.einsum('ij,ij->i',pos,pos)
        impact=rr-b*b
        sun_hit=(b<0)&(impact<RS**2)
        travel=-b+np.sqrt(np.maximum(0,RC**2-impact))
        travel[sun_hit]=-b[sun_hit]-np.sqrt(np.maximum(0,RS**2-impact[sun_hit]))
        pos+=travel[:,None]*velocity
        normal=pos/np.linalg.norm(pos,axis=1)[:,None]
        returned+=sun_hit.sum()
        velocity[sun_hit]=diffuse(normal[sun_hit])
        bare[sun_hit]=True;short[sun_hit]=True
        active=(~sun_hit)&(normal[:,2]>=math.cos(math.radians(75)))&(random(len(pos))<100/121)
        escape=(~sun_hit)&(~active)
        virgin=escape&bare
        if virgin.any():
            x=pos[virgin];v=velocity[virgin]
            dot=np.einsum('ij,ij->i',x,v)
            trans=np.ones(len(x))
            for rad,prob in bins:
                distance=-dot+np.sqrt(dot**2+rad**2-RC**2)
                inside=np.abs((x[:,2]+distance*v[:,2])/rad)<SIN_BELT
                trans[inside]*=1-prob
            val=(1-trans)*AREA/area
            score+=val.sum();second+=val@val
        spec=active&short&(random(len(pos))<.90)
        if spec.any():
            # Two-dimensional Gaussian slope on the local tangent plane, reflected ray uses twice its tilt.
            tilt=slope*rng.rayleigh(size=spec.sum())
            mirror=direction(normal[spec],np.cos(tilt),2*math.pi*random(spec.sum()))
            v=velocity[spec]
            velocity[spec]=v-2*np.einsum('ij,ij->i',v,mirror)[:,None]*mirror
        therm=active&(~spec)
        # Same face-emission rule for thermalized shortwave and prior longwave, incidence from inside.
        inward_chance=np.where(short,.5,.775+.225*.5)
        inward=therm&(random(len(pos))<inward_chance)
        velocity[inward]=diffuse(-normal[inward])
        escape |= (therm&~inward) | (spec&(np.einsum('ij,ij->i',velocity,normal)>0))
        bare[active]=False
        short[therm]=False
        stay=~escape
        pos,velocity,bare,short=pos[stay],velocity[stay],bare[stay],short[stay]
    else:raise RuntimeError('packet termination')
    return score,second,int(returned)


def main():
    baseline=point()
    n=L*1e-6/baseline['PV_incident_W']
    pair=LOC['mass_kg']+HOST['host_increment_kg']
    front=data('mercury/out/mercury.json')['reference']['customer_energy']['regional']['manifest_by_service_age'][0]
    out=dict(dilute_generators=n,dilute_Sun_normal=L*1e-6/(AREA*baseline['solar_W_m2']),
             dilute_bus_at_peak_W=n*baseline['max_bus_W'],dilute_rail_at_nameplate_W=n*100000,
             localized_pair_kg=pair,first_fill_mass_kg=n*pair,first_fill_ore_kg=n*front['expected_feed_kg'],
             shallow_inventory_multiple=n*front['expected_feed_kg']/data('mercury/out/mercury_r2.json')['material_inventory']['planning_accessible_ore_kg'],
             JPL_mass_kg=3.30103e23)
    def scenario(path,seed):
        d=data('architecture/out/'+path+'.json')
        radial,along=d['physical_radial_pitch_m'],d['physical_along_track_pitch_m']
        count=sum(math.pi*(hi**2-lo**2)*AU**2/(radial*along) for lo,hi in BANDS)
        assert abs(count/d['pairs']-1)<1e-12
        rng=np.random.default_rng(seed)
        groups=20;group_size=60000;packets=groups*group_size
        totals=sum(np.array(rays(group_size,d['cap_slope_pair_radians'],along,rng)) for _ in range(groups))
        fraction=totals[0]/packets
        se=math.sqrt((totals[1]/packets-fraction**2)/packets)
        # At nominal uniform density, a fragment crosses an area annulus with local relative v.
        lo,hi=BANDS[0];band_count=math.pi*(hi**2-lo**2)*AU**2/(radial*along)
        density=band_count/(4*math.pi/3*SIN_BELT*AU**3*(hi**3-lo**3))
        speed=.2*math.sqrt(1.3271244e20/(AU*(lo+hi)/2))
        hit_rate=density*AREA*speed
        return dict(along_pitch_m=along,pairs=count,installed_kg=count*pair,mass_fraction_Mercury=count*pair/MERCURY,
              Monte_Carlo_packets=packets,first_light=fraction,sampling_se=se,star_returns_per_packet=totals[2]/packets,
              owner_first_light=d['first_photospheric_fraction'],owner_SE=d['first_photospheric_se'],
              inner_fragment_residence_days=-math.log(.99)/(hit_rate*86400),
              equivalent_20yr_replacements_per_s=count/(20*31557600),
              gross_route_ore_Mercuries_at_sparse_recipe=count*front['expected_feed_kg']/MERCURY,
              earth_absorbed_ratio_from_owner_bands=d['earth_mixed_shortwave']+d['earth_mixed_longwave']/.7,
              earth_all_incident_ratio_from_owner_bands=d['earth_mixed_shortwave']+d['earth_mixed_longwave'])
    out['legacy']=scenario('dense_reference',1127)
    out['current']=scenario('dense_reference_current_cap',1128)
    accel=max(r['untrimmed_SRP_m_s2'] for r in data('architecture/out/reference_orbits.json')['trajectories'])
    out['seconds_for_half_gap']=(2*U.Quantity(2,'m')/U.Quantity(accel,'m/s**2'))**.5
    out['seconds_for_half_gap']=out['seconds_for_half_gap'].to('s').m
    save('fleet.json',out)

if __name__=='__main__':main()
