"""Optical face proxy. ILLUSTRATIVE concept detail, not sized by calcs.

Distances in this generator are fractions of one segment side unless explicitly
taken from the metre-valued PANEL dimensions. Fixed-film bays leave actual
openings for nominal hinge sweep. The small physical hinge clearances, sail
deployment and cable tension are unresolved.
"""
import math
from collections import defaultdict
import bpy
from mathutils import Vector
from cap_detail import PANEL as D

def build_panel(cfg, scene):
    s=cfg['side_m']
    def material(name,color,metal,rough,texture=False):
        m=bpy.data.materials.new(name)
        m.use_nodes=True
        tree=m.node_tree
        sh=tree.nodes.get('Principled BSDF')
        sh.inputs['Base Color'].default_value=(*color,1)
        sh.inputs['Metallic'].default_value=metal
        sh.inputs['Roughness'].default_value=rough
        if texture:
            noise=tree.nodes.new('ShaderNodeTexNoise')
            coord=tree.nodes.new('ShaderNodeTexCoord')
            vec=tree.nodes.new('ShaderNodeVectorMath')
            vec.operation='MULTIPLY'
            vec.inputs[1].default_value=(4,1.2,.4)
            tree.links.new(coord.outputs['Object'],vec.inputs[0])
            tree.links.new(vec.outputs[0],noise.inputs[0])
            noise.inputs['Scale'].default_value=11
            tint=tree.nodes.new('ShaderNodeValToRGB')
            tint.color_ramp.elements[0].position=.25
            tint.color_ramp.elements[0].color=(*[v*.20 for v in color],1)
            tint.color_ramp.elements[1].position=.74
            tint.color_ramp.elements[1].color=(*color,1)
            tree.links.new(noise.outputs['Fac'],tint.inputs['Fac'])
            tree.links.new(tint.outputs['Color'],sh.inputs['Base Color'])
            bump=tree.nodes.new('ShaderNodeBump')
            bump.inputs['Distance'].default_value=.0022
            bump.inputs['Strength'].default_value=.34
            tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
            tree.links.new(bump.outputs[0],sh.inputs['Normal'])
        return m

    film=[material('Aluminized bay '+str(j),c,.83,.28,True) for j,c in enumerate(
        [(.46,.55,.63),(.44,.53,.62),(.51,.56,.61),(.45,.53,.57)])]
    tape=material('Edge doubler and bonded tape',(.24,.10,.035),.44,.42)
    rail=material('Carbon rail',(.028,.047,.067),.62,.36)
    steel=material('Clevis and captive pins',(.51,.64,.7),.70,.28)
    gold=material('MLI and insulated conductor',(.72,.34,.056),.48,.40)
    vane=material('Movable reflector',(.25,.52,.69),.75,.23,True)
    control=material('Control package cover',(.03,.11,.18),.50,.33)
    batches=defaultdict(lambda:([],[]))

    def cuboid(mat,center,x,y,z):
        v,f=batches[mat]
        n=len(v)
        c=Vector(center)
        for i,j,k in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]:
            v.append(c+(i*Vector(x)+j*Vector(y)+k*Vector(z))/2)
        for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
            f.append([n+p for p in face])

    def box(mat,center,dims):
        a,b,c=dims
        cuboid(mat,center,(a,0,0),(0,b,0),(0,0,c))

    def strut(mat,a,b,w,h):
        delta=Vector(b)-Vector(a)
        side=Vector((-delta.y,delta.x,0)).normalized()
        up=delta.normalized().cross(side)
        cuboid(mat,(Vector(a)+Vector(b))/2,delta,side*w,up*h)

    # Infra-aperture cutouts replace fixed film. Four independent centered hinges.
    length=D['vane_length_fraction']
    width=cfg['vane_area_fraction']/4/length
    off=D['vane_offset_fraction']
    pitch=1/D['grid']
    for i in range(D['grid']):
        for j in range(D['grid']):
            x,y=(i+.5)*pitch-.5,(j+.5)*pitch-.5
            if ((abs(x)<length/2 and abs(abs(y)-off)<width/2) or
                (abs(y)<length/2 and abs(abs(x)-off)<width/2)): continue
            box(film[(i//2+3*(j//2))%4],(x,y,0),(pitch,pitch,D['film_depth_m']/s))
            box(tape,(x,y+pitch/2-D['seam_m']/s/2,.00025),(pitch,D['seam_m']/s,.00015))
            box(rail,(x+pitch/2-D['seam_m']/s/2,y,.00025),(D['seam_m']/s,pitch,.00015))
    for k in range(4):
        phase=k*math.pi/2
        T=Vector((math.cos(phase),math.sin(phase),0))
        B=Vector((-math.sin(phase),math.cos(phase),0))
        Z=Vector((0,0,1))
        ang=math.radians(cfg['vane_max_tilt_deg'])*(-1 if k%2 else 1)
        blade=B*math.cos(ang)+Z*math.sin(ang)
        N=T.cross(blade)
        mid=B*off+Z*.006
        cuboid(vane,mid,T*length,blade*width,N*.001)
        for j in range(-4,5):
            cuboid(steel,mid+T*length*j/10+N*.001,T*.0014,blade*width,N*.0008)
        for sign in (-1,1):
            p=mid+sign*T*(length/2+.007)
            cuboid(gold,p,T*.012,B*.019,Z*.008)
            cuboid(steel,p+Z*.005,T*.016,B*D['pin_m']/s,Z*.003)
            cuboid(rail,mid+sign*blade*width/2,T*length,blade*.002,N*.001)
        e=D['edge_rail_m']/s
        cuboid(rail,B*(.5-e/2)+Z*.002,T, B*e,Z*e)
        cuboid(gold,B*(.5-e*1.8)+Z*.002,T*.99,B*.002,Z*.002)
        for j in range(-4,5):
            cuboid(steel,B*.495+T*(j*.108)+Z*.0045,T*.012,B*.010,Z*.003)
        corner=.49*(T+B)
        strut(rail,(0,0,.008),corner+Z*.008,D['boom_m']/s,.005)
        strut(gold,T*.005+Z*.011,corner*.98+T*.005+Z*.011,D['harness_m']/s,.002)
        for f in (.24,.48,.72,.96):
            p=corner*f+Z*.012
            cuboid(steel,p,T*.013,B*.013,Z*.004)
        cuboid(tape,corner*.982,T*.027,B*.027,Z*.005)
    h=D['hub_width_m']/s
    box(gold,(0,0,.014),(h,h,D['hub_depth_m']/s))
    box(rail,(0,0,.021),(h*1.08,h*1.08,.004))
    box(control,(0,0,.025),(h*.85,h*.88,.005))
    for j in range(5):
        box(steel,(-h*.30+j*h*.15,0,.028),(h*.04,h*.58,.002))
    for x in (-1,1):
        for y in (-1,1):
            box(steel,(x*h*.43,y*h*.43,.026),(.005,.005,.004))
    for m,(v,f) in batches.items():
        mesh=bpy.data.meshes.new(m.name)
        mesh.from_pydata(v,[],f)
        obj=bpy.data.objects.new(m.name,mesh)
        scene.collection.objects.link(obj)
        mesh.materials.append(m)
