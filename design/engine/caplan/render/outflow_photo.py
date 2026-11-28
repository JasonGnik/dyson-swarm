"""Active optical relay and planetary-control photographs using the Run D scenes."""
import math
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from photography import ASSETS, Graph, fitted, material

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'exhibit/render'))
from solar_photo import photosphere, sphere


def plume():
    radius=1.65
    height=2.8
    halfwidth=.67
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,radius+height/2))
    obj=bpy.context.object;obj.name='Emitting polar plasma';obj.dimensions=(2*halfwidth,2*halfwidth,height)
    mat=material('Stratified optically thin polar exhaust')
    obj.data.materials.append(mat)
    g=Graph(mat);g.tree.nodes.remove(g.tree.nodes['Principled BSDF'])
    uv=g.node('ShaderNodeTexCoord').outputs['Generated']
    xyz=g.node('ShaderNodeSeparateXYZ');g.put(uv,xyz.inputs[0])
    z=xyz.outputs['Z']
    p=g.vec('SUBTRACT',uv,(.5,.5,0))
    xy=g.vec('MULTIPLY',p,(1,1,0))
    spread=g.math('ADD',.058,g.math('MULTIPLY',z,.40))
    spread=g.vec('DIVIDE',xy,g.vec('ADD',spread,(0,0,.001)))
    radius_node=g.node('ShaderNodeVectorMath',operation='LENGTH');g.put(spread,radius_node.inputs[0])
    rim=g.noise(g.vec('ADD',g.vec('MULTIPLY',spread,(3,3,0)),g.vec('MULTIPLY',p,(0,0,9))),1.7,3,.65)
    profile=g.math('MAXIMUM',0,g.math('SUBTRACT',1.23,g.math('ADD',radius_node.outputs['Value'],g.math('MULTIPLY',rim,.46))))
    knots=g.noise(g.vec('ADD',spread,g.vec('MULTIPLY',p,(0,0,2.0))),7,3,.6)
    radial=g.math('MULTIPLY',profile,g.math('POWER',knots,3.6))
    fade=g.math('POWER',g.math('SUBTRACT',1,z),2.8)
    volume=g.node('ShaderNodeVolumePrincipled')
    volume.inputs['Density'].default_value=0
    g.put(g.ramp(z,[(0,(1,.74,.48)),(.09,(.63,.75,.95)),(.33,(.32,.53,1)),(1,(.29,.32,.60))]), volume.inputs['Emission Color'])
    g.put(g.math('MULTIPLY',g.math('MULTIPLY',radial,fade),130),volume.inputs['Emission Strength'])
    g.put(volume.outputs[0],g.tree.nodes['Material Output'].inputs['Volume'])


def beams(paths):
    # Faint visible surrogate for infrared, attenuating along each path.
    m=material('Path radiance');g=Graph(m)
    emission=g.node('ShaderNodeEmission')
    emission.inputs[0].default_value=(.35,.54,.70,1)
    emission.inputs[1].default_value=.38
    g.put(emission.outputs[0],g.tree.nodes['Material Output'].inputs[0])
    curve=bpy.data.curves.new('Sampled relay paths','CURVE');curve.dimensions='3D'
    curve.bevel_depth=.0012;curve.bevel_resolution=1
    for a,b in paths:
        s=curve.splines.new('POLY');s.points.add(1)
        for pt,p,r in zip(s.points,(a,b),(.4,1)):
            pt.co=(*p,1);pt.radius=r
    o=bpy.data.objects.new(curve.name,curve);bpy.context.scene.collection.objects.link(o);curve.materials.append(m)


