"""Use Blender -b --factory-startup -t 2 --python-exit-code 1 -P render.py -- deployed|exploded|joint."""
from pathlib import Path
import sys
import json
from mathutils import Vector
import bpy
from bpy_extras.object_utils import world_to_camera_view

label=sys.argv[sys.argv.index("--")+1]; work=Path("/tmp/dyson_satcad")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(work/f"{label}.glb"),loglevel=3)
scene=bpy.context.scene
if label in ("deployed","exploded"):
    for mat in bpy.data.materials:
        if mat.name.startswith("cells"):
            tree=mat.node_tree
            # Small witness grid printed onto the face material at drawing scale.
            # Coordinates come from the spacecraft frame. No actual optical area is changed.
            tex=tree.nodes.new("ShaderNodeTexCoord")
            sep=tree.nodes.new("ShaderNodeSeparateXYZ");tree.links.new(tex.outputs["Object"],sep.inputs[0])
            stripes=[]
            for dim,mult in (("X",1.60),("Y",1.60)):
                a=tree.nodes.new("ShaderNodeMath");a.operation="MULTIPLY";a.inputs[1].default_value=mult;tree.links.new(sep.outputs[dim],a.inputs[0])
                f=tree.nodes.new("ShaderNodeMath");f.operation="FRACT";tree.links.new(a.outputs[0],f.inputs[0])
                k=tree.nodes.new("ShaderNodeMath");k.operation="LESS_THAN";k.inputs[1].default_value=.024;tree.links.new(f.outputs[0],k.inputs[0]);stripes.append(k)
            union=tree.nodes.new("ShaderNodeMath");union.operation="MAXIMUM"
            for i,k in enumerate(stripes):tree.links.new(k.outputs[0],union.inputs[i])
            mix=tree.nodes.new("ShaderNodeMixRGB");mix.inputs[1].default_value=(.028,.09,.215,1);mix.inputs[2].default_value=(.22,.34,.45,1)
            tree.links.new(union.outputs[0],mix.inputs[0]);tree.links.new(mix.outputs[0],tree.nodes.get("Principled BSDF").inputs["Base Color"])
points=[ob.matrix_world@Vector(p) for ob in scene.objects if ob.type=="MESH" for p in ob.bound_box]
direction=Vector((.50,-1.10,.84) if label in ("deployed","exploded") else (.72,-1.50,.78)).normalized()
rot=(-direction).to_track_quat("-Z","Y")
ex,ey,ez=(rot@Vector(v) for v in ((1,0,0),(0,1,0),(0,0,1)))
limits=[(min(p.dot(a) for p in points),max(p.dot(a) for p in points)) for a in (ex,ey,ez)]
cent=sum((a*((l+h)/2) for a,(l,h) in zip((ex,ey,ez),limits)),Vector())
width,height=1600,960
span=max(limits[0][1]-limits[0][0],(limits[1][1]-limits[1][0])*width/height)*1.14
bpy.ops.object.camera_add(location=cent+direction*span*1.8);cam=bpy.context.object
cam.rotation_euler=rot.to_euler();cam.data.type="ORTHO";cam.data.ortho_scale=span;cam.data.clip_start=span*1e-4;cam.data.clip_end=span*5;scene.camera=cam
for name,offset,intensity,sz,tint in [("key",(-.65,-.5,1.4),21,.8,(1,.89,.77)),("fill",(.3,-1,-.2),11,1.2,(.82,.89,1)),("rim",(.6,1,.55),32,.72,(.80,.89,1))]:
    bpy.ops.object.light_add(type="AREA",location=cent+Vector(offset)*span);ob=bpy.context.object;ob.name=name
    ob.rotation_euler=(-Vector(offset)).to_track_quat("-Z","Y").to_euler();ob.data.energy=intensity*span**2;ob.data.shape="DISK";ob.data.size=sz*span;ob.data.color=tint
bpy.ops.object.light_add(type="SUN",location=cent+Vector((-.65,-.7,1.6))*span)
sun=bpy.context.object;sun.rotation_euler=Vector((.65,.7,-1.6)).to_track_quat("-Z","Y").to_euler();sun.data.energy=1.7;sun.data.angle=.012
for mat in bpy.data.materials:
    if mat.use_nodes and mat.name in ("foil","CFRP","engine"):
        tr=mat.node_tree;bs=tr.nodes.get("Principled BSDF");noise=tr.nodes.new("ShaderNodeTexNoise");noise.inputs["Scale"].default_value=76 if mat.name=="foil" else 160
        bump=tr.nodes.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.18;bump.inputs["Distance"].default_value=.002;tr.links.new(noise.outputs["Fac"],bump.inputs["Height"]);tr.links.new(bump.outputs[0],bs.inputs["Normal"])
scene.world=bpy.data.worlds.new("Studio");scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(.54,.65,.77,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=.48
scene.render.engine="CYCLES";scene.cycles.device="CPU";scene.cycles.samples=24 if label=="deployed" else 12;scene.cycles.use_denoising=True
scene.cycles.adaptive_threshold=.08;scene.cycles.max_bounces=3;scene.render.threads_mode="FIXED";scene.render.threads=2
scene.render.resolution_x=width;scene.render.resolution_y=height;scene.render.resolution_percentage=100;scene.render.film_transparent=True
scene.view_settings.view_transform="AgX";scene.render.filepath=str(work/f"{label}-raw.png")
bpy.context.view_layer.update()
anchors=[(-17,-4,.1),(0,8,2.5),(29.5,9.8,0),(0,0,5),(12.5,7,1.5)] if label!="joint" else [(0,0,.050),(.040,0,0),(-.049,0,0),(0,0,-.022)]
if label=="exploded":anchors=[(-21,-6.2,.75),(0,15,2.5),(36,13,1.05),(0,0,8.6),(16.3,9.2,2.15)]
def pixel(p):
    v=world_to_camera_view(scene,cam,Vector(p));return [width*v.x,height*(1-v.y)]
(work/f"{label}-project.json").write_text(json.dumps([pixel(p) for p in anchors]))
bpy.ops.render.render(write_still=True)
