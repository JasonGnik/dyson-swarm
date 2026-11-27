"""Build the two Run C indexed envelope assemblies and ledger-derived mass book.

Run with the design venv: python cap_layout.py. For plates: python cap_plates.py.
"""
import json
from math import acos, cos, degrees, pi, radians, sin
from pathlib import Path

import numpy as np
import trimesh
from build123d import Axis, Color, Compound, Edge, Face, Solid, Wire, export_step, import_step

import cap_detail as D
from v4_params import CONST, EXPORTS, P, SHADE, STATITE, ledger

MIRRORS = ledger("calcs/out/01_mirrors.json")
BASE = ledger("calcs/out/03_cases.json")["cases"]["S"]
TRACE = ledger(STATITE["trace_source"])
ALPHA = ledger("calcs/out/alpha_cap_trace.json")
SHADE_CASE = MIRRORS["earth_sunshade"]
LAT = P["planets"]["alpha_cen_latitude_deg"]


def ring_table(trace, baseline):
    edges = trace["cap_ring_cos_colatitude_edges"][::-1]
    weights = trace["local"]["panel_loading_g_m2"]
    if baseline:
        assert np.allclose(edges, BASE["ring_cos_colatitude_edges_rim_to_pole"])
        assert np.allclose(weights, BASE["ring_loading_g_m2_rim_to_pole"])
    dry_limit = TRACE['commissioning']['all_up_dry_ceiling_g_m2']
    rows = []
    for i,(outer,inner,grade) in enumerate(zip(edges,edges[1:],weights)):
        area = 2*pi*(trace["radius_AU"]*CONST["AU_m"])**2*(inner-outer)*trace["active_area_fraction"]
        mass = area*grade/1000
        row = dict(ring=i+1, outer_colat_deg=degrees(acos(outer)), inner_colat_deg=degrees(acos(inner)),
                   outer_cos=outer, inner_cos=inner, supported_loading_g_m2=grade,
                   active_area_m2=area, idealized_segment_count=area/STATITE['side_m']**2,
                   supported_mass_kg=mass, supported_mass_per_panel_kg=grade/1000*STATITE['side_m']**2)
        if baseline:
            row.update(dry_hardware_at_ceiling_kg=area*dry_limit/1000,
                       service_ballast_at_dry_ceiling_kg=area*(grade-dry_limit)/1000)
        rows.append(row)
    return rows


def section_vertex(r, angle, az=0):
    return (r*sin(angle)*cos(az), r*sin(angle)*sin(az), r*cos(angle))


def band_part(r, ring):
    a,b = D.display_bounds(ring)
    ri = r*(1-D.BAND_DEPTH_FRACTION)
    def arc(radius, start, end):
        return Edge.make_three_point_arc(*(section_vertex(radius, t) for t in (start,(start+end)/2,end)))
    edges = [arc(r,a,b), Edge.make_line(section_vertex(r,b), section_vertex(ri,b)),
             arc(ri,b,a), Edge.make_line(section_vertex(ri,a), section_vertex(r,a))]
    return Solid.revolve(Face(Wire(edges)),360,Axis.Z)


def wedge(r, ring):
    a,b = D.display_bounds(ring)
    step = 2*pi/D.AZIMUTH_CELLS
    lo,hi = D.AZIMUTH_SEAM_FRACTION*step/2, step*(1-D.AZIMUTH_SEAM_FRACTION/2)
    # Taper the diagram seam to zero at the central vertex of the polar band.
    pts = [section_vertex(radius,t,u) for radius in (r,r*(1-D.BAND_DEPTH_FRACTION))
           for t in (a,b) for u in (lo,hi)]
    faces = [[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],
             [0,2,6],[0,6,4],[1,5,7],[1,7,3]]
    mesh=trimesh.Trimesh(vertices=pts,faces=faces)
    mesh.update_faces(mesh.nondegenerate_faces())
    mesh.fix_normals()
    assert mesh.is_volume
    return mesh


