"""Mirror photographs. The wide plate samples tile centres and compresses solar distance."""
import json
import math
import bpy
from mathutils import Vector
from solar_photo import photosphere
from mirror_lod import whole_tile


def mirror_scene(shot,hardware,work,mesh_object):
    if shot=='bay_closeup':
        hardware()
        # Look along the leading edge at the paired spring cartridges bonded
        # on either side of the 87 mm ridge. The film continues out of frame.
        return Vector((-.0435,-4.96,.0856)),Vector((.36,-.69,-.96)),.15,58,32
    master=whole_tile(work,mesh_object)
    rings=json.loads((work.parents[1]/'exports/rings.json').read_text())
    # Place sampled articles on the released ring midlines. Each representational
    # tile is enlarged uniformly in a reduced-distance solar context.
    radius=20
    serial=0
    for row in rings['rings'][::3]:
        theta=math.radians((row['inner_deg']+row['outer_deg'])/2)
        for j in range(row['sectors']):
            phi=math.radians(row['stagger_deg']+360*j/row['sectors'])
            n=Vector((math.sin(theta)*math.cos(phi),math.sin(theta)*math.sin(phi),math.cos(theta)))
            o=master if serial==0 else bpy.data.objects.new('Hovering tile',master.data)
            if serial: bpy.context.scene.collection.objects.link(o)
            serial+=1
            o.location=n*radius
            o.rotation_euler=(-n).to_track_quat('Z','Y').to_euler()
            # Use the meridional gap to set one common square planform per ring.
            width=min(.83, .76*radius*math.radians(row['outer_deg']-row['inner_deg'])*3)
            o.scale=(width/1000,)*3
    photosphere((0,0,0),4.45)
    cam=Vector((21,-8,5.42))
    center=Vector((0,3.0,3.35))
    return center,(cam-center).normalized(),(cam-center).length,33,18
