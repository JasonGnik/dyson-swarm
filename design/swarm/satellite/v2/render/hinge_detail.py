"""Retessellate the original hinge solids for the print-size service plate."""
from pathlib import Path
import sys
import numpy as np

BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE/'cad'))
from wings import hinge
from OCP.BRepTools import BRepTools

article = hinge()
data = {}
for label, instance in article.children.items():
    solid = instance.obj.solid
    BRepTools.Clean_s(solid.wrapped)
    verts, triangles = solid.tessellate(.025, .075)
    verts = np.array([tuple(v) for v in verts])*.001
    faces = np.array(triangles)
    normals = np.zeros_like(verts)
    edges = verts[faces[:,1:]] - verts[faces[:,:1]]
    face_normals = np.cross(edges[:,0],edges[:,1])
    good = np.linalg.norm(face_normals,axis=1)>1e-17
    faces = faces[good]
    for corner in range(3):
        np.add.at(normals, faces[:,corner], face_normals[good])
    normals /= np.maximum(np.linalg.norm(normals,axis=1)[:,None], 1.e-20)
    pose = instance.xf.copy()
    pose[:3,3] *= .001
    for suffix,value in [('verts',verts),('faces',faces),('normals',normals),('pose',pose)]:
        data[label+'_'+suffix] = value
np.savez_compressed(BASE/'.work/runB/hinge.npz', **data)
