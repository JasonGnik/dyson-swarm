"""Shared export and plotting helpers for the stellar-engine concept assemblies."""

import json
import os
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "calcs"))
os.environ.setdefault("MPLCONFIGDIR", str(HERE.parent / "calcs" / "out" / ".matplotlib"))
import matplotlib

matplotlib.use("Agg")
from build123d import Compound, Plane, Solid, Vector, export_step, export_stl, import_step
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

import numpy as np
import trimesh

from common import Q_

BACKGROUND = "#101b29"
TEXT = "#d4e3ee"


def length_inputs(section, unit):
    """Convert suffixed YAML dimensions to Pint quantities."""
    suffix = f"_{unit}"
    return {key.removesuffix(suffix): Q_(value, unit)
            for key, value in section.items() if key.endswith(suffix)}


def component(shape, label, color):
    shape.label = label
    return shape, color


def tube(start, end, outer, inner=0):
    direction = Vector(end) - Vector(start)
    plane = Plane(origin=start, z_dir=direction)
    shell = Solid.make_cylinder(outer / 2, direction.length, plane)
    if inner:
        shell -= Solid.make_cylinder(inner / 2, direction.length, plane)
    return shell


def draw(ax, parts, plot_unit, tolerance, layers=None):
    scale = Q_(1, plot_unit).m_as("mm")
    for index, (shape, color) in enumerate(parts):
        vertices, faces = shape.tessellate(tolerance, 0.22)
        mesh = trimesh.Trimesh(np.array([tuple(v) for v in vertices]) / scale,
                               faces, process=False)
        light = np.array([0.25, -0.40, 0.88])
        shade = 0.62 + 0.38 * np.clip(mesh.face_normals @ light, 0, 1)
        collection = Poly3DCollection(
            mesh.triangles, facecolors=shade[:, None] * matplotlib.colors.to_rgb(color),
            linewidths=0, antialiaseds=False,
        )
        if layers is not None:
            collection.set_zorder(layers[index])
        ax.add_collection3d(collection)


def configure_view(ax, limits, elevation, azimuth, zoom=1):
    ax.set(xlim=limits[0], ylim=limits[1], zlim=limits[2])
    ax.set_box_aspect([hi - lo for lo, hi in limits], zoom=zoom)
    ax.set_proj_type("ortho")
    ax.view_init(elev=elevation, azim=azimuth)
    ax.set_axis_off()


def export(name, parts, summary, tolerance):
    stem = HERE / name
    step, stl = stem.with_suffix(".step"), stem.with_suffix(".stl")
    assembly = Compound(label=name, children=[shape for shape, _ in parts])
    # Use a fixed STEP header timestamp and omit render colors from the export.
    assert export_step(assembly, step, timestamp="2000-01-01T00:00:00")
    assert export_stl(assembly, stl, tolerance=tolerance, angular_tolerance=0.15)
    loaded = import_step(step)
    mesh = trimesh.load_mesh(stl)
    shells = mesh.split(only_watertight=False)
    assert loaded.is_valid and len(loaded.solids()) == len(parts)
    assert len(mesh.faces) and np.isfinite(mesh.vertices).all()
    assert mesh.is_watertight and mesh.is_winding_consistent and len(shells) == len(parts)
    render = HERE / f"{name}_render.png"
    assert all(path.stat().st_size for path in (step, stl, render))
    summary.update(cad_length_unit="mm", parts=[shape.label for shape, _ in parts],
                   step_solids=len(loaded.solids()), stl_shells=len(shells),
                   stl_watertight=bool(mesh.is_watertight))
    (HERE / f"{name}_cad.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"{name}: {len(shells)} watertight STL shells, {len(loaded.solids())} STEP solids")
    print(f"Render: {render}")
