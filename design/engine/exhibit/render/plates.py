"""One CPU photograph per process. Native coordinates are Z up throughout."""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

BASE = Path(__file__).resolve().parents[1]
EXPORT = BASE/'exports'
WORK = BASE/'.work/runB'
COLLECTOR = BASE.parents[1]/'swarm/satellite/v2/render'
sys.path.insert(0, str(COLLECTOR))
sys.dont_write_bytecode = True
from materials import finish

shot = sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 10
scene.cycles.max_bounces = 4
scene.cycles.use_denoising = True
scene.render.threads_mode = 'FIXED'
scene.render.threads = 8
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.view_settings.view_transform = 'AgX'
scene.world = bpy.data.worlds.new('Cool reflected sky')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.32,.45,.58,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.44
marks = {}

def read(name):
    return json.loads((EXPORT/(name+'.json')).read_text())

def finish_color(name, rgb, metal, rough):
    return finish(dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=[*rgb,1],
                  metallicFactor=metal,roughnessFactor=rough)))

def film(mat, distance):
    nodes=mat.node_tree.nodes
    link=mat.node_tree.links.new
    noise=nodes.new('ShaderNodeTexNoise')
    vec=nodes.new('ShaderNodeVectorMath')
    vec.operation='MULTIPLY'
    vec.inputs[1].default_value=(3,26,5)
    link(nodes.new('ShaderNodeTexCoord').outputs['Generated'],vec.inputs[0])
    link(vec.outputs[0],noise.inputs[0])
    noise.inputs['Scale'].default_value=2.3
    bump=nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.14
    bump.inputs['Distance'].default_value=distance
    link(noise.outputs['Fac'],bump.inputs['Height'])
    link(bump.outputs[0],nodes['Principled BSDF'].inputs['Normal'])
    return mat

def mesh_object(name, vertices, faces, mats, indices=None):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    for mat in mats: mesh.materials.append(mat)
    if indices is not None: mesh.polygons.foreach_set('material_index',indices)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(obj)
    return obj

