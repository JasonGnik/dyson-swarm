"""Generate Case S STEP/STL (mm), glTF (m), BOM and optional render inputs.

Run with the design Python: panel_v4.py --stage /tmp/case-s-panel
Render using Blender -b --factory-startup -t 3 -P panel_blender.py -- STAGE
Compose with the design Python: panel_blender.py --compose STAGE
"""
import argparse
from collections import Counter, defaultdict
import json
from math import pi
from pathlib import Path
import numpy as np
import trimesh
from build123d import Compound, export_step
import panel_detail as d
from v4_params import EXPORTS, V4, STATITE, P


def checkpoint(message):
    from datetime import datetime
    with (V4/"STATUS.md").open("a") as f:
        f.write(f"- {datetime.now().astimezone().isoformat(timespec='seconds')} P / {message}\n")


def tessellate(model):
    for part in model.parts:
        if part.mesh is None:
            verts,faces=part.shape.tessellate(.009,.27)
            part.mesh=trimesh.Trimesh([tuple(v) for v in verts],faces)


def step(parts,title,path):
    groups=defaultdict(list)
    for p in parts:
        if p.shape is None:continue
        solid=p.shape.scale(1000)
        solid.label,solid.color=p.name,p.shape.color
        groups[p.group].append(solid)
    root=Compound(label=title,children=[Compound(label=k,children=v) for k,v in groups.items()])
    if not export_step(root,path):raise RuntimeError(f"Failed to export {path}")


def glb(parts,path):
    scene=trimesh.Scene()
    groups=defaultdict(list)
    for p in parts:groups[p.group,p.material].append(p.mesh)
    for (group,mat),meshes in groups.items():
        mesh=trimesh.util.concatenate(meshes)
        color,metal,rough=d.MATERIALS[mat]
        material=trimesh.visual.material.PBRMaterial(name=mat,baseColorFactor=(*d.srgb_linear(color),1.),
                                                      metallicFactor=metal,roughnessFactor=rough)
        mesh.visual=trimesh.visual.TextureVisuals(material=material)
        mesh.apply_transform(trimesh.transformations.rotation_matrix(-pi/2,(1,0,0)))
        name=f"{group} | {mat}"
        scene.add_geometry(mesh,geom_name=name,node_name=name)
    scene.export(path)


