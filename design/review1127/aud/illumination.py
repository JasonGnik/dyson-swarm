"""Latitude sensitivity for a circular 1 AU observer. Inclination and climate tests
are variations on Case S, not an integrated Earth climate or shade orbit."""
import json
from pathlib import Path
import numpy as np
from optics import packets, thermal, fill, flux, rs, AU
here=Path(__file__).resolve().parent
def calculate(rim,latitude,cant):
    lo,f,lum,lighting,*rest=packets(rim,2,cant,64,19,24,1.,None)
    _,inner,outer,*_=thermal(lo,f,lighting)
    sinlat=np.sin(np.deg2rad(latitude))
    coslat=np.cos(np.deg2rad(latitude))
    phi=2*np.pi*(np.arange(1024)+.5)/1024
    def toward(z):
        return z[:,None]*sinlat+np.sqrt(1-z[:,None]**2)*coslat*np.cos(phi)
    # Photosphere projected onto a distant observer's sky.
    mu=(np.arange(2048)+.5)/1024-1
    x=toward(mu)
    k=(rs/AU).magnitude
    w=np.maximum(x-k,0)/(1+k*k-2*k*x)**1.5
    direct=np.average(np.repeat(lum,32),weights=w.mean(axis=1))
    z=lo+(1-lo)*(np.arange(2048)+.5)/2048
    x=toward(z)
    s=.688
    d=np.sqrt(1+s*s-2*s*x)
    align=(x-s)/d
    exit_z=z[:,None]-2*align*(sinlat-s*z[:,None])/d
    ir=2*(1-lo)*fill/flux*np.mean((np.repeat(outer,32)[:,None]*np.maximum(align,0)
          +np.repeat(inner,32)[:,None]*np.maximum(-align,0)*(1-fill*(exit_z>=lo)))/d**2)
    return dict(rim=rim,observer_lat_deg=latitude,cant=cant,direct=direct,ir=ir,
                required_block=1-(1-ir)/direct,flux_with_fixed_polar_shade=direct*(1-.1896760063)+ir)
if __name__=="__main__":
    result=[calculate(rim,beta,cant) for rim,cant,lat in [(75,0,7.25),(35.102711953678714,0,47.41),
             (35.102711953678714,1,47.41)] for beta in [-lat,0,lat]]
    (here/"illumination.json").write_text(json.dumps(result,indent=2)+"\n")
    for item in result:
        print(item["rim"],item["cant"],item["observer_lat_deg"],item["direct"],item["ir"],item["required_block"])
