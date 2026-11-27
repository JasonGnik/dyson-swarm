"""Headless Cycles plates. CLI is documented in README. All display context is illustrative."""
import json
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

HERE=Path(__file__).resolve().parent
WORK,KEY=sys.argv[sys.argv.index('--')+1:]
WORK=Path(WORK)
EXPORT=HERE/'exports'
T=json.loads((HERE.parent/'out/transmitter_spec.json').read_text())
N=json.loads((HERE.parent/'out/beaming.json').read_text())
R=1920,1080
scene=bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.world=bpy.data.worlds.new('Cool sky and reflected light')
scene.world.use_nodes=True
nt=scene.world.node_tree
bg=nt.nodes.get('Background')
bg.inputs['Color'].default_value=(.43,.55,.69,1)
bg.inputs['Strength'].default_value=.32
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=64
scene.cycles.adaptive_min_samples=4
scene.cycles.adaptive_threshold=.065
scene.cycles.use_adaptive_sampling=True
scene.cycles.use_denoising=True
scene.cycles.denoiser='OPENIMAGEDENOISE'
scene.cycles.max_bounces=4
scene.cycles.time_limit=240
scene.render.threads_mode='FIXED'
scene.render.threads=4
scene.render.resolution_x,scene.render.resolution_y=R
scene.render.resolution_percentage=100
scene.render.film_transparent=True
scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=-.60

def asset(key, offset=(0,0,0), keep=lambda n: True):
    file=EXPORT/(key+'.glb')
    if not file.exists(): file=WORK/(key+'.glb')
    bpy.ops.import_scene.gltf(filepath=str(file),loglevel=3)
    imported=list(bpy.context.selected_objects)
    valid=[]
    for o in imported:
        if o.type!='MESH': continue
        if not keep(o.name):
            bpy.data.objects.remove(o,do_unlink=True)
            continue
        # Detach from the imported hierarchy before relocating.
        mat=o.matrix_world.copy()
        o.parent=None
        o.matrix_world=mat
        o.location+=Vector(offset)
        valid.append(o)
    return valid

def mat(name,color,metal=.35):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=.34
    return m

def bar(name,point,size,material):
    bpy.ops.mesh.primitive_cube_add(size=1,location=point)
    o=bpy.context.object
    o.name=name
    o.dimensions=size
    o.data.materials.append(material)
    return o

def link_instances(originals,delta):
    for src in originals:
        copy=src.copy()
        copy.data=src.data
        scene.collection.objects.link(copy)
        copy.location+=Vector(delta)

def bounds(objects):
    return [o.matrix_world@Vector(p) for o in objects for p in o.bound_box]

def occurrence(name,prefix):
    # Occurrence 10 and occurrence 100 share a textual prefix.
    return name.startswith(prefix+'|' if '~' in prefix and '|' not in prefix else prefix)
def mesh_centroid(objects, prefix, style=None):
    found=[o for o in objects if occurrence(o.name,prefix) and (not style or '|'+style in o.name)]
    if not found: raise ValueError(prefix)
    pts=bounds(found)
    return tuple((min(v[i] for v in pts)+max(v[i] for v in pts))/2 for i in range(3))

def ghost_frame(x,y,z,l,w):
    c=mat('Host graphite',(.055,.13,.16))
    for sign in (-1,1):
        bar('Host perimeter rail',(x,y+sign*w/2,z),(l,.026,.031),c)
        bar('Host perimeter rail',(x+sign*l/2,y,z),(.026,w,.031),c)

anchors={}
def mark(title,point):
    anchors[title]=list(point)

def by_name(obs,key,part):
    bpy.context.view_layer.update()
    mark(key,mesh_centroid(obs,part))
def move(objects,prefix,delta):
    for o in objects:
        if occurrence(o.name,prefix):o.location+=Vector(delta)

if KEY=='feeder_span':
    obs=asset('feeder')
    length=T['reference_feeder']['length_m']
    faint=mat('Host plane',(.13,.33,.34))
    for x in (0,length):
        for y in (-1.5,1.5):
            bar('Host attachment plane',(x,y,.7),(.07,.07,2),faint)
        for z in (-.3,1.7):bar('Host attachment plane',(x,0,z),(.07,3,.07),faint)
    direction=(.08,-1.65,.52)
    by_name(obs,'source','protected bus disconnect~01')
    by_name(obs,'load','protected bus disconnect~02')
elif KEY=='feeder_hero':
    obs=asset('feeder_end')
    direction=(1.10,-1.68,.89)
    by_name(obs,'chord','space truss chord~05')
    mark('poles',(2.52,-.10,.115))
    mark('shoe',(4.18,-.42,-.01))
    by_name(obs,'tray','isolated converter cassette~03')
elif KEY=='feeder_start':
    obs=asset('feeder_start');direction=(-.92,-1.2,.82)
    by_name(obs,'breaker','protected bus disconnect~01')
