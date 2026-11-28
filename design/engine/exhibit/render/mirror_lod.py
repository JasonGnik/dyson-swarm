"""Bake one instanced whole-tile render mesh from the released engine_bay GLB."""
import json
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from materials import finish


def whole_tile(work, mesh_object):
    doc=json.loads((work/'engine_bay.json').read_text())
    data=(work/'engine_bay.bin').read_bytes()
    mats=[finish(m) for m in doc['materials']]
    vertices=[];faces=[];slots=[]
    offset=0

    def access(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
        dtype=np.dtype({5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        n={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]
        return np.ndarray((a['count'],n),dtype,data,v['byteOffset']+a.get('byteOffset',0),
                          (v.get('byteStride',n*dtype.itemsize),dtype.itemsize))

    def visit(i,parent):
        nonlocal offset
        node=doc['nodes'][i]
        if node['name'].startswith('Back selective emitter'):return
        matrix=parent
        if 'matrix' in node:matrix=parent@np.reshape(node['matrix'],(4,4)).T
        if 'mesh' in node:
            p=doc['meshes'][node['mesh']]['primitives'][0]
            xyz=access(p['attributes']['POSITION']).astype(float)/32767
            triangles=access(p['indices']).astype('i4').reshape(-1,3)
            attrs=node.get('extensions',{}).get('EXT_mesh_gpu_instancing',{}).get('attributes')
            transforms=[matrix]
            if attrs:
                transforms=(matrix@np.array(Matrix.LocRotScale(Vector(t),Quaternion((q[3],*q[:3])),Vector(s)))
                            for t,q,s in zip(*(access(attrs[key]) for key in ('TRANSLATION','ROTATION','SCALE'))))
            for xf in transforms:
                vertices.append(xyz@xf[:3,:3].T+xf[:3,3])
                faces.append(triangles+offset)
                slots.extend([p['material']]*len(triangles));offset+=len(xyz)
        for child in node.get('children',[]):visit(child,matrix)
    for child in doc['nodes'][doc['scenes'][0]['nodes'][0]]['children']:visit(child,np.eye(4))
    return mesh_object('Kilometre mirror, exterior and service frame',
                       np.concatenate(vertices).tolist(),np.concatenate(faces).tolist(),mats,slots)
