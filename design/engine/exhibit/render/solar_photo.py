"""Solar surface and an optically thin coronal envelope in display-space units."""
import math
import random

import bpy
from mathutils import Vector
from photography import ASSETS, Graph, material


def sphere(name, pos, radius, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=144,ring_count=96,radius=radius,location=pos)
    obj=bpy.context.object
    obj.name=name
    for face in obj.data.polygons: face.use_smooth=True
    obj.data.materials.append(mat)
    return obj


def photosphere(pos,radius):
    m=material('Solar granules and active regions')
    g=Graph(m)
    tc=g.node('ShaderNodeTexCoord')
    coord=tc.outputs['Generated']
    activity=g.node('ShaderNodeTexImage')
    activity.image=bpy.data.images.load(str(ASSETS/'solar_activity.jpg'))
    activity.image.colorspace_settings.name='Non-Color'
    g.put(tc.outputs['UV'],activity.inputs[0])
    # Distort the intergranular lanes before evaluating the nearest-cell edge.
    drift=g.node('ShaderNodeTexNoise')
    g.put(coord,drift.inputs[0]); drift.inputs['Scale'].default_value=70
    v=g.vec('ADD',coord,g.vec('MULTIPLY',drift.outputs['Color'],(.009,)*3))
    cells=g.node('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE')
    cells.inputs['Scale'].default_value=255
    g.put(v,cells.inputs[0])
    granules=g.math('MINIMUM',1,g.math('MULTIPLY',cells.outputs['Distance'],8))
    fine=g.noise(coord,450,2)
    pattern=g.math('ADD',g.math('MULTIPLY',activity.outputs[0],.37),
                   g.math('ADD',g.math('MULTIPLY',granules,.28),g.math('MULTIPLY',fine,.21)))
    color=g.ramp(pattern,[(.04,(.36,.032,.002)),(.27,(.72,.12,.008)),(.49,(1.38,.45,.065)),(.76,(2.65,1.37,.44)),(.91,(3.5,2.25,1.14))])
    geom=g.node('ShaderNodeNewGeometry')
    mu=g.math('ABSOLUTE',g.vec('DOT_PRODUCT',geom.outputs['Normal'],geom.outputs['Incoming'],'Value'))
    limb=g.math('ADD',.30,g.math('MULTIPLY',mu,.70))
    # Compact spot groups have a dark umbra and a softer penumbral transition.
    surface=g.vec('SUBTRACT',coord,(.5,)*3)
    distortion=g.noise(coord,115,3,.7)
    density=0
    rng=random.Random(16)
    for lon,lat,size in [(-2.1,.16,.024),(-1.24,-.20,.015),(-2.9,-.32,.020),(.4,.36,.020)]:
        for j in range(4):
            a=lon+.043*j
            b=lat+.030*math.sin(j*1.34)
            seed=(.5*math.cos(a)*math.cos(b),.5*math.sin(a)*math.cos(b),.5*math.sin(b))
            distance=g.vec('DISTANCE',surface,seed,'Value')
            warped=g.math('ADD',distance,g.math('MULTIPLY',distortion,.007))
            scale=size*(1 if j==0 else rng.uniform(.34,.65))
            fade=g.ramp(warped,[(scale*.45,(.86,)*3),(scale*.68,(.65,)*3),(scale,(.23,)*3),(scale*1.19,(0,)*3)])
            density=g.math('MAXIMUM',density,fade)
    limb=g.math('MULTIPLY',limb,g.math('SUBTRACT',1,density))
    em=g.node('ShaderNodeEmission')
    g.put(color,em.inputs[0]);g.put(limb,em.inputs[1])
    g.put(em.outputs[0],g.tree.nodes['Material Output'].inputs['Surface'])
    star=sphere('Granulated photosphere',pos,radius,m)
    star.visible_shadow=False
    m.cycles.emission_sampling='NONE'
    star.rotation_euler=(.24,-.29,1.3)
    m=material('Coronal plasma • radial emissivity');g=Graph(m)
    g.tree.nodes.remove(g.tree.nodes['Principled BSDF'])
    p=g.vec('SUBTRACT',g.node('ShaderNodeTexCoord').outputs['Generated'],(.5,)*3)
    radial=g.node('ShaderNodeVectorMath',operation='LENGTH');g.put(p,radial.inputs[0])
    d=g.math('MAXIMUM',0,g.math('SUBTRACT',radial.outputs['Value'],1/3))
    loc=g.node('ShaderNodeVectorMath',operation='NORMALIZE');g.put(p,loc.inputs[0])
    streamer=g.noise(loc.outputs[0],7.2,4,.6)
    fall=g.math('EXPONENT',g.math('MULTIPLY',d,-42),0)
    field=g.math('MULTIPLY',fall,g.math('POWER',streamer,3))
    vol=g.node('ShaderNodeVolumePrincipled')
    vol.inputs['Density'].default_value=0
    vol.inputs['Emission Color'].default_value=(1,.41,.12,1)
    g.put(g.math('MULTIPLY',field,3.7/radius),vol.inputs['Emission Strength'])
    g.put(vol.outputs[0],g.tree.nodes['Material Output'].inputs['Volume'])
    shell=sphere('Coronal envelope',pos,radius*1.5,m)
    shell.visible_shadow=False
