"""Spherical occupation cells, in real metres about the 0.4 AU polar tangent origin."""
import math
import numpy as np
from core import pose

def add_field(scene, design):
    layout=design['layout']; bank=design['working_bank']
    radius=bank['standoff_m']; limit=math.radians(layout['cap_half_angle_deg'])
    rings,sectors=12,32
    count=layout['max_one_pole_banks']
    future=design.get('future')
    if future:
        fleet=future['fleet']
        count=fleet['active_bank_capacity']
        limit=math.radians(future['feed']['cap_half_angle_deg'])
        bank=dict(loaded_kg=future['station']['loaded_kg']*12)
        layout=dict(polar_cap_area_m2=fleet['cap_area_m2'])
    meta=dict(subsystem='polar station field',material='area-weighted station inventory',
              function='Select an equal-solid-angle fleet cell. Open scene 0 for one connected station.',
              readiness='FUTURE-TECH' if future else 'BREAKTHROUGH-NEEDED',representation='statistical occupied domain',standoff_m=radius,
              tangent_origin='pole of occupied shell; Sun is at local CAD z = -standoff_m',
              mass_basis='loaded working bank multiplied by represented bank count')
    parent=scene.scene('Active polar field at true scale',dict(meta,id='pole',mass_kg=count*bank['loaded_kg']))
    mat=scene.material('CC')
    scene.doc['materials'][mat]['doubleSided']=True
    for i in range(rings):
        verts=[];normals=[];indices=[]
        for a in range(5):
            t=(i+(a/4)*.98+.01)/rings
            theta=math.acos(1-t*(1-math.cos(limit)))
            for b in range(7):
                phi=2*math.pi*(.01+.98*b/6)/sectors
                n=[math.sin(theta)*math.cos(phi),math.sin(theta)*math.sin(phi),math.cos(theta)]
                normals.append(n);verts.append([radius*n[0],radius*n[1],radius*(n[2]-1)])
        for a in range(4):
            for b in range(6):
                v=a*7+b
                indices.extend([v,v+7,v+8,v,v+8,v+1])
        pts=np.array(verts);centre=(pts.max(0)+pts.min(0))/2;scale=(pts.max(0)-pts.min(0))/2
        norm=np.array(normals)*scale;norm/=np.linalg.norm(norm,axis=1)[:,None]
        attr={'POSITION':scene.access(np.rint((pts-centre)/scale*32767).astype('<i2'),'VEC3',5122,True,bounds=True),
              'NORMAL':scene.access(norm.astype('<f4'),'VEC3',5126)}
        mesh=scene.append('meshes',dict(name=f'Polar sampling band {i+1}',primitives=[dict(
            attributes=attr,material=mat,indices=scene.access(np.array(indices,dtype='<u2'),'SCALAR',5123,vertex=False))]))
        decode=np.diag([*scale,1.]);decode[:3,3]=centre
        weight=count/(rings*sectors)
        scene.instances(parent,f'Spherical band {i+1}',dict(meta,id=f'field-{i+1}',banks_per_sample=weight,
            mass_kg=weight*bank['loaded_kg'],area_m2_per_sample=layout['polar_cap_area_m2']/(rings*sectors)),
            (mesh,decode,len(indices)//3),[pose(rz=j*360/sectors) for j in range(sectors)])
