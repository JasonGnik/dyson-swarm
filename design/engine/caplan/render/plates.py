"""One CPU photograph per process. Native coordinates are Z up throughout."""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

BASE = Path(__file__).resolve().parents[1]
WORK = BASE/'.work'
COLLECTOR = BASE.parents[1]/'swarm/satellite/v2/render'
sys.path.insert(0, str(COLLECTOR))
sys.dont_write_bytecode = True
from materials import finish

shot = sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 8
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

def finish_color(name, rgb, metal, rough):
    return finish(dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=[*rgb,1],
                  metallicFactor=metal,roughnessFactor=rough)))

def mesh_object(name, vertices, faces, mats, indices=None):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    for mat in mats: mesh.materials.append(mat)
    if indices is not None: mesh.polygons.foreach_set('material_index',indices)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(obj)
    return obj

def photosphere(solar_radius):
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
    if shot=='outflow_engine':
        fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=82;fine.inputs['Detail'].default_value=2.1
        l(tc.outputs['Generated'],fine.inputs[0])
        cell=n.new('ShaderNodeMath');cell.operation='MULTIPLY_ADD'
        l(fine.outputs[0],cell.inputs[0]);cell.inputs[1].default_value=.42;cell.inputs[2].default_value=-.24
        total=n.new('ShaderNodeMath');total.operation='ADD';l(add.outputs[0],total.inputs[0]);l(cell.outputs[0],total.inputs[1]);l(total.outputs[0],col.inputs[0])
        for e,c in zip(ramp.elements,[(.40,.019,.002),(1,.13,.005),(1,.44,.035),(1,.78,.32)]):e.color=(*c,1)
        em.inputs[1].default_value=2.3
    star.data.materials.append(mat)

def hardware():
    doc=json.loads((WORK/'active_control.json').read_text());data=(WORK/'active_control.bin').read_bytes()
    mats=[finish(m) for m in doc['materials']]
    def access(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
        typ=np.dtype({5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        n={'VEC3':3,'SCALAR':1}[a['type']]
        return np.ndarray((a['count'],n),typ,data,v['byteOffset'],(v.get('byteStride',n*typ.itemsize),typ.itemsize))
    index={'station_or_receiver':0,'planet_control':1,'comet_shepherd':2}[shot]
    masters={}
    def walk(idx,parent,root=False):
        item=doc['nodes'][idx]
        local=Matrix.Identity(4) if root or 'matrix' not in item else Matrix(np.array(item['matrix']).reshape(4,4).T)
        matrix=parent@local
        if 'mesh' in item:
            mi=item['mesh']
            if mi not in masters:
                p=doc['meshes'][mi]['primitives'][0];a=p['attributes']
                verts=access(a['POSITION']).astype(float)/32767
                faces=access(p['indices']).reshape(-1,3)
                normals=access(a['NORMAL'])
                obj=mesh_object(item['name'],verts.tolist(),faces.tolist(),[mats[p['material']]])
                obj.data.normals_split_custom_set_from_vertices(normals.tolist())
                masters[mi]=obj.data
            else:
                obj=bpy.data.objects.new(item['name'],masters[mi]);scene.collection.objects.link(obj)
            obj.matrix_world=matrix
        for c in item.get('children',[]):walk(c,matrix)
    walk(doc['scenes'][index]['nodes'][0],Matrix.Identity(4),True)
    bounds=[o.matrix_world@Vector(c) for o in scene.objects if o.type=='MESH' for c in o.bound_box]
    lo,hi=np.min(bounds,axis=0),np.max(bounds,axis=0)
    center=Vector((lo+hi)/2)
    eye=Vector((.36,-1,[.74,-.64,.27][index])).normalized()
    span=max(hi-lo)*1.5
    if index:
        # Distant host shown at an independent scale behind the CAD.
        screen_right=eye.cross(Vector((0,0,1))).normalized()*-1
        loc=center-eye*span*2.3+screen_right*span*(.64 if index==1 else .51)+Vector((0,0,-span*.18))
        host(loc,span*(.43 if index==1 else .39),index)
    return center,eye,span

def host(loc,radius,index):
    if index==1:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=112,ring_count=80,radius=radius,location=loc)
    else:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=radius,location=loc)
    o=bpy.context.object
    if index==2:
        from mathutils import noise
        for v in o.data.vertices:
            v.co*=1+.21*noise.fractal(v.co/radius*2,1.1,2,4)
        o.scale=(.81,1,1.15)
    for f in o.data.polygons:f.use_smooth=True
    m=finish_color('Cloud bands' if index==1 else 'Comet regolith',(.3,.2,.13),0,.94)
    n=m.node_tree.nodes;link=m.node_tree.links.new
    tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=5
    vec=n.new('ShaderNodeVectorMath');vec.operation='MULTIPLY'
    vec.inputs[1].default_value=(.8,.8,9) if index==1 else (2,2,2)
    link(n.new('ShaderNodeTexCoord').outputs['Generated'],vec.inputs[0]);link(vec.outputs[0],tex.inputs[0])
    ramp=n.new('ShaderNodeValToRGB')
    for e,c in zip(ramp.color_ramp.elements,[(.11,.037,.021),(.95,.76,.56)] if index==1 else [(.018,.024,.03),(.48,.46,.40)]):e.color=(*c,1)
    ramp.color_ramp.elements[0].position=.29;ramp.color_ramp.elements[1].position=.73
    link(tex.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],n['Principled BSDF'].inputs['Base Color'])
    o.data.materials.append(m)

