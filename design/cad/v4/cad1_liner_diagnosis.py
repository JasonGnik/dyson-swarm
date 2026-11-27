"""Reproduce the original station STEP failure on the isolated liner parts.

With a STEP argument, diagnose that file directly. Without one, make a temporary
witness with the original rotated revolutions and millionfold km-to-mm scale.
"""
from collections import Counter
from math import degrees
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from build123d import Axis, Compound, export_step, import_step
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.ShapeFix import ShapeFix_Shape
from station4_build import Assembly, profile
import station4_detail as detail


class OriginalSectors(Assembly):
    def sector(self, points, arc, theta, part, material):
        self.add(profile(points,arc).rotate(Axis.X,degrees(theta)),part,material)


def diagnose(path):
    model=import_step(path)
    faces,parts=Counter(),Counter()
    invalid_edges=0
    remaining=0
    for solid in model.solids():
        analyzer=BRepCheck_Analyzer(solid.wrapped)
        if analyzer.IsValid():
            continue
        bad=[face for face in solid.faces() if not analyzer.IsValid(face.wrapped)]
        faces.update(face.geom_type.name for face in bad)
        parts[len(bad)]+=1
        invalid_edges+=sum(not analyzer.IsValid(edge.wrapped) for edge in solid.edges())
        fix=ShapeFix_Shape(solid.wrapped)
        fix.Perform()
        remaining+=int(not BRepCheck_Analyzer(fix.Shape()).IsValid())
    print('Invalid solids',sum(parts.values()),'bad faces per solid',dict(parts))
    print('Bad faces by surface',dict(faces),'standalone invalid edges',invalid_edges)
    print('Still invalid after ShapeFix on imported solids',remaining)
    return sum(parts.values())


if __name__=='__main__':
    if len(sys.argv)>1:
        diagnose(Path(sys.argv[1]))
    else:
        old=OriginalSectors()
        detail.intake(old)
        detail.manifold(old)
        sectors=[]
        for group in old.groups.values():
            for solid,name,_ in group:
                if name in ('Plasma-facing liner petal','Replaceable guide liner'):
                    shape=solid.scale(1e6)
                    shape.label=solid.label
                    sectors.append(shape)
        with TemporaryDirectory() as folder:
            path=Path(folder)/'station-liners.step'
            assert export_step(Compound(children=sectors),path)
            assert diagnose(path)==36
