"""Blender 4.2.3, Cycles CPU, two threads. Emit TIFF and camera projection JSON."""
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

work,key=sys.argv[sys.argv.index('--')+1:]
work=Path(work)
poses=json.loads((work/'locations.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.world=bpy.data.worlds.new('Cold reflection field')
s.world.use_nodes=True
bg=s.world.node_tree.nodes['Background']
bg.inputs[0].default_value=(.30,.40,.57,1)
bg.inputs[1].default_value=.47
s.render.engine='CYCLES'
s.cycles.device='CPU'
s.cycles.samples=24
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_min_samples=3
s.cycles.adaptive_threshold=.10
s.cycles.max_bounces=4
s.cycles.use_denoising=True
s.cycles.denoiser='OPENIMAGEDENOISE'
s.render.threads_mode='FIXED'
s.render.threads=2
s.render.resolution_percentage=100
s.render.film_transparent=True
s.render.image_settings.file_format='TIFF'
s.render.image_settings.color_mode='RGBA'
s.render.image_settings.color_depth='8'
s.view_settings.view_transform='AgX'
bpy.ops.import_scene.gltf(filepath=str(work/'modules.glb'))
prototypes={}
for ob in list(s.objects):
    if ob.type=='MESH':
        name,layer,finish=ob.name.split('~')
        if name=='Native work circle':
            soil=ob.data.materials[0].copy()
            soil.name='Native contrasting soil'
            bs=soil.node_tree.nodes.get('Principled BSDF')
            tex=soil.node_tree.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=75
            pal=soil.node_tree.nodes.new('ShaderNodeValToRGB')
            pal.color_ramp.elements[0].color=(.036,.040,.046,1);pal.color_ramp.elements[1].color=(.14,.125,.11,1)
            soil.node_tree.links.new(tex.outputs['Fac'],pal.inputs[0])
            soil.node_tree.links.new(pal.outputs['Color'],bs.inputs['Base Color'])
            ob.data.materials[0]=soil
        prototypes.setdefault(name,[]).append((layer,ob.data,ob.matrix_world.copy()))
        if finish in ('alloy','iron','teal','copper','white','oxide','foil'):
            for p in ob.data.polygons:p.use_smooth=True
            ob.data.set_sharp_from_angle(angle=math.radians(32))
    bpy.data.objects.remove(ob,do_unlink=True)
for m in bpy.data.materials:
    if m.name=='basalt':
        shader=m.node_tree.nodes.get('Principled BSDF')
        shader.inputs['Base Color'].default_value=(.17,.18,.19,1)
        shader.inputs['Roughness'].default_value=.78

def place(name,xyz,hide=(),offset=None):
    for layer,mesh,matrix in prototypes[name]:
        if layer in hide:continue
        delta=(offset or {}).get(layer,(0,0,0))
        ob=bpy.data.objects.new(name,mesh)
        s.collection.objects.link(ob)
        ob.matrix_world=Matrix.Translation(Vector(xyz)+Vector(delta))@matrix

def instances(name,points):
    # Blender collection instances share geometry and the material group transforms.
    coll=bpy.data.collections.new(name+' prototype')
    for _,mesh,matrix in prototypes[name]:
        ob=bpy.data.objects.new(name,mesh);coll.objects.link(ob);ob.matrix_world=matrix
    for i,xyz in enumerate(points):
        ob=bpy.data.objects.new(name,None)
        s.collection.objects.link(ob)
        ob.instance_type='COLLECTION';ob.instance_collection=coll;ob.location=xyz

def finish(name,rgb,roughness=.75):
    m=bpy.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Roughness'].default_value=roughness
    return m

def block(name,xyz,dims,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=xyz)
    obj=bpy.context.object;obj.name=name;obj.dimensions=dims;obj.data.materials.append(m)
    return obj

def cables(points,radius,mat):
    c=bpy.data.curves.new('Concept service routing','CURVE');c.dimensions='3D'
    c.bevel_depth=radius;c.bevel_resolution=2
    sp=c.splines.new('POLY');sp.points.add(len(points)-1)
    for point,xyz in zip(sp.points,points):point.co=(*xyz,1)
    ob=bpy.data.objects.new('Service line',c)
    s.collection.objects.link(ob);c.materials.append(mat)

def light(name,pos,aim,color,energy,size):
    l=bpy.data.lights.new(name,'AREA')
    l.energy=energy;l.color=color;l.shape='DISK';l.size=size
    ob=bpy.data.objects.new(name,l);s.collection.objects.link(ob)
    ob.location=pos;ob.rotation_euler=(Vector(aim)-ob.location).to_track_quat('-Z','Y').to_euler()

def site_ground():
    ground=finish('Plot datum, native soil',(.120,.135,.145))
    nodes=ground.node_tree.nodes
    n=nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=28;n.inputs['Detail'].default_value=5
    ramp=nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=(.037,.047,.054,1);ramp.color_ramp.elements[1].color=(.155,.151,.146,1)
    ground.node_tree.links.new(n.outputs['Fac'],ramp.inputs[0])
    ground.node_tree.links.new(ramp.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    block('Industrial platform on local flat datum',(0,-8,-1.035),(240,182,2.),ground)
    pad=finish('Compacted court',(.175,.182,.180))
    for x,y,w,d in [(-94,56,34,22),(-64,52,28,16),(-32,52,28,16),(-63,12,30,18),
                    (-14,12,26,18),(36,41,38,23),(33,2,40,24),(86,55,32,25),
                    (78,10,15,14),(80,-36,32,18),(-70,-58,78,58),(18,-74,70,49)]:
        block('Court finish',(x,y,-.032),(w,d,.06),pad)
    lane=finish('Service lane',(.086,.096,.10))
    for x,y,w,d in [(-3,73,213,4),(-5,20,4,100),(25,-22,95,3.4)]:
        block('Illustrative haul lane',(x,y,-.018),(w,d,.016),lane)

def camera(target,eye,span,width,height):
    data=bpy.data.cameras.new('Orthographic camera');data.type='ORTHO';data.ortho_scale=span
    data.clip_start=.001;data.clip_end=2300
    ob=bpy.data.objects.new('Orthographic camera',data);s.collection.objects.link(ob)
    ob.location=Vector(target)+Vector(eye).normalized()*span*2.1
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    s.camera=ob;s.render.resolution_x=width;s.render.resolution_y=height
    return ob

if key=='site':
    for n,pts in poses['campus'].items():
        keep=[p for p in pts if -119<p[0]<119 and -98<p[1]<83]
        if keep:instances(n,keep)
    site_ground()
    center=(-1,-7,1);eye=(.42,1,.92);span=296;size=(1280,790)
    anchors={'mre':(-64,52,1.),'warm':(-70,-58,.46),'cold':(18,-74,.46),'pack':(86,55,1.),'yard':(80,-36,1.2)}
elif key=='cell':
    place('Cartridge',(0,0,0),hide=('near',),offset={'hood':(0,0,.26),'electrodes':(0,0,.10)})
    center=(0,0,.43);eye=(.52,-1,.37);span=1.01;size=(830,800)
    anchors={'hood':(0,.074,.86),'plates':(0,-.005,.37),'liner':(-.145,-.065,.455),'tap':(-.066,-.22,.193)}
elif key=='carbon':
    place('Retort',(0,0,0),hide=('near',),offset={'lid':(0,0,.27)})
    place('Gas recycle',(3.75,0,0))
    place('Gas transfer spool',(0,0,0))
    center=(2.01,0,1.19);eye=(.40,-1,.49);span=7.05;size=(840,436)
    anchors={'hearth':(0,0,.62),'loop':(3.12,.14,1.12)}
elif key=='field':
    place('Tracker wing',(0,0,0));place('Tracker mast',(0,0,0))
    center=(0,0,3.7);eye=(.67,-1,.21);span=9.65;size=(470,530);anchors={}
elif key=='landing':
    for name,points in poses['landing'].items():instances(name,points)
    center=(-4.5,-.4,3.60);eye=(.53,-1,.54);span=46;size=(1270,775)
    anchors={'basket':(-9.3,0,1.13),'gantry':(2,0,5.9),'rover':(1,-6.4,1.45),'beacon':(7.23,-13,1.18)}
elif key=='yard':
    for n,points in poses['freight_yard'].items():instances(n,points)
    pad=finish('Receiving court',(.112,.127,.127))
    block('Surface receiving yard',(0,0,-.11),(32,18,.22),pad)
    place('Hauler',(-10,6,0))
    center=(0,0,.51);eye=(.44,-1,.72);span=39;size=(1250,650)
    anchors={'hauler':(-10,6,1.36),'stock':(-5.375,0,1.10),'bench':(3,-6.8,1.20)}
elif key=='stillage':
    place('Stillage',(0,0,0),offset={'lid':(0,0,.32)})
    center=(0,0,.68);eye=(.64,-1,.63);span=2.78;size=(560,480)
    anchors={'corner':(-.70,-.55,.86)}
else:
    raise ValueError(key)
cam=camera(center,eye,span,*size)
scale=span
for name,direction,tint,intensity,diameter in [
    ('Broad key',(-.68,-1,1.33),(1,.86,.70),39,.56),
    ('Sky softbox',(.52,.80,1.18),(.66,.80,1),22,.65),
    ('Edge strip',(1,-.60,.70),(.68,.93,1),11,.44)]:
    pos=Vector(center)+Vector(direction)*scale
    light(name,pos,center,tint,intensity*scale**2,diameter*scale)
bpy.context.view_layer.update()
pts={}
for name,xyz in anchors.items():
    point=world_to_camera_view(s,cam,Vector(xyz))
    pts[name]=[float(point.x),float(1-point.y)]
(work/(key+'.json')).write_text(json.dumps({'anchors':pts,'metres_per_pixel':span/max(size),'size':size}))
s.render.filepath=str(work/(key+'.tif'))
bpy.ops.render.render(write_still=True)
