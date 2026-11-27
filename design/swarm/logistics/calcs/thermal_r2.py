"""Cosine-weighted ray integration from the old SEP bus's revised coplanar cold faces."""
import numpy as np
from math import pi
def radiators():
    rng=np.random.default_rng(7526);n=180000
    phi=rng.uniform(0,2*pi,n);q=rng.random(n)
    # Sun parallel to planes; star finite disk and 1 degree attitude envelope charged.
    dx=np.sqrt(q)*np.cos(phi);dz=np.sqrt(q)*np.sin(phi);dy=np.sqrt(1-q)
    sigma=5.670374419e-8; results=[]
    for distance in [300+2439.7,20*2439.7,100*2439.7]:
        alpha=np.arcsin(2439.7/distance)
        # Edge-on planet center and worst face-on limit. Planet occultation replaces deep space.
        for pointing,cosray in [('limb plane',dx),('planet normal',dy)]:
            vf=np.mean(cosray>np.cos(alpha)); angle=np.deg2rad(1)+np.arcsin(.004651/.3075)
            solar=.12*1361/.3075**2*np.sin(angle)
            flux=.87*sigma*(355**4-245**4)-solar-vf*.87*sigma*(700**4-245**4)
            results.append(dict(distance_Mercury_radii=distance/2439.7,planet_pointing=pointing,
                 mutual_view=0,planet_view=vf,failed_one_panel_kW=9*32*flux/1000,
                 cruise_125_3kW_pass=bool(9*32*flux/1000>=125.3)))
    return results