def cap():
    rings=read('rings')
    radius=rings['radius_m']*rings['model_m_per_physical_m']
    skin=[film(finish_color('Foil field '+str(i),rgb,.84,.19+.015*i),.033)
          for i,rgb in enumerate([(.45,.55,.65),(.62,.71,.76),(.31,.39,.50),(.74,.71,.66)])]
    skin += [finish_color('Wound carbon fibre',(.05,.065,.08),.44,.24),
             finish_color('Titanium sleeve',(.50,.39,.26),.80,.30)]
    verts=[];faces=[];indices=[]
    def point(t,p,r):
        t,p=math.radians(t),math.radians(p)
        return Vector((r*math.sin(t)*math.cos(p),r*math.sin(t)*math.sin(p),r*math.cos(t)))
    def face(points,mi):
        j=len(verts);verts.extend(points);faces.append(tuple(range(j,j+len(points))));indices.append(mi)
    def rod(a,b,w,mi):
        axis=(b-a).normalized()
        normal=(a+b).normalized()
        tangent=axis.cross(normal).normalized()*w
        normal=axis.cross(tangent).normalized()*w
        for u,v in [(tangent,normal),(normal,-tangent),(-tangent,-normal),(-normal,tangent)]:
            face([a+u,b+u,b+v,a+v],mi)
    rng=np.random.default_rng(51)
    for row in rings['rings']:
        ring=row['ring'];pitch=360/row['sectors']
        outer,inner=row['outer_deg'],row['inner_deg']
        h=outer-inner
        for j in range(row['sectors']):
            phi=row['stagger_deg']+j*pitch
            def pt(t,p,r=0):
                return point(inner+t*h,phi+p*pitch,radius+r)
            for k,(left,right) in enumerate([(.032,.486),(.514,.968)]):
                mi=int(rng.choice([0,1,1,2,3]))
                # Discrete aggregate faces preserve the outlines under grazing light.
                face([pt(.05,left),pt(.95,left),pt(.95,right),pt(.05,right)],mi)
            # Local frame direction glyphs on each independent aggregate. No ring-wide member.
            rod(pt(.94,.03,.08),pt(.94,.97,.08),.065,5 if ring%8==1 else 4)
            rod(pt(.04,.50,.08),pt(.96,.50,.08),.047,4)
            if ring%8==1:
                rod(pt(.94,.03,.10),pt(.94,.97,.79),.09,5)
                rod(pt(.94,.03,.79),pt(.94,.97,.10),.09,4)
            if ring==16 and j==14:marks['band']=pt(.5,.5)
    mesh_object('64 optical rings and their local chords',verts,faces,skin,indices)
    # Enlarged photosphere shares the origin with the physical Sun.
    solar_radius=.6957*16
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=solar_radius)
    star=bpy.context.object
    mat=bpy.data.materials.new('Photosphere, limb and granulation')
    mat.use_nodes=True
    n=mat.node_tree.nodes;l=mat.node_tree.links.new
    em=n.new('ShaderNodeEmission')
    l(em.outputs[0],n['Material Output'].inputs['Surface'])
    tc=n.new('ShaderNodeTexCoord')
    tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=8;tex.inputs['Detail'].default_value=6
    tex.inputs['Roughness'].default_value=.75;tex.inputs['Distortion'].default_value=.7
    l(tc.outputs['Generated'],tex.inputs[0])
    limb=n.new('ShaderNodeLayerWeight')
    sub=n.new('ShaderNodeMath');sub.operation='MULTIPLY';l(limb.outputs['Facing'],sub.inputs[0]);sub.inputs[1].default_value=-.40
    add=n.new('ShaderNodeMath');add.operation='ADD';l(tex.outputs['Fac'],add.inputs[0]);l(sub.outputs[0],add.inputs[1])
    col=n.new('ShaderNodeValToRGB')
    ramp=col.color_ramp;ramp.elements.remove(ramp.elements[1])
    for i,(t,c) in enumerate([(0,(.64,.055,.004)),(.25,(1,.26,.012)),(.47,(1,.59,.10)),(.7,(1,.86,.54))]):
        e=ramp.elements[0] if i==0 else ramp.elements.new(t);e.color=(*c,1)
    l(add.outputs[0],col.inputs[0]);l(col.outputs[0],em.inputs[0]);em.inputs[1].default_value=3
    star.data.materials.append(mat)
    marks['sun']=Vector((0,0,0));marks['limb']=Vector((solar_radius,0,0))
    # A low-density emissive atmosphere fades with radius and breaks into streamers.
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=40,radius=solar_radius*1.7)
    shell=bpy.context.object
    atm=bpy.data.materials.new('Optically thin corona');atm.use_nodes=True
    n=atm.node_tree.nodes;l=atm.node_tree.links.new;n.remove(n.get('Principled BSDF'))
    vol=n.new('ShaderNodeVolumePrincipled');vol.inputs['Density'].default_value=0
    vol.inputs['Emission Color'].default_value=(1,.25,.045,1)
    l(vol.outputs[0],n['Material Output'].inputs['Volume'])
    coord=n.new('ShaderNodeTexCoord').outputs['Generated']
    dist=n.new('ShaderNodeVectorMath');dist.operation='DISTANCE';l(coord,dist.inputs[0]);dist.inputs[1].default_value=(.5,.5,.5)
    profile=n.new('ShaderNodeValToRGB')
    for e,t,v in zip(profile.color_ramp.elements,(.285,.5),(.22,0)):
        e.position=t;e.color=(v,v,v,1)
    profile.color_ramp.interpolation='EASE';l(dist.outputs['Value'],profile.inputs[0])
    l(profile.outputs[0],vol.inputs['Emission Strength']);shell.data.materials.append(atm)
    return Vector((0,0,43)),Vector((.32,-1,-.145)),229

