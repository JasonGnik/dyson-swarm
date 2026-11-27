"""Ten reference parcels on an illustrative flat grid, using the campus meshes verbatim."""
from collections import defaultdict
import json
import struct

import numpy as np

from source import BASE, PHASE, stated

EXT = 'EXT_mesh_gpu_instancing'


def read_glb(path):
    raw = path.read_bytes()
    magic, version, total, n, kind = struct.unpack_from('<4sIII4s', raw)
    assert (magic, version, total, kind) == (b'glTF', 2, len(raw), b'JSON')
    doc = json.loads(raw[20:20+n])
    size, kind = struct.unpack_from('<I4s', raw, 20+n)
    data = raw[28+n:]
    assert kind == b'BIN\0' and size == len(data)
    return doc, bytearray(data)


def offsets():
    w, h = stated(r'([\d.]+) × ([\d.]+) km sector envelope')
    count = PHASE['phase_3']['reference_design']['campuses']
    return [[(i % 5) * w * 1000, 0., -(i // 5) * h * 1000] for i in range(count)]


def write_district(folder):
    doc, data = read_glb(folder/'moon_base.glb')
    groups = defaultdict(list)
    for node in doc['nodes']:
        matrix = np.reshape(node.get('matrix', np.eye(4).ravel()), (4, 4)).T
        assert np.allclose(matrix[:3, :3], np.eye(3))
        groups[node['mesh']].append(matrix[:3, 3])
    nodes = []
    for mesh, xyz in groups.items():
        translations = np.concatenate([np.array(xyz) + shift for shift in offsets()]).astype('<f4')
        index = len(doc['bufferViews'])
        payload = translations.tobytes()
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(payload),target=34962))
        data.extend(payload)
        access = len(doc['accessors'])
        doc['accessors'].append(dict(bufferView=index,componentType=5126,count=len(translations),type='VEC3',
                                     min=translations.min(axis=0).tolist(),max=translations.max(axis=0).tolist()))
        nodes.append(dict(mesh=mesh,name=doc['meshes'][mesh]['name'],
                          extensions={EXT:{'attributes':{'TRANSLATION':access}}}))
    doc['extensionsUsed'] = doc['extensionsRequired'] = [EXT]
    doc['nodes'] = nodes
    doc['scenes'] = [dict(nodes=list(range(len(nodes))),name='Ten industrial campuses',
                          extras={'layout':'Illustrative parcel occupancy. Retained pilot has a separate unsurveyed datum.'})]
    doc['buffers'][0]['byteLength'] = len(data)
    header = json.dumps(doc,separators=(',',':')).encode()
    header += b' ' * (-len(header) % 4)
    output = (struct.pack('<4sIII4s', b'glTF', 2, 28+len(header)+len(data), len(header), b'JSON') + header
              + struct.pack('<I4s',len(data),b'BIN\0') + data)
    (folder/'moon_district.glb').write_bytes(output)


if __name__ == '__main__':
    write_district(BASE/'exports')
