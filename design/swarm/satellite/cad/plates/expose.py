"""Cycles camera rigs and finish library. Call with Blender -b -t 2 -P ... -- VIEW ..."""
import bpy, hashlib, json, math, sys
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
D=Path('/tmp/dyson_satart')
# CAD camera vectors point from subject to observer in the native right-handed launch frame.
RIG={
'deployed':('deployed',(.33,-.79,2.04),(0,0,0),79, (1680,875)),
'exploded':('exploded',(.43,-.83,1.83),(0,0,.3),92,(1600,920)),
'root_detail':('root_detail',(.94,-.77,.80),(.92,-4.12,0),1.42,(900,725)),
'optical_section':('optical_section',(.60,-1.15,.39),(0,-.052,0),.42,(850,695)),
'hub':('hub',(.85,-1.4,.94),(0,0,.02),2.95,(1000,700)),
'lower':('deployed',(.66,-1.45,-.62),(.58,-3.7,-.18),5.2,(1020,655)),
'section':('section',(.75,-1.48,.66),(-.07,-.062,-.244),1.13,(1100,820)),
'clevis':('clevis',(.7,-1.3,.82),(0,0,.024),.19,(720,570)),
'wheel':('wheel',(.45,-.88,1.3),(0,0,0),.232,(730,600)),
'vane':('vane',(1.5,-.8,.84),(0,0,0),.146,(810,615)),
'tension':('tension',(.6,-1.2,1.25),(0,0,0),.175,(810,615)),
'optics':('optics',(.64,-.92,1.25),(0,-.06,.025),.42,(820,680)),
'tile':('tile',(.38,-.87,1.55),(0,0,.009),1.43,(800,700)),
'rack':('rack',(-.60,-1.48,.44),(-.07,1.,.18),2.48,(1060,730)),
'collar':('rack',(-.77,-1.60,.27),(-.065,1.,.082),.25,(860,600)),
'pipe':('pipe',(-.37,-1.70,.63),(.38,-.02,-.29),.66,(900,650)),
'board':('board',(.36,-1.52,-.68),(0,0,.034),.365,(660,550)),
'layers':('layers',(.40,-1.1,.74),(0,0,.009),.162,(1024,720)),
'circuit':('circuit',(.19,.33,-1.4),(.012,0,0),.193,(1024,625)),
'cassette':('cassette',(.37,-.95,2.1),(0,0,0),5.64,(1200,560)),
'plan':('deployed',(0,0,1),(0,0,0),65,(1460,730)),
'side':('deployed',(0,-1,0),(0,0,0),65,(1460,440)),
'end':('deployed',(1,0,0),(0,0,0),32,(730,365))}
# Linear reflectances at a neutral exposure. Finishes are design visualization assumptions.
SURF={'cellglass':((.013,.048,.125),.08,.33),'cells':((.013,.039,.099),.30,.31),
      'Al':((.57,.67,.76),.86,.31),'Ti':((.35,.39,.46),.83,.31),'steel':((.22,.269,.32),.82,.29),
      'Cu':((.76,.275,.091),.85,.265),'PI':((.48,.16,.038),.41,.35),
      'CFRP':((.031,.044,.051),.50,.36),'radiator':((.76,.80,.79),.04,.48),
      'graphite':((.047,.048,.052),.36,.45),'foil':((.79,.413,.087),.84,.235),
      'mirror':((.67,.76,.84),.86,.21),'wire':((.41,.16,.052),.18,.48),'pcb':((.024,.15,.10),.36,.35),
      'equipment':((.10,.21,.27),.67,.39),'dark':((.040,.050,.061),.60,.36),
      'optic':((.043,.235,.278),.44,.16),'rear':((.38,.39,.41),.07,.57),
      'engine':((.18,.215,.245),.73,.37),'billet':((.58,.58,.58),.85,.32),
      'coating':((.65,.70,.70),.08,.48),'epoxy':((.27,.162,.068),.04,.46),
      'tungsten':((.28,.29,.30),.76,.36),'FR4':((.067,.131,.07),.3,.4),'ceramic':((.75,.71,.56),.04,.5)}
