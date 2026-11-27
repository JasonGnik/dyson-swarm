"""Build and verify the deployed concept in millimetres. Run from the design root."""
from importlib import import_module
from pathlib import Path
import sys

from build123d import Box, Color, Compound, Plane, Pos, Rot, Solid, Vector
from build123d import export_step, export_stl, import_step
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "calcs"))
design = import_module("02_collector")

# Physical dimensions originate in the sizing script.
SIDE = design.SIDE.m_as("mm")
LAMINATE = (design.FILM + design.FOIL).m_as("mm")
EDGE_D = design.EDGE_DIAMETER.m_as("mm")
EDGE_WALL = design.EDGE_WALL.m_as("mm")
BOOM_D = design.BOOM_DIAMETER.m_as("mm")
BOOM_WALL = design.BOOM_WALL.m_as("mm")
HUB_W = design.HUB_WIDTH.m_as("mm")
HUB_D = design.HUB_DEPTH.m_as("mm")
VANE_W = design.VANE_WIDTH.m_as("mm")
VANE_L = design.VANE_LENGTH.m_as("mm")
VANE_T = design.VANE_DEPTH.m_as("mm")
# Break mesh tangencies between independently closed part envelopes.
MESH_CLEARANCE = LAMINATE
FRAME_Z = -LAMINATE / 2 - EDGE_D / 2 - MESH_CLEARANCE
VANE_CANT_DEG = 0  # Neutral pose for export, rotate around each radial hinge axis.
RENDER_STRIPES = 18  # Display shorthand for sub-grid PV coverage.

FRONT = "#7696af"
REAR = "#b4bfc4"
PV = "#233e63"
FRAME = "#e0b17a"
VANE = "#b98a4c"
BUS = "#cc7551"


def part(shape, label, color):
    shape.label = label
    shape.color = Color(color)
    return shape


def tube(start, end, diameter, wall):
    direction = Vector(end) - Vector(start)
    plane = Plane(origin=start, z_dir=direction)
    radius = diameter / 2
    return (Solid.make_cylinder(radius, direction.length, plane)
            - Solid.make_cylinder(radius - wall, direction.length, plane))


def build():
    half = SIDE / 2
    corners = [(-half, -half), (half, -half), (half, half), (-half, half)]
    panels = [
        part(Box(SIDE, SIDE, LAMINATE), "Solid polyimide and Al laminate envelope", FRONT),
        part(Pos(0, 0, FRAME_Z - HUB_D / 2) * Box(HUB_W, HUB_W, HUB_D),
             "Central avionics and collection hub", BUS),
    ]
    for i, (x, y) in enumerate(corners):
        nx, ny = corners[(i + 1) % len(corners)]
        offset_x = (nx - x) * MESH_CLEARANCE / SIDE
        offset_y = (ny - y) * MESH_CLEARANCE / SIDE
        panels.append(part(tube((x + offset_x, y + offset_y, FRAME_Z),
                                (nx - offset_x, ny - offset_y, FRAME_Z), EDGE_D, EDGE_WALL),
                           f"Perimeter boom {i + 1}", FRAME))
        scale = HUB_W / SIDE
        panels.append(part(tube((x * scale, y * scale, FRAME_Z), (x, y, FRAME_Z), BOOM_D, BOOM_WALL),
                           f"Diagonal tension-frame boom {i + 1}", FRAME))
    for i in range(design.VANE_COUNT):
        heading = 360 * i / design.VANE_COUNT
        place = Rot(0, 0, heading) * Pos(half + VANE_L / 2, 0, 0) * Rot(VANE_CANT_DEG, 0, 0)
        panels.append(part(place * Box(VANE_L, VANE_W, VANE_T),
                           f"Reflective vane envelope {i + 1}", VANE))
    return Compound(label="Phase 1 collector (deployed)", children=panels)


