"""Build compact, offline-replayable terrain horizons from the two NASA LOLA grids."""
import hashlib
import json
import math
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

HERE = Path(__file__).resolve().parent
R = 1737400.
LAT, LON = np.radians([-89.4399,222.8524])
AZ = np.radians(np.arange(360))[:,None]


def get(name, url):
    f = HERE/(name+'.download')
    if not f.exists():
        with urlopen(url,timeout=150) as response:
            f.write_bytes(response.read())
    return f, {"url":url,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()}


def location(lat, lon, az, dist):
    arc = dist/R
    lat2 = np.arcsin(np.sin(lat)*np.cos(arc)+np.cos(lat)*np.sin(arc)*np.cos(az))
    lon2 = lon+np.arctan2(np.sin(az)*np.sin(arc)*np.cos(lat), np.cos(arc)-np.sin(lat)*np.sin(lat2))
    return lat2,lon2


def terrain(lat,lon,fine,coarse):
    rho = 2*R*np.tan(np.pi/4+lat/2)
    x,y=rho*np.sin(lon),rho*np.cos(lon)
    fidx = np.array([(-4000-y)/5-.5,(x+19000)/5-.5])
    z = map_coordinates(fine,fidx,order=1,mode='constant',cval=np.nan)
    cidx=np.array([1905.5-y/240,1905.5+x/240])
    return np.where(np.isfinite(z),z,map_coordinates(coarse,cidx,order=1,mode='nearest'))


def profiles(pos,fine,coarse):
    heights=[]; masks=[]
    d=np.r_[np.arange(5,1801,5),np.arange(1815,9501,15),np.arange(9600,200001,120)][None,:]
    for east,north in pos:
        lat,lon=location(LAT,LON,np.arctan2(east,north),np.hypot(east,north))
        ground=terrain(np.array([lat]),np.array([lon]),fine,coarse)[0]
        # Local azimuth differs from the site basis close to the pole. A northward
        # displacement increases latitude; an eastward displacement changes longitude.
        local_az=AZ-(lon-LON)
        lat2,lon2=location(lat,lon,local_az,d)
        z=terrain(lat2,lon2,fine,coarse)
        # Exact elevation from radial observer to spherical surface tangent/radial coordinates.
        top=(R+z)*np.cos(d/R)-(R+ground)
        horizontal=(R+z)*np.sin(d/R)
        masks.append(np.stack([np.degrees(np.arctan2(top-h,horizontal)).max(axis=1) for h in [5,6,7]]))
        heights.append(ground)
    return np.array(heights),np.array(masks)


def main():
    b='https://pds-geosciences.wustl.edu/lro/lro-l-lola-3-rdr-v1/lrolol_1xxx/data/lola_gdr/polar/img/'
    inputs={}
    f,inputs['fine']=get('site01','https://pgda.gsfc.nasa.gov/data/LOLA_5mpp/Site01/Site01_final_adj_5mpp_surf.tif')
    c,inputs['coarse']=get('polar',b+'ldem_75s_240m.img')
    fine=np.asarray(Image.open(f));coarse=np.fromfile(c,dtype='<i2').reshape(3812,3812)*0.5
    kwargs={"format":"text","COMMAND":"'10'","CENTER":"'coord@301'","SITE_COORD":"'222.8524,-89.4399,0'",
            "COORD_TYPE":"'GEODETIC'","START_TIME":"'2035-01-01'","STOP_TIME":"'2036-01-01'",
            "STEP_SIZE":"'1 h'","QUANTITIES":"'4'","CSV_FORMAT":"'YES'","APPARENT":"'AIRLESS'"}
    def angles(name):
        u='https://ssd.jpl.nasa.gov/api/horizons.api?'+urlencode(kwargs)
        path, inputs[name]=get(name,u)
        lines=path.read_text().split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()[:-1]
        return np.array([[float(t) for t in line.strip().rstrip(',').split(',')[3:]] for line in lines])
    sun=angles('sun')
    kwargs.update(COMMAND="'399'",QUANTITIES="'4,13'")
    earth=angles('earth')
    base=np.array([[18*i,21*j] for j in (-1,1) for i in (-2,-1,0,1,2)],float)
    base+=np.random.default_rng(42).uniform(-4,4,base.shape)
    profiles_out={}
    layouts={'compact':np.r_[base,base+[3,62]], 'split':np.r_[base,base+[-28,-355]],
             'reference':np.concatenate([base+[dx,dy] for dx in (-56,56) for dy in (-423,-333,-30,60)])}
    for name,pos in layouts.items():
        z,h=profiles(pos,fine,coarse)
        profiles_out[name+'_enu_m']=np.c_[pos,z]
        profiles_out[name+'_horizon_deg']=h.astype('float32')
    np.savez_compressed(HERE/'ridge.npz',sun=sun,earth=earth,**profiles_out)
    (HERE/'sources.json').write_text(json.dumps(inputs,indent=2)+'\n')


if __name__=='__main__':
    main()
