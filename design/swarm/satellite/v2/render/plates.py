"""Render one authored scene at a time. See ../README.md for invocation."""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
WORK = BASE / '.work/runB'
sys.path.insert(0,str(HERE))
from materials import finish, thermal

SHOT = sys.argv[sys.argv.index('--') + 1]
scenes = {'overview':0, 'exploded_hinge':3, 'compute_cutaway':2, 'heat_path':2, 'detail_pv':1}
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
doc = json.loads((WORK/'masters.json').read_text())
data = (WORK/'masters.bin').read_bytes()
offsets = {}
if SHOT in ('exploded_hinge', 'compute_cutaway'):
    title = doc['scenes'][scenes[SHOT]]['name']
    for pose in json.loads((BASE/'out/exploded_transforms.json').read_text())['poses']:
        if pose['scene'] == title:
            offsets.update({x['id']:Vector(x['delta_parent_m']) for x in pose['offsets']})

# Preserve original UV repeats of both run-A atlases and share every mesh master.
textures = []
for i, spec in enumerate(doc['images']):
    view = doc['bufferViews'][spec['bufferView']]
    start = view['byteOffset']
    path = WORK/f'atlas-{i}.png'
    path.write_bytes(data[start:start+view['byteLength']])
    textures.append(bpy.data.images.load(str(path)))
materials = []
for m in doc['materials']:
    selector = m['pbrMetallicRoughness'].get('baseColorTexture')
    materials.append(finish(m, textures[selector['index']] if selector else None))


