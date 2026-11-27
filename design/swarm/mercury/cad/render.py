"""Blender 4.2 Cycles plate renderer, adapted from cad/v3/swarm_blender.py."""
import argparse
import json
from math import cos, radians, sin, tan
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

def geom(name,vs,fs):
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
    obj=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(obj);return obj

def mat(name,rgb,roughness):
    m=bpy.data.materials.new(name);m.use_nodes=True
    shader=m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*rgb,1);shader.inputs['Roughness'].default_value=roughness
    return m

def terrain(scene,spec):
    base=spec['terrain']=='base'
    # Densely sampled 1 km bench, surrounded by a sparser spherical horizon.
    rng=np.random.default_rng(714)
    outer=np.geomspace(521,18500,87)
    near=np.linspace(-500,500,301 if base else 211)
    coords=np.r_[-outer[::-1],near,outer]
    x,y=np.meshgrid(coords,coords)
    radii=x*x+y*y
    r=spec['radius']
    sphere=-radii/(r+np.sqrt(r*r-radii))
    z=sphere-.025
    if base:
        z-=tan(radians(3))*np.clip(np.maximum(0,y-104)+np.minimum(0,y-60),-490,490)
    # Taper civil pads into the distal ridge. Keep the local process strip level.
    dist=np.hypot(x,y)
    t=np.clip((dist-(290 if base else 30))/(520 if base else 115),0,1)
    z+=t*(1.8*np.sin(x/22+y/37)+3.2*np.sin(y/56-x/61)+2*np.sin(x/35+y/23))
    z+=np.clip((dist-400)/2500,0,1)*(86*np.sin(x/920+.6)*np.cos(y/620)+48*np.cos(y/1200+x/420)+21*np.sin(x/216-y/270)+6*np.cos(y/88+x/96))
    # Illustrative pits with bench lips and distant impact craters.
    for _ in range(90):
        cx,cy=rng.uniform(-3100,3100,2);a=rng.uniform(28,280)
        q=((x-cx)**2+(y-cy)**2)/a**2
        z+=t*a*(.084*np.exp(-((q-1)/.28)**2)-.16*np.maximum(1-q,0)**2)
    if base:
        for cx,cy in spec['mine_xy']:
            q=np.maximum(abs(x-cx)/15,abs(y-cy)/8)
            z-=4*np.clip((1-q)/.43,0,1)
    n=len(coords)
    inds=np.arange((n-1)*n).reshape(n-1,n)[:,:-1].ravel()
    faces=np.column_stack((inds,inds+1,inds+n+1,inds+n))
    o=geom('Mercury spherical terrain',np.column_stack((x.ravel(),y.ravel(),z.ravel())).tolist(),faces.tolist())
    for poly in o.data.polygons:poly.use_smooth=True
    m=mat('Textured regolith',(.16,.14,.12),.91);o.data.materials.append(m)
    nt=m.node_tree;shader=nt.nodes.get('Principled BSDF')
    tc=nt.nodes.new('ShaderNodeTexCoord')
    noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=.47;noise.inputs['Detail'].default_value=5.5
    nt.links.new(tc.outputs['Object'],noise.inputs['Vector'])
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.17;ramp.color_ramp.elements[0].color=(.065,.058,.055,1)
    ramp.color_ramp.elements[1].position=.84;ramp.color_ramp.elements[1].color=(.32,.29,.26,1)
    nt.links.new(noise.outputs['Fac'],ramp.inputs['Fac']);nt.links.new(ramp.outputs['Color'],shader.inputs['Base Color'])
    micro=nt.nodes.new('ShaderNodeTexNoise');micro.inputs['Scale'].default_value=9;micro.inputs['Detail'].default_value=3
    nt.links.new(tc.outputs['Object'],micro.inputs['Vector'])
    bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.09
    nt.links.new(micro.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],shader.inputs['Normal'])
    # Local ejecta outside the managed work strip, merged in one mesh.
    vv=[];ff=[]
    for _ in range(2300):
        xx=rng.uniform(-320,175) if base else rng.uniform(-65,70)
        yy=rng.uniform(45,195) if base else rng.uniform(-42,42)
        if base and (65<yy<104 or (-72<xx<117 and 120<yy<185)):continue
        if not base and (-30<xx<38 and -18<yy<18): continue
        zz=float(z[np.argmin(abs(coords-yy)),np.argmin(abs(coords-xx))])
        radius=min(1.1,rng.lognormal(-2.05,.81))
        s=len(vv); theta=rng.uniform(0,6.28); stretch=rng.uniform(.6,1.2)
        for ring,height,rad in [(0,-.10,.88),(1,.36,1),(2,.75,.52)]:
            for k in range(6):
                ang=k*np.pi/3+theta+ring*.3
                fac=rad*rng.uniform(.76,1.13)*radius
                vv.append((xx+fac*cos(ang),yy+fac*stretch*sin(ang),zz+height*radius*rng.uniform(.7,1.2)))
        for j in range(2):
            for k in range(6):ff.append((s+j*6+k,s+j*6+(k+1)%6,s+(j+1)*6+(k+1)%6,s+(j+1)*6+k))
        ff.append(tuple(s+12+k for k in range(6)))
    ob=geom('Scattered ejecta',vv,ff);ob.data.materials.append(m)

