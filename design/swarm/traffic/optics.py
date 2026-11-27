"""Independent gray packet transport. Unit luminosity packets, AU, local stellar re-emission."""
import json
from pathlib import Path
import math
import numpy as np
from numba import njit

HERE = Path(__file__).resolve().parent
SWARM = HERE.parent
CAP = json.loads((SWARM.parent / "sim/out/statite_cap_v3.json").read_text())
OLD = json.loads((SWARM / "architecture/out/dense_reference_current_cap.json").read_text())
RS = 695700000 / 149597870700
WIDTH = .02  # half-width in sin(latitude)
OBS = np.array([.3871, .7233, 1., 1.5237, 5.2029, 9.54, 19.19, 30.07])
Z = np.array([0., -.125, .125])  # reference equator and two off-equator sensitivity strips
S = math.sin(math.radians(12))
PI = math.pi


@njit
def cone(n, mu):
    az = 2*PI*np.random.random()
    h = math.hypot(n[0], n[1])
    tx = np.array([1., 0., 0.]) if h < 1e-14 else np.array([-n[1]/h, n[0]/h, 0.])
    return mu*n + math.sqrt(max(0., 1.-mu*mu))*(math.cos(az)*tx + math.sin(az)*np.cross(n, tx))


@njit
def lambert(n, outward):
    side = 1. if np.random.random() < outward else -1.
    return cone(n, side*math.sqrt(np.random.random()))


@njit
def propagate(seed, packets, radii, depths, cap_fill, rim, slope, redesign, inward, belt_sine, gap_sine, cap_tilt):
    np.random.seed(seed)
    # Channels: last-emitted solar disk, other shortwave, thermal, signed radial luminosity.
    tally = np.zeros((len(OBS), len(Z), 3))
    radial = np.zeros(len(OBS))
    counts = np.zeros(3)  # first PV receiving photospheric, any belt, escape
    for j in range(packets):
        normal = cone(np.array([0., 0., 1.]), np.random.uniform(-1., 1.))
        x = radii[0]*normal
        k = lambert(normal, 1.)
        spectrum = 0
        seen = False
        for bounce in range(500):
            b = np.dot(x,k)
            rr = np.dot(x,x)
            distance, hit = 1e4, -1
            for i in range(len(radii)):
                disc = b*b + radii[i]**2 - rr
                if disc <= 0:
                    continue
                root = math.sqrt(disc)
                t = -b-root
                if t < 1e-8:
                    t = -b+root
                if 1e-8 < t < distance:
                    distance, hit = t, i
            for o in range(len(OBS)):
                disc = b*b + OBS[o]**2 - rr
                if disc <= 0:
                    continue
                root = math.sqrt(disc)
                for sign in (-1, 1):
                    t = -b + sign*root
                    if 1e-8 < t <= distance:
                        radial[o] += sign
                        z = (x[2]+t*k[2])/OBS[o]
                        for band in range(len(Z)):
                            if abs(z-Z[band]) < WIDTH:
                                tally[o,band,spectrum] += OBS[o]/(WIDTH*root)
            if hit < 0:
                counts[2] += 1
                break
            x = x+distance*k
            normal = x/math.sqrt(np.dot(x,x))
            mu = np.dot(normal,k)
            if hit == 0:
                spectrum = 0
                k = lambert(normal, 1.)
            elif hit == 1:
                if normal[2]*math.cos(cap_tilt)+normal[0]*math.sin(cap_tilt) < rim or np.random.random() >= cap_fill:
                    continue
                if spectrum < 2 and np.random.random() < .90:
                    angle = slope*math.sqrt(-2*math.log(max(1e-20,np.random.random())))
                    face = cone(normal,math.cos(angle))
                    k = k-2*np.dot(k,face)*face
                    spectrum = 1
                else:
                    outward = .5
                    if spectrum == 2:
                        outward = .1125 if mu > 0 else .8875
                    spectrum = 2
                    k = lambert(normal,outward)
            else:
                z = normal[2]
                if abs(z) >= belt_sine:
                    continue
                pv, vane, rack = 1., 0., 0.
                face = normal
                rackface = normal
                if not redesign:
                    face = cone(normal,math.sqrt(.5))
                    h = math.sqrt(max(0.,(belt_sine**2-z*z)/(1-z*z)))*math.sin(2*PI*np.random.random())
                    east = np.array([-normal[1],normal[0],0.])/math.sqrt(1-z*z)
                    north = np.cross(normal,east)
                    rackface = math.sqrt(1-h*h)*north+h*east
                    vane = 72/625*abs(np.dot(face,k))/abs(mu)
                    rack = 156/625*abs(np.dot(rackface,k))/abs(mu)
                weight = pv+vane+rack
                deployed_share = .05 if abs(z) < gap_sine else 1.
                if np.random.random() >= -math.expm1(-depths[hit-2]*weight*deployed_share):
                    continue
                surface = np.random.random()*weight
                if not seen:
                    counts[1] += 1
                    if surface < pv and spectrum == 0:
                        counts[0] += 1
                    seen = True
                if surface >= pv+vane:
                    if spectrum < 2 and np.random.random() < .895:
                        k = lambert(rackface,1. if np.dot(k,rackface) < 0 else 0.)
                        spectrum = 1
                    else:
                        k = lambert(rackface,.5)
                        spectrum = 2
                else:
                    albedo = .02 if redesign else (.14 if surface < pv else .82)
                    if spectrum < 2 and np.random.random() < albedo:
                        face = normal if surface < pv else face
                        k = k-2*np.dot(k,face)*face
                        spectrum = 1
                    else:
                        k = lambert(normal,1-inward)
                        spectrum = 2
            k = k/math.sqrt(np.dot(k,k))
        else:
            raise ValueError("packet did not escape")
    return tally/packets, radial/packets, counts/packets


