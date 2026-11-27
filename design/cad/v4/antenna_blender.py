"""Headless Cycles hardware passes. Blender -b --factory-startup -t 2 -P antenna_blender.py -- [views]."""
import bpy, math, json,sys
from mathutils import Vector
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
WORK=Path('/tmp/cad1-review/assets')
EX=ROOT/'exports'
# Inputs are Z-up after glTF import. Automatic orthographic fit is computed on actual vertices.
VIEWS={
 'guide':(WORK/'antenna_guide.glb',(.58,-1,.65),(420,195),1.11),
 'hero':(WORK/'antenna_hero.glb',(-.53,-1,.90),(1390,620),1.13),
 'cold':(WORK/'antenna_cold.glb',(.41,-.8,.74),(1070,590),1.16),
 'head':(WORK/'antenna_emitter.glb',(.50,-1,.61),(770,485),1.13),
 'fly':(WORK/'shade_display.glb',(.26,-.92,1.48),(1080,650),1.13),
 'ear':(WORK/'shade_ear.glb',(.32,-1,1.30),(570,275),1.10),
 'exp':(WORK/'shade_exploded.glb',(.39,-1,.52),(720,515),1.13),
 'station':(EX/'station4_v4.glb',(-.73,-1,.77),(1300,720),1.12),
 'jets':(WORK/'station4_channels.glb',(.30,-.96,.79),(1130,680),1.12),
 'joint':(WORK/'station4_joint.glb',(.73,-.50,.45),(645,286),1.16),
 'platform':(WORK/'station4_platform.glb',(.55,-.88,.85),(640,385),1.10),
}
def render(key):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 path,eye,(w,h),margin=VIEWS[key]
 bpy.ops.import_scene.gltf(filepath=str(path),import_pack_images=False)
 s=bpy.context.scene
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=14;s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
 s.render.threads_mode='FIXED';s.render.threads=2
 s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
 s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA'
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.10
 s.world=bpy.data.worlds.new('Navy studio');s.world.use_nodes=True
 bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.27,.33,.43,1);bg.inputs[1].default_value=.65
 eye=Vector(eye).normalized(); quat=(-eye).to_track_quat('-Z','Y');right=quat@Vector((1,0,0));up=quat@Vector((0,1,0))
 xyz=[]
 for ob in list(s.objects):
  if ob.type!='MESH':continue
  v=np.empty(len(ob.data.vertices)*3,dtype='f');ob.data.vertices.foreach_get('co',v)
  t=np.array(ob.matrix_world); xyz.append(v.reshape(-1,3)@t[:3,:3].T+t[:3,3])
 pts=np.vstack(xyz);axes=np.array([right,up,eye]);pp=pts@axes.T
 mid=(pp.min(0)+pp.max(0))/2
 span=max(np.ptp(pp[:,0]),np.ptp(pp[:,1])*w/h)*margin;center=Vector(mid@axes)
 cam=bpy.data.objects.new('Orthographic camera',bpy.data.cameras.new('Optics'));s.collection.objects.link(cam)
 s.camera=cam;cam.rotation_euler=quat.to_euler();cam.location=center+eye*span*2
 cam.data.type='ORTHO';cam.data.ortho_scale=span;cam.data.clip_start=span*.00002;cam.data.clip_end=span*6
 for name,vec,power,color,size in [('Warm key',(-1,-1,1.7),13,(1,.86,.67),.89),('Cold fill',(1,.24,1.00),12,(.60,.79,1),.72),('Edge',(-.2,1.7,.58),19,(.88,.94,1),.64)]:
  light=bpy.data.lights.new(name,'AREA');ob=bpy.data.objects.new(name,light);s.collection.objects.link(ob)
  ob.location=center+Vector(vec)*span;ob.rotation_euler=(center-ob.location).to_track_quat('-Z','Y').to_euler()
  light.energy=span**2*power;light.shape='DISK';light.size=span*size;light.color=color
 # Store camera-visible points on named component groups. A nearest-to-centre
 # vertex alone can belong to a buried component in this dense assembly.
 if key in ('station','jets','platform','ear','joint'):
  deps=bpy.context.evaluated_depsgraph_get()
  pts_by_name={}
  for obj in s.objects:
   if obj.type!='MESH': continue
   samples=[]
   faces=obj.data.polygons
   for face in list(faces)[::max(1,len(faces)//90)]:
    point=obj.matrix_world @ face.center
    hit,loc,normal,idx,first,_=s.ray_cast(deps,point+eye*span*2,-eye,distance=span*3)
    if hit and first.name == obj.name:
     samples.append(list(loc))
   if samples: pts_by_name[obj.name]=samples
  (WORK/(key+'_visible.json')).write_text(json.dumps(pts_by_name))
 # Finish across scales with sparse registration texture, independent of geometry dimensions.
 for mat in bpy.data.materials:
  if not mat.use_nodes:continue
  nt=mat.node_tree;p=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
  if p is None:continue
  if key in ('fly','exp') and mat.name=='screen':
   p.inputs['Metallic'].default_value=.12
   # A display finish lets the open-background color read through the screen.
   # These shaders are not the four-level optical transmission calculation.
   trans=nt.nodes.new('ShaderNodeBsdfTransparent')
   mix=nt.nodes.new('ShaderNodeMixShader');mix.inputs[0].default_value=.42
   out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
   nt.links.new(p.outputs[0],mix.inputs[1]);nt.links.new(trans.outputs[0],mix.inputs[2])
   nt.links.new(mix.outputs[0],out.inputs['Surface'])
  if any(code in mat.name for code in ['screen','film_','ceramic','carbon','graphite','warm','Ceramic']):
   noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=85;noise.inputs['Detail'].default_value=2.0
   bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.13;bump.inputs['Distance'].default_value=span*.00020
   nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],p.inputs['Normal'])
 s.render.filepath=str(WORK/(key+'.png'));bpy.ops.render.render(write_still=True)
 (WORK/(key+'.json')).write_text(json.dumps(dict(center=list(center),right=list(right),up=list(up),span=span,w=w,h=h)))
if __name__=='__main__':
 keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
 for key in keys or VIEWS:render(key)
