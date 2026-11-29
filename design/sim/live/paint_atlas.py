"""Bake the two illustrated surfaces. The live camera, objects and orbits are 3D."""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

ASSETS = Path(__file__).resolve().parents[3] / "web/sim/assets"
rng = np.random.default_rng(731)
# Sample a periodic 3D pigment field on the sphere to keep the meridian seamless.
h, w = 512, 1024
lat, lon = np.mgrid[0:h, 0:w]
lat = np.pi * (lat / (h-1) - .5)
lon = 2 * np.pi * lon / w
point = np.stack([np.cos(lat)*np.cos(lon), np.cos(lat)*np.sin(lon), np.sin(lat)])
def noise(coords, freq):
    field = gaussian_filter(rng.normal(size=(48,48,48)), .82, mode="wrap")
    return map_coordinates(field / field.std(), coords*freq+20, order=1, mode='grid-wrap')
curl = np.stack([noise(point, 2.8) for _ in range(3)])
fold = point + .16*curl
wave = noise(fold, 5.2) + .23*noise(fold, 12) + .06*noise(point, 42)
filaments = np.exp(-9*np.abs(wave-.42))
ink = np.clip(.6 + .13*wave + .075*curl[2] + .11*filaments + .018*noise(point, 55), 0, 1)
# Fine bright seams between broad, stepped washes give the face its illustrated relief.
ink = .55*ink+.45*np.round(ink*11)/11
stops = [0, .21,.4,.58,.74,.9,1]
palette = np.array([[116,29,32],[199,54,28],[240,92,31],[255,147,49],[255,191,78],[255,221,135],[255,241,179]])
Image.fromarray(np.stack([np.interp(ink,stops,c) for c in palette.T],-1).astype('uint8')).save(ASSETS/'sun-ink.jpg',quality=93)
h,w=850,1500
y,x=np.mgrid[0:h,0:w];u=x/w;v=y/h
def haze(freq):
    small=Image.fromarray(rng.integers(0,255,(freq,2*freq),dtype=np.uint8))
    return np.asarray(small.resize((w,h),Image.Resampling.BICUBIC))/255
cloud=haze(7)*.5+haze(18)*.28+haze(44)*.14+haze(110)*.08
belt=np.exp(-((v-(.74-.55*u+.24*(cloud-.5)))/.18)**2)
density=belt*np.maximum(cloud-.18,0)**2
rgb=np.array([6,8,17])+density[...,None]*np.array([94,68,145])+cloud[...,None]*[4,5,10]
for _ in range(3900):
    j,i=rng.integers(h),rng.integers(w)
    rgb[j,i]+=rng.uniform(10,80)*np.array([.9,.89,1])
Image.fromarray(np.uint8(np.clip(rgb,0,255))).save(ASSETS/'chart-sky.jpg',quality=92)

# Map the released grayscale activity atlas to a luminous inspection globe.
surface=np.asarray(Image.open(ASSETS/'solar_activity.jpg').convert('L'))/255
ink=np.sqrt(surface)
ramp=np.array([[158,48,24],[221,84,31],[255,145,45],[255,204,96],[255,238,169]])
Image.fromarray(np.stack([np.interp(ink,[0,.27,.53,.79,1],channel) for channel in ramp.T],-1).astype('uint8')).save(ASSETS/'solar-surface.jpg',quality=94)
