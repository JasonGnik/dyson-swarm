"""Build and export the Caplan station with build123d. Construction units are km."""

from collections import defaultdict
from itertools import pairwise
import json
from math import pi
import sys

from build123d import Axis, Box, Color, Compound, Face, Plane, Pos, Solid, Vector, Wire
from build123d import export_step, import_step
import numpy as np
from OCP.BRepLib import BRepLib
import trimesh

import station_detail as S
from v3_params import DESIGN, EXPORTS

D = S.D


def profile(points, angle=360):
    return Solid.revolve(Face(Wire.make_polygon([(x, r, 0) for x, r in points])),
                         angle, Axis.X)


def rgba(material):
    color = bytes.fromhex(S.MATERIALS[material][0])
    return [*color, 255]


class Assembly:
    def __init__(self):
        self.groups = defaultdict(list)
        self.group = ""

    def add(self, shape, part, material):
        shape.label = f"{part} {1 + sum(p == part for _, p, _ in self.groups[self.group]):03d}"
        shape.color = Color(*[value / 255 for value in rgba(material)])
        self.groups[self.group].append((shape, part, material))

    def sector(self, points, arc, theta, part, material):
        self.add(profile(points, arc).rotate(Axis.X, theta * 180 / pi), part, material)

    def ring(self, x, inner, outer, width, part, material):
        left, right = x - width / 2, x + width / 2
        self.add(profile([(left, inner), (right, inner), (right, outer), (left, outer)]),
                 part, material)

    def hoop(self, x, radius, gauge, part, material):
        self.add(Solid.make_torus(radius, gauge, Plane(origin=(x, 0, 0), z_dir=(1, 0, 0))),
                 part, material)

    def rod(self, start, end, diameter, part, material=S.TI, bore=0):
        vector = Vector(end) - Vector(start)
        plane = Plane(origin=start, z_dir=vector)
        body = Solid.make_cylinder(diameter / 2, vector.length, plane)
        if bore:
            body -= Solid.make_cylinder(bore / 2, vector.length, plane)
        self.add(body, part, material)

    def node(self, point, size, part, material=S.SILVER):
        self.add(Pos(*point) * Solid.make_sphere(size), part, material)

    def box(self, point, size, part, material, theta=0):
        self.add((Pos(*point) * Box(*size)).rotate(Axis.X, theta), part, material)

    def duct(self, path, diameter, part, material, bore=0):
        for start, end in pairwise(path):
            self.rod(start, end, diameter, part, material, bore=bore)
        for point in path[1:-1]:
            self.node(point, diameter * .54, f"{part} elbow", material)



def tessellate(shape):
    vertices, faces = shape.tessellate(.011, .21)
    mesh = trimesh.Trimesh(vertices=[tuple(v) for v in vertices], faces=faces)
    mesh.update_faces(mesh.nondegenerate_faces() & mesh.unique_faces())
    mesh.remove_unreferenced_vertices()
    assert mesh.is_watertight and mesh.is_winding_consistent, shape.label
    return mesh