def regional_terrain(scene,spec):
    """Regional curvature in metres. Relief is synthetic outside the graded district."""
    axis=np.linspace(-95000,95000,360)
    x,y=np.meshgrid(axis,axis)
    rsq=x*x+y*y;r=spec['radius']
    base=-rsq/(r+np.sqrt(r*r-rsq))-26
    rim=np.clip(np.maximum((abs(x)-20100)/4900,(abs(y)-12600)/4300),0,1)
    z=base+rim*(240*np.sin(x/5200)*np.cos(y/4100)+100*np.sin(x/2100+y/1750))
    rng=np.random.default_rng(23)
    for _ in range(70):
        a,b=rng.uniform(-72000,72000,2);diam=rng.uniform(1200,6200)
        q=((x-a)**2+(y-b)**2)/diam**2
        z+=rim*diam*(.11*np.exp(-((q-1)/.19)**2)-.12*np.maximum(1-q,0)**2)
    n=len(axis);idx=np.arange((n-1)*n).reshape(n-1,n)[:,:-1].ravel()
    ob=geom('Curved polar district terrain',np.column_stack((x.ravel(),y.ravel(),z.ravel())).tolist(),
            np.column_stack((idx,idx+1,idx+n+1,idx+n)).tolist())
    for poly in ob.data.polygons:poly.use_smooth=True
    m=mat('Grey silicate upland',(.22,.205,.18),.95);ob.data.materials.append(m)
    nt=m.node_tree;noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=140
    noise.inputs['Detail'].default_value=5
    ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.085,.077,.067,1)
    ramp.color_ramp.elements[1].color=(.34,.31,.27,1)
    nt.links.new(noise.outputs['Fac'],ramp.inputs['Fac']);nt.links.new(ramp.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])

def lamp(name,kind,at,target,color,energy,size):
    data=bpy.data.lights.new(name,kind);data.energy=energy;data.color=color
    if kind=='SUN':data.angle=size
    else:data.shape='DISK';data.size=size
    obj=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(obj);obj.location=at
    obj.rotation_euler=(Vector(target)-Vector(at)).to_track_quat('-Z','Y').to_euler()

