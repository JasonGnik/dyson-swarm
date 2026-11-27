"""Hourly radiation at a segmented vertical array, from LOLA horizons and Horizons vectors."""
import math
from pathlib import Path

import numpy as np
from numba import njit

SITE=Path(__file__).resolve().parent/'site'/'ridge.npz'


@njit
def trace(sun,earth,pos,horizons,horizon_error):
    n=len(pos)
    hourly=np.zeros(len(sun))
    wing_at_bus=np.zeros((len(sun),n))
    # Equal-area central disc plus six samples in the surrounding annulus.
    # A stratified disc with two annuli and 24 distributed rays resolves gradual ingress.
    for t in range(len(sun)):
        az0,el0=sun[t]
        rays=25
        light=np.zeros((n,3,5))
        for ray in range(rays):
            if ray==0:
                da,de=0.,0.
            else:
                ring=0 if ray<=8 else 1
                count=8 if ring==0 else 16
                phi=2*math.pi*(ray-(1 if ring==0 else 9)+0.5*ring)/count
                radius=.2666*math.sqrt((5 if ring==0 else 17)/25)
                da,de=radius*math.cos(phi), radius*math.sin(phi)
            az=(az0+da)%360
            elev=el0+de
            delta=(az-earth[t,0]+180)%360-180
            if delta*delta+(elev-earth[t,1])**2 < (earth[t,2]/7200)**2:
                continue
            a=math.radians(az)
            sa,ca=math.sin(a), math.cos(a)
            si=math.tan(math.radians(elev))
            idx=int(az); frac=az-idx
            for i in range(n):
                local_elev=elev+math.degrees((pos[i,0]*sa+pos[i,1]*ca)/1737400.)
                for row in range(3):
                    h=horizons[i,row,idx]*(1-frac)+horizons[i,row,(idx+1)%360]*frac
                    if local_elev<h+horizon_error:
                        continue
                    z0=pos[i,2]+5+row
                    for col in range(5):
                        offset=col-2.
                        blocked=False
                        for j in range(n):
                            if i==j: continue
                            dx=pos[j,0]-pos[i,0];dy=pos[j,1]-pos[i,1]
                            ahead=dx*sa+dy*ca
                            if ahead<=0 or abs(dx*ca-dy*sa-offset)>2.5: continue
                            z=z0+ahead*si-pos[j,2]
                            if 4.5<=z<=7.5:
                                blocked=True;break
                        if not blocked:
                            light[i,row,col]+=1/rays
        for i in range(n):
            for row in range(3):
                light_sorted=np.sort(light[i,row])
                best=0.
                for bypass in range(5):
                    # 5 series 1 m2 blocks per branch. 0.5 V bypass versus 16 V block.
                    voltage=(5-bypass)*16-bypass*.5
                    best=max(best,light_sorted[bypass]*voltage/80)
                wing_at_bus[t,i]+=best/3
            hourly[t]+=wing_at_bus[t,i]/n
    return hourly,wing_at_bus


def run(layout='split',error=0.0,subset=None):
    with np.load(SITE) as d:
        pos=d[layout+'_enu_m'];h=d[layout+'_horizon_deg']
        if subset is not None:
            pos=pos[subset];h=h[subset]
        p,wing=trace(d['sun'],d['earth'],pos,h,error)
    return p,wing,pos


if __name__=='__main__':
    for layout in ('compact','split'):
        p,_,pos=run(layout)
        print(layout,round(p.mean(),3),p.min(),pos[:,2].min(),pos[:,2].max())