def emission(name,color,strength):
    m=bpy.data.materials.new(name);m.use_nodes=True
    em=m.node_tree.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(*color,1);em.inputs[1].default_value=strength
    m.node_tree.links.new(em.outputs[0],m.node_tree.nodes['Material Output'].inputs[0]);return m

def strands(name,paths,width,m):
    curve=bpy.data.curves.new(name,'CURVE');curve.dimensions='3D';curve.bevel_depth=width;curve.bevel_resolution=1
    for path in paths:
        s=curve.splines.new('POLY');s.points.add(len(path)-1)
        for pt,(xyz,r) in zip(s.points,path):pt.co=(*xyz,1);pt.radius=r
    obj=bpy.data.objects.new(name,curve);scene.collection.objects.link(obj);curve.materials.append(m)

def outflow():
    photosphere(1.72)
    rng=np.random.default_rng(476)
    rays=[];jets=[[],[],[]];vertices=[];faces=[]
    for j in range(90):
        a=rng.uniform(0,2*math.pi);r=rng.uniform(2.4,4.6)
        x,y,z=r*math.cos(a),r*math.sin(a),rng.uniform(.25,1.65)
        w=.055;start=len(vertices)
        vertices.extend([(x-w,y-.02,z-w*.4),(x+w,y-.02,z-w*.4),(x+w,y+.02,z+w*.4),(x-w,y+.02,z+w*.4)])
        faces.append(tuple(range(start,start+4)))
        if j%3==0:rays.append([((x,y,z),.62),((rng.normal(0,.04),rng.normal(0,.04),1.73),1)])
    mesh_object('Representative optical swarm',vertices,faces,[emission('Optical faces',(.24,.71,.9),2)])
    strands('Lift beams',rays,.0038,emission('Near infrared shown in cyan',(.09,.64,.95),2.8))
    for j in range(370):
        a=rng.uniform(0,2*math.pi);pitch=rng.uniform(-2,2);h=rng.uniform(.25,2.9);r=rng.uniform(.01,.118);path=[]
        for t in np.linspace(0,1,20):
            v=r*(1+h*t*1.6);angle=a+pitch*t
            path.append(((v*math.cos(angle)+.012*math.sin(12*t+a),v*math.sin(angle),1.70+h*t),.1+(1-t)**.8))
        jets[j%3].append(path)
    for i,(color,thick) in enumerate([((1,.46,.14),.007),((.22,.66,1),.008),((.77,.88,1),.012)]):
        strands('Polar plasma filaments',jets[i],thick,emission('Plasma colour',color,3))
    return Vector((0,0,1.30)),Vector((.15,-1,.06)),11.5

def ladder():
    # Both vignettes share an orthographic camera and separate schematic scales.
    outflow()
    for o in list(scene.objects):o.location.x+=5
    photosphere(1.15)
    bpy.context.object.location.x=-5
    vertices=[];faces=[]
    for ring in range(12):
        ang=math.radians(2+ring*2.7)
        for idx in range(75):
            corners=[]
            for dtheta,dphi in [(-1.1,-2.1),(-1.1,2.1),(1.1,2.1),(1.1,-2.1)]:
                th=ang+math.radians(dtheta);ph=math.radians(idx*4.8+dphi)
                corners.append((-5+4.1*math.sin(th)*math.cos(ph),4.1*math.sin(th)*math.sin(ph),4.1*math.cos(th)-1))
            j=len(vertices);vertices.extend(corners);faces.append(tuple(range(j,j+4)))
    mesh_object('Travel mirror sectors',vertices,faces,[finish_color('Aluminium mirror',(.69,.78,.9),.76,.25)])
    return Vector((0,0,1.15)),Vector((0,-1,.13)),20.
if shot=='ladder':center,eye,span=ladder()
elif shot=='outflow_engine':center,eye,span=outflow()
else:center,eye,span=hardware()
eye.normalize();orientation=(-eye).to_track_quat('-Z','Y')
bpy.ops.object.camera_add(location=center+eye*span*2)
cam=bpy.context.object;cam.rotation_euler=orientation.to_euler();cam.data.type='ORTHO'
if shot=='outflow_engine':cam.rotation_euler.rotate_axis('Z',math.radians(19))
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
scene.render.filepath=str(WORK/(shot+'.png'))
bpy.ops.render.render(write_still=True)
