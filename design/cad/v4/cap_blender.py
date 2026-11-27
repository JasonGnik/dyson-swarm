"""Cycles optical-face detail for the sector plate. config and TIFFs live in the work dir."""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

sys.path.insert(0,str(Path(__file__).resolve().parent))
from cap_detail import PANEL as D
off=D['vane_offset_fraction']
work=Path(sys.argv[sys.argv.index('--')+1])
cfg=json.loads((work/'config.json').read_text())
s=cfg['side_m']
scene=bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.world=bpy.data.worlds.new('Dark reflection field')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.18,.26,.38,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.36
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=28
scene.cycles.use_denoising=True
scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.render.threads_mode='FIXED'
scene.render.threads=2
scene.render.film_transparent=True
scene.render.image_settings.file_format='TIFF'
scene.render.image_settings.color_mode='RGBA'
scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.view_settings.exposure=-2.1

from cap_panel_detail import build_panel
build_panel(cfg,scene)
def lamp(name,pos,color,power,size):
    data=bpy.data.lights.new(name,'AREA')
    data.shape='RECTANGLE'
    data.size=size[0]
    data.size_y=size[1]
    data.energy=power
    data.color=color
    o=bpy.data.objects.new(name,data)
    scene.collection.objects.link(o)
    o.location=pos
    o.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
lamp('Strip reflection',(-.9,.8,1.4),(.68,.82,1),110,(1.45,.65))
lamp('Warm return',(.8,.2,1.6),(1,.85,.66),62,(1.2,.55))
lamp('Rim',(.1,-1,.9),(.65,.8,1),49,(1.1,.55))
cam=bpy.data.cameras.new('Orthographic')
cam.type='ORTHO'
cam.clip_start=.001
obj=bpy.data.objects.new(cam.name,cam)
scene.collection.objects.link(obj)
scene.camera=obj
meta={}
for key,direction,span,size in [('plan',(0,0,1),1.04,(520,520)),('oblique',(.59,-.82,1.25),1.54,(760,540))]:
    obj.location=Vector(direction).normalized()*3
    obj.rotation_euler=(0,0,0) if key=='plan' else (-obj.location).to_track_quat('-Z','Y').to_euler()
    cam.ortho_scale=span
    scene.render.resolution_x,scene.render.resolution_y=size
    bpy.context.view_layer.update()
    meta[key]={}
    for name,point in dict(hub=(0,0,.025),vane=(0,off,.006),boom=(.29,-.29,.01),clevis=(.257,off,.006)).items():
        v=world_to_camera_view(scene,obj,Vector(point))
        meta[key][name]=[v.x*size[0],(1-v.y)*size[1]]
    scene.render.filepath=str(work/(key+'.tif'))
    bpy.ops.render.render(write_still=True)
(work/'camera.json').write_text(json.dumps(meta))