elif KEY=='feeder_exploded':
    obs=asset('feeder_bay')
    direction=(1.15,-1.6,.8)
    by_name(obs,'chord','space truss chord~02')
    by_name(obs,'web','space truss diagonal~01')
    by_name(obs,'tie','triangular transverse tie~06')
    by_name(obs,'pin','node sleeve and captive pins~04')
    mark('poles',(.28,-.10,.115))
elif KEY=='feeder_cutaway':
    obs=asset('feeder_tray')
    direction=(1.15,-1.5,1.18)
    mark('cassette',(.16,-.53,.19))
    mark('pad',(.39,-.58,-.022))
    mark('plate',(.52,-.45,-.035))
    mark('coolant',(.56,-.66,-.081))
elif KEY=='cable_detail':
    obs=asset('cable_detail')
    direction=(-1.23,-1.55,.85)
    mark('wire',(0,0,0));mark('jacket',(.046,0,.0085))
elif KEY in ('transmitter_hero','transmitter_exploded','tile_cutaway'):
    detail=KEY=='tile_cutaway'
    obs=asset('regional_source',keep=lambda n: not detail or not n.startswith(('fixed passive','radiator')))
    if KEY=='transmitter_exploded':
        for prefix,shift in [('fixed passive',(0,0,.7)),('stationary',(0,0,.20)),('feed and',(0,0,.20)),('converter',(0,-.26,.24)),('fixed bracket',(0,0,-.24))]:
            move(obs,prefix,shift)
    if detail:move(obs,'stationary',(0,0,.32))
    direction=(-.72,-1.65,.44) if KEY=='transmitter_hero' else (.60,-1.48,.86) if not detail else (.87,-1.25,.90)
    if not detail:
        mark('face',(-.25,-.25,.12+(.7 if KEY=='transmitter_exploded' else 0)))
        mark('radiator',(-1.74,1.55,-.406))
        mark('bracket',(.75,-.39,-.60-(.24 if KEY=='transmitter_exploded' else 0)))
    else:
        by_name(obs,'plate','heat pipes and cold plate~01|aluminum')
        by_name(obs,'converter','converter and protected disconnect~01')
        mark('pipe',(.52,.72,-.468))
    by_name(obs,'source','stationary RF source enclosure~01')
elif KEY=='receiver_hero':
    obs=asset('rf_bay')
    for i,offset in zip((9,10,19,20),(.43,1.15,.28,.61)):
        move(obs,f'removable RF tile~{i:02d}',(.17*offset,-.23*offset,offset))
    direction=(.7,-1.31,.96)
    by_name(obs,'tile','removable RF tile~10')
    by_name(obs,'edge','longitudinal rib~01')
    mark('ties',(4.85,-4.85,-.34))
    mark('trunk',(4.92,-4.65,-.33))
elif KEY=='bay_rear':
    obs=asset('bay_backbone');direction=(.6,-1,-.86)
    by_name(obs,'branch','row string pair with jacket~01|ceramic')
    by_name(obs,'meter','isolation and metering~01')
elif KEY=='relay_or_coronal_emitter':
    obs=asset('optical_payload');direction=(.66,-1.50,.95)
    by_name(obs,'cabinet','commercial 10 kW cabinet~01')
    mark('passive',(0,1,.395))
    by_name(obs,'skid','coolant skid~01')
    by_name(obs,'radiator','radiator modules~03')
elif KEY=='coupon_detail':
    obs=asset('rf_space',keep=lambda n:n.startswith(('temperature coupon','isolated DC board','bypass and disconnect','edge frame','DC loom and plug','rear radiator skin')))
    direction=(.33,-.65,-1.45)
    by_name(obs,'T1','temperature coupon~01')
    by_name(obs,'T2','temperature coupon~02')
elif KEY=='end_rads':
    obs=asset('endpoint_radiators');direction=(.45,-1,1.2)
elif KEY in ('receiver_cutaway','rf_section'):
    asset('optical_space_section' if KEY=='receiver_cutaway' else 'rf_space_section')
    direction=(.86,-1.35,.84)
    mark('face',(-.12,-.18,.26))
    mark('bond',(.14,-.19,.10))
    mark('skin',(.32,-.37,-.035))
    mark('electronics',(.31,-.34,-.194))
    mark('louver',(-.12,-.45,-.26))