def run(work,k,preview):
    sp=json.loads((work/f'{k}.json').read_text())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=str(work/f'{k}.glb'))
    for ob in list(scene.objects):
        if ob.type=='MESH':
            # glTF vertex normals for cylinders, sharp tool/plate boundaries.
            ob.data.set_sharp_from_angle(angle=radians(38))
    for name in ('Hot face','Optical window','Stone','Basalt glass cloth','Kapton blanket'):
        m=bpy.data.materials.get(name)
        if not m:continue
        nt=m.node_tree; s=nt.nodes.get('Principled BSDF')
        if name=='Hot face':
            s.inputs['Emission Color'].default_value=(1,.18,.025,1);s.inputs['Emission Strength'].default_value=1.35
        elif name in ('Stone','Basalt glass cloth','Kapton blanket'):
            tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=68;tex.inputs['Detail'].default_value=3
            bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.17;bump.inputs['Distance'].default_value=.014
            nt.links.new(tex.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],s.inputs['Normal'])
            if name=='Stone':
                ramp=nt.nodes.new('ShaderNodeValToRGB')
                ramp.color_ramp.elements[0].position=.22;ramp.color_ramp.elements[0].color=(.055,.045,.042,1)
                ramp.color_ramp.elements[1].position=.79;ramp.color_ramp.elements[1].color=(.32,.27,.23,1)
                nt.links.new(tex.outputs['Fac'],ramp.inputs['Fac']);nt.links.new(ramp.outputs['Color'],s.inputs['Base Color'])
    eye=Vector(sp['eye']);center=Vector(sp['target'])
    if sp['terrain']=='regional':regional_terrain(scene,sp)
    elif sp['terrain']:terrain(scene,sp)
    else:
        bpy.ops.mesh.primitive_plane_add(size=max(500,3*(sp['span'] or 0)),location=(0,0,-.54 if k.startswith('replication') else -.025))
        bpy.context.object.data.materials.append(mat('Studio graphite',(.021,.034,.038),.65))
    data=bpy.data.cameras.new('Plate camera');cam=bpy.data.objects.new('Plate camera',data)
    scene.collection.objects.link(cam);scene.camera=cam;cam.location=eye
    cam.rotation_euler=(center-eye).to_track_quat('-Z','Y').to_euler()
    if sp['span']:data.type='ORTHO';data.ortho_scale=sp['span']
    else:data.lens=27 if k=='base_hero' else 29
    if sp['terrain']=='regional':cam.location += (eye-center).normalized()*sp['span']
    data.clip_end=400000 if sp['terrain']=='regional' else 40000;data.clip_start=10 if sp['terrain']=='regional' else .07
    right=cam.rotation_euler.to_quaternion()@Vector((1,0,0))
    forward=(center-eye);forward.z=0;forward.normalize()
    sunvec=(forward+right*.26);sunvec.z=.09 if k=='base_hero' else .12;sunvec.normalize()
    world=bpy.data.worlds.new('Airless sky');scene.world=world;world.use_nodes=True
    bg=world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.46,.57,.74,1);bg.inputs['Strength'].default_value=.19 if sp['terrain'] else .29
    span=sp['span'] or ((eye-center).length*.85)
    keydir=(Vector((-.65,-.82,.40)).normalized() if sp['terrain']=='regional' else sunvec) if sp['terrain'] else Vector((-.9,-1.2,2.3)).normalized()
    lamp('Solar key','SUN',center+keydir*100,center,(1,.85,.69),3.8 if sp['terrain'] else 3.25,.025 if sp['terrain'] else .12)
    lamp('Camera side fill','AREA',center+Vector((.1,-.75,.85))*span,center,(.74,.85,1),(13 if sp['terrain'] else 7.0)*span**2,span*.9)
    lamp('Edge reflection','AREA',center+Vector((.1,1.1,1.3))*span,center,(.75,.91,1),(7 if sp['terrain'] else 12)*span**2,span*1.2)
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=4 if preview else 64
    scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.055
    scene.cycles.time_limit=245 if not preview else 0
    scene.cycles.use_denoising=True;scene.cycles.denoiser='OPENIMAGEDENOISE';scene.cycles.max_bounces=4
    scene.render.threads_mode='FIXED';scene.render.threads=4
    scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
    scene.render.resolution_x=1920;scene.render.resolution_y=1080;scene.render.resolution_percentage=33 if preview else 100
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
    bpy.context.view_layer.update()
    def proj(v):
        a=world_to_camera_view(scene,cam,Vector(v));return [a.x,1-a.y]
    points=[proj(a['xyz']) for a in sp['anchors']]
    s=proj(eye+sunvec*14000)
    origin=proj(center);end=proj(center+right*sp['bar'])
    (work/f'{k}_camera.json').write_text(json.dumps(dict(points=points,sun=s,scale_frac=end[0]-origin[0],fov=data.angle)))
    scene.render.filepath=str(work/f'{k}{"_preview" if preview else "_clean"}.png');bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    arg=argparse.ArgumentParser();arg.add_argument('work',type=Path);arg.add_argument('key',nargs='+');arg.add_argument('--preview',action='store_true')
    a=arg.parse_args(sys.argv[sys.argv.index('--')+1:]); 
    for k in a.key:run(a.work,k,a.preview)
