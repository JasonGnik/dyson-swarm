"""ILLUSTRATIVE concept detail, not sized by calcs. Display-only cloud sample and globe."""
from pathlib import Path
import math,json
import numpy as np
from PIL import Image,ImageDraw
from antenna_export import Model,pose,write_glb
from v4_params import SHADE,CONST,ledger
WORK=Path('/tmp/cad1-review/assets')
UNIT=1e8
EARTH_FACTOR=28; FLY_FACTOR=28_000_000
SAMPLE=220
# Angel (2006), axial depth and full axes of the 1.8% random-cloud example.
# A display reference; the 18.97% Case S cloud dimensions are unresolved.
LENGTH=100_000e3
AXES=(7_200e3,6_200e3)
AXIAL_FACTOR=8
TRANSVERSE_FACTOR=28
def create():
 rng=np.random.default_rng(713)
 WORK.mkdir(parents=True,exist_ok=True)
 m=Model();count=0;centers=[]
 while count<SAMPLE:
  y,z=rng.uniform(-1,1,2)
  if y*y+z*z>1: continue
  x=rng.uniform(-.5,.5)*LENGTH*AXIAL_FACTOR/UNIT
  y*=AXES[0]*.5*TRANSVERSE_FACTOR/UNIT;z*=AXES[1]*.5*TRANSVERSE_FACTOR/UNIT
  centers.append((x,y,z))
  m.group='Representative flyers'
  # Inner normal +X. Apply a small roll about that normal.
  from trimesh.transformations import rotation_matrix
  m.frame=pose((x,y,z))@rotation_matrix(math.pi/2,[0,1,0])@pose(ang=rng.uniform(0,math.tau))
  r=SHADE['flyer_optical_diameter_m']*FLY_FACTOR/UNIT/2
  m.rod((0,0,-.001),(0,0,.001),r,'Refractive disk icon','film_b' if count%3 else 'ceramic',False,28)
  m.ring((0,0,.0017),.66*r,.72*r,.001,'Optical zone icon','sapphire',False,n=28)
  for j in range(3):
   a=math.tau*j/3
   m.box((1.13*r*math.cos(a),1.13*r*math.sin(a),.001),(.38*r,.23*r,.002),'Control ear icon','amber',False,a)
  count+=1
 write_glb(m.scene(),WORK/'cloud.glb')
 (WORK/'cloud_points.json').write_text(json.dumps(centers))
 # Small-scale land outlines for a cartographic Earth symbol.
 coast=[
 [(-168,70),(-144,72),(-130,67),(-117,70),(-95,68),(-81,62),(-63,60),(-56,52),(-68,45),(-81,31),(-81,25),(-88,30),(-97,26),(-92,20),(-82,10),(-79,8),(-88,13),(-107,23),(-117,32),(-125,49),(-138,58),(-151,59),(-163,56)],
 [(-81,12),(-73,12),(-63,10),(-50,1),(-35,-6),(-39,-19),(-49,-29),(-62,-40),(-67,-55),(-73,-49),(-75,-31),(-81,-6)],
 [(-73,81),(-44,84),(-21,78),(-39,62),(-47,60),(-61,68)],
 [(-17,15),(-13,28),(-4,36),(11,37),(23,32),(32,31),(35,23),(45,12),(52,12),(48,2),(42,-4),(40,-15),(35,-24),(26,-34),(18,-34),(12,-21),(12,-8),(8,4),(0,5),(-11,6)],
 [(-10,36),(-9,44),(-2,44),(-5,48),(6,52),(9,55),(5,60),(16,70),(28,70),(26,60),(44,68),(82,73),(116,72),(141,70),(175,66),(163,59),(144,58),(139,44),(129,42),(126,34),(122,26),(109,21),(105,10),(101,9),(96,21),(88,22),(79,8),(73,19),(66,25),(60,24),(55,27),(51,25),(57,17),(45,11),(36,30),(27,37),(23,36),(13,44),(16,40),(12,41),(8,44),(2,41),(-1,37)],
 [(113,-23),(119,-17),(130,-12),(136,-14),(142,-11),(153,-26),(151,-35),(137,-35),(130,-32),(116,-35)],
 [(43,-13),(50,-12),(49,-20),(45,-26),(43,-24)]]
 im=Image.new('RGB',(1440,720),'#245471');d=ImageDraw.Draw(im)
 xy=lambda lo,la:((lo+180)*4,(90-la)*4)
 for points in coast:d.polygon([xy(*q) for q in points],fill='#74a8a0',outline='#a6c3b4',width=2)
 for lo in range(-180,181,15):d.line([xy(lo,-90),xy(lo,90)],fill='#4d8397')
 for la in range(-75,80,15):d.line([xy(-180,la),xy(180,la)],fill='#4d8397')
 im.save(WORK/'earth_atlas.bmp')
 (WORK/'context_inputs.json').write_text(json.dumps(dict(earth_r=SHADE['earth_mean_radius_m']*EARTH_FACTOR/UNIT,earth_x=SHADE['reference_earth_distance_m']/UNIT)))
if __name__=='__main__':create()