elif KEY in ('card_optical','card_rf'):
    optical=KEY=='card_optical'
    obs=asset('optical_submodule' if optical else 'rf_receive_card')
    for ob in obs:
        ob.matrix_world=Matrix.Diagonal(Vector((1,1,20,1))) @ ob.matrix_world
        if optical:
            shift=.11 if ob.name.startswith('cover') else .067 if ob.name.startswith('InGaAs film') else .048 if ob.name.startswith('GaAs carrier patch') else 0
        else:
            shift=.09 if ob.name.startswith('receiving package') else .044 if ob.name.startswith('patterned copper~02') else -.045 if ob.name.startswith('patterned copper~01') else 0
        ob.location.z+=shift
        if ob.name.startswith('cover'):
            material=ob.data.materials[0]
            bsdf=material.node_tree.nodes.get('Principled BSDF')
            bsdf.inputs['Transmission Weight'].default_value=.76
            bsdf.inputs['Alpha'].default_value=.47
    direction=(.54,-1.40,.67)
elif KEY=='rf_mounts':
    direction=(.28,-1.8,.88)
    side=Vector((-direction[1],direction[0],0)).normalized()
    for idx,kind in enumerate(('space','mercury','moon','earth')):
        offset=side*((idx-1.5)*1.43)
        obs=asset('rf_'+kind,tuple(offset))
        lookup={'space':'deployable hinge and strut~02','mercury':'pedestal~02','moon':'anchored leg~02','earth':'ballast foot~02'}
        bpy.context.view_layer.update()
        mark(kind,mesh_centroid(obs,lookup[kind]))
else:
    raise ValueError(KEY)

# Surface response from v3 light rig: sun, cool fill, rim and world reflections.
# AO is baked by Cycles ray integration and supplemented on wide structural surfaces.
for m in bpy.data.materials:
    if not m.use_nodes:continue
    nt=m.node_tree
    p=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if p is None: continue
    if m.name.split('.')[0] in ('gold','carbon','titanium','aluminum','mirror','black'):
        seed=p.inputs['Base Color'].default_value[:]
        ao=nt.nodes.new('ShaderNodeAmbientOcclusion')
        ao.inputs['Color'].default_value=seed
        ao.inputs['Distance'].default_value=.055
        ao.samples=4
        nt.links.new(ao.outputs['Color'],p.inputs['Base Color'])
    if m.name.split('.')[0] in ('gold','carbon','mirror'):
        noise=nt.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=120 if 'gold' in m.name else 50
        bump=nt.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.16 if 'gold' in m.name else .08
        bump.inputs['Distance'].default_value=.0012 if 'gold' in m.name else .00007
        nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'],p.inputs['Normal'])

bpy.context.view_layer.update()
points=bounds([o for o in scene.objects if o.type=='MESH'])
d=Vector(direction).normalized()
q=(-d).to_track_quat('-Z','Y')
axes=(q@Vector((1,0,0)),q@Vector((0,1,0)),d)
limits=[(min(p.dot(a) for p in points),max(p.dot(a) for p in points)) for a in axes]
center=sum((a*(lo+hi)/2 for a,(lo,hi) in zip(axes,limits)),Vector((0,0,0)))
span=max(limits[0][1]-limits[0][0],(limits[1][1]-limits[1][0])*R[0]/R[1])/.94
cam=bpy.data.cameras.new('Orthographic inspection')
camera=bpy.data.objects.new('Inspection camera',cam)
scene.collection.objects.link(camera)
scene.camera=camera
camera.location=center+d*span*2
camera.rotation_euler=q.to_euler()
cam.type='ORTHO'
cam.ortho_scale=span
cam.clip_start=.0005
cam.clip_end=span*6

def lamp(name,kind,offset,energy,color,size):
    data=bpy.data.lights.new(name,kind)
    data.color=color
    data.energy=energy
    if kind=='SUN': data.angle=.12
    else:
        data.shape='RECTANGLE'
        data.size=size*span
        data.size_y=.52*size*span
    ob=bpy.data.objects.new(name,data)
    scene.collection.objects.link(ob)
    ob.location=center+Vector(offset)*span
    ob.rotation_euler=(center-ob.location).to_track_quat('-Z','Y').to_euler()
lamp('Sun key','SUN',(-.9,-.65,1.45),2.5,(1,.87,.69),1)
lamp('Cool fill','AREA',(.30,-1.2,.55),9*span**2,(.68,.83,1),1.4)
lamp('Rim strip','AREA',(-.74,1.43,.43),14*span**2,(.78,.90,1),1.3)
lamp('Service bay fill','AREA',((.65,-.30,-.62) if KEY=='transmitter_hero' else (-.35,-.54,-.26)),(22 if KEY=='transmitter_hero' else 4)*span**2,(.80,.89,1),.6)
bpy.context.view_layer.update()
coords={}
for label,point in anchors.items():
    p=world_to_camera_view(scene,camera,Vector(point))
    coords[label]=[p.x*R[0],(1-p.y)*R[1]]
scene.render.filepath=str(WORK/(KEY+'.png'))
(WORK/(KEY+'.json')).write_text(json.dumps(dict(anchors=coords,px_per_m=R[0]/span)))
bpy.ops.render.render(write_still=True)