def run(case, bands, scale, redesigned, inward, samples, batchsize, seed, fill=None, incl_deg=12., gap_deg=0., tilt_deg=0.):
    centers, depths = [], []
    belt_sine = math.sin(math.radians(incl_deg))
    for a,b in bands:
        edges = np.geomspace(a,b,9)
        centers.extend(np.sqrt(edges[:-1]*edges[1:]))
        depths.extend(625*np.log(edges[1:]/edges[:-1])*scale/(2*16*36*belt_sine))
    radii = np.array([RS,.688,*centers])
    rows = [propagate(seed+i,batchsize,radii,np.array(depths),
                      CAP["active_area_fraction"] if fill is None else fill,
                      math.cos(math.radians(CAP["rim_deg"])),
                      .001*math.hypot(CAP["slope_sigma_mrad"],CAP["pointing_sigma_mrad"]),
                      redesigned,inward,belt_sine,math.sin(math.radians(gap_deg)),math.radians(tilt_deg)) for i in range(samples)]
    fields, net, counts = (np.stack(col) for col in zip(*rows))
    def stats(values):
        return dict(mean=float(values.mean()),batch_se=float(values.std(ddof=1)/math.sqrt(samples)))
    obs = {}
    for i,r in enumerate(OBS):
        obs[str(r)] = {}
        for j,z in enumerate(Z):
            a = fields[:,i,j]
            heat = a[:,0]+a[:,1]+a[:,2]/.7
            obs[str(r)][str(z)] = {k:stats(v) for k,v in zip(
                ["disk","other_SW","IR","incident","absorbed_proxy","disk_shade_fraction_to_proxy_one"],
                [a[:,0],a[:,1],a[:,2],a.sum(axis=1),heat,(heat-1)/np.maximum(a[:,0],1e-12)])}
    count = sum(PI*(b*b-a*a)*149597870700**2*scale/(16*36) for a,b in bands)
    assert np.allclose(counts[:,2],1) and np.allclose(net,1)  # all packets cross every sphere net once
    return dict(case=case,occupancy_scale=scale,bands_AU=bands,geometry_pairs=count,
                packets=samples*batchsize,independent_batches=samples,first_seed=seed,
                thermal_inward_share=inward,inclination_limit_deg=incl_deg,gap_deg=gap_deg,cap_tilt_deg=tilt_deg,photospheric_first_PV=stats(counts[:,0]),
                any_first=stats(counts[:,1]),escape_fraction=1.,net_radial_all_observers=1.,
                observer_by_radius_and_sine_latitude=obs)


def main():
    original = [(0.87,.94),(1.08,1.32)]
    outer = [(1.08,1.32)]
    cases = [run("bare",[],0,False,.5,8,25000,510,fill=0.),
             run("cap_only",[],0,False,.5,10,60000,570),
             run("published_geometry",original,OLD["occupied_template_fraction"],False,.5,12,100000,610)]
    # Calibrate the redesigned passive-orbit exterior population; scale sets along-track spacing.
    scale = 1.
    calibration = []
    for i in range(2):
        trial = run("calibration",outer,scale,True,.02,4,40000,3300+10*i)
        f = trial["photospheric_first_PV"]["mean"]
        calibration.append(dict(scale=scale,capture=f))
        scale *= math.log1p(-.101/(1.19*S))/math.log1p(-f/(1.19*S))
    cases.append(run("exterior_low_leak",outer,scale,True,.02,12,100000,710))
    cases.append(run("exterior_emissivity_fault",outer,scale,True,.5,8,60000,810))
    # A passive tilted circular ring always crosses the ecliptic. Mechanically stowing
    # the aperture in that phase is a separate, hypothetical vehicle mode.
    scale_gap = 1.6
    for i in range(2):
        t = run("gap_calibration",outer,scale_gap,True,.02,4,40000,3500+10*i,
                incl_deg=30.,gap_deg=8.,tilt_deg=7.25)
        f = t["photospheric_first_PV"]["mean"]
        calibration.append(dict(case="gap",scale=scale_gap,capture=f))
        scale_gap *= math.log1p(-.101/.36)/math.log1p(-f/.36)
    cases.append(run("exterior_stowed_ecliptic",outer,scale_gap,True,.02,12,100000,910,
                     incl_deg=30.,gap_deg=8.,tilt_deg=7.25))
    cases.append(run("tilted_cap_only",[],0,False,.5,8,60000,1010,tilt_deg=7.25))
    data = dict(model="finite photosphere, local return, gray cap; circular radius observers; ratios to bare local Sun",
                redesigned="assumed new flush absorber with .02 SW reflectance, no exposed rack or vanes",
                calibration=calibration,cases=cases)
    (HERE/"out/optics.json").write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")


if __name__ == "__main__":
    main()