def bom(model,areas):
    opt=d.OPTICS; commissioning=d.COMMISSIONING
    support=d.TRACE["local"]["panel_loading_g_m2_min_mean_max"]
    rows=commissioning["schedule"]
    scale=d.AREA/1000
    bare=float(np.mean(rows[0]["local"]["equilibrium_loading_g_m2"]))
    grade_unit=d.SPLIT["film"]*1000/np.dot(areas,d.GRADE_RATIOS)
    counts=Counter((p.group,p.name,p.material,p.shape is not None) for p in model.parts)
    return dict(status="UNVERIFIED concept CAD - v4",configuration="Case S / polar shell / mean service segment",
        sources={"hardware_and_optics":"params.yaml / statite, cad.mirror, industry",
                 "mass_and_control":"calcs/out/01_mirrors.json / statite","deployment":STATITE["trace_source"]},
        units={"STEP":"mm","STL":"mm; independent component shells","GLB":"m; +Y up"},
        geometry={"side_m":d.SIDE,"pitch_m":STATITE['slot_pitch_m'],"slot_gap_m":opt["slot_gap"]["value"],
                  "shell_radius_AU":d.TRACE["radius_AU"],"colatitude_deg":[d.TRACE['axial_hole_deg'],d.TRACE['rim_deg']],
                  "rings":d.TRACE["cap_ring_bins"],"nominal_area_m2":d.AREA,"deployed_slope_RMS_mrad_per_axis":d.TRACE["slope_sigma_mrad"],
                  "pointing_RMS_mrad_per_axis":d.TRACE["pointing_sigma_mrad"],"fixed_film_net_planform_m2":sum(areas),
                  "illustrative_edge_sag_m":d.SAG,"hub_width_m":d.HUB,"hub_depth_m":d.DEPTH},
        display_markings=d.markings(),mean_supported_mass_kg=d.MEAN,mean_loading_g_m2=opt["areal_density"]["value"],
        ring_loading_range_g_m2=[x["value"] for x in opt["areal_density_range"]],
        mass_basis="Six illustrative allocations independent of the display solids. Fixed film includes bonded tapes; frame includes stays and empty transfer rack; hub includes capture and reels; controls include radial coating and actuators; vanes include their foil and frames; removable ballast includes cassette carriers.",
        mass_items=[dict(item=k,mass_kg=v) for k,v in d.SPLIT.items()],
        dry_ceiling_kg=d.DRY,dry_loading_ceiling_g_m2=commissioning["all_up_dry_ceiling_g_m2"],
        dry_margin_kg=0,mean_removable_ballast_per_cassette_kg=d.SPLIT["ballast"]/len(d.POD_X),
        bare_sun_support_g_m2=bare,half_occupancy_support_range_g_m2=[fn(rows[5]["local"]["equilibrium_loading_g_m2"]) for fn in (min,max)],
        full_ballast_bare_sun_support_fraction=[bare/support[2],bare/support[0]],
        film={"grade_mean_basis":"Illustrative fixed-film effective laminate plus reinforcement allowance, normalized over actual fixed-film planform. Ring loading applies to the complete segment.",
              "zones":[dict(grade=k,net_area_m2=a,illustrative_g_m2=grade_unit*ratio) for k,a,ratio in zip(d.GRADES,areas,d.GRADE_RATIOS)],
              "all_mass_as_film_equivalent_um":opt["areal_density"]["value"]*1000/d.CAD["film_density_kg_m3"],
              "reference_density_kg_m3":d.CAD["film_density_kg_m3"],"display_thickness_m":d.FILM,
              "display_equivalent_thickness_factor":d.FILM*1e6/(opt["areal_density"]["value"]*1000/d.CAD['film_density_kg_m3']),
              "ripstop_visual_width_m":.96,"ripstop_pitch_m":25,"detail_note":"Tapes, cords, boom walls and wrinkles are representative. Their flight sections are unsized."},
        controls={"steering_area_m2":opt["vane_area"]["value"],"vane_count":d.VANES,"leaf_span_m":d.VANE_SPAN,
                  "leaf_chord_m":d.VANE_CHORD,"neutral_area_per_vane_m2":d.VANE_SPAN*d.VANE_CHORD,
                  "stop_deg_plus_minus":d.TILT,"pictured_command_deg":d.SWING,"independent_equivalent_trim_m2_plus_minus":opt["trim_equivalent_area_plus_minus"]["value"],
                  "assumed_force_coefficient_excursion_plus_minus":d.TRIM_CONTRAST,"illustrative_total_patch_area_m2":d.VANES*d.TRIM_SPAN*d.TRIM_CHORD,
                  "status":"Physical contrast, glint, dynamic gap clearance, actuator authority and stability require verification."},
        states={"light_insertion":"Dry ceiling, empty cassette bays; isolated hover requires trim or initial ballast.", "service":"Mean fully occupied case; use local ring target for flight."},
        schedule_ring_order=commissioning["ring_order"],
        stage_schedule=[dict(slot_occupancy=row["fraction_of_final_slots"],optical_fill=row["optical_fill"],
                             supported_kg_rim_to_pole=[x*scale for x in row["local"]["equilibrium_loading_g_m2"]],
                             ballast_kg_rim_to_pole=[x*scale for x in row["local"]["required_ballast_g_m2"]]) for row in rows],
        life_requirement_yr=P["industry"]["mirror_life_yr"],net_recovery_requirement=P["industry"]["retired_panel_recycle_fraction"],
        qualification="hardware & recovery BLOCKING OPEN. Servicer and sweep envelope are diagram hardware only; excluded from flight exports and mass.",
        inventory=[dict(group=k[0],part=k[1],material=k[2],in_step=k[3],count=v) for k,v in counts.items()])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage",type=Path)
    args=parser.parse_args()
    model,areas=d.assembly()
    data=bom(model,areas)
    assert abs(sum(d.SPLIT.values())-d.MEAN)<1e-8
    assert abs(d.VANES*d.VANE_SPAN*d.VANE_CHORD-d.OPTICS["vane_area"]["value"])<1e-8
    groups={"Bus","Wheels","RCS","Spools","Canisters","Patch antennas","Avionics","Trackers","PV","Antenna","Dock","Ballast rack","Metrology","Sun sensors"}
    hubs=[p for p in model.parts if p.group in groups or p.group.startswith("Ballast cassette")]
    print("Exporting named assemblies",flush=True)
    step(hubs,"Case S | avionics and reversible ballast transfer",EXPORTS/"panel_hub_v4.step")
    step(model.parts,"Case S | deployed Sun-facing statite",EXPORTS/"panel_v4.step")
    tessellate(model)
    glb(model.parts,EXPORTS/"panel_v4.glb")
    stl=trimesh.util.concatenate([p.mesh for p in model.parts])
    stl.apply_scale(1000);stl.export(EXPORTS/"panel_v4.stl")
    (EXPORTS/"panel_v4_bom.json").write_text(json.dumps(data,indent=2)+"\n")
    checkpoint("CAD and mass ledger written. panel_detail.py, panel_v4.py, exports/panel_{v4.step,v4.stl,v4.glb,hub_v4.step,v4_bom.json}.")
    if args.stage:
        args.stage.mkdir(exist_ok=True,parents=True)
        local=d.Model()
        for k in range(4):d.boom(local,k,"root")
        tessellate(local);glb(hubs+local.parts,args.stage/"hub.glb")
        local=d.Model();d.servicer(local);tessellate(local);glb(local.parts,args.stage/"tug.glb")
        local=d.Model();d.optics(local,0,True);tessellate(local);glb(local.parts,args.stage/"vane.glb")
        checkpoint("Prepared true-scale hub roots, service vehicle and vane limit geometry in scratch for panel_blender.py.")

if __name__=="__main__":main()
