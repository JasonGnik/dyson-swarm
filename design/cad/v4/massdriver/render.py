"""Blender 4.2.3. Render individual plate windows and project feature coordinates."""
import json
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HERE=Path(__file__).resolve().parent
WORK=Path(os.environ['MD_RENDER_WORK'])
view=sys.argv[-1]
scene=bpy.context.scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.cycles.max_bounces=4
scene.render.threads_mode='FIXED'
scene.render.threads=2
scene.render.film_transparent=True
scene.render.image_settings.file_format='TIFF'
scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='AgX'
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.45,.53,.66,1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.55
names={'tray':'lunar_tray','yard':'moon_court','drum':'magnesium_drum','pallet':'transfer_pallet','panel':'radiator_cassette','site':'mercury_block'}
bpy.ops.import_scene.gltf(filepath=str(HERE/'exports'/f'{names[view]}.glb'))
objects=[o for o in scene.objects if o.type=='MESH']
def paint(o,rgb,metal=.35):
    m=bpy.data.materials.new(o.name);m.use_nodes=True
    node=m.node_tree.nodes.get('Principled BSDF')
    node.inputs['Base Color'].default_value=(*rgb,1)
    node.inputs['Metallic'].default_value=metal
    node.inputs['Roughness'].default_value=.42
    o.data=o.data.copy()
    o.data.materials.clear();o.data.materials.append(m)
def box(name,loc,dims,rgb):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    ob=bpy.context.object;ob.name=name;ob.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    paint(ob,rgb,0.08)
    mod=ob.modifiers.new('Dressed edges','BEVEL')
    mod.width=min(dims)*.035;mod.segments=2
    objects.append(ob)
    return ob
def move_world(o,delta):
    m=o.matrix_world.copy();m.translation+=Vector(delta);o.matrix_world=m

anchors={}
if view=='tray':
    for o in objects:
        if o.name.startswith(('Lid','Top hem','Side catch')):
            move_world(o,(0,0,.40))
        if o.name.startswith('Interleaf'):
            z=min((o.matrix_world@Vector(v)).z for v in o.bound_box)
            i=round((z-.009)/.052)
            move_world(o,(0,0,.28+i*.022))
    for i in range(4):
        box('Glass-ceramic example paver',(0,0,.319+i*.074),(.4,.25,.05),(.28,.37,.38))
    anchors={'Cover':(.16,-.12,.687),'Pavers':(.18,-.12,.465),'Tray':(.2,-.16,.12)}
elif view=='drum':
    for o in objects:
        if o.name.startswith(('Removable cover','Captive lid dog','Dog pin')):
            move_world(o,(0,0,.37))
    anchors={'Cover':(.36,-.26,1.54),'Wall':(.25,-.42,.75),'Skid':(.3,-.28,.088)}
elif view=='panel':
    for o in objects:
        if o.name.startswith('Bonded rectangular'):
            paint(o,(.12,.35,.39),.55)
        if o.name.startswith('Distribution header'):
            paint(o,(.56,.30,.09),.5)
    anchors={'Header':(-4.25,-4.925,.078),'Channels':(-4.05,-4.18,.113),'Flange':(-4.60,-4.925,.059)}
elif view=='yard':
    for o in objects:
        if o.name.startswith('Court extent'):continue
        rgb=(.41,.49,.50)
        if '[iron]' in o.name:rgb=(.13,.18,.21)
        elif any(x in o.name.lower() for x in ('latch','reader','stop')):rgb=(.66,.33,.07)
        paint(o,rgb)
elif view=='site':
    anchors={}
direction={'tray':(1.45,-2,1.1),'drum':(1.75,-2.8,1.6),'panel':(1.0,-1.45,-1.75),
           'yard':(1.2,-1.8,1.65),'pallet':(.88,-1.8,1.25),'site':(.40,-.80,1.75)}[view]
bpy.context.view_layer.update()
corners=[o.matrix_world@Vector(v) for o in objects for v in o.bound_box]
lo=Vector([min(v[i] for v in corners) for i in range(3)])
hi=Vector([max(v[i] for v in corners) for i in range(3)])
center=(lo+hi)/2
span=max(hi-lo)
def light(name,offset,power,color):
    lamp=bpy.data.lights.new(name,'AREA');lamp.energy=power*span**2;lamp.shape='DISK';lamp.size=span*1.3;lamp.color=color
    obj=bpy.data.objects.new(name,lamp);scene.collection.objects.link(obj)
    obj.location=center+Vector(offset)*span
    obj.rotation_euler=(center-obj.location).to_track_quat('-Z','Y').to_euler()
light('Key',(-.9,-1.1,1.5),110,(.92,.96,1))
light('Rim',(1.8,.9,1.1),135,(1,.83,.64))
light('Underside',(.5,-1,-1.1),95,(.71,.86,1))
cam=bpy.data.objects.new('Plate camera',bpy.data.cameras.new('Ortho'))
scene.collection.objects.link(cam);scene.camera=cam
cam.location=center+Vector(direction).normalized()*span*4
cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.type='ORTHO';cam.data.clip_start=.001;cam.data.clip_end=span*20
hero=view in ('tray','drum','panel')
width,height=(1240,720) if hero else (550,325)
scene.render.resolution_x=width;scene.render.resolution_y=height;scene.render.resolution_percentage=100
bpy.context.view_layer.update()
inv=cam.matrix_world.inverted()
uv=[inv@v for v in corners]
left,right=min(v.x for v in uv),max(v.x for v in uv)
bottom,top=min(v.y for v in uv),max(v.y for v in uv)
d=cam.matrix_world.to_quaternion()@Vector(((left+right)/2,(bottom+top)/2,0))
cam.location+=d
cam.data.ortho_scale=max(right-left,(top-bottom)*width/height)*(1.09 if hero else 1.04)
if view=='panel':
    focus=Vector((-4.15,-4.28,.105))
    cam.location=focus+Vector(direction).normalized()*span*4
    cam.data.ortho_scale=3.15
bpy.context.view_layer.update()
xy={}
for label,pt in anchors.items():
    nd=world_to_camera_view(scene,cam,Vector(pt));xy[label]=[nd.x*width,(1-nd.y)*height]
(WORK/f'{view}.json').write_text(json.dumps(dict(anchors=xy,m_per_pixel=cam.data.ortho_scale/width)))
scene.render.filepath=str(WORK/f'{view}.tif')
bpy.ops.render.render(write_still=True)