def assembly(trace, stem, baseline):
    rings=ring_table(trace,baseline)
    grades=[r['supported_loading_g_m2'] for r in rings]
    rad=trace['radius_AU']
    tilt=0 if baseline else 90-LAT
    rotate=trimesh.transformations.rotation_matrix
    # Design Z north, +X chosen mission meridian. glTF uses Y up.
    gltf=rotate(-pi/2,[1,0,0]) @ rotate(radians(tilt),[0,1,0])
    scene=trimesh.Scene(base_frame='Heliocentric origin')
    solids, shells=[],[]
    for ring in rings:
        name=f"R{ring['ring']:02d} {ring['supported_loading_g_m2']:.5f} g per m2"
        rgb=D.grade_color(ring['supported_loading_g_m2'], grades, D.COLOR_STOPS if baseline else D.ALPHA_STOPS)
        part=band_part(rad*D.CAD_MM_PER_AU,ring)
        if tilt: part=part.rotate(Axis.Y,tilt)
        part.label,part.color=name,Color(*(v/255 for v in rgb))
        solids.append(part)
        v,f=part.tessellate(.08,.09)
        mesh=trimesh.Trimesh([tuple(p) for p in v],f)
        mesh.update_faces(mesh.nondegenerate_faces())
        assert mesh.is_volume,name
        shells.append(mesh)
        cell=wedge(rad,ring)
        cell.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(
            name=name,baseColorFactor=(*rgb,255),metallicFactor=.25,roughnessFactor=.55))
        scene.graph.update(frame_to=name,matrix=gltf)
        for j in range(D.AZIMUTH_CELLS):
            node=f"{name} cell {j+1:02d}"
            transform=rotate(j*2*pi/D.AZIMUTH_CELLS,[0,0,1])
            if j==0:
                scene.add_geometry(cell,geom_name=name,node_name=node,parent_node_name=name,transform=transform)
            else:
                scene.graph.update(frame_to=node,frame_from=name,matrix=transform,geometry=name)
    root=Compound(label=stem+' representative band envelopes',children=solids)
    path=EXPORTS/stem
    assert export_step(root,path.with_suffix('.step'))
    trimesh.util.concatenate(shells).export(path.with_suffix('.stl'))
    scene.export(path.with_suffix('.glb'))
    check=import_step(path.with_suffix('.step'))
    assert len(check.solids())==len(rings) and all(c.label.startswith('R') for c in check.children)
    reload=trimesh.load_scene(path.with_suffix('.glb'))
    assert len(reload.geometry)==len(rings) and len(reload.graph.nodes_geometry)==len(rings)*D.AZIMUTH_CELLS
    stl=trimesh.load_mesh(path.with_suffix('.stl'))
    assert stl.is_volume and len(stl.split())==len(rings)
    return dict(assembly=stem,axis_ecliptic_latitude_deg=90-tilt,
                rim_deg=trace['rim_deg'],shell_radius_AU=rad,thrust_N=trace['local']['thrust_N'],
                total_supported_mass_kg=sum(r['supported_mass_kg'] for r in rings),rings_rim_to_pole=rings)


def main():
    base=assembly(TRACE,'cap_layout',True)
    alpha=assembly(ALPHA,'cap_tilted',False)
    assert np.isclose(base['total_supported_mass_kg'],BASE['mass']['value'],rtol=1e-12)
    assert np.isclose(sum(r['active_area_m2'] for r in base['rings_rim_to_pole']),BASE['area']['value'],rtol=1e-12)
    bom=dict(status='UNVERIFIED concept CAD - v4',baseline=base,alpha_variant=alpha,
        sources=['params.yaml','calcs/out/03_cases.json / cases.S','calcs/out/01_mirrors.json',
                 STATITE['trace_source'],'calcs/out/alpha_cap_trace.json'],
        conventions=dict(ring_order='01 rim to 64 pole. Cosine edges from the two trace JSONs are reversed to match their loading vectors.',
            mass='Complete statite supported mass from active aperture area times local grade. Baseline dry hardware and transferable ballast split at the baseline dry ceiling. Actual part masses remain open. Alpha shares no assumed ballast schedule.',
            configuration='Baseline and Alpha are alternatives. Do not add their masses. Sun, shade and guides excluded from cap mass.',
            scale=f'1 AU = {D.CAD_MM_PER_AU:g} mm in STEP and unitless STL, 1 m in GLB. Z up in CAD, Y up in glTF. Alpha meridian selected as +X.',
            depiction=f'64 analytical ring envelope solids per STEP/STL. Each glTF ring has {D.AZIMUTH_CELLS} instances of one schematic wedge. Cell boundaries are indices, not individual slots. Shell radial display thickness {D.BAND_DEPTH_FRACTION:g} radius. Ring seam {D.BAND_SEAM_FRACTION:.0%} of angular bin. Azimuth seam {D.AZIMUTH_SEAM_FRACTION:.1%} of wedge. All mass independent of display volume.',
            sector_proxy=D.PANEL,sector_proxy_status=D.__doc__),
        baseline_segment_count=BASE['element_count'],baseline_active_area_m2=BASE['area']['value'],
        dry_loading_ceiling_g_m2=TRACE['commissioning']['all_up_dry_ceiling_g_m2'],
        physical_segment_side_m=STATITE['side_m'],slot_pitch_m=STATITE['slot_pitch_m'],
        gap_m=BASE['slot_gap']['value'],fill=BASE['fill'])
    (EXPORTS/'cap_v4_bom.json').write_text(json.dumps(bom,indent=2)+'\n')
    print('Validated both STEP, STL and GLB assemblies and baseline ledger closure.')

if __name__=='__main__':
    main()
