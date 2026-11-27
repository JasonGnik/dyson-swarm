"""Build a deployed lifting-mirror element and report its film mass budget."""

from cad_common import (BACKGROUND, HERE, TEXT, component, configure_view, draw,
                        export, length_inputs, plt, tube)
from build123d import Box, Pos, Rot
from common import P, Q_, read_output

FILM = "#a0c7df"
CORD = "#efa861"
HUB = "#ebbb76"
PV = "#263e80"
VANE = "#df8d42"


def build(d):
    half = d["film_side"] / 2
    gap = d["assembly_clearance"]
    cord = d["edge_cord_diameter"]
    hub = d["hub_width"]
    film_z = d["visual_film_thickness"] / 2
    hub_z = film_z + gap + d["hub_depth"] / 2
    pv_z = hub_z + d["hub_depth"] / 2 + gap + d["pv_thickness"] / 2
    parts = [
        component(Box(d["film_side"], d["film_side"], 2 * film_z), "Reflective film", FILM),
        component(Pos(0, 0, hub_z) * Box(hub, hub, d["hub_depth"]), "Avionics hub", HUB),
        component(Pos(0, 0, pv_z) * Box(d["pv_side"], d["pv_side"], d["pv_thickness"]),
                  "Electronics PV patch", PV),
    ]
    for index in range(4):
        rotation = Rot(0, 0, index * 90)
        x = half + gap + cord / 2
        parts.append(component(rotation * tube((x, -half, 0), (x, half, 0), cord),
                               f"Perimeter tension cord {index + 1}", CORD))
        x += cord / 2 + gap + d["vane_length"] / 2
        vane = Box(d["vane_length"], d["vane_width"], d["vane_thickness"])
        parts.append(component(rotation * Pos(x, 0, 0) * vane,
                               f"Reflectivity-control tip vane {index + 1}", VANE))
    return parts


def render(parts, d, thickness, mass, tolerance):
    fig = plt.figure(figsize=(13, 7), facecolor=BACKGROUND)
    fig.text(0.055, 0.91, "Solar lifting mirror", color="white", fontsize=27, weight="bold")
    fig.text(0.055, 0.86, "Deployed aperture and sun-facing avionics", color=TEXT, fontsize=13)
    overview = fig.add_axes([0.06, 0.16, 0.54, 0.65], projection="3d",
                            facecolor=BACKGROUND, computed_zorder=False)
    extent = d["film_side"] / 2 + d["vane_length"]
    span = extent * 1.22
    half = d["film_side"] / 2
    draw(overview, parts, "m", tolerance, [1, 3, 4] + [2] * (len(parts) - 3))
    configure_view(overview, [(-span, span)] * 3, 90, -90, zoom=1.30)
    y = -extent * 1.10
    overview.plot([-half, half], [y, y], [0, 0], color=TEXT, marker="|", zorder=5)
    overview.text(0, y - span * 0.08, 0, f'{d["film_side"]:g} m', color=TEXT, ha="center")
    overview.text(0, extent * 1.07, 0, "Tip vane", color=TEXT, ha="center")
    overview.text(half * 0.97, half * 0.45, 0, "Edge cord", color=BACKGROUND,
                  ha="right", zorder=5)
    detail = fig.add_axes([0.62, 0.32, 0.32, 0.40], projection="3d",
                          facecolor=BACKGROUND, computed_zorder=False)
    detail_span = d["hub_width"] * 0.75
    draw(detail, parts[1:3], "m", tolerance, [1, 2])
    configure_view(detail, [(-detail_span, detail_span)] * 3, 34, -52, zoom=1.20)
    fig.text(0.78, 0.32, f'Hub detail  •  {d["hub_width"]:g} m wide\n'
             f'PV patch  •  {d["pv_side"]:.3f} m square', ha="center", color=TEXT, fontsize=12)
    fig.text(0.055, 0.105,
             f"Film budget {mass.m_as('kg'):,.0f} kg  •  "
             f"Equivalent physical thickness {thickness.m_as('um'):.2f} µm  •  "
             f'CAD thickness {d["visual_film_thickness"]:g} m',
             color=TEXT, fontsize=11)
    fig.savefig(HERE / "mirror_render.png", dpi=160)
    plt.close(fig)


def main():
    baseline = P["lifting_mirror"]
    settings = P["cad"]["mirror"]
    dims = length_inputs(settings, "m")
    dims["film_side"] = Q_(baseline["side_m"], "m")
    dims["pv_side"] = read_output("01_mirrors")["lifting"]["pv_area"] ** 0.5
    area = dims["film_side"] ** 2
    loading = Q_(baseline["areal_density_g_m2"], "g/m^2")
    mass = (area * loading).to("kg")
    density = Q_(settings["film_density_kg_m3"], "kg/m^3")
    thickness = (loading / density).to("um")
    tolerance = dims["edge_cord_diameter"].m_as("mm") / 50
    parts = build({name: value.m_as("mm") for name, value in dims.items()})
    render(parts, {name: value.m_as("m") for name, value in dims.items()},
           thickness, mass, tolerance)
    export("mirror", parts, {
        "dimensions_m": {name: value.m_as("m") for name, value in dims.items()},
        "film_area_m2": area.m_as("m^2"),
        "film_areal_density_g_m2": loading.m_as("g/m^2"),
        "film_mass_kg": mass.magnitude,
        "film_true_equivalent_thickness_um": thickness.magnitude,
        "assumed_film_density_kg_m3": density.magnitude,
        "assumptions": "UNVERIFIED film density and CAD hardware envelopes. The full baseline "
                       "areal-density allowance is assigned to film for this estimate. "
                       "Hardware masses and flight-ready laminate thickness are undetermined. "
                       "Small assembly gaps keep the exported component shells distinct.",
    }, tolerance)
    print(f"Film: {mass:~P}, equivalent thickness {thickness:~P}")


if __name__ == "__main__":
    main()
