"""Build an axial Caplan station schematic and report the full radiator requirement."""

from cad_common import (BACKGROUND, HERE, TEXT, component, configure_view, draw,
                        export, length_inputs, plt, tube)
from build123d import Box, Plane, Pos, Solid
from common import P, Q_, SB, read_output
from mpl_toolkits.mplot3d import proj3d


def build(dimensions):
    d = {name: value.m_as("mm") for name, value in dimensions.items()}
    gap = d["assembly_clearance"]
    core_end = d["core_length"] / 2
    separator_end = -core_end - gap
    separator_start = separator_end - d["separator_length"]
    ring_end = separator_start - gap
    ring_start = ring_end - d["collector_length"]
    return_end = separator_start - 2 * gap
    return_start = return_end - d["return_length"]
    nozzle_start = core_end + gap
    nozzle_end = nozzle_start + d["nozzle_length"]
    nozzle_plane = Plane(origin=(nozzle_start, 0, 0), z_dir=(1, 0, 0))
    inlet = d["nozzle_inlet_diameter"] / 2
    exit_radius = d["nozzle_exit_diameter"] / 2
    wall = d["nozzle_wall"]
    nozzle = Solid.make_cone(inlet, exit_radius, d["nozzle_length"], nozzle_plane)
    nozzle -= Solid.make_cone(inlet - wall, exit_radius - wall, d["nozzle_length"], nozzle_plane)
    parts = [
        component(tube((ring_start, 0, 0), (ring_end, 0, 0), d["collector_outer_diameter"],
                       d["collector_inner_diameter"]), "Magnetic intake ring", "#3ec8c0"),
        component(tube((separator_start, 0, 0), (separator_end, 0, 0), d["separator_diameter"]),
                  "H/He separator", "#748fc7"),
        component(tube((-core_end, 0, 0), (core_end, 0, 0), d["core_diameter"]),
                  "Fusion core", "#de9857"),
        component(nozzle, "Primary helium-fed exhaust nozzle", "#cb7055"),
        component(tube((return_start, 0, 0), (return_end, 0, 0),
                       d["return_diameter"], d["return_bore"]),
                  "Hydrogen return accelerator", "#68abd5"),
    ]
    panel_y = d["core_diameter"] / 2 + gap + d["radiator_width"] / 2
    for sign, label in ((-1, "Port"), (1, "Starboard")):
        shape = Box(d["radiator_length"], d["radiator_width"], d["radiator_thickness"])
        parts.append(component(Pos(0, sign * panel_y, 0) * shape,
                               f"{label} representative radiator panel", "#a389ca"))
    scale = Q_(1, "km").m_as("mm")
    stations = {name: value / scale for name, value in {
        "ring_center": (ring_start + ring_end) / 2,
        "separator_center": (separator_start + separator_end) / 2,
        "return_start": return_start,
        "nozzle_end": nozzle_end,
        "panel_y": panel_y,
    }.items()}
    return parts, stations


