"""Independent 2-D inverse dynamics, refilling inventory and discrete payload packing."""
import csv
from math import prod, sqrt
from collections import Counter
from itertools import permutations, product
import numpy as np

def descent(mu, radius, start_r, touchdown_t, isp_s, g0, available_kN, loaded_dv):
    # Lower periapsis from 300 km to 30 km, then fly a prescribed descent arc.
    top=radius+30
    a=(start_r+top)/2
    deorbit=sqrt(mu/start_r)-sqrt(mu*(2/start_r-1/a))
    v0=sqrt(mu*(2/top-1/a))
    samples=[]
    x=np.linspace(0,1,1201)
    for duration in range(300,901,10):
        r=radius+30*(1-3*x*x+2*x**3)
        vr=30*(-6*x+6*x*x)/duration
        ar=30*(-6+12*x)/duration**2
        vt=v0*(1-x)**1.15
        at=-1.15*v0*(1-x)**0.15/duration
        radial=ar-vt*vt/r+mu/r**2
        tangential=at+vr*vt/r
        accel=np.hypot(radial,tangential)
        increments=(accel[1:]+accel[:-1])*.5*duration/(len(x)-1)
        remaining=np.r_[np.cumsum(increments[::-1])[::-1],0.]
        mass=touchdown_t*np.exp((loaded_dv-deorbit-remaining[0]+remaining)/(isp_s*g0))
        force=mass*accel*1000
        dv=deorbit+remaining[0]
        if max(force)<=available_kN:
            samples.append(dict(duration_s=duration,ideal_commanded_dv_kms=dv,peak_total_kN=float(max(force)),
                                min_total_kN=float(min(force)),deorbit_kms=deorbit,
                                downrange_km=float(np.trapezoid(vt/r,x)*duration*radius),
                                maximum_sink_rate_ms=float(-min(vr)*1000)))
    if not samples: raise ValueError("no feasible descent profile")
    return min(samples,key=lambda a:a["ideal_commanded_dv_kms"])

def accumulation(offload, interval, daily_loss, target):
    stored=0
    for i in range(1,501):
        stored=stored*(1-daily_loss)**interval+offload*.97
        if stored*.98>=target:
            return dict(tankers=i,elapsed_days=(i-1)*interval,recipient_t=stored*.98)
    return dict(tankers=None,elapsed_days=None,recipient_t=None)

def pack_boxes(boxes, envelope):
    """Bottom-left packing in axis-aligned orientations; coordinates are in metres."""
    for mode in (lambda b:prod(b[1]), lambda b:max(b[1]), lambda b:sorted(b[1])[-2]):
        placed=[]
        for name,dims in sorted(boxes,key=mode,reverse=True):
            coords=[sorted({0.}|{round(o[i]+d[i],6) for _,o,d in placed}) for i in range(3)]
            fits=None
            for z,y,x in product(coords[2],coords[1],coords[0]):
                origin=(x,y,z)
                for size in sorted(set(permutations(dims)),key=lambda d:(d[2],d[1])):
                    if any(o+d>e+1e-7 for o,d,e in zip(origin,size,envelope)): continue
                    if any(all(origin[i]<p[i]+s[i]-1e-7 and p[i]<origin[i]+size[i]-1e-7 for i in range(3)) for _,p,s in placed): continue
                    fits=(name,origin,size)
                    break
                if fits: break
            if not fits: break
            placed.append(fits)
        if len(placed)==len(boxes): return placed
    raise ValueError("no orthogonal stowage found")

def seed_packing(path):
    with path.open() as f: rows=list(csv.DictReader(f))
    n=len(rows); racks=10
    masses=np.array([float(r["each_kg"]) for r in rows])
    counts=np.array([int(r["count"]) for r in rows])
    # Aggregated integer assignment certifies mass only, deployed items fold/section separately.
    # Construct a balanced manifest via deterministic greedy allocation; allow repacking
    # divisible spares and packaged cable, PV wings etc. if exact 10 t bins are impossible.
    # Use divisible rotating stock from reserve row for final balancing.
    bins=[[] for _ in range(racks)]
    weight=[0.]*racks
    stock=0.
    for i in sorted(range(n),key=lambda i:-masses[i]):
        if rows[i]["item"].startswith("Rotating spares"):
            stock+=masses[i]*counts[i]
            continue
        for _ in range(counts[i]):
            j=min(range(racks),key=weight.__getitem__)
            weight[j]+=masses[i]
            bins[j].append((rows[i]["group"],rows[i]["item"],masses[i]))
    if min(10000-w for w in weight)<0 or abs(sum(10000-w for w in weight)-stock)>1e-6:
        raise ValueError("seed racks exceed capacity")
    # Each dimension is the proposed shipping envelope of an articulated assembly.
    folded={"Articulated PV wing":(4.0,2.5,.65),"Power trunks and disconnects":(1.4,1.1,.6),
            "Process radiator panels":(3,2,.40),"Clean-room radiator panels":(3,3,.40),
            "Shade baffle and piping cassettes":(3,2,.9),"Unpressurized hall shell and sunshade":(4,2,1.2),
            "Freight staging enclosure":(4,2.5,1.6),"Thermal vault liner and charging loop":(3.2,2.2,1.15)}
    dims={row["item"]:folded.get(row["item"],tuple(float(row[k]) for k in ("length_m","width_m","height_m"))) for row in rows}
    result=[]
    for j,entries in enumerate(bins):
        items=Counter(name for group,name,m in entries)
        volume=sum(prod(dims[item])*n for item,n in items.items())+(10000-weight[j])/200
        envelope=(5.25,5.25,12.5)
        if volume>0.80*prod(envelope) or any(any(lim<d for lim,d in zip(sorted(envelope), sorted(dims[item]))) for item in items):
            raise ValueError("rack envelope or aggregate volume fails")
        boxes=[(item,dims[item]) for item,n in items.items() for _ in range(n)]
        spare_volume=(10000-weight[j])/200
        for _ in range(4):
            boxes.append(("repacked spares",(1.,1.,spare_volume/4)))
        packing=pack_boxes(boxes,envelope)
        result.append(dict(box_placements_name_min_xyz_size_m=packing,sum_shipping_boxes_m3=volume,rack_clear_dims_m=envelope,component_shipping_dims_m={k:dims[k] for k in items},rack=j+1,hardware_kg=weight[j],packed_spares_kg=10000-weight[j],
                           net_kg=10000,hardware_units=dict(items)))
    return result


def preposition(demands, capacity, lookahead):
    """Load future orders into spare capacity; inventory cannot outlive lookahead."""
    remaining=list(demands)
    shipments=[]
    for i in range(len(remaining)):
        loads=[]
        while remaining[i]>1e-8:
            load=0.
            for j in range(i,min(i+lookahead+1,len(remaining))):
                take=min(capacity-load,remaining[j])
                load+=take
                remaining[j]-=take
            loads.append(load)
        shipments.append(loads)
    if abs(sum(map(sum,shipments))-sum(demands))>1e-5:
        raise ValueError("forward inventory balance")
    return shipments