def material(m):
    key=m.name.split('.')[0]
    rgb,metal,rough=SURF.get(key,((.38,.45,.53),.4,.38))
    m.use_nodes=True; nt=m.node_tree;b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    for input_name,value in [('Base Color',(*rgb,1)),('Metallic',metal),('Roughness',rough)]:
        inp=b.inputs[input_name]
        for link in list(inp.links):nt.links.remove(link)
        inp.default_value=value
    if key in ('cellglass','optic'):
        b.inputs['Coat Weight'].default_value=.12 if key=='cellglass' else .76
        if key=='cellglass':b.inputs['Specular IOR Level'].default_value=.14
        b.inputs['Coat Weight'].default_value=.12 if key=='cellglass' else .76;b.inputs['Coat Roughness'].default_value=.14
    if key in ('foil','CFRP','Al','Ti','wire'):
        tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=93 if key=='foil' else 310
        tex.inputs['Detail'].default_value=2.5; bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.0004 if key=='foil' else .000045
        bump.inputs['Strength'].default_value=.21;nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],b.inputs['Normal'])
def render(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    file,direction,origin,span,res=RIG[name]
    bpy.ops.import_scene.gltf(filepath=str(D/(file+'.glb')),loglevel=0)
    for m in bpy.data.materials:material(m)
    sc=bpy.context.scene; origin=Vector(origin); direction=Vector(direction).normalized()
    rot=(-direction).to_track_quat('-Z','Y')
    if name=='plan':rot=(0,0,0)
    bpy.ops.object.camera_add(location=origin+direction*span*2.6)
    cam=bpy.context.object
    cam.rotation_euler=rot if name=='plan' else rot.to_euler()
    cam.data.type='ORTHO';cam.data.ortho_scale=span;cam.data.clip_start=max(.000006,span*.00001);cam.data.clip_end=span*8;sc.camera=cam
    def light(pos, energy, width, color):
        v=Vector(pos);bpy.ops.object.light_add(type='AREA',location=origin+v*span)
        ob=bpy.context.object;ob.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
        ob.data.energy=energy*span**2;ob.data.shape='DISK';ob.data.size=width*span;ob.data.color=color
    if name=='board':
        light(tuple(direction+Vector((.14,.08,.18))),13,.9,(1,.93,.82))
    light((-.5,-.65,1.0),5.2,.88,(1,.884,.75))
    light((.35,1.2,.58),8,.81,(.82,.90,1))
    light((.9,-.57,-.56),4,.69,(.77,.86,1))
    bpy.ops.object.light_add(type='SUN')
    s=bpy.context.object;s.rotation_euler=Vector((.6,.4,-1.1)).to_track_quat('-Z','Y').to_euler();s.data.energy=2.1;s.data.angle=.009; s.data.color=(1,.96,.90)
    sc.world=bpy.data.worlds.new('Space studio');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.36,.46,.62,1);bg.inputs[1].default_value=.32
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=24 if name=='deployed' else 12
    sc.cycles.use_denoising=True;sc.cycles.adaptive_threshold=.085;sc.cycles.max_bounces=3
    sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x,sc.render.resolution_y=res
    sc.render.resolution_percentage=100;sc.render.film_transparent=True;sc.view_settings.view_transform='AgX'
    sc.render.filepath=str(D/(name+'.png'))
    bpy.context.view_layer.update()
    # Record the projective locations of CAD X,Y,Z basis, so callouts and dimensions
    # project exact 3-D points after compositing the bitmap and remain camera-correct.
    def pixel(p):
        q=world_to_camera_view(sc,cam,Vector(p));return (q.x*res[0],(1-q.y)*res[1])
    (D/(name+'-proj.json')).write_text(json.dumps([pixel(p) for p in ((0,0,0),(1,0,0),(0,1,0),(0,0,1))]))
    bpy.ops.render.render(write_still=True)
    evidence={'glb':file+'.glb','sha256':hashlib.sha256((D/(file+'.glb')).read_bytes()).hexdigest(),
              'samples':sc.cycles.samples,'threads':2,'rig':RIG[name],'renderer_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (D/(name+'-exposure.json')).write_text(json.dumps(evidence))
for label in sys.argv[sys.argv.index('--')+1:]:render(label)
