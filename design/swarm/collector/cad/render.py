"""Blender 4.2 CPU render and camera projection, adapted from design/cad/v3."""
import json,sys
from pathlib import Path
from math import radians,pi
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector,Matrix
args=sys.argv[sys.argv.index('--')+1:];work=Path(args[0]);names=args[1:]
meta=json.loads((work/'views.json').read_text())

def light(scene,name,kind,offset,target,color,power,size):
    data=bpy.data.lights.new(name,kind);data.energy=power;data.color=color
    if kind=='SUN':data.angle=size
    else:data.shape='DISK';data.size=size
    ob=bpy.data.objects.new(name,data);scene.collection.objects.link(ob);ob.location=target+Vector(offset)
    ob.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler()

def render(name):
    bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=str(work/f'{name}.glb'),loglevel=3)
    obs=[o for o in scene.objects if o.type=='MESH']
    for mat in bpy.data.materials:
        if not mat.use_nodes:continue
        bs=mat.node_tree.nodes.get('Principled BSDF')
        if not bs:continue
        if mat.name.startswith('glass') and name=='cutaway_pv_stack':
            bs.inputs['Base Color'].default_value=(.35,.70,.81,1)
            bs.inputs['Transmission Weight'].default_value=.62;bs.inputs['Roughness'].default_value=.17
            bs.inputs['Metallic'].default_value=.04
        if mat.name=='vanefoil':
            nt=mat.node_tree
            geo=nt.nodes.new('ShaderNodeNewGeometry')
            mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.65,.71,.74,1);mix.inputs[2].default_value=(.17,.22,.25,1)
            nt.links.new(geo.outputs['Backfacing'],mix.inputs[0]);nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
        if name=='swarm_patch' and mat.name=='pv':
            # The camera looks sunward at the thermal backs of the orbiting blankets.
            nt=mat.node_tree
            for link in list(bs.inputs['Base Color'].links):nt.links.remove(link)
            bs.inputs['Base Color'].default_value=(.54,.65,.70,1)
            bs.inputs['Metallic'].default_value=.24;bs.inputs['Roughness'].default_value=.45
        if mat.name=='mli':
            nt=mat.node_tree;noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=38
            bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.006
            nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
    points=[ob.matrix_world@Vector(v) for ob in obs for v in ob.bound_box]
    anchors=meta['anchors'][name]
    direction=Vector(meta['camera'][name]).normalized()
    if name=='swarm_patch':
        pitch=meta['pitch'];template=bpy.data.collections.new('Industrial slot glyph')
        for ob in list(scene.objects):
            for c in list(ob.users_collection):c.objects.unlink(ob)
            template.objects.link(ob)
        points=[]
        def pos(i,j):return Vector(((i-8.5)*pitch+(j%2)*pitch*.33,0,(j-7.5)*pitch))
        for i in range(18):
            for j in range(16):
                ob=bpy.data.objects.new(f'Lane {j+1:02d} slot {i+1:02d}',None)
                scene.collection.objects.link(ob);ob.instance_type='COLLECTION';ob.instance_collection=template
                ob.scale=(16,)*3;ob.location=pos(i,j)
                p=ob.location;points.extend([p+Vector((dx,0,dz)) for dx in (-425,425) for dz in (-110,110)])
        anchors=[list(pos(3,4)),list(pos(10,10)),list(pos(15,3))]
        direction=Vector((.23,-1,-.96)).normalized()
    rotation=(-direction).to_track_quat('-Z','Y')
    axes=[rotation@Vector(v) for v in [(1,0,0),(0,1,0),(0,0,1)]]
    limits=[(min(p.dot(axis) for p in points),max(p.dot(axis) for p in points)) for axis in axes]
    center=sum([axis*((a+b)/2) for axis,(a,b) in zip(axes,limits)],Vector((0,0,0)))
    # Reserve the right third for annotation and top/bottom for title and scale.
    w,h=1920,1080; region=(62,204,1374,883)
    span=max((limits[0][1]-limits[0][0])*w/(region[2]-region[0]),(limits[1][1]-limits[1][0])*w/(region[3]-region[1]))
    if name=='swarm_patch':span*=1.02
    cx,cy=(region[0]+region[2])/2,(region[1]+region[3])/2
    target=center+axes[0]*((w/2-cx)*span/w)+axes[1]*((cy-h/2)*span/w)
    bpy.ops.object.camera_add(location=target+direction*span*1.65)
    camera=bpy.context.object;camera.rotation_euler=rotation.to_euler();camera.data.type='ORTHO'
    camera.data.ortho_scale=span;camera.data.clip_start=span*.00001;camera.data.clip_end=span*5;scene.camera=camera
    scene.world=bpy.data.worlds.new('Low luminance studio sky');scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.33,.47,.69,1);bg.inputs[1].default_value=.26
    light(scene,'Sun','SUN',Vector((-.5,-.86,1.84))*span,center,(1,.90,.77),2.65,.07)
    light(scene,'Sky fill','AREA',Vector((.63,-1,.78))*span,center,(.55,.75,1),span**2*11,span*1.3)
    light(scene,'Rim','AREA',Vector((.55,1,.62))*span,center,(.84,.92,1),span**2*25,span*1.24)
    if name=='swarm_patch':
        light(scene,'Backside studio fill','SUN',direction*span,center,(.79,.89,1),3.3,.18)
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=64
    scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_min_samples=4;scene.cycles.adaptive_threshold=.08
    scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE';scene.cycles.max_bounces=4
    scene.render.threads_mode='FIXED';scene.render.threads=4
    scene.render.film_transparent=True;scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    bpy.context.view_layer.update()
    coords=[]
    for p in anchors:
        v=world_to_camera_view(scene,camera,Vector(p));coords.append([v.x*w,(1-v.y)*h])
    def project(p):
        v=world_to_camera_view(scene,camera,Vector(p));return [v.x*w,(1-v.y)*h]
    guides=[]
    if name=='swarm_patch':
        guides=[[project(pos(9,10)),project(pos(10,10))],[project(pos(15,3)),project(pos(15,4))]]
    if name=='detail_bus_avionics_propulsion':
        # Meridional outward hemisphere. Angular occupancy has no plume-width allocation.
        from math import sin,cos
        guides=[[project((.28*cos(pi*k/32),0,.09+.28*sin(pi*k/32))) for k in range(33)]]
    if name=='hero':
        from math import sqrt
        for x in (-meta['vane_x'],meta['vane_x']):
            for sy in (-1,1):
                y=sy*meta['vane_y'];guides.append([project((x,y,0)),project((x,y+sy*1.25,-1.25))])
    (work/(name+'.json')).write_text(json.dumps(dict(anchors=coords,guides=guides,px_m=w/span,source=anchors)))
    scene.render.filepath=str(work/(name+'.png'));bpy.ops.render.render(write_still=True)

for name in names:
    if (work/'.cancel').exists():break
    render(name)