def render(assembly, path):
    fig = plt.figure(figsize=(12, 7), facecolor="#111926")
    fig.text(0.06, 0.93, "Phase 1 solar collector", color="white", size=25, weight="bold")
    fig.text(0.06, 0.88,
             f"{design.SIDE.m_as('m'):g} m square aperture  •  "
             f"{design.PV_SHARE:.0%} photovoltaic coverage  •  "
             f"{design.VANE_COUNT} steerable edge vanes",
             color="#acc0d5", size=12)
    for index, elevation in enumerate((36, -39), start=1):
        ax = fig.add_subplot(1, 2, index, projection="3d", facecolor="#111926")
        ax.computed_zorder = False
        sunward = elevation > 0
        for part_index, shape in enumerate(assembly.children):
            vertices, faces = shape.tessellate(10, 0.25)
            vertices = np.array([tuple(v) for v in vertices]) / 1000
            mesh = trimesh.Trimesh(vertices=vertices, faces=faces, process=False)
            base = np.array(tuple(shape.color)[:3])
            if part_index == 0 and not sunward:
                base = np.array(matplotlib.colors.to_rgb(REAR))
            light = np.array([0.36, -0.44, np.sign(elevation) * 0.82])
            shading = 0.55 + 0.45 * np.maximum(0, mesh.face_normals @ light)
            layer = 5 if sunward else 12
            if part_index == 0:
                layer = 10
            elif part_index == 1 and not sunward:
                layer = 15
            ax.add_collection3d(Poly3DCollection(mesh.triangles, zorder=layer,
                                facecolors=shading[:, None] * base, linewidths=0))
        half = design.SIDE.m_as("m") / 2
        if sunward:
            width = 2 * half / RENDER_STRIPES
            z = LAMINATE / 2000
            strips = [[(x, -half, z), (x + width * design.PV_SHARE, -half, z),
                       (x + width * design.PV_SHARE, half, z), (x, half, z)]
                      for x in np.linspace(-half, half, RENDER_STRIPES, endpoint=False)]
            ax.add_collection3d(Poly3DCollection(strips, facecolors=PV, zsort="max"))
            ax.collections[-1].set_zorder(20)
        limit = half + design.VANE_LENGTH.m_as("m") + 1
        ax.set(xlim=(-limit, limit), ylim=(-limit, limit), zlim=(-limit, limit))
        ax.set_box_aspect((1, 1, 1))
        ax.view_init(elev=elevation, azim=-53)
        ax.set_axis_off()
        label = "Sun-facing membrane" if sunward else "Rear frame and hub"
        fig.text(0.27 if sunward else 0.73, 0.16, label, ha="center",
                 color="white", size=14, weight="bold")
    fig.text(0.06, 0.075, "Deployed geometry at equal axis scale. PV stripes shown schematically.",
             color="#acc0d5", size=10)
    fig.subplots_adjust(left=0, right=1, bottom=0.13, top=0.88, wspace=0)
    fig.savefig(path, dpi=180, facecolor=fig.get_facecolor())
    plt.close(fig)


def main():
    assembly = build()
    step = HERE / "collector.step"
    stl = HERE / "collector.stl"
    png = HERE / "collector_render.png"
    render(assembly, png)
    # OCCT orders color metadata nondeterministically. Keep the STEP geometry
    # and part names reproducible and retain the colors in the render.
    for component in assembly.children:
        component.color = None
    export_step(assembly, step, timestamp="2000-01-01T00:00:00")
    export_stl(assembly, stl, tolerance=1.0, angular_tolerance=0.15)
    loaded = import_step(step)
    assert loaded.is_valid and len(loaded.solids()) == len(assembly.solids())
    mesh = trimesh.load_mesh(stl)
    assert len(mesh.faces) and np.isfinite(mesh.vertices).all()
    assert mesh.is_watertight and mesh.is_winding_consistent
    expected_span = SIDE + 2 * VANE_L
    assert np.allclose(mesh.extents[:2], expected_span, atol=1)
    assert all(file.stat().st_size > 0 for file in (step, stl, png))
    assert plt.imread(png).shape[0] > 0
    print(f"Verified STEP ({len(loaded.solids())} solids), STL ({len(mesh.faces)} faces), and PNG.")


if __name__ == "__main__":
    main()