def outflow(hardware):
    hardware('station_or_receiver')
    scene=bpy.context.scene
    masters=bpy.data.collections.new('Released four metre relay')
    for ob in list(scene.objects):
        masters.objects.link(ob);scene.collection.objects.unlink(ob)
    pole=Vector((0,0,1.65))
    photosphere((0,0,0),1.65)
    plume()
    rng=random.Random(2801)
    paths=[]
    positions=[(2.05,-2.35,1.60),(-1.94,-1.74,1.17)]
    for i in range(57):
        a=rng.uniform(0,math.tau);r=rng.uniform(2.1,4.0)
        positions.append((r*math.cos(a),r*math.sin(a),rng.uniform(.48,1.42)))
    for i,pos in enumerate(positions):
        loc=Vector(pos)
        relay=bpy.data.objects.new('Sampled polar relay',None)
        relay.instance_type='COLLECTION';relay.instance_collection=masters
        scene.collection.objects.link(relay);relay.location=loc
        relay.rotation_euler=(pole-loc).to_track_quat('Z','Y').to_euler()
        relay.scale=(.17 if i==0 else .065 if i==1 else .019,)*3
        if i<2 or i%5==0:paths.append((loc,pole))
    beams(paths)
    return Vector((0,0,1.12)),Vector((.15,-1,.18)),12.0,40,-17


def active_scene(shot,hardware):
    if shot=='outflow_engine':return outflow(hardware)
    hardware()
    scene=bpy.context.scene
    bounds=[o.matrix_world@Vector(c) for o in scene.objects if o.type=='MESH' for c in o.bound_box]
    directions={'station_or_receiver':(.50,-1.1,.76),'planet_control':(.62,-1,-.70),'comet_shepherd':(.83,-.98,.63)}
    roll={'station_or_receiver':-18,'planet_control':16,'comet_shepherd':-25}[shot]
    center,eye,dist,lens,roll=fitted(bounds,directions[shot],roll,.90,53)
    q=(-eye).to_track_quat('-Z','Y')
    right,up=q@Vector((1,0,0)),q@Vector((0,1,0))
    if shot=='station_or_receiver':
        # The Sun subtends about 2.7 degrees from the relay shell.
        # A raking solar reflection across the optic shows the curvature of
        # the individual sectors. The source is just outside this lens field.
        pos=center+Vector((-.47,1.07,.97)).normalized()*dist*11
        photosphere(pos,dist*.256)
    if shot=='planet_control':
        center+=right*dist*.06
        pos=center-eye*dist*2.8+right*dist*.61-up*dist*.52
        m=material('Jovian belts and zones');g=Graph(m)
        tex=g.node('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(ASSETS/'jupiter.jpg'))
        bs=g.tree.nodes['Principled BSDF'];g.put(tex.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.94
        j=sphere('Jupiter',pos,dist*.98,m);j.rotation_euler=(.22,-.33,2.58)
    if shot=='comet_shepherd':
        center+=right*dist*.05
        # Deep Impact's Tempel 1 frame supplies a distant nucleus and its
        # measured limb. Only camera rays see the background photographic card.
        side=dist*1.52
        pos=center-eye*dist*2.9+right*dist*.56-up*dist*.085
        bpy.ops.mesh.primitive_plane_add(size=side,location=pos)
        obj=bpy.context.object;obj.name='Tempel 1 · Deep Impact PIA02127'
        obj.rotation_euler=eye.to_track_quat('Z','Y').to_euler()
        obj.visible_shadow=False;obj.visible_diffuse=False;obj.visible_glossy=False
        m=material('Tempel 1 context');obj.data.materials.append(m);g=Graph(m)
        tex=g.node('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(str(Path(__file__).with_name('PIA02127.jpg')))
        emission=g.node('ShaderNodeEmission');emission.inputs[1].default_value=.85
        g.put(g.vec('MULTIPLY',tex.outputs[0],(1,.95,.88)),emission.inputs[0])
        mask=g.math('MINIMUM',1,g.math('MULTIPLY',tex.outputs[0],480))
        mix=g.node('ShaderNodeMixShader');g.put(mask,mix.inputs[0])
        g.put(g.node('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
        g.put(emission.outputs[0],mix.inputs[2]);g.put(mix.outputs[0],g.tree.nodes['Material Output'].inputs[0])
    return center,eye,dist,lens,roll
