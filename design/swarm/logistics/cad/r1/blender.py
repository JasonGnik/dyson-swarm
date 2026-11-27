"""Blender 4.2 Cycles renderer. Run via render.sh to take the shared lock."""
import json,math,sys,time
from pathlib import Path
import bpy,bmesh
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
HERE=Path(__file__).resolve().parent
WORK=HERE/'.work'
VIEWS=json.loads((WORK/'views.json').read_text())
key=sys.argv[sys.argv.index('--')+1]
v=VIEWS[key]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
for asset in v['assets']:
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=asset['file'])
    for ob in set(bpy.data.objects)-before:
        if ob.type!='MESH':
            continue
        group=ob.name.split('__')[0]
        if asset['groups'] is not None and group not in asset['groups']:
            bpy.data.objects.remove(ob,do_unlink=True)
            continue
        m=ob.matrix_world.copy()
        ob.parent=None
        ob.matrix_world=m
        ob.location+=Vector(asset['base'])+Vector(asset['moves'].get(group,[0,0,0]))
        ob['group']=group
        if group in ('xenon','fuel','oxid','helium','dish','ascenttank','cargo','tanker','hls'):
            # Smooth curved surfaces only. Avoid averaged normals across square end faces.
            for face in ob.data.polygons:
                if len(face.vertices)==3:
                    face.use_smooth=True
        if group in ('shield','blankets','ascenttank'):
            for mat in ob.data.materials:
                if not mat or mat.name.split('.')[0] not in ('foil','gold') or mat.node_tree.nodes.get('MLI wrinkles'): continue
                nt=mat.node_tree
                noise=nt.nodes.new('ShaderNodeTexNoise');noise.name='MLI wrinkles'
                noise.inputs['Scale'].default_value=135;noise.inputs['Detail'].default_value=2.8
                bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.045;bump.inputs['Strength'].default_value=.19
                nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
                nt.links.new(bump.outputs['Normal'],nt.nodes.get('Principled BSDF').inputs['Normal'])
bpy.context.view_layer.update()
if 'cut' in v:
    c=v['cut']
    for ob in list(scene.objects):
        if ob.type!='MESH' or ob.get('group') not in ('fuel','oxid','deck','legs','landerav','hoist','descent'):continue
        bm=bmesh.new();bm.from_mesh(ob.data)
        inv=ob.matrix_world.inverted()
        co=inv@Vector((0,c['plane_y'],0))
        normal=ob.matrix_world.to_3x3().transposed()@Vector((0,1,0))
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=co,plane_no=normal,clear_inner=True,dist=1e-6)
        bm.to_mesh(ob.data);bm.free()
    # Edge ring on each cut spherical envelope. Its annulus is the OD-to-ID
    # allocation including insulation/standoffs; it does not specify liner gauge.
    mat=bpy.data.materials.new('Section edge');mat.diffuse_color=(.80,.37,.11,1)
    mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.88,.45,.16,1)
    for z in (c['lo'],c['hi']):
        for x in (-1,1):
            verts=[]; faces=[]
            for j in range(120):
                a=2*math.pi*j/120
                for r in (c['id']/2,c['d']/2):
                    verts.append((c['xmid']+x*(c['d']+.07)/2+r*math.cos(a),c['plane_y']-.001,z+r*math.sin(a)))
                i=2*j;k=(i+2)%240;faces.append((i,k,k+1,i+1))
            me=bpy.data.meshes.new('Tank rim');me.from_pydata(verts,[],faces);me.materials.append(mat)
            ob=bpy.data.objects.new('Tank rim',me);scene.collection.objects.link(ob)
scene.world=bpy.data.worlds.new('Deep space')
scene.world.use_nodes=True
bg=scene.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.44,.54,.71,1);bg.inputs['Strength'].default_value=.53
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=64
scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.055
scene.cycles.adaptive_min_samples=4
scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.cycles.max_bounces=4;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=2
scene.render.threads_mode='FIXED';scene.render.threads=4
scene.render.film_transparent=True;scene.render.resolution_x=1920;scene.render.resolution_y=1080
scene.render.resolution_percentage=100;scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='AgX'
# Project actual vertices for tight framing; a material batch's bounding box
# otherwise overestimates the silhouette of diagonally splayed deployables.
import numpy as np
direction=Vector(v['direction']).normalized()
rot=(-direction).to_track_quat('-Z','Y')
vx,vy=rot@Vector((1,0,0)),rot@Vector((0,1,0))
low=np.full(3,np.inf);high=-low
for ob in scene.objects:
    if ob.type!='MESH' or not ob.data.vertices:continue
    verts=np.empty(len(ob.data.vertices)*3,dtype=np.float32);ob.data.vertices.foreach_get('co',verts)
    world=np.array(ob.matrix_world)
    mv=np.stack((vx,vy,direction))@world[:3,:3]
    coords=verts.reshape(-1,3)@mv.T+(np.stack((vx,vy,direction))@world[:3,3])
    low=np.minimum(low,coords.min(axis=0));high=np.maximum(high,coords.max(axis=0))
mid=(low+high)/2
center=vx*mid[0]+vy*mid[1]+direction*mid[2]
span=max(high[0]-low[0],(high[1]-low[1])*1920/1080)*1.065
cam=bpy.data.cameras.new('Orthographic');cam.type='ORTHO';cam.ortho_scale=span;cam.clip_end=span*8
cob=bpy.data.objects.new('Plate camera',cam);scene.collection.objects.link(cob);scene.camera=cob
cob.location=center+direction*span*2;cob.rotation_euler=rot.to_euler()
def lamp(name,kind,vector,color,energy,size):
    data=bpy.data.lights.new(name,kind);data.color=color;data.energy=energy
    if kind=='AREA':data.shape='DISK';data.size=size
    else:data.angle=size
    ob=bpy.data.objects.new(name,data);scene.collection.objects.link(ob)
    ob.location=center+Vector(vector)*span
    ob.rotation_euler=(center-ob.location).to_track_quat('-Z','Y').to_euler()
lamp('Solar key','SUN',(.07,-.12,1),(1,.92,.79),3.4,.045)
lamp('Port softbox','AREA',(-.4,-.8,.48),(.71,.82,1),55*span**2,1.2*span)
lamp('Aft rim','AREA',(.55,.6,.45),(.70,.83,1),95*span**2,1.1*span)
bpy.context.view_layer.update()
def project(p):
    a=world_to_camera_view(scene,cob,Vector(p));return [a.x*1920,(1-a.y)*1080]
(WORK/(key+'_projection.json')).write_text(json.dumps(dict(px_m=1920/span,anchors={k:project(p) for k,p in v['anchors'].items()})))
scene.render.filepath=str(WORK/(key+'.png'))
bpy.ops.render.render(write_still=True)