def main():
    station = Assembly()
    for build in (S.intake, S.separator, S.core, S.nozzle,
                  S.accelerator, S.radiators, S.spine, S.services):
        build(station)

    step_groups, parts_bom, stl_shells = [], {}, []
    scene = trimesh.Scene()
    for group, parts in station.groups.items():
        step_parts, render_batches = [], defaultdict(list)
        counts = defaultdict(lambda: {"count": 0, "mass": "illustrative; unallocated"})
        bounds = []
        for shape, kind, material in parts:
            scaled = shape.scale(1_000_000)
            scaled.label, scaled.color = shape.label, shape.color
            step_parts.append(scaled)
            mesh = tessellate(shape)
            stl_shells.append(mesh)
            render_batches[material].append(mesh)
            item = counts[kind]
            item["count"] += 1
            item["material"] = material
            item.setdefault("envelope_km", [0., 0., 0.])
            item["envelope_km"] = np.maximum(item["envelope_km"], mesh.extents).round(5).tolist()
            bounds.append(mesh.bounds)
        for material, meshes in render_batches.items():
            mesh = trimesh.util.concatenate(meshes)
            mesh.apply_scale(1000)
            mesh.apply_transform(trimesh.transformations.rotation_matrix(-pi / 2, [1, 0, 0]))
            _, metalness, roughness = S.MATERIALS[material]
            mesh.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
                name=material, baseColorFactor=rgba(material), metallicFactor=metalness,
                roughnessFactor=roughness))
            name = f"{group} | {material}"
            scene.add_geometry(mesh, node_name=name, geom_name=name)
        step_groups.append(Compound(label=group, children=step_parts))
        parts_bom[group] = {
            "count": len(parts),
            "bounds_km": [np.min(np.array(bounds)[:, 0], axis=0).round(5).tolist(),
                          np.max(np.array(bounds)[:, 1], axis=0).round(5).tolist()],
            "parts": dict(counts),
        }
        print(group, len(parts), flush=True)

    EXPORTS.mkdir(exist_ok=True)
    stem = EXPORTS / "station_v3"
    shape = Compound(label="Caplan engine station v3", children=step_groups)
    assert export_step(shape, stem.with_suffix(".step"))
    stl = trimesh.util.concatenate(stl_shells)
    stl.apply_scale(1_000_000)
    stl.export(stem.with_suffix(".stl"))
    scene.export(stem.with_suffix(".glb"))
    calc = json.loads((DESIGN / "calcs/out/02_engine.json").read_text())["realistic"]
    summary = {
        "status": "UNVERIFIED concept CAD - v3",
        "units": {"STEP": "mm", "STL": "mm (unitless format)", "GLB": "m"},
        "nominal_axial_span_km": S.SPAN,
        "directions": {"Sun": "-X", "hydrogen_return": "-X", "helium_exhaust": "+X"},
        "envelopes_km_from_yaml": D,
        "solid_count": len(stl_shells),
        "subsystems": parts_bom,
        "mass_budget_kg_from_engine_hardware_mass_kg": S.ENGINE["hardware_mass_kg"],
        "radiators": {
            "display": "Representative station panels; full field requires independent support",
            "required_footprint_m2": calc["radiator_area"]["value"],
            "sphere_area_fraction": calc["radiator_projected_area_over_sphere"]["value"],
            "radius_AU": S.ENGINE["radius_AU"],
            "source": "calcs/out/02_engine.json, realistic scenario",
        },
        "notes": [
            "Hardware mass budget categories are unallocated to shop parts.",
            "Part envelopes are maximum per-type world-aligned tessellated dimensions.",
            "Drum paths, field geometry, blanket, structural joints and coolant circuits are illustrative.",
            "STL contains individual closed part shells with intended overlaps at mechanical joints.",
            "Open CASCADE's strict millimetre-scale STEP check can flag imported curve parameters. "
            "Run station_v3.py --verify-step to validate the reopened solids with a 0.1 mm "
            "same-parameter repair where needed."
        ],
    }
    (EXPORTS / "station_v3_bom.json").write_text(json.dumps(summary, indent=2) + "\n")


def verify_step():
    """Check reimported assembly and normalize edge pcurves where OCCT needs it."""
    station = import_step(EXPORTS / "station_v3.step")
    expected = json.loads((EXPORTS / "station_v3_bom.json").read_text())
    solids = station.solids()
    assert len(station.children) == len(expected["subsystems"])
    assert len(solids) == expected["solid_count"]
    assert np.isclose(station.bounding_box().size.X / 1_000_000, S.SPAN, atol=.02)
    repaired = 0
    for part in solids:
        if not part.is_valid:
            BRepLib.SameParameter_s(part.wrapped, .1, True)
            repaired += 1
        assert part.is_valid, part.label
    print(f"{len(solids)} valid STEP solids after edge-parameter normalization on {repaired}")


if __name__ == "__main__":
    (verify_step if "--verify-step" in sys.argv else main)()