def render(parts, d, x, radius, area, shown_area, waste, tolerance):
    fig = plt.figure(figsize=(14, 7), facecolor=BACKGROUND)
    fig.text(0.05, 0.91, "Caplan stellar engine station", color="white", fontsize=27, weight="bold")
    fig.text(0.05, 0.86, f'{radius:g} AU from the Sun  •  Concept hardware envelopes',
             color=TEXT, fontsize=13)
    ax = fig.add_axes([0.04, 0.24, 0.92, 0.55], projection="3d", facecolor=BACKGROUND)
    draw(ax, parts, "km", tolerance)
    outer = d["collector_outer_diameter"] / 2
    half_width = x["panel_y"] + d["radiator_width"] / 2
    span = x["nozzle_end"] - x["return_start"]
    arrow = 0.16 * span
    limits = [(x["return_start"] - 1.2 * arrow, x["nozzle_end"] + 1.2 * arrow),
              (-half_width, half_width), (-outer, outer)]
    configure_view(ax, limits, 25, -72, zoom=1.52)
    ax.quiver(x["return_start"], 0, 0, -arrow, 0, 0, color="#76d1ff", linewidth=2.5)
    ax.quiver(x["nozzle_end"], 0, 0, arrow, 0, 0, color="#ffb475", linewidth=2.5)

    def callout(label, point, destination):
        px, py, _ = proj3d.proj_transform(*point, ax.get_proj())
        ax.annotate(label, (px, py), xytext=destination, textcoords="axes fraction",
                    ha="center", va="center", color=TEXT, fontsize=10, annotation_clip=False,
                    arrowprops={"arrowstyle": "-", "color": "#92aabf", "lw": 0.8})

    callout("Magnetic intake ring", (x["ring_center"], 0, outer), (0.09, 0.86))
    callout("H/He separator", (x["separator_center"], 0, d["separator_diameter"] / 2), (0.32, 0.98))
    callout("Fusion core", (0, 0, d["core_diameter"] / 2), (0.59, 0.98))
    callout("Primary nozzle", (x["nozzle_end"], 0, d["nozzle_exit_diameter"] / 2), (0.92, 0.89))
    callout("H return accelerator", (x["return_start"], 0, 0), (0.10, 0.10))
    callout("Representative radiator", (0, -x["panel_y"], 0), (0.67, 0.08))
    fig.text(0.055, 0.205, "←  Sun direction and H return jet", color="#76d1ff", fontsize=13)
    fig.text(0.945, 0.205, "Helium-fed exhaust jet  →", color="#ffb475", fontsize=13, ha="right")
    fig.text(0.055, 0.135,
             f'{d["collector_outer_diameter"]:g} km intake diameter  •  '
             f'{d["core_length"]:g} km core length  •  {span:g} km tip-to-tip',
             color=TEXT, fontsize=11)
    fig.text(0.055, 0.085,
             f"Radiator footprint required {area.m_as('m^2'):.3e} m²  •  "
             f"Representative footprint {shown_area.m_as('m^2'):.3e} m²  •  "
             f"Waste heat {waste.m_as('W'):.3e} W",
             color=TEXT, fontsize=11)
    fig.savefig(HERE / "engine_station_render.png", dpi=160)
    plt.close(fig)


def main():
    settings = P["engine"]
    dims = length_inputs(P["cad"]["engine_station"], "km")
    parts, stations = build(dims)
    waste = read_output("02_engine")["realistic"]["waste_heat"]
    temperature = Q_(settings["radiator_K"], "K")
    faces = settings["radiator_faces"]
    emissivity = settings["radiator_emissivity"]
    area = (waste / (faces * emissivity * SB * temperature**4)).to("m^2")
    panel_count = sum("radiator panel" in shape.label for shape, _ in parts)
    shown_area = panel_count * dims["radiator_length"] * dims["radiator_width"]
    d = {name: value.m_as("km") for name, value in dims.items()}
    tolerance = dims["nozzle_wall"].m_as("mm") / 50
    radius = settings["radius_AU"]
    render(parts, d, stations, radius, area, shown_area, waste, tolerance)
    export("engine_station", parts, {
        "heliocentric_distance_AU": radius,
        "dimensions_km": d,
        "axial_span_km": stations["nozzle_end"] - stations["return_start"],
        "directions": {"sun": "-X", "hydrogen_return": "-X", "helium_fed_exhaust": "+X"},
        "radiator": {
            "waste_heat_source": "calcs/out/02_engine.json → realistic.waste_heat",
            "waste_heat_W": waste.m_as("W"),
            "temperature_K": temperature.magnitude,
            "emissivity": emissivity,
            "emitting_faces": faces,
            "required_footprint_m2": area.magnitude,
            "required_emitting_surface_m2": faces * area.magnitude,
            "representative_footprint_m2": shown_area.m_as("m^2"),
        },
        "assumptions": "UNVERIFIED concept dimensions, magnetic collection, lift efficiency, "
                       "fusion ignition, and fusion-to-jet efficiency. Component gaps and "
                       "radiator tiles are schematic. No radiator field layout is implied.",
        "concept_source": "https://doi.org/10.1016/j.actaastro.2019.08.027",
    }, tolerance)
    print(f"Radiator footprint: {area:~.3eP} required, {shown_area.to('m^2'):~.3eP} depicted")


if __name__ == "__main__":
    main()
