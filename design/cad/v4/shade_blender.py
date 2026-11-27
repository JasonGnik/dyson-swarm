"""Cycles solar surface and local L1 context; shared technical plate camera."""
import bpy,sys,json,math
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parent; sys.path.insert(0,str(ROOT))
from antenna_blender import WORK
C=json.loads((WORK/'context_inputs.json').read_text())
def base():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.device='CPU';s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
 s.render.threads_mode='FIXED';s.render.threads=2;s.render.film_transparent=True
 s.render.image_settings.color_mode='RGBA';s.view_settings.view_transform='AgX'
 s.world=bpy.data.worlds.new('Sky');s.world.use_nodes=True
 s.world.node_tree.nodes['Background'].inputs[0].default_value=(.21,.31,.46,1)
 return s
def sphere(name,loc,r):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=72,radius=r,location=loc)
 obj=bpy.context.object;obj.name=name
 for f in obj.data.polygons:f.use_smooth=True
 m=bpy.data.materials.new(name);m.use_nodes=True;obj.data.materials.append(m)
 return m.node_tree
def make_cam(s,eye,center,span,w,h,key):
 eye=Vector(eye).normalized();quat=(-eye).to_track_quat('-Z','Y');right=quat@Vector((1,0,0));up=quat@Vector((0,1,0));center=Vector(center)
 cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Orthographic'));s.collection.objects.link(cam);s.camera=cam
 cam.location=center+eye*span*2;cam.rotation_euler=quat.to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=span;cam.data.clip_end=6*span
 s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
 (WORK/(key+'.json')).write_text(json.dumps(dict(center=list(center),right=list(right),up=list(up),span=span,w=w,h=h)))
 s.render.filepath=str(WORK/(key+'.png'));bpy.ops.render.render(write_still=True)
def sun():
 s=base();nt=sphere('Solar photosphere',(0,0,0),1);n=nt.nodes;l=nt.links;p=n['Principled BSDF']
 tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=12;tex.inputs['Detail'].default_value=6;tex.inputs['Distortion'].default_value=.45
 granular=n.new('ShaderNodeTexVoronoi');granular.inputs['Scale'].default_value=143
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.51;l.new(tex.outputs['Fac'],mix.inputs[1]);l.new(granular.outputs['Distance'],mix.inputs[2])
 ramp=n.new('ShaderNodeValToRGB');cr=ramp.color_ramp
 for i,(v,c) in enumerate([(.10,(.33,.043,.003,1)),(.31,(.92,.22,.022,1)),(.51,(1,.58,.106,1)),(.8,(1,.89,.49,1))]):
  e=cr.elements[0] if i==0 else cr.elements.new(v);e.position=v;e.color=c
 l.new(mix.outputs[0],ramp.inputs[0])
 facing=n.new('ShaderNodeLayerWeight');r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(1,1,1,1);r.color_ramp.elements[1].color=(.34,.34,.34,1);l.new(facing.outputs['Facing'],r.inputs[0])
 combo=n.new('ShaderNodeMixRGB');combo.blend_type='MULTIPLY';combo.inputs[0].default_value=.8;l.new(ramp.outputs[0],combo.inputs[1]);l.new(r.outputs[0],combo.inputs[2])
 l.new(combo.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=1.2
 p.inputs['Base Color'].default_value=(.06,.01,.002,1)
 make_cam(s,(0,-1,0),(0,0,0),2.06,420,420,'sun')
def cloud():
 s=base();bpy.ops.import_scene.gltf(filepath=str(WORK/'cloud.glb'))
 nt=sphere('Earth cartographic symbol',(C['earth_x'],0,0),C['earth_r']);tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(WORK/'earth_atlas.bmp'))
 nt.links.new(tex.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
 bpy.context.object.rotation_euler.z=1.1
 bpy.ops.object.light_add(type='SUN',location=(-20,-17,13));bpy.context.object.rotation_euler=Vector((1,.7,-.55)).to_track_quat('-Z','Y').to_euler()
 bpy.context.object.data.energy=3.5;bpy.context.object.data.angle=.12
 make_cam(s,(.30,-1,.18),(8.7,0,0),28.4,1370,530,'cloud')
if __name__=='__main__':sun();cloud()
