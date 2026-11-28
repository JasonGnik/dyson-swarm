"""Bake only exterior optical instances for the kilometre-scale locator."""
def tile(work, mesh_object, finish_color):
    import json,numpy as np
    from mathutils import Vector, Matrix, Quaternion
    doc=json.loads((work/'engine_bay.json').read_text());data=(work/'engine_bay.bin').read_bytes()
    def acc(i):
        a=doc['accessors'][i];v=doc['bufferViews'][a['bufferView']]
        dt=np.dtype({5122:'<i2',5123:'<u2',5126:'<f4'}[a['componentType']]);n={'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
        return np.ndarray((a['count'],n),dt,data,v['byteOffset'],(v.get('byteStride',n*dt.itemsize),dt.itemsize))
    mats=[finish_color('Tile foil',(.58,.66,.72),.83,.25),finish_color('Steering bank',(.26,.37,.47),.70,.34)]
    verts=[];faces=[];slots=[]
    for idx in doc['nodes'][0]['children']:
        parent=doc['nodes'][idx];par=Matrix(np.array(parent['matrix']).reshape(4,4).T)
        for j in parent.get('children',[]):
            node=doc['nodes'][j]
            if 'Front dielectric' not in node['name']:continue
            p=doc['meshes'][node['mesh']]['primitives'][0];v=acc(p['attributes']['POSITION']).astype(float)/32767
            t=acc(p['indices']).reshape(-1,3)
            a=node['extensions']['EXT_mesh_gpu_instancing']['attributes']
            for pos,q,sc in zip(acc(a['TRANSLATION']),acc(a['ROTATION']),acc(a['SCALE'])):
                M=par@Matrix.LocRotScale(Vector(pos),Quaternion((q[3],*q[:3])),Vector(sc))
                faces.extend((t+len(verts)).tolist());verts.extend([M@Vector(x) for x in v]);slots.extend([int('bank' in parent['extras'].get('id',''))]*len(t))
    mesh_object('Folded tile and eight vane banks',verts,faces,mats,slots)
    return Vector((0,0,0)),Vector((.47,-1,.89)),1580
