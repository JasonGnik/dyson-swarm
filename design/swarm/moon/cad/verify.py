"""Reopen released files and reconcile equipment and source quantities in each domain."""
import json
from collections import Counter

import numpy as np
import trimesh
from PIL import Image

from district import EXT, offsets, read_glb
from layout import campus, depot, pilot
from plates import PANELS, R
from reopen import reopened
from source import BASE, DEPOT, PARTS, ROWS, hashes, validate


def verify_district(exp):
    base, _ = read_glb(exp/'moon_base.glb')
    district, data = read_glb(exp/'moon_district.glb')
    assert base['meshes'] == district['meshes'] and district['extensionsRequired'] == [EXT]
    for node in district['nodes']:
        key = node['extensions'][EXT]['attributes']['TRANSLATION']
        entry = district['accessors'][key]
        view = district['bufferViews'][entry['bufferView']]
        xyz = np.frombuffer(data, dtype='<f4', count=3*entry['count'], offset=view['byteOffset']).reshape(-1, 3)
        mesh = node['mesh']
        base_xyz = [n.get('matrix', np.eye(4).ravel())[12:15] for n in base['nodes'] if n['mesh']==mesh]
        expected = np.concatenate([np.array(base_xyz) + shift for shift in offsets()])
        np.testing.assert_allclose(xyz, expected, rtol=0, atol=.0005)
    assert len(district['nodes']) == len(base['meshes'])


def main():
    validate()
    exp = BASE/'exports'
    bom = json.loads((exp/'moon_bom.json').read_text())
    assert hashes() == bom['inputs_sha256'], 'Source revision changed since geometry export'
    assert list(bom['surface_per_campus'].values()) == ROWS
    assert list(bom['depot_articles'].values()) == DEPOT
    rows = bom['pilot_geometry_rows']
    assert set(PARTS) == {row for group in rows.values() for row in group}
    layouts = {'moon_base': campus(bom['surface_per_campus']),
               'moon_pilot': pilot(rows), 'moon_depot': depot(bom['depot_articles'])}
    for name, locs in layouts.items():
        audit = bom['export_audit'][name]
        counts = Counter(n for n, _ in locs)
        equipment = audit['equipment']
        assert counts == {n:v['installed'] for n,v in equipment.items()}
        if name != 'moon_pilot':
            schedule = bom['surface_per_campus'] if name == 'moon_base' else bom['depot_articles']
            assert counts == {n:v['per_campus'] for n,v in schedule.items()}
        total = reopened(exp/(name+'.step'), locs, {n:v['solids_per_unit'] for n,v in equipment.items()})
        assert total == audit['reopened_solids'] and len(locs) == audit['placements']
        model = trimesh.load(exp/(name+'.glb'), force='scene', process=False)
        assert len(model.geometry) == audit['glb_meshes'] and len(model.graph.nodes_geometry) == audit['glb_nodes']
        np.testing.assert_allclose(model.bounds,audit['bounds_m_Y_up'],rtol=0,atol=.0001)
        print(name, len(locs), total, 'placements and reopened solids')
    verify_district(exp)
    for key in PANELS:
        path = R/('moon_'+key+'.png')
        with Image.open(path) as im:
            assert im.size == (1920,1080) and im.format == 'PNG'
            im.verify()
    print('Ten full campus instances and eight 1920 × 1080 plates verified.')


if __name__ == '__main__':
    main()
