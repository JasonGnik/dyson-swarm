"""Run one photo from the decoded release meshes in a fresh Blender process."""
import json
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

EXHIBIT = Path(__file__).resolve().parents[1]
DESIGN = EXHIBIT.parents[1]
COLLECTOR = DESIGN/'swarm/satellite/v2'
ACTIVE = EXHIBIT.parent/'caplan'
sys.dont_write_bytecode = True
sys.path[:0] = list(map(str, (EXHIBIT/'render', COLLECTOR/'render', ACTIVE/'render')))
from materials import finish
from photography import photograph
from photo_scenes import mirror_scene
from outflow_photo import active_scene


def mesh_object(name, vertices, faces, materials, slots=None):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    for mat in materials: mesh.materials.append(mat)
    if slots is not None: mesh.polygons.foreach_set('material_index',slots)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def load_scene(work, stem, scene_index, poses=None, hinge=False, omit=()):
    doc=json.loads((work/(stem+'.json')).read_text())
    data=(work/(stem+'.bin')).read_bytes()
    branch=doc['scenes'][scene_index]
    offsets={}
    if poses:
        for pose in json.loads(poses.read_text())['poses']:
            if pose['scene']==branch['name']:
                offsets.update({r['id']:Vector(r['delta_parent_m']) for r in pose['offsets']})
    detail=np.load(work/'hinge.npz') if hinge else None
    textures=[]
    for i,spec in enumerate(doc.get('images',[])):
        v=doc['bufferViews'][spec['bufferView']]
        path=work/f'atlas-{i}.png'
        if not path.exists(): path.write_bytes(data[v['byteOffset']:v['byteOffset']+v['byteLength']])
        textures.append(bpy.data.images.load(str(path)))
    mats=[]
    for spec in doc['materials']:
        texture=spec['pbrMetallicRoughness'].get('baseColorTexture')
        image=textures[doc['textures'][texture['index']]['source']] if texture else None
        mats.append(finish(spec,image))

    def access(i):
        a=doc['accessors'][i]
        v=doc['bufferViews'][a['bufferView']]
        n={'SCALAR':1,'VEC2':2,'VEC3':3}[a['type']]
        dtype=np.dtype({5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        return np.ndarray((a['count'],n),dtype,data,v.get('byteOffset',0)+a.get('byteOffset',0),
                          (v.get('byteStride',n*dtype.itemsize),dtype.itemsize))

    meshes={}
    bounds=[]
    def visit(i,parent,root=False):
        node=doc['nodes'][i]
        local=Matrix.Identity(4)
        if not root and 'matrix' in node:
            local=Matrix(np.array(node['matrix']).reshape(4,4).T)
        path=node.get('extras',{}).get('id','')
        if path in offsets: local.translation+=offsets[path]
        matrix=parent@local
        if 'mesh' in node:
            if node['name'].startswith(omit):return
            key=path.split('/')[-1]
            index=node['mesh']
            p=doc['meshes'][index]['primitives'][0]
            attrs=p['attributes']
            if detail is not None:
                matrix=Matrix(detail[key+'_pose'])
                if path in offsets:matrix.translation+=offsets[path]
            cache_key=key if hinge else index
            if cache_key in meshes:
                ob=bpy.data.objects.new(node['name'],meshes[cache_key])
                bpy.context.scene.collection.objects.link(ob)
            else:
                xyz=detail[key+'_verts'] if hinge else access(attrs['POSITION']).astype(float)/32767
                faces=detail[key+'_faces'] if hinge else access(p['indices']).reshape(-1,3)
                normals=detail[key+'_normals'] if hinge else access(attrs['NORMAL'])
                ob=mesh_object(node['name'],xyz.tolist(),faces.tolist(),[mats[p['material']]])
                for poly in ob.data.polygons: poly.use_smooth=True
                ob.data.normals_split_custom_set_from_vertices(normals.tolist())
                if 'TEXCOORD_0' in attrs:
                    uv=access(attrs['TEXCOORD_0'])[faces.ravel()]
                    ob.data.uv_layers.new().data.foreach_set('uv',uv.ravel())
                meshes[cache_key]=ob.data
            ob.matrix_world=matrix
            bounds.extend(matrix@Vector(c) for c in ob.bound_box)
        for child in node.get('children',[]):visit(child,matrix)
    for root in branch['nodes']:visit(root,Matrix.Identity(4),True)
    return bounds


def main():
    shot=sys.argv[sys.argv.index('--')+1]
    for obj in list(bpy.context.scene.objects):
        bpy.data.objects.remove(obj,do_unlink=True)
    collector={'overview':0,'exploded_hinge':3,'compute_cutaway':2}
    if shot in collector:
        bounds=load_scene(COLLECTOR/'.work/runB','masters',collector[shot],
                          None if shot=='overview' else COLLECTOR/'out/exploded_transforms.json',shot=='exploded_hinge')
        photograph(shot,COLLECTOR,bounds)
    elif shot in ('engine_over_sun','bay_closeup'):
        work=EXHIBIT/'.work/runB'
        def hardware():
            return load_scene(work,'engine_detail',0,omit=('Structural aluminium','Renewable aluminium'))
        photograph(shot,EXHIBIT,frame=mirror_scene(shot,hardware,work,mesh_object))
    else:
        def hardware(article=shot):
            index={'station_or_receiver':0,'planet_control':1,'comet_shepherd':2}[article]
            return load_scene(ACTIVE/'.work','active_control',index)
        photograph(shot,ACTIVE,frame=active_scene(shot,hardware))


if __name__=='__main__':main()
