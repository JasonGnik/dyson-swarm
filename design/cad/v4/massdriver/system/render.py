"""Render the read-back site GLB. Stock units and placements come from CAD."""
import math
from pathlib import Path

import bpy
from mathutils import Vector

here=Path(__file__).resolve().parent
work=Path('/tmp/md2-study')
work.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(here/'mercury_service_site.glb'))
scene=bpy.context.scene
bpy.context.view_layer.update()
meshes=[o for o in scene.objects if o.type=='MESH']
corners=[o.matrix_world@Vector(x) for o in meshes for x in o.bound_box]
center=Vector(tuple((min(v[i] for v in corners)+max(v[i] for v in corners))/2 for i in range(3)))
bpy.ops.object.camera_add(location=center+Vector((285,-155,250)))
cam=bpy.context.object
cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO'
cam.data.clip_end=2000
local=cam.rotation_euler.to_matrix().inverted()
xy=[local@(v-center) for v in corners]
cam.data.ortho_scale=2.10*max(max(abs(v.x) for v in xy),16/9*max(abs(v.y) for v in xy))
scene.camera=cam
scene.world=bpy.data.worlds.new('Ambient sky')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.72,.81,.95,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.65
bpy.ops.object.light_add(type='SUN')
sun=bpy.context.object
sun.rotation_euler=tuple(math.radians(t) for t in (24,-32,-28))
sun.data.energy=3
sun.data.angle=math.radians(4)
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=8
scene.cycles.use_denoising=True
scene.render.threads_mode='FIXED'
scene.render.threads=2
scene.render.resolution_x=1920
scene.render.resolution_y=1080
scene.render.resolution_percentage=100
scene.render.film_transparent=True
scene.render.image_settings.color_mode='RGBA'
scene.render.filepath=str(work/'md2_hero.png')
bpy.ops.render.render(write_still=True)