def access(index):
    a = doc['accessors'][index]
    v = doc['bufferViews'][a['bufferView']]
    n = {'SCALAR':1, 'VEC2':2, 'VEC3':3}[a['type']]
    dtype = np.dtype({5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
    return np.ndarray((a['count'],n), dtype, data, v['byteOffset'],
                      (v.get('byteStride',n*dtype.itemsize),dtype.itemsize))


masters = {}
def mesh(index):
    if index in masters: return masters[index]
    m = doc['meshes'][index]
    p = m['primitives'][0]
    a = p['attributes']
    vertices = access(a['POSITION']).astype('f4') / 32767
    faces = access(p['indices']).reshape(-1,3)
    normals = access(a['NORMAL'])
    geom = bpy.data.meshes.new(m['name'])
    geom.from_pydata(vertices.tolist(), [], faces.tolist(), shade_flat=False)
    geom.materials.append(materials[p['material']])
    geom.normals_split_custom_set_from_vertices(normals.tolist())
    if 'TEXCOORD_0' in a:
        uv = access(a['TEXCOORD_0'])
        layer = geom.uv_layers.new()
        layer.data.foreach_set('uv', uv[faces.ravel()].ravel())
    geom.update()
    masters[index] = geom
    return geom


identity = Matrix.Identity(4)
fine = np.load(WORK/'hinge.npz') if SHOT=='exploded_hinge' else None
origins = {}
bounds = []
pv_center = Vector((-2.375,-.53125,0))
heat_origin = Vector((-.372-.061,-.372,0))
heat_colors = {'package0':(1,.105,.033), 'tim0':(1,.37,.035), 'land0':(.98,.70,.10),
               'plate':(.09,.54,.50), 'finish-back':(.09,.35,.81)}
heat_z = {'package0':.039, 'tim0':.027, 'land0':.016, 'plate':0, 'finish-back':-.014}


def walk(idx, parent, root=False):
    item = doc['nodes'][idx]
    local = Matrix(np.array(item.get('matrix', list(np.eye(4).flat))).reshape(4,4).T)
    if root: local = identity.copy()  # Strip the single native Z-up to glTF Y-up transform.
    path = item.get('extras',{}).get('id','')
    if path in offsets: local.translation += offsets[path]
    matrix = parent @ local
    if path: origins[path] = matrix.translation.copy()
    if 'mesh' in item:
        key = path.split('/')[-1]
        if SHOT=='detail_pv':
            x,y,_ = matrix.translation
            if key not in ('film','bar-1','bar1') and not (
                key in ('die','glass','tab') and -2.5 <= x < -2.25 and -.625 <= y < -.4375):
                return
        if SHOT=='heat_path' and not (key in ('plate','finish-back') or
            (path.startswith('Compute tile inspection/card-1-1/') and key in heat_colors)):
            return
        if fine is None:
            geom = mesh(item['mesh'])
        else:
            geom = bpy.data.meshes.new(item['name'])
            geom.from_pydata(fine[key+'_verts'].tolist(), [], fine[key+'_faces'].tolist(), shade_flat=False)
            geom.normals_split_custom_set_from_vertices(fine[key+'_normals'].tolist())
            primitive = doc['meshes'][item['mesh']]['primitives'][0]
            geom.materials.append(materials[primitive['material']])
            geom.update()
            matrix = Matrix(fine[key+'_pose'])
            if path in offsets: matrix.translation += offsets[path]
        obj = bpy.data.objects.new(item['name'], geom)
        scene.collection.objects.link(obj)
        if SHOT=='detail_pv':
            if key in ('film','bar-1','bar1'):
                obj.data=geom.copy()
                bpy.ops.mesh.primitive_cube_add(size=1,location=pv_center)
                cutter=bpy.context.object
                cutter.dimensions=(.25,.1875,.024)
                obj.matrix_world=matrix
                mod=obj.modifiers.new('Cassette corner section','BOOLEAN')
                mod.operation='INTERSECT';mod.object=cutter
                bpy.context.view_layer.objects.active=obj
                bpy.ops.object.modifier_apply(modifier=mod.name)
                bpy.data.objects.remove(cutter,do_unlink=True)
            if path.startswith('Cassette inspection/row-00/cell-00/'):
                matrix.translation.z += {'glass':.044,'die':.020}.get(key,0)
        if SHOT == 'heat_path':
            # Section two actual large faces with a 54 mm square prism around this landing.
            if key in ('plate','finish-back'):
                bpy.ops.mesh.primitive_cube_add(size=1,location=heat_origin)
                clip = bpy.context.object
                clip.dimensions = (.054,.054,.02)
                clip.hide_render = True
                obj.matrix_world = matrix
                mod = obj.modifiers.new('54 mm local section', 'BOOLEAN')
                mod.operation = 'INTERSECT'
                mod.object = clip
                bpy.context.view_layer.objects.active = obj
                bpy.ops.object.modifier_apply(modifier=mod.name)
                bpy.data.objects.remove(clip,do_unlink=True)
            matrix.translation.z += heat_z[key]
            obj.material_slots[0].link = 'OBJECT'
            obj.material_slots[0].material = thermal(geom.materials[0],heat_colors[key])
        obj.matrix_world = matrix
        # Use the actual mesh bounds (flat baked surfaces have a unit decode axis).
        corners = [matrix @ Vector(p) for p in obj.bound_box]
        bounds.extend(corners)
        if path: origins[path] = sum(corners, Vector()) / len(corners)
    for child in item.get('children',[]): walk(child,matrix)

walk(doc['scenes'][scenes[SHOT]]['nodes'][0], identity, True)
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 16 if SHOT=='overview' else 24
scene.cycles.use_denoising = True
scene.cycles.use_auto_tile = True
scene.cycles.tile_size = 512
scene.cycles.max_bounces = 5
scene.cycles.sample_clamp_indirect = 3
scene.render.resolution_x,scene.render.resolution_y = 1920,1080
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
scene.world = bpy.data.worlds.new('Reflection fill')
scene.world.use_nodes = True
bg = scene.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value = (.23,.31,.46,1)
bg.inputs['Strength'].default_value = .32

# Fit exact projected mesh bounds into the illustration area of the printed plate.
angles = {'overview':(.93,-.61,1.75),'exploded_hinge':(.74,-1.75,1.04),
          'compute_cutaway':(.64,-1.15,.69),'heat_path':(.52,-1.35,.56),'detail_pv':(.5,-1.18,.74)}
eye = Vector(angles[SHOT]).normalized()
ori = (-eye).to_track_quat('-Z','Y')
right,up = ori @ Vector((1,0,0)), ori @ Vector((0,1,0))
def extent(axis):
    arr = [v.dot(axis) for v in bounds]
    return min(arr),max(arr)
x1,x2 = extent(right); y1,y2 = extent(up); z1,z2=extent(eye)
center = right*((x1+x2)/2) + up*((y1+y2)/2) + eye*((z1+z2)/2)
span = max((x2-x1)/.705,(y2-y1)/(760/1920))
dist = span*2
target = center + right*(span*.117) + up*(span*.003)
bpy.ops.object.camera_add(location=target+eye*dist)
cam = bpy.context.object
cam.rotation_euler=ori.to_euler()
cam.data.type='ORTHO'
cam.data.ortho_scale=span
cam.data.clip_start=max(.0001,dist/1000); cam.data.clip_end=dist*4
if SHOT!='overview':
    cam.data.dof.use_dof=True
    cam.data.dof.focus_distance=dist
    cam.data.dof.aperture_fstop=1200 if SHOT=='heat_path' else 160
scene.camera=cam

def light(kind, direction, color, power, width=1, height=1):
    pos = center + Vector(direction).normalized()*span
    lamp=bpy.data.lights.new(kind,kind)
    obj=bpy.data.objects.new(kind,lamp);scene.collection.objects.link(obj)
    obj.location=pos;obj.rotation_euler=(center-pos).to_track_quat('-Z','Y').to_euler()
    lamp.color=color
    if kind=='AREA':
        lamp.shape='RECTANGLE';lamp.size=width*span;lamp.size_y=height*span
        lamp.energy=power*span*span
    else:
        lamp.angle=math.radians(1.0);lamp.energy=power

light('SUN',(-.30,.14,1.1) if SHOT=='overview' else (.1,-.60,1.1),(1,.86,.70),2.7)
light('AREA',(-.42,-.52,1.1),(.84,.91,1),1.2 if SHOT=='overview' else 6,.80,.24)
light('AREA',(.9,.65,.48),(.52,.71,1),2 if SHOT=='overview' else 12,.25,1.0)
light('AREA',(-1,.65,.23),(1,.61,.32),3 if SHOT=='overview' else 8,.24,.9)
# A restrained thresholded glare lets small metal glints survive the plate downsample.
scene.use_nodes=True
tree=scene.node_tree; tree.nodes.clear()
source=tree.nodes.new('CompositorNodeRLayers')
glare=tree.nodes.new('CompositorNodeGlare')
glare.glare_type='FOG_GLOW';glare.quality='MEDIUM';glare.threshold=2.6;glare.size=7;glare.mix=-.9
out=tree.nodes.new('CompositorNodeComposite')
tree.links.new(source.outputs['Image'],glare.inputs['Image']);tree.links.new(glare.outputs['Image'],out.inputs['Image'])
bpy.context.view_layer.update()
anchors={}
for key, pos in origins.items():
    co=world_to_camera_view(scene,cam,pos)
    anchors[key]=[round(co.x*1920),round((1-co.y)*1080)]
(WORK/(SHOT+'-projection.json')).write_text(json.dumps(dict(span=span,anchors=anchors)))
scene.render.image_settings.color_mode='RGBA'
scene.render.filepath=str(WORK/(SHOT+'.png'))
print('Render plate',SHOT,len(masters),len(bounds)//8,span,flush=True)
bpy.ops.render.render(write_still=True)