def hardware():
    doc=json.loads((WORK/'engine_detail.json').read_text());data=(WORK/'engine_detail.bin').read_bytes()
    mats=[finish(m) for m in doc['materials']]
    for spec,mat in zip(doc['materials'],mats):
        name=spec['name'];bs=mat.node_tree.nodes.get('Principled BSDF')
        if name=='Protected aluminium front':film(mat,.0012)
        if name=='Amber Kapton':bs.inputs['Base Color'].default_value=(.79,.39,.058,1)
        if name=='Rear selective emitter':bs.inputs['Base Color'].default_value=(.05,.055,.063,1)
    def access(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
        typ=np.dtype({5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        n={'VEC3':3,'SCALAR':1}[a['type']]
        return np.ndarray((a['count'],n),typ,data,v['byteOffset'],(v.get('byteStride',n*typ.itemsize),typ.itemsize))
    index={'edge_joint_exploded':1,'carriage':2,'cell':0,'sensor':2,'drive':4}[shot]
    offset={r['id']:Vector(r['offset_m']) for r in read('exploded_edge_joint')['nodes']} if index==1 else {}
    fine=np.load(WORK/'print.npz') if shot in ('edge_joint_exploded','carriage','sensor') else {}

    masters={}
    def walk(idx,parent,root=False):
        item=doc['nodes'][idx]
        local=Matrix.Identity(4) if root or 'matrix' not in item else Matrix(np.array(item['matrix']).reshape(4,4).T)
        key=item.get('extras',{}).get('id','')
        if key in offset:local.translation+=offset[key]
        matrix=parent@local
        if 'mesh' in item:
            mi=item['mesh']
            name=item['extras']['definition']
            if shot=='cell' and name.startswith(('Structural aluminium','Renewable aluminium','Back selective emitter')):return
            native='v '+name in fine and 'pose '+key in fine
            if native:
                matrix=Matrix(fine['pose '+key])
                if key in offset:matrix.translation+=offset[key]
            if mi not in masters:
                p=doc['meshes'][mi]['primitives'][0];a=p['attributes']
                verts=access(a['POSITION']).astype(float)/32767
                faces=access(p['indices']).reshape(-1,3)
                normals=access(a['NORMAL'])
                if native:
                    verts,faces=fine['v '+name],fine['t '+name]
                    normals=np.zeros_like(verts)
                    fn=np.cross(verts[faces[:,1]]-verts[faces[:,0]],verts[faces[:,2]]-verts[faces[:,0]])
                    for corner in range(3):np.add.at(normals,faces[:,corner],fn)
                    normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-20)
                obj=mesh_object(item['name'],verts.tolist(),faces.tolist(),[mats[p['material']]])
                obj.data.normals_split_custom_set_from_vertices(normals.tolist())
                masters[mi]=obj.data
            else:
                obj=bpy.data.objects.new(item['name'],masters[mi]);scene.collection.objects.link(obj)
            obj.matrix_world=matrix
            marks[key]=matrix @ (sum((Vector(c) for c in obj.bound_box),Vector())/8)
        for c in item.get('children',[]):walk(c,matrix)
    walk(doc['scenes'][index]['nodes'][0],Matrix.Identity(4),True)
    if shot=='drive':
        vs=[p for p in marks.values()]
        lo,hi=np.min(vs,axis=0),np.max(vs,axis=0)
        return Vector((lo+hi)/2),Vector((.6,-1,.64)),max(hi-lo)*2.3
    return {
        'edge_joint_exploded':(Vector((0,0,.145)),Vector((.50,-1,.54)),.605),
        'carriage':(Vector((0,0,-.26)),Vector((.83,-1,-.91)),1.66),
        'cell':(Vector((0,0,.04)),Vector((.40,-1,.32)),13.8),
        'sensor':(Vector((.012,0,.021)),Vector((.25,-.8,1.3)),.128)}[shot]

sys.path.insert(0,str(Path(__file__).resolve().parent))
from tile import tile
from finishes import samples
if shot=='finishes':
    center,eye,span=samples(mesh_object,finish_color,film)
elif shot=='tile':
    center,eye,span=tile(WORK,mesh_object,finish_color)
elif shot=='engine_over_sun':
    center,eye,span=cap()
else:
    center,eye,span=hardware()
eye.normalize();orientation=(-eye).to_track_quat('-Z','Y')
bpy.ops.object.camera_add(location=center+eye*span*2)
cam=bpy.context.object;cam.rotation_euler=orientation.to_euler();cam.data.type='ORTHO'
cam.data.ortho_scale=span;cam.data.clip_start=span*.001;cam.data.clip_end=span*5;scene.camera=cam

def lamp(pos,col,power,w,h):
    light=bpy.data.lights.new('Softbox','AREA');light.shape='RECTANGLE';light.color=col
    light.size=span*w;light.size_y=span*h;light.energy=power*span**2
    obj=bpy.data.objects.new('Reflection card',light);scene.collection.objects.link(obj)
    obj.location=center+Vector(pos).normalized()*span
    obj.rotation_euler=(center-obj.location).to_track_quat('-Z','Y').to_euler()
lamp((-.7,-.46,.84),(1,.75,.47),10,.85,.30)
lamp((.72,.37,.66),(.42,.68,1),13,.26,1.25)
lamp((.24,-.65,-.86),(1,.81,.61),8,.46,.70)
lamp((-.55,.85,.22),(.85,.95,1),4,.28,.7)
if shot=='engine_over_sun':
    scene.world.node_tree.nodes['Background'].inputs[1].default_value=.095
    scene.view_settings.look='AgX - Medium High Contrast'
if shot=='cell':lamp((-.4,1,.32),(.85,.93,1),1.5,.65,.09)
scene.render.image_settings.color_mode='RGBA'
scene.render.filepath=str(WORK/(shot+'.png'))
bpy.context.view_layer.update()
def project(p):
    v=world_to_camera_view(scene,cam,p)
    return [round(1920*v.x,2),round(1080*(1-v.y),2)]
(WORK/(shot+'-projection.json')).write_text(json.dumps(dict(span=span,marks={k:project(v) for k,v in marks.items()})))
bpy.ops.render.render(write_still=True)
